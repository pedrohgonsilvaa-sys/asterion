"""Adaptador Telegram da história em 6 atos."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.contracts import ContractService
from asterion.application.contracts import is_enabled as contracts_enabled
from asterion.application.dungeons import DungeonService
from asterion.application.foreground import has_foreground_for_actor
from asterion.application.road import RoadService
from asterion.application.side_missions import SideMissionService
from asterion.application.side_missions import is_enabled as side_enabled
from asterion.application.story import StoryService, is_enabled
from asterion.bot.creation_handlers import present
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.refuge_ui import render_region_npc
from asterion.bot.road_ui import render_road
from asterion.bot.side_ui import add_mission_buttons
from asterion.bot.side_ui import render_diary_side as render_side_pages
from asterion.bot.story_ui import (
    FAR_AWAY,
    FINISHED,
    STALE,
    render_diary_contracts,
    render_diary_main,
    render_diary_menu,
    render_diary_side,
    render_story,
    render_story_item,
)
from asterion.bot.world_ui import render_adventure
from asterion.domain import story
from asterion.domain.region_hubs import REGION_HUBS, NpcRole
from asterion.domain.story import StoryError
from asterion.domain.story_lair import LAIR_ACT

ACCEPTED = "✍️ Missão aceita. Desbrave para seguir a história."


def story_router(
    service: StoryService,
    road: RoadService,
    images: dict[str, str],
    dungeons: DungeonService | None = None,
    contracts: ContractService | None = None,
    side: SideMissionService | None = None,
) -> Router:
    router = Router(name="story")
    router.callback_query.filter(F.message.chat.type == "private")

    async def show_road(query: CallbackQuery, view) -> None:
        await present(query.message, render_road(view), images, edit=True)

    async def close_result(actor: int):
        """Confirma a vitória ainda aberta. Devolve a tela que impede de seguir, se houver."""
        view = await road.resume(actor)
        if view is not None and view.kind == "exploration" and view.attempt_id is not None:
            await road.acknowledge_result(actor, view.attempt_id)
            view = await road.resume(actor)
        if await has_foreground_for_actor(service.sessions, actor, service.server_id):
            return view
        return None

    async def show_npc(query: CallbackQuery, actor: int) -> None:
        """O NPC do ato, um por ato: Alda, Dara, Nera, Sera Morn, Maro Keln e Sera Nol."""
        region = story.ACTS[await service.act(actor)].region
        screen = render_region_npc(
            region,
            NpcRole.LEADER,
            mission=await service.mission_button(actor, region),
            offer=await service.mission_offered(actor, region),
        )
        if side is not None:
            screen = add_mission_buttons(screen, NpcRole.LEADER, await side.menu(actor, region))
        await present(query.message, screen, images, edit=True)

    async def handle(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        """Executa a ação e desenha a tela. Devolve um aviso para o alerta, se houver."""
        if parts[1] == "diary":
            # ``story:diary`` é a capa; ``story:diary:<seção>:<página>``, cada seção.
            section = parts[2] if len(parts) > 2 else None
            page = int(parts[3]) if len(parts) > 3 else None
            with_contracts = contracts is not None and contracts_enabled()
            if section == "main":
                screen = render_diary_main(await service.diary(actor), page)
            elif section == "side":
                if side is not None and side_enabled():
                    screen = render_side_pages(await side.diary(actor), page)
                else:
                    screen = render_diary_side()
            elif section == "ctr" and with_contracts:
                screen = render_diary_contracts(await contracts.mine(actor), page or 0)
            else:
                screen = render_diary_menu(
                    contracts=with_contracts,
                    finished=is_enabled() and await service.finished(actor),
                    main=is_enabled(),
                )
            await present(query.message, screen, images, edit=True)
            return None
        blocking = await close_result(actor)
        if blocking is not None:
            await show_road(query, blocking)
            return None
        action = parts[1]
        if action == "lair":
            # ``story:lair`` sem número é o covil do Ato 1, como nos botões já enviados.
            act = int(parts[2]) if len(parts) > 2 else 1
            family = next((key for key, number in LAIR_ACT.items() if number == act), None)
            if family is None:
                raise StoryError("stale")
            if await service.lair_button(actor) is None or await service.act(actor) != act:
                view = await dungeons.detail(actor, family)
                await present(query.message, render_dungeons(view), images, edit=True)
                return None
            await present(
                query.message, render_story(await service.lair(actor)), images, edit=True
            )
            return None
        if action == "begin":
            screen = render_story(await service.begin_act(actor, int(parts[2])))
            await present(query.message, screen, images, edit=True)
            return None
        if action in {"talk", "accept", "deliver", "item", "take"}:
            world = await road.resume(actor)
            hub = REGION_HUBS[story.ACTS[await service.act(actor)].region].hub
            if world is None or world.location != hub:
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
                await show_npc(query, actor)
                return ACCEPTED
            await present(query.message, screen, images, edit=True)
            return None
        if action == "next":
            view = await service.current(actor)
        elif action == "enter":
            view = await service.enter_lair(actor, group=parts[2] == "g")
        elif action == "pick":
            view = await service.choose(actor, int(parts[2]), int(parts[3]))
        elif action == "go":
            view = await service.proceed(actor, int(parts[2]))
            if view is not None and view.fight:
                fight = await road.explore(actor, story_screen=view.screen, story_act=view.act)
                if fight is None:
                    return await road.explore_diagnosis(actor)
                await show_road(query, fight)
                return None
        else:
            raise StoryError("stale")
        if view is None:
            # A parte de fora acabou. O jogador volta à Aventura e vai por conta própria
            # contar ao NPC do ato (decisão do autor 2026-12-26).
            region = story.ACTS[await service.act(actor)].region
            screen = render_adventure(region, await service.lair_button(actor))
            await present(query.message, screen, images, edit=True)
            return None
        await present(query.message, render_story(view), images, edit=True)
        return None

    @router.callback_query(F.data.startswith("story:"))
    async def story_action(query: CallbackQuery):
        parts = (query.data or "").split(":")
        # O Diário também abre só com as Secundárias ligadas.
        diary = parts[1:2] == ["diary"] and side_enabled()
        if not (is_enabled() or diary) or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            notice = await handle(query, query.from_user.id, parts)
        except StoryError as exc:
            message = STALE
            if await service.finished(query.from_user.id):
                message = FINISHED
            elif str(exc) == "far_away":
                act = await service.act(query.from_user.id)
                # A abertura de um ato ainda não começado avisa o lugar dele.
                message = FAR_AWAY[int(parts[2]) if parts[1] == "begin" else act]
            await query.answer(message, show_alert=True)
            return
        except (IndexError, ValueError):
            await query.answer(STALE, show_alert=True)
            return
        await query.answer(notice[:190] if notice else None, show_alert=bool(notice))

    return router
