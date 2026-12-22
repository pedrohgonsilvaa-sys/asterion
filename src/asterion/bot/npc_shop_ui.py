"""Telas da loja de Sila (Refúgio do Ocaso): compra, venda e quantidades.

Só apresentação. Preços e regras ficam em ``domain/npc_shop.py`` e
``application/npc_shop.py``. Molde final da loja (texto, emojis e ordem fixados pelo autor).

Formatação do molde: rótulo em negrito sem envolver o emoji, valor depois do ponto em
monoespaçado. Avisos (⚠️ erro, ✅ sucesso) ficam no topo da tela.

Callbacks: ``shop:root``, ``shop:c`` (consumíveis), ``shop:bc:<id>`` (quantidade de compra),
``shop:bb:<id>:<qtd>`` (compra), ``shop:e:<página>:<filtro>`` (equipamento),
``shop:be:<índice>:<filtro>`` (detalhe), ``shop:bx:<índice>:<filtro>`` (compra do equipamento),
``shop:s:<página>:<filtro>`` (vender), ``shop:sc:<id>`` (abre a quantidade de venda),
``shop:sq:<id>:<qtd>`` (ajusta quantidade), ``shop:sv:<id>:<qtd>`` (venda) e
``shop:si:<uuid hex>:<filtro>`` (tela de venda do equipamento) e
``shop:se:<uuid hex>:<filtro>`` (venda do equipamento). Quantidades também são digitadas no chat.
"""

from __future__ import annotations

from datetime import UTC, datetime
from html import escape

from asterion.application.inventory_capacity import capacity_label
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
from asterion.domain.consumables import ConsumableFamily
from asterion.domain.equipment import EquipmentSlot, parse_equipment_slot
from asterion.domain.equipment_modifications import equipment_grade
from asterion.domain.npc_shop import (
    ShopConsumable,
    consumable_buyback_price,
    shop_consumables,
    shop_equipment,
)
from asterion.domain.regional_equipment import armor_class_of
from asterion.domain.weapon_metadata import weapon_definition

SHOP_REGION = "tdo"
SHOP_PAGE_SIZE = 6
SILA_IMAGE = npc_key("sila renn")

CB_SHOP = "shop:root"
CB_SHOP_CONSUMABLES = "shop:c"
CB_SILA_BACK = "refuge:sila"

BUY_DONE = "Compra realizada."
SELL_DONE = "Item vendido com sucesso."
SUCCESS_NOTICES = frozenset({BUY_DONE, SELL_DONE})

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
    "As prateleiras rangem sob o peso de aço, madeira e tudo aquilo que sobreviveu à última "
    "caravana. Sila organizou o que restou com cuidado, separando cada peça como quem conhece "
    "o valor do que tem em mãos. Nada ali foi colocado por acaso — cada ferramenta, cada "
    "material e cada fragmento parece esperar pelo momento certo para encontrar seu próximo "
    "dono."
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
    "Sila ergue o frasco contra a luz, fazendo o líquido avermelhado brilhar por um instante. "
    "Seus olhos percorrem o conteúdo antes de devolvê-lo ao balcão. Com dois dedos, empurra a "
    "garrafa alguns centímetros na sua direção e cruza o olhar com o seu."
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
HEALING_SELL_FLAVOR = (
    "Sila reúne as poções diante de você, confere a quantidade e separa as moedas sobre o "
    "balcão antes de lhe fazer a pergunta."
)
HEALING_SELL_LINE = "Quantas vai vender?"
# Pedidos de quantidade digitada no chat (itálico, como pede o autor).
CHAT_BUY_PROMPT = "Envie no chat quantas unidades quer comprar. Assim que enviar, a compra é feita."
SILA_ALCHEMIST_TITLE = "🧪 <b>Sila, a Alquimista</b>"
SILA_ALCHEMIST_INTRO = (
    "Sila confere o rótulo de um frasco contra a luz da lamparina e o devolve à prateleira, "
    "entre dezenas de outros. Poções vermelhas, tinturas turvas e pós de cor estranha se "
    "alinham do chão ao teto, e o cheiro de ervas secas toma o abrigo inteiro."
)
SILA_ALCHEMIST_LINE = (
    "Cada frasco aqui tem um nome e um preço. Diga onde dói, ou o que pretende enfrentar, e eu "
    "digo qual deles volta para casa com você. Remédio errado mata mais que a ferida. Por isso, "
    "aqui, quem escolhe sou eu."
)
CHAT_SELL_PROMPT = (
    "Envie no chat quantas unidades quer vender. Depois toque em Vender para concluir."
)

CONSUMABLE_EMOJI = {
    ConsumableFamily.HEALING: "❤️‍🩹",
    ConsumableFamily.ANTIDOTE: "🧪",
    ConsumableFamily.PURIFICATION: "🧪",
}
# Filtros do Equipamento (índice = filtro gravado no botão). Tipo exato aparece em cada item.
EQUIPMENT_FILTERS = ("📋 Todos", "🗡️ Armas", "🛡️ Armaduras", "💍 Acessórios", "🧿 Artefatos")
# Filtros da venda (índice gravado no botão).
SELL_FILTERS = (
    "📋 Todos",
    "🧪 Consumíveis",
    "🗡️ Armas",
    "🛡️ Armaduras",
    "💍 Acessórios",
    "🧿 Artefatos",
)
ARMOR_CLASS_LABELS = {
    "veste": "Veste",
    "leve": "Armadura Leve",
    "media": "Armadura Média",
    "pesada": "Armadura Pesada",
}


def crowns_line(view: ShopView) -> str:
    return f"🪙 <b>Coroas</b> · {mono(number(view.crowns))}"


def _notice(notice: str | None) -> str | None:
    if not notice:
        return None
    if notice in SUCCESS_NOTICES:
        return f"✅ {escape(notice)}"
    return f"⚠️ {escape(notice)}"


def _page_line(page: int, pages: int) -> str | None:
    return field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None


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


def _equipment_kind(entry) -> str:
    """Tipo mostrado na loja: forma da arma, classe da armadura ou nome do slot."""
    if entry.weapon_type_id is not None:
        weapon = weapon_definition(entry.weapon_type_id)
        if weapon is not None:
            return weapon.form_label
    armor_class = armor_class_of(slot=entry.slot, template_id=entry.template_id)
    if armor_class is not None:
        return ARMOR_CLASS_LABELS.get(armor_class, "Armadura")
    return _slot_label(entry.slot)


def _equipment_group(entry) -> int:
    """Filtro do equipamento: 1 arma, 2 armadura, 3 acessório, 4 artefato."""
    if entry.weapon_type_id is not None:
        return 1
    if armor_class_of(slot=entry.slot, template_id=entry.template_id) is not None:
        return 2
    if parse_equipment_slot(entry.slot) is EquipmentSlot.ARTEFATO:
        return 4
    return 3


def equipment_entries(filter_index: int = 0) -> list[tuple[int, object]]:
    """Equipamentos do filtro, com o índice global de cada um. 0 = Todos."""
    everything = shop_equipment(SHOP_REGION)
    if filter_index not in range(1, len(EQUIPMENT_FILTERS)):
        return list(enumerate(everything))
    return [
        (index, entry)
        for index, entry in enumerate(everything)
        if _equipment_group(entry) == filter_index
    ]


def equipment_page_of(index: int, filter_index: int = 0) -> int:
    """Página em que o equipamento aparece dentro do filtro."""
    positions = [global_index for global_index, _ in equipment_entries(filter_index)]
    position = positions.index(index) if index in positions else 0
    return position // SHOP_PAGE_SIZE


def _inventory_line(view: ShopView) -> str:
    value = f"{view.inventory_used}/{capacity_label(view.inventory_capacity)}"
    return f"🗳️ <b>Inventário</b> · {mono(value)}"


def _sellable_kind(item) -> str:
    """Tipo do item para a venda: forma da arma, classe da armadura ou nome do slot."""
    if item.weapon_type_id is not None:
        weapon = weapon_definition(item.weapon_type_id)
        if weapon is not None:
            return weapon.form_label
    armor_class = armor_class_of(slot=item.slot, template_id=item.template_id, item_name=item.name)
    if armor_class is not None:
        return ARMOR_CLASS_LABELS.get(armor_class, "Armadura")
    return _slot_label(item.slot)


def _equipment_filter_rows(active: int) -> list[list]:
    """Botões de tipo, como os filtros do inventário: o filtro ativo não tem botão."""
    buttons = [
        button(label, f"shop:e:0:{index}")
        for index, label in enumerate(EQUIPMENT_FILTERS)
        if index != active
    ]
    return [buttons[start : start + 2] for start in range(0, len(buttons), 2)]


def render_shop_root(view: ShopView, notice: str | None = None) -> Screen:
    """Balcão da loja: título, intro, e o bloco da Sila alquimista (sem as Coroas do jogador)."""
    if view.at_shop:
        intro = f"<i>{escape(SHOP_INTRO)}</i>"
        tagline = escape(f"— {SHOP_TAGLINE}")
        alchemist = blocks(
            SILA_ALCHEMIST_TITLE,
            f"<i>{escape(SILA_ALCHEMIST_INTRO)}</i>",
            escape(f"— {SILA_ALCHEMIST_LINE}"),
        )
    else:
        intro = f"<i>{escape(SHOP_CLOSED)}</i>"
        tagline = None
        alchemist = None
    text = blocks(_notice(notice), SHOP_TITLE, intro, tagline, alchemist)
    rows = column(
        button("🧴 Consumíveis", CB_SHOP_CONSUMABLES),
        button("⚔️ Equipamentos", "shop:e:0:0"),
        button("🧾 Vender", "shop:s:0"),
    )
    return _shop_screen(text, *rows, back_to=CB_SILA_BACK)


def render_shop_consumables(view: ShopView, notice: str | None = None) -> Screen:
    entries = shop_consumables(SHOP_REGION)
    items = []
    buttons = []
    for entry in entries:
        emoji = _emoji(entry.family)
        in_stock = view.stock.get(entry.consumable_id, 0)
        items.append(
            "\n".join(
                [
                    f"{emoji} <b>{escape(entry.name)}</b>",
                    f"📦 <b>Quantidade</b> · {mono(str(in_stock))}",
                    f"🪙 <b>Valor</b> · {mono(f'{number(entry.price)} Coroas (un.)')}",
                ]
            )
        )
        buttons.append(button(f"{emoji} {entry.name}", f"shop:bc:{entry.consumable_id}"))
    pages = page_bounds(len(entries), 0, SHOP_PAGE_SIZE)[1]
    text = blocks(
        _notice(notice),
        "🧴 <b>Consumíveis</b>",
        narrative(CONSUMABLES_INTRO),
        _page_line(0, pages),
        _inventory_line(view),
        crowns_line(view),
        "\n\n".join(items) or None,
    )
    return _shop_screen(text, *column(*buttons))


def render_shop_buy_quantity(
    view: ShopView, consumable_id: str, quantity: int = 1, notice: str | None = None
) -> Screen:
    """Compra de um consumível: a quantidade é digitada no chat (sem botões de + e -)."""
    entry = _consumable(consumable_id)
    if entry is None:
        return render_shop_consumables(view, notice)
    quantity = _clamp(quantity, 1, STACK_LIMIT)
    healing = entry.family is ConsumableFamily.HEALING
    flavor = HEALING_BUY_FLAVOR if healing else SHOP_FLAVOR.get(entry.name)
    text = blocks(
        _notice(notice),
        f"{_emoji(entry.family)} <b>{escape(entry.name)}</b>",
        narrative(flavor) if flavor else None,
        f"— {escape(HEALING_BUY_LINE)}" if healing else None,
        f"🪙 <b>Possui</b> · {mono(f'{number(view.crowns)} Coroas')}",
        "\n".join(
            [
                f"📦 <b>Quantidade</b> · {mono(str(quantity))}",
                f"🏷️ <b>Preço</b> · {mono(f'{number(entry.price)} Coroas (un.)')}",
                f"🪙 <b>Total</b> · {mono(f'{number(entry.price * quantity)} Coroas')}",
            ]
        ),
        narrative(CHAT_BUY_PROMPT),
    )
    buy = button("✅ Comprar", f"shop:bb:{consumable_id}:{quantity}")
    return _shop_screen(text, *column(buy), back_to=CB_SHOP_CONSUMABLES)


def render_shop_equipment(
    view: ShopView, page: int = 0, notice: str | None = None, filter_index: int = 0
) -> Screen:
    entries = equipment_entries(filter_index)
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
                    f"📦 <b>Quantidade</b> · {mono('1')}",
                    f"🪙 <b>Valor</b> · {mono(f'{number(entry.price)} Coroas')}",
                ]
            )
        )
        buttons.append(
            button(f"{rarity} {entry.display_name}", f"shop:be:{global_index}:{filter_index}")
        )
    filter_label = EQUIPMENT_FILTERS[filter_index].split(" ", 1)[1]
    text = blocks(
        _notice(notice),
        "⚔️ <b>Equipamentos</b>",
        narrative(EQUIPMENT_INTRO),
        _page_line(page, pages),
        field("🔎", "Filtro", filter_label),
        _inventory_line(view),
        crowns_line(view),
        "\n\n".join(lines) or None,
    )
    nav = page_nav(page, pages, lambda n: f"shop:e:{n}:{filter_index}")
    # Ordem: itens, filtros de tipo, paginação e, por último, os botões padrão.
    return _shop_screen(text, *column(*buttons), *_equipment_filter_rows(filter_index), nav)


def render_shop_equipment_detail(
    view: ShopView, index: int, notice: str | None = None, filter_index: int = 0
) -> Screen:
    """Descrição de um equipamento à venda, com Comprar (uma unidade por compra)."""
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
            f"{icon} <b>{label}</b> · {mono(value)}"
            for icon, label, value in stat_parts(contribution)
        ]
        if contribution is not None
        else []
    )
    rarity = rarity_emoji("Comum")
    flavor = SHOP_FLAVOR.get(entry.display_name)
    info = "\n".join(
        [
            f"🏷️ <b>Tipo</b> · {mono(_equipment_kind(entry))}",
            f"✨ <b>Grau</b> · {mono(roman(equipment_grade(payload['item_level'])))}",
            f"{rarity} <b>Raridade</b> · Comum",
            f"📦 <b>Quantidade</b> · {mono('1')}",
            f"🪙 <b>Preço</b> · {mono(f'{number(entry.price)} Coroas (un.)')}",
        ]
    )
    text = blocks(
        _notice(notice),
        f"{rarity} <b>{escape(entry.display_name)}</b>",
        narrative(flavor) if flavor else None,
        "\n".join(stats) or None,
        info,
    )
    buy = button("✅ Comprar", f"shop:bx:{index}:{filter_index}")
    back_to = f"shop:e:{equipment_page_of(index, filter_index)}:{filter_index}"
    return _shop_screen(text, *column(buy), back_to=back_to)


def _sellable_group(item) -> int:
    """Filtro da venda: 2 arma, 3 armadura, 4 acessório, 5 artefato (1 são os consumíveis)."""
    if item.weapon_type_id is not None:
        return 2
    if armor_class_of(slot=item.slot, template_id=item.template_id, item_name=item.name):
        return 3
    slot = parse_equipment_slot(item.slot)
    if slot is EquipmentSlot.ARTEFATO:
        return 5
    if slot is EquipmentSlot.ACESSORIO:
        return 4
    return 2


def _sellable_items(view: ShopView, filter_index: int) -> list:
    """Equipamentos vendáveis do filtro (0 = Todos; 1 = só consumíveis, nenhum equipamento)."""
    if filter_index == 0:
        return list(view.sellable_equipment)
    return [item for item in view.sellable_equipment if _sellable_group(item) == filter_index]


def render_shop_sell(
    view: ShopView, page: int = 0, notice: str | None = None, filter_index: int = 0
) -> Screen:
    """Consumíveis (por pilha) e equipamentos não equipados, a 25% do preço de referência."""
    if filter_index not in range(len(SELL_FILTERS)):
        filter_index = 0
    item_blocks = []
    item_buttons = []
    consumables = shop_consumables(SHOP_REGION) if filter_index in (0, 1) else ()
    for entry in consumables:
        owned = view.owned_consumables.get(entry.consumable_id, 0)
        unit = consumable_buyback_price(entry.consumable_id)
        if owned <= 0 or unit is None:
            continue
        emoji = _emoji(entry.family)
        item_blocks.append(
            "\n".join(
                [
                    f"{emoji} <b>{escape(entry.name)}</b>",
                    f"🏷️ <b>Tipo</b> · {mono('Consumível')}",
                    f"📦 <b>Quantidade</b> · {mono(str(owned))}",
                    f"🪙 <b>Valor</b> · {mono(f'{number(unit)} Coroas (un.)')}",
                ]
            )
        )
        item_buttons.append(button(f"{emoji} {entry.name}", f"shop:sc:{entry.consumable_id}"))
    items = _sellable_items(view, filter_index)
    page, pages, start = page_bounds(len(items), page, SHOP_PAGE_SIZE)
    for item in items[start : start + SHOP_PAGE_SIZE]:
        rarity = rarity_emoji(item.rarity)
        item_blocks.append(
            "\n".join(
                [
                    f"{rarity} <b>{escape(item.name)}</b>",
                    f"🏷️ <b>Tipo</b> · {mono(_sellable_kind(item))}",
                    f"📦 <b>Quantidade</b> · {mono('1')}",
                    f"🪙 <b>Valor</b> · {mono(f'{number(item.price)} Coroas')}",
                ]
            )
        )
        item_buttons.append(
            button(f"{rarity} {item.name}", f"shop:si:{item.item_id.hex}:{filter_index}")
        )
    if item_blocks:
        empty = None
    elif filter_index:
        empty = "Nada desse tipo para vender."
    else:
        empty = "Você não tem nada que Sila compre."
    text = blocks(
        _notice(notice),
        "🧾 <b>Vender</b>",
        escape(SELL_INTRO),
        escape(f"— {SELL_LINE}"),
        _page_line(page, pages),
        field("🔎", "Filtro", SELL_FILTERS[filter_index].split(" ", 1)[1]),
        _inventory_line(view),
        crowns_line(view),
        "\n\n".join(item_blocks) or None,
        empty,
    )
    filters = [
        button(label, f"shop:s:0:{index}")
        for index, label in enumerate(SELL_FILTERS)
        if index != filter_index
    ]
    filter_rows = [filters[i : i + 2] for i in range(0, len(filters), 2)]
    nav = page_nav(page, pages, lambda n: f"shop:s:{n}:{filter_index}")
    # Mesma ordem do Equipamento: itens, filtros, paginação e botões padrão.
    return _shop_screen(text, *column(*item_buttons), *filter_rows, nav)


def render_shop_sell_equipment(view: ShopView, item_hex: str, filter_index: int = 0) -> Screen:
    """Venda de um equipamento: abre mesmo com 1 unidade; só o botão Vender conclui."""
    item = next((i for i in view.sellable_equipment if i.item_id.hex == item_hex), None)
    if item is None:
        return render_shop_sell(view, 0, REJECTION_TEXT[ShopRejected.NOT_OWNED], filter_index)
    hexes = [i.item_id.hex for i in _sellable_items(view, filter_index)]
    page = hexes.index(item_hex) // SHOP_PAGE_SIZE if item_hex in hexes else 0
    text = blocks(
        f"{rarity_emoji(item.rarity)} <b>{escape(item.name)}</b>",
        f"— {escape(HEALING_SELL_LINE)}",
        "\n".join(
            [
                f"🏷️ <b>Tipo</b> · {mono(_sellable_kind(item))}",
                f"📦 <b>Quantidade</b> · {mono('1')}",
                f"🪙 <b>Valor</b> · {mono(f'{number(item.price)} Coroas')}",
            ]
        ),
    )
    sell = button("✅ Vender", f"shop:se:{item_hex}:{filter_index}")
    return _shop_screen(text, [sell], back_to=f"shop:s:{page}:{filter_index}")


def render_shop_sell_quantity(
    view: ShopView, consumable_id: str, quantity: int = 1, notice: str | None = None
) -> Screen:
    """Quantidade de venda de um consumível (também digitada no chat, mesmo com 1 unidade)."""
    entry = _consumable(consumable_id)
    unit = consumable_buyback_price(consumable_id)
    owned = view.owned_consumables.get(consumable_id, 0)
    if entry is None or unit is None or owned <= 0:
        return render_shop_sell(view, 0, notice)
    quantity = _clamp(quantity, 1, owned)
    healing = entry.family is ConsumableFamily.HEALING
    text = blocks(
        _notice(notice),
        f"{_emoji(entry.family)} <b>{escape(entry.name)}</b>",
        narrative(HEALING_SELL_FLAVOR) if healing else None,
        f"— {escape(HEALING_SELL_LINE)}" if healing else None,
        narrative(CHAT_SELL_PROMPT),
        "\n".join(
            [
                f"📦 <b>Quantidade</b> · {mono(str(quantity))}",
                f"🪙 <b>Valor</b> · {mono(f'{number(unit)} Coroas (un.)')}",
            ]
        ),
    )
    cid = consumable_id
    minus = button("➖", f"shop:sq:{cid}:{max(1, quantity - 1)}")
    plus = button("➕", f"shop:sq:{cid}:{min(owned, quantity + 1)}")
    sell = button("✅ Vender", f"shop:sv:{cid}:{quantity}")
    return _shop_screen(text, [minus, plus], [sell], back_to="shop:s:0")
