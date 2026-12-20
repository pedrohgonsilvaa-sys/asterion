"""Avisos de convite (Grupo e Negociação) enviados a outro jogador.

O aviso rápido do convidador (quem aceitou ou recusou) some sozinho depois de
alguns segundos. O Telegram não deixa o bot mostrar o aviso que some (o
"toast") para outra pessoa, então ele vira uma mensagem curta que o bot apaga.
"""

from __future__ import annotations

import asyncio

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.types import InlineKeyboardMarkup

# Quanto tempo o aviso de resposta fica na conversa antes de sumir.
ANSWER_NOTICE_SECONDS = 30

_pending_deletions: set[asyncio.Task[None]] = set()


async def send_answer_notice(
    bot: Bot,
    telegram_id: int | None,
    text: str,
    markup: InlineKeyboardMarkup | None = None,
    *,
    seconds: int = ANSWER_NOTICE_SECONDS,
) -> None:
    """Envia o aviso de resposta e agenda a remoção dele."""
    if telegram_id is None:
        return
    try:
        sent = await bot.send_message(telegram_id, text, reply_markup=markup)
    except TelegramAPIError:
        return  # O convite continua valendo; o jogador vê o estado na próxima tela.
    task = asyncio.create_task(_delete_later(bot, telegram_id, sent.message_id, seconds))
    _pending_deletions.add(task)
    task.add_done_callback(_pending_deletions.discard)


async def _delete_later(bot: Bot, chat_id: int, message_id: int, seconds: int) -> None:
    await asyncio.sleep(seconds)
    try:
        await bot.delete_message(chat_id, message_id)
    except TelegramAPIError:
        return  # Já foi apagada ou expirou; nada a fazer.
