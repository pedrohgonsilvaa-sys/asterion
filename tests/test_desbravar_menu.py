"""Menu Principal com ⚔️ Desbravar, menu Desbravar e evento ao tocar num Local.

Decisões fechadas do autor: Desbravar é o novo nome de Explorar; todos os Locais
nascem descobertos e clicáveis; Desbravar sorteia um Local descoberto, leva o personagem
até ele pelo hub e gera o evento do Local. A Câmara usa os eventos das Ruínas.
"""

import pytest
from sqlalchemy import func, select

from asterion.application.road import BOSQUE, CAMARA, CHARNECA, REFUGE, ROAD, RUINS
from asterion.application.tdo_explore import CAMARA_CODEX_ENTRY, discover_all_locations
from asterion.bot import refuge_ui
from asterion.bot.market_ui import render_root
from asterion.bot.world_ui import DESBRAVAR_LOCATIONS, refuge_menu_keyboard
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
from tests.test_tdo_refuge_menu_principal import _feed, _set_state


def _labels(markup):
    return [[button.text for button in row] for row in markup.inline_keyboard]


def test_main_menu_has_desbravar_and_no_removed_entries():
    rows = _labels(refuge_menu_keyboard(gift_available=True))
    assert rows == [
        ["✨ Resgatar Dádiva Diária"],
        ["⛰️ Aventura", "🗺️ Mapa"],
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
    assert callbacks["⛰️ Aventura"] == "adv:hub"
    assert callbacks["🗺️ Mapa"] == "world:map"


def test_forge_left_market_and_is_not_in_refuge():
    # Decisão do autor 2026-11-29: a Forja Pública sai do Mercado. Decisão do autor 2026-12-02:
    # o Torren saiu do Refúgio e o botão da Forja Pública também.
    callbacks = {
        b.text: b.callback_data for row in render_root(None).keyboard.inline_keyboard for b in row
    }
    assert "🔨 Forja Pública" not in callbacks
    assert "forge:root" not in callbacks.values()
    refuge_rows = refuge_ui.render_refuge_local().keyboard.inline_keyboard
    refuge_callbacks = {b.callback_data for row in refuge_rows for b in row}
    assert "forge:root" not in refuge_callbacks
    # Decisão do autor 2026-11-29: Ofícios e Armazém saem do Mercado.
    assert "craft:root" not in callbacks.values()
    assert "warehouse:root:market" not in callbacks.values()


@pytest.mark.parametrize("region_key", ["tdo", "vde", "nareth", "varzeas", "altos", "confins"])
def test_adventure_uses_the_current_region_map(region_key):
    """MD Menu/Aventura §3, §4 e §6: a imagem é o mapa da Região atual, nunca fixa."""
    from asterion.bot.asset_catalog import build_asset_images
    from asterion.bot.world_ui import render_adventure

    assert render_adventure(region_key).image_key == f"region.{region_key}"
    assert build_asset_images(()).get(f"region.{region_key}"), region_key


def test_adventure_menu_has_desbravar_masmorras_and_refugio():
    """Decisão do autor 2026-11-29 (Entrega 2c): sem botões de Local."""
    from asterion.bot.world_ui import render_adventure

    screen = render_adventure()
    assert _labels(screen.keyboard) == [
        ["⚔️ Desbravar"],
        ["🗝️ Masmorras"],
        ["🌒 Refúgio do Ocaso"],
        ["↩️ Retornar"],
    ]
    data = [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]
    assert data == ["tdo:explore", "dungeon:known", "refuge:local", "menu:back"]
    assert DESBRAVAR_LOCATIONS == (ROAD, CHARNECA, BOSQUE, RUINS, CAMARA)


class _Pick:
    def __init__(self, label):
        self.label = label

    def choice(self, pool):
        assert self.label in pool
        return self.label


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
async def test_desbravar_draws_a_discovered_local_travels_and_generates_its_event(
    database, monkeypatch
):
    monkeypatch.setattr("asterion.bot.world_handlers.DESBRAVAR_RANDOM", _Pick(CHARNECA))
    actor, road, sessions = await _ready(database, 894503)
    await _feed(sessions, road, actor, callback_update("tdo:explore", actor=actor))
    assert await _location(sessions, actor) == CHARNECA
    async with sessions() as session:
        attempts = await session.scalar(select(func.count(ExplorationAttempt.id)))
    assert attempts == 1


@pytest.mark.asyncio
async def test_from_another_local_the_trip_goes_through_the_hub(database, monkeypatch):
    monkeypatch.setattr("asterion.bot.world_handlers.DESBRAVAR_RANDOM", _Pick(BOSQUE))
    actor, road, sessions = await _ready(database, 894504)
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        (await session.get(WorldState, character.id)).location = CHARNECA
    await _feed(sessions, road, actor, callback_update("tdo:explore", actor=actor))
    assert await _location(sessions, actor) == BOSQUE


@pytest.mark.asyncio
async def test_camara_desbrava_with_the_ruins_monsters_and_events(database, monkeypatch):
    """Decisão do autor 2026-11-29: a Câmara usa os monstros e eventos das Ruínas."""
    from asterion.domain.road import RUINS_LOCATION

    monkeypatch.setattr("asterion.bot.world_handlers.DESBRAVAR_RANDOM", _Pick(CAMARA))
    actor, road, sessions = await _ready(database, 894505)
    await _feed(sessions, road, actor, callback_update("tdo:explore", actor=actor))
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


def test_desbravar_combat_result_returns_to_the_adventure_menu():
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
        if recovery is None:
            # Vitória: molde global (sem recibo cru).
            assert [(b.text, b.callback_data) for b in buttons] == [
                ("⚔️ Desbravar", "tdo:explore"),
                ("↩️ Retornar", "tdo:explore:back"),
                ("🏠 Menu Principal", "menu:back"),
            ]
        else:
            # Derrota: Descansar primeiro, depois só Menu Principal.
            assert buttons[0].text == "🔥 Descansar"
            assert buttons[0].callback_data.startswith("world:rest:")
            assert [(b.text, b.callback_data) for b in buttons[1:]] == [
                ("🏠 Menu Principal", "menu:back"),
            ]


@pytest.mark.asyncio
async def test_refuge_from_the_adventure_moves_to_the_hub_and_never_shows_the_old_local(
    database,
):
    # Caminho obsoleto removido: depois de um Desbravar o personagem fica no Local
    # sorteado; o botão do Refúgio na Aventura leva ao hub, não à tela de Local.
    actor, road, sessions = await _ready(database, 894531)
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        (await session.get(WorldState, character.id)).location = CHARNECA
    screen = await _feed(sessions, road, actor, callback_update("refuge:local", actor=actor))
    assert await _location(sessions, actor) == REFUGE
    assert "Refúgio do Ocaso" in screen.text
    assert "Local Atual" not in screen.text and "Charneca da Fuligem" not in screen.text


@pytest.mark.asyncio
async def test_result_return_button_opens_the_adventure_menu(database):
    actor, road, sessions = await _ready(database, 894532)
    screen = await _feed(sessions, road, actor, callback_update("tdo:explore:back", actor=actor))
    data = [b.callback_data for row in screen.reply_markup.inline_keyboard for b in row]
    assert data == ["tdo:explore", "dungeon:known", "refuge:local", "menu:back"]
