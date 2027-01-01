"""Telegram adapters de A Ruptura do Véu (substitui o World Event regional antigo)."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable, Mapping
from typing import Any
from uuid import UUID

from aiogram import Bot, F, Router
from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramNotFound,
    TelegramRetryAfter,
)
from aiogram.types import CallbackQuery, Message

from asterion.application.outbox import OUTBOX_HANDLERS, OutboxRetryLater, PermanentOutboxError
from asterion.application.world_event_veu import (
    NOTICE_TOPIC,
    VeuEventError,
    VeuEventService,
)
from asterion.application.world_event_veu_views import FallView, NucleusScreen, VeuEventViews
from asterion.bot.combat_timer import Tick
from asterion.bot.combat_timer import register as register_timer
from asterion.bot.creation_handlers import _local_file_media, edit_screen, present
from asterion.bot.creation_ui import Screen
from asterion.bot.flagelo_handlers import community_target
from asterion.bot.flagelo_ui import CAPTION_LIMIT, profile_keyboard, recharge_notice, visible_length
from asterion.bot.group_pull import PullRefused, pull_group
from asterion.bot.media import resolve_asset_file
from asterion.bot.pvp_flask_ui import FLASK_QUEUED
from asterion.bot.world_event_veu_ui import (
    error_text,
    render_ally_targets,
    render_calendar,
    render_community_notice,
    render_consumables,
    render_events_menu,
    render_fall,
    render_fight,
    render_panel,
    render_targets,
)

logger = logging.getLogger(__name__)

_ACTIONS = {"atk": ("attack", None), "def": ("defend", None)}
_ART_SLOTS = {"art1": 1, "art2": 2, "art3": 3}
# Botão fora de hora: além do alerta curto, a tela da luta é redesenhada.
_STALE_ERRORS = frozenset(
    {"decision_window_closed", "action_already_registered", "waiting_next_round"}
)
# Fora da luta: em vez de só recusar o botão, mostra como ela terminou para o jogador.
_ENDED = frozenset({"not_in_nucleus", "event_not_running"})
# Mesmo ritmo dos Flagelos: relê a cada 2 s e só edita quando algo mudou; grupos grandes
# releem mais devagar, pelo limite de edições do Telegram.
POLL_SECONDS = 2.0
EDITS_PER_SECOND = 25
FALL_POLL_SECONDS = 10.0
# Página da lista de jogadores que cada chat está vendo (só apresentação).
_PAGES: dict[int, int] = {}


def poll_seconds(view: NucleusScreen) -> float:
    interval = max(POLL_SECONDS, len(view.group) / EDITS_PER_SECOND)
    return min(interval, view.seconds_left) if view.seconds_left > 0 else interval


async def _render_fight(views: VeuEventViews, actor: int, view: NucleusScreen) -> Screen:
    ids = {item.get("character", "") for item in view.history}
    ids |= {entry["target"] for item in view.history for entry in item.get("support", ())}
    return render_fight(view, await views.names(sorted(ids - {""})), _PAGES.get(actor, 0))


async def _render_fall(views: VeuEventViews, view: FallView) -> Screen:
    ids = {item.get("character", "") for item in view.history}
    ids |= {entry["target"] for item in view.history for entry in item.get("support", ())}
    return render_fall(view, await views.names(sorted(ids - {""})))


def _combat_timer(views: VeuEventViews, images: dict[str, str]):
    """Vigia da luta: a tela muda sozinha quando alguém age, o turno vira ou a luta acaba.

    A imagem troca a cada turno, então a edição passa por aqui (``Tick.redraw``) e não pela
    edição de legenda do vigia.
    """

    def factory(message: Message, activity_id: UUID):
        actor = message.chat.id
        shown: list[tuple | None] = [None]
        reads = [0]

        async def redraw(bot: Bot, chat_id: int, message_id: int, screen: Screen) -> bool:
            picture = (screen.image_key, screen.media_variant)
            if picture == shown[0]:
                try:
                    await bot.edit_message_caption(
                        chat_id=chat_id,
                        message_id=message_id,
                        caption=screen.text,
                        reply_markup=screen.keyboard,
                        parse_mode=screen.parse_mode,
                    )
                    return True
                except TelegramBadRequest as error:
                    if "not modified" in error.message.lower():
                        return True
                    if "no caption" not in error.message.lower():
                        raise
            done = await edit_screen(message, message_id, screen, images)
            shown[0] = picture
            return done

        async def refresh() -> Tick | None:
            reads[0] += 1
            try:
                view = await views.fight_screen(actor)
                if view.event_id == activity_id:
                    screen = await _render_fight(views, actor, view)
                    return Tick(screen, None, poll_seconds(view), redraw)
            except VeuEventError as error:
                if error.code not in _ENDED:
                    return None
            outcome = await views.outcome(actor, activity_id)
            while outcome is not None and getattr(outcome, "kind", "") == "settling":
                # A recompensa é paga logo depois do fim, pelo job de 2 s.
                await asyncio.sleep(POLL_SECONDS)
                outcome = await views.outcome(actor, activity_id)
            if outcome is None:
                return None
            if isinstance(outcome, FallView):
                return Tick(await _render_fall(views, outcome), None, FALL_POLL_SECONDS, redraw)
            # A primeira leitura do vigia não desenha: pede mais uma para mostrar o fim.
            return Tick(render_panel(outcome), None, 1.0 if reads[0] == 1 else None, redraw)

        async def expire() -> None:
            # O job de 2 s resolve a rodada vencida; a próxima leitura já mostra o resultado.
            return None

        return refresh, expire

    return factory


def veu_event_router(
    service: VeuEventService, views: VeuEventViews, images: dict[str, str], groups=None
) -> Router:
    router = Router(name="veu_event")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")
    register_timer("veu", _combat_timer(views, images))

    async def draw(query: CallbackQuery, screen: Screen) -> None:
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def show(query: CallbackQuery, screen: Screen) -> None:
        await query.answer()
        await draw(query, screen)

    async def fight_now(query: CallbackQuery) -> None:
        actor = query.from_user.id
        await draw(query, await _render_fight(views, actor, await views.fight_screen(actor)))

    async def fail(query: CallbackQuery, error: VeuEventError) -> None:
        actor = query.from_user.id
        if error.code in _ENDED:
            outcome = await _outcome(actor)
            if isinstance(outcome, FallView):
                await show(query, await _render_fall(views, outcome))
            else:
                await query.answer(error_text(error.code), show_alert=True)
                try:
                    await draw(query, render_panel(await views.panel(actor)))
                except VeuEventError:
                    pass
            return
        seconds = 0
        if error.code == "reentry_pending":
            outcome = await _outcome(actor)
            seconds = (
                outcome.reentry_seconds if isinstance(outcome, FallView) else error.seconds
            )
        await query.answer(error_text(error.code, seconds), show_alert=True)
        if error.code in _STALE_ERRORS:
            try:
                await fight_now(query)
            except VeuEventError:
                pass

    async def _outcome(actor: int):
        try:
            return await views.outcome(actor)
        except VeuEventError:
            return None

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
            if view.kind == "active" and view.current_nucleus is not None:
                # Já está na luta (ex.: abriu outro menu no meio dela): volta direto.
                await query.answer()
                await fight_now(query)
                return
        except VeuEventError as error:
            await fail(query, error)
            return
        await show(query, render_panel(view))

    @router.callback_query(F.data.in_({"veu:leave", "veu:back"}))
    async def leave(query: CallbackQuery) -> None:
        """🏃 Fugir: sai da luta sem perder XP; a volta espera a recarga."""
        actor = query.from_user.id
        try:
            panel = await views.panel(actor)
            if panel.occurrence_id is not None and panel.current_nucleus is not None:
                await service.leave_nucleus(
                    panel.occurrence_id, await views.character_id(actor), fled=True
                )
            view = await views.panel(actor)
        except VeuEventError as error:
            await fail(query, error)
            return
        await show(query, render_panel(view))

    @router.callback_query(F.data == "veu:enter")
    async def enter(query: CallbackQuery) -> None:
        """Entra na luta única: o Núcleo aberto agora, o mesmo para todos."""
        actor = query.from_user.id
        try:
            entered = await enter_fight(actor)
            await query.answer()
            await fight_now(query)
        except VeuEventError as error:
            await fail(query, error)
            return
        # Reabrir a luta não chama o Grupo de novo.
        if entered:
            await pull(query)

    async def enter_fight(actor: int) -> bool:
        """Coloca o jogador na luta aberta; False se ele já estava nela."""
        panel = await views.panel(actor)
        if panel.occurrence_id is None or panel.kind != "active":
            raise VeuEventError("event_not_running")
        if panel.current_nucleus is not None:
            return False
        character_id = await views.character_id(actor)
        await service.join(panel.occurrence_id, character_id)
        await service.enter_nucleus(
            panel.occurrence_id, character_id, await views.open_nucleus_key()
        )
        _PAGES.pop(actor, None)
        return True

    async def pull(query: CallbackQuery) -> None:
        if groups is None:
            return

        async def join(actor: int) -> Screen:
            try:
                if not await enter_fight(actor):
                    raise PullRefused("já está na Ruptura do Véu")
                return await _render_fight(views, actor, await views.fight_screen(actor))
            except VeuEventError as error:
                raise PullRefused("não pode entrar na Ruptura do Véu agora") from error

        async def undo(actor: int) -> None:
            panel = await views.panel(actor)
            if panel.occurrence_id is not None and panel.current_nucleus is not None:
                await service.leave_nucleus(panel.occurrence_id, await views.character_id(actor))

        await pull_group(
            query.bot,
            groups,
            query.from_user.id,
            emoji="🕳️",
            title="a Ruptura do Véu",
            enter_callback="veu:enter",
            join=join,
            undo=undo,
            images=images,
        )

    # ``n``, ``r`` e ``p``: botões de telas antigas; abrem a luta atual.
    @router.callback_query(
        (F.data == "veu:fight") | F.data.startswith(("veu:n:", "veu:r:", "veu:p:"))
    )
    async def fight(query: CallbackQuery) -> None:
        try:
            view = await views.fight_screen(query.from_user.id)
            await show(query, await _render_fight(views, query.from_user.id, view))
        except VeuEventError as error:
            await fail(query, error)

    @router.callback_query(F.data.startswith("veu:pg:"))
    async def players_page(query: CallbackQuery) -> None:
        """Troca só os jogadores mostrados: ``veu:pg:<página>``."""
        try:
            _PAGES[query.from_user.id] = max(0, int((query.data or "").split(":")[2]))
            view = await views.fight_screen(query.from_user.id)
            await show(query, await _render_fight(views, query.from_user.id, view))
        except VeuEventError as error:
            await fail(query, error)
        except ValueError:
            await query.answer(error_text("unknown"), show_alert=True)

    async def register(
        query: CallbackQuery, kind: str, key: str, number: int, target: str | None
    ) -> None:
        """Registra a ação da rodada ``number``. Rodada velha: ``decision_window_closed``."""
        current = await views.current_round(key)
        if current is None or current[1].round_number != number:
            raise VeuEventError("decision_window_closed")
        if kind == "con":
            action_type, slot = "consumable", None
        else:
            action_type, slot = _ACTIONS.get(kind) or ("art", _ART_SLOTS[kind])
        await service.register_action(
            current[1].id,
            await views.character_id(query.from_user.id),
            action_type,
            art_slot=slot,
            target_ref=target,
        )
        await query.answer(FLASK_QUEUED if action_type == "consumable" else None)
        await fight_now(query)

    @router.callback_query(F.data.startswith("veu:a:"))
    async def act(query: CallbackQuery) -> None:
        actor = query.from_user.id
        try:
            _, _, kind, key, number = (query.data or "").split(":")
            view = await views.fight_screen(actor)
            if view.key != key:
                raise VeuEventError("decision_window_closed")
            if kind == "con":
                options = await views.consumable_options(actor)
                await show(query, render_consumables(view, options, int(number)))
                return
            notice = recharge_notice(view, kind)
            if notice is not None:
                await query.answer(notice, show_alert=True)
                return
            if kind == "def":
                await register(query, kind, key, int(number), None)
                return
            mode = "opponent"
            if kind != "atk":
                mode = await views.art_mode(actor, _ART_SLOTS[kind]) or "opponent"
            if mode == "ally":
                allies = await views.allies(actor)
                if not allies:
                    raise VeuEventError("no_ally_target")
                await show(query, render_ally_targets(view, allies, kind, int(number)))
                return
            target = None
            if mode not in {"all_allies", "self"}:
                alive = [enemy.code for enemy in view.enemies if not enemy.defeated]
                if len(alive) > 1:
                    await show(query, render_targets(view, kind))
                    return
                target = alive[0] if alive else None
            await register(query, kind, key, int(number), target)
        except VeuEventError as error:
            await fail(query, error)
        except (ValueError, KeyError):
            await query.answer(error_text("unknown"), show_alert=True)

    @router.callback_query(F.data.startswith("veu:cp:"))
    async def consumable_page(query: CallbackQuery) -> None:
        """Páginas da lista de Consumíveis: ``veu:cp:<chave>:<rodada>:<página>``."""
        actor = query.from_user.id
        try:
            _, _, _key, number, page = (query.data or "").split(":")
            view = await views.fight_screen(actor)
            options = await views.consumable_options(actor)
            await show(query, render_consumables(view, options, int(number), int(page)))
        except VeuEventError as error:
            await fail(query, error)
        except ValueError:
            await query.answer(error_text("unknown"), show_alert=True)

    @router.callback_query(F.data.startswith("veu:c:"))
    async def consumable(query: CallbackQuery) -> None:
        try:
            _, _, key, number, item_id = (query.data or "").split(":", 4)
            await register(query, "con", key, int(number), item_id)
        except VeuEventError as error:
            await fail(query, error)
        except ValueError:
            await query.answer(error_text("unknown"), show_alert=True)

    @router.callback_query(F.data.startswith("veu:t:"))
    async def target(query: CallbackQuery) -> None:
        try:
            _, _, kind, key, number, code = (query.data or "").split(":")
            if kind not in _ACTIONS and kind not in _ART_SLOTS:
                raise ValueError
            ref = f"c:{code[1:]}" if code.startswith("c") and len(code) == 33 else code
            await register(query, kind, key, int(number), ref)
        except VeuEventError as error:
            await fail(query, error)
        except ValueError:
            await query.answer(error_text("unknown"), show_alert=True)

    return router


# Tópico da comunidade onde saem os avisos da Ruptura (decisão do autor 2026-12-23).
VEU_NOTICE_TOPIC_ID = 294


def veu_notice_target(settings) -> tuple[int | None, int | None]:
    """Destino dos avisos da Ruptura, com a mesma regra dos Flagelos."""
    return community_target(settings, settings.community_veu_topic_id, VEU_NOTICE_TOPIC_ID)


def register_veu_community_notices(
    views: VeuEventViews,
    chat_id: int | None,
    topic_id: int | None,
    images: Callable[[], Mapping[str, str]] = dict,
):
    """Liga ``veu.community_notice`` do Outbox ao grupo da comunidade, como nos Flagelos.

    Sem ``community_chat_id`` configurado o aviso é descartado (registrado no log).
    """

    async def media_for(screen: Screen, occurrence_id: str):
        catalog = images()
        image = catalog.get(screen.image_key) or catalog.get(screen.fallback_image_key or "")
        if not image or not image.startswith("file:"):
            return image or None
        path = resolve_asset_file(
            image, selection_key=occurrence_id, variant=screen.media_variant
        )
        return (await _local_file_media(path))[0] if path else None

    async def deliver(payload: Mapping[str, Any], *, bot: Any = None) -> None:
        if chat_id is None:
            logger.info("veu notice %s dropped: no community chat", payload.get("kind"))
            return
        occurrence_id = str(payload["occurrence_id"])
        view = await views.community_notice(UUID(occurrence_id))
        if view is None:
            raise PermanentOutboxError("veu occurrence not found")
        if bot is None:
            from asterion.bot.runtime import get_bot_runtime

            bot = get_bot_runtime().bot
        screen = render_community_notice(str(payload["kind"]), view)
        kwargs: dict[str, Any] = {"chat_id": chat_id, "parse_mode": "HTML"}
        if payload["kind"] == "victory" and any(line.character_id for line in view.rankings):
            kwargs["reply_markup"] = profile_keyboard(view.rankings, (await bot.me()).username)
        if topic_id is not None:
            kwargs["message_thread_id"] = topic_id
        media = await media_for(screen, occurrence_id)
        try:
            if media is not None and visible_length(screen.text) <= CAPTION_LIMIT:
                try:
                    await bot.send_photo(photo=media, caption=screen.text, **kwargs)
                    return
                except TelegramBadRequest as error:
                    # Arte recusada pelo Telegram: o aviso sai assim mesmo, só com o texto.
                    logger.warning("veu notice photo refused: %s", error)
            await bot.send_message(text=screen.text, **kwargs)
        except TelegramRetryAfter as error:
            raise OutboxRetryLater(error.retry_after, str(error)) from error
        except (TelegramForbiddenError, TelegramNotFound, TelegramBadRequest) as error:
            raise PermanentOutboxError(f"{type(error).__name__}: {error}") from error

    OUTBOX_HANDLERS[NOTICE_TOPIC] = deliver
    return deliver
