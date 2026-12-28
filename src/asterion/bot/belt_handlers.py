"""Botões da tela do Cinto."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.belt import BeltError, BeltService
from asterion.bot.belt_ui import ERRORS, belt_item_id, render_belt
from asterion.bot.creation_handlers import present


def belt_router(service: BeltService, images: dict[str, str]) -> Router:
    router = Router(name="belt")
    router.callback_query.filter(F.message.chat.type == "private")

    async def show(query: CallbackQuery, view, page: int = 0) -> None:
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_belt(view, page), images, edit=True)

    @router.callback_query(F.data.regexp(r"^belt:root(:\d+)?$"))
    async def root(query: CallbackQuery) -> None:
        page = (query.data or "").removeprefix("belt:root").strip(":")
        await query.answer()
        await show(query, await service.view(query.from_user.id), int(page or 0))

    @router.callback_query(F.data == "belt:fill")
    async def fill(query: CallbackQuery) -> None:
        try:
            view = await service.refill(query.from_user.id)
        except BeltError as error:
            await query.answer(ERRORS[error.code], show_alert=True)
            return
        await query.answer()
        await show(query, view)

    @router.callback_query(F.data.regexp(r"^belt:set:\d+:\d+:\d+$"))
    async def change(query: CallbackQuery) -> None:
        _, _, index, target, page = (query.data or "").split(":")
        item_id = belt_item_id(index)
        try:
            if item_id is None:
                raise BeltError("unavailable")
            view = await service.change(query.from_user.id, item_id, int(target))
        except BeltError as error:
            await query.answer(ERRORS[error.code], show_alert=True)
            return
        await query.answer()
        await show(query, view, int(page))

    return router
