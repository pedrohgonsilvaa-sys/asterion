from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application.road import CHARNECA, RoadView
from asterion.application.world import WorldService
from asterion.bot.road_ui import (
    render_current_local,
)
from asterion.bot.world_handlers import world_router
from asterion.bot.world_ui import render_adventure
from asterion.infrastructure.db.models import Character, WorldState
from tests.test_creation_ui import callback_update
from tests.test_road_integration import _seed_road


def _callbacks(screen):
    return [
        button.callback_data
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]


def _buttons(screen):
    return {
        button.callback_data: button.text
        for row in screen.keyboard.inline_keyboard
        for button in row
    }


def _button(screen, label):
    return next(
        button
        for row in screen.keyboard.inline_keyboard
        for button in row
        if button.text == label
    )


def test_adventure_hub_exposes_only_shared_activities():
    screen = render_adventure()
    # Fluxo de UI aprovado §1.5: Desbravar, Masmorras e Retornar.
    # Entrega 2c (2026-11-29): Refúgio do Ocaso entra no menu Aventura.
    assert set(_callbacks(screen)) == {"tdo:explore", "dungeon:known", "refuge:local", "menu:back"}






def test_local_is_the_entry_for_explore_without_hunt_or_round():
    local = render_current_local(
        RoadView(
            "charneca",
            uuid4(),
            CHARNECA,
            name="Aster",
            hp=120,
            max_hp=200,
            vigor=75,
            max_vigor=100,
            familiar=True,
            brazier_label="Braseiro do Vento Morto",
        ),
        explore_state="available",
    )
    # Decisão do autor 2026-11-29: Caçada e Ronda saíram do jogo.
    assert "road:hunt" not in _callbacks(local)
    assert "world:round" not in _callbacks(local)
    assert _buttons(local)["road:explore:start"] == "Desbravar"
    assert "road:round:new:5" not in _callbacks(local)
    assert _buttons(local)["road:route:refuge"] == "↩️ Retornar"
    # v1.0.18: nas Terras do Ocaso o hub do Refúgio substitui "Viajar".
    assert "world:map:fromlocal" not in _callbacks(local)
    assert "❤️ HP · 120/200" in local.text
    assert "⚡ Vigor · 75/100" in local.text






@pytest.mark.asyncio
async def test_stale_road_callbacks_on_unknown_location_only_restore_safe_menu(database):
    actor = 883410
    _, road = await _seed_road(database, actor=actor)
    async with database[1].begin() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == actor)
        )
        assert character is not None
        character_id = character.id
        world_state = await session.get(WorldState, character_id)
        assert world_state is not None
        world_state.location = "corrupt.location.not_registered"

    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(
        world_router(WorldService(database[1], "ocaso"), {}, road=road)
    )
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)

    for update_id, callback in enumerate(
        ("road:route:charneca", "road:explore:start"),
        start=883411,
    ):
        await dispatcher.feed_raw_update(
            bot,
            callback_update(callback, update_id=update_id, actor=actor),
        )
        response = next(
            call.args[1]
            for call in reversed(bot.session.make_request.call_args_list)
            if getattr(call.args[1], "text", None) is not None
        )
        assert "⚠️ Local indisponível" in response.text
        assert "Refúgio do Ocaso" not in response.text
        assert "Terras do Ocaso" not in response.text
        assert [
            button.callback_data
            for row in response.reply_markup.inline_keyboard
            for button in row
        ] == ["menu:back"]

    await dispatcher.feed_raw_update(
        bot,
        callback_update("menu:back", update_id=883420, actor=actor),
    )
    menu = next(
        call.args[1]
        for call in reversed(bot.session.make_request.call_args_list)
        if getattr(call.args[1], "text", None) is not None
    )
    assert "Menu está disponível em modo seguro" in menu.text
    assert "Terras do Ocaso" not in menu.text
    assert "Refúgio do Ocaso" not in menu.text
    assert "Local Atual" not in menu.text

    async with database[1]() as session:
        world_state = await session.get(WorldState, character_id)
        assert world_state is not None
        assert world_state.location == "corrupt.location.not_registered"


@pytest.mark.asyncio
async def test_legacy_oren_entry_without_available_missions_has_local_exit(database):
    actor = 883402
    _, road = await _seed_road(database, actor=actor)
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(
        world_router(WorldService(database[1], "ocaso"), {}, road=road)
    )
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    await dispatcher.feed_raw_update(
        bot,
        callback_update("world:oren", update_id=883403, actor=actor),
    )
    response = bot.session.make_request.call_args.args[1]
    callbacks = [
        button.callback_data
        for row in response.reply_markup.inline_keyboard
        for button in row
    ]
    assert "Não há uma missão disponível" in response.text
    assert callbacks == ["world:local"]

