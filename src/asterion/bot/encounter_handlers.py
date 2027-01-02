"""Adaptador Telegram dos Encontros do Desbravar (callbacks ``enc:``)."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.encounters import EncounterService
from asterion.application.road import RoadService
from asterion.bot import encounter_ui
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.encounter_ui import render_encounter, render_ware
from asterion.bot.road_ui import render_road
from asterion.domain.encounters import EncounterError

_REFUSED = {
    "busy": encounter_ui.BUSY,
    "far_away": encounter_ui.FAR_AWAY,
    "crowns": encounter_ui.NO_CROWNS,
}


class EncounterFind:
    """Encontro no Desbravar (``desbravar_finds``)."""

    def __init__(self, service: EncounterService):
        self.service = service

    async def reopen(self, actor: int) -> Screen | None:
        view = await self.service.reopen(actor)
        return None if view is None else render_encounter(view)

    async def roll(self, actor: int) -> Screen | None:
        view = await self.service.search(actor)
        return None if view is None else render_encounter(view)


def encounter_router(
    service: EncounterService, road: RoadService, images: dict[str, str]
) -> Router:
    router = Router(name="encounters")
    router.callback_query.filter(F.message.chat.type == "private")

    async def handle(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        notice = None
        if parts[1] == "pick":
            view = await service.choose(actor, int(parts[2]), int(parts[3]))
            if view.fight is None and view.gains.paid:
                notice = encounter_ui.BOUGHT  # aviso com botão OK, como nas lojas
            screen = render_encounter(view)
        elif parts[1] == "elx":
            view = await service.buy_elixir(actor, int(parts[2]))
            notice = encounter_ui.BOUGHT
            screen = render_encounter(view)
        elif parts[1] in {"ware", "stall"}:
            # Mercador: ver a mercadoria e voltar à banca não gasta nada.
            view = await service.reopen(actor)
            if view is None or view.version != int(parts[2]) or not view.prices:
                raise EncounterError("stale")
            screen = (
                render_ware(view, int(parts[3])) if parts[1] == "ware" else render_encounter(view)
            )
        elif parts[1] == "fight":
            view = await road.explore(actor, scene=await service.fight(actor, int(parts[2])))
            if view is None:
                return await road.explore_diagnosis(actor)
            screen = render_road(view)
        else:
            raise EncounterError("stale")
        await present(query.message, screen, images, edit=True)
        return notice

    @router.callback_query(F.data.startswith("enc:"))
    async def encounter_action(query: CallbackQuery):
        if not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            notice = await handle(query, query.from_user.id, (query.data or "").split(":"))
        except EncounterError as exc:
            await query.answer(_REFUSED.get(str(exc), encounter_ui.STALE), show_alert=True)
            return
        except (IndexError, ValueError):
            await query.answer(encounter_ui.STALE, show_alert=True)
            return
        await query.answer(notice[:190] if notice else None, show_alert=bool(notice))

    return router
