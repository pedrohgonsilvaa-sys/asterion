"""Concessão da Honra da Guilda, sempre dentro da transação de quem a ganhou.

As linhas de Honra não têm chave estrangeira para a Guilda de propósito: o acerto de uma
Masmorra já trava o personagem, e a ordem do jogo é Guilda antes de personagem. Uma chave
estrangeira travaria a Guilda na hora errada e poderia travar o banco.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from asterion.domain.conquest_shop import week_start
from asterion.domain.guild_honor import (
    CAPPED_SOURCES,
    GUILD_HONOR_COSMETICS,
    GUILD_WEEKLY_CAP,
    MEMBER_WEEKLY_CAP,
    HonorSource,
    level_for,
)
from asterion.infrastructure.db.models import (
    CharacterCosmetic,
    Guild,
    GuildHonor,
    GuildHonorEntry,
    GuildMember,
)


@dataclass(frozen=True)
class HonorGrant:
    amount: int
    member_week: int


async def honor_total(session: AsyncSession, guild_id: UUID) -> int:
    total = await session.scalar(select(GuildHonor.total).where(GuildHonor.guild_id == guild_id))
    return int(total or 0)


async def member_honor(session: AsyncSession, character_id: UUID) -> int | None:
    """Honra da Guilda ativa do personagem; ``None`` sem Guilda."""
    total = await session.scalar(
        select(func.coalesce(GuildHonor.total, 0))
        .select_from(GuildMember)
        .join(Guild, Guild.id == GuildMember.guild_id)
        .outerjoin(GuildHonor, GuildHonor.guild_id == Guild.id)
        .where(GuildMember.character_id == character_id, Guild.status == "active")
    )
    return None if total is None else int(total)


async def sync_cosmetics(session: AsyncSession, character_id: UUID) -> None:
    """Entrega ou retira os Títulos e Molduras conforme a Guilda atual do personagem.

    A escolha equipada cai junto com o cosmético retirado (chave estrangeira em cascata).
    """
    honor = await member_honor(session, character_id)
    level = 0 if honor is None else level_for(honor)
    lost = [cosmetic_id for cosmetic_id, _, _, needed in GUILD_HONOR_COSMETICS if level < needed]
    if lost:
        await session.execute(
            delete(CharacterCosmetic).where(
                CharacterCosmetic.character_id == character_id,
                CharacterCosmetic.cosmetic_id.in_(lost),
            )
        )
    earned = [
        {
            "character_id": character_id,
            "cosmetic_id": cosmetic_id,
            "cosmetic_type": cosmetic_type,
            "source_achievement_id": "guild_honor",
        }
        for cosmetic_id, cosmetic_type, _, needed in GUILD_HONOR_COSMETICS
        if level >= needed
    ]
    if earned:
        await session.execute(insert(CharacterCosmetic).values(earned).on_conflict_do_nothing())


async def weekly_honor(session: AsyncSession, now: datetime, **who: UUID) -> int:
    """Honra da semana que conta no limite, de ``guild_id`` ou de ``character_id``."""
    ((column, value),) = who.items()
    total = await session.scalar(
        select(func.sum(GuildHonorEntry.amount)).where(
            getattr(GuildHonorEntry, column) == value,
            GuildHonorEntry.week_start == week_start(now),
            GuildHonorEntry.source.in_([source.value for source in CAPPED_SOURCES]),
        )
    )
    return int(total or 0)


async def grant_to_members(
    session: AsyncSession,
    character_ids: Iterable[UUID],
    source: HonorSource,
    event_key: str,
    points: int,
    now: datetime,
) -> dict[UUID, HonorGrant]:
    """Honra por membro (Masmorra, Flagelo, Ruptura), com os limites semanais."""
    rows = (
        await session.execute(
            select(GuildMember.character_id, GuildMember.guild_id)
            .join(Guild, Guild.id == GuildMember.guild_id)
            .where(GuildMember.character_id.in_(list(character_ids)), Guild.status == "active")
        )
    ).all()
    granted: dict[UUID, HonorGrant] = {}
    # Sempre na mesma ordem de Guilda, para dois acertos simultâneos não se travarem.
    for character_id, guild_id in sorted(rows, key=lambda row: (row[1].hex, row[0].hex)):
        row = await _lock(session, guild_id)
        reference = f"{event_key}:{character_id.hex}"
        if await _exists(session, guild_id, source, reference):
            continue
        member_week = await weekly_honor(session, now, character_id=character_id)
        guild_week = await weekly_honor(session, now, guild_id=guild_id)
        amount = min(points, MEMBER_WEEKLY_CAP - member_week, GUILD_WEEKLY_CAP - guild_week)
        if amount <= 0:
            continue
        _add(session, row, source, reference, amount, now, character_id)
        await session.flush()
        granted[character_id] = HonorGrant(amount, member_week + amount)
    return granted


async def grant_to_guild(
    session: AsyncSession,
    guild_id: UUID,
    source: HonorSource,
    reference: str,
    points: int,
    now: datetime,
    *,
    per_week: int | None = None,
) -> int:
    """Honra da Guilda inteira (Batalha, Expedição, Juramento); 0 se já foi paga."""
    row = await _lock(session, guild_id)
    if await _exists(session, guild_id, source, reference):
        return 0
    if per_week is not None:
        paid = await session.scalar(
            select(func.count())
            .select_from(GuildHonorEntry)
            .where(
                GuildHonorEntry.guild_id == guild_id,
                GuildHonorEntry.source == source.value,
                GuildHonorEntry.week_start == week_start(now),
            )
        )
        if paid >= per_week:
            return 0
    _add(session, row, source, reference, points, now, None)
    await session.flush()
    return points


async def _lock(session: AsyncSession, guild_id: UUID) -> GuildHonor:
    await session.execute(
        insert(GuildHonor).values(guild_id=guild_id, total=0).on_conflict_do_nothing()
    )
    return await session.scalar(
        select(GuildHonor)
        .where(GuildHonor.guild_id == guild_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )


async def _exists(session, guild_id: UUID, source: HonorSource, reference: str) -> bool:
    found = await session.scalar(
        select(GuildHonorEntry.id).where(
            GuildHonorEntry.guild_id == guild_id,
            GuildHonorEntry.source == source.value,
            GuildHonorEntry.reference == reference,
        )
    )
    return found is not None


def _add(session, row, source, reference, amount, now, character_id) -> None:
    row.total += amount
    session.add(
        GuildHonorEntry(
            guild_id=row.guild_id,
            character_id=character_id,
            source=source.value,
            reference=reference,
            amount=amount,
            week_start=week_start(now),
            created_at=now,
        )
    )
