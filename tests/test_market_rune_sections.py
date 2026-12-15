"""v3.0: Encantamentos e Receitas têm filtro próprio na tela de venda e na troca."""

from uuid import uuid4

from asterion.application.item_escrow import NegotiableEntry
from asterion.bot.market_ui import KIND_BY_CODE, filter_kinds, render_sources
from asterion.domain.equipment_modifications import ENCHANTMENT_FAMILIES
from asterion.domain.item_names import rune_title
from asterion.domain.recipe_items import recipe_item_family

ENCHANTMENT = next(iter(ENCHANTMENT_FAMILIES))
RECIPE = rune_title(recipe_item_family("recipe.tdo.cripta.relicario_sem_nome"))


def _entry(title, grade=1):
    return NegotiableEntry(uuid4(), "rune", title, 3, "Raro", True, None, grade=grade)


def _items(screen):
    return [
        row[0].text
        for row in screen.keyboard.inline_keyboard
        if ":pick:" in row[0].callback_data
    ]


def test_each_section_only_lists_its_own_items():
    entries = [_entry("Runa de Teste"), _entry(ENCHANTMENT, 3), _entry(RECIPE)]
    for code, expected in (
        ("r", "Runa de Teste"),
        ("n", f"{ENCHANTMENT} III"),
        ("x", RECIPE),
    ):
        assert filter_kinds(code) == ("rune",)
        for prefix in ("mkt", "trd"):
            screen = render_sources(prefix, code, entries, 0, "mkt:mine")
            assert [text.split(" ", 1)[1] for text in _items(screen)] == [expected]
    assert len(_items(render_sources("mkt", "a", entries, 0, "mkt:mine"))) == 3


def test_new_filters_have_buttons_and_pick_as_rune():
    screen = render_sources("mkt", "a", [_entry(ENCHANTMENT)], 0, "mkt:mine")
    labels = {button.text for row in screen.keyboard.inline_keyboard for button in row}
    assert {"✨ Encantamentos", "📖 Receitas"} <= labels
    pick = screen.keyboard.inline_keyboard[0][0].callback_data.split(":")
    assert KIND_BY_CODE[pick[2]] == "rune"
