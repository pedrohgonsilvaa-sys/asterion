"""Telas da loja de Sila (Refúgio do Ocaso): comprar, vender e limites diários.

Só apresentação. Preços, limites e regras ficam em ``domain/npc_shop.py`` e
``application/npc_shop.py``. Callbacks: ``shop:root``, ``shop:c`` (consumíveis),
``shop:e:<página>`` (equipamento), ``shop:s:<página>`` (vender), ``shop:bc:<id>``,
``shop:be:<índice>``, ``shop:sc:<id>`` e ``shop:se:<uuid hex>``.
"""

from __future__ import annotations

from html import escape

from asterion.application.npc_shop import ShopRejected, ShopView
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import (
    back,
    blocks,
    button,
    column,
    home,
    keyboard,
    keycap,
    number,
    numeric_rows,
    page_bounds,
    page_nav,
)
from asterion.domain.npc_shop import (
    consumable_buyback_price,
    shop_consumables,
    shop_equipment,
)

SHOP_REGION = "tdo"
SHOP_PAGE_SIZE = 6
SILA_IMAGE = npc_key("sila renn")

CB_SHOP = "shop:root"
CB_SHOP_CONSUMABLES = "shop:c"
CB_SILA_BACK = "refuge:sila"

REJECTION_TEXT = {
    ShopRejected.NO_CHARACTER: "Personagem indisponível.",
    ShopRejected.LOCATION_REQUIRED: "Sila só atende no Refúgio do Ocaso.",
    ShopRejected.UNKNOWN_ITEM: "Esse item não está à venda.",
    ShopRejected.INVALID_QUANTITY: "Quantidade inválida.",
    ShopRejected.DAILY_LIMIT: "Limite diário atingido para este item. Volte depois das 06:00.",
    ShopRejected.NOT_ENOUGH_CROWNS: "Coroas insuficientes.",
    ShopRejected.INVENTORY_FULL: "Inventário cheio. Libere espaço antes de comprar.",
    ShopRejected.NOT_OWNED: "Você não tem mais esse item.",
    ShopRejected.EQUIPPED: "Desequipe o item antes de vendê-lo.",
    ShopRejected.NOT_BUYABLE: "Sila não compra esse item.",
}


def crowns_line(view: ShopView) -> str:
    return f"👑 <b>Coroas</b> · <code>{number(view.crowns)}</code>"


def _notice(notice: str | None) -> str | None:
    return f"⚠️ {escape(notice)}" if notice else None


def _shop_screen(text: str, *rows, back_to: str = CB_SHOP) -> Screen:
    return Screen(text, SILA_IMAGE, keyboard(*rows, back(back_to), home()), "HTML")


def render_shop_root(view: ShopView, notice: str | None = None) -> Screen:
    """Balcão de Sila: Coroas e as quatro entradas."""
    intro = (
        "Sila empurra uma balança de latão para o centro do balcão."
        if view.at_shop
        else "A bancada de Sila está fechada para quem não está no Refúgio."
    )
    text = blocks(
        "🧪 <b>Loja de Sila</b>",
        f"<i>{escape(intro)}</i>",
        crowns_line(view),
        _notice(notice) if notice else None,
    )
    rows = column(
        button("🧴 Comprar Consumíveis", CB_SHOP_CONSUMABLES),
        button("⚔️ Comprar Equipamento", "shop:e:0"),
        button("💰 Vender", "shop:s:0"),
    )
    return _shop_screen(text, *rows, back_to=CB_SILA_BACK)


def render_shop_consumables(view: ShopView, notice: str | None = None) -> Screen:
    entries = shop_consumables(SHOP_REGION)
    lines = []
    buttons = []
    for entry in entries:
        used = view.bought_today.get(entry.consumable_id, 0)
        left = max(0, entry.daily_limit - used)
        owned = view.owned_consumables.get(entry.consumable_id, 0)
        lines.append(
            f"• <b>{escape(entry.name)}</b> · {number(entry.price)} Coroas\n"
            f"  Hoje: {left}/{entry.daily_limit} restantes · Você tem: {owned}"
        )
        buttons.append(
            button(
                f"Comprar {entry.name} ({number(entry.price)})",
                f"shop:bc:{entry.consumable_id}",
            )
        )
    text = blocks(
        "🧴 <b>Consumíveis</b>", crowns_line(view), "\n".join(lines), _notice(notice)
    )
    return _shop_screen(text, *column(*buttons))


def render_shop_equipment(view: ShopView, page: int = 0, notice: str | None = None) -> Screen:
    entries = shop_equipment(SHOP_REGION)
    page, pages, start = page_bounds(len(entries), page, SHOP_PAGE_SIZE)
    chunk = entries[start : start + SHOP_PAGE_SIZE]
    lines = [
        f"{keycap(position)} <b>{escape(entry.display_name)}</b> · {escape(entry.slot)} · "
        f"{number(entry.price)} Coroas"
        for position, entry in enumerate(chunk, 1)
    ]
    buttons = [
        button(keycap(position), f"shop:be:{start + position - 1}")
        for position in range(1, len(chunk) + 1)
    ]
    text = blocks(
        f"⚔️ <b>Equipamento Comum</b> · página {page + 1}/{pages}",
        crowns_line(view),
        "\n".join(lines),
        _notice(notice),
    )
    nav = page_nav(page, pages, lambda n: f"shop:e:{n}")
    return _shop_screen(text, *numeric_rows(buttons), nav)


def render_shop_sell(view: ShopView, page: int = 0, notice: str | None = None) -> Screen:
    """Consumíveis (por pilha) e equipamentos não equipados, a 25% do preço de referência."""
    consumable_lines = []
    consumable_buttons = []
    for entry in shop_consumables(SHOP_REGION):
        owned = view.owned_consumables.get(entry.consumable_id, 0)
        unit = consumable_buyback_price(entry.consumable_id)
        if owned <= 0 or unit is None:
            continue
        consumable_lines.append(
            f"• <b>{escape(entry.name)}</b> × {owned} · {number(unit)} Coroas cada"
        )
        consumable_buttons.append(
            button(f"Vender 1 {entry.name} (+{number(unit)})", f"shop:sc:{entry.consumable_id}")
        )
    items = view.sellable_equipment
    page, pages, start = page_bounds(len(items), page, SHOP_PAGE_SIZE)
    chunk = items[start : start + SHOP_PAGE_SIZE]
    equipment_lines = [
        f"{keycap(position)} <b>{escape(item.name)}</b> · {escape(item.rarity)} · "
        f"nível {item.level} · {number(item.price)} Coroas"
        for position, item in enumerate(chunk, 1)
    ]
    sell_buttons = [
        button(keycap(position), f"shop:se:{item.item_id.hex}")
        for position, item in enumerate(chunk, 1)
    ]
    empty = None if consumable_lines or equipment_lines else "Você não tem nada que Sila compre."
    text = blocks(
        f"💰 <b>Vender</b> · página {page + 1}/{pages}",
        crowns_line(view),
        "\n".join(consumable_lines) or None,
        "\n".join(equipment_lines) or None,
        empty,
        _notice(notice),
    )
    nav = page_nav(page, pages, lambda n: f"shop:s:{n}")
    return _shop_screen(text, *column(*consumable_buttons), *numeric_rows(sell_buttons), nav)
