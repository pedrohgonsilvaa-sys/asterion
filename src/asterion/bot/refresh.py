"""Comandos do botão azul "Menu" do Telegram (``/atualizar`` e atalhos).

Atualizar nunca repete uma ação (ataque, compra, uso de item): só reabre uma tela de
consulta ou faz o mesmo que ``/menu``. Em luta, todo comando volta para a própria luta.
"""

from __future__ import annotations

import contextlib
import re
from collections import OrderedDict
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

from aiogram import BaseMiddleware, Bot, Dispatcher, F, Router
from aiogram.client.session.middlewares.base import BaseRequestMiddleware, NextRequestMiddlewareType
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.methods import AnswerCallbackQuery, TelegramMethod
from aiogram.methods.base import Response, TelegramType
from aiogram.types import (
    CallbackQuery,
    Message,
    MessageEntity,
    Update,
)

from asterion.application.road import RoadService
from asterion.bot.creation_handlers import present
from asterion.bot.road_ui import render_road

# Botão das mensagens antigas, de antes de o Atualizar ficar só no botão azul.
REFRESH_CALLBACK = "ui:refresh"

# Comando do botão azul -> botão do Menu Principal que ele aciona.
SHORTCUTS = {
    "personagem": "character:root",
    "aventura": "adv:hub",
    "arena": "pvp:hub",
    "guilda": "guild:root",
    "mercado": "mkt:root",
}
# Identifica o toque criado a partir de um comando: o Telegram não o conhece.
_COMMAND_QUERY = "cmd:"
_opening: ContextVar[str | None] = ContextVar("opening_shortcut", default=None)

# Somente telas de consulta: reabrir qualquer uma delas não muda nada no jogo.
_VIEW_CALLBACK = re.compile(
    r"^(?:[a-z_]+:(?:root|hub)(?::[a-z0-9]+)*"
    r"|flg:f:[a-z0-9_]+|flg:now|menu:back|character:professions|community:open|pvp:ref|pvp:vig|pvp:rank|gb:ref"
    r"|kb:a|kb:ac:[0-9]+(?::[0-9]+)?|kb:ae:[a-z0-9]+|kb:cm:[0-9]+)$"
)
_REMEMBERED = 5000


class LastViewMiddleware(BaseMiddleware):
    """Guarda a última tela de consulta, por mensagem e por conversa."""

    def __init__(self) -> None:
        self._views: OrderedDict[tuple[int, int], str] = OrderedDict()
        self._latest: OrderedDict[int, str] = OrderedDict()

    def view_of(self, message: Message) -> str | None:
        return self._views.get((message.chat.id, message.message_id))

    def latest(self, chat_id: int) -> str | None:
        """Tela do último toque, se ele foi numa tela de consulta."""
        return self._latest.get(chat_id)

    def forget_latest(self, chat_id: int) -> None:
        self._latest.pop(chat_id, None)

    def remember(self, chat_id: int, message_id: int, data: str) -> None:
        self._views[(chat_id, message_id)] = data
        while len(self._views) > _REMEMBERED:
            self._views.popitem(last=False)

    async def __call__(
        self,
        handler: Callable[[Any, dict[str, Any]], Awaitable[Any]],
        event: CallbackQuery,
        data: dict[str, Any],
    ) -> Any:
        if event.message is not None and event.data != REFRESH_CALLBACK:
            chat_id = event.message.chat.id
            self._views.pop((chat_id, event.message.message_id), None)
            self.forget_latest(chat_id)
            # Depois de concluir um Feito, Atualizar reabre o detalhe dele.
            opened = (event.data or "").replace("kb:cl:", "kb:ae:", 1)
            if _VIEW_CALLBACK.match(opened):
                self.remember(chat_id, event.message.message_id, opened)
                self._latest[chat_id] = opened
                while len(self._latest) > _REMEMBERED:
                    self._latest.popitem(last=False)
        return await handler(event, data)


class CommandTapMiddleware(BaseRequestMiddleware):
    """Completa o toque criado por um comando.

    O aviso de pop-up vira mensagem, e a tela enviada fica registrada para o
    botão Atualizar saber reabri-la.
    """

    def __init__(self, views: LastViewMiddleware) -> None:
        self._views = views

    async def __call__(
        self,
        make_request: NextRequestMiddlewareType[TelegramType],
        bot: Bot,
        method: TelegramMethod[TelegramType],
    ) -> Response[TelegramType]:
        if isinstance(method, AnswerCallbackQuery) and method.callback_query_id.startswith(
            _COMMAND_QUERY
        ):
            if method.text:
                chat_id = int(method.callback_query_id.split(":")[1])
                await bot.send_message(chat_id, method.text, parse_mode=None)
            return True
        result = await make_request(bot, method)
        target = _opening.get()
        if target is not None and isinstance(result, Message) and result.reply_markup:
            self._views.remember(result.chat.id, result.message_id, target)
        return result


def refresh_router(
    dispatcher: Dispatcher,
    views: LastViewMiddleware,
    road: RoadService,
    images: dict[str, str],
    fight: Callable[[int], Awaitable[str | None]],
) -> Router:
    router = Router(name="refresh")

    async def resume_or_menu(message: Message, user, update_id: int, *, edit: bool) -> None:
        """Sem tela para reabrir: redesenha a luta aberta ou faz o mesmo que /menu."""
        view = await road.resume(user.id)
        if view is not None and (
            view.kind in {"combat", "exploration"} or view.kind.startswith("pvpve_")
        ):
            await present(message, render_road(view), images, edit=edit)
            return
        command = Message(
            message_id=message.message_id,
            date=datetime.now(UTC),
            chat=message.chat,
            from_user=user,
            text="/menu",
            entities=[MessageEntity(type="bot_command", offset=0, length=5)],
        )
        await dispatcher.feed_update(bot_of(message), Update(update_id=update_id, message=command))

    def bot_of(message: Message) -> Bot:
        assert message.bot is not None
        return message.bot

    async def tap_from_command(message: Message, data: str, update_id: int) -> None:
        query = CallbackQuery(
            id=f"{_COMMAND_QUERY}{message.chat.id}:{message.message_id}",
            from_user=message.from_user,
            chat_instance=_COMMAND_QUERY,
            data=data,
            # A mensagem é do jogador e não pode ser editada: a tela sai como nova.
            message=message,
        )
        token = _opening.set(data if _VIEW_CALLBACK.match(data) else None)
        try:
            await dispatcher.feed_update(
                bot_of(message), Update(update_id=update_id, callback_query=query)
            )
        finally:
            _opening.reset(token)

    async def back_to_fight(message: Message, user, update_id: int) -> bool:
        """Em luta nenhum comando sai dela: reabre a tela da luta."""
        kind = await fight(user.id)
        if kind is None:
            return False
        if kind == "flagelo":
            await tap_from_command(message, "flg:fight", update_id)
        else:
            await resume_or_menu(message, user, update_id, edit=False)
        return True

    async def in_flagelo(message: Message) -> bool:
        return message.from_user is not None and await fight(message.from_user.id) == "flagelo"

    # O Flagelo não tem retomada no /menu e no /start: sem isto a luta ficaria para trás.
    @router.message(Command("menu", "start"), F.chat.type == "private", in_flagelo)
    async def flagelo_menu(message: Message, event_update: Update) -> None:
        await tap_from_command(message, "flg:fight", event_update.update_id)

    @router.message(Command(*SHORTCUTS), F.chat.type == "private")
    async def shortcut(message: Message, event_update: Update) -> None:
        if message.from_user is None or not message.text:
            return
        name = message.text.split()[0].lstrip("/").split("@")[0]
        if await back_to_fight(message, message.from_user, event_update.update_id):
            return
        await tap_from_command(message, SHORTCUTS[name], event_update.update_id)

    @router.message(Command("atualizar"), F.chat.type == "private")
    async def refresh_command(message: Message, event_update: Update) -> None:
        if message.from_user is None:
            return
        if await back_to_fight(message, message.from_user, event_update.update_id):
            return
        target = views.latest(message.chat.id)
        if target is not None:
            await tap_from_command(message, target, event_update.update_id)
        else:
            await resume_or_menu(
                message, message.from_user, event_update.update_id, edit=False
            )

    async def forget_on_message(handler, event: Message, data: dict[str, Any]) -> Any:
        # Depois de digitar outra coisa, /atualizar não volta a uma tela antiga.
        if not (event.text or "").startswith("/atualizar"):
            views.forget_latest(event.chat.id)
        return await handler(event, data)

    dispatcher.message.outer_middleware(forget_on_message)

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
            await resume_or_menu(message, query.from_user, event_update.update_id, edit=True)
        # A tela reaberta pode já ter respondido ao toque.
        with contextlib.suppress(TelegramBadRequest):
            await query.answer()

    return router
