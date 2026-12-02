from unittest.mock import AsyncMock, MagicMock

from asterion.bot.polling import BOT_COMMANDS, register_bot_commands


def test_start_is_the_only_native_command_with_friendly_description():
    assert [(c.command, c.description) for c in BOT_COMMANDS] == [
        ("start", "Abrir o Asterion")
    ]


async def test_register_bot_commands_publishes_start_to_native_menu():
    bot = MagicMock()
    bot.set_my_commands = AsyncMock()

    await register_bot_commands(bot)

    bot.set_my_commands.assert_awaited_once_with(BOT_COMMANDS)


