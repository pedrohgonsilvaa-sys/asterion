"""Rotas das lojas da Guilda e da Arena."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.conquest_shop import ConquestShopService
from asterion.bot.conquest_shop_ui import (
    ERRORS,
    SHOP_BY_TOKEN,
    render_detail,
    render_list,
    render_root,
)
from asterion.bot.creation_handlers import present
from asterion.domain.conquest_shop import CATEGORIES


def _number(parts: list[str], index: int) -> int:
    token = parts[index] if len(parts) > index else ""
    return int(token) if token.isascii() and token.isdecimal() and len(token) < 10 else 0


def conquest_shop_router(service: ConquestShopService, images: dict[str, str]) -> Router:
    router = Router(name="conquest_shop")
    router.callback_query.filter(F.message.chat.type == "private")

    @router.callback_query(F.data.startswith("cshop:"))
    async def shop(query: CallbackQuery):
        parts = (query.data or "").split(":")
        name = SHOP_BY_TOKEN.get(parts[1])
        if name is None or not isinstance(query.message, Message):
            await query.answer()
            return
        actor = query.from_user.id
        action = parts[2] if len(parts) > 2 else ""
        index = _number(parts, 3)
        view = await service.view(actor, name)
        if isinstance(view, str):
            await query.answer(ERRORS[view], show_alert=True)
            return
        notice = None
        if action == "b" and index < len(view.offers):
            outcome = await service.buy(actor, name, view.offers[index].key, _number(parts, 4))
            if not outcome.ok:
                await query.answer(ERRORS[outcome.reason], show_alert=True)
                if outcome.reason != "stale":
                    return
            else:
                await query.answer()
                notice = f"✅ <b>{outcome.name}</b> foi para o Inventário."
            refreshed = await service.view(actor, name)
            view = view if isinstance(refreshed, str) else refreshed
        else:
            await query.answer()
        if action in {"i", "b"} and index < len(view.offers):
            screen = render_detail(view, index, notice)
        elif action == "l" and index < len(CATEGORIES):
            screen = render_list(view, index, _number(parts, 4))
        else:
            screen = render_root(view)
        await present(query.message, screen, images, edit=True)

    return router
