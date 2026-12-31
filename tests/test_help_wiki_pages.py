"""Ajuda (wiki) seção T: páginas longas com paginação (molde 📄 Página · n/N)."""

import pytest

from asterion.bot import account_ui
from asterion.bot.asset_catalog import build_asset_images
from asterion.bot.creation_handlers import _caption_too_long


@pytest.fixture
def two_pages(monkeypatch):
    pages = (
        (("", "descrição"), ("Primeiro", "texto um")),
        (("Segundo", "texto dois " + "Frase longa do teste. " * 40),),
    )
    monkeypatch.setitem(account_ui.HELP_PAGES, "combat", pages)


def _buttons(screen):
    return [(b.text, b.callback_data) for row in screen.keyboard.inline_keyboard for b in row]


def test_single_page_topic_has_no_counter(monkeypatch):
    monkeypatch.setitem(account_ui.HELP_PAGES, "account", ((("Único", "texto"),),))
    screen = account_ui.render_help_topic("account")
    assert "📄" not in screen.text
    assert _buttons(screen) == [("↩️ Retornar", "help:root"), ("🏠 Menu Principal", "menu:back")]


def test_first_page_shows_counter_and_next(two_pages):
    screen = account_ui.render_help_topic("combat", 1)
    assert "📄 <b>Página</b> · <code>1/2</code>" in screen.text
    assert "<b>Primeiro</b>" in screen.text and "<b>Segundo</b>" in screen.text
    assert _buttons(screen) == [
        ("▶️ Próxima", "help:combat:2"),
        ("↩️ Retornar", "help:root"),
        ("🏠 Menu Principal", "menu:back"),
    ]


def test_last_page_shows_previous_only(two_pages):
    screen = account_ui.render_help_topic("combat", 2)
    assert "<code>2/2</code>" in screen.text
    assert _buttons(screen) == [
        ("◀️ Anterior", "help:combat:1"),
        ("↩️ Retornar", "help:root"),
        ("🏠 Menu Principal", "menu:back"),
    ]


def test_out_of_range_page_is_clamped(two_pages):
    assert "<code>2/2</code>" in account_ui.render_help_topic("combat", 9).text


def test_all_topics_have_pages():
    keys = [item[0] for item in account_ui.HELP_TOPICS]
    assert len(keys) == 30 and len(set(keys)) == 30
    assert set(account_ui.HELP_PAGES) == set(keys)
    for key in keys:
        pages = account_ui.HELP_PAGES[key]
        assert pages
        for page in pages:
            assert page
            for _subtitle, text in page:
                assert text.strip()
                assert "CONFIRMAR" not in text and "PERGUNTAR" not in text and "`" not in text


def test_every_topic_art_exists_in_assets():
    images = build_asset_images(())
    for key, art in account_ui.HELP_ART.items():
        # "character" é o retrato do próprio jogador, resolvido na hora.
        assert art == "character" or art in images, (key, art)


def test_every_page_fits_photo_caption_and_has_art():
    for key, *_ in account_ui.HELP_TOPICS:
        for number in range(1, len(account_ui.help_pages(key)) + 1):
            screen = account_ui.render_help_topic(key, number)
            assert not _caption_too_long(screen), (key, number)
            assert screen.image_key == account_ui.HELP_ART[key]
