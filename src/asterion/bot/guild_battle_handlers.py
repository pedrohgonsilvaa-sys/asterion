"""Telegram adapters for the Batalha de Guildas (GDD v1.6.0 §15, §39.4, §49.14)."""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Iterable, Mapping
from datetime import UTC, datetime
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
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from asterion.application.belt import FLASK_ACTION, BeltService
from asterion.application.guild_battle import (
    COMMUNITY_TOPIC,
    GuildBattleError,
    GuildBattleFightOverView,
    GuildBattleFightView,
    GuildBattleHubView,
    GuildBattleNotice,
    GuildBattleOutcome,
    GuildBattleService,
)
from asterion.application.outbox import (
    OUTBOX_HANDLERS,
    OutboxRetryLater,
    PermanentOutboxError,
)
from asterion.bot.combat_timer import Tick, watch_sent
from asterion.bot.combat_timer import register as register_timer
from asterion.bot.combat_ui import GuildBattleCombatCallback
from asterion.bot.creation_handlers import present
from asterion.bot.flagelo_handlers import community_target
from asterion.bot.guild_battle_ui import (
    LIVE_TIMER,
    PICK_TIMER,
    Draft,
    can_still_flask,
    error_text,
    fingerprint,
    render_cancel_confirm,
    render_community_notice,
    render_draft,
    render_fight_flasks,
    render_fight_targets,
    render_guild_battle,
    render_hub,
    render_ranking,
    render_review,
    render_surrender_confirm,
)
from asterion.bot.pvp_flask_ui import NO_FLASK

logger = logging.getLogger(__name__)
DEEP_LINK = "batalha"
# The open fight rereads itself this often and edits the message only when it changed
# (same interval as the Flagelo).
POLL_SECONDS = 2.0
_LIVE_MARGIN = 5.0
_OVER_MARGIN = 15.0
# (chat, fight) -> until when its message is known to update itself. In memory: after a
# restart nothing is live, so the next notice sends a fresh message and it starts again.
_LIVE: dict[tuple[int, UUID], float] = {}


def _mark_live(chat_id: int, fight_id: UUID, seconds: float) -> None:
    now = time.monotonic()
    for key in [key for key, until in _LIVE.items() if until < now]:
        del _LIVE[key]
    _LIVE[(chat_id, fight_id)] = now + seconds


def without_live(notices: Iterable[GuildBattleNotice]) -> list[GuildBattleNotice]:
    """Drop turns and the end of a fight whose open message already shows them."""
    now = time.monotonic()
    return [
        notice
        for notice in notices
        if not isinstance(notice.view, (GuildBattleFightView, GuildBattleFightOverView))
        or _LIVE.get((notice.telegram_id, notice.view.fight_id), 0.0) < now
    ]


def _fight_timer(service: GuildBattleService, *, picking: bool):
    """The open fight updates itself: who has chosen, the new turn and how it ended.

    ``picking`` is a sub-screen (target, Render): it stays until the turn is over.
    """

    def factory(message: Message, fight_id: UUID):
        actor = message.chat.id
        hold = picking

        async def refresh() -> Tick | None:
            nonlocal hold
            view = await service.foreground(actor)
            if view is not None and view.fight_id == fight_id:
                left = float(view.seconds_left)
                wait = min(POLL_SECONDS, left) if left > 0 else POLL_SECONDS
                if hold:
                    hold, wait = False, left + POLL_SECONDS
                _mark_live(actor, fight_id, wait + _LIVE_MARGIN)
                return Tick(render_guild_battle(view), None, wait)
            over = await service.fight_over(actor, fight_id)
            if over is None:
                return None
            _mark_live(actor, fight_id, _OVER_MARGIN)
            return Tick(render_guild_battle(over), None, None)

        async def expire() -> None:
            # The 2 s job resolves an overdue round; the next read already shows it.
            return None

        return refresh, expire

    return factory


async def deliver_guild_battle_notices(
    service: GuildBattleService, bot: Bot, notices: Iterable[GuildBattleNotice]
) -> None:
    """Best effort, after the notification categories: every screen can be reopened."""
    for notice in await service.deliverable(without_live(notices)):
        screen = render_guild_battle(notice.view)
        try:
            sent = await bot.send_message(
                notice.telegram_id,
                screen.text,
                reply_markup=screen.keyboard,
                parse_mode=screen.parse_mode,
            )
        except TelegramAPIError:
            continue
        if screen.timer:
            watch_sent(sent, screen.timer)


def _utcnow() -> datetime:
    return datetime.now(UTC)


def guild_battle_router(
    service: GuildBattleService,
    images: dict[str, str],
    *,
    clock: Callable[[], datetime] = _utcnow,
) -> Router:
    router = Router(name="guild_battle")
    belt = BeltService(service.sessions, service.server_id)
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")
    register_timer(LIVE_TIMER, _fight_timer(service, picking=False))
    register_timer(PICK_TIMER, _fight_timer(service, picking=True))

    async def show(query: CallbackQuery, screen) -> None:
        await query.answer()
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def fail(query: CallbackQuery, code: str) -> None:
        await query.answer(error_text(code), show_alert=True)

    async def show_hub(query: CallbackQuery) -> None:
        try:
            now = clock()
            hub = await service.hub(query.from_user.id, now=now)
        except GuildBattleError as error:
            await fail(query, error.code)
            return
        await show(query, render_hub(hub, now=now))

    async def finish(query: CallbackQuery, outcome: GuildBattleOutcome) -> None:
        await show(query, render_guild_battle(outcome.view))
        await deliver_guild_battle_notices(service, query.bot, outcome.notices)

    @router.message(CommandStart(deep_link=True, magic=F.args == DEEP_LINK))
    async def deep_link(message: Message) -> None:
        """Link of the group notices: the open fight, or the Batalha screen."""
        if message.from_user is None:
            raise SkipHandler
        now = clock()
        view = await service.foreground(message.from_user.id, now=now)
        if view is not None:
            await present(message, render_guild_battle(view), images)
            return
        try:
            hub = await service.hub(message.from_user.id, now=now)
        except GuildBattleError as error:
            await message.answer(error_text(error.code))
            return
        await present(message, render_hub(hub, now=now), images)

    @router.message(CommandStart())
    @router.message(Command("menu"))
    async def resume_foreground(message: Message) -> None:
        if message.from_user is None:
            raise SkipHandler
        view = await service.foreground(message.from_user.id, now=clock())
        if view is None:
            raise SkipHandler
        await present(message, render_guild_battle(view), images)

    @router.callback_query(F.data == "gb:hub")
    async def hub(query: CallbackQuery) -> None:
        await show_hub(query)

    @router.callback_query(F.data == "gb:ref")
    async def refresh(query: CallbackQuery) -> None:
        view = await service.foreground(query.from_user.id, now=clock())
        if view is None:
            await show_hub(query)
            return
        await show(query, render_guild_battle(view))

    @router.callback_query(F.data.regexp(r"^gb:std(:\d+)?$"))
    async def standings(query: CallbackQuery) -> None:
        parts = (query.data or "").split(":")
        page = int(parts[2]) if len(parts) == 3 else 0
        try:
            hub = await service.hub(query.from_user.id, now=clock())
        except GuildBattleError:
            hub = None
        rows = await service.standings()
        own_id = None
        if hub is not None:
            own_id = next((r.guild_id for r in rows if r.guild_name == hub.guild_name), None)
        await show(query, render_ranking(rows, own_guild_id=own_id, page=page))

    async def draft_of(query: CallbackQuery) -> tuple[GuildBattleHubView, Draft] | None:
        """Revalidate the Leader and the draft carried in the callback data."""
        try:
            hub = await service.hub(query.from_user.id, now=clock())
        except GuildBattleError as error:
            await fail(query, error.code)
            return None
        if not hub.is_leader:
            await fail(query, "no_permission")
            return None
        try:
            _, _, fp, packed = (query.data or "").split(":", 3)
            if fp != fingerprint(hub.candidates):
                raise LookupError
            draft = Draft.unpack(packed, len(hub.candidates))
        except LookupError:
            await query.answer(error_text("roster_changed"), show_alert=True)
            if isinstance(query.message, Message):
                await present(query.message, render_draft(hub, Draft()), images, edit=True)
            return None
        except ValueError:
            await fail(query, "invalid_roster")
            return None
        return hub, draft

    @router.callback_query(F.data.startswith("gb:d:"))
    async def draft(query: CallbackQuery) -> None:
        state = await draft_of(query)
        if state is None:
            return
        if not state[0].registration_open:
            await query.answer("Não está no horário de inscrição.", show_alert=True)
            return
        await show(query, render_draft(*state))

    @router.callback_query(F.data.startswith("gb:rv:"))
    async def review(query: CallbackQuery) -> None:
        state = await draft_of(query)
        if state is None:
            return
        hub, chosen = state
        if chosen.step != "reserve":
            await fail(query, "invalid_roster")
            return
        await show(query, render_review(hub, chosen))

    @router.callback_query(F.data.startswith("gb:reg:"))
    async def register(query: CallbackQuery) -> None:
        state = await draft_of(query)
        if state is None:
            return
        hub, chosen = state
        if chosen.champion is None:
            await fail(query, "invalid_roster")
            return
        ids = [item.character_id for item in hub.candidates]
        try:
            await service.register(
                query.from_user.id,
                front_1=tuple(ids[i] for i in chosen.front_1),
                front_2=tuple(ids[i] for i in chosen.front_2),
                champion=ids[chosen.champion],
                reserves=tuple(ids[i] for i in chosen.reserves),
                now=clock(),
            )
        except GuildBattleError as error:
            await fail(query, error.code)
            return
        await show_hub(query)

    @router.callback_query(F.data == "gb:sur")
    async def surrender_confirm(query: CallbackQuery) -> None:
        view = await service.foreground(query.from_user.id, now=clock())
        if view is None:
            await fail(query, "not_found")
            return
        await show(query, render_surrender_confirm(view))

    @router.callback_query(F.data.regexp(r"^gb:sur:[0-9a-f]{32}$"))
    async def surrender(query: CallbackQuery) -> None:
        fight_id = UUID(hex=(query.data or "").split(":")[2])
        try:
            outcome = await service.surrender(query.from_user.id, fight_id, now=clock())
        except GuildBattleError as error:
            await fail(query, error.code)
            return
        await finish(query, outcome)

    @router.callback_query(F.data == "gb:start")
    async def start_battle(query: CallbackQuery) -> None:
        # Não há início manual: a Batalha começa sozinha quando a inscrição fecha (21:00).
        await query.answer(
            "A Batalha começa sozinha às 21:00, quando a inscrição fecha.", show_alert=True
        )

    @router.callback_query(F.data == "gb:cx")
    async def cancel_confirm(query: CallbackQuery) -> None:
        await show(query, render_cancel_confirm())

    @router.callback_query(F.data == "gb:cxok")
    async def cancel(query: CallbackQuery) -> None:
        try:
            await service.cancel_registration(query.from_user.id, now=clock())
        except GuildBattleError as error:
            await fail(query, error.code)
            return
        await show_hub(query)

    @router.callback_query(GuildBattleCombatCallback.filter())
    async def fight(query: CallbackQuery, callback_data: GuildBattleCombatCallback) -> None:
        now = clock()
        view = await service.foreground(query.from_user.id, now=now)
        if (
            not isinstance(view, GuildBattleFightView)
            or view.battle.activity_id.hex != callback_data.activity
        ):
            if view is None:
                await fail(query, "not_found")
            else:
                await show(query, render_guild_battle(view))
            return
        if callback_data.target == "b":
            await query.answer("Esta ação ainda está em recarga.", show_alert=True)
            return
        if callback_data.action_index == FLASK_ACTION and callback_data.target in {"s", "r"}:
            fresh = callback_data.combat_version == view.battle.combat.version
            may = view.my_turn or can_still_flask(view)
            if callback_data.target == "r" or not fresh or not may:
                await show(query, render_guild_battle(view))
                return
            key = view.battle.combat_actor_key
            options, stock = await belt.flasks(query.from_user.id, view.battle.combat, key)
            if not options:
                await query.answer(NO_FLASK, show_alert=True)
                return
            await show(query, render_fight_flasks(view, options, stock))
            return
        if callback_data.target == "s":
            # A stale button only redraws the current round.
            fresh = callback_data.combat_version == view.battle.combat.version
            await show(
                query,
                render_fight_targets(view, callback_data.action_index)
                if fresh
                else render_guild_battle(view),
            )
            return
        try:
            outcome = await service.action(
                query.from_user.id,
                view.fight_id,
                callback_data.combat_version,
                callback_data.action_index,
                callback_data.target,
                now=now,
            )
        except GuildBattleError as error:
            await fail(query, error.code)
            return
        await finish(query, outcome)

    return router


def guild_battle_notice_target(settings) -> tuple[int | None, int | None]:
    """Group and topic of the notices; without a chosen topic nothing is sent."""
    topic_id = settings.community_guild_battle_topic_id
    if topic_id is None:
        return None, None
    return community_target(settings, topic_id, topic_id)


def register_guild_battle_notices(chat_id: int | None, topic_id: int | None):
    """Send the group notices of the Batalha de Guildas to the community chat.

    Without ``community_chat_id`` the notice is dropped (and logged). The Outbox may
    deliver twice; the unique ``dedup_key`` already stops the same fact being queued twice.
    """

    async def deliver(payload: Mapping[str, Any], *, bot: Any = None) -> None:
        if chat_id is None:
            logger.info("guild battle notice %s dropped: no community chat", payload.get("kind"))
            return
        if bot is None:
            from asterion.bot.runtime import get_bot_runtime

            bot = get_bot_runtime().bot
        kwargs: dict[str, Any] = {
            "chat_id": chat_id,
            "text": render_community_notice(payload),
            "parse_mode": "HTML",
        }
        if topic_id is not None:
            kwargs["message_thread_id"] = topic_id
        me = await bot.get_me()
        if me.username:
            kwargs["reply_markup"] = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="🛡️ Batalha de Guildas",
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

    OUTBOX_HANDLERS[COMMUNITY_TOPIC] = deliver
    return deliver
