"""Botão ``🔄 Atualizar`` em todas as telas, para destravar uma tela parada.

O botão entra por um middleware de saída, sem mexer em cada tela. O toque nunca
repete uma ação (ataque, compra, uso de item): só reabre uma tela de consulta,
redesenha a luta do Desbravar ou faz o mesmo que ``/menu``.
"""

from __future__ import annotations

import contextlib
import re
from collections import OrderedDict
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any

from aiogram import BaseMiddleware, Bot, Dispatcher, F, Router
from aiogram.client.session.middlewares.base import BaseRequestMiddleware, NextRequestMiddlewareType
from aiogram.exceptions import TelegramBadRequest
from aiogram.methods import TelegramMethod
from aiogram.methods.base import Response, TelegramType
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    MessageEntity,
    Update,
)

from asterion.application.road import RoadService
from asterion.bot.creation_handlers import present
from asterion.bot.road_ui import render_road

REFRESH_CALLBACK = "ui:refresh"
REFRESH_LABEL = "🔄 Atualizar"

# Somente telas de consulta: reabrir qualquer uma delas não muda nada no jogo.
_VIEW_CALLBACK = re.compile(
    r"^(?:[a-z_]+:(?:root|hub)(?::[a-z0-9]+)*"
    r"|flg:f:[a-z0-9_]+|flg:now|menu:back|character:professions|community:open|pvp:ref|pvp:vig|pvp:rank|gb:ref"
    r"|kb:a|kb:ac:[0-9]+(?::[0-9]+)?|kb:ae:[a-z0-9]+|kb:cm:[0-9]+)$"
)
_REMEMBERED = 5000


def with_refresh(markup: InlineKeyboardMarkup) -> InlineKeyboardMarkup:
    """Cópia do teclado com ``🔄 Atualizar`` na última linha.

    Tela que já tem o próprio Atualizar fica com ele, apenas ganhando o emoji.
    """
    if any("Atualizar" in button.text for row in markup.inline_keyboard for button in row):
        rows = [
            [
                button.model_copy(update={"text": REFRESH_LABEL})
                if button.text == "Atualizar"
                else button
                for button in row
            ]
            for row in markup.inline_keyboard
        ]
        return InlineKeyboardMarkup(inline_keyboard=rows)
    button = InlineKeyboardButton(text=REFRESH_LABEL, callback_data=REFRESH_CALLBACK)
    return InlineKeyboardMarkup(inline_keyboard=[*markup.inline_keyboard, [button]])


class RefreshButtonMiddleware(BaseRequestMiddleware):
    """Acrescenta o botão a todo teclado enviado em conversa privada."""

    async def __call__(
        self,
        make_request: NextRequestMiddlewareType[TelegramType],
        bot: Bot,
        method: TelegramMethod[TelegramType],
    ) -> Response[TelegramType]:
        markup = getattr(method, "reply_markup", None)
        chat_id = getattr(method, "chat_id", None)
        if (
            isinstance(markup, InlineKeyboardMarkup)
            and markup.inline_keyboard
            and isinstance(chat_id, int)
            and chat_id > 0
        ):
            method.reply_markup = with_refresh(markup)
        return await make_request(bot, method)


class LastViewMiddleware(BaseMiddleware):
    """Guarda, por mensagem, a última tela de consulta aberta nela."""

    def __init__(self) -> None:
        self._views: OrderedDict[tuple[int, int], str] = OrderedDict()

    def view_of(self, message: Message) -> str | None:
        return self._views.get((message.chat.id, message.message_id))

    async def __call__(
        self,
        handler: Callable[[Any, dict[str, Any]], Awaitable[Any]],
        event: CallbackQuery,
        data: dict[str, Any],
    ) -> Any:
        if event.message is not None and event.data != REFRESH_CALLBACK:
            key = (event.message.chat.id, event.message.message_id)
            self._views.pop(key, None)
            # Depois de concluir um Feito, Atualizar reabre o detalhe dele.
            opened = (event.data or "").replace("kb:cl:", "kb:ae:", 1)
            if _VIEW_CALLBACK.match(opened):
                self._views[key] = opened
                while len(self._views) > _REMEMBERED:
                    self._views.popitem(last=False)
        return await handler(event, data)


def refresh_router(
    dispatcher: Dispatcher,
    views: LastViewMiddleware,
    road: RoadService,
    images: dict[str, str],
) -> Router:
    router = Router(name="refresh")

    @router.callback_query(F.data == REFRESH_CALLBACK, F.message.chat.type == "private")
    async def refresh(query: CallbackQuery, bot: Bot, event_update: Update) -> None:
        message = query.message
        if not isinstance(message, Message):
            await query.answer("Envie /menu para recarregar.", show_alert=True)
            return
        target = views.view_of(message)
        if target is not None:
            # Sem o teclado antigo: reabrir o Menu não pode abandonar a presa do PvPvE.
            replay = query.model_copy(
                update={
                    "data": target,
                    "message": message.model_copy(update={"reply_markup": None}),
                }
            )
            await dispatcher.feed_update(
                bot, Update(update_id=event_update.update_id, callback_query=replay)
            )
        else:
            view = await road.resume(query.from_user.id)
            if view is not None and (
                view.kind in {"combat", "exploration"} or view.kind.startswith("pvpve_")
            ):
                await present(message, render_road(view), images, edit=True)
            else:
                command = Message(
                    message_id=message.message_id,
                    date=datetime.now(UTC),
                    chat=message.chat,
                    from_user=query.from_user,
                    text="/menu",
                    entities=[MessageEntity(type="bot_command", offset=0, length=5)],
                )
                await dispatcher.feed_update(
                    bot, Update(update_id=event_update.update_id, message=command)
                )
        # A tela reaberta pode já ter respondido ao toque.
        with contextlib.suppress(TelegramBadRequest):
            await query.answer()

    return router
