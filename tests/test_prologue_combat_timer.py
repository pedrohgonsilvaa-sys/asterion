"""Luta do Prólogo: Arte em recarga continua na tela e o turno vencido se atualiza sozinho."""

import asyncio
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramNetworkError, TelegramRetryAfter
from aiogram.methods import EditMessageCaption

from asterion.application.prologue import PrologueService
from asterion.application.road import RoadService
from asterion.application.world import WorldService
from asterion.bot import combat_timer
from asterion.bot.combat_handlers import combat_router
from asterion.bot.combat_ui import CombatCallback, art_cooldown_notice, render_combat
from asterion.bot.creation_ui import Screen
from asterion.domain.prologue import PROFILE
from tests.test_creation_ui import callback_update
from tests.test_prologue_persistence import character


@pytest.fixture
def prologue(database):
    return PrologueService(database[1], "ocaso", PROFILE)


def _labels(screen):
    return [button.text for row in screen.keyboard.inline_keyboard for button in row]


async def test_art_on_cooldown_stays_as_a_button_with_the_turns_left(prologue, database):
    await character(database)
    view = await prologue.enter(1)
    view = await prologue.action(1, view.activity_id, view.combat.version, "art")
    assert view.combat.result is None
    assert _labels(render_combat(view))[:3] == [
        "⚔️ Atacar", "🛡️ Defender", "⏳🗡️ Golpe de Guarda (1)"
    ]
    assert art_cooldown_notice(view.combat, "art") == (
        "🗡️ Golpe de Guarda está em tempo de recarga, falta 1 turno."
    )


async def test_overdue_turn_redraws_the_fight_by_itself(
    prologue, database, _frozen_turn_clock, monkeypatch
):
    await character(database)
    sent = []

    async def request(_bot, method, timeout=None):
        sent.append(method)
        return True

    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(side_effect=request)
    dispatcher = Dispatcher()
    dispatcher.include_router(
        combat_router(
            prologue,
            {},
            WorldService(database[1], "ocaso"),
            RoadService(database[1], "ocaso"),
        )
    )
    waits = 0

    async def sleep(seconds):
        nonlocal waits
        waits += 1
        if waits > 3:
            raise asyncio.CancelledError
        _frozen_turn_clock["t"] += seconds

    monkeypatch.setattr(combat_timer, "_ENABLED", True)
    monkeypatch.setattr(combat_timer.ticker, "_sleep", sleep)
    # O relógio é um só para todos os testes: sem isto, a tarefa que outro teste deixou aberta
    # (presa ao laço asyncio dele) quebraria o ``await`` abaixo.
    monkeypatch.setattr(combat_timer.ticker, "_tasks", {})
    view = await prologue.enter(1)
    data = CombatCallback(
        activity=view.activity_id.hex, version=view.combat.version, action="attack"
    ).pack()
    await dispatcher.feed_raw_update(bot, callback_update(data, 2, actor=1))
    before = len(sent)
    for task in list(combat_timer.ticker._tasks.values()):
        with pytest.raises(asyncio.CancelledError):
            await task
    after = (await prologue.resume(1)).combat
    assert after.version > view.combat.version + 1  # o turno vencido foi gasto
    assert len(sent) > before


@pytest.mark.parametrize("caption", [True, False])
@pytest.mark.parametrize(
    ("failure", "wait"),
    [
        (TelegramRetryAfter(EditMessageCaption(), "flood", 7), 7.0),
        (TelegramNetworkError(EditMessageCaption(), "queda"), 1.0),
    ],
)
async def test_failed_edit_is_repeated_instead_of_leaving_the_old_turn(failure, wait, caption):
    waits = []

    async def sleep(seconds):
        waits.append(seconds)

    bot = AsyncMock()
    edit = bot.edit_message_caption if caption else bot.edit_message_text
    edit.side_effect = [failure, True]
    ticker = combat_timer.CombatTicker(sleep=sleep)
    assert await ticker._edit(bot, 1, 2, Screen("turno", "x", None, "HTML"), caption) is caption
    assert waits == [wait] and edit.await_count == 2
