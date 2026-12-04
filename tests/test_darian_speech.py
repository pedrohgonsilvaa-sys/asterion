"""Darian fala quando cada categoria é esgotada, e tem fala própria quando as três estão prontas."""

from asterion.bot.refuge_ui import render_darian


def test_darian_speaks_for_each_finished_category_alone():
    weapons = render_darian(frozenset({"weapons"})).text
    assert "Não tenho mais nada para lhe ensinar com o aço" in weapons
    assert "Do linho ao aço" not in weapons

    armor = render_darian(frozenset({"armor"})).text
    assert "Do linho ao aço" in armor
    assert "Não tenho mais nada para lhe ensinar com o aço" not in armor

    shield = render_darian(frozenset({"shield"})).text
    assert "Não tenho o que corrigir" in shield


def test_darian_combined_line_replaces_category_lines_when_all_done():
    text = render_darian(frozenset({"weapons", "armor", "shield"}), True).text
    assert "Volte inteiro." in text
    assert "Não tenho mais nada para lhe ensinar com o aço" not in text
    assert "Do linho ao aço" not in text


def test_darian_without_finished_category_has_no_extra_speech():
    text = render_darian().text
    assert "Volte inteiro." not in text
    assert "Não tenho mais nada" not in text
