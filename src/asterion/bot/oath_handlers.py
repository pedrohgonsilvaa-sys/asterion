"""Telegram adapters for the Juramento (GDD v1.6.0 §22.1)."""

from __future__ import annotations

import logging
from collections.abc import Iterable, Mapping, Sequence
from typing import Any
from uuid import UUID

from aiogram import Bot, F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.exceptions import (
    TelegramAPIError,
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramNotFound,
    TelegramRetryAfter,
)
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from asterion.application.oaths import (
    NOTICE_TOPIC,
    OathError,
    OathNotice,
    OathRoomView,
    OathService,
    OathView,
)
from asterion.application.outbox import OUTBOX_HANDLERS, OutboxRetryLater, PermanentOutboxError
from asterion.bot.combat_timer import Tick
from asterion.bot.combat_timer import register as register_timer
from asterion.bot.combat_ui import OathCombatCallback
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.flagelo_handlers import community_target
from asterion.bot.group_pull import PullRefused, pull_group
from asterion.bot.media import assets_root
from asterion.bot.oath_ui import (
    DEEP_LINK,
    error_text,
    render_abandon_confirm,
    render_community_notice,
    render_fight_over,
    render_oath,
    render_targets,
)

logger = logging.getLogger(__name__)
# Motivo que o Líder vê quando um integrante do Grupo não pôde entrar na sala.
_PULL_REASONS = {
    "no_guild": "não está na sua Guilda",
    "room_gone": "não está na sua Guilda",
    "room_full": "ficou de fora: a sala está cheia",
    "in_room": "já está em outra sala",
    "busy": "está em outra atividade",
}
# Quem já escolheu (ou caiu) espera os outros: a rodada pode fechar a qualquer momento.
POLL_SECONDS = 2.0
GROUP_BUTTON = "oathgroup:open"
# Tópico da comunidade onde saem os avisos do Juramento (decisão do autor 2026-12-24).
OATH_NOTICE_TOPIC_ID = 299


def oath_notice_target(settings) -> tuple[int | None, int | None]:
    """Destino dos avisos do Juramento, com a mesma regra dos Flagelos."""
    return community_target(settings, settings.community_oath_topic_id, OATH_NOTICE_TOPIC_ID)


async def deliver_oath_notices(bot: Bot, notices: Iterable[OathNotice]) -> None:
    """Best effort: every state stays reachable from the Juramento screen."""
    for notice in notices:
        screen = render_oath(notice.view)
        try:
            await bot.send_message(
                notice.telegram_id,
                screen.text,
                reply_markup=screen.keyboard,
                parse_mode=screen.parse_mode,
            )
        except TelegramAPIError:
            continue


async def runtime_oath_notifier(notices: Sequence[OathNotice]) -> None:
    from asterion.bot.runtime import get_bot_runtime

    await deliver_oath_notices(get_bot_runtime().bot, notices)


def _combat_timer(service: OathService):
    """Vigia da luta: a tela muda sozinha quando a rodada fecha ou um aliado escolhe."""

    def factory(message: Message, activity_id: UUID):
        async def refresh() -> Tick | None:
            view = await service.foreground(message.chat.id)
            if view is None or view.activity_id != activity_id:
                return Tick(render_fight_over(), None, None)
            waiting = view.round.acted or view.round.down
            wait = POLL_SECONDS if waiting else view.round.seconds_left
            return Tick(render_oath(view), None, float(wait) if wait > 0 else POLL_SECONDS)

        async def expire() -> None:
            # O job de 2 s fecha a rodada vencida; a próxima leitura já mostra o resultado.
            return None

        return refresh, expire

    return factory


def _room_timer(service: OathService, images: dict[str, str]):
    """Vigia da sala: mostra quem entra e sai, e vira a luta quando ela começa."""

    def factory(message: Message, room_id: UUID):
        async def refresh() -> Tick | None:
            actor = message.chat.id
            view = await service.foreground(actor)
            if view is None:
                try:
                    view = await service.hub(actor)
                except OathError:
                    return None
            if isinstance(view, OathRoomView) and view.room_id == room_id:
                return Tick(render_oath(view), None, POLL_SECONDS)
            await present(message, render_oath(view), images, edit=True)
            return None

        async def expire() -> None:
            return None

        return refresh, expire

    return factory


def _community_photo() -> FSInputFile | None:
    """Arte provisória do aviso do Juramento no grupo; None se o arquivo não existir."""
    path = assets_root() / "menu" / "menu_guilda.v01.jpg"
    return FSInputFile(path) if path.is_file() else None


def register_oath_notices(service: OathService, chat_id: int | None, topic_id: int | None):
    """Liga os avisos de abertura e resultado do Juramento ao grupo da comunidade."""

    async def deliver(payload: Mapping[str, Any], *, bot: Any = None) -> None:
        if chat_id is None:
            logger.info("oath notice %s dropped: no community chat", payload.get("kind"))
            return
        view = await service.notice_payload(str(payload["kind"]), UUID(str(payload["cycle_id"])))
        if view is None:
            raise PermanentOutboxError("oath cycle not found")
        if bot is None:
            from asterion.bot.runtime import get_bot_runtime

            bot = get_bot_runtime().bot
        text = render_community_notice(view)
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⚜️ Abrir Juramento", callback_data=GROUP_BUTTON)]
            ]
        )
        # Arte provisória das Guildas (trocar quando a arte oficial existir).
        photo = _community_photo()
        try:
            if photo is not None and len(text) <= 1024:
                await bot.send_photo(
                    chat_id,
                    photo,
                    caption=text,
                    parse_mode="HTML",
                    reply_markup=keyboard,
                    **({"message_thread_id": topic_id} if topic_id is not None else {}),
                )
                return
            if photo is not None:
                await bot.send_photo(
                    chat_id,
                    photo,
                    **({"message_thread_id": topic_id} if topic_id is not None else {}),
                )
            kwargs: dict[str, Any] = {
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML",
                "reply_markup": keyboard,
            }
            if topic_id is not None:
                kwargs["message_thread_id"] = topic_id
            await bot.send_message(**kwargs)
        except TelegramRetryAfter as error:
            raise OutboxRetryLater(error.retry_after, str(error)) from error
        except (TelegramForbiddenError, TelegramNotFound, TelegramBadRequest) as error:
            raise PermanentOutboxError(f"{type(error).__name__}: {error}") from error

    OUTBOX_HANDLERS[NOTICE_TOPIC] = deliver
    return deliver


def oath_group_router(service: OathService) -> Router:
    """Botão dos avisos no grupo: leva ao privado do bot, ou avisa quem não tem Guilda."""
    router = Router(name="oaths-group")

    @router.callback_query(F.data == GROUP_BUTTON)
    async def open_from_group(query: CallbackQuery) -> None:
        if not await service.in_guild(query.from_user.id):
            await query.answer("Você não faz parte de nenhuma Guilda.", show_alert=True)
            return
        me = await query.bot.me()
        await query.answer(url=f"https://t.me/{me.username}?start={DEEP_LINK}")

    return router


def oath_router(service: OathService, images: dict[str, str], groups=None) -> Router:
    router = Router(name="oaths")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")
    register_timer("oath_trial", _combat_timer(service))
    register_timer("oath_room", _room_timer(service, images))

    async def finish(query: CallbackQuery, view: OathView) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, render_oath(view), images, edit=True)

    async def run(query: CallbackQuery, method) -> None:
        try:
            view = await method(query.from_user.id)
        except OathError as error:
            await query.answer(error_text(error.code), show_alert=True)
            return
        await finish(query, view)

    @router.message(CommandStart(deep_link=True, magic=F.args == DEEP_LINK))
    async def deep_link(message: Message) -> None:
        if message.from_user is None:
            raise SkipHandler
        try:
            view = await service.foreground(message.from_user.id)
            view = view or await service.enter(message.from_user.id)
        except OathError as error:
            await message.answer(error_text(error.code))
            return
        await present(message, render_oath(view), images)

    @router.message(CommandStart())
    @router.message(Command("menu"))
    async def resume_foreground(message: Message) -> None:
        if message.from_user is None:
            raise SkipHandler
        view = await service.foreground(message.from_user.id)
        if view is None:
            raise SkipHandler
        await present(message, render_oath(view), images)

    @router.callback_query(F.data == "oath:hub")
    async def hub(query: CallbackQuery) -> None:
        await run(query, service.enter)

    @router.callback_query(F.data == "oath:last")
    async def last(query: CallbackQuery) -> None:
        await run(query, service.last_result)

    @router.callback_query(F.data == "oath:solo")
    async def solo(query: CallbackQuery) -> None:
        await run(query, service.start_solo)

    @router.callback_query(F.data == "oath:room")
    async def open_room(query: CallbackQuery) -> None:
        actor = query.from_user.id
        try:
            before = await service.hub(actor)
            view = await service.open_room(actor)
        except OathError as error:
            await query.answer(error_text(error.code), show_alert=True)
            return
        await finish(query, view)
        # Reabrir a mesma sala não chama o Grupo de novo.
        opened = isinstance(view, OathRoomView) and not isinstance(before, OathRoomView)
        if groups is not None and opened:
            await pull(query, view.room_id)

    async def pull(query: CallbackQuery, room_id: UUID) -> None:
        """Quem segue o Líder entra na sala dele; os outros recebem o convite."""

        async def enter(actor: int) -> Screen:
            try:
                return render_oath(await service.join_room(actor, room_id))
            except OathError as error:
                reason = _PULL_REASONS.get(error.code, "não pode entrar no Juramento agora")
                raise PullRefused(reason) from error

        await pull_group(
            query.bot,
            groups,
            query.from_user.id,
            emoji="⚜️",
            title="o Juramento",
            enter_callback=f"oath:j:{room_id.hex}",
            join=enter,
            undo=service.leave_room,
            images=images,
        )

    @router.callback_query(F.data == "oath:begin")
    async def begin(query: CallbackQuery) -> None:
        await run(query, service.start_room)

    @router.callback_query(F.data == "oath:quit")
    async def quit_room(query: CallbackQuery) -> None:
        await run(query, service.leave_room)

    @router.callback_query(F.data.startswith("oath:j:"))
    async def join(query: CallbackQuery) -> None:
        try:
            room_id = UUID(hex=(query.data or "").split(":", 2)[2])
        except ValueError:
            await query.answer(error_text("room_gone"), show_alert=True)
            return
        await run(query, lambda actor: service.join_room(actor, room_id))

    @router.callback_query(F.data == "oath:go")
    async def resume(query: CallbackQuery) -> None:
        view = await service.foreground(query.from_user.id)
        if view is None:
            await run(query, service.hub)
            return
        await finish(query, view)

    @router.callback_query(F.data == "oath:out")
    async def abandon_confirm(query: CallbackQuery) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            view = await service.foreground(query.from_user.id)
            down = view is not None and view.round.down
            await present(query.message, render_abandon_confirm(down=down), images, edit=True)

    @router.callback_query(F.data == "oath:outy")
    async def abandon(query: CallbackQuery) -> None:
        await run(query, service.abandon)

    @router.callback_query(OathCombatCallback.filter())
    async def combat(query: CallbackQuery, callback_data: OathCombatCallback) -> None:
        if callback_data.target == "s":
            view = await service.foreground(query.from_user.id)
            if view is not None and view.combat.version == callback_data.combat_version:
                screen = render_targets(view, callback_data.action_index)
                if screen is not None and isinstance(query.message, Message):
                    await query.answer()
                    await present(query.message, screen, images, edit=True)
                    return
        try:
            view = await service.action(
                query.from_user.id,
                UUID(callback_data.activity),
                callback_data.combat_version,
                callback_data.action_index,
                callback_data.target,
            )
        except OathError as error:
            await query.answer(error_text(error.code), show_alert=True)
            return
        await finish(query, view)

    return router
