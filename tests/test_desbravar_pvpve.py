"""Entrega 2b: o Desbravar é PvPvE na Região (decisões do autor de 2026-11-29)."""

from datetime import timedelta

import pytest
from sqlalchemy import select

from asterion.application.road import CAMARA
from asterion.infrastructure.db.models import PvpveQueue, WorldState
from tests.test_pvpve_integration import ACTORS, _collision_for, _seed_hunters


def test_pvpve_cooldowns_follow_the_author_decision():
    from asterion.application import pvpve

    assert pvpve.PVP_COOLDOWN == timedelta(minutes=2)
    assert pvpve.REMATCH_COOLDOWN == timedelta(minutes=5)
    assert pvpve.DOMAIN_COOLDOWN == timedelta(minutes=15)
    assert not hasattr(pvpve, "DESBRAVAR_MATCH_WINDOW")  # sem espera visível de 2 min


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

    # Um rival aguarda na fila manual (Caçada); o Desbravar de outro Local da mesma
    # Região (Câmara, com o perfil das Ruínas) cruza caminhos na hora.
    waiting = await road.start_hunt(ACTORS[0])
    assert waiting is not None and waiting.kind == "hunt_queue"

    second = await road.explore(ACTORS[1])
    assert second is not None and second.kind == "combat"
    assert second.combat_context == "pvpve"
    collision = await _collision_for(database, characters[ACTORS[0]])
    assert collision is not None and collision.status == "active"


@pytest.mark.asyncio
async def test_desbravar_without_rival_goes_straight_to_the_normal_fight(database, monkeypatch):
    import asterion.application.road as road_module

    monkeypatch.setattr(road_module, "DESBRAVAR_ENCOUNTER_PERCENT", 100)
    monkeypatch.setattr(
        road_module,
        "_explore_result",
        lambda *args: ("combat", "explore.tdo.estrada.combat.dog_cinereo", "Cão"),
    )
    characters, road = await _seed_hunters(database)

    view = await road.explore(ACTORS[0])

    # Sem rival: nada de fila, espera nem tela de matchmaking; segue a luta PvE normal.
    assert view is not None and view.kind == "combat"
    assert view.kind != "hunt_queue"
    assert view.combat_context != "pvpve"
    async with database[1]() as session:
        assert (
            await session.scalar(select(PvpveQueue).where(PvpveQueue.status == "waiting"))
        ) is None
        queues = (await session.scalars(select(PvpveQueue))).all()
        assert all(queue.status == "cancelled" for queue in queues)
    resumed = await road.resume(ACTORS[0])
    assert resumed is not None and resumed.kind == "combat"


def test_desbravar_never_renders_matchmaking_copy():
    from asterion.bot import road_ui

    source = open(road_ui.__file__, encoding="utf-8").read()
    assert "Desbravar · Trilha Aberta" not in source
    assert "_is_tdo_desbravar_combat" not in source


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
