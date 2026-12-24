"""Telegram screens for the Batalha de Guildas (GDD v1.6.0 §15, §49.14; UI §48.3)."""

from __future__ import annotations

import re
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest
from aiogram import Bot, Dispatcher
from aiogram.methods import AnswerCallbackQuery, EditMessageText, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage
from sqlalchemy import select

from asterion.application import guild_battle as guild_battle_module
from asterion.application.guild_battle import (
    COMMUNITY_TOPIC,
    GuildBattleFightOverView,
    GuildBattleFightView,
    GuildBattleMessageView,
    GuildBattleNotice,
    GuildBattleResultView,
    GuildBattleRewardView,
    GuildBattleService,
    MemberOption,
    StandingRow,
    notice_category,
)
from asterion.application.outbox import OUTBOX_HANDLERS
from asterion.application.prologue import CombatView
from asterion.bot import guild_battle_handlers
from asterion.bot.guild_battle_handlers import (
    deliver_guild_battle_notices,
    guild_battle_router,
    register_guild_battle_notices,
    without_live,
)
from asterion.bot.guild_battle_ui import (
    STANDINGS_TOP,
    Draft,
    error_text,
    fingerprint,
    render_community_notice,
    render_guild_battle,
    render_standings,
)
from asterion.bot.guilds_ui import render_guild_menu
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import PlayerCombatantSpec, create_player_versus_player_combat
from asterion.domain.simultaneous_round import open_first_round
from asterion.infrastructure.db.models import (
    Character,
    CharacterNotificationPreference,
    GuildBattleRegistration,
    GuildMember,
)
from tests.test_guild_battle import (
    PAIR,
    REGISTER,
    START,
    _actor,
    _finish,
    _ids,
    _register,
    _seed,
)
from tests.test_guilds_telegram import _message_update, callback_update

BATTLE = UUID(int=9)


class _Client:
    def __init__(self, database, now):
        self.now = now
        self.service = GuildBattleService(database[1], "ocaso")
        self.dispatcher = Dispatcher(disable_fsm=True)
        self.dispatcher.include_router(
            guild_battle_router(self.service, {}, clock=lambda: self.now)
        )
        self.bot = Bot("123456:local-test-token")
        self.update_id = 0
        self.ids = iter(range(7000, 8000))
        self.alerts: list[str] = []

        async def respond(_bot, method, **_kwargs):
            if isinstance(method, AnswerCallbackQuery) and method.text:
                self.alerts.append(method.text)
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

    async def say(self, actor, text):
        self.update_id += 1
        await self.dispatcher.feed_raw_update(
            self.bot, _message_update(text, actor=actor, update_id=self.update_id)
        )
        return self.screen_of(actor)

    def screen_of(self, actor):
        for call in reversed(self.bot.session.make_request.call_args_list):
            method = call.args[1]
            if isinstance(method, (SendMessage, EditMessageText)) and method.chat_id == actor:
                return method
        return None


def _combatant(key, name):
    return PlayerCombatantSpec(
        key, key, name, "sentinela", "remanescente", 30, Decimal(5000),
        EquipmentConfigurationSnapshot(0), (),
    )  # fmt: skip


def _labels(screen):
    markup = getattr(screen, "reply_markup", None) or getattr(screen, "keyboard", None)
    if markup is None:
        return []
    return [button.text for row in markup.inline_keyboard for button in row]


def _data(screen, label):
    for row in screen.reply_markup.inline_keyboard:
        for button in row:
            if button.text.startswith(label) or button.text.startswith(f"[AUR] {label}"):
                return button.callback_data
    raise AssertionError(f"{label!r} not in {_labels(screen)}")


def _result(outcome, points, opponent_points):
    return GuildBattleResultView(
        BATTLE, outcome, "Aurora", "Brasas", Decimal(points), Decimal(opponent_points), 1500, 1524
    )


# ------------------------------------------------------------ pure screens


def test_direct_victory_follows_ui_48_3_and_hides_the_rating():
    text = render_guild_battle(_result("win", 2, 0)).text
    assert text.startswith("🏆 <b>Batalha de Guildas</b>\n\n<i>")
    assert "🏰 <b>Aurora</b> vs. 🏰 <b>Brasas</b>" in text
    assert "⚔️ <b>Frentes</b> · <code>2–0</code>" in text
    assert "👑" not in text
    assert "1500" not in text and "1524" not in text


def test_champion_is_shown_apart_from_the_fronts():
    win = render_guild_battle(_result("win", 1, 1)).text
    assert "<code>1–1</code>\n\n👑 <b>Campeão</b>\n🏆 <code>Vitória</code>" in win
    draw = render_guild_battle(_result("draw", "1.5", "1.5")).text
    assert draw.startswith("⚖️ <b>Batalha de Guildas</b>")
    assert "<code>1,5–1,5</code>\n\n👑 <b>Campeão</b>\n⚖️ <code>Empate</code>" in draw
    loss = render_guild_battle(_result("loss", "0.5", "1.5")).text
    assert loss.startswith("💀") and "0,5–1,5" in loss
    assert _labels(render_guild_battle(_result("loss", 0, 2))) == [
        "🏆 Ranking", "↩️ Retornar", "🏠 Menu Principal",
    ]  # fmt: skip


def test_rewards_have_their_own_screen():
    text = render_guild_battle(GuildBattleRewardView("Aurora", 3, 11)).text
    assert text.startswith("🎁") and "+11 Coroas" in text and "+3 pontos" in text
    draw = render_guild_battle(GuildBattleRewardView("Aurora", 1, 0)).text
    assert "<code>+1 ponto</code>" in draw and "Coroas" not in draw


def test_trio_points_and_order_are_shown():
    half = render_guild_battle(GuildBattleRewardView("Aurora", Decimal("1.5"), 0)).text
    assert "<code>+1,5 pontos</code>" in half
    a, b, c = ("🏰", "Aurora"), ("🔥", "Brasas"), ("🌑", "Cinzas")
    view = GuildBattleMessageView("trio", matches=((a, b), (b, c), (c, a)))
    assert "2️⃣ 🔥 <b>Brasas</b> vs. 🌑 <b>Cinzas</b>" in render_guild_battle(view).text
    assert notice_category(view) == "essentials"
    labels = [{"symbol": s, "tag": n[:3].upper(), "name": n} for s, n in (a, b, c)]
    group = render_community_notice({"kind": "pairing", "pairs": [], "trio": labels})
    assert group.count(" vs. ") == 2 and "[CIN] Cinzas" in group


def test_group_notices_escape_names_and_tell_the_winner():
    a = {"symbol": "🏰", "tag": "AUR", "name": "Aurora <3"}
    b = {"symbol": "🔥", "tag": "BRA", "name": "Brasas"}
    assert "21:00" in render_community_notice({"kind": "open"})
    pairing = render_community_notice({"kind": "pairing", "pairs": [[a, b]], "trio": []})
    assert "[AUR] Aurora &lt;3</b> vs. 🔥" in pairing
    fights = [["front_1", "a"], ["front_2", "b"], ["champion", "b"]]
    result = render_community_notice(
        {"kind": "result", "guild_a": a, "guild_b": b, "winner": "b", "fights": fights}
    )
    assert result.index("Brasas") < result.index("Aurora")
    assert "👑 <b>Campeão</b> · <code>1v1</code>\n🔥 <code>[BRA] Brasas</code>" in result


def test_group_notice_waits_for_a_chosen_topic():
    def target(topic, env="production", chat=None):
        return guild_battle_handlers.guild_battle_notice_target(
            SimpleNamespace(
                app_env=env, community_chat_id=chat, community_guild_battle_topic_id=topic
            )
        )

    assert target(None) == target(None, chat=-5) == (None, None)
    assert target(7, chat=-5) == (-5, 7) and target(7)[1] == 7
    assert target(7, env="test")[0] is None


async def test_group_notice_goes_to_the_community_topic():
    bot = AsyncMock()
    bot.get_me.return_value.username = "asterion_bot"
    deliver = register_guild_battle_notices(-100, 7)
    assert OUTBOX_HANDLERS[COMMUNITY_TOPIC] is deliver
    await deliver({"kind": "open"}, bot=bot)
    sent = bot.send_message.await_args.kwargs
    assert (sent["chat_id"], sent["message_thread_id"]) == (-100, 7)
    assert sent["reply_markup"].inline_keyboard[0][0].url.endswith("?start=batalha")
    bot.send_message.reset_mock()
    await register_guild_battle_notices(None, None)({"kind": "open"}, bot=bot)
    bot.send_message.assert_not_awaited()


def test_notices_have_text_and_follow_the_author_categories():
    for code in ("paired", "bye"):
        assert "Batalha de Guildas" in render_guild_battle(GuildBattleMessageView(code)).text
    over = render_guild_battle(GuildBattleMessageView("fight_over", "front_2")).text
    assert "Frente II · 3v3" in over
    assert notice_category(GuildBattleMessageView("paired")) == "essentials"
    assert notice_category(GuildBattleMessageView("bye")) == "guild"
    assert notice_category(GuildBattleMessageView("fight_over", "front_1")) == "guild"
    assert notice_category(_result("win", 2, 0)) == "guild"


def test_every_guild_battle_error_code_has_its_own_text():
    source = Path(guild_battle_module.__file__).read_text(encoding="utf-8")
    codes = set(re.findall(r'GuildBattleError\("([a-z_]+)"\)', source))
    assert len(codes) >= 10
    fallback = error_text("__unknown__")
    for code in codes:
        assert error_text(code) != fallback, code


def test_draft_round_trip_and_rejects_bad_payloads():
    draft = Draft().pick(0).pick(1).pick(2).pick(3).pick(4)
    assert draft.step == "champion"
    draft = draft.crown(3).pick(5).pick(6).pick(7)
    assert draft.reserves == (5, 6)
    assert Draft.unpack(draft.pack(), 8) == draft
    for bad in ("AB.CDE.Z.FG", "AA.CDE.C.", "A.CDE..", "AB.CDE.F.G", "AB.CDE..F", "x"):
        with pytest.raises(ValueError):
            Draft.unpack(bad, 8)


def test_standings_show_top_ten_and_the_own_guild_without_rating():
    rows = tuple(
        StandingRow(i, UUID(int=i), f"G{i:02}", 40 - i, 1500 + i, i, 1, 1, 1, 0, i >= 10)
        for i in range(1, 15)
    )
    text = render_standings(rows, own_guild="G13", individual_eligible=False).text
    assert "#10 G10" in text and "#11 G11" not in text
    assert "👉 #13 G13" in text
    assert "1513" not in text
    assert "Batalhas reais · 9/10" in text and "🎁 Elegível" in text
    assert STANDINGS_TOP == 10
    empty = render_standings((), own_guild=None, individual_eligible=None).text
    assert "Nenhuma Guilda" in empty


def test_guild_menu_has_the_entry_point():
    from asterion.domain.guilds import GuildRole
    from tests.test_guilds_telegram import _view

    screen = render_guild_menu(_view(GuildRole.MEMBER))
    assert "⚔️ Batalha" in _labels(screen)


async def test_delivery_skips_what_the_player_switched_off():
    service = AsyncMock()
    notices = [GuildBattleNotice(1, GuildBattleMessageView("bye"))]
    service.deliverable.return_value = []
    bot = AsyncMock()
    await deliver_guild_battle_notices(service, bot, notices)
    bot.send_message.assert_not_awaited()


# ---------------------------------------------------------------- database


@pytest.mark.asyncio
async def test_leader_drafts_registers_and_members_see_the_roster(database):
    await _seed(database, guilds=("Aurora",))
    client = _Client(database, REGISTER)
    leader, member = _actor("Aurora", 1), _actor("Aurora", 2)

    hub = await client.click(leader, "gb:hub")
    # v1.71: a tela não mostra mais Próxima Batalha nem Inscrição, só a descrição.
    assert "Próxima Batalha" not in hub.text and "Inscrição" not in hub.text
    assert [[b.text for b in r] for r in hub.reply_markup.inline_keyboard][:5] == [
        ["⚔️ Iniciar Batalha"],
        ["📝 Inscrever"],
        ["🏆 Ranking"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    screen = await client.click(leader, _data(hub, "📝 Inscrever"))
    for name in ("Aura", "Aurb", "Aurc", "Aurd", "Aure"):
        screen = await client.click(leader, _data(screen, name))
    assert "Escolha o Campeão" in screen.text
    assert all(label.startswith("👑") for label in _labels(screen)[:5])
    screen = await client.click(leader, _data(screen, "👑 [AUR] Aurc"))
    screen = await client.click(leader, _data(screen, "Aurf"))
    screen = await client.click(leader, _data(screen, "Aurg"))
    assert not any(label.startswith("Aur") for label in _labels(screen))
    review = await client.click(leader, _data(screen, "Revisar Inscrição"))
    assert "⚔️ Frente I · [AUR] Aura, [AUR] Aurb" in review.text
    assert "⚔️ Frente II · 👑 [AUR] Aurc, [AUR] Aurd, [AUR] Aure" in review.text
    assert "🪑 Reservas · [AUR] Aurf, [AUR] Aurg" in review.text
    hub = await client.click(leader, _data(review, "Inscrever Guilda"))
    assert "📝 Inscrita" in hub.text and "👑 Campeão" in hub.text
    assert "Cancelar Inscrição" in _labels(hub)

    seen = await client.click(member, "gb:hub")
    assert "Aurc 👑 Campeão" in seen.text
    assert not {"📝 Inscrever", "Cancelar Inscrição", "Refazer Inscrição"} & set(
        _labels(seen)
    )
    await client.click(member, "gb:d:AAAA:...")
    assert client.alerts[-1] == error_text("no_permission")

    await client.click(leader, "gb:cx")
    hub = await client.click(leader, "gb:cxok")
    assert "📝 Inscrita" not in hub.text and "📝 Inscrever" in _labels(hub)


@pytest.mark.asyncio
async def test_stale_draft_restarts_when_the_member_list_changes(database):
    await _seed(database, guilds=("Aurora",))
    client = _Client(database, REGISTER)
    leader = _actor("Aurora", 1)
    hub = await client.click(leader, "gb:hub")
    first = await client.click(leader, _data(hub, "📝 Inscrever"))
    pick = _data(first, "Aura")
    async with database[1].begin() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == _actor("Aurora", 7))
        )
        # Sem requisito de nível (2026-11-26): a lista muda quando alguém sai da Guilda.
        await session.delete(await session.get(GuildMember, character.id))
    screen = await client.click(leader, pick)
    assert client.alerts[-1] == error_text("roster_changed")
    assert "Frente I · —" in screen.text and "Aurg" not in str(_labels(screen))


@pytest.mark.asyncio
async def test_pairing_hub_and_combat_screens(database):
    await _seed(database)
    service = GuildBattleService(database[1], "ocaso")
    await _register(database, service, "Aurora", champion=2)
    await _register(database, service, "Brasas")
    # Pairing at 21:00 starts the battle at once: no Entry Confirmation, no substitution.
    started = await service.run_maintenance(now=PAIR)
    assert {notice.view.code for notice in started if hasattr(notice.view, "code")} == {"paired"}

    client = _Client(database, START)
    member = _actor("Aurora", 3)
    hub = await client.click(member, "gb:hub")
    assert "⚔️ Pareada" in hub.text and "🆚 Brasas" in hub.text
    assert "Confirmar Entrada" not in str(_labels(hub))
    assert "Substituir por reserva" not in str(_labels(hub))
    assert "aguardando" not in hub.text and "confirmado" not in hub.text

    fights = [n for n in started if isinstance(n.view, GuildBattleFightView)]
    assert {n.view.kind for n in fights} == {"front_1", "front_2"}
    client.now = START
    view = next(n.view for n in fights if n.telegram_id == _actor("Aurora", 2))
    screen = render_guild_battle(view)
    assert screen.text.startswith("🛡️ <i>") and "Frente I" in screen.text
    assert screen.text.count("⏳") == 4 and "Histórico" not in screen.text
    assert _labels(screen)[-1] == "🏳️ Render" and "🔄 Atualizar" not in _labels(screen)
    assert screen.timer == f"guild_battle:{view.fight_id.hex}"

    turn = next(n for n in fights if n.view.my_turn)
    resumed = await client.say(turn.telegram_id, "/menu")
    action = next(
        button.callback_data
        for row in resumed.reply_markup.inline_keyboard
        for button in row
        if button.callback_data.startswith("gbf:")
    )
    # Several rivals: the standard target screen, one button per target.
    targets = await client.click(turn.telegram_id, action)
    size = 2 if turn.view.kind == "front_1" else 3
    assert len(_labels(targets)) == size + 1 and _labels(targets)[-1] == "↩️ Retornar"
    pick = targets.reply_markup.inline_keyboard[0][0].callback_data
    after = await client.click(turn.telegram_id, pick)
    assert after.text.count("✅") == 1 and after.text.count("⏳") == size * 2 - 1
    assert "Você escolheu" not in after.text and _labels(after) == []
    assert not any(
        button.callback_data.startswith("gbf:")
        for row in after.reply_markup.inline_keyboard
        for button in row
    )
    # Everybody else in the same Front can act too.
    waiting = [n for n in fights if n is not turn and n.view.kind == turn.view.kind]
    assert len(waiting) == size * 2 - 1 and all(n.view.my_turn for n in waiting)
    teammate_screen = render_guild_battle(waiting[0].view)
    assert any(
        button.callback_data.startswith("gbf:")
        for row in teammate_screen.keyboard.inline_keyboard
        for button in row
    )

    await client.click(turn.telegram_id, action)
    assert client.screen_of(turn.telegram_id) is not None

    # Render asks first, then counts as this round's choice.
    quitter = waiting[0]
    confirm = await client.click(quitter.telegram_id, "gb:sur")
    assert _labels(confirm) == ["🏳️ Render", "↩️ Retornar"]
    gone = await client.click(quitter.telegram_id, _data(confirm, "🏳️ Render"))
    assert gone.text.count("✅") == 2 and _labels(gone) == []


@pytest.mark.asyncio
async def test_open_fight_updates_itself_and_replaces_the_turn_notices(database, monkeypatch):
    monkeypatch.setattr(guild_battle_handlers, "_LIVE", {})
    await _seed(database)
    service = GuildBattleService(database[1], "ocaso")
    await _register(database, service, "Aurora")
    await _register(database, service, "Brasas")
    fights = [
        n for n in await service.run_maintenance(now=PAIR)
        if isinstance(n.view, GuildBattleFightView) and n.view.kind == "front_1"
    ]  # fmt: skip
    first, second = fights[0], fights[1]
    fight_id = first.view.fight_id
    # Nothing is live yet: the notice that opens the fight has to be sent.
    assert without_live(fights) == fights

    message = AsyncMock()
    message.chat.id = first.telegram_id
    refresh, _ = guild_battle_handlers._fight_timer(service, picking=False)(message, fight_id)
    before = (await refresh()).screen
    version = first.view.battle.combat.version
    await service.action(second.telegram_id, fight_id, version, 0, "d0", now=START)
    after = (await refresh()).screen
    assert (before.text.count("✅"), after.text.count("✅")) == (0, 1)
    # Only the chat whose message is live is spared the notice.
    assert without_live(fights) == fights[1:]

    # A sub-screen stays open until the turn ends.
    pick, _ = guild_battle_handlers._fight_timer(service, picking=True)(message, fight_id)
    held, later = await pick(), await pick()
    assert held.seconds >= guild_battle_handlers.POLL_SECONDS >= later.seconds

    await _finish(database, service, "front_1", "b", START)
    over = await refresh()
    assert over.seconds is None and "na Frente</b>" in over.screen.text
    assert _labels(over.screen) == ["🛡️ Batalha de Guildas", "🏠 Menu Principal"]


def test_fallen_fighter_shows_only_the_skull():
    fighters = tuple(
        (key, f"[{tag}] {key}")
        for tag, key in (("AUR", "a1"), ("AUR", "a2"), ("BRA", "b1"), ("BRA", "b2"))
    )
    specs = [_combatant(key, name) for key, name in fighters]
    combat = open_first_round(
        create_player_versus_player_combat(
            BATTLE, tuple(specs[:2]), tuple(specs[2:]), flavor="", full_hp=True
        )
    )
    combat.fighters["a1"].hp = Decimal(0)
    battle = CombatView(
        BATTLE, BATTLE, BATTLE, combat, "pvp", 0, context="guild_battle", combat_actor_key="a1"
    )
    screen = render_guild_battle(GuildBattleFightView(battle, BATTLE, "front_1", False, 30))
    assert f"💀 <b>[AUR] a1</b>\n❤️ <code>0/0</code>\n{'⬜' * 10}" in screen.text
    assert "Você caiu" not in screen.text and _labels(screen) == []
    over = render_guild_battle(
        GuildBattleFightOverView(
            "front_1", "win", "a1", combat, BATTLE, "Aurora", "🏰", "Brasas", "🔥"
        )
    ).text
    assert "🏰 <b>Aurora</b>\n🛡️ [AUR] a2\n💀🛡️ [AUR] a1" in over or (
        "🏰 <b>Aurora</b>\n💀🛡️ [AUR] a1\n🛡️ [AUR] a2" in over
    )
    assert over.index("🔥 <b>Brasas</b>") < over.index("🏰 <b>Aurora</b>")


@pytest.mark.asyncio
async def test_notice_filter_respects_essentials_and_guild(database):
    await _seed(database, guilds=("Aurora",))
    service = GuildBattleService(database[1], "ocaso")
    ids = await _ids(database, "Aurora")
    actor = _actor("Aurora", 1)
    async with database[1].begin() as session:
        session.add(
            CharacterNotificationPreference(
                character_id=ids[0], category="guild", enabled=False
            )
        )
    notices = [
        GuildBattleNotice(actor, GuildBattleMessageView("paired")),
        GuildBattleNotice(actor, GuildBattleMessageView("bye")),
        GuildBattleNotice(_actor("Aurora", 2), GuildBattleMessageView("bye")),
    ]
    kept = await service.deliverable(notices)
    assert kept == [notices[0], notices[2]]
    async with database[1].begin() as session:
        session.add(
            CharacterNotificationPreference(
                character_id=ids[0], category="essentials", enabled=False
            )
        )
    assert await service.deliverable(notices) == [notices[2]]


@pytest.mark.asyncio
async def test_hub_errors_and_bad_tokens(database):
    await _seed(database, guilds=("Aurora",))
    client = _Client(database, REGISTER)
    await client.click(424242, "gb:hub")
    assert client.alerts[-1] == error_text("no_character")
    leader = _actor("Aurora", 1)
    hub = await client.click(leader, "gb:hub")
    fp = _data(hub, "📝 Inscrever").split(":")[2]
    await client.click(leader, f"gb:reg:{fp}:AB.CDE..")
    assert client.alerts[-1] == error_text("invalid_roster")
    await client.click(leader, f"gb:d:{fp}:zz.zzz..")
    assert client.alerts[-1] == error_text("invalid_roster")
    calls = client.bot.session.make_request.await_count
    await client.say(leader, "/menu")
    assert client.bot.session.make_request.await_count == calls
    client.now = PAIR
    hub = await client.click(leader, "gb:hub")
    # O botão Inscrever aparece para o Líder, mas fora do horário avisa em popup.
    assert "📝 Inscrever" in _labels(hub)
    await client.click(leader, _data(hub, "📝 Inscrever"))
    assert client.alerts[-1] == "Não está no horário de inscrição."
    async with database[1]() as session:
        assert (await session.scalars(select(GuildBattleRegistration))).first() is None


def test_fingerprint_changes_with_the_candidates():
    a = (MemberOption(UUID(int=1), "A", 30), MemberOption(UUID(int=2), "B", 30))
    assert fingerprint(a) != fingerprint(a[:1]) and len(fingerprint(a)) == 4
