"""v1.20: ajustes de telas do Desbravar pedidos pelo Pedro (2026-12-16)."""

from decimal import Decimal
from uuid import uuid4

from asterion.application.road import RoadView
from asterion.bot.road_ui import render_road
from asterion.domain.road import PLAYABLE_EXPLORATION_PROFILES, ROAD_LOCATION, RUINS_LOCATION


def _view(result_id, text, category="great_discovery", **extra):
    return RoadView(
        kind="exploration",
        character_id=uuid4(),
        location="Ruínas do Vigia",
        attempt_id=uuid4(),
        hp=Decimal(100),
        max_hp=Decimal(100),
        result_id=result_id,
        result_text=text,
        exploration_category=category,
        **extra,
    )


def test_system_words_do_not_appear_in_knowledge_narration():
    from asterion.application.road import HABITAT_KNOWN_TEXT, HABITAT_VAGUE_TEXT

    for text in (HABITAT_KNOWN_TEXT, HABITAT_VAGUE_TEXT):
        assert "Códice" not in text and "registrad" not in text
    texts = [
        r.text
        for p in PLAYABLE_EXPLORATION_PROFILES.values()
        for r in p.results
        if r.category == "knowledge"
    ]
    assert not [text for text in texts if "Códice" in text]
    estrada = {r.key for r in PLAYABLE_EXPLORATION_PROFILES[ROAD_LOCATION].results}
    ruinas = {r.key for r in PLAYABLE_EXPLORATION_PROFILES[RUINS_LOCATION].results}
    assert "sinais_margem" in estrada
    assert "marcas_patrulha" in ruinas


def test_hub_dungeon_screen_shows_xp_and_no_location_line():
    screen = render_road(
        _view(
            "explore.hub.dungeon.dungeon.tdo.galerias_vigia",
            "✨ XP · 20\n🗝️ Masmorra descoberta: Galerias do Vigia.",
        )
    )
    assert "✨ <code>20 XP</code>" in screen.text
    assert "🗝️ <code>Masmorra Descoberta</code>" in screen.text
    assert "Nv." not in screen.text
    assert "Descoberta</b>" not in screen.text


def test_codex_line_is_not_bold_and_defeat_has_no_damage_or_hp_label():
    defeat = render_road(
        _view(
            "explore.tdo.bosque.combat.cervo_escoriado",
            "Combate · Cervo Escoriado",
            category="combat",
            recovery_brazier="Refúgio do Ocaso",
            recovery_location="Refúgio do Ocaso",
            damage_dealt=40,
        )
    )
    assert "dano causado" not in defeat.text
    assert "HP" not in defeat.text
    event = render_road(
        _view(
            "explore.tdo.estrada.rastros_cinereos",
            "Texto.\n📖 <code>Códice Atualizado</code>",
            "knowledge",
        )
    )
    assert "<b><code>📖" not in event.text


def test_codex_only_event_still_shows_the_rewards_block():
    screen = render_road(
        _view(
            "explore.tdo.ruinas.estruturas_guarda",
            "Texto do achado.\n📖 <code>Códice Atualizado</code>",
            "great_discovery",
        )
    )
    assert "🎁 <b>Recompensas:</b>" in screen.text


def test_found_brazier_screens_have_no_name_line_and_rested_screen_has_recovery_text():
    from asterion.bot.road_ui import is_brazier_result, render_brazier_rested

    revisit = _view("explore.tdo.ruinas.braseiro", "Braseiro do Poente encontrado.")
    assert is_brazier_result(revisit)
    screen = render_road(revisit)
    assert "🎁" not in screen.text
    assert "🔥 <code>Braseiro do Poente</code>" not in screen.text
    rested = render_brazier_rested("tdo.brazier.poente", revisit)
    assert "As feridas se fecham" in rested.text
    assert [b.text for row in rested.keyboard.inline_keyboard for b in row] == [
        "⚔️ Desbravar",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]


def test_resource_title_is_recursos_encontrados():
    screen = render_road(
        _view("explore.tdo.estrada.ferro", "Narração.\n🪙 Coroas · 3", "resource")
    )
    assert "Recursos Encontrados" in screen.text


def test_brazier_screens_show_class_emoji_guild_tag_and_name():
    from dataclasses import replace

    from asterion.bot.road_ui import render_brazier_rested

    view = replace(
        _view("explore.tdo.ruinas.braseiro", "Braseiro do Poente encontrado."),
        name="Malethra",
        character_class="tecelao",
        guild_tag="ROS",
        hp=Decimal(66),
        max_hp=Decimal(66),
    )
    hub = replace(view, result_id="explore.hub.brazier.tdo.brazier.poente")
    screens = (
        render_road(view),
        render_road(hub),
        render_brazier_rested("tdo.brazier.poente", view),
    )
    for screen in screens:
        assert "[ROS] Malethra</b>\n❤️ <code>66/66</code>\n🟩" in screen.text
