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


# Emoji de quem não traz um no começo: vale o primeiro grupo com uma palavra no texto.
_KINDS = (
    ("⏳", ("recarga", "aguarde", "espere", "esperar", "turnos", "amanhã", "ainda espera")),
    ("🪙", ("coroas",)),
    ("🧱", ("material", "materiais", "fragmento")),
    ("⚡", ("vigor",)),
    ("🩸", ("vida",)),
    ("🔄", ("atualizad", "desatualizad", "expirad", "abra novamente", "mudou")),
    ("🔒", ("requer", "precisa", "bloquead", "não é possível", "não pode", "durante")),
    (
        "✅",
        ("concluíd", "aceit", "ativada", "desativada", "equipad", "divulgad", "vinculad",
         "compra feita", "salv", "enviad", "vendid", "comprad", "aprendid", "resgatad"),
    ),
)


def popup_text(text: str) -> str:
    """Todo aviso abre com um emoji que chama atenção e segue sem outros."""
    plain = strip_emoji(text)
    if not plain:
        return text
    first = _EMOJI.match(text.strip())
    if first:
        emoji = first.group(0)
    else:
        lowered = plain.lower()
        emoji = next(
            (mark for mark, words in _KINDS if any(word in lowered for word in words)), "⚠️"
        )
    return f"{emoji} {plain}"[:200]


class PopupEmojiMiddleware(BaseRequestMiddleware):
    """Põe um emoji no começo de todo pop-up e aviso rápido (``answerCallbackQuery``)."""

    async def __call__(
        self,
        make_request: NextRequestMiddlewareType[TelegramType],
        bot: Bot,
        method: TelegramMethod[TelegramType],
    ) -> Response[TelegramType]:
        if isinstance(method, AnswerCallbackQuery) and method.text:
            _set_text(method, popup_text(method.text))
        return await make_request(bot, method)


def _set_text(method: Any, text: str) -> None:
    method.text = text
