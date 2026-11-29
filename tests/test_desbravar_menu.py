"""Menu Principal com ⛰️ Desbravar, menu Desbravar e evento ao tocar num Local.

Decisões fechadas do autor: Desbravar é o novo nome de Explorar; todos os Locais
nascem descobertos e clicáveis; tocar num Local leva o personagem até ele pelo hub e
gera o evento do Local (Desbravar canônico). A Câmara do Poente ainda não tem evento.
"""

import pytest
from sqlalchemy import func, select

from asterion.application.road import BOSQUE, CAMARA, CHARNECA, REFUGE, ROAD, RUINS
from asterion.application.tdo_explore import CAMARA_CODEX_ENTRY, discover_all_locations
from asterion.bot import refuge_ui
from asterion.bot.market_ui import render_root
from asterion.bot.world_ui import (
    DESBRAVAR_LOCAL_BY_KEY,
    refuge_menu_keyboard,
    render_desbravar,
)
from asterion.domain.tdo_explore import EXPLORE_TARGETS
from asterion.infrastructure.db.models import (
    Character,
    CodexEntry,
    ExplorationAttempt,
    LocationDiscovery,
    WorldState,
)
from tests.test_creation_ui import callback_update
from tests.test_road_integration import _seed_road
from tests.test_tdo_refuge_menu_principal import _callbacks, _feed, _set_state


def _labels(markup):
    return [[button.text for button in row] for row in markup.inline_keyboard]


def test_main_menu_has_desbravar_and_no_removed_entries():
    rows = _labels(refuge_menu_keyboard(gift_available=True))
    assert rows == [
        ["✨ Resgatar Dádiva Diária"],
        ["⚔️ Aventura", "🗺️ Mapa"],
        ["👤 Personagem", "🏪 Mercado"],
        ["🏟️ Arena", "🏰 Guilda"],
        ["🌌 Eventos", "📖 Códice"],
        ["🏆 Classificação", "🎁 Benefícios"],
        ["🌐 Comunidade", "⚙️ Configurações"],
    ]
    everything = " ".join(label for row in rows for label in row)
    for gone in ("Explorar", "Desbravar", "Refúgio", "Caçadas", "Masmorras", "Forja"):
        assert gone not in everything
    callbacks = {
        b.text: b.callback_data
        for row in refuge_menu_keyboard(gift_available=False).inline_keyboard
        for b in row
    }
    assert callbacks["⚔️ Aventura"] == "adv:hub"
    assert callbacks["🗺️ Mapa"] == "world:map"


def test_forge_moved_from_market_to_torren_in_refuge():
    # Decisão do autor 2026-11-29: a Forja Pública sai do Mercado e é o Torren, no Refúgio.
    callbacks = {
        b.text: b.callback_data for row in render_root(None).keyboard.inline_keyboard for b in row
    }
    assert "🔨 Forja Pública" not in callbacks
    assert "forge:root" not in callbacks.values()
    assert refuge_ui.render_torren().keyboard.inline_keyboard[0][0].callback_data == "forge:root"
    # Decisão do autor 2026-11-29: Ofícios e Armazém saem do Mercado.
    assert "craft:root" not in callbacks.values()
    assert "warehouse:root:market" not in callbacks.values()


@pytest.mark.parametrize("region_key", ["tdo", "vde", "nareth", "varzeas", "altos", "confins"])
def test_adventure_and_desbravar_use_the_current_region_map(region_key):
    """MD Menu/Aventura §3, §4 e §6: a imagem é o mapa da Região atual, nunca fixa."""
    from asterion.bot.asset_catalog import build_asset_images
    from asterion.bot.world_ui import render_adventure

    assert render_adventure(region_key).image_key == f"region.{region_key}"
    assert render_desbravar(region_key).image_key == f"region.{region_key}"
    assert build_asset_images(()).get(f"region.{region_key}"), region_key


def test_desbravar_menu_layout_and_text():
    screen = render_desbravar()
    assert screen.text.startswith("<b>⛰️ Desbravar</b>\n\n<i>As Terras do Ocaso se estendem")
    assert screen.text.endswith("uma ameaça à espreita.</i>")
    assert _labels(screen.keyboard) == [
        ["🌒 Refúgio do Ocaso"],
        ["🔥 Estrada das Cinzas"],
        ["🌑 Charneca da Fuligem"],
        ["🌲 Bosque Calcinado"],
        ["🏚️ Ruínas do Vigia"],
        ["🕯️ Câmara do Poente"],
        ["↩️ Retornar"],
    ]
    data = [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]
    assert data[0] == "refuge:local"
    assert data[-1] == "adv:hub"
    assert "Caçada" not in screen.text + " ".join(
        b.text for row in screen.keyboard.inline_keyboard for b in row
    )
    assert DESBRAVAR_LOCAL_BY_KEY == {
        "road": ROAD, "charneca": CHARNECA, "bosque": BOSQUE, "ruinas": RUINS, "camara": CAMARA
    }


async def _location(sessions, actor) -> str:
    async with sessions() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        return (await session.get(WorldState, character.id)).location


async def _ready(database, actor):
    actor, road = await _seed_road(database, actor=actor)
    sessions = database[1]
    await _set_state(sessions, actor, region="Terras do Ocaso", location=REFUGE)
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        await discover_all_locations(session, character.id)
    return actor, road, sessions


@pytest.mark.asyncio
async def test_discover_all_locations_is_idempotent_and_records_the_camara(database):
    actor, _road, sessions = await _ready(database, 894501)
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        await discover_all_locations(session, character.id)
    async with sessions() as session:
        found = set(
            (
                await session.scalars(
                    select(LocationDiscovery.location_id).where(
                        LocationDiscovery.character_id == character.id
                    )
                )
            ).all()
        )
        codex = await session.scalar(
            select(func.count(CodexEntry.id)).where(
                CodexEntry.character_id == character.id, CodexEntry.entry_id == CAMARA_CODEX_ENTRY
            )
        )
    assert {target.location_id for target in EXPLORE_TARGETS} <= found
    assert codex == 1


@pytest.mark.asyncio
async def test_desbravar_entry_opens_the_menu_without_moving(database):
    actor, road, sessions = await _ready(database, 894502)
    screen = await _feed(sessions, road, actor, callback_update("tdo:explore", actor=actor))
    assert "⛰️ Desbravar" in screen.text
    assert "tdo:desb:charneca" in _callbacks(screen)
    assert await _location(sessions, actor) == REFUGE


@pytest.mark.asyncio
async def test_touching_a_local_travels_there_and_generates_its_event(database):
    actor, road, sessions = await _ready(database, 894503)
    await _feed(sessions, road, actor, callback_update("tdo:desb:charneca", actor=actor))
    assert await _location(sessions, actor) == CHARNECA
    async with sessions() as session:
        attempts = await session.scalar(select(func.count(ExplorationAttempt.id)))
    assert attempts == 1


@pytest.mark.asyncio
async def test_from_another_local_the_trip_goes_through_the_hub(database):
    actor, road, sessions = await _ready(database, 894504)
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        (await session.get(WorldState, character.id)).location = CHARNECA
    await _feed(sessions, road, actor, callback_update("tdo:desb:bosque", actor=actor))
    assert await _location(sessions, actor) == BOSQUE


@pytest.mark.asyncio
async def test_camara_desbrava_with_the_ruins_monsters_and_events(database):
    """Decisão do autor 2026-11-29: a Câmara usa os monstros e eventos das Ruínas."""
    from asterion.domain.road import RUINS_LOCATION

    actor, road, sessions = await _ready(database, 894505)
    await _feed(sessions, road, actor, callback_update("tdo:desb:camara", actor=actor))
    assert await _location(sessions, actor) == CAMARA
    async with sessions() as session:
        local_ids = (await session.scalars(select(ExplorationAttempt.local_id))).all()
    assert local_ids == [RUINS_LOCATION]


def test_market_menu_without_forja():
    rows = [[b.text for b in row] for row in render_root(None).keyboard.inline_keyboard]
    assert rows == [
        ["🔎 Lojas do Mercado"],
        ["🏪 Loja Pessoal"],
        ["🤝 Negociação"],
        ["↩️ Retornar"],
    ]


def test_desbravar_draws_combat_70_percent_keeping_the_other_proportions():
    """Decisão do autor 2026-11-29: luta 70%; o resto mantém 8:22:15:10:20."""
    from asterion.domain.road import EXPLORATION_CATEGORY_WEIGHTS

    total = sum(EXPLORATION_CATEGORY_WEIGHTS.values())
    assert EXPLORATION_CATEGORY_WEIGHTS["combat"] * 100 == 70 * total
    others = {k: v for k, v in EXPLORATION_CATEGORY_WEIGHTS.items() if k != "combat"}
    old = {
        "great_discovery": 8, "knowledge": 22, "narrative": 15, "resource": 10, "atmospheric": 20
    }
    assert {k: v * 75 for k, v in others.items()} == {k: v * 300 for k, v in old.items()}


def test_desbravar_combat_pool_is_the_full_local_creature_table():
    """Toda criatura do Local (alfas e elites incluídos) pode sair no Desbravar Solo TDO."""
    from asterion.domain.road import HUNT_PROFILES, eligible_creature_weights, is_tdo_hunt_local

    for local_id, profile in HUNT_PROFILES.items():
        if is_tdo_hunt_local(local_id):
            assert eligible_creature_weights(profile, 1) == profile.creature_weights


def test_desbravar_combat_result_returns_to_the_desbravar_menu():
    from uuid import uuid4

    from asterion.application.road import RoadView
    from asterion.bot.road_ui import render_road

    attempt = uuid4()
    for recovery in (None, "Braseiro do Vento Morto"):
        view = RoadView(
            "exploration",
            uuid4(),
            CHARNECA,
            attempt_id=attempt,
            result_text="Combate · Cão Cinéreo",
            exploration_category="combat",
            recovery_brazier=recovery,
            recovery_location=REFUGE if recovery else None,
        )
        buttons = [b for row in render_road(view).keyboard.inline_keyboard for b in row]
        assert [(b.text, b.callback_data) for b in buttons] == [
            ("← Desbravar", f"tdo:explore:ack:{attempt.hex}")
        ]
