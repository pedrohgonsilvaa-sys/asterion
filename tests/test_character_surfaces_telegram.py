
from aiogram.methods import EditMessageText, SendMessage


def _message_update(text, *, actor, update_id, reply_to=None):
    message = {
        "message_id": 801,
        "date": 1,
        "from": {"id": actor, "is_bot": False, "first_name": "Player"},
        "chat": {"id": actor, "type": "private"},
        "text": text,
        "entities": [],
    }
    if reply_to is not None:
        message["reply_to_message"] = reply_to
    return {"update_id": update_id, "message": message}


def _last_screen(bot):
    for call in reversed(bot.session.make_request.call_args_list):
        method = call.args[1]
        if isinstance(method, (SendMessage, EditMessageText)) and getattr(method, "text", None):
            return method
    raise AssertionError("Telegram did not receive a screen update")


def _button(screen, label):
    for row in screen.reply_markup.inline_keyboard:
        for button in row:
            if button.text == label:
                return button
    raise AssertionError(f"Button {label!r} not found in current Telegram screen")


def _check_callbacks(screen):
    for row in screen.reply_markup.inline_keyboard:
        for button in row:
            assert len(button.callback_data.encode("utf-8")) < 64


