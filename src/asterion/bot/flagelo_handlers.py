"""Telegram adapters de O Despertar dos Flagelos.

Callbacks ``flg:*``. A notificação de nascimento/morte (§18) sai pelo Transactional Outbox:
o serviço grava ``flagelo.community_notice`` na mesma transação do fato (uma linha por
ocorrência, ``dedup_key`` única) e o handler abaixo envia ao grupo/tópico da comunidade.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any
from uuid import UUID

from aiogram import F, Router
from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramNotFound,
    TelegramRetryAfter,
)
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from asterion.application.flagelos import NOTICE_TOPIC, FlageloError, FlageloService
from asterion.application.groups import GroupService
from asterion.application.outbox import OUTBOX_HANDLERS, OutboxRetryLater, PermanentOutboxError
from asterion.bot.combat_timer import Tick
from asterion.bot.combat_timer import register as register_timer
from asterion.bot.creation_handlers import present
from asterion.bot.flagelo_ui import (
    ACTION_REGISTERED,
    error_text,
    render_ally_targets,
    render_combat,
    render_consumables,
    render_flagelo,
    render_hub,
    render_notice,
)
from asterion.bot.group_pull import PullRefused, pull_group
from asterion.domain import flagelos as fl

logger = logging.getLogger(__name__)

DEEP_LINK = "flagelo"
_ACTIONS = {"atk": ("attack", None), "def": ("defend", None)}
_ART_SLOTS = {"art1": 1, "art2": 2, "art3": 3}
# Motivo que o Líder vê quando um integrante do Grupo não pôde entrar.
_PULL_REASONS = {
    "busy": "está em outra atividade",
    "reentry_wait": "ainda espera para voltar à luta",
    "full": "a luta está cheia",
    "no_flagelo": "o Flagelo já caiu",
}
# Quando o jogador já agiu (ou espera o próximo turno), a rodada pode fechar antes do prazo
# dele; relê a cada 2 s, que é o intervalo do job que fecha e abre as rodadas.
FLAGELO_POLL_SECONDS = 2.0


def _combat_timer(service: FlageloService):
    """Fábrica do vigia silencioso (``combat_timer``) para o combate do Flagelo.

    A rodada abre e fecha sozinha (prazo de 30 s ou todos agiram). Sem este vigia a tela só
    era redesenhada quando o jogador tocava num botão, e o turno novo não aparecia.
    """

    def factory(message: Message, activity_id: UUID):
        actor = message.chat.id

        async def refresh() -> Tick | None:
            try:
                view = await service.combat_screen(actor)
            except FlageloError:
                return None
            names = await service.names([item.get("character", "") for item in view.history])
            wait = FLAGELO_POLL_SECONDS if view.acted or view.waiting else view.seconds_left
            if wait <= 0:
                wait = FLAGELO_POLL_SECONDS
            return Tick(render_combat(view, names), None, float(wait))

        async def expire() -> None:
            # O job de 2 s resolve a rodada vencida; a próxima leitura já mostra o resultado.
            return None

        return refresh, expire

    return factory


def flagelo_router(
    service: FlageloService, images: dict[str, str], groups: GroupService | None = None
) -> Router:
    router = Router(name="flagelo")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")
    register_timer("flagelo", _combat_timer(service))

    async def show(query: CallbackQuery, screen) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def fail(query: CallbackQuery, error: FlageloError) -> None:
        await query.answer(error_text(error.code, error.seconds), show_alert=True)

    async def combat_of(actor: int):
        screen = await service.combat_screen(actor)
        names = await service.names([item.get("character", "") for item in screen.history])
        return render_combat(screen, names)

    async def combat(query: CallbackQuery) -> None:
        await show(query, await combat_of(query.from_user.id))

    async def join(actor: int):
        """Coloca um integrante puxado pelo Líder na luta, com as regras da entrada normal."""
        try:
            await service.enter(actor)
            return await combat_of(actor)
        except FlageloError as error:
            raise PullRefused(_PULL_REASONS.get(error.code, "não pode entrar agora")) from error

    async def pull(query: CallbackQuery) -> None:
        if groups is None:
            return
        await pull_group(
            query.bot,
            groups,
            query.from_user.id,
            emoji="🔥",
            title="enfrentar o Flagelo",
            enter_callback="flg:enter",
            join=join,
            undo=service.leave,
            images=images,
        )

    @router.message(CommandStart(deep_link=True, magic=F.args == DEEP_LINK))
    async def deep_link(message: Message) -> None:
        try:
            view = await service.hub(message.from_user.id)
        except FlageloError as error:
            await message.answer(error_text(error.code, error.seconds))
            return
        await present(message, render_hub(view), images)

    @router.callback_query(F.data == "flg:hub")
    async def hub(query: CallbackQuery) -> None:
        try:
            view = await service.hub(query.from_user.id)
        except FlageloError as error:
            await fail(query, error)
            return
        await show(query, render_hub(view))

    @router.callback_query(F.data.startswith("flg:f:"))
    async def flagelo(query: CallbackQuery) -> None:
        """Tela do Flagelo (Fase C3 §21.1): Bestiário, Região, Despertar e Enfrentar."""
        region_id = (query.data or "").split(":", 2)[2]
        if region_id not in fl.REGIONS_BY_ID:
            await query.answer(error_text("invalid_action"), show_alert=True)
            return
        try:
            view = await service.hub(query.from_user.id)
        except FlageloError as error:
            await fail(query, error)
            return
        await show(query, render_flagelo(view, region_id))

    @router.callback_query(F.data == "flg:enter")
    async def enter(query: CallbackQuery) -> None:
        try:
            already = await service.fighting(query.from_user.id)
            await service.enter(query.from_user.id)
            await combat(query)
        except FlageloError as error:
            await fail(query, error)
            return
        if not already:
            await pull(query)

    @router.callback_query(F.data == "flg:fight")
    async def fight(query: CallbackQuery) -> None:
        try:
            await combat(query)
        except FlageloError as error:
            if error.code == "not_in_combat":
                await show(query, render_hub(await service.hub(query.from_user.id)))
                return
            await fail(query, error)

    @router.callback_query(F.data == "flg:leave")
    async def leave(query: CallbackQuery) -> None:
        try:
            await service.leave(query.from_user.id)
            await show(query, render_hub(await service.hub(query.from_user.id)))
        except FlageloError as error:
            await fail(query, error)

    async def register(query: CallbackQuery, kind: str, number: int, target: str | None):
        action_type, slot = _ACTIONS.get(kind) or ("art", _ART_SLOTS[kind])
        await service.register_action(
            query.from_user.id, number, action_type, art_slot=slot, target_ref=target
        )

    @router.callback_query(F.data.startswith("flg:a:"))
    async def act(query: CallbackQuery) -> None:
        try:
            _, _, kind, number = (query.data or "").split(":")
            if kind == "con":
                options = await service.consumable_options(query.from_user.id)
                await show(query, render_consumables(options, int(number)))
                return
            if kind not in _ACTIONS and kind not in _ART_SLOTS:
                raise ValueError
            if kind in _ART_SLOTS:
                mode = await service.art_target_mode(query.from_user.id, _ART_SLOTS[kind])
                if mode == "ally":
                    allies = await service.allies(query.from_user.id)
                    if not allies:
                        await query.answer(
                            "Não há aliado disponível para essa Arte.", show_alert=True
                        )
                        return
                    await show(query, render_ally_targets(allies, kind, int(number)))
                    return
            await register(query, kind, int(number), None)
            await combat(query)
        except FlageloError as error:
            await fail(query, error)
        except ValueError:
            await query.answer(error_text("invalid_action"), show_alert=True)

    @router.callback_query(F.data.startswith("flg:cp:"))
    async def consumable_page(query: CallbackQuery) -> None:
        """Páginas da lista de Consumíveis: ``flg:cp:<rodada>:<página>``."""
        try:
            _, _, number, page = (query.data or "").split(":")
            options = await service.consumable_options(query.from_user.id)
            await show(query, render_consumables(options, int(number), int(page)))
        except FlageloError as error:
            await fail(query, error)
        except ValueError:
            await query.answer(error_text("invalid_action"), show_alert=True)

    @router.callback_query(F.data.startswith("flg:c:"))
    async def consumable(query: CallbackQuery) -> None:
        try:
            _, _, number, item_id = (query.data or "").split(":", 3)
            await service.register_action(
                query.from_user.id, int(number), "consumable", target_ref=item_id
            )
            await combat(query)
        except FlageloError as error:
            await fail(query, error)
        except ValueError:
            await query.answer(error_text("invalid_action"), show_alert=True)

    @router.callback_query(F.data.startswith("flg:t:"))
    async def target(query: CallbackQuery) -> None:
        try:
            _, _, kind, number, code = (query.data or "").split(":")
            if kind not in _ART_SLOTS or not code.startswith("c") or len(code) != 33:
                raise ValueError
            await register(query, kind, int(number), f"c:{code[1:]}")
            await combat(query)
        except FlageloError as error:
            await fail(query, error)
        except ValueError:
            await query.answer(error_text("invalid_action"), show_alert=True)

    return router


def register_flagelo_notices(service: FlageloService, chat_id: int | None, topic_id: int | None):
    """Liga o tópico ``flagelo.community_notice`` do Outbox ao grupo da comunidade.

    Sem ``community_chat_id`` configurado o aviso é descartado (registrado no log). O Outbox
    entrega pelo menos uma vez; o ``dedup_key`` já impede gravar o mesmo aviso duas vezes.
    """

    async def deliver(payload: Mapping[str, Any], *, bot: Any = None) -> None:
        if chat_id is None:
            logger.info("flagelo notice %s dropped: no community chat", payload.get("kind"))
            return
        found = await service.notice_payload(UUID(str(payload["event_id"])))
        if found is None:
            raise PermanentOutboxError("flagelo event not found")
        name, short_name, region = found
        if bot is None:
            from asterion.bot.runtime import get_bot_runtime

            bot = get_bot_runtime().bot
        kwargs: dict[str, Any] = {
            "chat_id": chat_id,
            "text": render_notice(str(payload["kind"]), name, short_name, region),
        }
        if topic_id is not None:
            kwargs["message_thread_id"] = topic_id
        # Aponta para o hub do evento no privado do bot (mesmo padrão de link do Chamado).
        me = await bot.get_me()
        if me.username:
            kwargs["reply_markup"] = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="🔥 Despertar dos Flagelos",
                            url=f"https://t.me/{me.username}?start={DEEP_LINK}",
                        )
                    ]
                ]
            )
        try:
            await bot.send_message(**kwargs)
        except TelegramRetryAfter as error:
            raise OutboxRetryLater(error.retry_after, str(error)) from error
        except (TelegramForbiddenError, TelegramNotFound, TelegramBadRequest) as error:
            raise PermanentOutboxError(f"{type(error).__name__}: {error}") from error

    OUTBOX_HANDLERS[NOTICE_TOPIC] = deliver
    return deliver


__all__ = ["flagelo_router", "register_flagelo_notices", "ACTION_REGISTERED"]
