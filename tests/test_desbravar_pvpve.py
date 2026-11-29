"""Entrega 2b: o Desbravar é PvPvE na Região (decisões do autor de 2026-11-29)."""

from datetime import timedelta

import pytest
from sqlalchemy import select

from asterion.application.road import CAMARA
from asterion.infrastructure.db.models import PvpveQueue, WorldState
from tests.test_pvpve_integration import ACTORS, _collision_for, _seed_hunters


def test_pvpve_cooldowns_and_desbravar_window_follow_the_author_decision():
    from asterion.application import pvpve

    assert pvpve.PVP_COOLDOWN == timedelta(minutes=2)
    assert pvpve.REMATCH_COOLDOWN == timedelta(minutes=5)
    assert pvpve.DOMAIN_COOLDOWN == timedelta(minutes=15)
    assert pvpve.DESBRAVAR_MATCH_WINDOW == timedelta(minutes=2)


def test_desbravar_encounter_chance_is_half_of_the_fights():
    import asterion.application.road as road_module

    # O conftest zera a chance nos testes; o valor do jogo é 50%.
    assert "DESBRAVAR_ENCOUNTER_PERCENT = 50" in open(
        road_module.__file__, encoding="utf-8"
    ).read()


def test_region_locals_group_the_whole_region():
    from asterion.application.pvpve import _region_local_ids
    from asterion.domain.road import (
        BOSQUE_LOCATION,
        CHARNECA_LOCATION,
        ROAD_LOCATION,
        RUINS_LOCATION,
        VDE_GARGANTA_LOCATION,
    )

    tdo = set(_region_local_ids(CHARNECA_LOCATION))
    assert {ROAD_LOCATION, CHARNECA_LOCATION, BOSQUE_LOCATION, RUINS_LOCATION} <= tdo
    assert VDE_GARGANTA_LOCATION not in tdo


@pytest.mark.asyncio
async def test_desbravar_in_different_locals_of_the_region_cross_paths(database, monkeypatch):
    import asterion.application.road as road_module

    monkeypatch.setattr(road_module, "DESBRAVAR_ENCOUNTER_PERCENT", 100)
    monkeypatch.setattr(
        road_module,
        "_explore_result",
        lambda *args: ("combat", "explore.tdo.estrada.combat.dog_cinereo", "Cão"),
    )
    characters, road = await _seed_hunters(database)
    async with database[1].begin() as session:
        (await session.get(WorldState, characters[ACTORS[1]])).location = CAMARA

    first = await road.explore(ACTORS[0])
    assert first is not None and first.kind == "hunt_queue"
    async with database[1]() as session:
        queue = await session.scalar(select(PvpveQueue))
        assert queue.source_type == "manual"
        assert queue.expires_at - queue.created_at == timedelta(minutes=2)

    # Outro Local da mesma Região (Câmara, com o perfil das Ruínas): caminhos cruzam.
    second = await road.explore(ACTORS[1])
    assert second is not None and second.kind == "combat"
    assert second.combat_context == "pvpve"
    collision = await _collision_for(database, characters[ACTORS[0]])
    assert collision is not None and collision.status == "active"


@pytest.mark.asyncio
async def test_desbravar_without_encounter_roll_stays_a_plain_exploration_fight(
    database, monkeypatch
):
    import asterion.application.road as road_module

    monkeypatch.setattr(
        road_module,
        "_explore_result",
        lambda *args: ("combat", "explore.tdo.estrada.combat.dog_cinereo", "Cão"),
    )
    _, road = await _seed_hunters(database)
    view = await road.explore(ACTORS[0])
    assert view is not None and view.kind == "combat"
    assert view.combat_context != "pvpve"
    async with database[1]() as session:
        assert await session.scalar(select(PvpveQueue)) is None
