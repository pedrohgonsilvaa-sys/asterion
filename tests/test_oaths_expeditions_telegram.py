"""Telegram surface of the Juramento and the Expedição (GDD §22, UI §48.5, §48.6)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock
from uuid import UUID

import pytest
from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramForbiddenError
from aiogram.methods import EditMessageText, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage
from sqlalchemy import select

from asterion.application.expeditions import (
    ExpeditionHubView,
    ExpeditionNotice,
    ExpeditionResultView,
    ExpeditionService,
    ExpeditionStageNotice,
)
from asterion.application.guilds import GuildView
from asterion.application.oaths import (
    OathAttemptResultView,
    OathCycleResultView,
    OathHubView,
    OathNotice,
    OathRewardItem,
    OathRoomSummary,
    OathService,
    OathTurnNotice,
)
from asterion.bot.combat_ui import OathCombatCallback
from asterion.bot.expedition_handlers import deliver_expedition_notices, expedition_router
from asterion.bot.expedition_ui import render_expedition
from asterion.bot.guilds_ui import render_guild_menu
from asterion.bot.oath_handlers import (
    GROUP_BUTTON,
    _combat_timer,
    _room_timer,
    deliver_oath_notices,
    oath_group_router,
    oath_router,
    register_oath_notices,
)
from asterion.bot.oath_ui import error_text, render_abandon_confirm, render_oath
from asterion.domain.expeditions import ExpeditionResult
from asterion.domain.guilds import GuildRole, Recruitment
from asterion.infrastructure.db.models import Expedition, OathCycle
from tests.outbox_drain import RecordingOutbox
from tests.test_expeditions import LEADER, MEMBER_A, OFFICER, ROUTE
from tests.test_expeditions import _seed as seed_expedition
from tests.test_guilds_telegram import callback_update
from tests.test_oaths import TRIAL, A, B, _seed

GUILD = "Aurora"
FUTURE = datetime(2026, 11, 13, 21, 0, tzinfo=UTC)


def _data(screen) -> list[str]:
    return [button.callback_data for row in screen.keyboard.inline_keyboard for button in row]


def test_empty_oath_catalog_screen():
    screen = render_oath(OathHubView(catalog_empty=True))
    assert "Nenhum Juramento programado" in screen.text
    assert "oath:solo" not in _data(screen)
    assert "guild:root" in _data(screen)


def test_open_oath_offers_solo_and_group():
    screen = render_oath(
        OathHubView(
            guild_name=GUILD,
            window="open",
            deadline=FUTURE,
            trial_name="Provação",
            provacoes_left=2,
            individual=25,
            collective=130,
            tier=1,
            next_threshold=300,
            bound=True,
            can_start=True,
            rooms=(OathRoomSummary(UUID(int=9), "Alfa", 2),),
        )
    )
    assert "⚔️ <b>Provações</b> · <code>2/3</code>" in screen.text
    assert "💠 <b>Contribuição</b> · <code>25/180</code>" in screen.text
    assert "<b>Faixa I</b> · <code>130 pontos</code>" in screen.text
    assert {"oath:solo", "oath:room", f"oath:j:{UUID(int=9).hex}"} <= set(_data(screen))


def test_active_attempt_hides_start_and_only_opener_abandons():
    base = {"window": "open", "deadline": FUTURE, "active_attempt_id": UUID(int=1)}
    opener = _data(render_oath(OathHubView(can_abandon=True, **base)))
    assert "oath:go" in opener and "oath:out" in opener and "oath:solo" not in opener
    assert "oath:out" not in _data(render_oath(OathHubView(**base)))
    assert "oath:outy" in _data(render_abandon_confirm())


def test_bound_elsewhere_is_explained():
    screen = render_oath(OathHubView(window="open", deadline=FUTURE, bound_elsewhere=True))
    assert "Guilda anterior" in screen.text
    assert "oath:solo" not in _data(screen)


def test_attempt_result_follows_ui_48_6():
    screen = render_oath(OathAttemptResultView("completed", GUILD, "Cumprido.", 60, 120))
    assert screen.text.startswith("🏆 <b>Provação Concluída</b>")
    assert "<code>+60</code>" in screen.text and "<code>120/180</code>" in screen.text


def test_cycle_result_keeps_treasury_and_reward_apart():
    screen = render_oath(
        OathCycleResultView(
            GUILD, 3, 120, True, True, 7_000, 1_000, (OathRewardItem("Fragmento", 2),)
        )
    )
    assert "Faixa III" in screen.text
    assert "🏛️ <b>Tesouraria</b> · <code>+7.000 Coroas</code>" in screen.text
    assert "🎁 <b>Recompensas:</b>" in screen.text and "2 Fragmento" in screen.text


def test_cycle_without_eligibility_omits_rewards_and_explains():
    screen = render_oath(OathCycleResultView(GUILD, 2, 40, True, False, 4_000))
    assert "🎁" not in screen.text and "⚠️ Não Elegível" not in screen.text
    assert "não alcançou a contribuição" in screen.text
    assert "Tesouraria" in screen.text


def test_turn_notice_opens_the_provacao():
    screen = render_oath(OathTurnNotice("Provação"))
    assert "começou" in screen.text and _data(screen) == ["oath:go"]


def test_error_texts_are_specific():
    assert "outra Guilda" in error_text("bound_elsewhere")
    assert error_text("???") == "Não foi possível concluir essa ação."


def _guild(role: GuildRole) -> GuildView:
    return GuildView(
        guild_id=UUID(int=2),
        name=GUILD,
        tag="AUR",
        recruitment=Recruitment.CLOSED,
        revision=0,
        member_count=1,
        capacity=5,
        over_cap=False,
        viewer_character_id=UUID(int=3),
        viewer_role=role,
        members=(),
    )


def test_guild_menu_reaches_both_systems():
    data = _data(render_guild_menu(_guild(GuildRole.MEMBER)))
    assert {"oath:hub", "exp:hub"} <= set(data)


def test_expedition_hub_screens():
    assert "Nenhuma Expedição" in render_expedition(ExpeditionHubView(catalog_empty=True)).text
    active = render_expedition(
        ExpeditionHubView(
            status="active",
            expedition_id=UUID(int=5),
            route_name="Rota",
            starts_at=FUTURE,
            stage=2,
            stage_ends=FUTURE,
            stage_flavor="Barro.",
            in_roster=True,
            options=(),
        )
    )
    assert "<b>Estágio</b> · <code>2/3" in active.text and "Barro." in active.text


def test_expedition_result_follows_ui_48_5():
    screen = render_expedition(
        ExpeditionResultView("Rota", ExpeditionResult.DEEP, 200, "Voltam.", 3_000, True, True, 800)
    )
    # Telas do autor (2026-12-24): resultado de antes do chefe também usa o molde novo.
    assert screen.text.startswith("🏆 <b>Expedição Concluída</b>")
    assert "🚩 <b>Expedição Profunda</b>" in screen.text
    assert "Pontos da Viagem</b> · <code>200/300" in screen.text
    assert "Tesouraria</b> · <code>+3.000 Coroas" in screen.text


@pytest.mark.asyncio
async def test_notices_are_enqueued_once_per_player():
    # Oath: a button-driven send stays direct and survives a blocked chat.
    blocked = TelegramForbiddenError(method=SendMessage(chat_id=1, text="x"), message="blocked")
    oath_bot = AsyncMock()
    oath_bot.send_message.side_effect = [blocked, None]
    notice = OathTurnNotice("Provação")
    await deliver_oath_notices(oath_bot, [OathNotice(1, notice), OathNotice(2, notice)])
    assert oath_bot.send_message.await_count == 2
    # Expedition: scheduler-only, goes through the Outbox.
    expedition_outbox = RecordingOutbox()
    stage = ExpeditionStageNotice("Rota", 1)
    await deliver_expedition_notices(
        expedition_outbox, [ExpeditionNotice(1, stage), ExpeditionNotice(2, stage)]
    )
    assert [m.chat_id for m in expedition_outbox.messages] == [1, 2]


class _Client:
    def __init__(self, router):
        self.dispatcher = Dispatcher(disable_fsm=True)
        self.dispatcher.include_router(router)
        self.bot = Bot("123456:local-test-token")
        self.update_id = 0
        self.sent = {}
        self.ids = iter(range(9000, 9900))

        async def respond(_bot, method, **_kwargs):
            if isinstance(method, (SendMessage, EditMessageText)):
                self.sent["last"] = method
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
        return self.sent.get("last")


def _buttons(method) -> list[str]:
    return [
        button.callback_data
        for row in method.reply_markup.inline_keyboard
        for button in row
        if button.callback_data
    ]


@pytest.mark.asyncio
async def test_start_and_fight_a_provacao_through_the_buttons(database):
    await _seed(database)
    service = OathService(database[1], "ocaso", (TRIAL,))
    client = _Client(oath_router(service, {}))
    now = datetime.now(UTC)
    async with database[1].begin() as session:
        session.add(
            OathCycle(
                server_id="ocaso",
                cycle_key="teste",
                trial_id=TRIAL.trial_id,
                status="open",
                opens_at=now - timedelta(minutes=1),
                deadline_at=now + timedelta(hours=1),
                grace_ends_at=now + timedelta(hours=2),
                ruleset_version="oath_v1",
            )
        )
    hub = await client.click(A, "oath:hub")
    assert "Provação de Teste" in hub.text and "oath:solo" in _buttons(hub)
    combat = await client.click(A, "oath:solo")
    assert combat.text.startswith("☄️ <i>")
    packed = [item for item in _buttons(combat) if item.startswith("oa:")]
    assert packed, "the combat must use the Juramento callback"
    assert OathCombatCallback.unpack(packed[0]).action_index >= 0
    assert await client.click(A, packed[0]) is not None
    assert (await client.click(A, "oath:hub")).text.startswith("⚜️ <b>Juramento</b>")
    confirm = await client.click(A, "oath:out")
    assert "oath:outy" in _buttons(confirm)
    ended = await client.click(A, "oath:outy")
    assert ended.text.startswith("🏳️ <b>Provação Abandonada</b>")
    await client.bot.session.close()


@pytest.mark.asyncio
async def test_build_roster_and_choose_through_the_buttons(database):
    await seed_expedition(database)
    service = ExpeditionService(database[1], "ocaso", (ROUTE,))
    client = _Client(expedition_router(service, {}))
    hub = await client.click(LEADER, "exp:hub")
    assert "Rota de Teste" in hub.text
    # Cada jogador cuida da própria inscrição: cada um vê só o seu botão.
    for actor in (LEADER, OFFICER, MEMBER_A):
        screen = await client.click(actor, "exp:hub")
        toggles = [item for item in _buttons(screen) if item.startswith("exp:t:")]
        assert len(toggles) == 1
        last = await client.click(actor, toggles[0])
    assert "3/6" in last.text
    async with database[1].begin() as session:
        expedition = await session.scalar(select(Expedition))
        now = datetime.now(UTC)
        expedition.starts_at = now - timedelta(minutes=1)
        expedition.ends_at = now + timedelta(hours=71)
    await service.run_maintenance()
    active = await client.click(LEADER, "exp:hub")
    assert "<b>Estágio</b> · <code>1/3" in active.text
    options = [item for item in _buttons(active) if item.startswith("exp:c:")]
    assert len(options) == 3
    done = await client.click(LEADER, options[0])
    # As opções somem; o ✅ no cartão é o registro da escolha.
    assert "✅" in done.text
    assert not [item for item in _buttons(done) if item.startswith("exp:c:")]
    await client.bot.session.close()


def test_scheduler_registers_both_jobs():
    from asterion.bot.round_scheduler import build_round_scheduler

    job_ids = {job.id for job in build_round_scheduler().get_jobs()}
    assert {"oath-upkeep", "oath-rounds", "expedition-upkeep", "expedition-rounds"} <= job_ids


@pytest.mark.asyncio
async def test_expedition_hub_shows_tag_numeric_date_and_remove_buttons(database):
    await seed_expedition(database)
    service = ExpeditionService(database[1], "ocaso", (ROUTE,))
    client = _Client(expedition_router(service, {}))
    hub = await client.click(LEADER, "exp:hub")
    assert "📅 <b>Partida</b> · <code>" in hub.text
    assert "Segunda" not in hub.text
    first = next(item for item in _buttons(hub) if item.startswith("exp:t:"))
    after = await client.click(LEADER, first)
    assert "#1 " not in after.text and "<b>[" in after.text  # [TAG] antes do nome
    assert "❤️ <code>" in after.text  # HP de cada participante
    texts = [b.text for row in after.reply_markup.inline_keyboard for b in row]
    assert "❌ Retirar" in texts and "📝 Inscrever" not in texts
    # Sem Atualizar; Retornar e Menu Principal no fim.
    assert "🔄 Atualizar" not in texts
    assert texts[-2:] == ["↩️ Retornar", "🏠 Menu Principal"]
    assert "Guilda" not in after.text.split("Participantes")[0].split("<i>")[0]
    # Retirar: a própria inscrição sai da lista.
    out = await client.click(LEADER, first)
    assert "0/6" in out.text
    texts = [b.text for row in out.reply_markup.inline_keyboard for b in row]
    assert "📝 Inscrever" in texts


async def _open_now(database) -> None:
    now = datetime.now(UTC)
    async with database[1].begin() as session:
        session.add(
            OathCycle(
                server_id="ocaso",
                cycle_key="teste",
                trial_id=TRIAL.trial_id,
                status="open",
                opens_at=now - timedelta(minutes=1),
                deadline_at=now + timedelta(hours=1),
                grace_ends_at=now + timedelta(hours=2),
                ruleset_version="oath_v1",
            )
        )


def _acts(message) -> bool:
    markup = getattr(message, "reply_markup", None)
    return any(
        (button.callback_data or "").startswith("oa:")
        for row in (markup.inline_keyboard if markup else ())
        for button in row
    )


class _Chat:
    def __init__(self, actor):
        self.chat = Chat(id=actor, type="private")


@pytest.mark.asyncio
async def test_room_and_shared_round_through_the_buttons(database):
    await _seed(database)
    service = OathService(database[1], "ocaso", (TRIAL,))
    await _open_now(database)
    client = _Client(oath_router(service, {}))
    room = await client.click(A, "oath:room")
    assert "Participantes" in room.text and "oath:begin" in _buttons(room)
    listed = await client.click(B, "oath:hub")
    join = next(item for item in _buttons(listed) if item.startswith("oath:j:"))
    joined = await client.click(B, join)
    assert "2/4" in joined.text and "oath:begin" not in _buttons(joined)
    # A sala de quem espera se atualiza sozinha.
    refresh, _ = _room_timer(service, {})(_Chat(B), UUID(hex=join.split(":")[2]))
    tick = await refresh()
    assert "2/4" in tick.screen.text and tick.seconds == 2.0
    fight = await client.click(A, "oath:begin")
    assert "[AUR] [AUR]" not in fight.text and "[AUR] Beta" in fight.text and "⏳" in fight.text
    chosen = await client.click(A, next(i for i in _buttons(fight) if i.startswith("oa:")))
    assert "✅" in chosen.text and not _acts(chosen)
    view = await service.foreground(A)
    refresh, _ = _combat_timer(service)(_Chat(A), view.activity_id)
    assert (await refresh()).seconds == 2.0
    other = await client.click(B, "oath:go")
    assert "✅" in other.text
    resolved = await client.click(B, next(i for i in _buttons(other) if i.startswith("oa:")))
    assert _acts(resolved)
    # A tela de quem já tinha escolhido passa sozinha para o turno novo.
    tick = await refresh()
    assert "✅" not in tick.screen.text and tick.seconds > 2
    await service.abandon(A)
    ended = await refresh()
    assert "encerrada" in ended.screen.text and ended.seconds is None
    await client.bot.session.close()


@pytest.mark.asyncio
async def test_community_notice_reaches_the_group(database):
    await _seed(database)
    service = OathService(database[1], "ocaso", (TRIAL,))
    await _open_now(database)
    async with database[1]() as session:
        cycle = await session.scalar(select(OathCycle))
    payload = {"kind": "open", "cycle_id": str(cycle.id)}
    bot = AsyncMock()
    bot.get_me.return_value.username = "asterion_bot"
    await register_oath_notices(service, None, None)(payload, bot=bot)
    bot.send_message.assert_not_awaited()
    await register_oath_notices(service, -100, 7)(payload, bot=bot)
    # Com a arte provisória do Juramento (assets/menu), o aviso sai como foto com legenda.
    sent = bot.send_photo.await_args
    assert (sent.args[0], sent.kwargs["message_thread_id"]) == (-100, 7)
    assert "Juramento das Guildas" in sent.kwargs["caption"]
    assert sent.kwargs["reply_markup"].inline_keyboard[0][0].callback_data == GROUP_BUTTON
    # No grupo: quem tem Guilda é levado ao bot; quem não tem recebe o alerta.
    handler = oath_group_router(service).callback_query.handlers[0].callback
    query = AsyncMock()
    query.bot.me.return_value.username = "asterion_bot"
    query.from_user.id = A
    await handler(query)
    assert query.answer.await_args.kwargs["url"].endswith("asterion_bot?start=juramento")
    query.from_user.id = 1
    await handler(query)
    assert query.answer.await_args.args == ("Você não faz parte de nenhuma Guilda.",)
    assert query.answer.await_args.kwargs == {"show_alert": True}


def test_oath_notices_go_to_the_chosen_community_topic():
    from types import SimpleNamespace

    from asterion.bot.oath_handlers import oath_notice_target

    def target(env, chat=None, topic=None):
        return oath_notice_target(
            SimpleNamespace(app_env=env, community_chat_id=chat, community_oath_topic_id=topic)
        )

    assert target("production") == (-1003918371529, 299)
    assert target("test") == (None, None)  # bot local não avisa a comunidade
    assert target("production", -100) == (-100, None)
    assert target("production", -100, 7) == (-100, 7)
