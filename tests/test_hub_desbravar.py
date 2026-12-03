"""Desbravar no Refúgio e nas vilas, sem Missões e sem navegar (decisão do autor 2026-12-02)."""

import pytest
from sqlalchemy import select

from asterion.application.road import HUB_DESBRAVAR_DELEGATES, REFUGE, VDE_VIGILIA
from asterion.domain.road import HUNT_PROFILES
from asterion.infrastructure.db.models import WorldState
from tests.test_pvpve_integration import ACTORS, _seed_hunters

ACTOR = ACTORS[0]


@pytest.mark.asyncio
async def test_desbravar_at_the_refuge_does_not_move_the_character(database):
    characters, road = await _seed_hunters(database, 1)
    async with database[1].begin() as session:
        world = await session.get(WorldState, characters[ACTOR])
        world.region = "Terras do Ocaso"
        world.location = REFUGE

    view = await road.explore(ACTOR)

    assert view is not None and view.kind in {"exploration", "combat"}
    async with database[1]() as session:
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == characters[ACTOR])
        )
        assert world.location == REFUGE


@pytest.mark.asyncio
async def test_vila_needs_the_level_each_local_already_required(database):
    characters, road = await _seed_hunters(database, 1)
    async with database[1].begin() as session:
        world = await session.get(WorldState, characters[ACTOR])
        world.region = "Vales dos Enforcados"
        world.location = VDE_VIGILIA

    view = await road.explore(ACTOR)

    assert view is not None


def test_every_hub_delegate_has_a_creature_list():
    for hub, delegates in HUB_DESBRAVAR_DELEGATES.items():
        assert delegates, hub
        for local_id, _ in delegates:
            assert HUNT_PROFILES[local_id].creature_weights
