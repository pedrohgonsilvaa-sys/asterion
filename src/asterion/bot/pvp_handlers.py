"""Telegram adapters for Duelo and Arena da Vigília (GDD v1.6.0 §14, §39.4)."""

from __future__ import annotations

import asyncio
from collections.abc import Iterable

from aiogram import Bot, F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from asterion.application.account import filter_private_notices
from asterion.application.belt import FLASK_ACTION, BeltService
from asterion.application.pvp import (
    PvpCombatView,
    PvpError,
    PvpHubView,
    PvpNotice,
    PvpOutcome,
    PvpResultView,
    PvpService,
    QueueView,
    RoomView,
)
from asterion.bot.combat_ui import PvpCombatCallback
from asterion.bot.creation_handlers import present
from asterion.bot.guilds_ui import unpack
from asterion.bot.pvp_flask_ui import NO_FLASK, render_flasks
from asterion.bot.pvp_ui import (
    ROOM_PROMPT_REF,
    error_text,
    render_arena,
    render_create_room,
    render_duel_arena,
    render_hall,
    render_history,
    render_join_room,
    render_level_ranking,
    render_pvp,
    render_ranking,
    render_surrender_confirm,
    render_targets,
    render_vigil,
)
from asterion.bot.text_prompt import (
    PROMPTS,
    HasPrompt,
    PendingPrompt,
    consume_reply,
    show_on_prompt,
)
from asterion.domain.combat import choice_state

# Barra da fila (v1.78): a tela da fila é redesenhada a cada 15s, por até 10 minutos.
QUEUE_TICK_SECONDS = 15
QUEUE_MAX_TICKS = 40


# Última mensagem de PvP de cada jogador: a luta e a Sala são redesenhadas nela, em vez de
# encher o chat. Só em memória: depois de um reinício a próxima tela chega como mensagem nova.
_LIVE: dict[int, int] = {}
_IN_PLACE = (PvpCombatView, PvpResultView, RoomView)


async def _edit_in_place(bot: Bot, chat_id: int, message_id: int, screen) -> bool:
    """Troca texto e botões (a imagem da mensagem fica). False = mande uma nova."""
    common = {
        "chat_id": chat_id,
        "message_id": message_id,
        "reply_markup": screen.keyboard,
        "parse_mode": screen.parse_mode,
    }
    for edit, field in ((bot.edit_message_caption, "caption"), (bot.edit_message_text, "text")):
        try:
            await edit(**common, **{field: screen.text})
            return True
        except TelegramBadRequest as error:
            reason = error.message.lower()
            if "not modified" in reason:
                return True
            if "no caption" not in reason:
                return False
    return False


async def allowed_notices(sessions, server_id: str, notices) -> list[PvpNotice]:
    """A luta e o resultado são a própria tela do jogador e sempre se atualizam; só os
    demais avisos respeitam a preferência de notificações."""
    live = [item for item in notices if isinstance(item.view, (PvpCombatView, PvpResultView))]
    rest = [item for item in notices if item not in live]
    return live + await filter_private_notices(sessions, server_id, rest, "competitive")


async def deliver_notices(bot: Bot, notices: Iterable[PvpNotice]) -> None:
    """Best effort: the state is durable and every screen can be reopened."""
    for notice in notices:
        screen = render_pvp(notice.view)
        try:
            known = _LIVE.get(notice.telegram_id)
            if known is not None and isinstance(notice.view, _IN_PLACE):
                if await _edit_in_place(bot, notice.telegram_id, known, screen):
                    continue
            sent = await bot.send_message(
                notice.telegram_id,
                screen.text,
                reply_markup=screen.keyboard,
                parse_mode=screen.parse_mode,
            )
        except TelegramAPIError:
            continue
        message_id = getattr(sent, "message_id", None)
        if message_id is not None:
            _LIVE[notice.telegram_id] = message_id


def pvp_router(service: PvpService, images: dict[str, str]) -> Router:
    router = Router(name="pvp")
    belt = BeltService(service.sessions, service.server_id)
    queue_watchers: dict[int, asyncio.Task] = {}

    async def watch_queue(actor: int, message: Message) -> None:
        """Enche a barra com o tempo; para quando a fila acaba ou a tela não é mais editável."""
        try:
            for _ in range(QUEUE_MAX_TICKS):
                await asyncio.sleep(QUEUE_TICK_SECONDS)
                try:
                    view = await service.foreground(actor)
                except PvpError:
                    return
                if not isinstance(view, QueueView):
                    return
                try:
                    await present(message, render_pvp(view), images, edit=True)
                except TelegramAPIError:
                    return
        finally:
            queue_watchers.pop(actor, None)

    def start_queue_watch(actor: int, message: Message) -> None:
        previous = queue_watchers.pop(actor, None)
        if previous is not None:
            previous.cancel()
        queue_watchers[actor] = asyncio.create_task(watch_queue(actor, message))
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")

    async def finish(query: CallbackQuery, outcome: PvpOutcome) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            sent = await present(query.message, render_pvp(outcome.view), images, edit=True)
            _LIVE[query.from_user.id] = sent or query.message.message_id
        allowed = await allowed_notices(
            service.sessions, service.server_id, outcome.notices
        )
        await deliver_notices(query.bot, allowed)

    async def fail(query: CallbackQuery, error: PvpError) -> None:
        await query.answer(error_text(error.code), show_alert=True)

    @router.message(CommandStart())
    @router.message(Command("menu"))
    async def resume_foreground(message: Message) -> None:
        if message.from_user is None:
            raise SkipHandler
        view = await service.foreground(message.from_user.id)
        if view is None:
            raise SkipHandler
        sent = await present(message, render_pvp(view), images)
        if sent:
            _LIVE[message.from_user.id] = sent

    async def show(query: CallbackQuery, screen) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.in_({"pvp:hub", "pvp:ref", "pvp:vig"}))
    async def hub(query: CallbackQuery) -> None:
        """Arena (§7.1) e Arena da Vigília (§7.2); uma atividade aberta tem prioridade."""
        try:
            view = await service.resume(query.from_user.id)
        except PvpError as error:
            await fail(query, error)
            return
        if isinstance(view, PvpHubView):
            if query.data == "pvp:hub":
                await show(query, render_arena())
                return
            ranking = await service.ranking(query.from_user.id)
            position = ranking.own.position if ranking.own is not None else None
            await show(query, render_vigil(view, position=position))
            return
        await finish(query, PvpOutcome(view))

    @router.callback_query(F.data.regexp(r"^pvp:rank(:\d+)?$"))
    async def ranking(query: CallbackQuery) -> None:
        parts = (query.data or "").split(":")
        try:
            view = await service.ranking(
                query.from_user.id, page=int(parts[2]) if len(parts) == 3 else 0
            )
        except PvpError as error:
            await fail(query, error)
            return
        await show(query, render_ranking(view))

    def _page(data: str | None) -> int:
        parts = (data or "").split(":")
        return int(parts[2]) if len(parts) == 3 else 0

    @router.callback_query(F.data.regexp(r"^pvp:hist(:\d+)?$"))
    async def history(query: CallbackQuery) -> None:
        """📜 Histórico da Arena (MD da Arena §12)."""
        try:
            view = await service.history(query.from_user.id, page=_page(query.data))
        except PvpError as error:
            await fail(query, error)
            return
        await show(query, render_history(view))

    @router.callback_query(F.data.regexp(r"^pvp:hall(:\d+)?$"))
    async def hall(query: CallbackQuery) -> None:
        """🏛️ Salão da Vigília (MD da Arena §15): abre na Crônica encerrada mais recente."""
        parts = (query.data or "").split(":")
        view = await service.hall(
            query.from_user.id, page=int(parts[2]) if len(parts) == 3 else None
        )
        await show(query, render_hall(view))

    # ---- Arena de Duelo (MD da Arena §6 a §11; Fase C3 §15) --------------------

    @router.callback_query(F.data == "pvp:ad")
    async def duel_arena(query: CallbackQuery) -> None:
        """⚔️ Arena de Duelo: Criar Duelo e Entrar em Duelo levam à Arena aberta, se houver."""
        await show(query, render_duel_arena())

    async def room_action(query: CallbackQuery, method, *args) -> None:
        try:
            outcome = await method(query.from_user.id, *args)
        except PvpError as error:
            await fail(query, error)
            return
        await finish(query, outcome)

    @router.callback_query(F.data == "pvp:rm:new")
    async def create_room_menu(query: CallbackQuery) -> None:
        try:
            current = await service.room(query.from_user.id)
        except PvpError as error:
            await fail(query, error)
            return
        await show(query, render_pvp(current) if current is not None else render_create_room())

    @router.callback_query(F.data.regexp(r"^pvp:rm:mk:[1-4]$"))
    async def create_room(query: CallbackQuery) -> None:
        await room_action(query, service.create_room, int((query.data or "").rsplit(":", 1)[1]))

    @router.callback_query(F.data == "pvp:rm:join")
    async def join_room_prompt(query: CallbackQuery) -> None:
        """🔑 Entrar em Duelo: edita a tela atual e espera o código digitado."""
        try:
            current = await service.room(query.from_user.id)
        except PvpError as error:
            await fail(query, error)
            return
        if current is not None:
            await show(query, render_pvp(current))
            return
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, render_join_room(), images, edit=True)
            PROMPTS.open(query.from_user.id, ROOM_PROMPT_REF, query.message)

    @router.message(F.text, HasPrompt(ROOM_PROMPT_REF))
    async def join_room_code(message: Message, prompt: PendingPrompt) -> None:
        text = message.text or ""
        await consume_reply(message)
        PROMPTS.close(message.from_user.id)
        try:
            outcome = await service.join_room(message.from_user.id, text)
        except PvpError as error:
            message_id = await show_on_prompt(
                message, prompt, render_join_room(error_text(error.code)), images
            )
            PROMPTS.follow(message.from_user.id, prompt, message_id=message_id)
            return
        shown = await show_on_prompt(message, prompt, render_pvp(outcome.view), images)
        if shown:
            _LIVE[message.from_user.id] = shown
        allowed = await allowed_notices(
            service.sessions, service.server_id, outcome.notices
        )
        await deliver_notices(message.bot, allowed)

    @router.callback_query(F.data == "pvp:rm:ready")
    async def ready_room(query: CallbackQuery) -> None:
        await room_action(query, service.ready_room)

    @router.callback_query(F.data == "pvp:rm:leave")
    async def leave_room(query: CallbackQuery) -> None:
        await room_action(query, service.leave_room)

    @router.callback_query(F.data == "pvp:rm:cancel")
    async def cancel_room(query: CallbackQuery) -> None:
        await room_action(query, service.cancel_room)

    @router.callback_query(F.data == "pvp:rm:start")
    async def start_room(query: CallbackQuery) -> None:
        await room_action(query, service.start_room)

    @router.callback_query(F.data == "pvp:rm:swap")
    async def swap_team(query: CallbackQuery) -> None:
        await room_action(query, service.swap_team)

    @router.callback_query(F.data == "pvp:rm:fight")
    async def start_room_fight(query: CallbackQuery) -> None:
        await room_action(query, service.start_room_fight)

    @router.callback_query(F.data.regexp(r"^rank:level(:\d+)?$"))
    async def level_ranking(query: CallbackQuery) -> None:
        parts = (query.data or "").split(":")
        view = await service.level_ranking(page=int(parts[2]) if len(parts) == 3 else 0)
        await show(query, render_level_ranking(view))

    @router.callback_query(F.data == "pvp:q")
    async def enter_queue(query: CallbackQuery) -> None:
        try:
            outcome = await service.enter_queue(query.from_user.id)
        except PvpError as error:
            await fail(query, error)
            return
        await finish(query, outcome)
        if isinstance(outcome.view, QueueView) and isinstance(query.message, Message):
            start_queue_watch(query.from_user.id, query.message)

    @router.callback_query(F.data == "pvp:leave")
    async def leave_queue(query: CallbackQuery) -> None:
        try:
            outcome = await service.leave_queue(query.from_user.id)
        except PvpError as error:
            await fail(query, error)
            return
        await finish(query, outcome)

    async def by_token(query: CallbackQuery, method) -> None:
        try:
            token = (query.data or "").rsplit(":", 1)[1]
            outcome = await method(query.from_user.id, unpack(token))
        except PvpError as error:
            await fail(query, error)
            return
        except (IndexError, ValueError):
            await query.answer(error_text("not_found"), show_alert=True)
            return
        await finish(query, outcome)

    @router.callback_query(F.data.startswith("pvp:sur:"))
    async def surrender_confirm(query: CallbackQuery) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            token = (query.data or "").rsplit(":", 1)[1]
            await present(query.message, render_surrender_confirm(token), images, edit=True)

    @router.callback_query(F.data.startswith("pvp:suy:"))
    async def surrender(query: CallbackQuery) -> None:
        await by_token(query, service.surrender)

    @router.callback_query(PvpCombatCallback.filter())
    async def fight(query: CallbackQuery, callback_data: PvpCombatCallback) -> None:
        try:
            view = await service.resume(query.from_user.id)
            if (
                not isinstance(view, PvpCombatView)
                or view.battle.activity_id.hex != callback_data.activity
            ):
                await finish(query, PvpOutcome(view))
                return
            if callback_data.target == "b":
                await query.answer("Esta ação ainda está em recarga.", show_alert=True)
                return
            if callback_data.action_index == FLASK_ACTION and callback_data.target in {"s", "r"}:
                fresh = callback_data.combat_version == view.battle.combat.version
                if callback_data.target == "r" or not fresh:
                    await finish(query, PvpOutcome(view))
                    return
                state, key = view.battle.combat, view.battle.combat_actor_key
                options, stock = await belt.flasks(
                    query.from_user.id, choice_state(state, key), key
                )
                if not options:
                    await query.answer(NO_FLASK, show_alert=True)
                    return
                await show(
                    query,
                    render_flasks(
                        state,
                        options,
                        stock,
                        lambda index, target: PvpCombatCallback.for_intent(
                            view.battle.activity_id, state.version, index, target
                        ).pack(),
                        image_key=view.battle.context,
                    ),
                )
                return
            if callback_data.target == "s":
                if callback_data.combat_version == view.battle.combat.version:
                    await show(query, render_targets(view, callback_data.action_index))
                else:
                    await finish(query, PvpOutcome(view))
                return
            outcome = await service.action(
                query.from_user.id,
                view.match_id,
                callback_data.combat_version,
                callback_data.action_index,
                callback_data.target,
            )
        except PvpError as error:
            await fail(query, error)
            return
        await finish(query, outcome)

    return router
