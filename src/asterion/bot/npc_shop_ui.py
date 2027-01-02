"""Telas da loja do refúgio de cada Região: compra, venda e quantidades.

Os textos são escritos para Sila; ``region_npcs.localize`` troca pelo NPC da Região.

Só apresentação. Preços e regras ficam em ``domain/npc_shop.py`` e
``application/npc_shop.py``. Molde final da loja (texto, emojis e ordem fixados pelo autor).

Formatação do molde: rótulo em negrito sem envolver o emoji, valor depois do ponto em
monoespaçado. Avisos (⚠️ erro, ✅ sucesso) ficam no topo da tela.

Callbacks: ``shop:root``, ``shop:c`` (consumíveis), ``shop:bc:<id>`` (quantidade de compra),
``shop:bb:<id>:<qtd>`` (compra), ``shop:e:<página>:<filtro>`` (equipamento),
``shop:be:<índice>:<filtro>`` (detalhe), ``shop:bx:<índice>:<filtro>`` (compra do equipamento),
``shop:s:<página>:<filtro>`` (vender), ``shop:sn``/``sm:<página>:<filtro>``
(começa/continua a seleção), ``shop:t:<tipo>:<id>:<página>:<filtro>`` (marca item),
``shop:sx:<página>:<filtro>`` (confirma a venda em lote),
``shop:sc:<id>`` (abre a quantidade de venda),
``shop:sv:<id>:<qtd>`` (venda) e
``shop:si:<uuid hex>:<filtro>`` (tela de venda do equipamento) e
``shop:se:<uuid hex>:<filtro>`` (venda do equipamento). Quantidades também são digitadas no chat.
"""

from __future__ import annotations

import re
from datetime import UTC, datetime
from html import escape, unescape

from asterion.application.inventory_capacity import capacity_label
from asterion.application.npc_shop import (
    ShopRejected,
    ShopView,
    shop_equipment_payload,
)
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.inventory_ui import marked_html
from asterion.bot.item_lines import (
    consumable_level,
    contribution_from_payload,
    equipment_type_label,
    level_line,
    rarity_emoji,
    stat_parts,
)
from asterion.bot.market_ui import item_description
from asterion.bot.professions_ui import recipe_tipo
from asterion.bot.ui_format import (
    back,
    blocks,
    button,
    column,
    field,
    home,
    keyboard,
    mono,
    narrative,
    number,
    page_bounds,
    page_nav,
    roman,
)
from asterion.domain.chronicle import daily_cycle
from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.domain.equipment import EquipmentSlot, parse_equipment_slot
from asterion.domain.equipment_modifications import equipment_grade
from asterion.domain.item_descriptions import consumable_text
from asterion.domain.item_names import (
    consumable_emoji,
    is_enchantment_name,
    material_emoji,
    rune_emoji,
)
from asterion.domain.npc_shop import (
    ShopConsumable,
    consumable_buyback_price,
    shop_components,
    shop_consumables,
    shop_elixirs,
    shop_equipment,
    shop_item_level,
    shop_materials,
)
from asterion.domain.professions import profession_name
from asterion.domain.recipe_gate import shop_recipe_price, shop_recipes
from asterion.domain.recipe_items import TITLE_PREFIX, is_recipe_item_title
from asterion.domain.regional_equipment import armor_class_of

SHOP_PAGE_SIZE = 8
# Legenda de foto no Telegram: acima disso a tela vira mensagem de texto, sem a imagem da Sila.
CAPTION_LIMIT = 1024
SILA_IMAGE = npc_key("sila renn")

CB_SHOP = "shop:root"
CB_SHOP_CONSUMABLES = "shop:c"
CB_SILA_BACK = "refuge:sila"

BUY_DONE = "Compra realizada."
SELL_DONE = "Item vendido com sucesso."
SUCCESS_NOTICES = frozenset({BUY_DONE, SELL_DONE})

REJECTION_TEXT = {
    ShopRejected.NO_CHARACTER: "Personagem indisponível.",
    ShopRejected.LOCATION_REQUIRED: "A loja só atende no refúgio da Região.",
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
    ShopRejected.ALREADY_KNOWN: "Você já sabe ou já tem essa Receita.",
}

# Textos do molde (copiados sem alteração, salvo o formato pedido pelo autor).
SHOP_TITLE = "🛒 <b>Loja de Suprimentos</b>"
SHOP_INTRO = (
    "Sila empurra lentamente uma balança de latão até o centro do balcão. O metal range "
    "contra a madeira. Seus dedos permanecem apoiados sobre a borda enquanto ela ergue os "
    "olhos para você, avaliando-o em silêncio, como se já soubesse o que você veio buscar."
)
SHOP_CLOSED = "A bancada de Sila está fechada para quem não está no Refúgio."
SHOP_TAGLINE = (
    "Aqui, viajante, tudo tem um preço. Até aquilo que você não pode se dar ao luxo de "
    "perder… até a sua pressa."
)
EQUIPMENT_INTRO = (
    "As prateleiras rangem sob o peso de aço, madeira e tudo o que sobreviveu à última "
    "caravana. Nada ali foi colocado por acaso."
)
SELL_INTRO = (
    "Sila puxa um pequeno pano sobre o balcão e abre espaço para o que você trouxe. Ela "
    "examina cada peça com atenção antes de separar algumas moedas."
)
HEALING_BUY_LINE = (
    "Uma fecha um corte. Algumas mantêm você de pé quando suas pernas já deveriam ter cedido. "
    "Mas a estrada é longa, viajante… então me diga: quantas pretende levar?"
)
CONSUMABLES_INTRO = (
    "Frascos, preparados e antídotos para quando a estrada cobrar seu preço. Remédios para "
    "fechar feridas, neutralizar venenos e devolver forças ao corpo — porque, em Asterion, "
    "sobreviver ao que deveria ter matado você é apenas mais uma parte da jornada."
)
SELL_QUESTION = (
    "Hum… a estrada deixou marcas nisso, mas ainda há valor aí. Ponha sobre a balança e me "
    "diga, viajante: quantas vai deixar comigo? Pense bem, porque o que passa para o meu lado "
    "do balcão não volta de graça."
)
# Pedidos de quantidade digitada no chat (itálico, como pede o autor).
CHAT_BUY_PROMPT = "Envie no chat quantas unidades quer comprar. Depois é só confirmar."
CHAT_SELL_PROMPT = (
    "Envie no chat a quantidade que deseja vender. Assim que enviar, a venda é feita."
)

# Venda em lote. Se a legenda não couber, sai a narração; o aviso nunca sai.
SELECT_WARNING = "Confirmar vende tudo o que está marcado, sem aviso. Sila não faz reembolso."
SELECT_INTRO = f"Sila cruza os braços e espera você separar o que vai deixar. {SELECT_WARNING}"
MARKED, UNMARKED = "✅", "⬜"

CONSUMABLE_EMOJI = {
    ConsumableFamily.HEALING: "❤️‍🩹",
    ConsumableFamily.ANTIDOTE: "🧪",
    ConsumableFamily.PURIFICATION: "🧪",
    ConsumableFamily.BELT_UPGRADE: "🎗️",
}
# Filtros do Equipamento (índice = filtro gravado no botão). Tipo exato aparece em cada item.
EQUIPMENT_FILTERS = ("📋 Todos", "🗡️ Armas", "🛡️ Armaduras", "💍 Acessórios", "🧿 Artefatos")
# Filtros da venda (índice gravado no botão).
SELL_FILTERS = (
    "📋 Todos",
    "🛡️ Equipamentos",
    "🧪 Consumíveis",
    "🧱 Materiais",
    "🔷 Runas",
    "✨ Encantamentos",
    "📖 Receitas",
)
def crowns_line(view: ShopView) -> str:
    return f"👛 <b>Carteira</b> · {mono(number(view.crowns))}"


def _notice(notice: str | None) -> str | None:
    if not notice:
        return None
    if notice in SUCCESS_NOTICES or notice.startswith("Venda Concluída"):
        return f"✅ {escape(notice)}"
    return f"⚠️ {escape(notice)}"


def _page_line(page: int, pages: int) -> str | None:
    return field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None


def _list_text(build, intro: str, short: str | None = None) -> str:
    """Lista com a descrição; se não couber na legenda da foto, fica só ``short`` (ou nada)."""
    text = build(narrative(intro))
    visible = unescape(re.sub(r"<[^>]+>", "", text))
    # O Telegram conta em UTF-16: cada emoji pode valer 2.
    if len(visible.encode("utf-16-le")) // 2 > CAPTION_LIMIT:
        return build(narrative(short) if short else None)
    return text


def _shop_screen(text: str, *rows, back_to: str = CB_SHOP) -> Screen:
    return Screen(text, SILA_IMAGE, keyboard(*rows, back(back_to), home()), "HTML")


def _emoji(family: ConsumableFamily) -> str:
    return CONSUMABLE_EMOJI.get(family, "🧪")


CONFIRM_BUY_TEXT = (
    "Sila pousa a mercadoria sobre o balcão e espera. Conte suas Coroas antes de fechar "
    "negócio, porque o que sai daqui não volta pelo mesmo preço."
)


def render_shop_buy_confirm(
    view: ShopView, entry, quantity: int, confirm: str, cancel: str
) -> Screen:
    """Confirmação da compra: o toque no botão permite o aviso com OK do Telegram."""
    assert len(confirm.encode()) <= 64, confirm
    if consumable_id := getattr(entry, "consumable_id", None):
        icon, name, kind = _emoji(entry.family), entry.name, "Consumível"
        if entry.family is ConsumableFamily.ELIXIR:
            icon = consumable_emoji(entry.name)
        level = consumable_level(consumable_id)
    else:
        icon, name, kind = rarity_emoji("Comum"), entry.display_name, _equipment_kind(entry)
        level = shop_item_level(view.region_key, view.character_level)
    text = blocks(
        "🧾 <b>Confirmar Compra</b>",
        narrative(CONFIRM_BUY_TEXT),
        "\n".join(
            line
            for line in (
                f"{icon} <b>{escape(name)}</b>",
                field("🏷️", "Tipo", kind),
                level_line(level),
                field("📦", "Quantidade", str(quantity)),
                field("🪙", "Preço", f"{number(entry.price)} Coroas"),
                field("💰", "Total", f"{number(entry.price * quantity)} Coroas"),
            )
            if line
        ),
        field("👛", "Carteira", f"{number(view.crowns)} Coroas"),
    )
    return _shop_screen(
        text,
        [button("✅ Confirmar", confirm), button("❌ Cancelar", cancel)],
        back_to=cancel,
    )


def _consumable(view: ShopView, consumable_id: str) -> ShopConsumable | None:
    return next(
        (
            entry
            for entry in shop_consumables(view.region_key)
            if entry.consumable_id == consumable_id
        ),
        None,
    )


def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def _equipment_kind(entry) -> str:
    """Tipo mostrado na loja: forma da arma, classe da armadura ou nome do slot."""
    return equipment_type_label(
        slot=entry.slot, template_id=entry.template_id, weapon_type_id=entry.weapon_type_id
    )


def _equipment_group(entry) -> int:
    """Filtro do equipamento: 1 arma, 2 armadura, 3 acessório, 4 artefato."""
    if entry.weapon_type_id is not None:
        return 1
    if armor_class_of(slot=entry.slot, template_id=entry.template_id) is not None:
        return 2
    if parse_equipment_slot(entry.slot) is EquipmentSlot.ARTEFATO:
        return 4
    return 3


def equipment_entries(
    region_key: str, filter_index: int = 0, character_level: int | None = None
) -> list[tuple[int, object]]:
    """Equipamentos do filtro, com o índice global de cada um. 0 = Todos."""
    everything = shop_equipment(region_key, character_level)
    if filter_index not in range(1, len(EQUIPMENT_FILTERS)):
        return list(enumerate(everything))
    return [
        (index, entry)
        for index, entry in enumerate(everything)
        if _equipment_group(entry) == filter_index
    ]


def equipment_page_of(region_key: str, index: int, filter_index: int = 0) -> int:
    """Página em que o equipamento aparece dentro do filtro."""
    positions = [global_index for global_index, _ in equipment_entries(region_key, filter_index)]
    position = positions.index(index) if index in positions else 0
    return position // SHOP_PAGE_SIZE


def _inventory_line(view: ShopView) -> str:
    value = f"{view.inventory_used}/{capacity_label(view.inventory_capacity)}"
    return f"💼 <b>Inventário</b> · {mono(value)}"


def _sellable_kind(item) -> str:
    """Tipo do item para a venda."""
    return equipment_type_label(
        slot=item.slot,
        template_id=item.template_id,
        name=item.name,
        weapon_type_id=item.weapon_type_id,
    )


def _equipment_filter_rows(active: int) -> list[list]:
    """Botões de tipo, como os filtros do inventário: o filtro ativo não tem botão."""
    buttons = [
        button(label, f"shop:e:0:{index}")
        for index, label in enumerate(EQUIPMENT_FILTERS)
        if index != active
    ]
    return [buttons[start : start + 2] for start in range(0, len(buttons), 2)]


def render_shop_root(view: ShopView, notice: str | None = None) -> Screen:
    """Balcão da loja: título, intro e fala (sem as Coroas do jogador)."""
    if view.at_shop:
        intro = f"<i>{escape(SHOP_INTRO)}</i>"
        tagline = escape(f"— {SHOP_TAGLINE}")
    else:
        intro = f"<i>{escape(SHOP_CLOSED)}</i>"
        tagline = None
    text = blocks(_notice(notice), SHOP_TITLE, intro, tagline)
    rows = [
        [button("🧴 Consumíveis", CB_SHOP_CONSUMABLES), button("⚔️ Equipamentos", "shop:e:0:0")],
        [button("📜 Receitas", "shop:r:0"), button("📦 Materiais", "shop:m")],
        [button("🧩 Componentes", "shop:k"), button("🧪 Elixires", "elx:l")],
        [button("🧾 Vender", "shop:s:0")],
    ]
    return _shop_screen(text, *rows, back_to=CB_SILA_BACK)


MATERIALS_INTRO = (
    "Sacos amarrados e frascos de pó atrás do balcão. Sila vende, mas cobra pelo caminho "
    "que você não quis fazer."
)


def _material_offer(view: ShopView, entry) -> str:
    left = max(0, entry.daily_limit - view.materials_bought.get(entry.material_id, 0))
    return "\n".join(
        [
            f"{material_emoji(entry.name)} <b>{escape(entry.name)}</b>",
            f"📦 <b>Restam Hoje</b> · {mono(f'{left}/{entry.daily_limit}')}",
            f"🪙 <b>Preço</b> · {mono(f'{number(entry.price)} Coroas')}",
        ]
    )


def render_shop_materials(view: ShopView, notice: str | None = None) -> Screen:
    """Básicos e Pó de Têmpera da Região, com o limite do dia."""
    entries = shop_materials(view.region_key)
    text = blocks(
        _notice(notice),
        "📦 <b>Materiais</b>",
        narrative(MATERIALS_INTRO),
        "\n".join([_inventory_line(view), crowns_line(view)]),
        "\n\n".join(_material_offer(view, entry) for entry in entries),
    )
    buttons = [
        button(f"{material_emoji(entry.name)} {entry.name}", f"shop:mc:{index}")
        for index, entry in enumerate(entries)
    ]
    return _shop_screen(text, *column(*buttons))


def render_shop_material_quantity(
    view: ShopView, index: int, notice: str | None = None
) -> Screen:
    """Compra de um Material: a quantidade é digitada no chat."""
    entry = shop_materials(view.region_key)[index]
    text = blocks(_notice(notice), _material_offer(view, entry), narrative(CHAT_BUY_PROMPT))
    return _shop_screen(text, back_to="shop:m")


def render_shop_material_confirm(view: ShopView, index: int, quantity: int) -> Screen:
    entry = shop_materials(view.region_key)[index]
    text = blocks(
        "🧾 <b>Confirmar Compra</b>",
        narrative(CONFIRM_BUY_TEXT),
        "\n".join(
            [
                f"{material_emoji(entry.name)} <b>{escape(entry.name)}</b>",
                field("📦", "Quantidade", str(quantity)),
                field("🪙", "Preço", f"{number(entry.price)} Coroas"),
                field("💰", "Total", f"{number(entry.price * quantity)} Coroas"),
            ]
        ),
        field("👛", "Carteira", f"{number(view.crowns)} Coroas"),
    )
    return _shop_screen(
        text,
        [
            button("✅ Confirmar", f"shop:mb:{index}:{quantity}:{view.region_key}"),
            button("❌ Cancelar", "shop:m"),
        ],
        back_to="shop:m",
    )


COMPONENTS_INTRO = (
    "Sila abre um baú de peças prontas, feitas por outras mãos. São poucas, e não há pressa "
    "em vendê-las."
)


COMPONENT_CONFIRM_TEXT = (
    "A peça vai para o balcão, embrulhada em pano. Confira antes de pagar."
)


def render_shop_components(view: ShopView, notice: str | None = None) -> Screen:
    """Componentes de Ofício vendidos nas lojas: 1 de cada por dia."""
    entries = shop_components(view.region_key)
    text = blocks(
        _notice(notice),
        "🧩 <b>Componentes</b>",
        narrative(COMPONENTS_INTRO),
        "\n".join([_inventory_line(view), crowns_line(view)]),
        "\n\n".join(_material_offer(view, entry) for entry in entries),
    )
    buttons = [
        button(f"{material_emoji(entry.name)} {entry.name}", f"shop:kc:{index}")
        for index, entry in enumerate(entries)
    ]
    return _shop_screen(text, *column(*buttons))


def render_shop_component_confirm(view: ShopView, index: int) -> Screen:
    entry = shop_components(view.region_key)[index]
    text = blocks(
        "🧾 <b>Confirmar Compra</b>",
        narrative(COMPONENT_CONFIRM_TEXT),
        _material_offer(view, entry),
        crowns_line(view),
    )
    return _shop_screen(
        text,
        [
                button("✅ Confirmar", f"shop:kb:{index}:{view.region_key}"),
                button("❌ Cancelar", "shop:k"),
            ],
        back_to="shop:k",
    )


RECIPES_INTRO = (
    "Sila abre uma gaveta de folhas amarradas com barbante. Cada uma ensina um ofício a "
    "repetir o que a estrada exige."
)


def _recipe_emoji(recipe) -> str:
    return rarity_emoji(recipe.rarity or "Comum")


def render_shop_recipes(view: ShopView, notice: str | None = None, page: int = 0) -> Screen:
    """Receitas à venda na Região; as que o jogador já sabe ou tem não aparecem."""
    everything = [
        (index, recipe)
        for index, recipe in enumerate(shop_recipes(view.region_key))
        if recipe.recipe_id not in view.owned_recipes
    ]
    page, pages, start = page_bounds(len(everything), page, SHOP_PAGE_SIZE)
    items, buttons = [], []
    for index, recipe in everything[start : start + SHOP_PAGE_SIZE]:
        items.append(
            "\n".join(
                [
                    f"{_recipe_emoji(recipe)} <b>{escape(recipe.name)}</b>",
                    field("🏷️", "Tipo", recipe_tipo(recipe)),
                    field("🛠️", "Ofício", profession_name(recipe.profession_id)),
                    f"🪙 <b>Preço</b> · {mono(f'{number(shop_recipe_price(recipe))} Coroas')}",
                ]
            )
        )
        buttons.append(button(f"{_recipe_emoji(recipe)} {recipe.name}", f"shop:rc:{index}"))
    text = blocks(
        _notice(notice),
        "📜 <b>Receitas</b>",
        narrative(RECIPES_INTRO),
        _page_line(page, pages),
        crowns_line(view),
        "\n\n".join(items) or "Você já tem todas as Receitas desta loja.",
    )
    nav = page_nav(page, pages, lambda n: f"shop:r:{n}")
    return _shop_screen(text, *column(*buttons), nav)


def render_shop_recipe_confirm(view: ShopView, index: int) -> Screen:
    recipe = shop_recipes(view.region_key)[index]
    text = blocks(
        "🧾 <b>Confirmar Compra</b>",
        narrative(CONFIRM_BUY_TEXT),
        "\n".join(
            [
                f"{_recipe_emoji(recipe)} <b>Receita: {escape(recipe.name)}</b>",
                field("🏷️", "Tipo", recipe_tipo(recipe)),
                field("🛠️", "Ofício", profession_name(recipe.profession_id)),
                field("🪙", "Preço", f"{number(shop_recipe_price(recipe))} Coroas"),
            ]
        ),
        field("👛", "Carteira", f"{number(view.crowns)} Coroas"),
    )
    return _shop_screen(
        text,
        [
            button("✅ Confirmar", f"shop:rb:{index}:{view.region_key}"),
            button("❌ Cancelar", "shop:r:0"),
        ],
        back_to="shop:r:0",
    )


def render_shop_consumables(
    view: ShopView, notice: str | None = None, page: int = 0
) -> Screen:
    everything = shop_consumables(view.region_key)
    page, pages, start = page_bounds(len(everything), page, SHOP_PAGE_SIZE)
    entries = everything[start : start + SHOP_PAGE_SIZE]
    items = []
    buttons = []
    for entry in entries:
        emoji = _emoji(entry.family)
        in_stock = view.stock.get(entry.consumable_id, 0)
        items.append(
            "\n".join(
                [
                    f"{emoji} <b>{escape(entry.name)}</b>",
                    field("🏷️", "Tipo", "Consumível"),
                    level_line(consumable_level(entry.consumable_id), view.character_level) or "",
                    f"📦 <b>Quantidade</b> · {mono(str(in_stock))}",
                    f"🪙 <b>Preço</b> · {mono(f'{number(entry.price)} Coroas')}",
                ]
            )
        )
        buttons.append(button(f"{emoji} {entry.name}", f"shop:bc:{entry.consumable_id}"))
    text = blocks(
        _notice(notice),
        "🧴 <b>Consumíveis</b>",
        narrative(CONSUMABLES_INTRO),
        _page_line(page, pages),
        "\n".join([_inventory_line(view), crowns_line(view)]),
        "\n\n".join(items) or None,
    )
    nav = page_nav(page, pages, lambda n: f"shop:c:{n}")
    return _shop_screen(text, *column(*buttons), nav)


ELIXIRS_INTRO = (
    "Um gole antes de sair pela porta, e por uma hora o corpo responde melhor. Fortaleça o "
    "que a estrada vai cobrar de você."
)


def render_shop_elixirs(view: ShopView, notice: str | None = None) -> Screen:
    items, buttons = [], []
    for entry in shop_elixirs(view.region_key):
        emoji = consumable_emoji(entry.name)
        owned = view.owned_consumables.get(entry.consumable_id, 0)
        items.append(
            "\n".join(
                [
                    f"{emoji} <b>{escape(entry.name)}</b>",
                    field("🏷️", "Tipo", "Consumível"),
                    level_line(consumable_level(entry.consumable_id), view.character_level) or "",
                    f"📦 <b>Quantidade</b> · {mono(str(owned))}",
                    f"🪙 <b>Preço</b> · {mono(f'{number(entry.price)} Coroas')}",
                ]
            )
        )
        buttons.append(button(f"{emoji} {entry.name}", f"elx:c:{entry.consumable_id}"))

    def build(intro: str | None) -> str:
        return blocks(
            _notice(notice),
            "🧪 <b>Elixires</b>",
            intro,
            "\n".join([_inventory_line(view), crowns_line(view)]),
            "\n\n".join(items),
        )

    return _shop_screen(_list_text(build, ELIXIRS_INTRO), *column(*buttons))


def render_shop_elixir(view: ShopView, elixir_id: str, notice: str | None = None) -> Screen:
    """Compra de um Elixir: descrição e quantidade digitada no chat."""
    entry = next(e for e in shop_elixirs(view.region_key) if e.consumable_id == elixir_id)
    text = blocks(
        _notice(notice),
        f"{consumable_emoji(entry.name)} <b>{escape(entry.name)}</b>",
        f"<i>{marked_html(consumable_text(elixir_id, marked=True))}</i>",
        "\n".join(
            [
                field("🏷️", "Tipo", "Consumível"),
                level_line(consumable_level(elixir_id), view.character_level) or "",
                f"📦 <b>Quantidade</b> · {mono(str(view.owned_consumables.get(elixir_id, 0)))}",
                f"🪙 <b>Preço</b> · {mono(f'{number(entry.price)} Coroas')}",
            ]
        ),
        narrative(CHAT_BUY_PROMPT),
    )
    return _shop_screen(text, back_to="elx:l")


def render_shop_buy_quantity(
    view: ShopView, consumable_id: str, notice: str | None = None
) -> Screen:
    """Compra de um consumível: a descrição do Inventário e a quantidade digitada no chat."""
    entry = _consumable(view, consumable_id)
    if entry is None:
        return render_shop_consumables(view, notice)
    healing = entry.family is ConsumableFamily.HEALING
    description = consumable_text(consumable_id, marked=True)
    in_stock = view.stock.get(consumable_id, 0)
    text = blocks(
        _notice(notice),
        f"{_emoji(entry.family)} <b>{escape(entry.name)}</b>",
        f"<i>{marked_html(description)}</i>" if description else None,
        f"— {escape(HEALING_BUY_LINE)}" if healing else None,
        "\n".join(
            [
                field("🏷️", "Tipo", "Consumível"),
                level_line(consumable_level(consumable_id), view.character_level) or "",
                f"📦 <b>Quantidade</b> · {mono(str(in_stock))}",
                f"🪙 <b>Preço</b> · {mono(f'{number(entry.price)} Coroas')}",
            ]
        ),
        narrative(CHAT_BUY_PROMPT),
    )
    return _shop_screen(text, back_to=CB_SHOP_CONSUMABLES)


def render_shop_equipment(
    view: ShopView, page: int = 0, notice: str | None = None, filter_index: int = 0
) -> Screen:
    entries = equipment_entries(view.region_key, filter_index, view.character_level)
    page, pages, start = page_bounds(len(entries), page, SHOP_PAGE_SIZE)
    chunk = entries[start : start + SHOP_PAGE_SIZE]
    rarity = rarity_emoji("Comum")
    lines = []
    buttons = []
    for global_index, entry in chunk:
        lines.append(
            "\n".join(
                [
                    f"{rarity} <b>{escape(entry.display_name)}</b>",
                    f"🏷️ <b>Tipo</b> · {mono(_equipment_kind(entry))}",
                    level_line(
                        shop_item_level(view.region_key, view.character_level), view.character_level
                    ) or "",
                    f"📦 <b>Quantidade</b> · {mono(str(view.stock.get(entry.template_id, 0)))}",
                    f"🪙 <b>Preço</b> · {mono(f'{number(entry.price)} Coroas')}",
                ]
            )
        )
        buttons.append(
            button(f"{rarity} {entry.display_name}", f"shop:be:{global_index}:{filter_index}")
        )
    filter_label = EQUIPMENT_FILTERS[filter_index].split(" ", 1)[1]
    text = _list_text(
        lambda intro: blocks(
            _notice(notice),
            "⚔️ <b>Equipamentos</b>",
            intro,
            _page_line(page, pages),
            "\n".join(
                [field("🔎", "Filtro", filter_label), _inventory_line(view), crowns_line(view)]
            ),
            "\n\n".join(lines) or None,
        ),
        EQUIPMENT_INTRO,
    )
    nav = page_nav(page, pages, lambda n: f"shop:e:{n}:{filter_index}")
    # Ordem: itens, filtros de tipo, paginação e, por último, os botões padrão.
    return _shop_screen(text, *column(*buttons), *_equipment_filter_rows(filter_index), nav)


def render_shop_equipment_detail(
    view: ShopView, index: int, notice: str | None = None, filter_index: int = 0
) -> Screen:
    """Descrição de um equipamento à venda; a quantidade é digitada no chat."""
    entries = shop_equipment(view.region_key, view.character_level)
    entry = entries[index]
    day = view.equipment_day or daily_cycle(datetime.now(UTC))
    payload = shop_equipment_payload(entry, view.region_key, day, view.character_level)
    contribution = contribution_from_payload(
        item_id=entry.template_id,
        slot=payload["slot"],
        item_level=payload["item_level"],
        rarity=payload["rarity"],
        payload=payload,
    )
    stats = (
        [
            f"{icon} <b>{label}</b> · {mono(value)}"
            for icon, label, value in stat_parts(contribution)
        ]
        if contribution is not None
        else []
    )
    rarity = rarity_emoji("Comum")
    flavor = item_description(
        "equipment", entry.display_name, {"payload": payload, "slot": payload["slot"]}
    )
    info = "\n".join(
        [
            f"🏷️ <b>Tipo</b> · {mono(_equipment_kind(entry))}",
            level_line(payload["item_level"], view.character_level),
            f"✨ <b>Grau</b> · {mono(roman(equipment_grade(payload['item_level'])))}",
            f"{rarity} <b>Raridade</b> · Comum",
        ]
    )
    offer = "\n".join(
        [
            f"📦 <b>Quantidade</b> · {mono(str(view.stock.get(entry.template_id, 0)))}",
            f"🪙 <b>Preço</b> · {mono(f'{number(entry.price)} Coroas')}",
        ]
    )
    text = blocks(
        _notice(notice),
        f"{rarity} <b>{escape(entry.display_name)}</b>",
        narrative(flavor) if flavor else None,
        "\n".join(stats) or None,
        info,
        offer,
        narrative(CHAT_BUY_PROMPT),
    )
    back_to = f"shop:e:{equipment_page_of(view.region_key, index, filter_index)}:{filter_index}"
    return _shop_screen(text, back_to=back_to)


def _sellable_items(view: ShopView, filter_index: int) -> list:
    """Equipamentos vendáveis: nos filtros Todos e Equipamentos."""
    return list(view.sellable_equipment) if filter_index in (0, 1) else []


def _stack_type(stack) -> str:
    if stack.kind == "material":
        return "Material"
    if is_recipe_item_title(stack.title):
        return "Receita"
    return "Encantamento" if is_enchantment_name(stack.title) else "Runa"


_STACK_FILTERS = {"Material": 3, "Runa": 4, "Encantamento": 5, "Receita": 6}


def _stack_emoji(stack) -> str:
    emoji = material_emoji if stack.kind == "material" else rune_emoji
    return emoji(stack.title)


def _sellable_stacks(view: ShopView, filter_index: int) -> list:
    return [
        stack
        for stack in view.sellable_stacks
        if filter_index in (0, _STACK_FILTERS[_stack_type(stack)])
    ]


def _sellable_consumables(view: ShopView, filter_index: int) -> list:
    """Consumíveis que o jogador tem para vender (nos filtros Todos e Consumíveis)."""
    if filter_index not in (0, 2):
        return []
    owned = [
        CONSUMABLE_CATALOG[cid]
        for cid, quantity in view.owned_consumables.items()
        if quantity > 0 and consumable_buyback_price(cid) is not None
    ]
    return sorted(owned, key=lambda d: (d.name, d.id))


def _stack_name(stack) -> str:
    return stack.title.removeprefix(TITLE_PREFIX)


def render_shop_sell(
    view: ShopView,
    page: int = 0,
    notice: str | None = None,
    filter_index: int = 0,
    selected: set[tuple[str, str]] | None = None,
) -> Screen:
    """Itens que Sila compra. Com ``selected`` (mesmo vazio), a tela é a de venda em lote."""
    if filter_index not in range(len(SELL_FILTERS)):
        filter_index = 0
    rows = []
    for entry in _sellable_consumables(view, filter_index):
        owned = view.owned_consumables[entry.id]
        unit = consumable_buyback_price(entry.id)
        emoji = _emoji(entry.family)
        block = "\n".join(
            [
                f"{emoji} <b>{escape(entry.name)}</b>",
                f"🏷️ <b>Tipo</b> · {mono('Consumível')}",
                level_line(consumable_level(entry.id), view.character_level) or "",
                f"📦 <b>Quantidade</b> · {mono(str(owned))}",
                f"🪙 <b>Valor</b> · {mono(f'{number(unit)} Coroas')}",
            ]
        )
        rows.append((("c", entry.id), block, f"{emoji} {entry.name}", f"shop:sc:{entry.id}"))
    for item in _sellable_items(view, filter_index):
        rarity = rarity_emoji(item.rarity)
        block = "\n".join(
            [
                f"{rarity} <b>{escape(item.name)}</b>",
                f"🏷️ <b>Tipo</b> · {mono(_sellable_kind(item))}",
                level_line(item.level, view.character_level) or "",
                f"📦 <b>Quantidade</b> · {mono('1')}",
                f"🪙 <b>Valor</b> · {mono(f'{number(item.price)} Coroas')}",
            ]
        )
        data = f"shop:si:{item.item_id.hex}:{filter_index}"
        rows.append((("e", item.item_id.hex), block, f"{rarity} {item.name}", data))
    for stack in _sellable_stacks(view, filter_index):
        emoji = _stack_emoji(stack)
        block = "\n".join(
            [
                f"{emoji} <b>{escape(_stack_name(stack))}</b>",
                f"🏷️ <b>Tipo</b> · {mono(_stack_type(stack))}",
                f"📦 <b>Quantidade</b> · {mono(str(stack.quantity))}",
                f"🪙 <b>Valor</b> · {mono(f'{number(stack.price)} Coroas')}",
            ]
        )
        data = f"shop:sk:{stack.stack_id.hex}:{filter_index}"
        rows.append((("s", stack.stack_id.hex), block, f"{emoji} {_stack_name(stack)}", data))
    page, pages, start = page_bounds(len(rows), page, SHOP_PAGE_SIZE)
    chunk = rows[start : start + SHOP_PAGE_SIZE]
    selecting = selected is not None
    item_blocks = []
    item_buttons = []
    for key, block, label, data in chunk:
        if selecting:
            mark = MARKED if key in selected else UNMARKED
            block, label = f"{mark}{block}", f"{mark} {label}"
            data = f"shop:t:{key[0]}:{key[1]}:{page}:{filter_index}"
        item_blocks.append(block)
        item_buttons.append(button(label, data))
    if item_blocks:
        empty = None
    elif filter_index:
        empty = "Nada desse tipo para vender."
    else:
        empty = "Você não tem nada que Sila compre."
    text = _list_text(
        lambda intro: blocks(
            _notice(notice),
            "🧾 <b>Vender</b>",
            intro,
            _page_line(page, pages),
            "\n".join(
                [
                    field("🔎", "Filtro", SELL_FILTERS[filter_index].split(" ", 1)[1]),
                    _inventory_line(view),
                    crowns_line(view),
                ]
            ),
            "\n\n".join(item_blocks) or None,
            empty,
        ),
        SELECT_INTRO if selecting else SELL_INTRO,
        SELECT_WARNING if selecting else None,
    )
    mode = "sm" if selecting else "s"
    filters = [
        button(label, f"shop:{mode}:0:{index}")
        for index, label in enumerate(SELL_FILTERS)
        if index != filter_index
    ]
    filter_rows = [filters[i : i + 2] for i in range(0, len(filters), 2)]
    nav = page_nav(page, pages, lambda n: f"shop:{mode}:{n}:{filter_index}")
    where = f"{page}:{filter_index}"
    if selecting:
        actions = [
            button("☑️ Selecionar", f"shop:s:{where}"),
            button("✅ Confirmar", f"shop:sx:{where}"),
        ]
    else:
        actions = [button("☑️ Selecionar", f"shop:sn:{where}")]
    # Itens, filtros, paginação, Selecionar e botões padrão.
    return _shop_screen(text, *column(*item_buttons), *filter_rows, nav, actions)


def render_shop_sell_equipment(
    view: ShopView, item_hex: str, filter_index: int = 0, notice: str | None = None
) -> Screen:
    """Venda de um equipamento: o número enviado no chat (sempre 1) conclui."""
    item = next((i for i in view.sellable_equipment if i.item_id.hex == item_hex), None)
    if item is None:
        return render_shop_sell(view, 0, REJECTION_TEXT[ShopRejected.NOT_OWNED], filter_index)
    hexes = [i.item_id.hex for i in _sellable_items(view, filter_index)]
    ahead = len(_sellable_consumables(view, filter_index))
    page = (ahead + hexes.index(item_hex)) // SHOP_PAGE_SIZE if item_hex in hexes else 0
    description = item_description(
        "equipment", item.name, {"payload": item.payload or {}, "slot": item.slot}
    )
    text = blocks(
        _notice(notice),
        f"{rarity_emoji(item.rarity)} <b>{escape(item.name)}</b>",
        narrative(description) if description else None,
        f"— {escape(SELL_QUESTION)}",
        "\n".join(
            [
                f"🏷️ <b>Tipo</b> · {mono(_sellable_kind(item))}",
                level_line(item.level, view.character_level) or "",
                f"📦 <b>Quantidade</b> · {mono('1')}",
                f"🪙 <b>Valor</b> · {mono(f'{number(item.price)} Coroas')}",
            ]
        ),
        narrative(CHAT_SELL_PROMPT),
    )
    return _shop_screen(text, back_to=f"shop:s:{page}:{filter_index}")


def render_shop_sell_quantity(
    view: ShopView, consumable_id: str, notice: str | None = None
) -> Screen:
    """Venda de um consumível: sem botões de venda, o número enviado no chat vende na hora."""
    entry = CONSUMABLE_CATALOG.get(consumable_id)
    unit = consumable_buyback_price(consumable_id)
    owned = view.owned_consumables.get(consumable_id, 0)
    if entry is None or unit is None or owned <= 0:
        return render_shop_sell(view, 0, notice)
    description = consumable_text(consumable_id, marked=True)
    text = blocks(
        _notice(notice),
        f"{_emoji(entry.family)} <b>{escape(entry.name)}</b>",
        f"<i>{marked_html(description)}</i>" if description else None,
        f"— {escape(SELL_QUESTION)}",
        "\n".join(
            [
                level_line(consumable_level(consumable_id), view.character_level) or "",
                f"📦 <b>Quantidade</b> · {mono(str(owned))}",
                f"🪙 <b>Valor</b> · {mono(f'{number(unit)} Coroas')}",
            ]
        ),
        narrative(CHAT_SELL_PROMPT),
    )
    return _shop_screen(text, back_to="shop:s:0")


def render_shop_sell_stack(
    view: ShopView, stack_hex: str, filter_index: int = 0, notice: str | None = None
) -> Screen:
    """Venda de Material, Runa, Encantamento ou Receita: a quantidade vem pelo chat."""
    stack = next((s for s in view.sellable_stacks if s.stack_id.hex == stack_hex), None)
    if stack is None:
        return render_shop_sell(view, 0, REJECTION_TEXT[ShopRejected.NOT_OWNED], filter_index)
    hexes = [s.stack_id.hex for s in _sellable_stacks(view, filter_index)]
    ahead = len(_sellable_consumables(view, filter_index))
    ahead += len(_sellable_items(view, filter_index))
    page = (ahead + hexes.index(stack_hex)) // SHOP_PAGE_SIZE if stack_hex in hexes else 0
    description = item_description(stack.kind, stack.title, stack.snapshot)
    text = blocks(
        _notice(notice),
        f"{_stack_emoji(stack)} <b>{escape(_stack_name(stack))}</b>",
        narrative(description) if description else None,
        f"— {escape(SELL_QUESTION)}",
        "\n".join(
            [
                f"🏷️ <b>Tipo</b> · {mono(_stack_type(stack))}",
                f"📦 <b>Quantidade</b> · {mono(str(stack.quantity))}",
                f"🪙 <b>Valor</b> · {mono(f'{number(stack.price)} Coroas')}",
            ]
        ),
        narrative(CHAT_SELL_PROMPT),
    )
    return _shop_screen(text, back_to=f"shop:s:{page}:{filter_index}")
