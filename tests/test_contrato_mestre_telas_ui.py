"""Contrato Mestre de Implementação das Telas UI v1.0.0: telas puras."""

from __future__ import annotations

from asterion.application.character_surfaces import KnowledgeView
from asterion.bot import map_ui
from asterion.bot.character_surfaces_ui import render_codex_category, render_codex_root
from asterion.bot.ui_format import identity


def _labels(screen) -> list[list[str]]:
    return [[button.text for button in row] for row in screen.keyboard.inline_keyboard]


def _callbacks(screen) -> list[str]:
    return [button.callback_data for row in screen.keyboard.inline_keyboard for button in row]


# ---- §4 Identidade -------------------------------------------------------------------


def test_identity_variants():
    full = identity(emoji="🏹", name="Oppan", level=1, legacy_level=1, guild_tag="CIN")
    assert full == (
        "🏹 <b>[CIN] Oppan</b> · <code>Nv. 1</code> · <code>Legado I</code>\n"
        "🎖️ <code>Caminhante das Cinzas</code>\n"
        "👘 <code>Viajante de Asterion</code>"
    )
    assert identity(emoji="🏹", name="Oppan", level=12).startswith(
        "🏹 <b>Oppan</b> · <code>Nv. 12</code>\n"
    )
    assert "Legado V" in identity(emoji="🏹", name="Oppan", level=1, legacy_level=5)
    assert "🎖️ <code>Aliado</code>" in identity(emoji="🏹", name="<x>", level=1, title="Aliado")
    assert "&lt;x&gt;" in identity(emoji="🏹", name="<x>", level=1)


# ---- §15 Mapa ------------------------------------------------------------------------


def test_map_root_lists_known_regions_and_returns_to_menu():
    screen = map_ui.render_map([("Terras do Ocaso", "tdo", "🌘")])
    assert screen.text.startswith("🗺️ <b>Mapa</b>\n\n<i>O mapa é um couro gasto")
    # Molde 28: Mapa sem Retornar, só 🏠 Menu Principal.
    assert _labels(screen) == [["🌘 Terras do Ocaso"], ["🏠 Menu Principal"]]
    # Decisão do autor 2026-11-29: tocar na Região teleporta até ela.
    assert _callbacks(screen) == ["world:map:go:tdo", "menu:back"]


# ---- §19 Missões ---------------------------------------------------------------------




# ---- §20 Códice ----------------------------------------------------------------------


def _knowledge() -> KnowledgeView:
    return KnowledgeView("vigia", (), (), (), frozenset())


def test_codex_root_has_seven_categories_and_no_counter():
    """Fase C3 §23: asset próprio, Crônicas e Bestiário lado a lado, Regiões no botão."""
    screen = render_codex_root(_knowledge())
    assert screen.image_key == "menu.codice"
    assert screen.text.startswith("<b>📖 Códice de Asterion</b>\n\n<i>Tudo o que você")
    assert _labels(screen) == [
        ["🌌 Mundo", "🗺️ Regiões"],
        ["👥 Povos", "👤 Figuras"],
        ["📜 História", "🌀 Mistérios"],
        ["📖 Crônicas", "🐾 Bestiário"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert _callbacks(screen)[-3:] == ["kb:b", "menu:back", "menu:back"]
    for forbidden in ("???", "%", "0/", "Nenhuma"):
        assert forbidden not in screen.text


def test_empty_codex_category_shows_only_description_and_back():
    screen = render_codex_category(_knowledge(), "mysteries")
    assert screen.text == (
        "<b>🌀 Mistérios e Fenômenos</b>\n\n<i>O que não tem explicação simples: fenômenos, "
        "sinais e verdades que você descobriu por conta própria.</i>"
    )
    assert _labels(screen) == [["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert _callbacks(screen) == ["kb:cd", "menu:back"]


# ---- Ajustes pós-validação: Armazém preserva a origem ---------------------------------


def test_warehouse_back_follows_its_origin():
    from uuid import uuid4

    from asterion.application.warehouse import WarehouseView
    from asterion.bot.refuge_ui import CB_WAREHOUSE
    from asterion.bot.warehouse_ui import render_warehouse

    assert CB_WAREHOUSE == "warehouse:root:refuge"
    for accessible in (True, False):
        view = WarehouseView("warehouse_root", uuid4(), accessible, "Refúgio do Ocaso", 60, 100)
        from_refuge = render_warehouse(view, back_to_refuge=True)
        assert _labels(from_refuge)[-1] == ["↩️ Retornar"]
        # Decisão do autor 2026-11-26 §4.2/§8.1: o Armazém fica no Mercado.
        assert _callbacks(from_refuge)[-1] == "mkt:root"
        from_inventory = render_warehouse(view)
        assert _labels(from_inventory)[-1] == ["↩️ Retornar"]
        assert _callbacks(from_inventory)[-1] == "inventory:root"
