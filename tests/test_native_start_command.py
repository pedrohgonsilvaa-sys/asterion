from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from asterion.bot import polling
from asterion.bot.polling import clear_native_commands


async def test_clear_native_commands_removes_telegram_menu_entry():
    bot = MagicMock()
    bot.delete_my_commands = AsyncMock()

    await clear_native_commands(bot)

    bot.delete_my_commands.assert_awaited_once_with()


async def test_polling_clears_native_commands_before_starting_polling(monkeypatch):
    calls: list[str] = []
    bot = MagicMock()
    bot.session.close = AsyncMock()

    async def delete_my_commands():
        calls.append("delete_my_commands")

    async def start_polling(_bot):
        calls.append("start_polling")

    bot.delete_my_commands = delete_my_commands
    dispatcher = SimpleNamespace(start_polling=start_polling)
    runtime = SimpleNamespace(bot=bot, dispatcher=dispatcher)
    settings = SimpleNamespace(
        telegram_bot_enabled=True, telegram_mode="polling", metrics_port=None
    )
    scheduler = MagicMock()

    monkeypatch.setattr(polling, "get_settings", lambda: settings)
    monkeypatch.setattr(polling, "get_bot_runtime", lambda: runtime)
    monkeypatch.setattr(polling, "warm_photo_file_ids", AsyncMock())
    monkeypatch.setattr(polling, "build_round_scheduler", lambda: scheduler)

    await polling._run()

    assert calls == ["delete_my_commands", "start_polling"]
