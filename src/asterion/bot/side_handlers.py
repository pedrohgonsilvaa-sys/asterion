"""Adaptador Telegram das Missões Secundárias (callbacks ``side:``)."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.foreground import has_foreground_for_actor
from asterion.application.road import RoadService
from asterion.application.side_missions import SideMissionService, is_enabled
from asterion.application.story import StoryService
from asterion.bot import side_ui
from asterion.bot.creation_handlers import present
from asterion.bot.refuge_ui import render_region_npc
from asterion.bot.road_ui import render_road
from asterion.bot.side_ui import add_mission_buttons, npc_role, render_side
from asterion.bot.trainer_menu import trainer_menu
from asterion.bot.world_ui import render_adventure
from asterion.domain import side_missions as side
from asterion.domain.region_hubs import NpcRole
from asterion.domain.side_missions import SideError

ACCEPTED = "✍️ Missão aceita. Desbrave para seguir o pedido."


def side_router(
    service: SideMissionService,
    road: RoadService,
    images: dict[str, str],
    story: StoryService | None = None,
    trainers=None,
    professions=None,
) -> Router:
    router = Router(name="side")
    router.callback_query.filter(F.message.chat.type == "private")

    async def show(query: CallbackQuery, screen) -> None:
        await present(query.message, screen, images, edit=True)

    async def close_result(actor: int):
        """Confirma a vitória ainda aberta. Devolve a tela que impede de seguir, se houver."""
        view = await road.resume(actor)
        if view is not None and view.kind == "exploration" and view.attempt_id is not None:
            await road.acknowledge_result(actor, view.attempt_id)
            view = await road.resume(actor)
        if await has_foreground_for_actor(service.sessions, actor, service.server_id):
            return view
        return None

    async def show_adventure(query: CallbackQuery, actor: int, region: str) -> None:
        lair = await story.lair_button(actor) if story is not None else None
        await show(query, render_adventure(region, lair))

    async def show_npc(query: CallbackQuery, actor: int, mission: str) -> None:
        """Menu do NPC da missão, depois de aceitar ou abandonar."""
        region, role = side.region_key(mission), npc_role(mission)
        story_button, offer = None, False
        if story is not None and role is NpcRole.LEADER:
            story_button = await story.mission_button(actor, region)
            offer = await story.mission_offered(actor, region)
        if role is NpcRole.TRAINER:
            screen = await trainer_menu(trainers, professions, actor, region)
        else:
            screen = render_region_npc(region, role, mission=story_button, offer=offer)
        await show(
            query,
            add_mission_buttons(screen, role, await service.menu(actor, region)),
        )

    async def handle(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        blocking = await close_result(actor)
        if blocking is not None:
            await show(query, render_road(blocking))
            return None
        if parts[1] == "next":  # Continuar da Vitória: a próxima cena, ou a Aventura
            view = await service.reopen(actor)
            if view is not None:
                await show(query, render_side(view))
            else:
                await show_adventure(query, actor, await service.region(actor))
            return None
        action, mission = parts[1], parts[2]
        if action == "talk":
            await show(query, render_side(await service.talk(actor, mission)))
            return None
        version = int(parts[3])
        if action == "accept":
            await service.accept(actor, mission, version)
            await show_npc(query, actor, mission)
            return ACCEPTED
        if action == "abandon":
            await service.abandon(actor, mission, version)
            await show_npc(query, actor, mission)
            return None
        if action == "deliver":
            view = await service.deliver(actor, mission, version)
        elif action == "pick":
            view = await service.choose(actor, mission, version, int(parts[4]))
        elif action == "go":
            view = await service.proceed(actor, mission, version)
            if view is None:
                await show_adventure(query, actor, side.region_key(mission))
                return None
            if view.fight is None:  # segunda cena, logo depois da primeira
                await show(query, render_side(view))
                return None
            fight = await road.explore(actor, scene=view.fight)
            if fight is None:
                return await road.explore_diagnosis(actor)
            await show(query, render_road(fight))
            return None
        else:
            raise SideError("stale")
        await show(query, render_side(view))
        return None

    @router.callback_query(F.data.startswith("side:"))
    async def side_action(query: CallbackQuery):
        if not is_enabled() or not isinstance(query.message, Message):
            await query.answer()
            return
        parts = (query.data or "").split(":")
        try:
            notice = await handle(query, query.from_user.id, parts)
        except SideError as exc:
            code = str(exc)
            if code == "far_away":
                await query.answer(side_ui.far_away(parts[2]), show_alert=True)
            else:
                message = side_ui.BUSY if code == "busy" else side_ui.STALE
                await query.answer(message, show_alert=True)
            return
        except (IndexError, ValueError, KeyError):
            await query.answer(side_ui.STALE, show_alert=True)
            return
        await query.answer(notice[:190] if notice else None, show_alert=bool(notice))

    return router
