"""Pop-ups do Telegram sem emoji (v3.0).

O pop-up é o aviso que o Telegram mostra por cima da tela quando um botão é tocado
(``answerCallbackQuery``). Por pedido do autor, nenhum deles leva emoji. Em vez de limpar
cada um dos textos espalhados pelo código, este filtro tira os emojis de todos no momento
do envio.
"""

from __future__ import annotations

import re
from typing import Any

from aiogram import Bot
from aiogram.client.session.middlewares.base import BaseRequestMiddleware, NextRequestMiddlewareType
from aiogram.methods import AnswerCallbackQuery, TelegramMethod
from aiogram.methods.base import Response, TelegramType

_EMOJI = re.compile(
    "["
    "\U0001f000-\U0001faff"  # pictogramas, símbolos, emoticons
    "☀-➿"  # símbolos diversos e dingbats (⚠, ✅, ❌, ✨…)
    "⬀-⯿"  # setas e estrelas (⭐)
    "⌀-⏿"  # técnicos (⏳, ⌛)
    "←-⇿"  # setas
    "■-◿"  # formas geométricas (▶, ◀)
    "〰〽㊗㊙"
    "︎️‍⃣"  # seletores de variação, junção e caixa de tecla
    "\U0001f1e6-\U0001f1ff"  # bandeiras
    "]+"
)


def strip_emoji(text: str) -> str:
    """Tira os emojis do texto e arruma os espaços que sobram."""
    cleaned = _EMOJI.sub("", text)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    return "\n".join(line.strip() for line in cleaned.split("\n")).strip()


class PopupPlainTextMiddleware(BaseRequestMiddleware):
    """Remove os emojis do texto de todo pop-up (``answerCallbackQuery``)."""

    async def __call__(
        self,
        make_request: NextRequestMiddlewareType[TelegramType],
        bot: Bot,
        method: TelegramMethod[TelegramType],
    ) -> Response[TelegramType]:
        if isinstance(method, AnswerCallbackQuery) and method.text:
            _set_text(method, strip_emoji(method.text))
        return await make_request(bot, method)


def _set_text(method: Any, text: str) -> None:
    method.text = text
