"""Telegram adapters de O Despertar dos Flagelos.

Callbacks ``flg:*``. A notificação de nascimento/morte (§18) sai pelo Transactional Outbox:
o serviço grava ``flagelo.community_notice`` na mesma transação do fato (uma linha por
ocorrência, ``dedup_key`` única) e o handler abaixo envia ao grupo/tópico da comunidade.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from dataclasses import replace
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
from aiogram.types import CallbackQuery, Message

from asterion.application.account import private_notice_allowed
from asterion.application.flagelos import (
    NOTICE_TOPIC,
    REWARD_TOPIC,
    CombatScreen,
    FlageloError,
    FlageloService,
)
from asterion.application.groups import GroupService
from asterion.application.outbox import OUTBOX_HANDLERS, OutboxRetryLater, PermanentOutboxError
from asterion.bot.combat_timer import Tick
from asterion.bot.combat_timer import register as register_timer
from asterion.bot.creation_handlers import _local_file_media, present
from asterion.bot.flagelo_ui import (
    CAPTION_LIMIT,
    error_text,
    flagelo_image_key,
    recharge_notice,
    render_ally_targets,
    render_combat,
    render_consumables,
    render_flagelo,
    render_hub,
    render_notice,
    render_outcome,
    visible_length,
)
from asterion.bot.group_pull import PullRefused, pull_group
from asterion.bot.media import resolve_asset_file
from asterion.bot.telegram_outbox import OutboundTelegram, send_outbox_message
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
# A tela mostra quem já agiu, então relê a luta em intervalos curtos; só edita a mensagem
# quando algo mudou. Grupos grandes releem mais devagar, pelo limite de edições do Telegram.
FLAGELO_POLL_SECONDS = 2.0
FLAGELO_EDITS_PER_SECOND = 25
# Queda e saída por inatividade seguem vigiadas, à espera da queda do Flagelo.
OUTCOME_POLL_SECONDS = 10.0
# Segundos do botão Reerguer: não a cada 1 s, pelo limite de edições do Telegram.
REVIVE_POLL_SECONDS = 5.0
_ENDED = {"not_in_combat", "no_flagelo"}
# Página da lista de jogadores que cada chat está vendo (só apresentação).
_PAGES: dict[int, int] = {}


def poll_seconds(view: CombatScreen) -> float:
    if view.revive_seconds is not None:
        pace = max(REVIVE_POLL_SECONDS, len(view.group) / FLAGELO_EDITS_PER_SECOND)
        if view.revive_seconds:
            return min(pace, view.revive_seconds)
        # Já pode se reerguer: segue a luta dos outros; sem ninguém lutando, só espera.
        fighting = any(member.character_id != view.self_id for member in view.group)
        return pace if fighting else OUTCOME_POLL_SECONDS
    interval = max(FLAGELO_POLL_SECONDS, len(view.group) / FLAGELO_EDITS_PER_SECOND)
    return min(interval, view.seconds_left) if view.seconds_left > 0 else interval


async def _render_fight(service: FlageloService, actor: int, view: CombatScreen):
    ids = {item.get("character", "") for item in view.history}
    ids |= {item["source"] for item in view.history if item.get("source")}
    ids |= {entry["target"] for item in view.history for entry in item.get("support", ())}
    names = await service.names(sorted(ids))
    return render_combat(view, names, _PAGES.get(actor, 0))


def _combat_timer(service: FlageloService):
    """Fábrica do vigia silencioso (``combat_timer``) para o combate do Flagelo.

    A tela muda sozinha quando alguém entra, age ou cai, quando o turno vira e quando a luta
    acaba (Flagelo Derrotado ou Combate Abandonado). Quem cai continua na tela da luta.
    """

    def factory(message: Message, activity_id: UUID):
        actor = message.chat.id

        async def refresh() -> Tick | None:
            try:
                view = await service.combat_screen(actor)
                if view.event_id == activity_id:
                    screen = await _render_fight(service, actor, view)
                    return Tick(screen, None, poll_seconds(view))
            except FlageloError as error:
                if error.code not in _ENDED:
                    return None
            outcome = await service.outcome(actor, activity_id)
            if outcome is None:
                return None
            if outcome.kind == "defeat":  # caiu entre as duas leituras: a tela é a da luta
                view = await service.combat_screen(actor)
                return Tick(await _render_fight(service, actor, view), None, poll_seconds(view))
            wait = None if outcome.kind == "victory" else OUTCOME_POLL_SECONDS
            return Tick(render_outcome(outcome), None, wait)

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
        if error.code in _ENDED:
            # A luta acabou para ele: mostra como terminou, em vez de só recusar o botão.
            outcome = await service.outcome(query.from_user.id)
            if outcome is not None and outcome.kind == "defeat":
                await combat(query)
                return
            if outcome is not None:
                await show(query, render_outcome(outcome))
                return
        await query.answer(error_text(error.code, error.seconds), show_alert=True)

    async def join(actor: int):
        """Coloca um integrante puxado pelo Líder na luta, com as regras da entrada normal."""
        try:
            await service.enter(actor)
            _PAGES.pop(actor, None)
            return await _render_fight(service, actor, await service.combat_screen(actor))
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

    async def combat(query: CallbackQuery) -> None:
        actor = query.from_user.id
        view = await service.combat_screen(actor)
        await show(query, await _render_fight(service, actor, view))

    async def show_in_fight(query: CallbackQuery, screen) -> None:
        """Telas de dentro da luta (aliado, Consumíveis) mantêm a arte do Flagelo."""
        view = await service.combat_screen(query.from_user.id)
        if view.revive_seconds is not None:  # caiu: não escolhe mais aliado nem Consumível
            await combat(query)
            return
        fight = render_combat(view)
        await show(
            query,
            replace(
                screen,
                image_key=fight.image_key,
                fallback_image_key=fight.fallback_image_key,
                media_seed=f"activity:{fight.timer.partition(':')[2]}",
            ),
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

    @router.callback_query(F.data == "flg:now")
    async def awake(query: CallbackQuery) -> None:
        """Aviso do HUD: abre a tela do Flagelo desperto (ou a lista, se ele já caiu)."""
        try:
            view = await service.hub(query.from_user.id)
        except FlageloError as error:
            await fail(query, error)
            return
        active = view.active
        await show(query, render_flagelo(view, active.region_id) if active else render_hub(view))

    @router.callback_query(F.data.startswith("flg:pg:"))
    async def players_page(query: CallbackQuery) -> None:
        """Troca só os jogadores mostrados: ``flg:pg:<página>``."""
        try:
            _PAGES[query.from_user.id] = max(0, int((query.data or "").split(":")[2]))
            await combat(query)
        except FlageloError as error:
            await fail(query, error)
        except ValueError:
            await query.answer(error_text("invalid_action"), show_alert=True)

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

    @router.callback_query(F.data.in_({"flg:enter", "flg:revive"}))
    async def enter(query: CallbackQuery) -> None:
        """Enfrentar e Reerguer: a mesma entrada. Na espera, pop-up com o tempo restante."""
        try:
            if query.data == "flg:revive":
                # Botão de uma luta antiga não entra (nem cobra Vigor) num Flagelo novo:
                # ``combat_screen`` recusa quem não caiu nem luta no Flagelo ativo.
                await service.combat_screen(query.from_user.id)
            already = await service.fighting(query.from_user.id)
            await service.enter(query.from_user.id)
            _PAGES.pop(query.from_user.id, None)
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
            if (
                error.code == "not_in_combat"
                and await service.outcome(query.from_user.id) is None
            ):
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
                await show_in_fight(query, render_consumables(options, int(number)))
                return
            if kind not in _ACTIONS and kind not in _ART_SLOTS:
                raise ValueError
            notice = recharge_notice(await service.combat_screen(query.from_user.id), kind)
            if notice is not None:
                await query.answer(notice, show_alert=True)
                return
            if kind in _ART_SLOTS:
                mode = await service.art_target_mode(query.from_user.id, _ART_SLOTS[kind])
                if mode == "ally":
                    allies = await service.allies(query.from_user.id)
                    if not allies:
                        await query.answer(
                            "Não há aliado disponível para essa Arte.", show_alert=True
                        )
                        return
                    await show_in_fight(
                        query, render_ally_targets(allies, kind, int(number))
                    )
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
            await show_in_fight(query, render_consumables(options, int(number), int(page)))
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


# Tópico da comunidade onde saem os avisos dos Flagelos (decisão do autor 2026-12-23).
NOTICE_CHAT_ID = -1003918371529
NOTICE_TOPIC_ID = 296


def community_target(
    settings, topic_id: int | None, default_topic: int
) -> tuple[int | None, int | None]:
    """Grupo e tópico dos avisos: o ``.env`` vale primeiro; sem ele, o tópico escolhido.

    Fora de produção nada é enviado por padrão, para um bot local não avisar a comunidade.
    """
    chat_id = settings.community_chat_id
    if chat_id is None and settings.app_env == "production":
        chat_id = NOTICE_CHAT_ID
    if topic_id is None and chat_id == NOTICE_CHAT_ID:
        topic_id = default_topic
    return chat_id, topic_id


def notice_target(settings) -> tuple[int | None, int | None]:
    """Destino dos avisos dos Flagelos."""
    return community_target(settings, settings.community_events_topic_id, NOTICE_TOPIC_ID)


async def community_media(image: str | None, selection_key: str):
    """A arte de um aviso do grupo, pronta para o Telegram; None sem arte."""
    if not image or not image.startswith("file:"):
        return image or None
    path = resolve_asset_file(image, selection_key=selection_key)
    return (await _local_file_media(path))[0] if path else None


async def send_community_notice(
    bot: Any, text: str, media: Any, chat_id: int, topic_id: int | None
) -> None:
    """Envia ao grupo com foto quando couber na legenda; falhas seguem as regras do Outbox."""
    kwargs: dict[str, Any] = {"chat_id": chat_id, "parse_mode": "HTML"}
    if topic_id is not None:
        kwargs["message_thread_id"] = topic_id
    try:
        if media is not None and visible_length(text) <= CAPTION_LIMIT:
            try:
                await bot.send_photo(photo=media, caption=text, **kwargs)
                return
            except TelegramBadRequest as error:
                # Arte recusada pelo Telegram: o aviso sai assim mesmo, só com o texto.
                logger.warning("community notice photo refused: %s", error)
        await bot.send_message(text=text, **kwargs)
    except TelegramRetryAfter as error:
        raise OutboxRetryLater(error.retry_after, str(error)) from error
    except (TelegramForbiddenError, TelegramNotFound, TelegramBadRequest) as error:
        raise PermanentOutboxError(f"{type(error).__name__}: {error}") from error


def register_flagelo_notices(
    service: FlageloService,
    chat_id: int | None,
    topic_id: int | None,
    images: Callable[[], Mapping[str, str]] = dict,
):
    """Liga o tópico ``flagelo.community_notice`` do Outbox ao grupo da comunidade.

    Sem ``community_chat_id`` configurado o aviso é descartado (registrado no log). O Outbox
    entrega pelo menos uma vez; o ``dedup_key`` já impede gravar o mesmo aviso duas vezes.
    ``images`` é lido na hora do envio: o catálogo de artes é montado depois do agendador.
    """

    async def deliver(payload: Mapping[str, Any], *, bot: Any = None) -> None:
        if chat_id is None:
            logger.info("flagelo notice %s dropped: no community chat", payload.get("kind"))
            return
        event_id = str(payload["event_id"])
        view = await service.notice_view(UUID(event_id))
        if view is None:
            raise PermanentOutboxError("flagelo event not found")
        if bot is None:
            from asterion.bot.runtime import get_bot_runtime

            bot = get_bot_runtime().bot
        text = render_notice(str(payload["kind"]), view)
        flagelo_id = fl.REGIONS_BY_ID[view.region_id].flagelo.flagelo_id
        media = await community_media(images().get(flagelo_image_key(flagelo_id)), event_id)
        await send_community_notice(bot, text, media, chat_id, topic_id)

    OUTBOX_HANDLERS[NOTICE_TOPIC] = deliver
    return deliver


def register_flagelo_rewards(service: FlageloService):
    """Liga ``flagelo.reward_notice``: a tela Flagelo Derrotado chega como mensagem privada.

    Vai para todo participante pago, com a tela da luta aberta ou não. Respeita a preferência
    de avisos de Eventos do jogador.
    """

    async def deliver(payload: Mapping[str, Any], *, bot: Any = None) -> None:
        actor = int(payload["telegram_id"])
        if not await private_notice_allowed(service.sessions, service.server_id, actor, "events"):
            return
        try:
            outcome = await service.outcome(actor, UUID(str(payload["event_id"])))
        except FlageloError as error:  # personagem apagado depois da luta
            raise PermanentOutboxError(f"flagelo reward: {error.code}") from error
        if outcome is None or not outcome.reward:
            return
        screen = render_outcome(outcome)
        message = OutboundTelegram(
            actor, screen.text, "", reply_markup=screen.keyboard, parse_mode=screen.parse_mode
        )
        await send_outbox_message(message.payload(), bot=bot)

    OUTBOX_HANDLERS[REWARD_TOPIC] = deliver
    return deliver


__all__ = [
    "community_target",
    "flagelo_router",
    "notice_target",
    "register_flagelo_notices",
    "register_flagelo_rewards",
]
