"""Avisos da Crônica no tópico da comunidade: capítulo, desempate e resultado."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import func, select

from asterion.application.chronicle import ChronicleService
from asterion.bot.chronicle_handlers import send_chronicle_notices
from asterion.bot.telegram_outbox import TelegramOutbox
from asterion.infrastructure.db.models import OutboxMessage
from tests.test_chronicle import ANA, CAL, SERVER, WEEK1, _make, _schedule

CHAT, TOPIC = -1001, 1999


async def _send(service, outbox, *, now):
    return await send_chronicle_notices(service, outbox, CHAT, TOPIC, "bot", now=now)


async def _queued(database) -> int:
    async with database[1]() as session:
        return await session.scalar(select(func.count()).select_from(OutboxMessage))


async def test_chapter_notice_goes_once_to_the_topic(database):
    service = ChronicleService(database[1], SERVER)
    outbox = TelegramOutbox(database[1])
    assert await _send(service, outbox, now=WEEK1) == 0  # sem Dia 1
    await _schedule(database)
    assert await send_chronicle_notices(service, outbox, None, None, "bot", now=WEEK1) == 0
    assert await _send(service, outbox, now=WEEK1) == 2  # capítulo e Eco do dia
    assert await _send(service, outbox, now=WEEK1) == 0
    assert await _send(service, outbox, now=CAL.chapter_opens_at(2)) == 2
    async with database[1]() as session:
        payloads = (await session.scalars(select(OutboxMessage.payload))).all()
        payload = next(item for item in payloads if "O Pulso" in item["text"])
    assert (payload["chat_id"], payload["message_thread_id"]) == (CHAT, TOPIC)
    assert "Capítulo 1, O Pulso" in payload["text"]
    button = payload["reply_markup"]["inline_keyboard"][0][0]
    assert button["url"] == "https://t.me/bot?start=cronica"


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
