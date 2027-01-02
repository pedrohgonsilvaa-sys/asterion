"""Telegram rendering for Inventory and Pending read models."""

import re
from dataclasses import replace
from html import escape
from uuid import UUID

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.inventory import InventoryEntry, InventoryView
from asterion.application.inventory_capacity import capacity_label
from asterion.bot.creation_ui import Screen
from asterion.bot.item_lines import equipment_name, equipment_type_label, item_icon, rarity_emoji
from asterion.bot.ui_format import (
    CHARACTER_SKIN,
    back_home,
    keycap,
    mono,
    page_nav,
    roman,
)
from asterion.domain.consumables import ConsumableFamily, definition, grade_label
from asterion.domain.equipment_modifications import (
    EquipmentModificationError,
    enchantment_potency_for,
    rune_attributes,
    rune_potency_for,
)
from asterion.domain.item_descriptions import (
    consumable_origin,
    consumable_text,
    material_description,
    rune_description,
)
from asterion.domain.item_names import (
    consumable_emoji,
    is_enchantment_name,
    material_emoji,
    rune_attribute,
    rune_family_of,
)
from asterion.domain.recipe_items import TITLE_PREFIX, is_recipe_item_title

# Entregas, Armazém, Forja e Ofícios: até 6 itens por página.
PAGE_SIZE = 6
# v2.0: a lista do Inventário mostra até 8 itens por página (v1.31).
INVENTORY_PAGE_SIZE = 7

RARITY_ICON = {
    "Comum": "⚪",
    "Raro": "🔵",
    "Épico": "🟣",
    "Lendário": "🟠",
    "Mítico": "🔴",
    "common": "⚪",
    "rare": "🔵",
    "epic": "🟣",
    "legendary": "🟠",
    "mythic": "🔴",
}
RARITY_LABEL = {
    "comum": "Comum",
    "common": "Comum",
    "raro": "Raro",
    "rare": "Raro",
    "épico": "Épico",
    "epic": "Épico",
    "lendário": "Lendário",
    "legendary": "Lendário",
    "mítico": "Mítico",
    "mythic": "Mítico",
}

SLOT_ICON = {
    "main_hand": "🗡️",
    "2H": "🗡️",
    "off_hand": "⚔️",
    "head": "🪖",
    "torso": "🥋",
    "hands": "🧤",
    "feet": "🥾",
    "accessory": "💍",
    "artifact": "🧿",
    "Arma Principal": "🗡️",
    "Arma Secundária": "⚔️",
    "Cabeça": "🪖",
    "Torso": "🥋",
    "Mãos": "🧤",
    "Pés": "🥾",
    "Acessório": "💍",
    "Artefato": "🧿",
}
SLOT_LABEL = {
    "main_hand": "Arma Principal",
    "2H": "Arma Principal",
    "off_hand": "Arma Secundária",
    "head": "Cabeça",
    "torso": "Torso",
    "hands": "Mãos",
    "feet": "Pés",
    "accessory": "Acessório",
    "artifact": "Artefato",
    "Principal": "Arma Principal",
    "Arma Principal": "Arma Principal",
    "Secundária": "Arma Secundária",
    "Arma Secundária": "Arma Secundária",
    "Cabeça": "Cabeça",
    "Torso": "Torso",
    "Mãos": "Mãos",
    "Pés": "Pés",
    "Acessório": "Acessório",
    "Artefato": "Artefato",
}

MATERIAL_META = {
    "material.dungeon_key": ("🗝️", "Chave"),
    "material.oficio.liga_temperada": ("🔩", "Componente de Ofício"),
    "material.oficio.tira_curtida": ("🎗️", "Componente de Ofício"),
    "material.oficio.vidro_lapidado": ("🔍", "Componente de Ofício"),
    "material.oficio.selo_runico": ("🔖", "Componente de Ofício"),
    "material.oficio.banho_alquimico": ("🛁", "Componente de Ofício"),
    "material.confins.ferro_baliza": ("⛏️", "Metal · Grau VI"),
    "material.confins.couro_marcha": ("🐾", "Couro · Grau VI"),
    "material.confins.musgo_limiar": ("🌿", "Reagente · Grau VI"),
    "material.confins.po_referencia": ("✨", "Essência · Grau VI"),
    "material.tdo.catalisador_elite_vi": ("⚗️", "Recurso Especial · Grau VI"),
    "material.tdo.fragmento_aprimoramento_vi": ("🪨", "Recurso Especial · Grau VI"),
    "material.tdo.ferro_de_fuligem": ("🧲", "Metal · Grau I"),
    "material.tdo.couro_escoriado": ("🐾", "Couro · Grau I"),
    "material.tdo.erva_cinzenta": ("🌿", "Reagente · Grau I"),
    "material.tdo.residuo_ocaso": ("🫧", "Essência · Grau I"),
    "material.tdo.catalisador_elite_i": ("⚗️", "Recurso Especial · Grau I"),
    "material.tdo.fragmento_aprimoramento_i": ("🪨", "Recurso Especial · Grau I"),
    "material.tdo.nucleo_vigia_partido": ("💠", "Núcleo de Chefe"),
}

# v1.4: o cartão do Consumível mostra só Grau, Quantidade, Uso e Tipo; efeito e alvo ficam
# na descrição. Só o Vigor se usa fora de combate.
CONSUMABLE_USE_LINES = {
    family: "🌙 Uso · Fora de Combate"
    for family in ("vigor", "belt_upgrade", "vigor_upgrade", "elixir")
}
COMBAT_USE_LINE = "⚔️ Uso · Combate"


def marked_html(text: str) -> str:
    """Escapa o texto e troca ``**trecho**`` por negrito (``<b>``)."""
    parts = escape(text).split("**")
    return "".join(f"<b>{part}</b>" if index % 2 else part for index, part in enumerate(parts))


def rarity_label(entry: InventoryEntry) -> str:
    if not entry.rarity:
        return ""
    label = RARITY_LABEL.get(entry.rarity.casefold())
    if label is None:
        return "⚪ Equipamento"
    return f"{RARITY_ICON[label]} {label}"


def page_slice(
    entries: tuple, page: int, size: int = PAGE_SIZE
) -> tuple[int, int, int, tuple]:
    """Clamp the page so a stale button still lands on a page that exists."""

    pages = max(1, -(-len(entries) // size))
    page = min(max(page, 0), pages - 1)
    start = page * size
    return page, pages, start, entries[start : start + size]


def page_line(page: int, pages: int) -> list[str]:
    return [_field("📄", "Página", f"{page + 1}/{pages}")] if pages > 1 else []


def page_buttons(page: int, pages: int, prefix: str) -> list[list[InlineKeyboardButton]]:
    row = []
    if page > 0:
        row.append(InlineKeyboardButton(text="← Anterior", callback_data=f"{prefix}:{page - 1}"))
    if page < pages - 1:
        row.append(InlineKeyboardButton(text="Próxima →", callback_data=f"{prefix}:{page + 1}"))
    return [row] if row else []

# UI aprovada (Inventário, Entregas Pendentes e Armazém).
INVENTORY_TITLE = "💼 Inventário"
INVENTORY_TEXT = (
    "Tudo o que você leva pela estrada ocupa um espaço. A bolsa tem um fundo, e cada "
    "espaço ocupado é uma escolha: o que você precisa agora ou o que pode fazer falta "
    "quando a estrada cobrar seu preço."
)
# Filtro vazio: um parágrafo só, em itálico e sem emoji.
EMPTY_FILTER_WARNINGS = {
    "all": "Sua bolsa está vazia. O que você encontrar pela estrada aparece aqui.",
    "equipment": "Você não carrega nenhum Equipamento fora do corpo.",
    "consumables": "Você não carrega nenhum Consumível agora.",
    "materials": "Você não carrega nenhum Material agora.",
    "runes": "Você não carrega nenhuma Runa agora.",
    "enchantments": "Você não carrega nenhum Encantamento agora.",
    "recipes": "Você não carrega nenhuma Receita agora.",
}
PENDING_TITLE = "📦 Entregas Pendentes"
PENDING_TEXT = (
    "Itens recebidos durante a jornada permanecem aqui quando não podem ser enviados "
    "diretamente para o inventário."
)
PENDING_EMPTY_TEXT = (
    "Não há entregas aguardando recebimento. Quando um item não puder ser enviado "
    "diretamente ao inventário, ele aparecerá aqui."
)
FILTER_LABELS = {
    "all": "Todos",
    "equipment": "Equipamentos",
    "consumables": "Consumíveis",
    "materials": "Materiais",
    "runes": "Runas",
    "enchantments": "Encantamentos",
    "recipes": "Receitas",
}
# MD 02: o filtro ativo não tem botão; os demais ficam em duas colunas, na ordem abaixo.
# Retornar do detalhe de um item: volta ao último filtro escolhido pelo jogador.
INVENTORY_BACK = "inventory:back"

# ``category`` identifica o filtro; Entregas e Armazém são acessos, nunca o filtro ativo.
FILTER_BUTTONS = (
    ("all", "📋 Todos", "inventory:category:all"),
    ("equipment", "🛡️ Equipamentos", "inventory:category:equipment"),
    ("consumables", "🧪 Consumíveis", "inventory:category:consumables"),
    ("materials", "🧱 Materiais", "inventory:category:materials"),
    ("runes", "🔷 Runas", "inventory:category:runes"),
    ("enchantments", "✨ Encantamentos", "inventory:category:enchantments"),
    ("recipes", "📖 Receitas", "inventory:category:recipes"),
    (None, "👝 Cinto de Frascos", "belt:root"),
    (None, "📦 Entregas", "pending:root"),
    (None, "🗄️ Armazém", "warehouse:root"),
)


def filter_rows(active: str) -> list[list[InlineKeyboardButton]]:
    """Filtros ativos ficam de fora, em duas colunas; Cinto sozinho; Entregas e Armazém juntos."""
    filters = [
        InlineKeyboardButton(text=text, callback_data=data)
        for category, text, data in FILTER_BUTTONS
        if category is not None and category != active
    ]
    belt, *accesses = [
        InlineKeyboardButton(text=text, callback_data=data)
        for category, text, data in FILTER_BUTTONS
        if category is None
    ]
    rows = [filters[start : start + 2] for start in range(0, len(filters), 2)]
    return [*rows, [belt], accesses]


def _entry_icon(entry: InventoryEntry) -> str:
    if entry.kind == "equipment":
        return rarity_emoji(entry.rarity)
    return item_icon(entry)


def _entry_name(entry: InventoryEntry) -> str:
    payload = entry.payload or {}
    if entry.kind == "equipment":
        return equipment_name(entry.title, int(payload.get("enhancement", 0) or 0))
    # O mesmo Encantamento existe em seis Graus: o Grau distingue os botões.
    if entry.kind == "rune" and entry.grade and is_enchantment_name(entry.title):
        return f"{entry.title} {roman(int(entry.grade))}"
    if entry.kind == "rune" and is_recipe_item_title(entry.title):
        return _recipe_name(entry.title)
    return entry.title


def item_line(
    entry: InventoryEntry,
    *,
    blocked: bool = False,
    with_type: bool = False,
    character_level: int | None = None,
    attributes: bool = True,
) -> str:
    """Bloco de um item no Inventário, nas Entregas e no Armazém (mesmo formato).

    ``⚪️ **Adaga**``, linhas de detalhe (Grau, Região, atributos) e, por último,
    ``📦 **Quantidade** · `×1` ``.
    """
    # Receita: o tipo vai na linha 📖 abaixo, então o nome não leva "(Receita)".
    if entry.kind == "blocked_delivery":
        # Entrega bloqueada: a ficha segue o tipo real do item guardado no pedido.
        entry = replace(entry, kind=(entry.payload or {}).get("delivery_kind", entry.kind))
    is_recipe = entry.kind == "rune" and is_recipe_item_title(entry.title)
    name = escape(entry.title.removeprefix(TITLE_PREFIX) if is_recipe else _entry_name(entry))
    warning = "⚠️ " if blocked else ""
    head = f"{warning}{_entry_icon(entry)} <b>{name}</b>"
    quantity = _field("📦", "Quantidade", f"{entry.quantity}")
    type_part = (type_line(entry),) if with_type else ()
    extra = item_extra_lines(entry, character_level, attributes=attributes)
    return "\n".join((head, *extra, quantity, *type_part))


def inventory_line(
    entry: InventoryEntry, *, with_type: bool = False, character_level: int | None = None
) -> str:
    # Na lista do Inventário os atributos saem: ficam Nível, Quantidade e Tipo.
    return item_line(
        entry, with_type=with_type, character_level=character_level, attributes=False
    )


def inventory_item_buttons(
    entries: tuple[InventoryEntry, ...],
) -> list[list[InlineKeyboardButton]]:
    """Um botão por item, com o nome do item (MD 02)."""
    return [
        [
            InlineKeyboardButton(
                text=f"{_entry_icon(entry)} {_entry_name(entry)}",
                callback_data=select_callback(entry) or "noop",
            )
        ]
        for entry in entries
    ]


# Descrições de Material fora da lista aprovada (``approved_texts``); sem descrição, a linha
# não aparece. A lista aprovada já cobre todos os Materiais atuais.
MATERIAL_DESCRIPTIONS: dict[str, str] = {}
# Marca no callback de Guardar aberto pelo detalhe do item: Cancelar e Retornar da
# confirmação voltam ao detalhe (decisão do autor 2026-11-28).
FROM_ITEM_DETAIL = "i"


def _field(emoji: str, label: str, value) -> str:
    return f"{emoji} <b>{escape(label)}</b> · <code>{escape(str(value))}</code>"


# v3.0: um único emoji de Tipo para todos os itens (o ✨ é do Grau e conflitava).
TYPE_EMOJI = "🏷️"
KIND_TYPE_LABELS = {"consumable": "Consumível", "material": "Material"}


def entry_type_label(entry) -> str:
    """Nome do Tipo do item para a linha 🏷️ Tipo (Equipamento, Consumível, Runa...)."""
    if entry.kind == "rune":
        if is_recipe_item_title(entry.title):
            return "Receita"
        return "Encantamento" if is_enchantment_name(entry.title) else "Runa"
    if entry.kind == "equipment":
        return _equipment_type(entry)
    return KIND_TYPE_LABELS.get(entry.kind, "Item")


def _equipment_type(entry) -> str:
    """Inventário entrega ``slot``/``payload``; o Mercado entrega o ``snapshot``."""
    snapshot = getattr(entry, "snapshot", None) or {}
    slot = getattr(entry, "slot", None) or snapshot.get("slot")
    payload = getattr(entry, "payload", None) or snapshot.get("payload") or {}
    return equipment_type_label(
        slot=slot,
        template_id=payload.get("template_id"),
        name=payload.get("item_name") or entry.title,
        payload=payload,
    )


def type_line(entry) -> str:
    """v1.0: linha 🏷️ Tipo · (tipo do item), em todos os filtros."""
    return _field(TYPE_EMOJI, "Tipo", entry_type_label(entry))

_ROMAN_REGION_ORDER = ("i", "ii", "iii", "iv", "v", "vi")


def _region_by_prefix() -> dict[str, str]:
    from asterion.application import knowledge_catalog as kc

    return {
        "tdo": kc.TDO_REGION_LABEL,
        "vde": kc.VDE_REGION_LABEL,
        "nareth": kc.NARETH_REGION_LABEL,
        "varzeas": kc.VARZEAS_REGION_LABEL,
        "altos": kc.ALTOS_REGION_LABEL,
        "confins": kc.CONFINS_REGION_LABEL,
    }


def material_region(key: str) -> tuple[str, str] | None:
    """(emoji, nome) da Região do Material; ``None`` se a origem não for regional."""
    from asterion.domain.flagelos import REGIONS

    parts = key.split(".")
    if len(parts) != 3 or parts[0] != "material":
        return None
    prefix, stem = parts[1], parts[2]
    if prefix == "flagelo":
        for region in REGIONS:
            if region.flagelo.fragment_material_id == key:
                # O emoji é o da própria Região no jogo (o do Flagelo é outro).
                for label in _region_by_prefix().values():
                    head, _, name = label.partition(" ")
                    if name.split(" · Nv.")[0] == region.region:
                        return head, region.region
                return region.emoji, region.region
        return None
    labels = _region_by_prefix()
    # Os Catalisadores e Pós de Têmpera dos Graus altos usam o prefixo ``tdo``: a Região
    # vem do numeral romano do fim do nome.
    tail = stem.rsplit("_", 1)[-1]
    if stem.startswith(("catalisador_elite_", "fragmento_aprimoramento_")) and (
        tail in _ROMAN_REGION_ORDER
    ):
        prefix = tuple(labels)[_ROMAN_REGION_ORDER.index(tail)]
    label = labels.get(prefix)
    if label is None:
        return None
    head, _, name = label.partition(" ")
    return head, name.split(" · Nv.")[0]


def _display_potency(potency: str) -> str:
    """``2.00 p.p.`` → ``2,00%``: pontos percentuais aparecem sempre como ``%``."""
    return potency.replace(" p.p.", "%").replace(".", ",", 1)


def _recipe_name(title: str) -> str:
    """``Receita: Guarda da Raiz Tensa`` → ``Guarda da Raiz Tensa`` (sem "(Receita)")."""
    from asterion.domain.recipe_items import TITLE_PREFIX

    return title.removeprefix(TITLE_PREFIX)


def _recipe_profession(entry: InventoryEntry) -> tuple[str, str] | None:
    from asterion.domain.professions import PROFESSION_BY_ID
    from asterion.domain.recipe_items import recipe_for_item_title

    recipe = recipe_for_item_title(entry.title) if is_recipe_item_title(entry.title) else None
    if recipe is None or recipe.profession_id not in PROFESSION_BY_ID:
        return None
    profession = PROFESSION_BY_ID[recipe.profession_id]
    return profession.emoji, profession.name


def item_extra_lines(
    entry: InventoryEntry, character_level: int | None = None, *, attributes: bool = True
) -> list[str]:
    """Linhas sob o nome do item na lista: atributos, Nível, Grau, Região, Ofício (v3.0)."""
    from asterion.bot.item_lines import (
        consumable_level,
        contribution_from_payload,
        level_line,
        passive_text,
        stat_parts,
    )

    if entry.kind == "equipment":
        contribution = contribution_from_payload(
            item_id=entry.key, slot=entry.slot, item_level=entry.item_level,
            rarity=entry.rarity, payload=entry.payload,
        )  # fmt: skip
        level = level_line(entry.item_level, character_level)
        stats = stat_parts(contribution, attack_icon="🗡️") if contribution is not None else []
        passive = passive_text(
            item_id=entry.key, slot=entry.slot, rarity=entry.rarity, payload=entry.payload
        )
        return [
            *(_field(icon, label, value) for icon, label, value in stats if attributes),
            *([level] if level else []),
            *([passive] if passive else []),
        ]
    if entry.kind == "consumable":
        # Pendente e Armazém guardam o id da linha; o do Consumível vem no payload.
        level = level_line(
            consumable_level((entry.payload or {}).get("consumable_id") or entry.key),
            character_level,
        )
        grade = [_field("✨", "Grau", roman(int(entry.grade)))] if entry.grade else []
        return [*grade, *([level] if level else [])]
    if entry.kind == "material":
        # Pendente e Armazém guardam o id da linha; a Região vem do id do Material.
        region = material_region((entry.payload or {}).get("material_id") or entry.key)
        # v3.5: só o emoji e o nome da Região, sem a palavra "Região".
        return [f"{region[0]} {mono(region[1])}"] if region else []
    if entry.kind == "rune":
        if is_recipe_item_title(entry.title):
            profession = _recipe_profession(entry)
            return [_field("📖", "Receita", profession[1])] if profession else []
        effect = rune_effect_line(entry)
        return [effect] if effect else []
    return []


def _blocks(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def material_grade(entry: InventoryEntry) -> str | None:
    _, meta = MATERIAL_META.get(entry.key, ("🧱", "Material"))
    marker = "Grau "
    return meta.split(marker, 1)[1] if marker in meta else None


def material_source(entry: InventoryEntry) -> str | None:
    source = (entry.payload or {}).get("warehouse_source_id")
    return str(source).replace("-", "") if source else None


def _hex(value: str) -> str:
    return str(value).replace("-", "")


def select_callback(entry: InventoryEntry, page: int = 0) -> str | None:
    """Ação do botão numérico de um item do Inventário (detalhe do próprio item)."""
    if entry.kind == "equipment":
        try:
            return f"eq:v:{UUID(entry.key).hex}"
        except (ValueError, TypeError, AttributeError):
            return None
    if entry.kind == "consumable" and entry.payload is not None:
        return f"inventory:consumable:{entry.key}"
    if entry.kind == "material" and (source := material_source(entry)):
        return f"inventory:material:{source}:{page}"
    if entry.kind == "rune" and (source := material_source(entry)):
        return f"inventory:rune:{source}"
    return None


def name_button(entry: InventoryEntry, callback: str | None) -> InlineKeyboardButton:
    """Botão com o nome do item (sem número), como no Inventário."""
    return InlineKeyboardButton(
        text=f"{_entry_icon(entry)} {_entry_name(entry)}", callback_data=callback or "noop"
    )


def numbered_buttons(callbacks: list[str | None]) -> list[InlineKeyboardButton]:
    """Um botão ``1️⃣``, ``2️⃣``… por item da página, na mesma ordem da lista."""
    return [
        InlineKeyboardButton(text=keycap(position), callback_data=callback or "noop")
        for position, callback in enumerate(callbacks, start=1)
    ]


def render_item_list(
    entries: tuple,
    *,
    blocked: list[bool] | None = None,
    character_level: int | None = None,
) -> str:
    """Itens da página sem número, um bloco por item, separados por uma linha em branco."""
    return "\n\n".join(
        item_line(
            entry,
            blocked=bool(blocked and blocked[position - 1]),
            character_level=character_level,
        )
        for position, entry in enumerate(entries, start=1)
    )

def render_material_detail(entry: InventoryEntry, page: int = 0) -> Screen:
    """Detalhe do Material (§6): Grau, Quantidade, Tipo e Vínculo; ação Guardar."""
    icon = material_emoji(entry.title, MATERIAL_META.get(entry.key, ("🧱", ""))[0])
    description = material_description(entry.key) or MATERIAL_DESCRIPTIONS.get(entry.key)
    grade = material_grade(entry)
    # Grau, Quantidade, Tipo e Vínculo ficam juntos, sem linha em branco entre eles (v1.4).
    details = [
        *([_field("✨", "Grau", grade)] if grade else []),
        _field("📦", "Quantidade", f"{entry.quantity}"),
        _field(TYPE_EMOJI, "Tipo", "Material"),
        *([_field("🔗", "Vínculo", "Vinculado")] if entry.bound else []),
    ]
    rows = []
    if source := material_source(entry):
        rows.append(
            [
                InlineKeyboardButton(
                    text="📥 Guardar",
                    callback_data=f"warehouse:deposit:material:{source}:{FROM_ITEM_DETAIL}",
                ),
                discard_button("material", source),
            ]
        )
    rows.extend(back_home(INVENTORY_BACK))
    return Screen(
        _blocks(
            f"{icon} <b>{escape(entry.title)}</b>",
            f"<i>{escape(description)}</i>" if description else None,
            "\n".join(details),
        ),
        CHARACTER_SKIN,
        InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
    )


def render_inventory(
    view: InventoryView, page: int = 0, *, back: str = INVENTORY_BACK
) -> Screen:
    if view.kind == "inventory_category":
        return _render_listing(view, page)
    if view.kind == "inventory_consumable_detail" and view.entries:
        return _render_consumable_detail(view, back)
    return render_pending(view, page)


def _render_listing(view: InventoryView, page: int) -> Screen:
    category = view.category if view.category in FILTER_LABELS else "all"
    page, pages, start, entries = page_slice(view.entries, page, INVENTORY_PAGE_SIZE)
    listing = (
        "\n\n".join(
            inventory_line(entry, with_type=True, character_level=view.character_level)
            for entry in entries
        )
        if entries
        else f"<i>{escape(EMPTY_FILTER_WARNINGS[category])}</i>"
    )
    # v2.12: linha em branco entre a Página e o Filtro/Espaço.
    header = "\n\n".join(
        (
            *page_line(page, pages),
            "\n".join(
                (
                    _field("🔎", "Filtro", FILTER_LABELS[category]),
                    _field("🗳️", "Espaço", f"{view.used_slots}/{capacity_label(view.capacity)}"),
                )
            ),
        )
    )
    rows = inventory_item_buttons(entries)
    rows.extend(filter_rows(category))
    rows.append(page_nav(page, pages, lambda target: f"inventory:category:{category}:{target}"))
    rows.extend(back_home("character:root"))
    return Screen(
        _blocks(
            f"<b>{INVENTORY_TITLE}</b>", f"<i>{escape(INVENTORY_TEXT)}</i>", header, listing
        ),
        CHARACTER_SKIN,
        InlineKeyboardMarkup(inline_keyboard=[row for row in rows if row]),
        parse_mode="HTML",
    )


def _pending_callback(entry: InventoryEntry) -> str:
    """Linha pendente: um item resgata direto; um grupo empilhado resgata todas as suas linhas."""
    if entry.kind == "blocked_delivery":
        return "pending:retry"
    group = int((entry.payload or {}).get("group_rows", 1))
    prefix = "pending:claimg" if group > 1 else "pending:claim"
    return f"{prefix}:{_hex(entry.key)}"


def render_pending(view: InventoryView, page: int = 0) -> Screen:
    """Entregas Pendentes: mesma convenção do Inventário, sem filtros."""
    page, pages, start, entries = page_slice(view.entries, page)
    blocked = [entry.kind == "blocked_delivery" for entry in entries]
    listing = (
        render_item_list(entries, blocked=blocked, character_level=view.character_level)
        if entries
        else f"<i>{escape(PENDING_EMPTY_TEXT)}</i>"
    )
    header = "\n".join(
        (_field("🗳️", "Espaço", f"{view.pending_count}/{view.pending_capacity}"), *page_line(page, pages))  # noqa: E501
    )
    callbacks = [_pending_callback(entry) for entry in entries]
    rows = [[name_button(entry, cb)] for entry, cb in zip(entries, callbacks, strict=True)]
    rows.append(page_nav(page, pages, lambda target: f"pending:root:{target}"))
    rows.append([InlineKeyboardButton(text="↩️ Retornar", callback_data="inventory:root")])
    waiting = (
        f"⚠️ <b>Entregas aguardando espaço</b> · <code>{view.blocked_delivery_count}</code>"
        if view.blocked_delivery_count
        else None
    )
    return Screen(
        _blocks(
            f"<b>{PENDING_TITLE}</b>", f"<i>{escape(PENDING_TEXT)}</i>", header, waiting, listing
        ),
        CHARACTER_SKIN,
        InlineKeyboardMarkup(inline_keyboard=[row for row in rows if row]),
        parse_mode="HTML",
    )


def rune_effect_line(entry: InventoryEntry) -> str | None:
    """``⚔️ ATQ · +0,45%``: o valor da raridade da própria Runa (v1.4); Runa Dupla, duas linhas."""
    from asterion.bot.item_lines import COMPONENT_STATS, rarity_name

    attribute = rune_attribute(entry.title)
    shown = rarity_name(entry.rarity) or ""
    rarity = {
        "Comum": "Comum", "Raro": "Rara", "Épico": "Épica",
        "Lendário": "Lendária", "Mítico": "Mítica",
    }.get(shown)
    if attribute is None or rarity is None or not entry.grade:
        return None
    try:
        if is_enchantment_name(entry.title):
            attributes = [attribute]
            potency = enchantment_potency_for(entry.title, shown, int(entry.grade))
        else:
            family = rune_family_of(entry.title, int(entry.grade))
            if family is None:
                return None
            attributes = rune_attributes(family, int(entry.grade))
            potency = rune_potency_for(family, rarity, int(entry.grade))
    except (EquipmentModificationError, ValueError):
        return None
    return "\n".join(
        _field(*COMPONENT_STATS.get(name, ("✨", name)), "+" + _display_potency(value))
        for name, value in zip(attributes, potency.split(" + "), strict=True)
    )


def _recipe_detail_lines(entry: InventoryEntry) -> list[str]:
    """Receita: o Ofício que a exige, o que ela ensina e o nível de Ofício necessário."""
    from asterion.domain.recipe_items import recipe_for_item_title

    if not is_recipe_item_title(entry.title):
        return []
    recipe = recipe_for_item_title(entry.title)
    if recipe is None:
        return []
    lines = []
    if profession := _recipe_profession(entry):
        lines.append(_field(profession[0], "Ofício", profession[1]))
    lines.append(_field("📖", "Ensina", recipe.output_name or recipe.name))
    lines.append(_field("📈", "Nível do Ofício", recipe.required_level))
    return lines


def render_rune_detail(entry: InventoryEntry) -> Screen:
    """Detalhe mínimo da Runa (sem ação de Forja): nome, raridade, Grau e quantidade."""
    from asterion.bot.item_lines import rarity_emoji, rarity_name

    effect = rune_effect_line(entry)
    recipe_lines = _recipe_detail_lines(entry)
    shown_title = _recipe_name(entry.title) if is_recipe_item_title(entry.title) else entry.title
    fields = [
        *([_field("✨", "Grau", roman(int(entry.grade)))] if entry.grade else []),
        _field(rarity_emoji(entry.rarity), "Raridade", rarity_name(entry.rarity) or "Comum"),
        _field("📦", "Quantidade", f"{entry.quantity}"),
        *([_field(TYPE_EMOJI, "Tipo", "Encantamento")] if is_enchantment_name(entry.title) else []),
        *([_field(TYPE_EMOJI, "Tipo", "Receita")] if is_recipe_item_title(entry.title) else []),
        *recipe_lines,
        *([_field("🔗", "Vínculo", "Vinculado")] if entry.bound else []),
    ]
    rows = back_home(INVENTORY_BACK)
    if is_recipe_item_title(entry.title) and (source := material_source(entry)):
        rows.insert(
            0, [InlineKeyboardButton(text="📖 Aprender", callback_data=f"inventory:learn:{source}")]
        )
    return Screen(
        _blocks(
            f"{rarity_emoji(entry.rarity)} <b>{escape(shown_title)}</b>",
            f"<i>{escape(rune_description(entry.title))}</i>",
            effect,
            "\n".join(fields),
        ),
        CHARACTER_SKIN,
        InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
    )


_CONSUMABLE_FIELD = re.compile(r"^(\S+) ([^·]+?) · (.+)$")


def _consumable_effect_line(line: str) -> str:
    """``❤️ Cura · 22% HP Máximo`` → ``❤️ <b>Cura</b> · <code>22% HP Máximo</code>``."""
    match = _CONSUMABLE_FIELD.match(line)
    if match is None:
        return escape(line)
    emoji, label, value = match.groups()
    return _field(emoji, label, value)


def _render_consumable_detail(view: InventoryView, back: str = INVENTORY_BACK) -> Screen:
    entry = view.entries[0]
    family = (entry.payload or {}).get("family", "")
    grade = grade_label(entry.grade) if entry.grade is not None else "?"
    from asterion.bot.item_lines import consumable_level, level_line, rarity_emoji
    from asterion.domain.consumables import definition

    item = definition(entry.key or "")
    # Os frascos antigos são todos Comuns: só as raridades acima disso aparecem.
    rarity = item.rarity if item is not None and item.rarity != "Comum" else None
    description = consumable_text(entry.key, marked=True)
    if description and (origin := consumable_origin(entry.key)):
        description = f"{description} {origin}"
    rows = []
    if family == "vigor" and entry.quantity > 0:
        rows.append(
            [
                InlineKeyboardButton(
                    text="✅ Usar",
                    callback_data=f"consumable:vigor:{entry.key}",
                )
            ]
        )
    from_inventory = back == INVENTORY_BACK  # aberta pelo Cinto, a ficha só volta para ele
    # Melhorias mostram o botão mesmo bloqueadas: o pop-up explica o item e o motivo.
    upgrade = family in ("belt_upgrade", "vigor_upgrade")
    if (view.upgrade_usable or upgrade) and entry.quantity > 0:
        use = f"consumable:use:{entry.key}"
        rows.append([InlineKeyboardButton(text="✅ Usar", callback_data=use)])
    if from_inventory and family not in CONSUMABLE_USE_LINES:
        rows.append([InlineKeyboardButton(text="👝 Cinto de Frascos", callback_data="belt:root")])
    if from_inventory and (stack_id := material_source(entry)):
        rows.append([discard_button("consumable", stack_id)])
    rows.extend(back_home(back))
    # v1.4: efeito e alvo vivem só na descrição (efeito em negrito); o cartão traz
    # Grau, Quantidade, Uso e Tipo.
    usage = [_consumable_effect_line(CONSUMABLE_USE_LINES.get(family, COMBAT_USE_LINE))]
    # Poção e Odre: o limite do dia fica em bloco próprio, logo abaixo da descrição.
    limit_first = family in ("vigor", "vigor_upgrade")
    # Na ficha o Odre vai sem o número da Poção; a linha do limite já diz o salto.
    title = entry.title.split(" (")[0] if family == "vigor_upgrade" else entry.title
    return Screen(
        _blocks(
            f"{consumable_emoji(entry.title)} <b>{escape(title)}</b>",
            f"<i>{marked_html(description)}</i>" if description else None,
            view.daily_line if limit_first else None,
            "\n".join(
                (
                    level_line(consumable_level(entry.key), view.character_level) or "",
                    _field("✨", "Grau", grade),
                    *([_field(rarity_emoji(rarity), "Raridade", rarity)] if rarity else []),
                    _field("📦", "Quantidade", f"{entry.quantity}"),
                    *([_field("🎒", "Cinto", f"{view.on_belt}")] if view.on_belt else []),
                    *([view.daily_line] if view.daily_line and not limit_first else []),
                    *usage,
                    _field(TYPE_EMOJI, "Tipo", "Consumível"),
                )
            ),
        ),
        CHARACTER_SKIN,
        InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
    )


_VIGOR_PROBLEMS = {
    "level": "Seu nível ainda não alcança esta Poção.",
    "busy": "Termine a luta ou a atividade antes de usar.",
    "limit": "Você já bebeu o limite de hoje. Renova às 06:00.",
    "full": "Seu Vigor já está cheio.",
}
_UPGRADE_PROBLEMS = {
    "done": "Você já tem essa melhoria.",
    "order": "As melhorias abrem em ordem. Use a anterior primeiro.",
    "level": "Seu nível ainda não alcança esta melhoria.",
    "busy": "Termine a luta ou a atividade antes de usar.",
}


def vigor_potion_notice(value: int | None, problem: str, maximum: int | None) -> str:
    """Pop-up do botão Usar da Poção de Vigor."""
    if value is None:
        return f"❌ {_VIGOR_PROBLEMS.get(problem, 'Item indisponível.')}"
    return f"⚡ Vigor recuperado ({value}/{maximum})."


def upgrade_notice(item_id: str, result: str) -> str:
    """Pop-up do Odre de Vigor e do Frasco Reforçado."""
    if result != "used":
        return f"❌ {_UPGRADE_PROBLEMS.get(result, 'Item indisponível.')}"
    item = definition(item_id)
    if item is not None and item.family is ConsumableFamily.VIGOR_UPGRADE:
        return f"🏺 Limite Diário agora é {item.step} Poções de Vigor."
    return "🎒 Novo espaço aberto no Cinto."


def discard_button(kind: str, item_hex: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text="🗑️ Descartar", callback_data=f"discard:ask:{kind}:{item_hex}")


def _item_detail_callback(kind: str, item_hex: str) -> str:
    if kind == "material":
        return f"inventory:material:{item_hex}"
    return "inventory:category:consumables"


def render_discard_confirm(view) -> Screen:
    """Confirmação de descarte, no mesmo padrão das telas de confirmação do Inventário."""
    item_hex = view.item_id.hex
    fields = [
        _field("🎒", "Item", view.title),
        _field("📦", "Quantidade", f"{view.quantity}"),
        _field("💼", "Inventário", f"{view.inventory_used}/{capacity_label(view.inventory_capacity)}"),  # noqa: E501
        _field("🗄️", "Armazém", f"{view.warehouse_used}/{view.warehouse_capacity}"),
    ]
    if getattr(view, "equipped", False):
        fields.append("🔓 <b>Desequipar</b> · será retirado de Equipamentos antes do descarte")
    back = _item_detail_callback(view.kind, item_hex)
    rows = [
        [
            InlineKeyboardButton(
                text="✅ Confirmar",
                callback_data=f"discard:ok:{view.kind}:{item_hex}:{view.quantity}",
            ),
            InlineKeyboardButton(text="❌ Cancelar", callback_data=back),
        ],
        [InlineKeyboardButton(text="↩️ Retornar", callback_data=back)],
    ]
    return Screen(
        _blocks(
            "🗑️ <b>Confirmar Descarte</b>",
            "<i>O item será removido do inventário e não poderá ser recuperado. "
            "Ele não vai para o Armazém.</i>",
            "\n".join(fields),
        ),
        CHARACTER_SKIN,
        InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
    )
