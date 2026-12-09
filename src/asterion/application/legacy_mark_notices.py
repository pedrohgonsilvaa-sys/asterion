"""Avisos das Marcas de Legado Vigia do Vigor, Lembrete de Recargas e Mensageiro (GDD §16.1).

Este módulo só lê o banco e devolve os avisos. Quem envia é a camada do bot,
pela Outbox. A chave de deduplicação usa o próprio momento do evento (fim da
Recarga, Vigor cheio, expiração da oferta), então cada aviso sai uma única vez,
sem coluna nova e sem migração.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.account import notification_enabled
from asterion.application.legacy_mark_effects import promotion_cooldown
from asterion.domain.legacy_marks import RESPEC_COOLDOWN, LegacyMarkId
from asterion.domain.vigor import regen_interval
from asterion.infrastructure.db.models import (
    Character,
    CharacterLegacyMark,
    MarketListing,
    PlayerShop,
)

# Uma oferta expirada só vira aviso nas primeiras 24 h, para um job parado não
# acordar com avisos antigos.
MESSENGER_LOOKBACK = timedelta(days=1)

KIND_VIGOR_FULL = "vigor_cheio"
KIND_RECHARGE_PROMOTION = "recarga_divulgar"
KIND_RECHARGE_RESPEC = "recarga_redistribuicao"
KIND_OFFER_EXPIRED = "oferta_expirada"


@dataclass(frozen=True, slots=True)
class LegacyMarkNotice:
    kind: str
    telegram_id: int
    dedup_key: str
    title: str | None = None


def vigor_full_at(
    vigor: int, max_vigor: int, regen_at: datetime | None, interval: int
) -> datetime | None:
    """Momento em que o Vigor chega ao máximo, a partir da âncora de regeneração.

    Mesma conta de `reconcile_vigor_state`: cada +1 leva `interval` segundos e
    a âncora é o ponto de partida. Devolve None quando já está cheio ou sem âncora.
    """
    if regen_at is None or vigor >= max_vigor:
        return None
    return regen_at + timedelta(seconds=(max_vigor - vigor) * interval)


def _is_new_event(event: datetime, activated_at: datetime, now: datetime) -> bool:
    """Só avisa de eventos que aconteceram depois de a Marca ser ativada, já vencidos."""
    return activated_at < event <= now


async def _vigor_notices(
    session: AsyncSession, server_id: str, now: datetime
) -> list[LegacyMarkNotice]:
    rows = (
        await session.execute(
            select(Character, CharacterLegacyMark.activated_at)
            .join(CharacterLegacyMark, CharacterLegacyMark.character_id == Character.id)
            .where(
                Character.server_id == server_id,
                CharacterLegacyMark.mark_id == LegacyMarkId.VIGIA_DO_VIGOR.value,
                Character.vigor < Character.max_vigor,
            )
        )
    ).all()
    notices: list[LegacyMarkNotice] = []
    for character, activated_at in rows:
        full_at = vigor_full_at(
            int(character.vigor),
            int(character.max_vigor),
            character.vigor_regen_at,
            regen_interval(character),
        )
        if full_at is None or not _is_new_event(full_at, activated_at, now):
            continue
        if not await notification_enabled(session, character.id, "essentials"):
            continue
        notices.append(
            LegacyMarkNotice(
                kind=KIND_VIGOR_FULL,
                telegram_id=character.telegram_id,
                dedup_key=f"legado:vigia:{character.id}:{full_at.isoformat()}",
            )
        )
    return notices


async def _recharge_notices(
    session: AsyncSession, server_id: str, now: datetime
) -> list[LegacyMarkNotice]:
    rows = (
        await session.execute(
            select(Character, CharacterLegacyMark.activated_at)
            .join(CharacterLegacyMark, CharacterLegacyMark.character_id == Character.id)
            .where(
                Character.server_id == server_id,
                CharacterLegacyMark.mark_id == LegacyMarkId.LEMBRETE_DE_RECARGAS.value,
            )
        )
    ).all()
    notices: list[LegacyMarkNotice] = []
    for character, activated_at in rows:
        if not await notification_enabled(session, character.id, "essentials"):
            continue
        shop = await session.scalar(
            select(PlayerShop).where(PlayerShop.owner_character_id == character.id)
        )
        if shop is not None and shop.last_promoted_at is not None:
            ready = shop.last_promoted_at + await promotion_cooldown(session, character.id)
            if _is_new_event(ready, activated_at, now):
                notices.append(
                    LegacyMarkNotice(
                        kind=KIND_RECHARGE_PROMOTION,
                        telegram_id=character.telegram_id,
                        dedup_key=f"legado:recarga:divulgar:{character.id}:{ready.isoformat()}",
                    )
                )
        if character.legacy_mark_respec_at is not None:
            ready = character.legacy_mark_respec_at + RESPEC_COOLDOWN
            if _is_new_event(ready, activated_at, now):
                notices.append(
                    LegacyMarkNotice(
                        kind=KIND_RECHARGE_RESPEC,
                        telegram_id=character.telegram_id,
                        dedup_key=f"legado:recarga:redistribuicao:{character.id}:{ready.isoformat()}",
                    )
                )
    return notices


async def _messenger_notices(
    session: AsyncSession, server_id: str, now: datetime
) -> list[LegacyMarkNotice]:
    rows = (
        await session.execute(
            select(MarketListing, Character, CharacterLegacyMark.activated_at)
            .join(PlayerShop, PlayerShop.id == MarketListing.shop_id)
            .join(Character, Character.id == PlayerShop.owner_character_id)
            .join(
                CharacterLegacyMark,
                and_(
                    CharacterLegacyMark.character_id == Character.id,
                    CharacterLegacyMark.mark_id == LegacyMarkId.MENSAGEIRO.value,
                ),
            )
            .where(
                MarketListing.server_id == server_id,
                MarketListing.status == "expired",
                MarketListing.closed_at <= now,
                MarketListing.closed_at > now - MESSENGER_LOOKBACK,
            )
        )
    ).all()
    notices: list[LegacyMarkNotice] = []
    for listing, character, activated_at in rows:
        if not _is_new_event(listing.closed_at, activated_at, now):
            continue
        if not await notification_enabled(session, character.id, "market"):
            continue
        notices.append(
            LegacyMarkNotice(
                kind=KIND_OFFER_EXPIRED,
                telegram_id=character.telegram_id,
                dedup_key=f"legado:mensageiro:{listing.id}",
                title=listing.title,
            )
        )
    return notices


async def collect_legacy_mark_notices(
    sessions: async_sessionmaker[AsyncSession], server_id: str, *, now: datetime
) -> list[LegacyMarkNotice]:
    """Todos os avisos das três Marcas que vencerem até `now`, ainda não enviados."""
    async with sessions() as session:
        return [
            *await _vigor_notices(session, server_id, now),
            *await _recharge_notices(session, server_id, now),
            *await _messenger_notices(session, server_id, now),
        ]


__all__ = [
    "KIND_OFFER_EXPIRED",
    "KIND_RECHARGE_PROMOTION",
    "KIND_RECHARGE_RESPEC",
    "KIND_VIGOR_FULL",
    "LegacyMarkNotice",
    "collect_legacy_mark_notices",
    "vigor_full_at",
]
