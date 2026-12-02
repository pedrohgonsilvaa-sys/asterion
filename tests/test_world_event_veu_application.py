"""Camada Application de A Ruptura do Véu (Etapa 4): orquestração sobre PostgreSQL real."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID

import pytest
from sqlalchemy import select

from asterion.application.world_event_veu import (
    VeuEventError,
    VeuEventService,
)
from asterion.infrastructure.db.models import (
    Account,
    Character,
    VeuEventAction,
    VeuEventParticipant,
)

SLOT = datetime(2026, 11, 24, 15, 0, tzinfo=UTC)  # terça 12:00 em São Paulo
SERVER = "ocaso"


@pytest.fixture
def svc(database) -> VeuEventService:
    return VeuEventService(database[1], SERVER)


async def _characters(database, count: int, base: int = 770000) -> list[UUID]:
    async with database[1].begin() as session:
        for index in range(count):
            session.add(Account(telegram_id=base + index))
            session.add(
                Character(
                    telegram_id=base + index,
                    server_id=SERVER,
                    name="Veu" + "abcdefghij"[index],
                    race="remanescente",
                    character_class="sentinela",
                    stage="menu",
                    ruleset_version="tdo-1.0.15",
                    level=30,
                    hp=Decimal("50"),
                    max_hp=Decimal("500"),
                    vigor=100,
                    max_vigor=100,
                )
            )
    async with database[1]() as session:
        rows = (
            await session.scalars(
                select(Character)
                .where(Character.telegram_id >= base)
                .order_by(Character.telegram_id)
            )
        ).all()
        return [row.id for row in rows]


async def _running(svc, database, players: int = 2):
    """Ocorrência EM_ANDAMENTO com ``players`` participantes."""
    characters = await _characters(database, players)
    occurrence = await svc.get_or_create_occurrence(SLOT)
    await svc.open_occurrence(occurrence.id, now=SLOT)
    for character in characters:
        await svc.join(occurrence.id, character, now=SLOT)
    await svc.start_occurrence(occurrence.id, now=SLOT + timedelta(minutes=1))
    return occurrence.id, characters




# ----------------------------------------------------------------- ocorrência




@pytest.mark.asyncio
async def test_occurrence_creation_is_safe_under_concurrency(svc, database):
    views = await asyncio.gather(*(svc.get_or_create_occurrence(SLOT) for _ in range(5)))
    assert len({view.id for view in views}) == 1


@pytest.mark.asyncio
async def test_slot_outside_the_schedule_is_rejected(svc):
    with pytest.raises(VeuEventError) as error:
        await svc.get_or_create_occurrence(SLOT + timedelta(hours=1))
    assert error.value.code == "not_a_scheduled_slot"
    with pytest.raises(ValueError):
        await svc.get_or_create_occurrence(datetime(2026, 11, 24, 12, 0))


@pytest.mark.asyncio
async def test_open_waits_for_the_slot_and_is_idempotent(svc):
    occurrence = await svc.get_or_create_occurrence(SLOT)
    with pytest.raises(VeuEventError) as error:
        await svc.open_occurrence(occurrence.id, now=SLOT - timedelta(seconds=1))
    assert error.value.code == "before_scheduled_time"
    opened = await svc.open_occurrence(occurrence.id, now=SLOT)
    again = await svc.open_occurrence(occurrence.id, now=SLOT + timedelta(minutes=1))
    assert opened.state == again.state == "ABERTO"
    assert opened.state_version == again.state_version == 1


@pytest.mark.asyncio
async def test_start_requires_open_and_creates_phase_one(svc, database):
    occurrence = await svc.get_or_create_occurrence(SLOT)
    with pytest.raises(VeuEventError) as error:
        await svc.start_occurrence(occurrence.id, now=SLOT)
    assert error.value.code == "invalid_transition"
    occurrence_id, characters = await _running(svc, database, players=3)
    view = await svc.get_occurrence(occurrence_id)
    assert view.state == "EM_ANDAMENTO" and view.phase == 1
    assert view.nuclei == {"A": "ATIVA", "B": "ATIVA", "C": "ATIVA"}
    assert view.snapshots == {}  # o N da Fase I congela na primeira entrada em um Núcleo
    await svc.enter_nucleus(occurrence_id, characters[0], "A", now=SLOT)
    assert (await svc.get_occurrence(occurrence_id)).snapshots == {1: 3}
    again = await svc.start_occurrence(occurrence_id, now=SLOT + timedelta(minutes=2))
    assert again.state_version == view.state_version and again.snapshots == {1: 3}


@pytest.mark.asyncio
async def test_other_server_cannot_touch_the_occurrence(svc, database):
    occurrence = await svc.get_or_create_occurrence(SLOT)
    other = VeuEventService(database[1], "outro")
    with pytest.raises(VeuEventError) as error:
        await other.open_occurrence(occurrence.id, now=SLOT)
    assert error.value.code == "occurrence_not_found"


# ---------------------------------------------------------------- participantes


@pytest.mark.asyncio
async def test_join_is_idempotent_and_records_the_phase(svc, database):
    (character,) = await _characters(database, 1)
    occurrence = await svc.get_or_create_occurrence(SLOT)
    with pytest.raises(VeuEventError) as error:
        await svc.join(occurrence.id, character, now=SLOT)
    assert error.value.code == "event_not_open"
    await svc.open_occurrence(occurrence.id, now=SLOT)
    first = await svc.join(occurrence.id, character, now=SLOT)
    second = await svc.join(occurrence.id, character, now=SLOT + timedelta(minutes=1))
    assert first == second and first.phases == (1,) and first.current_nucleus is None
    assert len(await svc.list_participants(occurrence.id)) == 1




@pytest.mark.asyncio
async def test_voluntary_exit_blocks_rejoin_and_leaves_the_nucleus(svc, database):
    occurrence_id, (alfa, _beta) = await _running(svc, database)
    await svc.enter_nucleus(occurrence_id, alfa, "A", now=SLOT)
    left = await svc.leave_event(occurrence_id, alfa, now=SLOT)
    assert left.voluntary_exit and left.current_nucleus is None
    with pytest.raises(VeuEventError) as error:
        await svc.join(occurrence_id, alfa, now=SLOT)
    assert error.value.code == "participant_left"
    with pytest.raises(VeuEventError):
        await svc.enter_nucleus(occurrence_id, alfa, "B", now=SLOT)




# ---------------------------------------------------------------------- rodadas






@pytest.mark.asyncio
async def test_action_input_and_window_are_rejected(svc, database):
    occurrence_id, (alfa, _beta) = await _running(svc, database)
    await svc.enter_nucleus(occurrence_id, alfa, "A", now=SLOT)
    round_ = await svc.open_round(occurrence_id, "A", now=SLOT)
    for kwargs in (
        {"action_type": "stabilize"},
        {"action_type": "art"},
        {"action_type": "art", "art_slot": 4},
        {"action_type": "attack", "art_slot": 1},
    ):
        with pytest.raises(VeuEventError):
            await svc.register_action(round_.id, alfa, now=SLOT, **kwargs)
    art = await svc.register_action(round_.id, alfa, "art", art_slot=2, now=SLOT)
    assert art.art_slot == 2
    late = SLOT + timedelta(seconds=11)
    other = await svc.open_round(occurrence_id, "B", now=SLOT)
    with pytest.raises(VeuEventError) as error:
        await svc.register_action(other.id, alfa, "attack", now=late)
    assert error.value.code in {"decision_window_closed", "not_in_nucleus"}
    with pytest.raises(VeuEventError) as error:
        await svc.register_action(round_.id, alfa, "attack", now=late)
    assert error.value.code == "decision_window_closed"




@pytest.mark.asyncio
async def test_resolve_waits_for_the_window_and_runs_exactly_once(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=SLOT)
    round_ = await svc.open_round(occurrence_id, "A", now=SLOT)
    await svc.register_action(round_.id, alfa, "attack", now=SLOT)
    with pytest.raises(VeuEventError) as error:
        await svc.resolve_round(round_.id, now=SLOT + timedelta(seconds=9))
    assert error.value.code == "decision_window_open"
    due = round_.decision_deadline
    results = await asyncio.gather(*(svc.resolve_round(round_.id, now=due) for _ in range(4)))
    assert sum(1 for result in results if result.resolved_now) == 1
    winner = next(result for result in results if result.resolved_now)
    assert winner.afk_streaks == {alfa: 0, beta: 1} and winner.removed == ()
    view = await svc.get_round(round_.id)
    assert view.state == "RESOLVED" and view.resolved_at == due
    async with database[1]() as session:
        action = await session.scalar(select(VeuEventAction))
        beta_row = await session.get(VeuEventParticipant, (occurrence_id, beta))
    assert action.valid is True and action.validated_at == due
    assert beta_row.afk_streak == 1


@pytest.mark.asyncio
async def test_three_idle_rounds_remove_from_nucleus_but_not_from_the_event(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=SLOT)
    now = SLOT
    expected = [(0, 1), (0, 2), (0, 3)]
    for index, (alfa_streak, beta_streak) in enumerate(expected):
        round_ = await svc.open_round(occurrence_id, "A", now=now)
        await svc.register_action(round_.id, alfa, "defend", now=now)
        result = await svc.resolve_round(round_.id, now=round_.decision_deadline)
        now = round_.decision_deadline
        assert result.afk_streaks[beta] == beta_streak, index
        assert result.afk_streaks.get(alfa) == alfa_streak
    assert result.removed == (beta,)
    participants = {p.character_id: p for p in await svc.list_participants(occurrence_id)}
    assert participants[beta].current_nucleus is None
    assert participants[beta].nucleus_removed and not participants[beta].voluntary_exit
    assert participants[beta].afk_label == "AFK 3/3"
    assert participants[alfa].current_nucleus == "A" and participants[alfa].afk_label is None
    back = await svc.enter_nucleus(occurrence_id, beta, "A", now=now)
    assert back.current_nucleus == "A" and not back.nucleus_removed and back.afk_streak == 0


@pytest.mark.asyncio
async def test_action_resets_the_afk_counter(svc, database):
    occurrence_id, (alfa, _beta) = await _running(svc, database)
    await svc.enter_nucleus(occurrence_id, alfa, "A", now=SLOT)
    now = SLOT
    streaks = []
    for acted in (False, False, True):
        round_ = await svc.open_round(occurrence_id, "A", now=now)
        if acted:
            await svc.register_action(round_.id, alfa, "attack", now=now)
        result = await svc.resolve_round(round_.id, now=round_.decision_deadline)
        now = round_.decision_deadline
        streaks.append(result.afk_streaks[alfa])
    assert streaks == [1, 2, 0]


# ---------------------------------------------------------------------- fases








