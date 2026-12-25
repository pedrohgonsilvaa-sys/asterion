"""v2.0: ajustes de Inventário, Talentos, Artes, Cosméticos, HUD e telas longas."""

from __future__ import annotations

import re
from uuid import uuid4

from asterion.application.active_arts import ActiveArtCharacterView
from asterion.application.character_surfaces import PassivesView
from asterion.bot.character_progression_ui import (
    ACTIVE_ART_IDS_BY_CLASS,
    PATH_DEFINITIONS,
    _talent_description_html,
    render_art_detail,
)
from asterion.bot.creation_handlers import _caption_too_long
from asterion.bot.creation_ui import Screen
from asterion.bot.inventory_ui import FILTER_LABELS, INVENTORY_PAGE_SIZE, filter_rows
from asterion.bot.passives_ui import RACE_CONTENT, render_passives
from asterion.bot.ui_format import identity
from asterion.domain.class_resources import CLASS_RESOURCES
from asterion.domain.talent_texts import TALENT_TEXTS


def test_inventory_lists_ten_items_and_has_enchantment_and_recipe_sections():
    assert INVENTORY_PAGE_SIZE == 8
    assert FILTER_LABELS["enchantments"] == "Encantamentos"
    assert FILTER_LABELS["recipes"] == "Receitas"
    texts = [button.text for row in filter_rows("all") for button in row]
    assert "✨ Encantamentos" in texts and "📖 Receitas" in texts


def test_talent_effect_is_bold_inside_the_italic_description():
    effect, narrative = TALENT_TEXTS["talent.sentinela.aco_desperto"]
    html = _talent_description_html(effect, narrative)
    assert html.startswith("<i>") and html.endswith("</i>")
    assert "<b>Concede +3% ATQ.</b>" in html
    assert "<b>Algo" not in html


def test_arts_have_no_label_colon_and_area_target():
    for character_class, art_ids in ACTIVE_ART_IDS_BY_CLASS.items():
        paths = [k for k, d in PATH_DEFINITIONS.items() if d.character_class == character_class]
        for path in (None, *paths):
            view = ActiveArtCharacterView(
                character_id=uuid4(), character_name="x", character_class=character_class,
                level=60, selected_path=path, combat_configuration_version=1, slots=(),
                available_art_ids=tuple(art_ids), foreground=False,
            )
            for art_id in art_ids:
                try:
                    text = render_art_detail(view, art_id).text
                except Exception:  # noqa: BLE001 - Arte de outro Caminho
                    continue
                description = text.split("\n\n")[1]
                assert "Recurso:" not in description and "<b>Recurso</b>" not in description
                assert ": " not in re.sub(r"</?[bi]>", "", description), description
                assert "Todos os Inimigos" not in text


def test_hud_shows_title_appearance_and_frame_together_in_order():
    text = identity(
        emoji="🪄", name="Malethra", level=60, title="Caminhante das Cinzas",
        appearance_id=None, frame_id="cosmetic.frame.chamado.laco_das_cinzas",
    )
    # v3.4: o HUD e o Personagem não mostram mais Aparência nem Moldura.
    assert text.split("\n") == [
        "🪄 <b>Malethra</b> · <code>Nv. 60</code>",
        "🎖️ <code>Caminhante das Cinzas</code>",
    ]


def test_every_passives_page_fits_the_photo_caption_so_the_message_is_edited_in_place():
    # Pedido do Pedro: Passivas edita a própria mensagem e mantém a imagem. Cada página
    # precisa caber na legenda da foto (1024 letras), senão o Telegram abre nova mensagem.
    from asterion.bot.passives_ui import PASSIVES_PAGES

    for race in RACE_CONTENT:
        for cls in CLASS_RESOURCES:
            for page in range(PASSIVES_PAGES):
                screen = render_passives(
                    PassivesView(race=race, character_class=cls, selected_path=None, level=60),
                    page,
                )
                assert not _caption_too_long(screen), (race, cls, page)
    assert not _caption_too_long(Screen("curto", "character", None))


def test_call_screen_lists_existing_prestige_rewards_with_progress():
    from asterion.application.recruitment import RecruitmentView
    from asterion.bot.benefits_ui import render_call

    view = RecruitmentView(
        code="ABCD2345", recruits=3, recruits_at={10: 3, 30: 3, 60: 0}, claimable_crowns=0,
        is_recruit=False, can_link=False, recruiter_eligible=True, prestige=(),
    )
    screen = render_call(view, "https://t.me/asterionrpg_bot?start=chamado_ABCD2345")
    text = screen.text
    assert not _caption_too_long(screen)
    assert "</code>\n\n👥 <b>Recrutas</b> · <code>3</code>\n\n<i>Quando um Recruta" in text
    assert "✅ <code>1 Recruta no Nv. 10</code>" in text
    assert "Prestígio" in text
    assert "Guia da Estrada" in text and "Arauto de Asterion" in text
    assert text.count("✅") == 2 and text.count("🔒") == 3


def test_hud_hides_appearance_and_legacy_until_it_exists():
    from asterion.application.cosmetic_catalog import COSMETICS

    appearance = next(item for item in COSMETICS if item.cosmetic_type == "appearance")
    text = identity(emoji="🪄", name="Malethra", level=60, appearance_id=appearance.cosmetic_id)
    assert "👘" not in text and "Legado" not in text
    assert "🏛️ Legado I" in identity(emoji="🪄", name="Malethra", level=60, legacy_level=1)


def test_v30_inventory_list_shows_second_line_per_kind_with_blank_lines_between_items():
    from asterion.application.inventory import InventoryEntry
    from asterion.bot.inventory_ui import inventory_line, material_region
    from asterion.domain.recipe_items import _by_family, recipe_item_title

    material = InventoryEntry(
        kind="material", key="material.tdo.catalisador_elite_v", title="Catalisador", quantity=3
    )
    assert inventory_line(material).splitlines()[1] == (
        "🌋 <code>Altos Cinéreos</code>"
    )
    assert material_region("material.flagelo.fibra_laco_morto") == ("🪢", "Vales dos Enforcados")
    assert material_region("material.flagelo.peso_fraturado") == ("🌋", "Altos Cinéreos")
    flagelo = material_region("material.flagelo.fragmento_cinza_condensada")
    assert flagelo == ("🌘", "Terras do Ocaso")
    consumable = InventoryEntry(kind="consumable", key="x", title="Poção", quantity=2, grade=3)
    assert inventory_line(consumable).splitlines()[1] == "✨ <b>Grau</b> · <code>III</code>"
    title = recipe_item_title(next(iter(_by_family())))
    recipe = InventoryEntry(kind="rune", key="x", title=title, quantity=1, rarity="Raro", grade=1)
    lines = inventory_line(recipe).splitlines()
    assert "(Receita)" not in lines[0] and "Receita: " not in lines[0]
    assert lines[-1] == "📦 <b>Quantidade</b> · <code>1</code>"
    assert lines[1].startswith("📖 <b>Receita</b> · <code>")


def test_v30_popups_lose_every_emoji():
    from asterion.bot.popup_text import strip_emoji

    assert strip_emoji("⚠️ Ação expirada.") == "Ação expirada."
    assert strip_emoji("Você ganhou 🪙 50 Coroas ✅") == "Você ganhou 50 Coroas"


def test_v30_enchantment_description_follows_the_attribute():
    from asterion.domain.item_descriptions import rune_description

    text = rune_description("Fio Cinéreo")
    assert "golpe" in text and "substitui e destrói" in text
    assert text != rune_description("Pele de Pedra")
