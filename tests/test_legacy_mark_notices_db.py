"""Avisos de Marcas de Legado contra o banco: Vigia do Vigor e Lembrete de Recargas."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from asterion.application.legacy import REFUGE, REFUGE_BRAZIER, REFUGE_REGION
from asterion.application.legacy_mark_notices import (
    KIND_RECHARGE_PROMOTION,
    KIND_RECHARGE_RESPEC,
    KIND_VIGOR_FULL,
    collect_legacy_mark_notices,
)
from asterion.bot.legacy_mark_notices import enqueue_legacy_mark_notices
from asterion.bot.telegram_outbox import TelegramOutbox
from asterion.domain.legacy_marks import RESPEC_COOLDOWN, LegacyMarkId
from asterion.domain.market import PROMOTION_COOLDOWN
from asterion.infrastructure.db.models import (
    Account,
    Brazier,
    Character,
    CharacterLegacyMark,
    PlayerShop,
    WorldState,
)

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


async def _seed(database, actor: int, marks: dict[str, datetime], **fields):
    """Personagem com Marcas ativas (mark_id -> activated_at)."""
    _, sessions = database
    character_id = uuid4()
    async with sessions.begin() as session:
        session.add(Account(telegram_id=actor))
        session.add(
            Character(
                id=character_id,
                telegram_id=actor,
                server_id="ocaso",
                name="Nt" + "".join(chr(ord("a") + int(c)) for c in str(actor)[-5:]),
                race="remanescente",
                character_class="sentinela",
                stage="menu:ready",
                ruleset_version="gdd-1.6.0",
                level=1,
                legacy_level=5,
                hp=100,
                max_hp=100,
                crowns=20_000,
                **fields,
            )
        )
        await session.flush()
        session.add(
            WorldState(character_id=character_id, region=REFUGE_REGION, location=REFUGE)
        )
        session.add(Brazier(character_id=character_id, brazier_id=REFUGE_BRAZIER))
        for mark_id, activated_at in marks.items():
            session.add(
                CharacterLegacyMark(
                    character_id=character_id, mark_id=mark_id, activated_at=activated_at
                )
            )
    return character_id


@pytest.mark.asyncio
async def test_vigia_notifies_once_when_vigor_reaches_cap_after_activation(database):
    _, sessions = database
    # Vigor 28/31, âncora há 2 h: pelo cálculo, enche 30 min atrás.
    await _seed(
        database,
        8101,
        {LegacyMarkId.VIGIA_DO_VIGOR.value: NOW - timedelta(hours=3)},
        vigor=28,
        max_vigor=31,
        vigor_regen_at=NOW - timedelta(hours=2),
    )
    notices = await collect_legacy_mark_notices(sessions, "ocaso", now=NOW)
    assert [(n.kind, n.telegram_id) for n in notices] == [(KIND_VIGOR_FULL, 8101)]


@pytest.mark.asyncio
async def test_vigia_stays_silent_when_marked_after_vigor_was_already_full_or_not_yet(database):
    _, sessions = database
    # Ativada depois de encher: nada a avisar.
    await _seed(
        database,
        8201,
        {LegacyMarkId.VIGIA_DO_VIGOR.value: NOW - timedelta(minutes=10)},
        vigor=28,
        max_vigor=31,
        vigor_regen_at=NOW - timedelta(hours=2),
    )
    # Ainda não encheu (âncora agora, faltam 30 min).
    await _seed(
        database,
        8202,
        {LegacyMarkId.VIGIA_DO_VIGOR.value: NOW - timedelta(hours=3)},
        vigor=28,
        max_vigor=31,
        vigor_regen_at=NOW,
    )
    assert await collect_legacy_mark_notices(sessions, "ocaso", now=NOW) == []


@pytest.mark.asyncio
async def test_lembrete_notifies_when_divulgar_and_redistribuicao_recharges_end(database):
    _, sessions = database
    last_promoted = NOW - PROMOTION_COOLDOWN - timedelta(minutes=5)
    respec_at = NOW - RESPEC_COOLDOWN - timedelta(minutes=5)
    character_id = await _seed(
        database,
        8301,
        {LegacyMarkId.LEMBRETE_DE_RECARGAS.value: NOW - RESPEC_COOLDOWN - timedelta(hours=1)},
        legacy_mark_respec_at=respec_at,
    )
    async with sessions.begin() as session:
        session.add(
            PlayerShop(
                owner_character_id=character_id,
                server_id="ocaso",
                code="LEMB01",
                last_promoted_at=last_promoted,
                created_at=NOW - timedelta(days=2),
            )
        )
    kinds = {
        n.kind for n in await collect_legacy_mark_notices(sessions, "ocaso", now=NOW)
    }
    assert kinds == {KIND_RECHARGE_PROMOTION, KIND_RECHARGE_RESPEC}


@pytest.mark.asyncio
async def test_outbox_deduplicates_each_notice_across_job_runs(database):
    _, sessions = database
    await _seed(
        database,
        8401,
        {LegacyMarkId.VIGIA_DO_VIGOR.value: NOW - timedelta(hours=3)},
        vigor=28,
        max_vigor=31,
        vigor_regen_at=NOW - timedelta(hours=2),
    )
    outbox = TelegramOutbox(sessions)
    first = await enqueue_legacy_mark_notices(outbox, sessions, "ocaso", now=NOW)
    # Uma hora depois, o job roda de novo: o mesmo aviso não pode sair outra vez.
    second = await enqueue_legacy_mark_notices(
        outbox, sessions, "ocaso", now=NOW + timedelta(hours=1)
    )
    assert (first, second) == (1, 0)
