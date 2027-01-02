"""Telas das Encomendas (textos aprovados pelo autor em 2027-01-01)."""

from __future__ import annotations

from collections.abc import Sequence
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.craft_orders import Candidate, CraftDraft, OrderView
from asterion.bot.craft_service_ui import days_left, recipe_emoji, recipe_type
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.item_lines import rarity_emoji
from asterion.bot.ui_format import (
    back_home,
    column,
    field,
    narrative,
    page_bounds,
    page_nav,
    roman,
)
from asterion.domain.craft_orders import CATALOG, ORDER_SLOTS, CatalogItem, catalog_filter
from asterion.domain.item_names import consumable_emoji, material_emoji
from asterion.domain.professions import (
    PROFESSION_BY_ID,
    PROFESSION_IDS,
    RECIPE_DEFINITIONS,
    RecipeDefinition,
)
from asterion.domain.region_passage import REGION_NAMES

MARKET_IMAGE = "menu.mercado"
CRAFT_IMAGE = "menu.oficios"
PAGE_SIZE = 8

HUB_TEXT = (
    "Nem todo aventureiro espera a sorte trazer o que precisa. Publique o seu pedido, deixe o "
    "pagamento guardado e espere quem atenda. Ou veja o que os outros procuram e ganhe com o "
    "seu Ofício ou com a sua bolsa."
)
PROFESSION_TEXT = (
    "Cada ofício guarda os seus segredos, e só as mãos certas dão forma ao que você imagina. "
    "Escolha o Ofício do artesão que vai atender o seu pedido: em seguida você verá o que ele "
    "sabe fabricar e quais materiais precisa entregar."
)
RECIPE_TEXT = (
    "Escolha o que quer encomendar. Você precisa ter os materiais na bolsa para publicar."
)
PAYMENT_TEXT = (
    "Envie no chat quantas Coroas vai pagar ao artesão, usando apenas números. A taxa da "
    "Receita é paga à parte."
)
PUBLISH_CRAFT_TEXT = (
    "O pagamento, a taxa e os materiais ficam guardados até a entrega. Se ninguém atender em "
    "7 dias, tudo volta para você."
)
PUBLISH_ITEM_TEXT = (
    "O pagamento fica guardado até a entrega. Se ninguém atender em 7 dias, ele volta para você."
)
ITEM_TEXT = (
    "O que falta na sua bolsa pode estar sobrando na de outro aventureiro. Escolha o item do "
    "pedido."
)
QUANTITY_TEXT = "Envie no chat quantas unidades quer, usando apenas números."
ITEM_PAYMENT_TEXT = (
    "Envie no chat quantas Coroas vai pagar pelo pedido inteiro, usando apenas números."
)
CRAFT_JOBS_TEXT = (
    "Estes aventureiros já deixaram tudo separado. Só aparecem os pedidos que o seu Ofício e o "
    "seu nível permitem atender."
)
ITEM_JOBS_TEXT = (
    "Estes aventureiros já deixaram o pagamento guardado. Só aparecem os pedidos que a sua bolsa "
    "consegue atender."
)
FULFIL_CRAFT_TEXT = (
    "Os materiais já estão guardados. Ao confirmar, você fabrica na hora, o item vai para o "
    "cliente e o pagamento vem para você."
)
FULFIL_ITEM_TEXT = (
    "Ao confirmar, o item sai da sua bolsa, vai para o cliente e o pagamento vem para você."
)
CANCELLED = "✅ Encomenda cancelada com sucesso."

ERRORS = {
    "character_missing": "Crie um personagem antes de abrir o Mercado.",
    "market_locked": "O Mercado abre quando o Prólogo terminar.",
    "foreground_locked": "Termine a atividade em andamento antes.",
    "unavailable": "Esta Encomenda não está mais disponível.",
    "slots": f"Você já tem {ORDER_SLOTS} Encomendas abertas.",
    "crowns": "Você não tem Coroas suficientes.",
    "materials": "Você não tem os materiais desta Receita.",
    "location": "Publique num local seguro de Criação.",
    "level": "Seu nível não atende o Grau desta Receita.",
    "payment": "O pagamento precisa ser de pelo menos 1 Coroa.",
    "quantity": "A quantidade precisa ser de 1 a 999.",
    "own": "Você não pode atender a própria Encomenda.",
    "artisan": "O seu Ofício não atende este pedido agora.",
    "item": "Você não tem este item livre na bolsa.",
    "wallet": "A sua carteira não pode receber este valor agora.",
}

# Filtro, botão e rótulo, na ordem do Inventário.
CATEGORIES = (
    ("a", "📋 Todos", "Todos"),
    ("e", "🛡️ Equipamentos", "Equipamentos"),
    ("c", "🧪 Consumíveis", "Consumíveis"),
    ("m", "🧱 Materiais", "Materiais"),
    ("r", "🔷 Runas", "Runas"),
    ("n", "✨ Encantamentos", "Encantamentos"),
)


def error_text(code: str) -> str:
    return ERRORS.get(code, "Não foi possível concluir esta ação.")


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _screen(parts: Sequence[str | None], rows, image: str = MARKET_IMAGE) -> Screen:
    return Screen(
        "\n\n".join(part for part in parts if part),
        image,
        InlineKeyboardMarkup(inline_keyboard=[list(row) for row in rows if row]),
        "HTML",
    )


def _title(emoji: str, text: str) -> str:
    return f"{emoji} <b>{escape(text)}</b>"


def _named(emoji: str, name: str, value: str) -> str:
    return f"{emoji} <b>{escape(name)}</b> · <code>{escape(value)}</code>"


def _crowns(value: int) -> str:
    text = f"{value:,}".replace(",", ".")
    return f"{text} Coroa" if value == 1 else f"{text} Coroas"


def _region(number: int) -> str | None:
    return tuple(REGION_NAMES.values())[number - 1] if number else None


def item_emoji(item: CatalogItem) -> str:
    if item.kind == "material":
        return material_emoji(item.title)
    if item.kind == "consumable":
        return consumable_emoji(item.title)
    return rarity_emoji(item.rarity)


def order_emoji(order: OrderView) -> str:
    if order.item is not None:
        return item_emoji(order.item)
    return recipe_emoji(order.recipe, order.title)


def _recipe_lines(recipe: RecipeDefinition) -> list[str]:
    profession = PROFESSION_BY_ID[recipe.profession_id]
    return [
        _title(recipe_emoji(recipe), recipe.output_name or recipe.name),
        field("📜", "Ofício", profession.name),
        field("✨", "Grau", roman(recipe.grade)),
    ]


def _item_lines(item: CatalogItem, quantity: int | None = None) -> list[str]:
    lines = [_title(item_emoji(item), item.title)]
    if item.rarity and item.kind == "equipment":
        lines.append(field(rarity_emoji(item.rarity), "Raridade", item.rarity))
        lines.append(field("✨", "Grau", roman(item.grade)))
    if quantity is not None:
        lines.append(_named("📦", "Quantidade", str(quantity)))
    return lines


def _order_head(order: OrderView) -> list[str]:
    if order.item is not None:
        return _item_lines(order.item, order.quantity)
    return _recipe_lines(order.recipe)


def _remaining(order: OrderView) -> str:
    return _named("⏳", "Restam", days_left(order.expires_at))


def render_hub(orders: Sequence[OrderView], notice: str | None = None) -> Screen:
    blocks, rows = [], []
    for number, order in enumerate(orders, start=1):
        emoji = order_emoji(order)
        lines = [f"#{number} {_title(emoji, order.title)}"]
        lines.append(_named("🏷️", "Tipo", "Item" if order.kind == "item" else "Fabricação"))
        if order.kind == "item":
            lines.append(_named("📦", "Quantidade", str(order.quantity)))
        lines += [_named("🪙", "Pagamento", _crowns(order.payment)), _remaining(order)]
        blocks.append("\n".join(lines))
        token = pack(order.order_id)
        rows.append(
            [_button(f"#{number} {emoji}", f"ord:o:{token}"), _button("🚫", f"ord:x:{token}")]
        )
    rows += [
        [_button("⚒️ Fabricação", "ord:c"), _button("📦 Item", "ord:il:a:0:0")],
        [
            _button("🛠️ Pedidos de Ofício", "ord:jobs:0"),
            _button("🎒 Pedidos de Itens", "ord:sell:0"),
        ],
        *back_home("mkt:root"),
    ]
    return _screen(
        [
            _title("📜", "Encomendas"),
            narrative(HUB_TEXT),
            _named("📜", "Suas Encomendas", f"{len(orders)}/{ORDER_SLOTS}"),
            "\n\n".join(blocks) or narrative("Você não tem nenhuma Encomenda aberta."),
            narrative(notice) if notice else None,
        ],
        rows,
    )


def render_own(order: OrderView) -> Screen:
    facts = [_named("🪙", "Pagamento", _crowns(order.payment))]
    if order.recipe_fee:
        facts.append(_named("🪙", "Taxa da Receita", _crowns(order.recipe_fee)))
    facts.append(_remaining(order))
    return _screen(
        [_title("📜", "Sua Encomenda"), "\n".join(_order_head(order) + facts)],
        [*back_home("ord:root")],
    )


def render_professions() -> Screen:
    buttons = [
        _button(f"{PROFESSION_BY_ID[item].emoji} {PROFESSION_BY_ID[item].name}", f"ord:cp:{i}:0:0")
        for i, item in enumerate(PROFESSION_IDS)
    ]
    return _screen(
        [_title("📜", "Encomendar Fabricação"), narrative(PROFESSION_TEXT)],
        [*column(*buttons), *back_home("ord:root")],
        CRAFT_IMAGE,
    )


def render_recipes(
    profession_index: int, recipes: Sequence[RecipeDefinition], page: int, grade: int
) -> Screen:
    profession = PROFESSION_BY_ID[PROFESSION_IDS[profession_index]]
    grades = sorted({r.grade for r in recipes})
    shown = sorted(
        (r for r in recipes if not grade or r.grade == grade), key=lambda r: r.grade
    )
    page, pages, start = page_bounds(len(shown), page, PAGE_SIZE)
    visible = shown[start : start + PAGE_SIZE]
    rows = [
        [
            _button(
                f"{recipe_emoji(r)} {r.output_name or r.name}",
                f"ord:cr:{RECIPE_DEFINITIONS.index(r)}",
            )
        ]
        for r in visible
    ]
    rows.append(page_nav(page, pages, lambda to: f"ord:cp:{profession_index}:{to}:{grade}"))
    regions = [
        _button(f"🗺️ {_region(item)}", f"ord:cp:{profession_index}:0:{item}")
        for item in grades
        if item != grade
    ]
    if grade:
        regions.append(_button("🗺️ Todas as Regiões", f"ord:cp:{profession_index}:0:0"))
    rows += [regions[i : i + 2] for i in range(0, len(regions), 2)]
    listing = "\n\n".join(
        "\n".join(
            (
                _title(recipe_emoji(r), r.output_name or r.name),
                field("🏷️", "Tipo", recipe_type(r)[1]),
                field("✨", "Grau", roman(r.grade)),
            )
        )
        for r in visible
    )
    return _screen(
        [
            _title(profession.emoji, profession.name),
            narrative(RECIPE_TEXT),
            field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
            listing or narrative("Nenhuma Receita disponível."),
        ],
        [*rows, *back_home("ord:c")],
        CRAFT_IMAGE,
    )


def render_payment(recipe_index: int, error: str | None = None) -> Screen:
    recipe = RECIPE_DEFINITIONS[recipe_index]
    name = recipe.output_name or recipe.name
    return _screen(
        [
            _title(recipe_emoji(recipe), name),
            narrative(PAYMENT_TEXT),
            narrative(error) if error else None,
        ],
        [*back_home(f"ord:cp:{PROFESSION_IDS.index(recipe.profession_id)}:0:0")],
        CRAFT_IMAGE,
    )


def render_publish_craft(
    draft: CraftDraft, recipe_index: int, payment: int, token: str
) -> Screen:
    facts = [
        *_recipe_lines(draft.recipe),
        _named("🪙", "Pagamento", _crowns(payment)),
        _named("🪙", "Taxa da Receita", _crowns(draft.recipe_fee)),
        _named("⏳", "Duração", "7 Dias"),
    ]
    materials = "\n".join(
        _named(material_emoji(i.name), i.name, str(i.required)) for i in draft.ingredients
    )
    return _screen(
        [
            _title("📜", "Publicar Encomenda"),
            narrative(PUBLISH_CRAFT_TEXT),
            "\n".join(facts),
            f"📦 <b>Materiais Necessários</b>\n\n{materials}",
        ],
        [
            [_button("✅ Publicar", f"ord:pub:{token}:{recipe_index}:{payment}")],
            *back_home("ord:c"),
        ],
        CRAFT_IMAGE,
    )


def render_items(category: str, region: int, page: int) -> Screen:
    positions = catalog_filter(category, region)
    page, pages, start = page_bounds(len(positions), page, PAGE_SIZE)
    visible = positions[start : start + PAGE_SIZE]
    rows = []
    blocks = []
    for position in visible:
        item = CATALOG[position]
        label = f"{item_emoji(item)} {item.title}"
        if item.kind in ("rune", "equipment") and item.rarity:
            label += f" · {item.rarity} {roman(item.grade)}"
        rows.append([_button(label, f"ord:ic:{position}")])
        lines = [_title(item_emoji(item), item.title)]
        if name := _region(item.region):
            lines.append(f"🗺️ {escape(name)}")
        blocks.append("\n".join(lines))
    rows.append(page_nav(page, pages, lambda to: f"ord:il:{category}:{region}:{to}"))
    filters = [
        _button(button, f"ord:il:{key}:{region}:0")
        for key, button, _label in CATEGORIES
        if key != category
    ]
    rows += [filters[i : i + 2] for i in range(0, len(filters), 2)]
    regions = [
        _button(f"🗺️ {name}", f"ord:il:{category}:{number}:0")
        for number, name in enumerate(REGION_NAMES.values(), start=1)
        if number != region
    ]
    if region:
        regions.append(_button("🗺️ Todas as Regiões", f"ord:il:{category}:0:0"))
    rows += [regions[i : i + 2] for i in range(0, len(regions), 2)]
    label = next(text for key, _button_text, text in CATEGORIES if key == category)
    return _screen(
        [
            _title("📦", "Encomendar Item"),
            narrative(ITEM_TEXT),
            field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
            "\n".join(
                (
                    _named("🔎", "Filtro", label),
                    _named("🗺️", "Região", _region(region) or "Todas"),
                )
            ),
            "\n\n".join(blocks) or narrative("Nenhum item com este filtro."),
        ],
        [*rows, *back_home("ord:root")],
    )


def render_item_prompt(position: int, text: str, error: str | None = None) -> Screen:
    item = CATALOG[position]
    return _screen(
        [
            _title(item_emoji(item), item.title),
            narrative(text),
            narrative(error) if error else None,
        ],
        [*back_home("ord:il:a:0:0")],
    )


def render_publish_item(position: int, quantity: int, payment: int, token: str) -> Screen:
    item = CATALOG[position]
    facts = [
        *_item_lines(item, quantity),
        _named("🪙", "Pagamento", _crowns(payment)),
        _named("⏳", "Duração", "7 Dias"),
    ]
    return _screen(
        [_title("📜", "Publicar Encomenda"), narrative(PUBLISH_ITEM_TEXT), "\n".join(facts)],
        [
            [_button("✅ Publicar", f"ord:ipub:{token}:{position}:{quantity}:{payment}")],
            *back_home("ord:il:a:0:0"),
        ],
    )


def render_requests(
    orders: Sequence[OrderView], *, craft: bool, page: int = 0
) -> Screen:
    page, pages, start = page_bounds(len(orders), page, PAGE_SIZE)
    visible = orders[start : start + PAGE_SIZE]
    blocks, rows = [], []
    for number, order in enumerate(visible, start=start + 1):
        emoji = order_emoji(order)
        lines = [f"#{number} {_title(emoji, order.title)}"]
        if not craft:
            lines.append(_named("📦", "Quantidade", str(order.quantity)))
        lines += [_named("🪙", "Pagamento", _crowns(order.payment)), _remaining(order)]
        blocks.append("\n".join(lines))
        action = "j" if craft else "s"
        rows.append(
            [_button(f"#{number} {emoji} {order.title}", f"ord:{action}:{pack(order.order_id)}")]
        )
    key = "jobs" if craft else "sell"
    rows.append(page_nav(page, pages, lambda to: f"ord:{key}:{to}"))
    return _screen(
        [
            _title("🛠️", "Pedidos") if craft else _title("🎒", "Pedidos de Itens"),
            narrative(CRAFT_JOBS_TEXT if craft else ITEM_JOBS_TEXT),
            "\n\n".join(blocks) or narrative("Nenhum pedido que você possa atender agora."),
        ],
        [*rows, *back_home("ord:root")],
        CRAFT_IMAGE if craft else MARKET_IMAGE,
    )


def _client_line(order: OrderView) -> str:
    return f"🛡️ <b>{escape(order.client_name)}</b> · <code>Cliente</code>"


def render_job(order: OrderView) -> Screen:
    facts = [*_order_head(order), _named("🪙", "Pagamento", _crowns(order.payment))]
    return _screen(
        [
            _title("📜", "Atender Encomenda"),
            narrative(FULFIL_CRAFT_TEXT),
            _client_line(order),
            "\n".join(facts),
        ],
        [
            [_button("⚒️ Fabricar", f"ord:do:{pack(order.order_id)}")],
            *back_home("ord:jobs:0"),
        ],
        CRAFT_IMAGE,
    )


def render_sale(order: OrderView, candidates: Sequence[Candidate]) -> Screen:
    """``📦 Entregar``; com várias peças iguais, um botão para cada."""
    facts = [*_order_head(order), _named("🪙", "Pagamento", _crowns(order.payment))]
    token = pack(order.order_id)
    if order.item.kind == "equipment":
        rows = [
            [
                _button(
                    f"📦 Entregar {c.title} +{c.enhancement}",
                    f"ord:sd:{token}:{pack(c.source_id)}",
                )
            ]
            for c in candidates[:PAGE_SIZE]
        ]
    else:
        rows = [[_button("📦 Entregar", f"ord:sd:{token}:{pack(candidates[0].source_id)}")]]
    return _screen(
        [
            _title("📜", "Atender Encomenda"),
            narrative(FULFIL_ITEM_TEXT),
            _client_line(order),
            "\n".join(facts),
        ],
        [*rows, *back_home("ord:sell:0")],
    )


def client_notice(artisan: str, title: str) -> str:
    return f"📜 {artisan} entregou sua encomenda {title}."


def supplier_notice(client: str, title: str, net: int, fee: int) -> str:
    return (
        f"📜 Entregou a encomenda {title} ao jogador {client}. Recebeu {_crowns(net)} "
        f"(taxa {_crowns(fee)})"
    )


def expired_notice(title: str) -> str:
    return f"📜 Sua encomenda de {title} expirou. O que estava guardado voltou para você."
