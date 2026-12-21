"""Telegram flows for Duelo and Arena da Vigilia (GDD v1.6.0 14, 39.4; UI 48)."""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import UUID

import pytest
from aiogram import Bot, Dispatcher
from aiogram.methods import EditMessageText, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage

from asterion.application.pvp import (
    ConfirmationView,
    DuelInviteView,
    PvpHubView,
    PvpMessageView,
    PvpResultView,
    PvpService,
    QueueView,
    RankingRow,
    RankingView,
)
from asterion.bot.guilds_ui import pack
from asterion.bot.pvp_handlers import deliver_notices, pvp_router
from asterion.bot.pvp_ui import (
    DUEL_PROMPT,
    JOIN_ROOM_PROMPT,
    error_text,
    render_pvp,
    render_ranking,
)
from tests.test_guilds_telegram import _button, _message_update, callback_update
from tests.test_pvp import A, B, _seed

MATCH = UUID(int=7)


class _Client:
    def __init__(self, database):
        self.service = PvpService(database[1], "ocaso")
        self.dispatcher = Dispatcher(disable_fsm=True)
        self.dispatcher.include_router(pvp_router(self.service, {}))
        self.bot = Bot("123456:local-test-token")
        self.update_id = 0
        self.ids = iter(range(7000, 8000))

        async def respond(_bot, method, **_kwargs):
            if isinstance(method, (SendMessage, EditMessageText)):
                return TelegramMessage(
                    message_id=getattr(method, "message_id", None) or next(self.ids),
                    date=1,
                    chat=Chat(id=getattr(method, "chat_id", None) or 1, type="private"),
                    from_user=User(id=123456, is_bot=True, first_name="Asterion"),
                    text=method.text,
                )
            return True

        self.bot.session.make_request = AsyncMock(side_effect=respond)

    async def click(self, actor, data):
        self.update_id += 1
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, actor=actor, update_id=self.update_id)
        )
        return self.screen_of(actor)

    async def say(self, actor, text, reply_prompt=None):
        self.update_id += 1
        reply = None
        if reply_prompt is not None:
            reply = {
                "message_id": 700,
                "date": 1,
                "chat": {"id": actor, "type": "private"},
                "from": {"id": 123456, "is_bot": True, "first_name": "Asterion"},
                "text": reply_prompt,
            }
        await self.dispatcher.feed_raw_update(
            self.bot,
            _message_update(text, actor=actor, update_id=self.update_id, reply_to=reply),
        )
        return self.screen_of(actor)

    def screen_of(self, actor):
        for call in reversed(self.bot.session.make_request.call_args_list):
            method = call.args[1]
            if isinstance(method, (SendMessage, EditMessageText)) and method.chat_id == actor:
                return method
        return None


def _labels(screen):
    return [button.text for row in screen.keyboard.inline_keyboard for button in row]


def _result(**overrides):
    values = {
        "kind": "arena",
        "outcome": "win",
        "reason": "combat",
        "name": "Alfa",
        "opponent": "Beta",
        "renome_before": 1190,
        "renome_after": 1210,
        "placed_before": True,
        "placed_after": True,
        "placement_played": 5,
    }
    return PvpResultView(**(values | overrides))


def test_vigil_victory_follows_the_md_and_hides_mmr():
    """MD da Arena §13: Nome → Renome → Elo sem linha vazia; Lutar Novamente e Retornar."""
    screen = render_pvp(
        _result(
            character_class="errante",
            opponent_class="sentinela",
            renome_before=1420,
            renome_after=1444,
        )
    )
    assert screen.text == (
        "<b>🏆 Vitória na Vigília</b>\n\n"
        "<i>Uma vitória que reforça sua posição entre os competidores da Arena da "
        "Vigília.</i>\n\n"
        "🗡️ <b>Alfa</b> <b>vs.</b> <code>🛡️ Beta</code>\n"
        "⭐ <b>Renome</b> · <code>1.420 → 1.444 (+24)</code>\n"
        "⚒️ <b>Elo</b> · <code>Forjado II</code>"
    )
    assert "MMR" not in screen.text and "Recompensas" not in screen.text
    assert _labels(screen) == ["⚔️ Lutar Novamente", "↩️ Retornar"]
    assert screen.keyboard.inline_keyboard[0][0].callback_data == "pvp:q"
    assert screen.keyboard.inline_keyboard[1][0].callback_data == "pvp:vig"


def test_vigil_defeat_and_real_elo_transition():
    loss = render_pvp(_result(outcome="loss", renome_before=1444, renome_after=1426))
    assert loss.text.startswith("<b>💀 Derrota na Vigília</b>\n\n<i>Uma derrota que")
    assert "<code>1.444 → 1.426 (-18)</code>" in loss.text
    changed = render_pvp(_result())
    assert "⚒️ <b>Elo</b> · <code>Chama I → Forjado III</code>" in changed.text
    same = render_pvp(_result(renome_before=1000, renome_after=1020))
    assert "🕯️ <b>Elo</b> · <code>Chama I</code>" in same.text and "→ Chama" not in same.text


def test_placement_lines():
    during = render_pvp(_result(placed_before=False, placed_after=False, placement_played=3))
    assert "🏅 <b>Colocação</b> · <code>3/5</code>" in during.text
    assert "Renome" not in during.text.split("</i>")[-1]
    done = render_pvp(
        _result(placed_before=False, placed_after=True, renome_before=0, renome_after=800)
    )
    assert "⭐ <b>Renome</b> · <code>800</code>\n🕯️ <b>Elo</b> · <code>Chama II</code>" in (
        done.text
    )


def test_duel_and_room_results_have_no_rating_block():
    screen = render_pvp(_result(kind="duel", renome_before=None, renome_after=None))
    assert screen.text.startswith("🏆 Duelo · Vitória")
    assert "Renome" not in screen.text and "Elo" not in screen.text
    room = render_pvp(_result(kind="duel", room=True, renome_before=None, renome_after=None))
    assert room.text.startswith("🏆 Arena de Duelo · Vitória")


def test_afk_and_surrender_are_explained_outside_the_vigil():
    assert "AFK" in render_pvp(_result(kind="duel", reason="afk")).text
    assert "Rendição" in render_pvp(_result(kind="duel", reason="surrender")).text


def test_confirmation_never_names_the_opponent():
    screen = render_pvp(ConfirmationView(MATCH, False, 45))
    assert _labels(screen) == ["Aceitar", "Recusar"]
    assert "revelado" in screen.text


def test_invite_screens():
    incoming = DuelInviteView(MATCH, True, "Beta", 41, "tecelao", 45)
    assert "Nv. 41 · Tecelão" in render_pvp(incoming).text
    assert "Aceitar" in _labels(render_pvp(incoming))
    outgoing = DuelInviteView(MATCH, False, "B", 11, "vigia", 9)
    assert "Cancelar Duelo" in _labels(render_pvp(outgoing))


def test_hub_states():
    from asterion.bot.pvp_ui import render_arena, render_duel_arena, render_vigil

    arena = render_arena()
    assert arena.image_key == "menu.arena_vigilia"
    assert arena.text.startswith(
        "🏟️ <b>Arena</b>\n\n<i>Na Arena não há criatura para culpar: do outro lado está "
    )
    assert "as Arenas de Duelo reúnem amigos e rivais" in arena.text
    assert [[b.text for b in r] for r in arena.keyboard.inline_keyboard] == [
        ["🏆 Arena da Vigília"],
        ["⚔️ Arena de Duelo"],
        ["🏠 Menu Principal"],
    ]
    duel = render_duel_arena()
    assert duel.text.startswith("⚔️ <b>Arena de Duelo</b>\n\n<i>Uma Arena de Duelo é ")
    assert [[b.text for b in r] for r in duel.keyboard.inline_keyboard] == [
        ["⚔️ Criar Duelo"],
        ["🔑 Entrar em Duelo"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    noon = datetime(2026, 11, 26, 15, 30, tzinfo=UTC)  # 12:30 em São Paulo
    hub = PvpHubView("Alfa", 1, 0, None, 2, 1, 1, 0, False, None, None)
    screen = render_vigil(hub, now=noon)
    assert "🏅 <b>Colocação</b> · <code>2/5</code>" in screen.text
    assert "Elo" not in screen.text.split("</i>")[-1]
    assert "Próxima Janela" not in screen.text
    assert _labels(screen) == [
        "⚔️ Entrar",
        "🏆 Classificação",
        "📜 Histórico",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]
    assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)
    placed = PvpHubView("Alfa", 30, 1420, "Forjado II", 5, 11, 7, 0, True, None, None)
    text = render_vigil(placed, position=128, now=noon).text
    assert text == (
        "🏆 <b>Arena da Vigília</b>\n\n"
        "<i>A Vigília só acende as tochas em certas horas do dia, e quem entra luta pelo "
        "próprio nome. Cada vitória soma Renome e cada derrota cobra o seu preço; o Elo mostra "
        "onde você está entre os que ainda estão de pé.</i>\n\n"
        "⚒️ <b>Elo</b> · <code>Forjado II</code>\n"
        "⭐ <b>Renome</b> · <code>1.420</code>\n"
        "📈 <b>Posição</b> · <code>#128</code>\n\n"
        "⚔️ <b>Partidas</b> · <code>18</code>\n"
        "🏆 <b>Vitórias</b> · <code>11</code>\n"
        "💀 <b>Derrotas</b> · <code>7</code>\n"
        "📈 <b>Aproveitamento</b> · <code>61%</code>"
    )


def test_messages_and_errors_have_text():
    until = datetime(2026, 11, 9, 15, 35, tzinfo=UTC)
    assert "12:35" in render_pvp(PvpMessageView("dodged", until)).text
    assert render_pvp(QueueView(12)).text.count("12s") == 1
    assert error_text("window_closed") == (
        "A Arena da Vigília está fechada agora. Veja os horários no Calendário."
    )


def test_ranking_screen():
    """MD da Arena §5: Nome → Elo → Renome em três linhas seguidas, sem linha vazia."""
    row = RankingRow(1, "Alfa", "Regente", 3482, "errante")
    own = RankingRow(128, "Beta", "Forjado II", 1420, "vigia")
    screen = render_ranking(RankingView((row,), own, 5, page=0, has_more=True, pages=10))
    assert screen.text.endswith(
        "📄 <b>Página</b> · <code>1/10</code>\n\n"
        "⚒️ <b>Elo</b> · <code>Forjado II</code>\n"
        "⭐ <b>Renome</b> · <code>1.420</code>\n"
        "📈 <b>Posição</b> · <code>#128</code>\n\n"
        "📜 <b>Crônica Atual</b>\n\n"
        "<b>#1</b> · 🗡️ <b>Alfa</b>\n"
        "👑 <code>Regente</code>\n"
        "⭐ <code>3.482 Renome</code>"
    )
    assert _labels(screen) == ["▶️ Próxima", "🏛️ Salão da Vigília", "↩️ Retornar"]
    last = render_ranking(RankingView((row,), None, 2, page=9, has_more=False, pages=10))
    assert _labels(last) == ["◀️ Anterior", "🏛️ Salão da Vigília", "↩️ Retornar"]
    assert "🏅 <b>Colocação</b> · <code>2/5</code>" in last.text


def test_hall_screen_pages_by_chronicle():
    from asterion.application.pvp import HallView
    from asterion.bot.pvp_ui import render_hall

    rows = tuple(
        RankingRow(index, f"N{index}", "Brasa II", 1000 - index, "oraculo")
        for index in range(1, 11)
    )
    screen = render_hall(HallView(3, 4, rows))
    head = "📄 <b>Página</b> · <code>3/4</code>\n\n📜 <b>Crônica III</b> · <code>Encerrada</code>"
    assert head in screen.text
    assert "<b>#10</b> · 🔮 <b>N10</b>\n🔥 <code>Brasa II</code>\n⭐ <code>990 Renome</code>" in (
        screen.text
    )
    assert _labels(screen) == ["◀️ Anterior", "▶️ Próxima", "↩️ Retornar"]
    assert screen.keyboard.inline_keyboard[0][0].callback_data == "pvp:hall:1"
    empty = render_hall(HallView(0, 0, ()))
    assert _labels(empty) == ["↩️ Retornar"]


def test_history_screen():
    from asterion.application.pvp import HistoryRow, HistoryView
    from asterion.bot.pvp_ui import render_history

    rows = (
        HistoryRow("Oblek", "errante", "Kael", "sentinela", "win", 24, "Forjado II", 5),
        HistoryRow("Oblek", "errante", "Mira", "oraculo", "loss", -18, "Forjado II", 5),
    )
    screen = render_history(HistoryView(rows, 0, 1))
    assert screen.text.endswith(
        "📄 <b>Página</b> · <code>1/1</code>\n\n"
        "🗡️ <b>Oblek</b> <b>vs.</b> <code>🛡️ Kael</code>\n"
        "🏆 <b>Vitória</b> · ⭐ <code>+24 Renome</code>\n"
        "⚒️ <code>Forjado II</code>\n\n"
        "🗡️ <b>Oblek</b> <b>vs.</b> <code>🔮 Mira</code>\n"
        "💀 <b>Derrota</b> · ⭐ <code>-18 Renome</code>\n"
        "⚒️ <code>Forjado II</code>"
    )
    assert _labels(screen) == ["↩️ Retornar"]


def test_room_screens_follow_the_md():
    from asterion.application.pvp import RoomMemberView, RoomView
    from asterion.bot.pvp_ui import render_create_room, render_join_room

    create = render_create_room()
    assert [[b.text for b in r] for r in create.keyboard.inline_keyboard] == [
        ["⚔️ 1x1", "⚔️ 2x2"],
        ["⚔️ 3x3", "⚔️ 4x4"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    join = render_join_room()
    assert join.text.endswith(f"\n\n{JOIN_ROOM_PROMPT}")
    wrong = render_join_room("Arena de Duelo não encontrada.")
    assert wrong.text.endswith("\n\n<i>Arena de Duelo não encontrada.</i>")
    assert "Envie no chat" not in wrong.text

    def member(name, cls, side, *, me=False, leader=False, tag=None):
        return RoomMemberView(name, cls, tag, side, leader, leader, me)

    lobby = RoomView(
        MATCH, "K7X4P9", 3, "lobby", (member("Oblek", "errante", "a", me=True, leader=True),), True
    )
    text = render_pvp(lobby).text
    assert text.startswith("⚔️ <b>Arena de Duelo</b>\n\n<i>Passe o código para quem vai lutar.")
    assert (
        "🔑 <b>Código</b> · <code>K7X4P9</code>\n🎮 <b>Formato</b> · <code>3x3</code>\n\n"
    ) in text
    assert text.endswith(
        "🔴 <b>Time A</b> · <code>1/3</code>\n🗡️ <b>Oblek</b>\n🚫 Vazio\n🚫 Vazio\n\n"
        "🔵 <b>Time B</b> · <code>0/3</code>\n🚫 Vazio\n🚫 Vazio\n🚫 Vazio"
    )
    assert _labels(render_pvp(lobby)) == [
        "🔄 Trocar Lado",
        "❌ Encerrar Arena",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]
    full = RoomView(
        MATCH,
        "K7X4P9",
        1,
        "lobby",
        (
            member("Oblek", "errante", "a", me=True, leader=True),
            member("Kael", "vigia", "b", tag="RSN"),
        ),
        True,
    )
    assert "🔵 <b>Time B</b> · <code>1/1</code>\n🏹 <b>[RSN] Kael</b>" in render_pvp(full).text
    assert _labels(render_pvp(full)) == [
        "⚔️ Iniciar Combate",
        "🔄 Trocar Lado",
        "❌ Encerrar Arena",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]
    guest = RoomView(
        MATCH,
        "K7X4P9",
        1,
        "lobby",
        (member("Oblek", "errante", "a", leader=True), member("Kael", "vigia", "b", me=True)),
        False,
    )
    assert _labels(render_pvp(guest)) == [
        "🔄 Trocar Lado",
        "🚪 Sair da Arena",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]


@pytest.mark.asyncio
async def test_delivery_survives_a_blocked_player():
    from aiogram.exceptions import TelegramForbiddenError

    from asterion.application.pvp import PvpNotice

    bot = AsyncMock()
    bot.send_message.side_effect = [
        TelegramForbiddenError(method=SendMessage(chat_id=1, text="x"), message="blocked"),
        None,
    ]
    view = PvpMessageView("duel_expired")
    await deliver_notices(bot, [PvpNotice(1, view), PvpNotice(2, view)])
    assert bot.send_message.await_count == 2


@pytest.mark.asyncio
async def test_duel_through_buttons_and_resume_with_menu(database):
    await _seed(database)
    client = _Client(database)
    hub = await client.click(A, "pvp:hub")
    assert hub.text.startswith("🏟️ <b>Arena</b>")
    await client.click(A, "pvp:duel")
    assert client.screen_of(A).text.endswith(DUEL_PROMPT)
    preview = await client.say(A, "Beta")
    assert "Nv. 30 · Sentinela" in preview.text
    sent = await client.click(A, _button(preview, "Enviar Desafio"))
    assert "Duelo enviado" in sent.text
    incoming = client.screen_of(B)
    assert "Desafio de Duelo" in incoming.text and "Alfa" in incoming.text

    started = await client.click(B, _button(incoming, "Aceitar"))
    # Molde 1x1: narrativa do Duelo Amistoso, sem Histórico/Turno/contagem no pareamento.
    assert "🤝" in started.text
    for forbidden in ("Histórico", "Turno", "⏳", "Arena"):
        assert forbidden not in started.text
    notified = client.screen_of(A)
    assert "🤝" in notified.text

    resumed = await client.say(A, "/menu")
    assert "🤝" in resumed.text
    resumed = await client.say(B, "/start")
    assert "🤝" in resumed.text

    def _has_actions(user):
        markup = client.screen_of(user).reply_markup
        return any(
            button.callback_data.startswith("pv:")
            for row in markup.inline_keyboard
            for button in row
        )

    turn_holder, waiting = (A, B) if _has_actions(A) else (B, A)
    screen = client.screen_of(turn_holder)
    attack = next(
        button.callback_data
        for row in screen.reply_markup.inline_keyboard
        for button in row
        if button.callback_data.startswith("pv:")
    )
    before = screen.text
    after = await client.click(turn_holder, attack)
    assert after.text != before and "Turno do oponente" in after.text
    assert "Histórico" in after.text  # Estado B: a primeira ação foi resolvida
    assert _has_actions(waiting)
    waiting_labels = [b.text for r in after.reply_markup.inline_keyboard for b in r]
    assert not any(
        b.callback_data.startswith("pv:") for r in after.reply_markup.inline_keyboard for b in r
    )
    assert "Atualizar" in waiting_labels


@pytest.mark.asyncio
async def test_room_1x1_through_buttons_edits_the_same_message(database):
    await _seed(database)
    client = _Client(database)
    duel_arena = await client.click(A, "pvp:ad")
    assert duel_arena.text.startswith("⚔️ <b>Arena de Duelo</b>")
    create = await client.click(A, "pvp:rm:new")
    assert create.text.startswith("⚔️ <b>Criar Duelo</b>")
    room = await client.click(A, "pvp:rm:mk:1")
    assert isinstance(room, EditMessageText)
    assert "🔵 <b>Time B</b> · <code>0/1</code>\n🚫 Vazio" in room.text
    code = room.text.split("🔑 <b>Código</b> · <code>")[1].split("</code>")[0]
    # Criar Duelo de novo devolve a Arena aberta, sem criar outra.
    again = await client.click(A, "pvp:rm:new")
    assert f"<code>{code}</code>" in again.text

    prompt = await client.click(B, "pvp:rm:join")
    assert prompt.text.endswith(JOIN_ROOM_PROMPT)
    wrong = await client.say(B, "ZZZZZZ")
    assert wrong.text.endswith(
        "<i>Arena de Duelo não encontrada. Confira o código e tente de novo.</i>"
    )
    joined = await client.say(B, code.lower())
    assert "🔵 <b>Time B</b> · <code>1/1</code>" in joined.text
    assert "🔵 <b>Time B</b> · <code>1/1</code>" in client.screen_of(A).text
    started = await client.click(A, "pvp:rm:start")
    assert "🤝" in started.text and "Histórico" not in started.text
    assert "🤝" in client.screen_of(B).text


@pytest.mark.asyncio
async def test_menu_passes_through_without_a_pvp_activity(database):
    await _seed(database)
    client = _Client(database)
    assert await client.say(A, "/menu") is None


@pytest.mark.asyncio
async def test_bad_tokens_do_not_crash(database):
    await _seed(database)
    client = _Client(database)
    await client.click(A, "pvp:ok:notatoken")
    await client.click(A, f"pvp:ok:{pack(MATCH)}")
    answers = [
        call.args[1]
        for call in client.bot.session.make_request.call_args_list
        if type(call.args[1]).__name__ == "AnswerCallbackQuery"
    ]
    assert len(answers) == 2 and all(item.show_alert for item in answers)


def test_queue_screen_shows_arena_title_bar_and_waiting_text() -> None:
    from asterion.application.pvp import QueueView

    start = render_pvp(QueueView(waited_seconds=0))
    assert start.text.startswith("🏆 <b>Arena da Vigília</b>")
    assert "<i>Sua Configuração de Combate fica travada" in start.text
    assert "Procurando Oponente..." in start.text
    assert start.text.endswith("⬜️" * 10)

    middle = render_pvp(QueueView(waited_seconds=45))
    assert middle.text.endswith("🟦🟦🟦⬜️⬜️⬜️⬜️⬜️⬜️⬜️")

    full = render_pvp(QueueView(waited_seconds=999))
    assert full.text.endswith("🟦" * 10)
