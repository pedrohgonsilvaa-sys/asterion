"""Molde 17: Amigos com registros, como linhas de texto e só Retornar e Menu Principal."""

from uuid import uuid4

from asterion.application.social import CardPage, PlayerCard
from asterion.bot.social_ui import render_friends


def _labels(screen):
    return [[button.text for button in row] for row in screen.keyboard.inline_keyboard]


def test_friends_are_text_lines_with_class_emoji_and_level():
    view = CardPage(
        (PlayerCard(uuid4(), "Ana", 10, "sentinela"), PlayerCard(uuid4(), "Bea", 11, "vigia")),
        0,
        2,
    )
    screen = render_friends(view)
    assert screen.parse_mode == "HTML"
    assert "<b>Ana</b>\n📈 <code>Nv. 10</code>" in screen.text
    assert "<b>Bea</b>\n📈 <code>Nv. 11</code>" in screen.text
    assert _labels(screen) == [["↩️ Retornar"], ["🏠 Menu Principal"]]
