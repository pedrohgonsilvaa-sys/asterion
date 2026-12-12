"""Rotas do Telegram para a loja de Sila (Refúgio do Ocaso)."""

from __future__ import annotations

from uuid import UUID

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.npc_shop import NpcShopService, ShopOutcome, ShopRejected, ShopView
from asterion.bot.creation_handlers import present
from asterion.bot.npc_shop_ui import (
    REJECTION_TEXT,
    SHOP_PAGE_SIZE,
    SHOP_REGION,
    render_shop_buy_quantity,
    render_shop_consumables,
    render_shop_equipment,
    render_shop_equipment_detail,
    render_shop_root,
    render_shop_sell,
    render_shop_sell_quantity,
)
from asterion.domain.npc_shop import shop_consumables, shop_equipment

# Ações que mudam Coroas ou itens: fora do Refúgio mostram popup.
MUTATING = {"bb", "bx", "sv", "sc", "se"}


def _page(token: str) -> int:
    return int(token) if token.isdecimal() else 0


def _quantity(token: str) -> int:
    return int(token) if token.isdecimal() else 1


def _consumable_name(consumable_id: str) -> str:
    for entry in shop_consumables(SHOP_REGION):
        if entry.consumable_id == consumable_id:
            return entry.name
    return "este item"


def _equipment_index(token: str) -> int | None:
    entries = shop_equipment(SHOP_REGION)
    return int(token) if token.isdecimal() and int(token) < len(entries) else None


def npc_shop_router(service: NpcShopService, images: dict[str, str]) -> Router:
    router = Router(name="npc_shop")
    router.callback_query.filter(F.message.chat.type == "private")

    @router.callback_query(F.data.startswith("shop:"))
    async def shop(query: CallbackQuery):
        if not isinstance(query.message, Message) or query.data is None:
            await query.answer()
            return
        actor = query.from_user.id
        parts = query.data.split(":")
        action = parts[1] if len(parts) > 1 else "root"
        arg = parts[2] if len(parts) > 2 else ""
        qty = _quantity(parts[3]) if len(parts) > 3 else 1

        view = await service.view(actor)
        if view is None:
            await query.answer()
            return

        # Fora do Refúgio, só o balcão com o aviso (a loja recusa qualquer compra ou venda).
        if not view.at_shop:
            notice = REJECTION_TEXT[ShopRejected.LOCATION_REQUIRED]
            if action in MUTATING:
                await query.answer(notice, show_alert=True)
            else:
                await query.answer()
            await present(query.message, render_shop_root(view, notice), images, edit=True)
            return

        # Telas só de consulta: quantidade, detalhe e venda de mais de 1 unidade.
        if action in {"bc", "bq", "be", "sq"} or (
            action == "sc" and view.owned_consumables.get(arg, 0) > 1
        ):
            await query.answer()
            screen = _browse_screen(view, action, arg, qty)
            await present(query.message, screen, images, edit=True)
            return

        target, page, notice = await _act(service, query, view, action, arg, qty)
        if target is None:
            # Coroas insuficientes: só o popup, sem mensagem editada embaixo.
            return
        view = await service.view(actor) or view
        if target == "consumables":
            screen = render_shop_consumables(view, notice)
        elif target == "equipment":
            screen = render_shop_equipment(view, page, notice)
        elif target == "sell":
            screen = render_shop_sell(view, page, notice)
        else:
            screen = render_shop_root(view, notice)
        await present(query.message, screen, images, edit=True)

    return router


def _browse_screen(view: ShopView, action: str, arg: str, qty: int):
    if action == "bc":
        return render_shop_buy_quantity(view, arg, 1)
    if action == "bq":
        return render_shop_buy_quantity(view, arg, qty)
    if action == "be":
        index = _equipment_index(arg)
        if index is None:
            return render_shop_equipment(view, 0)
        return render_shop_equipment_detail(view, index)
    if action == "sq":
        return render_shop_sell_quantity(view, arg, qty)
    # "sc" com mais de 1 unidade abre a quantidade de venda (molde §8).
    return render_shop_sell_quantity(view, arg, 1)


async def _act(
    service: NpcShopService,
    query: CallbackQuery,
    view: ShopView,
    action: str,
    arg: str,
    qty: int,
):
    """Executa compra ou venda. Devolve (destino, página, aviso); destino None = só popup."""
    actor = query.from_user.id
    outcome: ShopOutcome | None = None
    name = ""
    target = "root"
    page = _page(arg) if action in {"e", "s"} else 0

    if action == "bb":
        name = _consumable_name(arg)
        outcome = await service.buy_consumable(actor, arg, qty)
        target = "consumables"
    elif action == "bx":
        index = _equipment_index(arg)
        target = "equipment"
        if index is not None:
            entry = shop_equipment(SHOP_REGION)[index]
            name = entry.display_name
            outcome = await service.buy_equipment(actor, entry.template_id)
            page = index // SHOP_PAGE_SIZE
    elif action == "sv":
        outcome = await service.sell_consumable(actor, arg, qty)
        target = "sell"
    elif action == "sc":
        outcome = await service.sell_consumable(actor, arg, 1)
        target = "sell"
    elif action == "se":
        try:
            outcome = await service.sell_equipment(actor, UUID(hex=arg))
        except ValueError:
            outcome = None
        target = "sell"
    elif action == "e":
        target = "equipment"
    elif action == "s":
        target = "sell"
    elif action == "c":
        target = "consumables"

    if (
        outcome is not None
        and not outcome.ok
        and outcome.reason in {ShopRejected.SOLD_OUT, ShopRejected.INSUFFICIENT_STOCK}
        and action == "bb"
    ):
        popup = (
            f"{name} está esgotado."
            if outcome.reason is ShopRejected.SOLD_OUT
            else f"Estoque insuficiente de {name} para essa quantidade."
        )
        await query.answer(popup, show_alert=True)
        return None, 0, None

    notice = None
    if outcome is not None and not outcome.ok and outcome.reason is not None:
        if outcome.reason is ShopRejected.NOT_ENOUGH_CROWNS and action in {"bb", "bx"}:
            await query.answer(
                f"Você não tem Coroas suficientes para comprar {name}.", show_alert=True
            )
            return None, 0, None
        notice = REJECTION_TEXT[outcome.reason]
        await query.answer(notice, show_alert=True)
    else:
        await query.answer()
    return target, page, notice
