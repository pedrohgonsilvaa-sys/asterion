"""Luta única da Ruptura pelos botões do bot: todos juntos, tela viva, fim e avisos."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from aiogram.types import Message
from sqlalchemy import delete, select, update

from asterion.application.world_event_veu import NOTICE_TOPIC, VeuEventService, VeuEventUpkeep
from asterion.application.world_event_veu_combat import EngineRoundSimulator
from asterion.application.world_event_veu_views import (
    CommunityNoticeView,
    FallView,
    PanelView,
    VeuEventViews,
)
from asterion.bot import combat_timer
from asterion.bot import world_event_veu_handlers as handlers
from asterion.infrastructure.db.models import (
    Character,
    OutboxMessage,
    VeuEventEnemyDecision,
    VeuEventNucleus,
    VeuEventOccurrence,
    VeuEventParticipant,
    VeuEventRound,
)
from tests.test_world_event_veu_application import (  # noqa: F401  (fixture automática)
    SERVER,
    SLOT,
    _characters,
    fixed_draw,
)
from tests.test_world_event_veu_ui import _callbacks, _screen


class _Bot:
    """Aperta botões do roteador real e guarda a última tela de cada jogador."""

    def __init__(self, service, monkeypatch):
        self.views = VeuEventViews(service)
        self.router = handlers.veu_event_router(service, self.views, {})
        self.screens: dict[int, object] = {}
        self.alerts: list[str] = []

        async def present(message, screen, images, *, edit=False):
            self.screens[message.chat.id] = screen

        monkeypatch.setattr(handlers, "present", present)

    async def press(self, actor: int, data: str):
        message = MagicMock(spec=Message)
        message.chat = SimpleNamespace(id=actor, type="private")

        async def answer(text=None, show_alert=False):
            if text:
                self.alerts.append(text)

        query = SimpleNamespace(
            data=data, from_user=SimpleNamespace(id=actor), message=message, answer=answer
        )
        for handler in self.router.callback_query.handlers:
            if all([await f.call(query) for f in handler.filters or ()]):
                await handler.callback(query)
                return self.screens.get(actor)
        raise AssertionError(f"botão sem resposta: {data}")


async def _telegrams(database, characters):
    async with database[1]() as session:
        return [(await session.get(Character, c)).telegram_id for c in characters]


async def _live(database, base, count, monkeypatch):
    """Evento de agora (os botões usam o relógio real), começado pelo ciclo automático."""
    svc = VeuEventService(database[1], SERVER, EngineRoundSimulator())
    characters = await _characters(database, count, base=base)
    await VeuEventUpkeep(svc).tick(SLOT)
    occurrence = (await svc.get_or_create_occurrence(SLOT)).id
    now = datetime.now(UTC)
    async with database[1].begin() as session:
        await session.execute(
            update(VeuEventOccurrence)
            .where(VeuEventOccurrence.id == occurrence)
            .values(
                entry_closes_at=now + timedelta(minutes=15),
                deadline_at=now + timedelta(minutes=60),
            )
        )
    return svc, occurrence, characters, _Bot(svc, monkeypatch)


@pytest.mark.asyncio
async def test_everyone_fights_together_and_the_last_click_resolves_with_damage(
    database, monkeypatch
):
    svc, occurrence, characters, bot = await _live(database, 860000, 3, monkeypatch)
    actors = await _telegrams(database, characters)
    panel = await bot.press(actors[0], "veu:hub")
    assert _callbacks(panel) == ["veu:enter", "wev:hub", "menu:back"]
    for actor in actors:
        await bot.press(actor, "veu:enter")
    first = await bot.press(actors[0], "veu:fight")
    assert first.text.count("🟩") >= 30 and first.text.count("⏳") == 3
    before = await svc.nucleus_enemy_state(occurrence, "A")
    targets = await bot.press(actors[0], "veu:a:atk:A:1")
    code = _callbacks(targets)[0]
    assert code.startswith("veu:t:atk:A:1:VEU-")
    acted = await bot.press(actors[0], code)
    assert "✅" in acted.text and _callbacks(acted) == ["veu:a:con:A:1", "veu:leave"]
    await bot.press(actors[1], code)
    assert await svc.nucleus_enemy_state(occurrence, "A") == before  # falta um
    await bot.press(actors[2], code)
    after = await svc.nucleus_enemy_state(occurrence, "A")
    enemy = code.rsplit(":", 1)[1]
    assert float(after[enemy]["hp"]) < float(before[enemy]["hp"])
    async with database[1]() as session:
        round_ = await session.scalar(select(VeuEventRound))
    assert round_.state == "RESOLVED"
    assert {key for key, values in round_.result["metrics"].items() if values[0] > 0} == {
        str(character) for character in characters
    }
    assert not bot.alerts


def test_the_running_bot_resolves_rounds_with_the_combat_engine():
    """Sem o motor, a rodada fechada pelo último clique não causava dano nenhum."""
    import inspect

    from asterion.bot import runtime

    assert "VeuEventService(SessionFactory, settings.server_id, EngineRoundSimulator())" in (
        inspect.getsource(runtime)
    )


@pytest.mark.asyncio
async def test_fallen_idle_and_fled_players_see_the_right_screen(database, monkeypatch):
    svc, occurrence, characters, bot = await _live(database, 861000, 3, monkeypatch)
    actors = await _telegrams(database, characters)
    for actor in actors:
        await bot.press(actor, "veu:enter")
    now = datetime.now(UTC)
    async with database[1].begin() as session:
        fallen = await session.get(VeuEventParticipant, (occurrence, characters[0]))
        fallen.hp, fallen.current_nucleus_id = 0, None
        fallen.defeated_at, fallen.reentry_available_at = now, now + timedelta(minutes=2)
        idle = await session.get(VeuEventParticipant, (occurrence, characters[1]))
        idle.current_nucleus_id, idle.nucleus_removed_at = None, now
    screen = await bot.press(actors[0], "veu:fight")
    assert screen.text.startswith("💀 <b>Derrota</b>") and "❤️" in screen.text
    await bot.press(actors[0], "veu:enter")
    assert "Faltam 1 min e" in bot.alerts[-1]
    screen = await bot.press(actors[1], "veu:fight")
    assert screen.text.startswith("🚪 <b>Luta Abandonada</b>")
    assert "Turno 1" in (await bot.press(actors[1], "veu:enter")).text  # volta na hora
    left = await bot.press(actors[2], "veu:leave")
    assert "veu:enter" in _callbacks(left)
    assert await bot.views.outcome(actors[2], occurrence) is None


@pytest.mark.asyncio
async def test_victory_ranks_rewards_and_queues_one_notice_per_fact(database, monkeypatch):
    svc, occurrence, characters, bot = await _live(database, 862000, 2, monkeypatch)
    actors = await _telegrams(database, characters)
    for actor in actors:
        await bot.press(actor, "veu:enter")
    seen = []
    for _ in range(5):
        now = datetime.now(UTC)
        async with database[1].begin() as session:
            nucleus = await session.scalar(
                select(VeuEventNucleus).where(VeuEventNucleus.state == "ATIVA")
            )
            seen.append(nucleus.nucleus_key)
            # Um golpe por inimigo não cabe em um turno: deixa só um de pé.
            first = sorted(nucleus.enemy_state)[0]
            nucleus.enemy_state = {
                key: {**data, "hp": "1" if key == first else "0"}
                for key, data in nucleus.enemy_state.items()
            }
            await session.execute(
                update(VeuEventParticipant).values(significant_actions=20, hp=None)
            )
        round_ = await svc.open_round(occurrence, nucleus.nucleus_key, now=now)
        async with database[1].begin() as session:  # sem resposta inimiga: heróis de teste
            await session.execute(delete(VeuEventEnemyDecision))
        for actor in actors:
            await bot.press(actor, f"veu:a:atk:{nucleus.nucleus_key}:{round_.round_number}")
        await svc.reevaluate_progress(occurrence, now=datetime.now(UTC))
        if len(seen) == 1:
            moved = await bot.press(actors[0], "veu:fight")
            assert "o grupo avança junto" in moved.text
    assert len(set(seen)) == 5 and seen[-1] == "I"
    assert (await bot.views.outcome(actors[0], occurrence)).kind == "settling"
    await svc.settle_occurrence(occurrence)
    final = handlers.render_panel(await bot.views.outcome(actors[0], occurrence))
    assert "🕳️ <b>Ruptura Contida</b>" in final.text and "🥇" in final.text
    assert "🎁 <b>Recompensas:</b>" in final.text and "Coroas" in final.text
    async with database[1]() as session:
        rows = (
            await session.scalars(select(OutboxMessage).where(OutboxMessage.topic == NOTICE_TOPIC))
        ).all()
    assert sorted(row.payload["kind"] for row in rows) == ["open", "phase2", "phase3", "victory"]
    deliver = handlers.register_veu_community_notices(bot.views, -100, 7)
    me = AsyncMock(return_value=SimpleNamespace(username="bot"))
    sender = SimpleNamespace(send_message=AsyncMock(), send_photo=AsyncMock(), me=me)
    for row in rows:
        await deliver(row.payload, bot=sender)
    assert sender.send_message.await_count == 4
    assert all(c.kwargs["message_thread_id"] == 7 for c in sender.send_message.await_args_list)


def test_the_screen_and_the_picture_change_alone_when_the_turn_changes(monkeypatch):
    event = uuid4()
    reads = [
        _screen(event_id=event, round_number=1),
        _screen(event_id=event, round_number=1, acted=True, seconds_left=5),
        _screen(event_id=event, round_number=2),
    ]
    settling = [PanelView("settling"), PanelView("final", victory=False)]

    class _Views:
        async def fight_screen(self, actor):
            if reads:
                return reads.pop(0)
            raise handlers.VeuEventError("event_not_running")

        async def names(self, keys):
            return {}

        async def outcome(self, actor, occurrence_id=None):
            return settling.pop(0)

    pictures = []

    async def edit_screen(message, message_id, screen, images):
        pictures.append((screen.image_key, screen.media_variant, screen.text))
        return True

    monkeypatch.setattr(handlers, "edit_screen", edit_screen)
    monkeypatch.setattr(handlers, "POLL_SECONDS", 0)
    bot = SimpleNamespace(edit_message_caption=AsyncMock())

    async def scenario():
        refresh, expire = handlers._combat_timer(_Views(), {})(
            SimpleNamespace(chat=SimpleNamespace(id=5)), event
        )

        async def no_wait(seconds):
            return None

        await combat_timer.CombatTicker(sleep=no_wait)._run(
            bot, 5, 99, refresh, expire, redraw_first=False
        )

    asyncio.run(scenario())
    assert [text.count("Turno 2") for _, _, text in pictures] == [0, 1, 0]
    assert pictures[0][0] != pictures[1][0]  # outro monstro no turno 2
    assert "Fenda Colapsada" in pictures[-1][2]  # o fim chega sozinho


def test_the_rupture_has_its_own_topic_apart_from_the_flagelos(monkeypatch):
    from asterion.bot import round_scheduler
    from asterion.bot.flagelo_handlers import NOTICE_CHAT_ID, NOTICE_TOPIC_ID
    from asterion.config import Settings

    monkeypatch.setenv("ASTERION_COMMUNITY_VEU_TOPIC_ID", "")
    base = Settings(_env_file=None).model_copy(
        update={"community_chat_id": None, "community_events_topic_id": None}
    )

    def targets(**values):
        found = {}
        settings = base.model_copy(update=values)
        monkeypatch.setattr(round_scheduler, "get_settings", lambda: settings)
        for name in ("register_veu_community_notices", "register_flagelo_notices"):
            monkeypatch.setattr(
                round_scheduler, name, lambda *args, name=name: found.update({name: args[1:3]})
            )
        round_scheduler.build_round_scheduler()
        return (
            found["register_veu_community_notices"],
            found["register_flagelo_notices"],
        )

    official = ((NOTICE_CHAT_ID, 294), (NOTICE_CHAT_ID, NOTICE_TOPIC_ID))
    assert targets(app_env="production") == official
    assert targets(app_env="test", community_chat_id=NOTICE_CHAT_ID) == official
    assert targets(app_env="test") == ((None, None), (None, None))  # bot local não avisa
    other = targets(app_env="production", community_chat_id=-100, community_veu_topic_id=7)
    assert other == ((-100, 7), (-100, None))


def test_community_notices_have_no_button_and_fit_a_photo_caption():
    from asterion.bot.flagelo_ui import visible_length

    view = CommunityNoticeView(20, (), _screen().enemies)
    for kind in ("open", "phase2", "phase3", "victory", "collapse"):
        screen = handlers.render_community_notice(kind, view)
        assert screen.keyboard is None and visible_length(screen.text) <= 1024
    boss = handlers.render_community_notice("phase3", view)
    assert boss.text.startswith("👑 <b>O Rei que Não Existe</b>") and "20" not in boss.text
    alone = handlers.render_community_notice("collapse", CommunityNoticeView(0, (), ()))
    assert "Ninguém atravessou" in alone.text


def test_fall_screen_keeps_watching_for_the_end():
    screen = handlers.render_fall(FallView("defeat", uuid4(), _screen().enemies, 3, 90))
    assert screen.timer.startswith("veu:")
    assert _callbacks(screen) == ["veu:enter", "veu:hub", "menu:back"]
    button = screen.keyboard.inline_keyboard[0][0]
    assert button.text == "⏳⚔️ Voltar à Luta (90s)"


def test_fallen_player_watches_the_fight():
    fight = _screen()
    view = FallView(
        "defeat", fight.event_id, fight.enemies, 3, 0, uuid4(), fight.group,
        ({"kind": "enemy_defeated", "enemy": fight.enemies[0].code},),
    )
    screen = handlers.render_fall(view)
    assert fight.group[0].name in screen.text and "caiu." in screen.text
    assert "Turno 3" in screen.text
    assert screen.keyboard.inline_keyboard[0][0].text == "⚔️ Voltar à Luta"


@pytest.mark.asyncio
async def test_a_recharging_button_only_warns(database, monkeypatch):
    svc, occurrence, characters, bot = await _live(database, 868000, 1, monkeypatch)
    (actor,) = await _telegrams(database, characters)
    await bot.press(actor, "veu:enter")
    await bot.press(actor, "veu:a:def:A:1")
    assert not bot.alerts
    await svc.open_round(occurrence, "A", now=datetime.now(UTC))  # no jogo, o agendador
    await bot.press(actor, "veu:a:def:A:2")
    assert bot.alerts == ["Defender está em tempo de recarga, falta 1 turno."]
