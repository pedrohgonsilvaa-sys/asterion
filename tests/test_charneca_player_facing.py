from unittest.mock import AsyncMock

from aiogram import Bot

from tests.test_creation_ui import message_update


def _telegram():
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    return bot


def _last_method(bot):
    return bot.session.make_request.call_args.args[1]


def _text(method):
    return getattr(method, "text", None) or getattr(method, "caption", None) or ""


def _callbacks(method):
    return [
        button.callback_data
        for row in method.reply_markup.inline_keyboard
        for button in row
    ]


def _command_update(text: str, update_id: int, actor: int):
    update = message_update(text, update_id=update_id, actor=actor)
    update["message"]["entities"] = [
        {"type": "bot_command", "offset": 0, "length": len(text)}
    ]
    return update












