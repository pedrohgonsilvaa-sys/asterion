from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot

from tests.test_creation_ui import message_update


def _telegram():
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    return bot


def _last_method(bot):
    return bot.session.make_request.call_args.args[1]


def _button(screen, label):
    return next(
        button
        for row in screen.keyboard.inline_keyboard
        for button in row
        if button.text == label
    )


def _command_update(text: str, update_id: int, actor: int):
    update = message_update(text, update_id=update_id, actor=actor)
    update["message"]["entities"] = [
        {"type": "bot_command", "offset": 0, "length": len(text)}
    ]
    return update










@pytest.mark.asyncio
async def test_s4_s5_routers_are_registered_by_runtime(monkeypatch):
    import asterion.bot.runtime as runtime

    settings = SimpleNamespace(
        telegram_bot_enabled=True,
        telegram_bot_token="123456:local-test-token",
        server_id="ocaso",
        creation_images={},
        blocked_character_names=(),
        community_chat_id=None,
        community_market_topic_id=None,
        community_relatos_topic_id=None,
        community_url=None,
        rate_limit_burst=12,
        rate_limit_per_second=4.0,
        contracts_enabled=False,
    )
    monkeypatch.setattr(runtime, "get_settings", lambda: settings)
    runtime.get_bot_runtime.cache_clear()
    bot_runtime = runtime.get_bot_runtime()
    names = {router.name for router in bot_runtime.dispatcher.sub_routers}
    assert {"s4", "s5", "world", "foreground_combat", "character_creation"} <= names
    await bot_runtime.bot.session.close()
    runtime.get_bot_runtime.cache_clear()
