"""Telegram adapters for the Expedição (GDD v1.6.0 §22.2)."""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any
from uuid import UUID

from aiogram import Bot, F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from asterion.application.expedition_fights import NOTICE_TOPIC
from asterion.application.expedition_views import (
    ExpeditionError,
    ExpeditionNotice,
    ExpeditionRoomView,
    ExpeditionView,
)
from asterion.application.expeditions import ExpeditionService
from asterion.application.outbox import OUTBOX_HANDLERS, PermanentOutboxError
from asterion.bot.combat_timer import Tick
from asterion.bot.combat_timer import register as register_timer
from asterion.bot.combat_ui import ExpeditionCombatCallback
from asterion.bot.creation_handlers import present
from asterion.bot.expedition_ui import (
    community_image,
    error_text,
    render_abandon_confirm,
    render_community_notice,
    render_expedition,
    render_fight_over,
    render_targets,
)
from asterion.bot.flagelo_handlers import (
    community_media,
    community_target,
    send_community_notice,
)
from asterion.bot.flagelo_ui import profile_keyboard
from asterion.bot.guilds_ui import unpack
from asterion.bot.telegram_outbox import TelegramOutbox, enqueue_notices

logger = logging.getLogger(__name__)
# Quem já escolheu (ou caiu) espera os outros: a rodada pode fechar a qualquer momento.
POLL_SECONDS = 2.0
# A sala fica aberta por até duas horas: leitura mais espaçada.
ROOM_POLL_SECONDS = 4.0
# Tópico da comunidade dos avisos da Expedição, o mesmo do Juramento (autor, 2026-12-24).
EXPEDITION_NOTICE_TOPIC_ID = 299


def expedition_notice_target(settings) -> tuple[int | None, int | None]:
    """Destino dos avisos da Expedição, com a mesma regra dos Flagelos."""
    return community_target(
        settings, settings.community_expedition_topic_id, EXPEDITION_NOTICE_TOPIC_ID
    )


async def deliver_expedition_notices(
    outbox: TelegramOutbox, notices: Iterable[ExpeditionNotice]
) -> None:
    """Best effort: the state stays reachable from the Expedição screen."""
    await enqueue_notices(outbox, "expedition", notices, render_expedition)


async def runtime_expedition_notifier(notices: Sequence[ExpeditionNotice]) -> None:
    """Começo e fim da luta decididos por um clique: a mensagem sai na hora."""
    from asterion.bot.runtime import get_bot_runtime

    bot: Bot = get_bot_runtime().bot
    for notice in notices:
        screen = render_expedition(notice.view)
        try:
            await bot.send_message(
                notice.telegram_id,
                screen.text,
                reply_markup=screen.keyboard,
                parse_mode=screen.parse_mode,
            )
        except TelegramAPIError:
            continue


def register_expedition_notices(
    service: ExpeditionService,
    chat_id: int | None,
    topic_id: int | None,
    images: Callable[[], Mapping[str, str]] = dict,
):
    """Liga os avisos do chefe (apareceu, caiu, venceu) ao grupo da comunidade."""

    async def deliver(payload: Mapping[str, Any], *, bot: Any = None) -> None:
        if chat_id is None:
            logger.info("expedition notice %s dropped: no community chat", payload.get("kind"))
            return
        expedition_id = str(payload["expedition_id"])
        view = await service.community_payload(str(payload["kind"]), UUID(expedition_id))
        if view is None:
            raise PermanentOutboxError("expedition not found")
        if bot is None:
            from asterion.bot.runtime import get_bot_runtime

            bot = get_bot_runtime().bot
        media = await community_media(community_image(images(), view.route_id), expedition_id)
        keyboard = None
        if view.members:
            keyboard = profile_keyboard(view.members, (await bot.me()).username)
        text = render_community_notice(view)
        await send_community_notice(bot, text, media, chat_id, topic_id, keyboard)

    OUTBOX_HANDLERS[NOTICE_TOPIC] = deliver
    return deliver


async def _no_expiry() -> None:
    """O job de 2 s fecha a rodada vencida; a próxima leitura já mostra o resultado."""
    return None


def _fight_timer(service: ExpeditionService, images: dict[str, str]):
    """Vigia da luta: a tela muda sozinha quando a rodada fecha ou um aliado escolhe."""

    def factory(message: Message, activity_id: UUID):
        async def refresh() -> Tick | None:
            actor = message.chat.id
            view = await service.foreground(actor)
            if view is None or view.activity_id != activity_id:
                try:
                    now = await service.hub(actor)
                except ExpeditionError:
                    now = None
                if isinstance(now, ExpeditionRoomView):
                    # Saiu da luta (parado por três turnos), e os aliados continuam nela.
                    await present(message, render_expedition(now), images, edit=True)
                    return None
                return Tick(render_fight_over(), None, None)
            waiting = view.round.acted or view.round.down
            wait = POLL_SECONDS if waiting else view.round.seconds_left
            return Tick(render_expedition(view), None, float(wait) if wait > 0 else POLL_SECONDS)

        return refresh, _no_expiry

    return factory


def _room_timer(service: ExpeditionService, images: dict[str, str]):
    """Vigia da sala: mostra quem entra e sai, e vira a luta quando ela começa."""

    def factory(message: Message, expedition_id: UUID):
        async def refresh() -> Tick | None:
            actor = message.chat.id
            view = await service.foreground(actor)
            if view is None:
                try:
                    view = await service.hub(actor)
                except ExpeditionError:
                    return None
            if isinstance(view, ExpeditionRoomView) and view.expedition_id == expedition_id:
                return Tick(render_expedition(view), None, ROOM_POLL_SECONDS)
            await present(message, render_expedition(view), images, edit=True)
            return None

        return refresh, _no_expiry

    return factory


def expedition_router(service: ExpeditionService, images: dict[str, str]) -> Router:
    router = Router(name="expeditions")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")
    register_timer("expedition_fight", _fight_timer(service, images))
    register_timer("expedition_room", _room_timer(service, images))

    async def finish(query: CallbackQuery, view: ExpeditionView) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, render_expedition(view), images, edit=True)

    async def fail(query: CallbackQuery, code: str) -> None:
        await query.answer(error_text(code), show_alert=True)

    @router.message(CommandStart())
    @router.message(Command("menu"))
    async def resume_foreground(message: Message) -> None:
        """Só quem ainda está de pé volta direto para a luta; quem caiu segue para o menu."""
        if message.from_user is None:
            raise SkipHandler
        view = await service.foreground(message.from_user.id)
        if view is None or view.round.down:
            raise SkipHandler
        await present(message, render_expedition(view), images)

    @router.callback_query(F.data.in_({"exp:hub", "exp:go"}))
    async def hub(query: CallbackQuery) -> None:
        actor = query.from_user.id
        try:
            await finish(query, await service.foreground(actor) or await service.hub(actor))
        except ExpeditionError as error:
            await fail(query, error.code)

    @router.callback_query(F.data.in_({"exp:boss", "exp:leave", "exp:outy"}))
    async def room(query: CallbackQuery) -> None:
        method = {
            "exp:boss": service.enter_boss,
            "exp:leave": service.leave_boss,
            "exp:outy": service.abandon,
        }[query.data]
        try:
            view = await method(query.from_user.id)
        except ExpeditionError as error:
            await fail(query, error.code)
            return
        await finish(query, view)

    @router.callback_query(F.data == "exp:out")
    async def abandon_confirm(query: CallbackQuery) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, render_abandon_confirm(), images, edit=True)

    @router.callback_query(ExpeditionCombatCallback.filter())
    async def combat(query: CallbackQuery, callback_data: ExpeditionCombatCallback) -> None:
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
        except ExpeditionError as error:
            await fail(query, error.code)
            return
        await finish(query, view)

    @router.callback_query(F.data == "exp:last")
    async def last(query: CallbackQuery) -> None:
        try:
            await finish(query, await service.last_result(query.from_user.id))
        except ExpeditionError as error:
            await fail(query, error.code)

    @router.callback_query(F.data == "exp:n")
    async def selected_name(query: CallbackQuery) -> None:
        """O nome de quem já está na lista não faz nada; o ❌ ao lado o remove."""
        await query.answer()

    @router.callback_query(F.data.startswith("exp:t:"))
    async def toggle(query: CallbackQuery) -> None:
        try:
            token = (query.data or "").rsplit(":", 1)[1]
            view = await service.toggle_roster(query.from_user.id, unpack(token))
        except ExpeditionError as error:
            await fail(query, error.code)
            return
        except (IndexError, ValueError):
            await fail(query, "not_found")
            return
        await finish(query, view)

    @router.callback_query(F.data.startswith("exp:c:"))
    async def choose(query: CallbackQuery) -> None:
        try:
            _, _, token, stage, option = (query.data or "").split(":")
            view = await service.choose(query.from_user.id, unpack(token), int(stage), int(option))
        except ExpeditionError as error:
            await fail(query, error.code)
            return
        except ValueError:
            await fail(query, "not_found")
            return
        await finish(query, view)

    return router
