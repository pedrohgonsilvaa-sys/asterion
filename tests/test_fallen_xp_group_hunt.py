"""Penalidade de morte PvE (XP caído) na Caçada em Grupo: CA20, CA22, CA23."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from asterion.application.fallen_xp import (
    SCOPE_REGION,
    apply_pve_death,
    recover_fallen_xp,
)
from asterion.domain.combat import active_player_key
from asterion.infrastructure.db.combat_codec import encode
from asterion.infrastructure.db.models import Character, GameActivity, GroupHuntEncounter
from tests.test_group_hunt_integration import (
    NAMES,
    _load_hunt,
    _start_weak_pve_hunt,
    _telegram_of,
)

REGION = "Terras do Ocaso"


def _char(**kw):
    base = {
        "level": 5,
        "xp": 100,
        "fallen_xp": 0,
        "fallen_xp_level": None,
        "fallen_xp_scope_kind": None,
        "fallen_xp_scope_id": None,
        "fallen_xp_source": None,
    }
    return SimpleNamespace(**{**base, **kw})


def test_death_is_idempotent_per_source_and_second_death_replaces_fallen():
    c = _char()
    first = apply_pve_death(c, SCOPE_REGION, REGION, "a:1")
    assert (first.applied, first.fallen, c.xp, c.fallen_xp) == (True, 10, 90, 10)
    again = apply_pve_death(c, SCOPE_REGION, REGION, "a:1")
    assert again.applied is False and c.fallen_xp == 10
    c.xp = 30
    second = apply_pve_death(c, SCOPE_REGION, "Vales", "b:1")
    assert (second.lost_previous, c.fallen_xp, c.fallen_xp_scope_id) == (10, 3, "Vales")


def test_recover_only_in_same_scope_and_level_is_kept():
    c = _char()
    apply_pve_death(c, SCOPE_REGION, REGION, "a:1")
    assert recover_fallen_xp(c, SCOPE_REGION, "Vales") == 0 and c.fallen_xp == 10
    assert recover_fallen_xp(c, SCOPE_REGION, REGION) == 10
    assert (c.xp, c.fallen_xp) == (100, 0)
    zero = _char(xp=0)
    apply_pve_death(zero, SCOPE_REGION, REGION, "z:1")
    assert zero.fallen_xp == 0


@pytest.fixture(autouse=True)
def _one_enemy(monkeypatch):
    """Estes testes medem a luta contra um monstro só; o bando é sorteado à parte."""
    monkeypatch.setattr(
        "asterion.application.group_hunts.group_hunt_pack_size", lambda *_args: 1
    )


async def _prepare(database, monkeypatch, *, enemy_hp=None, player_hp=None):
    road, actors, ids, encounter_id = await _start_weak_pve_hunt(database, monkeypatch)
    async with database[1].begin() as session:
        for character in (
            await session.scalars(select(Character).where(Character.id.in_(ids.values())))
        ).all():
            character.level = 5
            character.xp = 40
    encounter, members, combat, _active = await _load_hunt(database, encounter_id)
    if enemy_hp is not None:
        combat.fighters["enemy"].hp = enemy_hp
    if player_hp is not None:
        for member in members:
            combat.fighters[member.actor_key].hp = player_hp(member)
    async with database[1].begin() as session:
        stored = await session.get(GroupHuntEncounter, encounter_id)
        stored.combat_snapshot = encode(combat)
    return road, actors, ids, encounter_id


async def _play_until_done(database, road, actors, ids, encounter_id):
    for _ in range(200):
        encounter, _members, combat, active = await _load_hunt(database, encounter_id)
        if encounter.status != "active":
            return encounter
        assert active_player_key(combat) is not None
        actor = _telegram_of(actors, ids, active.character_id)
        activity = await road.resume(actor)
        await road.action(actor, active.game_activity_id, activity.state_version, "attack")
    raise AssertionError("combate não terminou")


async def _fallen(database, ids):
    async with database[1]() as session:
        rows = (
            await session.scalars(select(Character).where(Character.id.in_(ids.values())))
        ).all()
    return {row.id: row for row in rows}


@pytest.mark.asyncio
async def test_ca20_defeat_every_member_loses_own_xp(database, monkeypatch):
    road, actors, ids, encounter_id = await _prepare(
        database, monkeypatch, enemy_hp=10**6, player_hp=lambda _m: 1
    )
    async with database[1].begin() as session:
        for index, character in enumerate(
            (await session.scalars(select(Character).where(Character.id.in_(ids.values())))).all()
        ):
            character.xp = 40 + index
    before = {cid: c.xp for cid, c in (await _fallen(database, ids)).items()}
    encounter = await _play_until_done(database, road, actors, ids, encounter_id)
    assert encounter.status == "failed"
    for cid, row in (await _fallen(database, ids)).items():
        lost = -(-before[cid] // 10)  # 10%, arredondado para cima
        assert (row.xp, row.fallen_xp, row.level) == (before[cid] - lost, lost, 5)
        assert row.fallen_xp_scope_kind == "region" and row.fallen_xp_scope_id == REGION


@pytest.mark.asyncio
async def test_ca20_victory_only_alive_recover_fallen_member_untouched(database, monkeypatch):
    road, actors, ids, encounter_id = await _prepare(
        database, monkeypatch, enemy_hp=1
    )
    _enc, members, combat, active = await _load_hunt(database, encounter_id)
    downed = next(m for m in members if m.actor_key != active.actor_key)
    combat.fighters[downed.actor_key].hp = 0
    async with database[1].begin() as session:
        stored = await session.get(GroupHuntEncounter, encounter_id)
        stored.combat_snapshot = encode(combat)
        for cid in ids.values():
            row = await session.get(Character, cid)
            row.fallen_xp = 77
            row.fallen_xp_level = 5
            row.fallen_xp_scope_kind = "region"
            row.fallen_xp_scope_id = REGION
    encounter = await _play_until_done(database, road, actors, ids, encounter_id)
    assert encounter.status == "completed"
    rows = await _fallen(database, ids)
    assert rows[downed.character_id].fallen_xp == 77
    assert rows[active.character_id].fallen_xp == 0


@pytest.mark.asyncio
async def test_ca22_inactivity_expiry_counts_as_death_and_turn_timeout_does_not(
    database, monkeypatch
):
    road, actors, ids, encounter_id = await _prepare(database, monkeypatch)
    encounter, _members, _combat, active = await _load_hunt(database, encounter_id)
    # Estourar os 30 s/180 s do turno só passa a vez: nada de XP caído.
    assert await road.group_hunts.run_maintenance(now=encounter.deadline_at + timedelta(seconds=1))
    assert all(r.fallen_xp == 0 for r in (await _fallen(database, ids)).values())

    encounter, members, _combat, active = await _load_hunt(database, encounter_id)
    actor = _telegram_of(actors, ids, active.character_id)
    activity = await road.resume(actor)
    async with database[1].begin() as session:
        for row in (
            await session.scalars(
                select(GameActivity).where(
                    GameActivity.id.in_([m.game_activity_id for m in members])
                )
            )
        ).all():
            row.last_valid_action_at = datetime.now(UTC) - timedelta(minutes=31)
    await road.action(actor, active.game_activity_id, activity.state_version, "attack")
    rows = await _fallen(database, ids)
    assert all((r.xp, r.fallen_xp) == (36, 4) for r in rows.values())

    # CA23: repetir o callback não aplica nada duas vezes.
    await road.action(actor, active.game_activity_id, activity.state_version, "attack")
    rows_again = await _fallen(database, ids)
    assert all((r.xp, r.fallen_xp) == (36, 4) for r in rows_again.values())
    assert NAMES
