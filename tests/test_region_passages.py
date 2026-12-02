"""Entrega 3: Passagens para outras Regiões (decisões do autor de 2026-11-29)."""

from types import SimpleNamespace

import pytest
from sqlalchemy import func, select

from asterion.domain.region_passage import (
    NEXT_REGION,
    PASSAGE_BRAZIER,
    PASSAGE_PERCENT,
    passage_text,
)
from asterion.domain.road import (
    ALTOS_ESCARPA_BRAZIER,
    CONFINS_MARCO_DUPLO_BRAZIER,
    NARETH_BRAZIER_HORIZONTE,
    VARZEAS_DIQUES_BRAZIER,
    VDE_GARGANTA_BRAZIER,
)
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    ExplorationAttempt,
    Quest,
    RegionPassage,
    Unlock,
    WorldState,
)
from tests.test_pvpve_integration import ACTORS, _seed_hunters

ACTOR = ACTORS[0]
REFUGE_BRAZIER = "tdo.brazier.refugio_do_ocaso"
VIGILIA_BRAZIER = "vde.brazier.vigilia_do_vale"


def test_passage_rules_follow_the_author_decision():
    assert PASSAGE_PERCENT == 5
    assert NEXT_REGION == {
        "tdo": "vde",
        "vde": "nareth",
        "nareth": "varzeas",
        "varzeas": "altos",
        "altos": "confins",
    }
    assert "confins" not in NEXT_REGION
    # Braseiro de chegada = o do 1º Local da Região seguinte.
    assert PASSAGE_BRAZIER == {
        "vde": VDE_GARGANTA_BRAZIER,
        "nareth": NARETH_BRAZIER_HORIZONTE,
        "varzeas": VARZEAS_DIQUES_BRAZIER,
        "altos": ALTOS_ESCARPA_BRAZIER,
        "confins": CONFINS_MARCO_DUPLO_BRAZIER,
    }
    assert passage_text("vde") == (
        "Uma trilha esquecida se abre diante de você. Do outro lado, Vales dos Enforcados "
        "espera — e não promete misericórdia. A Região foi liberada no Mapa."
    )


def _pin_passage_draw(monkeypatch, value: int) -> None:
    """Fixa a rolagem da Passagem em ``value`` (0–99) e mantém as demais rolagens."""
    import asterion.application.road as road_module

    original = road_module._draw_int
    monkeypatch.setattr(road_module, "REGION_PASSAGE_PERCENT", PASSAGE_PERCENT)
    monkeypatch.setattr(
        road_module,
        "_draw_int",
        lambda seed, purpose, modulo: value
        if purpose == "region-passage"
        else original(seed, purpose, modulo),
    )


def _no_throttle(monkeypatch) -> None:
    import asterion.application.road as road_module

    async def allowed(*args, **kwargs):
        return SimpleNamespace(allowed=True)

    monkeypatch.setattr(road_module, "acquire_action_slot", allowed)


async def _passages(database, character_id):
    async with database[1]() as session:
        return (
            await session.scalars(
                select(RegionPassage.region_key).where(
                    RegionPassage.character_id == character_id
                )
            )
        ).all()


async def _braziers(database, character_id):
    async with database[1]() as session:
        return set(
            (
                await session.scalars(
                    select(Brazier.brazier_id).where(Brazier.character_id == character_id)
                )
            ).all()
        )


async def _location(database, character_id):
    async with database[1]() as session:
        return (await session.get(WorldState, character_id)).location


@pytest.mark.asyncio
async def test_desbravar_finds_the_passage_on_a_roll_below_five_percent(database, monkeypatch):
    _pin_passage_draw(monkeypatch, 4)
    characters, road = await _seed_hunters(database, 1)
    character_id = characters[ACTOR]

    view = await road.explore(ACTOR)

    assert view is not None and view.kind == "exploration"
    assert view.result_text == passage_text("vde")
    assert view.result_id == "explore.passage.vde"
    assert await _passages(database, character_id) == ["vde"]
    # Braseiro de chegada concedido no Nv. 1, sem trava de nível.
    assert VDE_GARGANTA_BRAZIER in await _braziers(database, character_id)
    async with database[1]() as session:
        attempt = await session.scalar(
            select(ExplorationAttempt).where(ExplorationAttempt.character_id == character_id)
        )
        assert attempt.status == "completed"
        assert (await session.get(Character, character_id)).level == 1


@pytest.mark.asyncio
async def test_desbravar_misses_the_passage_on_a_roll_of_five_or_more(database, monkeypatch):
    _pin_passage_draw(monkeypatch, 5)
    characters, road = await _seed_hunters(database, 1)

    view = await road.explore(ACTOR)

    assert view is not None
    assert view.result_text != passage_text("vde")
    assert await _passages(database, characters[ACTOR]) == []
    assert VDE_GARGANTA_BRAZIER not in await _braziers(database, characters[ACTOR])


@pytest.mark.asyncio
async def test_found_passage_is_not_drawn_again(database, monkeypatch):
    _pin_passage_draw(monkeypatch, 0)
    _no_throttle(monkeypatch)
    characters, road = await _seed_hunters(database, 1)
    first = await road.explore(ACTOR)
    assert first.result_text == passage_text("vde")
    await road.acknowledge_result(ACTOR, first.attempt_id)

    second = await road.explore(ACTOR)

    assert second is not None
    assert second.result_text != passage_text("vde")
    async with database[1]() as session:
        assert (
            await session.scalar(
                select(func.count(RegionPassage.id)).where(
                    RegionPassage.character_id == characters[ACTOR]
                )
            )
            == 1
        )


@pytest.mark.asyncio
async def test_region_released_by_the_story_is_not_drawn(database, monkeypatch):
    _pin_passage_draw(monkeypatch, 0)
    characters, road = await _seed_hunters(database, 1)
    async with database[1].begin() as session:
        session.add(
            Quest(
                character_id=characters[ACTOR],
                quest_id="P7",
                title="P7",
                status="completed",
                step=1,
                content_version="test",
            )
        )

    view = await road.explore(ACTOR)

    assert view is not None and view.result_text != passage_text("vde")
    assert await _passages(database, characters[ACTOR]) == []


@pytest.mark.asyncio
async def test_confins_has_no_next_region_to_draw(database):
    from asterion.application.road import CONFINS_MARCHA_LABEL

    characters, road = await _seed_hunters(database, 1)
    async with database[1]() as session:
        character = await session.get(Character, characters[ACTOR])
        world = SimpleNamespace(location=CONFINS_MARCHA_LABEL)
        assert await road._region_passage_candidate(session, character, world) is None
        world = SimpleNamespace(location="Estrada das Cinzas")
        assert await road._region_passage_candidate(session, character, world) == "vde"


@pytest.mark.asyncio
async def test_passage_region_shows_on_the_map_and_story_stays_untouched(
    database, monkeypatch
):
    from asterion.application.road import VDE_GARGANTA

    _pin_passage_draw(monkeypatch, 0)
    characters, road = await _seed_hunters(database, 1)
    assert await road.passage_known_locations(ACTOR) == set()

    await road.explore(ACTOR)

    assert await road.passage_known_locations(ACTOR) == {VDE_GARGANTA}
    # A Passagem não conclui Missão nem grava Unlock de história.
    async with database[1]() as session:
        assert await session.scalar(
            select(Quest.id).where(
                Quest.character_id == characters[ACTOR], Quest.quest_id == "P7"
            )
        ) is None
        unlocks = set(
            (
                await session.scalars(
                    select(Unlock.unlock_id).where(Unlock.character_id == characters[ACTOR])
                )
            ).all()
        )
        assert unlocks == {"hunt_manual.estrada_das_cinzas"}


@pytest.mark.asyncio
async def test_map_teleports_to_the_passage_brazier_from_the_terras_do_ocaso(
    database, monkeypatch
):
    from asterion.application.road import REFUGE, VDE_GARGANTA

    _pin_passage_draw(monkeypatch, 0)
    characters, road = await _seed_hunters(database, 1)
    character_id = characters[ACTOR]
    found = await road.explore(ACTOR)
    await road.acknowledge_result(ACTOR, found.attempt_id)

    view = await road.travel_map_region(ACTOR, "vde")

    assert view is not None and view.location == VDE_GARGANTA
    assert await _location(database, character_id) == VDE_GARGANTA

    # E volta pelo Mapa para as Terras do Ocaso (Braseiro do Refúgio conhecido).
    async with database[1].begin() as session:
        session.add(Brazier(character_id=character_id, brazier_id=REFUGE_BRAZIER))
    back = await road.travel_map_region(ACTOR, "tdo")
    assert back is not None and back.location == REFUGE


@pytest.mark.asyncio
async def test_map_teleports_to_a_story_region_hub_from_the_terras_do_ocaso(database):
    from asterion.application.road import VDE_VIGILIA

    characters, road = await _seed_hunters(database, 1)
    character_id = characters[ACTOR]
    async with database[1].begin() as session:
        session.add_all(
            [
                Quest(
                    character_id=character_id,
                    quest_id="P7",
                    title="P7",
                    status="completed",
                    step=1,
                    content_version="test",
                ),
                Brazier(character_id=character_id, brazier_id=VDE_GARGANTA_BRAZIER),
                Brazier(character_id=character_id, brazier_id=VIGILIA_BRAZIER),
            ]
        )

    view = await road.travel_map_region(ACTOR, "vde")

    # O hub da Região (Vigília) vem antes do 1º Braseiro conhecido.
    assert view is not None and view.location == VDE_VIGILIA
    assert await _location(database, character_id) == VDE_VIGILIA


@pytest.mark.asyncio
async def test_map_refuses_a_region_released_by_neither_story_nor_passage(database):
    characters, road = await _seed_hunters(database, 1)
    character_id = characters[ACTOR]
    # Mesmo com o Braseiro conhecido, sem P7 nem Passagem a Região segue travada.
    async with database[1].begin() as session:
        session.add(Brazier(character_id=character_id, brazier_id=VDE_GARGANTA_BRAZIER))

    assert await road.travel_map_region(ACTOR, "vde") is None
    assert await road.travel_map_region(ACTOR, "nareth") is None
    assert await _location(database, character_id) == "Estrada das Cinzas"


@pytest.mark.asyncio
async def test_passage_brazier_only_skips_the_mission_lock_of_its_own_local(
    database, monkeypatch
):
    _pin_passage_draw(monkeypatch, 0)
    characters, road = await _seed_hunters(database, 1)
    character_id = characters[ACTOR]
    await road.explore(ACTOR)
    # Vigília conhecida, mas sem P7: só o Braseiro da Passagem passa.
    async with database[1].begin() as session:
        session.add(Brazier(character_id=character_id, brazier_id=VIGILIA_BRAZIER))
        character = await session.get(Character, character_id)
        world = await session.get(WorldState, character_id)
        assert await road._map_region_braziers(session, character, world, "vde") == [
            VDE_GARGANTA_BRAZIER
        ]


@pytest.mark.asyncio
async def test_passage_releases_desbravar_at_the_arrival_local_without_missions(
    database, monkeypatch
):
    from asterion.application.road import VDE_GARGANTA

    _pin_passage_draw(monkeypatch, 0)
    characters, road = await _seed_hunters(database, 1)
    found = await road.explore(ACTOR)
    await road.acknowledge_result(ACTOR, found.attempt_id)
    arrived = await road.travel_map_region(ACTOR, "vde")
    assert arrived is not None and arrived.location == VDE_GARGANTA
    assert arrived.explore_enabled is True

    # Sem rolagem de Passagem: Desbravar comum na Garganta, sem a P7.
    import asterion.application.road as road_module

    monkeypatch.setattr(road_module, "REGION_PASSAGE_PERCENT", 0)
    view = await road.explore(ACTOR)
    assert view is not None and view.kind in {"exploration", "combat"}
    async with database[1]() as session:
        assert await session.scalar(
            select(Quest.id).where(
                Quest.character_id == characters[ACTOR], Quest.quest_id == "P7"
            )
        ) is None


@pytest.mark.asyncio
async def test_arrival_local_without_passage_keeps_desbravar_locked(database):
    from asterion.application.road import VDE_GARGANTA

    characters, road = await _seed_hunters(database, 1)
    async with database[1].begin() as session:
        world = await session.get(WorldState, characters[ACTOR])
        world.location = VDE_GARGANTA
        world.region = "Vales dos Enforcados"

    assert await road.explore(ACTOR) is None
    view = await road.resume(ACTOR)
    assert view is None or not view.explore_enabled


@pytest.mark.asyncio
async def test_passage_chain_reaches_the_next_passage(database, monkeypatch):
    from asterion.application.road import NARETH_CAMPINAS_LABEL, VDE_GARGANTA

    _pin_passage_draw(monkeypatch, 0)
    characters, road = await _seed_hunters(database, 1)

    to_vde = await road.explore(ACTOR)
    assert to_vde.result_text == passage_text("vde")
    await road.acknowledge_result(ACTOR, to_vde.attempt_id)
    assert (await road.travel_map_region(ACTOR, "vde")).location == VDE_GARGANTA

    to_nareth = await road.explore(ACTOR)
    assert to_nareth.result_text == passage_text("nareth")
    await road.acknowledge_result(ACTOR, to_nareth.attempt_id)
    assert (await road.travel_map_region(ACTOR, "nareth")).location == NARETH_CAMPINAS_LABEL

    to_varzeas = await road.explore(ACTOR)
    assert to_varzeas.result_text == passage_text("varzeas")
    assert sorted(await _passages(database, characters[ACTOR])) == [
        "nareth",
        "varzeas",
        "vde",
    ]
    assert {VDE_GARGANTA_BRAZIER, NARETH_BRAZIER_HORIZONTE, VARZEAS_DIQUES_BRAZIER} <= (
        await _braziers(database, characters[ACTOR])
    )
