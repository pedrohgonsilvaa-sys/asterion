"""Braseiros e Masmorras achados no Desbravar do hub (decisão do autor 2026-12-02)."""

from types import SimpleNamespace

import pytest
from sqlalchemy import select

from asterion.domain.hub_discovery import (
    REGION_DISCOVERABLE_BRAZIERS,
    REGION_DISCOVERABLE_DUNGEONS,
    brazier_find_percent,
    dungeon_find_percent,
)
from asterion.infrastructure.db.models import Brazier, Character, Unlock
from tests.test_pvpve_integration import ACTORS, _seed_hunters

ACTOR = ACTORS[0]


def test_percentages_follow_the_author_decision():
    assert [brazier_find_percent(n) for n in (0, 1, 2, 3, 4)] == [3, 6, 10, 10, 10]
    assert [dungeon_find_percent(n) for n in (0, 1, 2)] == [2, 4, 4]


def test_each_region_has_four_braziers_and_two_dungeons():
    assert set(REGION_DISCOVERABLE_BRAZIERS) == set(REGION_DISCOVERABLE_DUNGEONS)
    assert all(len(v) == 4 for v in REGION_DISCOVERABLE_BRAZIERS.values())
    assert all(len(v) == 2 for v in REGION_DISCOVERABLE_DUNGEONS.values())


def _pin(monkeypatch, *, brazier: int, dungeon: int) -> None:
    """Fixa os percentuais e as rolagens (0 = acha, 99 = não acha)."""
    import asterion.application.road as road_module

    original = road_module._draw_int
    monkeypatch.setattr(road_module, "brazier_find_percent", brazier_find_percent)
    monkeypatch.setattr(road_module, "dungeon_find_percent", dungeon_find_percent)
    rolls = {"hub-brazier": brazier, "hub-dungeon": dungeon}
    monkeypatch.setattr(
        road_module,
        "_draw_int",
        lambda seed, purpose, modulo: rolls[purpose]
        if purpose in rolls
        else original(seed, purpose, modulo),
    )

    async def allowed(*args, **kwargs):
        return SimpleNamespace(allowed=True)

    monkeypatch.setattr(road_module, "acquire_action_slot", allowed)


async def _braziers(database, character_id):
    async with database[1]() as session:
        return set(
            (
                await session.scalars(
                    select(Brazier.brazier_id).where(Brazier.character_id == character_id)
                )
            ).all()
        )


async def _unlocks(database, character_id):
    async with database[1]() as session:
        return set(
            (
                await session.scalars(
                    select(Unlock.unlock_id).where(Unlock.character_id == character_id)
                )
            ).all()
        )


@pytest.mark.asyncio
async def test_desbravar_finds_brazier_and_dungeon_with_separate_rolls(database, monkeypatch):
    _pin(monkeypatch, brazier=0, dungeon=0)
    characters, road = await _seed_hunters(database, 1)
    before_b = await _braziers(database, characters[ACTOR])
    before_u = await _unlocks(database, characters[ACTOR])

    view = await road.explore(ACTOR)

    assert view is not None and view.result_id.startswith("explore.hub.")
    new_braziers = (await _braziers(database, characters[ACTOR])) - before_b
    new_unlocks = (await _unlocks(database, characters[ACTOR])) - before_u
    assert len(new_braziers) == 1
    assert new_braziers <= set(REGION_DISCOVERABLE_BRAZIERS["tdo"])
    assert len(new_unlocks) == 1
    assert "Braseiro" in view.result_text and "Masmorra" in view.result_text


@pytest.mark.asyncio
async def test_desbravar_without_a_winning_roll_finds_nothing(database, monkeypatch):
    _pin(monkeypatch, brazier=99, dungeon=99)
    characters, road = await _seed_hunters(database, 1)
    before_b = await _braziers(database, characters[ACTOR])

    view = await road.explore(ACTOR)

    assert view is not None
    assert not (view.result_id or "").startswith("explore.hub.")
    assert await _braziers(database, characters[ACTOR]) == before_b


@pytest.mark.asyncio
async def test_discovered_brazier_serves_for_rest(database, monkeypatch):
    _pin(monkeypatch, brazier=0, dungeon=99)
    characters, road = await _seed_hunters(database, 1)
    view = await road.explore(ACTOR)
    brazier_id = view.result_id.removeprefix("explore.hub.brazier.")
    await road.acknowledge_result(ACTOR, view.attempt_id)
    async with database[1].begin() as session:
        (await session.get(Character, characters[ACTOR])).stage = "menu:ready"

    rested = await road.rest(ACTOR, expected_brazier_id=brazier_id)

    assert rested is not None
    assert rested.hp == rested.max_hp

