"""Tela sem arte sobre mensagem com foto: a legenda muda e a foto fica (sem banco)."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from aiogram.exceptions import TelegramBadRequest
from aiogram.methods import EditMessageText

from asterion.bot.creation_handlers import edit_screen
from asterion.bot.creation_ui import Screen


class _PhotoBot:
    """Telegram recusa editar texto de mensagem com foto; legenda é aceita."""

    def __init__(self) -> None:
        self.caption: str | None = None

    async def edit_message_text(self, text, **_):
        raise TelegramBadRequest(
            method=EditMessageText(chat_id=1, message_id=7, text=text),
            message="Bad Request: there is no text in the message to edit",
        )

    async def edit_message_caption(self, *, caption, **_):
        self.caption = caption


def _message(bot: _PhotoBot):
    return SimpleNamespace(chat=SimpleNamespace(id=1, type="private"), bot=bot)


def test_screen_without_art_over_photo_changes_caption_and_keeps_photo():
    bot = _PhotoBot()
    screen = Screen("📋 <b>Novo Anúncio</b>", "market", None, "HTML")
    assert asyncio.run(edit_screen(_message(bot), 7, screen, {})) is True
    assert bot.caption == "📋 <b>Novo Anúncio</b>"


def test_long_text_over_photo_falls_back_to_new_message():
    bot = _PhotoBot()
    screen = Screen("x" * 1025, "market", None, "HTML")
    assert asyncio.run(edit_screen(_message(bot), 7, screen, {})) is False
    assert bot.caption is None
