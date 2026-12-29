"""Fugir em toda luta que tira XP: nunca derruba, nunca tira XP e respeita a recarga."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

import pytest
from sqlalchemy import update

from asterion.application.world_event_veu import VeuEventError
from asterion.bot.combat_ui import render_combat
from asterion.bot.dungeon_ui import FLEE_LABEL
from asterion.bot.road_ui import render_road
from asterion.bot.world_event_ui import render_world_event
from asterion.domain.combat import FLEE_ACTION, flee
from asterion.domain.world_event_veu import REENTRY_DELAY
from asterion.infrastructure.db.models import Character, WorldEventParticipation
from tests.test_combat_flee_agility import _combat
from tests.test_fallen_xp_group_hunt import _fallen, _load_hunt, _play_until_done, _prepare
from tests.test_group_hunt_integration import _telegram_of
from tests.test_world_event_veu_application import fixed_draw  # noqa: F401
from tests.test_world_event_veu_battle import T, _running, svc  # noqa: F401
from tests.test_world_events import (
    FIGHTING,
    OPENING,
    A,
    _char,
    _code,
    _open,
    _part,
    _seed,
    _strike,
)
from tests.test_world_events import _service as world_events


def _labels(screen) -> dict[str, str]:
    return {b.text: b.callback_data for row in screen.keyboard.inline_keyboard for b in row}


def test_solo_flee_with_one_hp_never_kills():
    state = _combat()
    state.fighters["player"].hp = Decimal(1)
    out = flee(state)
    assert out.result == "fled"
    assert out.fighters["player"].hp == 1


@pytest.mark.asyncio
async def test_group_flee_takes_only_who_fled_and_costs_no_xp(database, monkeypatch):
    road, actors, ids, encounter_id = await _prepare(database, monkeypatch, enemy_hp=10**6)
    _enc, _members, combat, active = await _load_hunt(database, encounter_id)
    actor = _telegram_of(actors, ids, active.character_id)
    before = await _fallen(database, ids)
    screen = await road.resume(actor)
    assert FLEE_LABEL in _labels(render_road(screen))
    view = await road.action(actor, active.game_activity_id, combat.version, FLEE_ACTION)
    assert view.kind == "hunt_fled"
    assert "Fuga" in render_road(view).text
    encounter, members, combat, _active = await _load_hunt(database, encounter_id)
    assert encounter.status == "active"  # os outros seguem lutando
    me = next(row for row in members if row.character_id == active.character_id)
    assert (me.result, me.settlement_state) == ("fled", "settled")
    assert combat.fighters[me.actor_key].hp == 0
    fled = (await _fallen(database, ids))[active.character_id]
    old = before[active.character_id]
    assert (fled.hp, fled.xp, fled.fallen_xp) == (old.hp, old.xp, 0)
    # Repetir o clique não faz nada.
    again = await road.action(actor, active.game_activity_id, combat.version, FLEE_ACTION)
    assert again is None or again.kind not in {"hunt_victory", "hunt_defeat"}


@pytest.mark.asyncio
async def test_group_loses_later_but_who_fled_keeps_xp(database, monkeypatch):
    road, actors, ids, encounter_id = await _prepare(
        database, monkeypatch, enemy_hp=10**6, player_hp=lambda _m: 1
    )
    _enc, _members, combat, active = await _load_hunt(database, encounter_id)
    actor = _telegram_of(actors, ids, active.character_id)
    await road.action(actor, active.game_activity_id, combat.version, FLEE_ACTION)
    encounter = await _play_until_done(database, road, actors, ids, encounter_id)
    assert encounter.status == "failed"
    for character_id, row in (await _fallen(database, ids)).items():
        assert row.fallen_xp == (0 if character_id == active.character_id else 4)


@pytest.mark.asyncio
async def test_world_event_flee_keeps_xp_and_waits_the_cooldown(database):
    await _seed(database)
    service = world_events(database)
    occurrence_id = await _open(service)
    await service.enter(A, occurrence_id, now=OPENING)
    await service.hub(A, now=FIGHTING)
    fight = await service.fight(A, occurrence_id, now=FIGHTING)
    assert _labels(render_combat(fight))[FLEE_LABEL].startswith("wev:flee:")
    async with database[1]() as session:
        xp = (await _char(session, A)).xp
    hub = await service.flee(A, fight.activity_id, now=FIGHTING)
    assert "Você fugiu" in render_world_event(hub).text
    part = await _part(database, occurrence_id, A)
    assert part.activity_id is None and part.status == "active"
    early = FIGHTING + timedelta(seconds=59)
    assert await _code(service.fight(A, occurrence_id, now=early)) == "reentry_wait"
    back = await service.fight(A, occurrence_id, now=FIGHTING + timedelta(minutes=1))
    assert back.combat.result is None
    async with database[1]() as session:
        character = await _char(session, A)
    assert (character.xp, character.fallen_xp) == (xp, 0)


@pytest.mark.asyncio
async def test_world_event_defeat_drops_a_tenth_and_says_so(database):
    await _seed(database)
    service = world_events(database)
    occurrence_id = await _open(service)
    await service.enter(A, occurrence_id, now=OPENING)
    await service.hub(A, now=FIGHTING)
    async with database[1].begin() as session:
        await session.execute(update(Character).values(xp=100))
        await session.execute(update(WorldEventParticipation).values(hp=Decimal(1)))
    hub = await _strike(service, A, occurrence_id)
    assert "Você perdeu 10 XP" in render_world_event(hub).text
    async with database[1]() as session:
        character = await _char(session, A)
    assert (character.xp, character.fallen_xp) == (90, 10)


@pytest.mark.asyncio
async def test_veu_flee_waits_the_cooldown_but_plain_leave_does_not(svc, database):  # noqa: F811
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    await svc.leave_nucleus(occurrence_id, alfa, now=T, fled=True)
    with pytest.raises(VeuEventError) as error:
        await svc.enter_nucleus(occurrence_id, alfa, "A", now=T + timedelta(seconds=1))
    assert error.value.code == "reentry_pending"
    assert error.value.seconds == REENTRY_DELAY.total_seconds() - 1
    await svc.enter_nucleus(occurrence_id, alfa, "A", now=T + REENTRY_DELAY)
    await svc.leave_nucleus(occurrence_id, beta, now=T)
    await svc.enter_nucleus(occurrence_id, beta, "A", now=T)
