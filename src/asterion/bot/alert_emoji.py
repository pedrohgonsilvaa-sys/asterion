"""Todo pop-up do sistema (aviso que pisca) começa com um emoji (v1.9)."""

from __future__ import annotations

from aiogram import Bot
from aiogram.client.session.middlewares.base import BaseRequestMiddleware, NextRequestMiddlewareType
from aiogram.methods import AnswerCallbackQuery, TelegramMethod
from aiogram.methods.base import Response, TelegramType

ALERT_EMOJI = "⚠️"


def with_alert_emoji(text: str) -> str:
    """Põe o emoji de aviso na frente, se a mensagem ainda não começar com um emoji."""
    stripped = text.lstrip()
    if not stripped or not (stripped[0].isalnum() or stripped[0] in "¿¡(\"'«“"):
        return text
    return f"{ALERT_EMOJI} {stripped}"


class AlertEmojiMiddleware(BaseRequestMiddleware):
    """Aplica `with_alert_emoji` a todo pop-up (`show_alert`) de botão."""

    async def __call__(
        self,
        make_request: NextRequestMiddlewareType[TelegramType],
        bot: Bot,
        method: TelegramMethod[TelegramType],
    ) -> Response[TelegramType]:
        if isinstance(method, AnswerCallbackQuery) and method.show_alert and method.text:
            method.text = with_alert_emoji(method.text)
        return await make_request(bot, method)
