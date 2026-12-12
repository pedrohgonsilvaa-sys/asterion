"""Telas da loja de Sila (Refúgio do Ocaso): compra, venda e quantidades.

Só apresentação. Preços e regras ficam em ``domain/npc_shop.py`` e
``application/npc_shop.py``. Molde final da loja (texto, emojis e ordem fixados pelo autor).

Callbacks: ``shop:root``, ``shop:c`` (consumíveis), ``shop:bc:<id>`` (quantidade de compra),
``shop:bq:<id>:<qtd>`` (ajusta quantidade), ``shop:bb:<id>:<qtd>`` (compra), ``shop:e:<página>``
(equipamento), ``shop:be:<índice>`` (detalhe), ``shop:bx:<índice>`` (compra do equipamento),
``shop:s:<página>`` (vender), ``shop:sc:<id>`` (vende 1 ou abre quantidade),
``shop:sq:<id>:<qtd>`` (ajusta quantidade), ``shop:sv:<id>:<qtd>`` (venda) e
``shop:se:<uuid hex>`` (venda de equipamento).
"""

from __future__ import annotations

from datetime import UTC, datetime
from html import escape

from asterion.application.npc_shop import (
    STACK_LIMIT,
    ShopRejected,
    ShopView,
    shop_equipment_payload,
)
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.equipment_ui import SLOT_LABELS
from asterion.bot.item_lines import contribution_from_payload, rarity_emoji, stat_parts
from asterion.bot.npc_shop_texts import SHOP_FLAVOR
from asterion.bot.ui_format import (
    back,
    button,
    column,
    home,
    keyboard,
    number,
    page_bounds,
    page_nav,
    roman,
)
from asterion.domain.chronicle import daily_cycle
from asterion.domain.consumables import ConsumableFamily
from asterion.domain.equipment import parse_equipment_slot
from asterion.domain.equipment_modifications import equipment_grade
from asterion.domain.npc_shop import (
    ShopConsumable,
    consumable_buyback_price,
    shop_consumables,
    shop_equipment,
)
from asterion.domain.weapon_metadata import weapon_definition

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
    ShopRejected.SOLD_OUT: "Esgotado. Sila repõe o estoque com o tempo.",
    ShopRejected.INSUFFICIENT_STOCK: "Estoque insuficiente para essa quantidade.",
    ShopRejected.NOT_ENOUGH_CROWNS: "Coroas insuficientes.",
    ShopRejected.INVENTORY_FULL: "Inventário cheio. Libere espaço antes de comprar.",
    ShopRejected.NOT_OWNED: "Você não tem mais esse item.",
    ShopRejected.EQUIPPED: "Desequipe o item antes de vendê-lo.",
    ShopRejected.NOT_BUYABLE: "Sila não compra esse item.",
}

# Textos do molde (copiados sem alteração).
SHOP_INTRO = "Sila empurra uma balança de latão para o centro do balcão. Não tira os olhos de você."
SHOP_CLOSED = "A bancada de Sila está fechada para quem não está no Refúgio."
SHOP_TAGLINE = "Aqui tudo tem preço, viajante. Até a sua pressa."
EQUIPMENT_INTRO = (
    "As prateleiras rangem sob o peso de aço e madeira. Sila separou o que sobrou da última "
    "caravana. Nada ali parece ter chegado ao balcão por acaso."
)
SELL_INTRO = (
    "Sila puxa um pequeno pano sobre o balcão e abre espaço para os itens que você trouxe. Ela "
    "examina cada frasco com atenção, conferindo o conteúdo, o estado do recipiente e o que "
    "ainda pode ser aproveitado antes de separar algumas moedas."
)
SELL_LINE = (
    "Coloque tudo aqui. Eu avalio o que ainda presta e pago pelo que tiver valor. Não espere "
    "que eu pague pelo que já perdeu a utilidade."
)
HEALING_BUY_FLAVOR = (
    "Sila ergue o frasco contra a luz, observando o líquido avermelhado antes de colocá-lo "
    "novamente sobre o balcão. Então empurra a garrafa alguns centímetros na sua direção."
)
HEALING_BUY_LINE = (
    "Uma pode fechar um corte. Algumas podem manter você de pé até o fim da estrada. "
    "Quantas vai levar?"
)
HEALING_SELL_FLAVOR = (
    "Sila reúne as poções diante de você, confere a quantidade e separa as moedas sobre o "
    "balcão antes de lhe fazer a pergunta."
)
HEALING_SELL_LINE = "Quantas vai vender?"

CONSUMABLE_EMOJI = {
    ConsumableFamily.HEALING: "❤️‍🩹",
    ConsumableFamily.ANTIDOTE: "🧪",
    ConsumableFamily.PURIFICATION: "🧪",
}

SHOP_CONSUMABLES_TEXT = (
    "Frascos, preparados e antídotos para manter você de pé quando a estrada cobrar o seu preço."
)
SHOP_EQUIPMENT_TEXT = (
    "Equipamentos recuperados de caravanas e postos antigos. Sila separa cada peça pelo que "
    "ainda consegue entregar em combate."
)
SHOP_SELL_TEXT = (
    "Venda o que não precisa mais. Sila paga pelas peças e consumíveis que ainda têm utilidade, "
    "mas não compra equipamentos que estejam equipados."
)


def _lines(*parts: str | None) -> str:
    """Linhas seguidas, usadas dentro de um mesmo bloco."""
    return "\n".join(part for part in parts if part)


def _blocks(*parts: str | None) -> str:
    """Blocos separados por uma linha em branco."""
    return "\n\n".join(part for part in parts if part)


def crowns_line(view: ShopView) -> str:
    return f"🪙 <b>Coroas</b> · <code>{number(view.crowns)}</code>"


def backpack_line(view: ShopView) -> str:
    return (
        f"🎒 <b>Mochila</b> · <code>{number(view.inventory_used)}/"
        f"{number(view.inventory_capacity)}</code>"
    )


def _notice(notice: str | None) -> str | None:
    return f"⚠️ {escape(notice)}" if notice else None


def _page_line(page: int, pages: int) -> str:
    return f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>"


def _shop_screen(text: str, *rows, back_to: str = CB_SHOP) -> Screen:
    return Screen(text, SILA_IMAGE, keyboard(*rows, back(back_to), home()), "HTML")


def _emoji(family: ConsumableFamily) -> str:
    return CONSUMABLE_EMOJI.get(family, "🧪")


def _consumable(consumable_id: str) -> ShopConsumable | None:
    return next(
        (entry for entry in shop_consumables(SHOP_REGION) if entry.consumable_id == consumable_id),
        None,
    )


def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def _slot_label(slot: str) -> str:
    try:
        return SLOT_LABELS.get(parse_equipment_slot(slot), slot)
    except ValueError:
        return slot


def render_shop_root(view: ShopView, notice: str | None = None) -> Screen:
    """Balcão de Sila: título, Coroas e as três entradas."""
    if view.at_shop:
        intro = f"<i>{escape(SHOP_INTRO)}</i>"
        tagline = f"— <i>{escape(SHOP_TAGLINE)}</i>"
    else:
        intro = f"<i>{escape(SHOP_CLOSED)}</i>"
        tagline = None
    text = _lines(
        "🧪 <b>Loja</b>",
        intro,
        tagline,
        crowns_line(view),
        backpack_line(view),
        _notice(notice),
    )
    rows = column(
        button("🧴 Consumíveis", CB_SHOP_CONSUMABLES),
        button("⚔️ Equipamentos", "shop:e:0"),
        button("🧾 Vender", "shop:s:0"),
    )
    return _shop_screen(text, *rows, back_to=CB_SILA_BACK)


def render_shop_consumables(view: ShopView, notice: str | None = None) -> Screen:
    entries = shop_consumables(SHOP_REGION)
    lines = []
    buttons = []
    for entry in entries:
        emoji = _emoji(entry.family)
        in_stock = view.stock.get(entry.consumable_id, 0)
        lines.append(
            _lines(
                f"{emoji} <b>{escape(entry.name)}</b> · <code>×{in_stock}</code>",
                f"🪙 <b>Valor</b> · <code>{number(entry.price)} Coroas (un.)</code>",
            )
        )
        buttons.append(button(f"{emoji} {entry.name}", f"shop:bc:{entry.consumable_id}"))
    pages = page_bounds(len(entries), 0, SHOP_PAGE_SIZE)[1]
    text = _blocks(
        "🧴 <b>Consumíveis</b>",
        f"<i>{escape(SHOP_CONSUMABLES_TEXT)}</i>",
        _lines(crowns_line(view), _page_line(0, pages)),
        "\n\n".join(lines),
        _notice(notice),
    )
    return _shop_screen(text, *column(*buttons))


def render_shop_buy_quantity(
    view: ShopView, consumable_id: str, quantity: int = 1, notice: str | None = None
) -> Screen:
    """Quantidade de compra de um consumível (molde §4)."""
    entry = _consumable(consumable_id)
    if entry is None:
        return render_shop_consumables(view, notice)
    quantity = _clamp(quantity, 1, STACK_LIMIT)
    healing = entry.family is ConsumableFamily.HEALING
    flavor = HEALING_BUY_FLAVOR if healing else SHOP_FLAVOR.get(entry.name)
    text = _lines(
        f"{_emoji(entry.family)} <b>{escape(entry.name)}</b>",
        f"<i>{escape(flavor)}</i>" if flavor else None,
        f"— {escape(HEALING_BUY_LINE)}" if healing else None,
        f"📦 <b>Quantidade</b> · <code>{quantity}</code>",
        f"🏷️ <b>Preço</b> · <code>{number(entry.price)} Coroas (un.)</code>",
        f"🪙 <b>Total</b> · <code>{number(entry.price * quantity)} Coroas</code>",
        f"💼 <b>Possui</b> · <code>{number(view.crowns)} Coroas</code>",
        _notice(notice),
    )
    cid = consumable_id
    minus = button("➖", f"shop:bq:{cid}:{max(1, quantity - 1)}")
    plus = button("➕", f"shop:bq:{cid}:{min(STACK_LIMIT, quantity + 1)}")
    buy = button("✅ Comprar", f"shop:bb:{cid}:{quantity}")
    return _shop_screen(text, [minus, plus], [buy], back_to=CB_SHOP_CONSUMABLES)


def render_shop_equipment(view: ShopView, page: int = 0, notice: str | None = None) -> Screen:
    entries = shop_equipment(SHOP_REGION)
    page, pages, start = page_bounds(len(entries), page, SHOP_PAGE_SIZE)
    chunk = entries[start : start + SHOP_PAGE_SIZE]
    rarity = rarity_emoji("Comum")
    lines = []
    buttons = []
    for offset, entry in enumerate(chunk):
        lines.append(
            _lines(
                f"{rarity} <b>{escape(entry.display_name)}</b>",
                f"🪙 <b>Valor</b> · <code>{number(entry.price)} Coroas</code>",
            )
        )
        buttons.append(
            button(entry.display_name, f"shop:be:{start + offset}")
        )
    text = _blocks(
        "⚔️ <b>Equipamentos</b>",
        f"<i>{escape(SHOP_EQUIPMENT_TEXT)}</i>",
        _lines(crowns_line(view), _page_line(page, pages)),
        "\n\n".join(lines),
        _notice(notice),
    )
    nav = page_nav(page, pages, lambda n: f"shop:e:{n}")
    return _shop_screen(text, *column(*buttons), nav)


def render_shop_equipment_detail(
    view: ShopView, index: int, notice: str | None = None
) -> Screen:
    """Detalhe de um equipamento à venda, com Comprar (molde §6)."""
    entries = shop_equipment(SHOP_REGION)
    entry = entries[index]
    day = view.equipment_day or daily_cycle(datetime.now(UTC))
    payload = shop_equipment_payload(entry, SHOP_REGION, day)
    contribution = contribution_from_payload(
        item_id=entry.template_id,
        slot=payload["slot"],
        item_level=payload["item_level"],
        rarity=payload["rarity"],
        payload=payload,
    )
    stats = (
        [
            f"{icon} <b>{escape(label)}</b> · "
            f"<code>{escape(value.lstrip('+'))}</code>"
            for icon, label, value in stat_parts(contribution)
        ]
        if contribution is not None
        else []
    )
    rarity = rarity_emoji("Comum")
    flavor = SHOP_FLAVOR.get(entry.display_name)
    weapon = weapon_definition(entry.weapon_type_id)
    kind = weapon.form_label if weapon is not None else _slot_label(entry.slot)
    text = _lines(
        f"<b>{rarity} {escape(entry.display_name)}</b>",
        f"<i>{escape(flavor)}</i>" if flavor else None,
        *stats,
        f"🧩 <b>Tipo</b> · <code>{escape(kind)}</code>",
        f"✨ <b>Grau</b> · <code>{roman(equipment_grade(payload['item_level']))}</code>",
        f"{rarity} <b>Raridade</b> · <code>Comum</code>",
        f"🪙 <b>Preço</b> · <code>{number(entry.price)} Coroas</code>",
        f"💼 <b>Possui</b> · <code>{number(view.crowns)} Coroas</code>",
        _notice(notice),
    )
    buy = button("✅ Comprar", f"shop:bx:{index}")
    return _shop_screen(text, *column(buy), back_to=f"shop:e:{index // SHOP_PAGE_SIZE}")


def render_shop_sell(view: ShopView, page: int = 0, notice: str | None = None) -> Screen:
    """Consumíveis e equipamentos não equipados que Sila aceita comprar."""
    consumable_lines = []
    consumable_buttons = []
    for entry in shop_consumables(SHOP_REGION):
        owned = view.owned_consumables.get(entry.consumable_id, 0)
        unit = consumable_buyback_price(entry.consumable_id)
        if owned <= 0 or unit is None:
            continue
        emoji = _emoji(entry.family)
        consumable_lines.append(
            _lines(
                f"{emoji} <b>{escape(entry.name)}</b> · <code>×{owned}</code>",
                f"🪙 <b>Valor</b> · <code>{number(unit)} Coroas (un.)</code>",
            )
        )
        consumable_buttons.append(
            button(f"{emoji} {entry.name}", f"shop:sc:{entry.consumable_id}")
        )
    items = view.sellable_equipment
    page, pages, start = page_bounds(len(items), page, SHOP_PAGE_SIZE)
    chunk = items[start : start + SHOP_PAGE_SIZE]
    equipment_lines = []
    equipment_buttons = []
    for item in chunk:
        rarity = rarity_emoji(item.rarity)
        equipment_lines.append(
            _lines(
                f"{rarity} <b>{escape(item.name)}</b>",
                f"🪙 <b>Valor</b> · <code>{number(item.price)} Coroas</code>",
            )
        )
        equipment_buttons.append(button(item.name, f"shop:se:{item.item_id.hex}"))
    empty = None if consumable_lines or equipment_lines else "Você não tem nada que Sila compre."
    text = _blocks(
        "💰 <b>Vender</b>",
        f"<i>{escape(SHOP_SELL_TEXT)}</i>",
        _lines(crowns_line(view), _page_line(page, pages)),
        "\n\n".join([*consumable_lines, *equipment_lines]) or empty,
        _notice(notice),
    )
    nav = page_nav(page, pages, lambda n: f"shop:s:{n}")
    return _shop_screen(text, *column(*consumable_buttons, *equipment_buttons), nav)


def render_shop_sell_quantity(
    view: ShopView, consumable_id: str, quantity: int = 1, notice: str | None = None
) -> Screen:
    """Quantidade de venda de um consumível, só quando há mais de 1 unidade (molde §8)."""
    entry = _consumable(consumable_id)
    unit = consumable_buyback_price(consumable_id)
    owned = view.owned_consumables.get(consumable_id, 0)
    if entry is None or unit is None or owned <= 0:
        return render_shop_sell(view, 0, notice)
    quantity = _clamp(quantity, 1, owned)
    healing = entry.family is ConsumableFamily.HEALING
    text = _lines(
        f"{_emoji(entry.family)} <b>{escape(entry.name)}</b>",
        f"<i>{escape(HEALING_SELL_FLAVOR)}</i>" if healing else None,
        f"— {escape(HEALING_SELL_LINE)}" if healing else None,
        f"📦 <b>Quantidade</b> · <code>{quantity}</code>",
        f"🏷️ <b>Preço</b> · <code>{number(unit)} Coroas (un.)</code>",
        f"🪙 <b>Total</b> · <code>{number(unit * quantity)} Coroas</code>",
        f"💼 <b>Possui</b> · <code>{number(view.crowns)} Coroas</code>",
        _notice(notice),
    )
    cid = consumable_id
    minus = button("➖", f"shop:sq:{cid}:{max(1, quantity - 1)}")
    plus = button("➕", f"shop:sq:{cid}:{min(owned, quantity + 1)}")
    sell = button("✅ Vender", f"shop:sv:{cid}:{quantity}")
    return _shop_screen(text, [minus, plus], [sell], back_to="shop:s:0")
