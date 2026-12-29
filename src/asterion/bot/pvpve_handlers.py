"""Botões e tela viva do encontro entre jogadores no Desbravar."""

from __future__ import annotations

from uuid import UUID

from aiogram import Bot, F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.types import CallbackQuery, Message

from asterion.application.belt import FLASK_ACTION, BeltService
from asterion.application.road import RoadService
from asterion.bot.combat_timer import Tick
from asterion.bot.combat_timer import register as register_timer
from asterion.bot.creation_handlers import edit_screen, present
from asterion.bot.creation_ui import Screen
from asterion.bot.pvp_flask_ui import NO_FLASK
from asterion.bot.pvpve_ui import PvpveCombatCallback, render_fight_flasks
from asterion.bot.road_ui import render_road
from asterion.domain.combat import choice_state

# A tela de cada jogador se relê sozinha: é assim que o movimento do rival aparece.
REFRESH_SECONDS = 2.0
# Na busca, um bloco da barra por segundo.
SEARCH_REFRESH_SECONDS = 1.0


def pvpve_router(road: RoadService, images: dict[str, str]) -> Router:
    router = Router(name="pvpve")
    belt = BeltService(road.sessions, road.server_id)
    router.callback_query.filter(F.message.chat.type == "private")

    def pvpve_timer(message: Message, activity_id: UUID):
        actor = message.chat.id
        shown: list[str] = []
        picture: list[int | None] = [None]

        async def redraw(bot: Bot, chat_id: int, message_id: int, screen: Screen) -> bool:
            """Como a edição de legenda, mas troca a foto quando o adversário da vez muda."""
            if screen.portrait_owner != picture[0]:
                done = await edit_screen(message, message_id, screen, images)
                picture[0] = screen.portrait_owner
                return done
            await bot.edit_message_caption(
                chat_id=chat_id,
                message_id=message_id,
                caption=screen.text,
                reply_markup=screen.keyboard,
                parse_mode=screen.parse_mode,
            )
            return True

        async def refresh():
            await road.pvpve.tick(activity_id)
            view = await road.resume(actor)
            if view is None:
                return None
            screen = render_road(view)
            live = screen.timer == f"pvpve:{activity_id.hex}"
            if not live or (shown and shown[0] != view.kind):
                # Busca virou luta, ou a luta acabou: a imagem também muda.
                await present(message, screen, images, edit=True)
                return None
            shown[:] = [view.kind]
            searching = view.kind == "pvpve_search"
            return Tick(
                screen,
                None,
                SEARCH_REFRESH_SECONDS if searching else REFRESH_SECONDS,
                None if searching else redraw,
            )

        async def expire():
            return None

        return refresh, expire

    register_timer("pvpve", pvpve_timer)

    async def show(query: CallbackQuery, view) -> None:
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_road(view), images, edit=True)

    def token(query: CallbackQuery) -> UUID:
        return UUID(hex=(query.data or "").rsplit(":", 1)[1])

    @router.callback_query(F.data.regexp(r"^road:pvpve:cancel:q:[0-9a-f]{32}$"))
    async def cancel_search(query: CallbackQuery) -> None:
        view = await road.pvpve.cancel_queue(query.from_user.id, queue_id=token(query))
        await query.answer()
        await show(query, view)

    @router.callback_query(F.data.regexp(r"^road:pvpve:prey:[0-9a-f]{32}$"))
    async def follow_prey(query: CallbackQuery) -> None:
        await road.pvpve.begin_prey(query.from_user.id, token(query))
        view = await road.resume(query.from_user.id)
        await query.answer()
        await show(query, view)

    @router.callback_query(F.data.in_({"tdo:explore:back", "menu:back"}))
    async def leave_prey(query: CallbackQuery) -> None:
        """Sair pela tela de vitória deixa a presa para trás; a navegação segue normal."""
        markup = getattr(query.message, "reply_markup", None)
        for row in markup.inline_keyboard if markup is not None else ():
            for item in row:
                if (item.callback_data or "").startswith("road:pvpve:prey:"):
                    activity_id = UUID(hex=item.callback_data.rsplit(":", 1)[1])
                    await road.pvpve.leave_prey(query.from_user.id, activity_id)
        raise SkipHandler()

    @router.callback_query(PvpveCombatCallback.filter())
    async def fight(query: CallbackQuery, callback_data: PvpveCombatCallback) -> None:
        if callback_data.target == "b":
            await query.answer("Esta ação ainda está em recarga.", show_alert=True)
            return
        try:
            activity_id = UUID(hex=callback_data.activity)
            version = callback_data.combat_version
            index = callback_data.action_index
        except ValueError:
            await query.answer()
            return
        if index == FLASK_ACTION and callback_data.target in {"s", "r"}:
            view = await road.resume(query.from_user.id)
            fighting = (
                view is not None
                and view.combat_context == "pvpve"
                and view.combat is not None
                and view.combat.version == version
            )
            if fighting and callback_data.target == "s":
                key = view.combat_actor_key
                options, stock = await belt.flasks(
                    query.from_user.id, choice_state(view.combat, key), key
                )
                if not options:
                    await query.answer(NO_FLASK, show_alert=True)
                    return
                await query.answer()
                await present(
                    query.message, render_fight_flasks(view, options, stock), images, edit=True
                )
                return
            await query.answer()
            await show(query, view)
            return
        view = await road.pvpve.action_intent(
            query.from_user.id, activity_id, version, index, callback_data.target
        )
        if view is None:
            view = await road.resume(query.from_user.id)
        await query.answer()
        await show(query, view)

    return router
