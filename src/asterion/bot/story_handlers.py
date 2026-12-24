"""Adaptador Telegram da história em 6 atos."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.dungeons import DungeonService
from asterion.application.foreground import has_foreground_for_actor
from asterion.application.road import REFUGE, RoadService
from asterion.application.story import StoryService, is_enabled
from asterion.bot.creation_handlers import present
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.refuge_ui import render_alda
from asterion.bot.road_ui import render_road
from asterion.bot.story_ui import (
    FAR_AWAY,
    STALE,
    render_diary,
    render_story,
    render_story_item,
)
from asterion.domain.story import StoryError
from asterion.domain.story_lair import CAMARA_LAIR_ID

ACCEPTED = "📕 Missão aceita. Desbrave para seguir a história."


def story_router(
    service: StoryService,
    road: RoadService,
    images: dict[str, str],
    dungeons: DungeonService | None = None,
) -> Router:
    router = Router(name="story")
    router.callback_query.filter(F.message.chat.type == "private")

    async def show_road(query: CallbackQuery, view) -> None:
        await present(query.message, render_road(view), images, edit=True)

    async def open_lair(query: CallbackQuery, actor: int, mode: str) -> None:
        """Começa a luta do covil: sozinho, ou pela escolha de quem entra."""
        if mode == "group":
            view = await dungeons.party_roster(actor, CAMARA_LAIR_ID)
        else:
            view = await dungeons.start_solo(actor, CAMARA_LAIR_ID)
        await present(query.message, render_dungeons(view), images, edit=True)

    async def close_result(actor: int):
        """Confirma a vitória ainda aberta. Devolve a tela que impede de seguir, se houver."""
        view = await road.resume(actor)
        if view is not None and view.kind == "exploration" and view.attempt_id is not None:
            await road.acknowledge_result(actor, view.attempt_id)
            view = await road.resume(actor)
        if await has_foreground_for_actor(service.sessions, actor, service.server_id):
            return view
        return None

    async def handle(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        """Executa a ação e desenha a tela. Devolve um aviso para o alerta, se houver."""
        if parts[1] == "diary":
            page = int(parts[2]) if len(parts) > 2 else 0
            screen = render_diary(await service.diary(actor), page)
            await present(query.message, screen, images, edit=True)
            return None
        blocking = await close_result(actor)
        if blocking is not None:
            await show_road(query, blocking)
            return None
        action = parts[1]
        if action == "lair":
            if await service.lair_button(actor) is None:
                view = await dungeons.detail(actor, CAMARA_LAIR_ID)
                await present(query.message, render_dungeons(view), images, edit=True)
                return None
            await present(
                query.message, render_story(await service.lair(actor)), images, edit=True
            )
            return None
        if action in {"talk", "accept", "deliver", "item", "take"}:
            world = await road.resume(actor)
            if world is None or world.location != REFUGE:
                raise StoryError("far_away")
            if action == "talk":
                screen = render_story(await service.talk(actor))
            elif action == "item":
                index = int(parts[3])
                view = await service.reward_item(actor, int(parts[2]), index)
                screen = render_story_item(view, index)
            elif action == "take":
                screen = render_story(await service.take(actor, int(parts[2]), int(parts[3])))
            elif action == "deliver":
                screen = render_story(await service.deliver(actor, int(parts[2])))
            else:
                await service.accept(actor, int(parts[2]))
                screen = render_alda(await service.mission_button(actor))
            await present(query.message, screen, images, edit=True)
            return ACCEPTED if action == "accept" else None
        if action == "next":
            view = await service.current(actor)
        elif action == "enter":
            view = await service.enter_lair(actor, group=parts[2] == "g")
        elif action == "pick":
            view = await service.choose(actor, int(parts[2]), int(parts[3]))
        elif action == "go":
            view = await service.proceed(actor, int(parts[2]))
            if view is not None and view.fight:
                fight = await road.explore(actor, story_screen=view.screen)
                if fight is None:
                    return await road.explore_diagnosis(actor)
                await show_road(query, fight)
                return None
        else:
            raise StoryError("stale")
        if view is not None and view.enter is not None:
            await open_lair(query, actor, view.enter)
            return None
        if view is None:
            # A parte de fora acabou: falta voltar ao Refúgio e contar à Alda.
            await present(
                query.message,
                render_alda(await service.mission_button(actor)),
                images,
                edit=True,
            )
            return None
        await present(query.message, render_story(view), images, edit=True)
        return None

    @router.callback_query(F.data.startswith("story:"))
    async def story_action(query: CallbackQuery):
        if not is_enabled() or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            notice = await handle(query, query.from_user.id, (query.data or "").split(":"))
        except StoryError as exc:
            await query.answer(FAR_AWAY if str(exc) == "far_away" else STALE, show_alert=True)
            return
        except (IndexError, ValueError):
            await query.answer(STALE, show_alert=True)
            return
        await query.answer(notice[:190] if notice else None, show_alert=bool(notice))

    return router
