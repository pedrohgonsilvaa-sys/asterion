"""Telas do Social: Amigos, Pedidos, Recentes e Bloqueados como blocos numerados."""

from datetime import UTC, datetime
from uuid import uuid4

from asterion.application.social import CardPage, PlayerCard, RequestsView, RequestView
from asterion.bot.social_ui import (
    render_blocked,
    render_friends,
    render_recents,
    render_requests,
)

DAY = datetime(2026, 11, 5, 15, 0, tzinfo=UTC)


def _labels(screen):
    return [[button.text for button in row] for row in screen.keyboard.inline_keyboard]


def _data(screen):
    return [[button.callback_data for button in row] for row in screen.keyboard.inline_keyboard]


def test_friends_show_number_class_level_legacy_and_date():
    ana = PlayerCard(uuid4(), "Ana", 10, "sentinela", 0, DAY)
    bea = PlayerCard(uuid4(), "Bea", 11, "vigia", 2, DAY)
    screen = render_friends(CardPage((ana, bea), 0, 2))
    assert screen.parse_mode == "HTML"
    assert "#1 🛡️ <b>Ana</b> · <code>Nv. 10</code>\n📅 Amigos desde 05/11" in screen.text
    assert "#2 🏹 <b>Bea</b> · <code>Nv. 11</code>\n🏛️ Legado II\n📅 Amigos desde 05/11" in (
        screen.text
    )
    assert _labels(screen)[:2] == [["#1 🛡️", "📣", "💔", "🚫"], ["#2 🏹", "📣", "💔", "🚫"]]
    assert _labels(screen)[-2:] == [["↩️ Retornar"], ["🏠 Menu Principal"]]


def test_requests_number_received_then_sent_and_buttons_follow():
    received = RequestView(uuid4(), PlayerCard(uuid4(), "Dasto", 13, "vigia", 1, DAY))
    sent = RequestView(uuid4(), PlayerCard(uuid4(), "Jogador", 4, "errante", 0, DAY))
    screen = render_requests(RequestsView((received,), (sent,)))
    assert "#1 🏹 <b>Dasto</b> · <code>Nv. 13</code>\n🏛️ Legado I\n📅 Recebido em 05/11" in (
        screen.text
    )
    assert "#2 🗡️ <b>Jogador</b> · <code>Nv. 4</code>\n📅 Enviado em 05/11" in screen.text
    assert _labels(screen)[:2] == [["#1 🏹", "✅", "❌"], ["#2 🗡️", "🗑️"]]


def test_requests_empty_state_has_italic_description_only():
    screen = render_requests(RequestsView((), ()))
    assert screen.text.startswith("<b>📩 Pedidos</b>\n\n<i>")
    assert _labels(screen) == [["↩️ Retornar"], ["🏠 Menu Principal"]]


def test_recents_empty_text_is_plain_italic_without_bold():
    screen = render_recents(CardPage((), 0, 0))
    assert "<b>Grupo" not in screen.text and "<b>14" not in screen.text
    assert "<i>Aqui ficam os aventureiros" in screen.text


def test_recents_and_blocked_buttons():
    card = PlayerCard(uuid4(), "Cai", 7, "oraculo", 0, DAY)
    recents = render_recents(CardPage((card,), 0, 1))
    assert _labels(recents)[0] == ["#1 🔮", "🤝", "🚫"]
    assert "📅" not in recents.text
    blocked = render_blocked(CardPage((card,), 0, 1))
    assert _labels(blocked)[0] == ["#1 🔮", "🔓"]
    assert "📅 Bloqueado em 05/11" in blocked.text
    assert _data(blocked)[0][1].startswith("so:ub:")
