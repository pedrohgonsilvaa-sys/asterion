"""Telegram adapters de A Ruptura do Véu (substitui o World Event regional antigo)."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.world_event_veu import VeuEventError, VeuEventService, VeuNotice
from asterion.application.world_event_veu_views import VeuEventViews
from asterion.bot.creation_handlers import present
from asterion.bot.group_pull import PullRefused, pull_group
from asterion.bot.telegram_outbox import TelegramOutbox, notice_message
from asterion.bot.world_event_veu_ui import (
    ACTION_REGISTERED,
    error_text,
    render_ally_targets,
    render_calendar,
    render_consumables,
    render_events_menu,
    render_notice,
    render_nucleus,
    render_panel,
    render_participants,
    render_targets,
)
from asterion.domain import world_event_veu as ev

_ACTIONS = {"atk": ("attack", None), "def": ("defend", None)}
_ART_SLOTS = {"art1": 1, "art2": 2, "art3": 3}
# Botão fora de hora: além do alerta curto, a tela do Núcleo é redesenhada.
_STALE_ERRORS = frozenset(
    {"decision_window_closed", "action_already_registered", "waiting_next_round", "not_in_nucleus"}
)


async def deliver_veu_notices(
    outbox: TelegramOutbox,
    views: VeuEventViews,
    notices: Iterable[VeuNotice],
    *,
    now: datetime,
) -> None:
    """Avisos de 10 e 5 min: uma mensagem por jogador com a categoria Eventos ligada."""
    pending = list(notices)
    if not pending:
        return
    recipients = await views.notice_recipients()
    messages = [
        notice_message(
            f"veu_event:{notice.minutes}", chat_id, render_notice(notice.minutes), now=now
        )
        for notice in pending
        for chat_id in recipients
    ]
    await outbox.send_many(messages)


def veu_event_router(
    service: VeuEventService, views: VeuEventViews, images: dict[str, str], groups=None
) -> Router:
    router = Router(name="veu_event")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")

    async def show(query: CallbackQuery, screen) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def fail(query: CallbackQuery, error: VeuEventError) -> None:
        await query.answer(error_text(error.code), show_alert=True)

    @router.callback_query(F.data == "wev:hub")
    async def events_menu(query: CallbackQuery) -> None:
        """🌌 Eventos (decisão do autor 2026-11-26 §33.1): Despertar e Ruptura."""
        await show(query, render_events_menu())

    @router.callback_query(F.data.startswith("wev:cal"))
    async def calendar(query: CallbackQuery) -> None:
        """📅 Calendário dos Eventos (Fase C3 §22.2): ``wev:cal:N`` mostra o dia N (0 = Segunda)."""
        digits = (query.data or "").removeprefix("wev:cal:")
        weekday = int(digits) if digits.isdigit() and int(digits) < 7 else None
        await show(query, render_calendar(weekday=weekday))

    @router.callback_query(F.data == "veu:hub")
    async def hub(query: CallbackQuery) -> None:
        try:
            view = await views.panel(query.from_user.id)
        except VeuEventError as error:
            await fail(query, error)
            return
        await show(query, render_panel(view))

    @router.callback_query(F.data == "veu:back")
    async def back(query: CallbackQuery) -> None:
        """↩️ Núcleos: sai do Núcleo sem punição e sem sair do Evento (§14.6)."""
        try:
            panel = await views.panel(query.from_user.id)
            if panel.occurrence_id is not None and panel.current_nucleus is not None:
                await service.leave_nucleus(
                    panel.occurrence_id, await views.character_id(query.from_user.id)
                )
            view = await views.panel(query.from_user.id)
        except VeuEventError as error:
            await fail(query, error)
            return
        await show(query, render_panel(view))

    async def join_and_enter(actor: int, key: str) -> None:
        panel = await views.panel(actor)
        if panel.occurrence_id is None:
            raise VeuEventError("event_not_running")
        character_id = await views.character_id(actor)
        await service.join(panel.occurrence_id, character_id)
        await service.enter_nucleus(panel.occurrence_id, character_id, key)

    @router.callback_query(F.data.startswith("veu:n:"))
    async def nucleus(query: CallbackQuery) -> None:
        key = (query.data or "").rsplit(":", 1)[1]
        if key not in ev.NUCLEI_BY_KEY:
            await query.answer(error_text("nucleus_not_available"), show_alert=True)
            return
        try:
            before = await views.panel(query.from_user.id)
            await join_and_enter(query.from_user.id, key)
            screen = await views.nucleus_screen(query.from_user.id, key)
        except VeuEventError as error:
            await fail(query, error)
            return
        await show(query, render_nucleus(screen))
        # Reabrir o mesmo Núcleo não chama o Grupo de novo.
        if groups is not None and before.current_nucleus is None:
            await pull(query, key)

    async def pull(query: CallbackQuery, key: str) -> None:
        async def join(actor: int):
            try:
                if (await views.panel(actor)).current_nucleus is not None:
                    raise PullRefused("já está na Ruptura do Véu")
                await join_and_enter(actor, key)
                return render_nucleus(await views.nucleus_screen(actor, key))
            except VeuEventError as error:
                raise PullRefused("não pode entrar neste Núcleo agora") from error

        async def undo(actor: int):
            panel = await views.panel(actor)
            if panel.occurrence_id is not None:
                await service.leave_nucleus(panel.occurrence_id, await views.character_id(actor))

        await pull_group(
            query.bot,
            groups,
            query.from_user.id,
            emoji="🕳️",
            title="a Ruptura do Véu",
            enter_callback=f"veu:n:{key}",
            join=join,
            undo=undo,
            images=images,
        )

    async def refresh(query: CallbackQuery, key: str) -> None:
        """Redesenha a tela do Núcleo. Só leitura: não reentra nem registra nada."""
        screen = await views.nucleus_screen(query.from_user.id, key)
        if isinstance(query.message, Message):
            await present(query.message, render_nucleus(screen), images, edit=True)

    async def fail_in_nucleus(
        query: CallbackQuery, error: VeuEventError, key: str | None
    ) -> None:
        """Alerta curto e, em botão fora de hora, a tela é atualizada (spec do Véu §10)."""
        await query.answer(error_text(error.code), show_alert=True)
        if key in ev.NUCLEI_BY_KEY and error.code in _STALE_ERRORS:
            try:
                await refresh(query, key)
            except VeuEventError:
                pass

    async def register(
        query: CallbackQuery,
        kind: str,
        key: str,
        number: int,
        target,
        *,
        item_id: str | None = None,
    ) -> None:
        """Registra a ação da rodada ``number``. Rodada velha: ``decision_window_closed``."""
        current = await views.current_round(key)
        if current is None or current[1].round_number != number:
            raise VeuEventError("decision_window_closed")
        _occurrence_id, round_ = current
        character_id = await views.character_id(query.from_user.id)
        if kind == "con":
            action_type, slot, target = "consumable", None, item_id
        elif kind in _ACTIONS:
            action_type, slot = _ACTIONS[kind]
        else:
            action_type, slot = "art", _ART_SLOTS[kind]
        await service.register_action(
            round_.id, character_id, action_type, art_slot=slot, target_ref=target
        )
        await query.answer(ACTION_REGISTERED)

    @router.callback_query(F.data.startswith("veu:r:"))
    async def reload(query: CallbackQuery) -> None:
        """🔄 Atualizar: só leitura, não reentra o jogador removido ou derrotado."""
        key = (query.data or "").rsplit(":", 1)[1]
        if key not in ev.NUCLEI_BY_KEY:
            await query.answer(error_text("nucleus_not_available"), show_alert=True)
            return
        try:
            screen = await views.nucleus_screen(query.from_user.id, key)
        except VeuEventError as error:
            await fail(query, error)
            return
        await show(query, render_nucleus(screen))

    @router.callback_query(F.data.startswith("veu:c:"))
    async def consumable(query: CallbackQuery) -> None:
        key: str | None = None
        try:
            _, _, key, number, item_id = (query.data or "").split(":", 4)
            await register(query, "con", key, int(number), None, item_id=item_id)
            await refresh(query, key)
        except VeuEventError as error:
            await fail_in_nucleus(query, error, key)
        except ValueError:
            await query.answer(error_text("unknown"), show_alert=True)

    @router.callback_query(F.data.startswith("veu:a:"))
    async def act(query: CallbackQuery) -> None:
        key: str | None = None
        try:
            _, _, kind, key, number = (query.data or "").split(":")
            if kind == "con":
                options = await views.consumable_options(query.from_user.id)
                await show(query, render_consumables(options, key, int(number)))
                return
            if kind not in _ACTIONS and kind not in _ART_SLOTS:
                raise ValueError
            screen = await views.nucleus_screen(query.from_user.id, key)
            mode = "opponent"
            if kind in _ART_SLOTS:
                info = await views.art_info(query.from_user.id, _ART_SLOTS[kind])
                mode = info[0] if info else "opponent"
            if kind != "def" and mode == "ally":
                page = await views.participants_page(
                    query.from_user.id, key, 0, exclude_self=True
                )
                if not page.rows:
                    await query.answer(error_text("no_ally_target"), show_alert=True)
                    return
                await query.answer()
                if isinstance(query.message, Message):
                    await present(
                        query.message,
                        render_ally_targets(page, kind, int(number)),
                        images,
                        edit=True,
                    )
                return
            alive = [enemy for enemy in screen.enemies if not enemy.defeated]
            needs_enemy = kind != "def" and mode not in {"all_allies", "self"}
            if needs_enemy and len(alive) > 1:
                await query.answer()
                if isinstance(query.message, Message):
                    await present(
                        query.message, render_targets(screen, kind), images, edit=True
                    )
                return
            target = alive[0].code if alive and needs_enemy else None
            await register(query, kind, key, int(number), target)
            await refresh(query, key)
        except VeuEventError as error:
            await fail_in_nucleus(query, error, key)
        except ValueError:
            await query.answer(error_text("unknown"), show_alert=True)

    @router.callback_query(F.data.startswith("veu:ta:"))
    async def ally_page(query: CallbackQuery) -> None:
        try:
            _, _, kind, key, number, page = (query.data or "").split(":")
            result = await views.participants_page(
                query.from_user.id, key, int(page), exclude_self=True
            )
        except VeuEventError as error:
            await fail(query, error)
            return
        except ValueError:
            await query.answer(error_text("unknown"), show_alert=True)
            return
        await show(query, render_ally_targets(result, kind, int(number)))

    @router.callback_query(F.data.startswith("veu:t:"))
    async def target(query: CallbackQuery) -> None:
        key: str | None = None
        try:
            _, _, kind, key, number, code = (query.data or "").split(":")
            if kind not in _ACTIONS and kind not in _ART_SLOTS:
                raise ValueError
            ref = f"c:{code[1:]}" if code.startswith("c") and len(code) == 33 else code
            await register(query, kind, key, int(number), ref)
            await refresh(query, key)
        except VeuEventError as error:
            await fail_in_nucleus(query, error, key)
        except ValueError:
            await query.answer(error_text("unknown"), show_alert=True)

    @router.callback_query(F.data.startswith("veu:p:"))
    async def participants(query: CallbackQuery) -> None:
        try:
            _, _, key, page = (query.data or "").split(":")
            result = await views.participants_page(query.from_user.id, key, int(page))
        except VeuEventError as error:
            await fail(query, error)
            return
        except ValueError:
            await query.answer(error_text("unknown"), show_alert=True)
            return
        await show(query, render_participants(result))

    return router
