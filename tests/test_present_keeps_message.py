"""Decisão do autor 2026-11-29: a navegação edita a própria mensagem.

Tela sem imagem sobre uma mensagem com foto mantém a foto e troca só a legenda, em vez
de abrir outra mensagem (caso de ⚔️ Armas no menu de Darian).
"""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back, keyboard


def test_screen_without_image_edits_caption_of_photo_message():
    message = SimpleNamespace(
        chat=SimpleNamespace(id=7, type="private"),
        message_id=42,
        photo=[SimpleNamespace(file_id="foto-do-refugio")],
        edit_caption=AsyncMock(),
        edit_text=AsyncMock(),
        edit_media=AsyncMock(),
        answer=AsyncMock(),
        answer_photo=AsyncMock(),
    )
    screen = Screen("⚔️ <b>Treinamento de Armas</b>", "sem-imagem", keyboard(back("x")), "HTML")

    message_id = asyncio.run(present(message, screen, {}, edit=True))

    assert message_id == 42
    message.edit_caption.assert_awaited_once()
    message.edit_text.assert_not_awaited()
    message.answer.assert_not_awaited()
    message.answer_photo.assert_not_awaited()
