"""Avisos privados da Crônica: capítulo, desempate e resultado."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import func, select

from asterion.application.chronicle import ChronicleService
from asterion.bot.chronicle_handlers import send_chronicle_notices
from asterion.bot.telegram_outbox import TelegramOutbox
from asterion.infrastructure.db.models import CharacterNotificationPreference, OutboxMessage
from tests.test_chronicle import ANA, BEA, CAL, SERVER, WEEK1, _make, _schedule


async def _queued(database) -> int:
    async with database[1]() as session:
        return await session.scalar(select(func.count()).select_from(OutboxMessage))


async def test_chapter_notice_once_and_muted_players_left_out(database):
    await _make(database, ANA, "Ana")
    muted = await _make(database, BEA, "Bea")
    async with database[1].begin() as session:
        session.add(
            CharacterNotificationPreference(
                character_id=muted, category="chronicle", enabled=False
            )
        )
    service = ChronicleService(database[1], SERVER)
    outbox = TelegramOutbox(database[1])
    assert await send_chronicle_notices(service, outbox, now=WEEK1) == 0  # sem Dia 1
    await _schedule(database)
    assert await send_chronicle_notices(service, outbox, now=WEEK1) == 1
    assert await send_chronicle_notices(service, outbox, now=WEEK1) == 0
    second = CAL.chapter_opens_at(2)
    assert await send_chronicle_notices(service, outbox, now=second) == 1
    assert await _queued(database) == 2


async def test_no_notice_outside_the_24h_window(database):
    await _make(database, ANA, "Ana")
    await _schedule(database)
    service = ChronicleService(database[1], SERVER)
    late = CAL.chapter_opens_at(1) + timedelta(hours=25)
    assert await service.notices(now=late) == ()


async def test_result_notice_after_the_vote_is_counted(database):
    await _make(database, ANA, "Ana")
    await _schedule(database)
    service = ChronicleService(database[1], SERVER)
    await service.run_maintenance(now=CAL.runoff_closes_at)
    await service.run_maintenance(now=CAL.runoff_closes_at)
    kinds = [item.kind for item in await service.notices(now=CAL.end_at)]
    assert kinds == ["result"]
