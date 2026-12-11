"""Rotas do Telegram para a loja de Sila (Refúgio do Ocaso)."""

from __future__ import annotations

from uuid import UUID

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.npc_shop import NpcShopService, ShopOutcome, ShopRejected
from asterion.bot.creation_handlers import present
from asterion.bot.npc_shop_ui import (
    REJECTION_TEXT,
    SHOP_PAGE_SIZE,
    SHOP_REGION,
    render_shop_consumables,
    render_shop_equipment,
    render_shop_root,
    render_shop_sell,
)
from asterion.domain.npc_shop import shop_equipment


def _page(token: str) -> int:
    return int(token) if token.isdecimal() else 0


def npc_shop_router(service: NpcShopService, images: dict[str, str]) -> Router:
    router = Router(name="npc_shop")
    router.callback_query.filter(F.message.chat.type == "private")

    @router.callback_query(F.data.startswith("shop:"))
    async def shop(query: CallbackQuery):
        if not isinstance(query.message, Message) or query.data is None:
            await query.answer()
            return
        actor = query.from_user.id
        parts = query.data.split(":", 2)
        action = parts[1] if len(parts) > 1 else "root"
        arg = parts[2] if len(parts) > 2 else ""

        outcome: ShopOutcome | None = None
        if action == "bc":
            outcome = await service.buy_consumable(actor, arg, 1)
        elif action == "be":
            entries = shop_equipment(SHOP_REGION)
            if arg.isdecimal() and int(arg) < len(entries):
                outcome = await service.buy_equipment(actor, entries[int(arg)].template_id)
        elif action == "sc":
            outcome = await service.sell_consumable(actor, arg, 1)
        elif action == "se":
            try:
                outcome = await service.sell_equipment(actor, UUID(hex=arg))
            except ValueError:
                outcome = None

        notice = None
        if outcome is not None and not outcome.ok and outcome.reason is not None:
            notice = REJECTION_TEXT[outcome.reason]
        if notice:
            await query.answer(notice, show_alert=True)
        else:
            await query.answer()

        view = await service.view(actor)
        if view is None:
            return
        # Fora do Refúgio, só o balcão com o aviso (a loja recusa qualquer compra ou venda).
        if not view.at_shop:
            screen = render_shop_root(
                view, notice or REJECTION_TEXT[ShopRejected.LOCATION_REQUIRED]
            )
        elif action in {"c", "bc"}:
            screen = render_shop_consumables(view, notice)
        elif action in {"e", "be"}:
            page = (
                _page(arg)
                if action == "e"
                else (int(arg) // SHOP_PAGE_SIZE if arg.isdecimal() else 0)
            )
            screen = render_shop_equipment(view, page, notice)
        elif action in {"s", "sc", "se"}:
            screen = render_shop_sell(view, _page(arg) if action == "s" else 0, notice)
        else:
            screen = render_shop_root(view, notice)
        await present(query.message, screen, images, edit=True)

    return router
