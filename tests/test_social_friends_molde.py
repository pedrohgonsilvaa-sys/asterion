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
    assert (
        "#2 🏹 <b>Bea</b> · <code>Nv. 11</code>\n🏛️ <code>Legado II</code>\n📅 Amigos desde 05/11"
        in (screen.text)
    )
    assert _labels(screen)[:2] == [["#1 🛡️", "📣", "💔", "🚫"], ["#2 🏹", "📣", "💔", "🚫"]]
    assert _labels(screen)[-2:] == [["↩️ Retornar"], ["🏠 Menu Principal"]]


def test_requests_number_received_then_sent_and_buttons_follow():
    received = RequestView(uuid4(), PlayerCard(uuid4(), "Dasto", 13, "vigia", 1, DAY))
    sent = RequestView(uuid4(), PlayerCard(uuid4(), "Jogador", 4, "errante", 0, DAY))
    screen = render_requests(RequestsView((received,), (sent,)))
    assert (
        "#1 🏹 <b>Dasto</b> · <code>Nv. 13</code>\n🏛️ <code>Legado I</code>\n📅 Recebido em 05/11"
        in (screen.text)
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


def _profile(**changes):
    from asterion.application.social import PublicProfile

    base = {
        "character_id": uuid4(),
        "name": "Dasto",
        "level": 13,
        "legacy_level": 1,
        "race": "humano",
        "character_class": "vigia",
        "selected_path": None,
        "guild": "RosaNegra",
        "title": "Andarilho das Cinzas",
        "elo": None,
        "feats": 3,
        "history": "Uma <i>vida</i> longa.",
        "is_self": False,
        "is_friend": False,
        "blocked_by_me": False,
        "blocked_me": False,
        "outgoing_request_id": None,
        "incoming_request_id": uuid4(),
        "gender": "m",
        "guild_tag": "RSN",
        "history_title": "Cinzas",
    }
    return PublicProfile(**{**base, **changes})


def test_profile_follows_the_new_layout_and_returns_to_requests():
    from asterion.bot.social_ui import render_public_profile

    screen = render_public_profile(_profile(), origin="r")
    assert screen.parse_mode == "HTML"
    assert screen.text.startswith(
        "<b>👤 Perfil do Jogador</b>\n\n"
        "🏹 [RSN] <b>Dasto</b> · <code>Nv. 13</code>\n"
        "🏛️ <code>Legado I</code>\n"
        "🏰 <b>Guilda</b> · <code>RosaNegra</code>\n"
        "🎖️ <b>Título</b> · <code>Andarilho das Cinzas</code>\n\n"
        "📜 <b>Cinzas</b>\n\n<i>Uma &lt;i&gt;vida&lt;/i&gt; longa.</i>"
    )
    assert _labels(screen) == [
        ["✅ Aceitar"],
        ["❌ Recusar"],
        ["🚫 Bloquear"],
        ["Denunciar História"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert _data(screen)[4] == ["so:requests"]
    assert screen.image_key == "char.humano.m.vigia"


def test_profile_hides_story_and_legacy_when_absent():
    from asterion.bot.social_ui import render_public_profile

    screen = render_public_profile(
        _profile(history=None, history_title=None, legacy_level=0, guild=None, title=None)
    )
    assert "📜" not in screen.text and "Legado" not in screen.text and "🏰" not in screen.text
    assert "[RSN]" not in screen.text
    assert _data(screen)[-2] == ["links:root"]


def test_search_results_use_the_search_title_and_numbered_blocks():
    from asterion.bot.social_ui import render_search_results

    cards = (
        PlayerCard(uuid4(), "Gryomm", 7, "luminar", 0),
        PlayerCard(uuid4(), "Hela", 9, "tecelao", 2, None, "RSN"),
    )
    screen = render_search_results(cards)
    assert screen.text.startswith("<b>🔎 Buscar Jogador</b>\n\n<i>")
    assert "#1 ☀️ <b>Gryomm</b> · <code>Nv. 7</code>" in screen.text
    assert "#2 🪄 [RSN] <b>Hela</b> · <code>Nv. 9</code>\n🏛️ <code>Legado II</code>" in screen.text
    assert _labels(screen)[:3] == [
        ["#1 ☀️", "🤝", "🚫"],
        ["#2 🪄", "🤝", "🚫"],
        ["🔄 Buscar Novamente"],
    ]
    assert _data(screen)[0][0].endswith(":s")
    empty = render_search_results(())
    assert "Nenhum personagem encontrado." in empty.text
