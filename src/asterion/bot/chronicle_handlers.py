"""Telegram adapters for the Crônica, the Trilha and the Salão da Vigília."""

from __future__ import annotations

from datetime import datetime

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from asterion.application.chronicle import ChronicleError, ChronicleService
from asterion.application.chronicle_activities import ChronicleActivityService
from asterion.application.chronicle_encounters import ChronicleEncounterService
from asterion.bot.chronicle_ui import (
    error_text,
    render_chapter,
    render_chronicle,
    render_eco,
    render_encounter,
    render_hall,
    render_here,
    render_milestones,
    render_notice,
    render_past,
    render_readings,
    render_talk,
    render_trail,
    render_vote,
    vote_notice,
)
from asterion.bot.combat_ui import (
    ChronicleCombatCallback,
    ChronicleIntentCallback,
    art_cooldown_notice,
)
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.group_pull import GroupStarter
from asterion.bot.groups_ui import render_call_empty
from asterion.bot.telegram_outbox import OutboundTelegram, TelegramOutbox
from asterion.domain.chronicle import Outcome

# Tópico da Crônica na comunidade (decisão do autor, 2027-01-02).
NOTICE_TOPIC_ID = 1999


def chronicle_notice_target(settings) -> tuple[int | None, int | None]:
    """Grupo e tópico dos avisos da Crônica (tópico escolhido pelo autor)."""
    from asterion.bot.flagelo_handlers import community_target

    return community_target(settings, settings.community_chronicle_topic_id, NOTICE_TOPIC_ID)


async def send_chronicle_notices(
    service: ChronicleService,
    outbox: TelegramOutbox,
    chat_id: int | None,
    topic_id: int | None,
    bot_username: str | None = None,
    *,
    now: datetime | None = None,
) -> int:
    """Enfileira os avisos no tópico da comunidade; repetir o job não repete mensagem."""
    if chat_id is None:
        return 0
    notices = await service.community_notices(now=now)
    if not notices:
        return 0
    if bot_username is None:
        from asterion.bot.runtime import get_bot_runtime

        bot_username = (await get_bot_runtime().bot.me()).username
    messages = []
    for notice in notices:
        screen = render_notice(notice, bot_username)
        messages.append(
            OutboundTelegram(
                chat_id=chat_id,
                text=screen.text,
                dedup_key=notice.key,
                reply_markup=screen.keyboard,
                parse_mode=screen.parse_mode,
                expires_at=notice.expires_at,
                message_thread_id=topic_id,
            )
        )
    return await outbox.send_many(messages)


def chronicle_router(
    service: ChronicleService,
    images: dict[str, str],
    activities: ChronicleActivityService | None = None,
    encounters: ChronicleEncounterService | None = None,
    starter: GroupStarter | None = None,
) -> Router:
    router = Router(name="chronicle")

    async def show(query: CallbackQuery, screen: Screen) -> None:
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def chapter_screen(actor: int, number: int) -> Screen:
        view = await service.view(actor)
        chapter = next((item for item in view.chapters if item.number == number), None)
        if chapter is None:
            raise ChronicleError("chronicle_chapter_locked")
        actions = () if activities is None else await activities.actions(actor)
        fights = () if encounters is None else await encounters.encounters(actor)
        mission = None if activities is None else await activities.mission(actor, number)
        return render_chapter(
            view,
            chapter,
            mission,
            tuple(a for a in actions if a.objective.chapter == number),
            tuple(f for f in fights if f.objective.chapter == number),
        )

    def active() -> ChronicleActivityService:
        if activities is None:
            raise ChronicleError("unknown")
        return activities

    async def dispatch(query: CallbackQuery, actor: int) -> None:
        parts = (query.data or "").split(":")
        match parts:
            case ["cr", "root"]:
                await show(query, render_chronicle(await service.view(actor)))
            case ["cr", "ch", number] if number.isdigit():
                await show(query, await chapter_screen(actor, int(number)))
            case ["cr", "accept", number] if number.isdigit():
                await active().accept(actor, int(number))
                await show(query, await chapter_screen(actor, int(number)))
            case ["cr", "choose", number, index] if number.isdigit() and index.isdigit():
                await active().choose(actor, int(number), int(index))
                await show(query, await chapter_screen(actor, int(number)))
            case ["cr", "conclude", number] if number.isdigit():
                await service.conclude_chapter(actor, int(number))
                await show(query, await chapter_screen(actor, int(number)))
            case ["cr", "past"]:
                await show(query, render_past(await service.view(actor)))
            case ["cr", "eco"]:
                fights = () if encounters is None else await encounters.encounters(actor)
                await show(query, render_eco(fights))
            case ["cr", "here"]:
                actions = () if activities is None else await activities.here(actor)
                fights = () if encounters is None else await encounters.here(actor)
                await show(query, render_here(actions, fights))
            case ["cr", "fight", number, slot] if number.isdigit() and slot.isdigit():
                if encounters is None:
                    raise ChronicleError("unknown")
                fight_view = await encounters.start(actor, int(number), int(slot))
                await show(query, render_encounter(fight_view))
            case ["cr", "gfight", number, slot] if number.isdigit() and slot.isdigit():
                if encounters is None:
                    raise ChronicleError("unknown")
                solo = f"cr:fight:{number}:{slot}"
                if starter is None:
                    fight_view = await encounters.start(actor, int(number), int(slot))
                    await show(query, render_encounter(fight_view))
                    return
                launch = await starter.chronicle_fight(query, int(number), int(slot))
                if not launch.handled:
                    await show(
                        query,
                        render_call_empty(
                            "Ninguém do grupo pode entrar agora."
                            if launch.is_leader
                            else "Só o líder do grupo inicia com o grupo.",
                            solo,
                            launch.notes,
                        ),
                    )
            case ["cr", "talk", number, slot] if number.isdigit() and slot.isdigit():
                await show(query, render_talk(await active().talk(actor, int(number), int(slot))))
            case ["cr", "read", number, slot] if number.isdigit() and slot.isdigit():
                view = await active().readings(actor, int(number), int(slot))
                await show(query, render_readings(view))
            case ["cr", "read", number, slot, point] if number.isdigit() and slot.isdigit():
                view = await active().examine(actor, int(number), int(slot), point)
                await show(query, render_readings(view))
            case ["cr", "vote"]:
                await show(query, render_vote(await service.view(actor)))
            case ["cr", "vote", option]:
                view = await service.vote(actor, option)
                await show(query, render_vote(view, vote_notice(Outcome(option))))
            case ["cr", "trail"]:
                await show(query, render_trail(await service.track(actor)))
            case ["cr", "trail", ("free" | "premium") as track, page] if page.isdecimal():
                await show(query, render_milestones(await service.track(actor), track, int(page)))
            case ["cr", "trail", "claim"]:
                result = await service.claim(actor)
                await show(query, render_trail(await service.track(actor), result))
            case ["cr", "hall"]:
                await show(query, render_hall(await service.hall(actor)))
            case _:
                raise ChronicleError("unknown")

    @router.message(CommandStart(magic=F.args == "cronica"), F.chat.type == "private")
    async def open_from_notice(message: Message) -> None:
        screen = render_chronicle(await service.view(message.from_user.id))
        await present(message, screen, images)

    @router.message(CommandStart(), F.chat.type == "private")
    @router.message(Command("menu"), F.chat.type == "private")
    async def resume_fight(message: Message) -> None:
        if encounters is None or message.from_user is None:
            raise SkipHandler
        view = await encounters.foreground(message.from_user.id)
        if view is None:
            raise SkipHandler
        await present(message, render_encounter(view), images)

    @router.callback_query(ChronicleCombatCallback.filter())
    async def fight(query: CallbackQuery, callback_data: ChronicleCombatCallback) -> None:
        view = None
        if encounters is not None:
            if callback_data.action.startswith(("a", "defend")):
                # Arte/Defender em recarga: o botão fica visível, mas o clique só avisa.
                current = await encounters.foreground(query.from_user.id)
                combat = getattr(current, "combat", None)
                if combat is not None and current.activity_id == callback_data.activity_id:
                    notice = art_cooldown_notice(combat, callback_data.action)
                    if notice is not None:
                        await query.answer(notice, show_alert=True)
                        return
            view = await encounters.action(
                query.from_user.id,
                callback_data.activity_id,
                callback_data.version,
                callback_data.action,
            )
        if view is None:
            await query.answer(error_text("chronicle_fight_over"), show_alert=True)
            return
        await query.answer()
        await show(query, render_encounter(view))

    @router.callback_query(ChronicleIntentCallback.filter())
    async def fight_intent(query: CallbackQuery, callback_data: ChronicleIntentCallback) -> None:
        view = None
        if encounters is not None:
            view = await encounters.intent(
                query.from_user.id,
                callback_data.activity_id,
                callback_data.combat_version,
                callback_data.action_index,
                callback_data.target,
            )
        if view is None:
            await query.answer(error_text("chronicle_fight_over"), show_alert=True)
            return
        await query.answer()
        await show(query, render_encounter(view))

    @router.callback_query(F.data.startswith("cr:"))
    async def callback(query: CallbackQuery) -> None:
        try:
            await dispatch(query, query.from_user.id)
        except ChronicleError as exc:
            await query.answer(error_text(exc.code), show_alert=True)
            return
        await query.answer()

    return router
