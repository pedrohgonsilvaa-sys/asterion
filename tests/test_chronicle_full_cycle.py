"""Uma Crônica inteira, do Dia 1 à liquidação, pelo serviço e pelos avisos."""

from __future__ import annotations

from sqlalchemy import func, select

from asterion.application.chronicle import (
    ChronicleAdmin,
    ChronicleError,
    ChronicleService,
    completed_acts,
)
from asterion.bot.chronicle_handlers import send_chronicle_notices
from asterion.bot.telegram_outbox import TelegramOutbox
from asterion.domain.chronicle import (
    CHAPTERS_BY_NUMBER,
    MILESTONE_COUNT,
    PREMIUM_TRACK,
    Outcome,
    Phase,
    required_objectives,
)
from asterion.infrastructure.db.models import CharacterCosmetic, ChronicleClaim, StoryProgress
from tests.test_chronicle import ANA, BEA, CAL, SERVER, _make, _record, _schedule


async def _claims(database, account) -> list[str]:
    async with database[1]() as session:
        return list(
            await session.scalars(
                select(ChronicleClaim.track).where(ChronicleClaim.account_id == account)
            )
        )


async def test_eight_weeks_from_day_one_to_archive(database):
    await _make(database, ANA, "Ana")
    await _make(database, BEA, "Bea")
    await _schedule(database)
    service = ChronicleService(database[1], SERVER)
    outbox = TelegramOutbox(database[1])

    for chapter in range(1, 9):
        now = CAL.chapter_opens_at(chapter)
        assert await send_chronicle_notices(service, outbox, -1001, 1999, "bot", now=now) == 2
        assert await send_chronicle_notices(service, outbox, -1001, 1999, "bot", now=now) == 0
        view = await service.view(ANA, now=now)
        assert view.chapters_open == chapter
        for actor in (ANA, BEA):
            for objective in sorted(required_objectives(chapter)):
                assert await _record(database, actor, objective, now)
                assert not await _record(database, actor, objective, now)
            await service.conclude_chapter(actor, chapter, now=now)
        try:
            await service.conclude_chapter(ANA, chapter, now=now)
        except ChronicleError as error:
            assert error.args[0] == "chronicle_already_concluded"
        else:
            raise AssertionError("chapter concluded twice")

    # Ana compra no fim: os Marcos Premium já alcançados ficam disponíveis.
    voting = CAL.vote_opens_at
    await ChronicleAdmin(database[1], SERVER).grant_pass(ANA, "teste", now=voting)
    track = await service.track(ANA, now=voting)
    assert track.premium
    reached = track.points // 100
    assert 0 < reached <= MILESTONE_COUNT
    await service.claim(ANA, now=voting)
    premium = [item for item in await _claims(database, ANA) if item == "premium"]
    assert len(premium) == sum(milestone <= reached for milestone in PREMIUM_TRACK)

    # Empate 1 a 1, desempate, e de novo empate: desfecho neutro.
    await service.vote(ANA, Outcome.SELAR.value, now=voting)
    await service.vote(BEA, Outcome.DESTRUIR.value, now=voting)
    await service.run_maintenance(now=CAL.vote_closes_at)
    assert await send_chronicle_notices(
        service, outbox, -1001, 1999, "bot", now=CAL.vote_closes_at
    ) == 2
    await service.vote(ANA, Outcome.SELAR.value, now=CAL.vote_closes_at)
    await service.vote(BEA, Outcome.DESTRUIR.value, now=CAL.vote_closes_at)
    await service.run_maintenance(now=CAL.runoff_closes_at)

    assert (await service.view(ANA, now=CAL.end_at)).outcome is Outcome.EM_ESPERA
    assert await send_chronicle_notices(
        service, outbox, -1001, 1999, "bot", now=CAL.end_at
    ) == 1

    # Resgate: Bea não clica; a liquidação entrega uma única vez.
    assert await _claims(database, BEA) == []
    await service.run_maintenance(now=CAL.rescue_ends_at)
    delivered = await _claims(database, BEA)
    assert delivered and set(delivered) == {"free"}
    await service.run_maintenance(now=CAL.rescue_ends_at)
    assert await _claims(database, BEA) == delivered

    archived = await service.view(BEA, now=CAL.rescue_ends_at)
    assert archived.phase is Phase.ARCHIVED
    assert archived.outcome is Outcome.EM_ESPERA
    assert all(chapter.concluded for chapter in archived.chapters)
    assert len(archived.chapters) == len(CHAPTERS_BY_NUMBER)
    history = await service.history(BEA)
    assert history and history[0].chapters_concluded == 8
    async with database[1]() as session:
        assert await session.scalar(select(func.count()).select_from(CharacterCosmetic)) > 0


async def test_layers_open_with_finished_story_acts(database):
    character_id = await _make(database, ANA, "Ana")
    async with database[1].begin() as session:
        story = StoryProgress(
            character_id=character_id,
            act=3,
            node="report:3",
            marks=[],
            misses=0,
            state_version=0,
            updated_at=CAL.starts_at,
        )
        session.add(story)
    async with database[1]() as session:
        assert await completed_acts(session, character_id) == 2
    async with database[1].begin() as session:
        (await session.get(StoryProgress, character_id)).node = "done:3"
    async with database[1]() as session:
        assert await completed_acts(session, character_id) == 3
