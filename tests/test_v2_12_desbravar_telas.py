"""v2.12: emoji das Artes no combate, emoji dos Materiais e descoberta de Masmorra."""

from uuid import uuid4

from asterion.application.dungeons import DUNGEON_FAMILIES
from asterion.application.road import RUINS, RoadView
from asterion.bot.prologue_ui import art_label
from asterion.bot.road_ui import HUB_DUNGEON_DISCOVERY_TEXT, render_road
from asterion.domain.class_trials import TECELAO_ART_IDS, class_player_actions


def test_art_button_uses_art_type_emoji_not_generic_sparkle():
    arts = (TECELAO_ART_IDS["chama_tecida"], TECELAO_ART_IDS["veu_entrelacado"])
    actions = class_player_actions("tecelao", arts)
    chama = actions[arts[0]]
    veu = actions[arts[1]]
    assert art_label(chama.name, arts[0], chama).startswith("🌀 ")  # Efeito (queimadura)
    assert art_label(veu.name, arts[1], veu).startswith("✨ ")  # Suporte (Barreira)


def test_every_dungeon_has_its_own_discovery_text():
    assert set(HUB_DUNGEON_DISCOVERY_TEXT) == set(DUNGEON_FAMILIES)


def test_hub_dungeon_discovery_uses_dungeon_art_and_hides_hp():
    view = RoadView(
        "exploration",
        uuid4(),
        RUINS,
        attempt_id=uuid4(),
        hp=607,
        max_hp=609,
        result_id="explore.hub.dungeon.dungeon.tdo.galerias_vigia",
        result_text="🗝️ Masmorra descoberta: Galerias do Vigia.",
        exploration_category="great_discovery",
    )
    screen = render_road(view)
    assert screen.image_key == "dungeon.tdo.galerias_vigia"
    assert "Galerias do Vigia" in screen.text
    assert "HP" not in screen.text
    assert "607" not in screen.text


def test_generic_event_receipt_shows_material_emoji():
    view = RoadView(
        "exploration",
        uuid4(),
        RUINS,
        attempt_id=uuid4(),
        result_id="explore.tdo.ruinas.ferro",
        result_text=(
            "Ferro de Fuligem pode ser recolhido nas Ruínas.\n🪙 Coroas · 3\n"
            "📦 Ferro de Fuligem · 1"
        ),
        exploration_category="resource",
    )
    text = render_road(view).text
    assert "🧲 <code>1 Ferro de Fuligem</code>" in text
    assert "🎁 <b>Recompensas:</b>" in text
    assert "📦" not in text


def test_every_road_material_has_its_own_emoji():
    from asterion.application.road import MATERIAL_LABELS
    from asterion.domain.item_names import material_emoji

    assert [n for n in MATERIAL_LABELS.values() if material_emoji(n, "?") == "?"] == []


def test_generic_event_uses_standard_mold_with_local_art_and_buttons():
    view = RoadView(
        "exploration",
        uuid4(),
        RUINS,
        attempt_id=uuid4(),
        result_id="explore.tdo.ruinas.estruturas_guarda",
        result_text="Estruturas de guarda foram registradas.\n✨ XP · 12",
        exploration_category="knowledge",
    )
    screen = render_road(view)
    assert screen.image_key == "local:" + RUINS
    assert "<b>Conhecimento</b>" in screen.text
    assert "<i>Estruturas de guarda foram registradas.</i>" in screen.text
    assert "✨ <code>12 XP</code>" in screen.text
    labels = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert labels == ["⚔️ Desbravar", "↩️ Retornar", "🏠 Menu Principal"]


def test_desbravar_has_no_empty_atmospheric_or_narrative_events():
    from asterion.domain.road import PLAYABLE_EXPLORATION_PROFILES

    results = [r for p in PLAYABLE_EXPLORATION_PROFILES.values() for r in p.results]
    assert not [r for r in results if r.category == "atmospheric"]
    assert {r.result_id for r in results if r.category == "narrative"} == {
        "explore.tdo.estrada.luzes",
        "explore.tdo.charneca.vento_morto",
        "explore.vde.garganta.sinos_sem_maos",
        "explore.nareth.campinas.duas_medidas_mesma_estrada",
        "explore.nareth.canais.pedra_raspada",
        "explore.varzeas.diques.agua_sobe_sem_chuva",
        "explore.altos.escarpa.caderno_resgate_rasgado",
    }
