"""Adaptador Telegram dos Contratos Regionais (Documento B)."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.contracts import COMPLETED, ContractError, ContractService
from asterion.application.foreground import has_foreground_for_actor
from asterion.application.road import region_key_of
from asterion.application.scene_fights import SceneFight
from asterion.bot.contracts_ui import (
    ABANDONED_TEXT,
    CLAIMED_TEXT,
    error_text,
    render_answer,
    render_board,
    render_contract,
    render_detail,
    render_mine,
    render_sighting,
)
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import unpack
from asterion.bot.road_ui import CONTRACT_DONE_NOTICE, render_road
from asterion.bot.world_ui import render_adventure


class ContractFind:
    """Cena narrativa e achado de Busca no Desbravar (``desbravar_finds``)."""

    def __init__(self, service: ContractService):
        self.service = service

    async def reopen(self, actor: int) -> Screen | None:
        found = await self.service.reopen(actor)
        return None if found is None else render_sighting(found)

    async def roll(self, actor: int) -> Screen | None:
        found = await self.service.search(actor)
        return None if found is None else render_sighting(found)


def contracts_router(
    service: ContractService, images: dict[str, str], story=None
) -> Router:
    router = Router(name="contracts")
    road = service.road

    async def close_result(actor: int):
        """Confirma a vitória ainda aberta. Devolve a tela que impede de seguir, se houver."""
        view = await road.resume(actor)
        if view is not None and view.kind == "exploration" and view.attempt_id is not None:
            await road.acknowledge_result(actor, view.attempt_id)
            view = await road.resume(actor)
        if await has_foreground_for_actor(service.sessions, actor, service.server_id):
            return view
        return None

    async def show(query: CallbackQuery, screen: Screen) -> None:
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def handle(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        action = parts[1]
        if action in {"root", "b"}:
            await show(query, render_board(await service.board(actor)))
            return None
        if action == "m":
            page = int(parts[2]) if len(parts) > 2 else 0
            await show(query, render_mine(await service.mine(actor), page))
            return None
        instance_id, version = unpack(parts[2]), int(parts[3])
        if action == "d":
            view = await service.get(actor, instance_id)
            if view.version != version:
                raise ContractError("stale")
            await show(query, render_detail(view))
        elif action == "a":
            view = await service.accept(actor, instance_id, version)
            await show(query, render_contract(view))
        elif action == "o":
            back = "story:diary:ctr" if parts[4:] == ["d"] else None
            await show(query, render_contract(await service.get(actor, instance_id), back))
        elif action == "c":
            view = await service.claim(actor, instance_id, version)
            await show(query, render_contract(view))
            return CLAIMED_TEXT
        elif action in {"x", "z"}:  # "z" era a confirmação; botões antigos ainda valem
            await service.abandon(actor, instance_id, version)
            await show(query, render_board(await service.board(actor)))
            return ABANDONED_TEXT
        elif action in {"s", "f"}:
            blocking = await close_result(actor)
            if blocking is not None:
                await show(query, render_road(blocking))
            elif action == "s":
                view = await service.choose(actor, instance_id, version, int(parts[4]))
                if view.state != COMPLETED:
                    await show(query, render_answer(view))
                    return None
                # Cumprido: sem tela de Continuar, o jogador segue no menu Aventura.
                place = await road.resume(actor)
                lair = await story.lair_button(actor) if story is not None else None
                steps = await road.first_steps(actor)
                await show(
                    query,
                    render_adventure(
                        region_key_of(place.location) if place else None,
                        lair,
                        len(steps) if steps is not None else None,
                    ),
                )
                return CONTRACT_DONE_NOTICE
            else:
                view = await service.scene_fight(actor, instance_id, version)
                fight = await road.explore(
                    actor,
                    # Luta normal da Região: um inimigo fixo ficava muito acima dela.
                    scene=SceneFight("contract", view.instance_id.hex),
                )
                if fight is None:
                    return await road.explore_diagnosis(actor)
                await show(query, render_road(fight))
        else:
            raise ValueError(action)
        return None

    @router.callback_query(F.data.startswith("ctr:"))
    async def contracts(query: CallbackQuery):
        try:
            notice = await handle(query, query.from_user.id, (query.data or "").split(":"))
        except ContractError as exc:
            await query.answer(error_text(exc.code), show_alert=True)
            return
        except (IndexError, KeyError, ValueError):
            await query.answer(error_text("stale"), show_alert=True)
            return
        if notice == CONTRACT_DONE_NOTICE:
            await query.answer(notice, show_alert=True)
            return
        await query.answer(notice[:190] if notice else None)

    return router
