"""Menu Principal com ⚔️ Desbravar, menu Desbravar e evento ao tocar num Local.

Decisões fechadas do autor: Desbravar é o novo nome de Explorar; todos os Locais
nascem descobertos e clicáveis; Desbravar sorteia um Local descoberto, leva o personagem
até ele pelo hub e gera o evento do Local. A Câmara usa os eventos das Ruínas.
"""

import re

import pytest
from sqlalchemy import select

from asterion.application.road import BOSQUE, CAMARA, CHARNECA, REFUGE, ROAD, RUINS
from asterion.bot import refuge_ui
from asterion.bot.market_ui import render_root
from asterion.bot.world_ui import DESBRAVAR_LOCATIONS, refuge_menu_keyboard
from asterion.infrastructure.db.models import (
    Character,
    WorldState,
)


def _labels(markup):
    return [[button.text for button in row] for row in markup.inline_keyboard]


def test_main_menu_has_desbravar_and_no_removed_entries():
    rows = _labels(refuge_menu_keyboard(gift_available=True))
    assert rows == [
        ["🎁 Resgatar Dádiva Diária"],
        ["⛰️ Aventura", "🗺️ Mapa"],
        ["👤 Personagem", "🏪 Mercado"],
        ["🏟️ Arena", "🏰 Guilda"],
        ["🤝 Social", "📅 Calendário"],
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


def test_forge_left_market_and_lives_with_the_trainer():
    # Decisão do autor 2026-11-29: a Forja Pública sai do Mercado. Decisão do autor 2026-12-31:
    # ela fica com o treinador do refúgio, em todas as Regiões.
    callbacks = {
        b.text: b.callback_data for row in render_root(None).keyboard.inline_keyboard for b in row
    }
    assert "🔨 Forja Pública" not in callbacks
    assert "forge:root" not in callbacks.values()
    for region_key in ("tdo", *refuge_ui.REFUGES):
        screen = refuge_ui.render_darian(region_key=region_key)
        buttons = [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]
        assert "forge:root" in buttons
        assert "forja" in screen.text.lower()
        done = frozenset({"weapons", "armor"})
        for args in ((), (done,), (done | {"shield"}, True)):
            text = refuge_ui.render_darian(*args, region_key=region_key, professions=True).text
            assert len(re.sub("<[^>]+>", "", text)) <= 1024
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
        ["🌘 Refúgio do Ocaso"],
        ["🏠 Menu Principal"],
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












def test_market_menu_without_forja():
    rows = [[b.text for b in row] for row in render_root(None).keyboard.inline_keyboard]
    assert rows == [
        ["🔎 Lojas"],
        ["🏪 Loja Pessoal"],
        ["🤝 Negociação"],
        ["📜 Encomendas"],
        ["🏠 Menu Principal"],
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
            # Nivel 60 alcanca todo o pool (§2.3: unlock <= jogador + 2).
            assert eligible_creature_weights(profile, 60) == profile.creature_weights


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




