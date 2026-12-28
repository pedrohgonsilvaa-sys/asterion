"""Telas das lojas da Guilda (Insígnias) e da Arena (Marcas).

Callbacks: ``cshop:<g|a>`` (raiz), ``cshop:<g|a>:l:<categoria>:<página>`` (lista),
``cshop:<g|a>:i:<índice>`` (detalhe) e ``cshop:<g|a>:b:<índice>:<revisão>`` (compra).
"""

from __future__ import annotations

from html import escape

from asterion.application.conquest_shop import ConquestShopView
from asterion.bot.creation_ui import Screen
from asterion.bot.item_lines import consumable_level, level_line
from asterion.bot.ui_format import (
    back_home,
    blocks,
    button,
    field,
    keyboard,
    narrative,
    number,
    page_bounds,
    page_nav,
    pairs,
    roman,
)
from asterion.domain.armor_proficiency import ARMOR_CLASS_LABELS
from asterion.domain.conquest_shop import ARENA, CATEGORIES, GUILD, Offer
from asterion.domain.equipment_modifications import equipment_grade
from asterion.domain.item_descriptions import (
    consumable_text,
    equipment_description,
)
from asterion.domain.item_names import consumable_emoji
from asterion.domain.regional_equipment import content_template
from asterion.domain.weapon_metadata import weapon_definition

PAGE_SIZE = 8
SHOP_BY_TOKEN = {"g": GUILD, "a": ARENA}
TOKEN = {shop: token for token, shop in SHOP_BY_TOKEN.items()}
TITLE = {GUILD: "🏪 <b>Loja da Guilda</b>", ARENA: "🏪 <b>Loja da Arena</b>"}
INTRO = {
    GUILD: (
        "O quarteleiro abre o livro no seu nome. Cada doação às Obras e cada Batalha está "
        "anotada ali."
    ),
    ARENA: (
        "O guarda da Vigília conta as marcas riscadas no escudo. Quem entra na areia sai com "
        "alguma, vencendo ou não."
    ),
}
CURRENCY = {GUILD: ("🎖️", "Insígnias", "Insígnia"), ARENA: ("🏅", "Marcas", "Marca")}
IMAGE = {GUILD: "menu.guilda", ARENA: "menu.arena_vigilia"}
EXIT = {GUILD: "guild:root", ARENA: "pvp:vig"}
CATEGORY_LABEL = {
    "armas": "⚔️ Armas",
    "armaduras": "🛡️ Armaduras",
    "joias": "💍 Joias",
    "consumiveis": "🧪 Consumíveis",
}
ERRORS = {
    "closed": "A loja está fechada.",
    "no_character": "Crie um personagem primeiro.",
    "no_guild": "Só membros de uma Guilda compram aqui.",
    "unknown_item": "Este item não está mais à venda.",
    "stale": "O seu saldo mudou. Confira a tela e toque de novo.",
    "not_enough": "Saldo insuficiente.",
    "weekly_limit": "Você já comprou o limite de equipamentos desta semana.",
    "inventory_full": "Inventário cheio.",
}


def coin(shop: str, value: int) -> str:
    _emoji, many, one = CURRENCY[shop]
    return f"{number(value)} {one if value == 1 else many}"


def _balance(view: ConquestShopView) -> str:
    emoji, many, _one = CURRENCY[view.shop]
    return field(emoji, many, number(view.balance))


def _screen(view: ConquestShopView, text: str, rows, back_to: str) -> Screen:
    return Screen(text, IMAGE[view.shop], keyboard(*rows, *back_home(back_to)), "HTML")


def _of_category(view: ConquestShopView, category: str) -> list[tuple[int, Offer]]:
    return [(i, offer) for i, offer in enumerate(view.offers) if offer.category == category]


def _emoji(offer: Offer) -> str:
    return consumable_emoji(offer.name) if offer.kind == "consumable" else "🟣"


def render_root(view: ConquestShopView) -> Screen:
    token = TOKEN[view.shop]
    rows = pairs(
        [
            button(CATEGORY_LABEL[category], f"cshop:{token}:l:{index}:0")
            for index, category in enumerate(CATEGORIES)
            if _of_category(view, category)
        ]
    )
    text = blocks(
        TITLE[view.shop],
        narrative(INTRO[view.shop]),
        "\n".join(
            (
                _balance(view),
                field("📦", "Equipamentos nesta semana", f"{view.equipment_left} restantes"),
            )
        ),
    )
    return _screen(view, text, rows, EXIT[view.shop])


def _offer_level(view: ConquestShopView, offer: Offer) -> str:
    """Equipamento nasce no Nível do comprador; o frasco tem o Nível da Região dele."""
    required = consumable_level(offer.key) if offer.kind == "consumable" else view.level
    return level_line(required, view.level) or ""


def render_list(view: ConquestShopView, category_index: int, page: int) -> Screen:
    token = TOKEN[view.shop]
    category = CATEGORIES[category_index]
    entries = _of_category(view, category)
    page, pages, start = page_bounds(len(entries), page, PAGE_SIZE)
    visible = entries[start : start + PAGE_SIZE]
    listing = "\n".join(
        f"{_emoji(offer)} <b>{escape(offer.name)}</b> · <code>{coin(view.shop, offer.price)}</code>"
        f"\n{_offer_level(view, offer)}"
        for _, offer in visible
    )
    rows = pairs(
        [button(f"{_emoji(o)} {o.name}", f"cshop:{token}:i:{index}") for index, o in visible]
    )
    nav = page_nav(page, pages, lambda target: f"cshop:{token}:l:{category_index}:{target}")
    if nav:
        rows.append(nav)
    text = blocks(
        TITLE[view.shop], f"<b>{CATEGORY_LABEL[category]}</b>", _balance(view), listing or None
    )
    return _screen(view, text, rows, f"cshop:{token}")


def _kind(offer: Offer) -> str:
    if offer.kind == "consumable":
        return "Consumível"
    template = content_template(offer.key)
    if weapon := weapon_definition(getattr(template, "weapon_type_id", None)):
        return weapon.item_name
    if armor_class := getattr(template, "armor_class", None):
        label = ARMOR_CLASS_LABELS[armor_class]
        return label if armor_class == "veste" else f"Armadura {label}"
    return offer.slot


def render_detail(view: ConquestShopView, index: int, notice: str | None = None) -> Screen:
    token = TOKEN[view.shop]
    offer = view.offers[index]
    emoji, _many, _one = CURRENCY[view.shop]
    lines = [field("🏷️", "Tipo", _kind(offer))]
    if offer.kind == "equipment":
        description = equipment_description(offer.name, offer.key)
        lines += [
            field("📈", "Nível", str(view.level)),
            field("✨", "Grau", roman(equipment_grade(view.level))),
            field("🟣", "Raridade", "Épico"),
            field("🔒", "Vínculo", "Vinculado"),
        ]
    else:
        description = consumable_text(offer.key)
        lines.append(level_line(consumable_level(offer.key), view.level) or "")
    text = blocks(
        notice,
        f"{_emoji(offer)} <b>{escape(offer.name)}</b>",
        narrative(description) if description else None,
        "\n".join(lines),
        "\n".join((field(emoji, "Preço", coin(view.shop, offer.price)), _balance(view))),
    )
    category = CATEGORIES.index(offer.category)
    position = [i for i, _ in _of_category(view, offer.category)].index(index)
    rows = [[button("✅ Comprar", f"cshop:{token}:b:{index}:{view.revision}")]]
    return _screen(view, text, rows, f"cshop:{token}:l:{category}:{position // PAGE_SIZE}")
