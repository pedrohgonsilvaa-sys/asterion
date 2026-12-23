"""Telas de Ofícios: Edran, o Mestre das Mãos (ASTERION_OFICIOS_FLUXO_COMPLETO.md).

Os textos, botões e emojis seguem o arquivo de fluxo aprovado. Bloqueios (local, atividade,
Coroas, Receita indisponível) não ganham linha na tela: viram pop-up ao tocar o botão.
"""

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.crafting import (
    CraftPreviewView,
    IngredientPreview,
    RecipeView,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.inventory_ui import page_buttons, page_slice
from asterion.bot.item_lines import rarity_emoji
from asterion.bot.recipe_texts import RECIPE_TEXTS
from asterion.bot.ui_format import HOME_CALLBACK, mono
from asterion.domain.approved_texts import RUNE_EMOJI_BY_NAME
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.equipment_modifications import displayed_potency, enchantment_potency_for
from asterion.domain.item_descriptions import (
    CONSUMABLE_DESCRIPTIONS,
    equipment_description,
    rune_description,
)
from asterion.domain.item_names import material_emoji, rune_attribute
from asterion.domain.professions import (
    PROFESSION_BY_ID,
    PROFESSION_IDS,
    RECIPE_DEFINITIONS,
    RecipeDefinition,
)
from asterion.domain.road import rune_potency

RETURN = "↩️ Retornar"
# Ofícios fica no Refúgio do Ocaso (Contrato Mestre de Telas UI v1.0.0 §7).
EXIT_CALLBACK = "refuge:local"

# Ícone da Receita na lista e no detalhe. ⚔️/🛡️/🧤/🧶 vêm do arquivo de fluxo; os demais
# seguem os ícones de slot do Inventário.
_RECIPE_SLOT_ICON = {
    "Principal": "⚔️",
    "2H": "⚔️",
    "Secundária": "⚔️",
    "Torso": "🛡️",
    "Mãos": "🧤",
    "Cabeça": "🪖",
    "Pés": "🥾",
    "Acessório": "💍",
    "Artefato": "🧿",
}
_RECIPE_KIND_ICON = {"enchantment": "🧶", "rune": "🔷", "consumable": "🧪"}

# Filtros da lista de Receitas: "all" ou o índice do Ofício em PROFESSION_IDS.
FILTER_ALL = "all"


def _button(label: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=label, callback_data=callback)


def _markup(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _money(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _code(value: str) -> str:
    return f"<code>{escape(value)}</code>"


def _profession_label(profession_id: str) -> str:
    item = PROFESSION_BY_ID[profession_id]
    return f"{item.emoji} {item.name}"


def _npc_line(line: str) -> str:
    """Fala (começa com "— ") em itálico, como nas telas de Receitas."""
    if line.startswith("— "):
        return f"<i>{line}</i>"
    return line


def _screen(lines: list[str], rows, image_key: str = "character") -> Screen:
    text = "\n".join(_npc_line(line) for line in lines)
    return Screen(text, image_key, _markup(rows), parse_mode="HTML")


def _index(profession_id: str) -> int:
    return PROFESSION_IDS.index(profession_id)




# --- Entrada -------------------------------------------------------------------------------






# --- Primeiro acesso: escolha ----------------------------------------------------------------


















# --- Hub -------------------------------------------------------------------------------------




# --- Receitas --------------------------------------------------------------------------------


def recipe_icon(recipe: RecipeDefinition) -> str:
    if recipe.output_kind == "equipment":
        return _RECIPE_SLOT_ICON.get(recipe.output_slot or "", "⚔️")
    return _RECIPE_KIND_ICON.get(recipe.output_kind, "📜")


def _recipe_icon_rarity(recipe: RecipeDefinition) -> str:
    """Emoji de raridade da Receita (⚪️ Comum etc.); sem raridade, o ícone do tipo."""
    return rarity_emoji(recipe.rarity) if recipe.rarity else recipe_icon(recipe)


def _recipe_entry(recipe: RecipeDefinition) -> str:
    _description, tipo = RECIPE_TEXTS.get(recipe.name, ("", ""))
    rows = [f"<b>{_recipe_icon_rarity(recipe)} {escape(recipe.name)}</b>"]
    if tipo:
        rows.append(f"🧩 <b>Tipo</b> · {mono(tipo)}")
    rows.append(f"🔓 <b>Requisito</b> · {mono(f'Nv. {recipe.required_level}')}")
    return "\n".join(rows)


def filter_label(active_filter: str) -> str:
    if active_filter == FILTER_ALL:
        return "Todos"
    return PROFESSION_BY_ID[PROFESSION_IDS[int(active_filter)]].name


def render_recipe_list(
    active_professions: tuple[str, ...],
    recipes: tuple[RecipeDefinition, ...],
    active_filter: str,
    page: int,
) -> Screen:
    """Lista única de Receitas conhecidas, com filtro por Ofício como no Inventário."""
    if active_filter != FILTER_ALL:
        profession_id = PROFESSION_IDS[int(active_filter)]
        recipes = tuple(item for item in recipes if item.profession_id == profession_id)
    page, pages, _start, visible = page_slice(recipes, page)
    lines = [
        "📚 Receitas",
        "",
        "<i>Consulte as Receitas que você descobriu, examine os materiais e recursos necessários "
        "e escolha o que deseja fabricar. Reúna os componentes exigidos e, quando tiver tudo em "
        "mãos, utilize seus Ofícios para transformar esses recursos em novos itens. Quanto mais "
        "Receitas você descobrir e dominar, maiores serão as possibilidades de criação à sua "
        "disposição.</i>",
        "",
        f"🔎 <b>Filtro</b> · <code>{filter_label(active_filter)}</code>",
        *([f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>"] if pages > 1 else []),
    ]
    if visible:
        # Molde 11: cada Receita em bloco (nome, Tipo e Requisito), sem linha extra entre eles.
        lines.append("")
        lines.append("\n\n".join(_recipe_entry(item) for item in visible))
    rows = [
        [
            _button(
                f"{_recipe_icon_rarity(item)} {item.name}",
                f"craft:r:{RECIPE_DEFINITIONS.index(item)}:{active_filter}:{page}",
            )
        ]
        for item in visible
    ]
    rows.extend(page_buttons(page, pages, f"craft:list:{active_filter}"))
    # Mesma lógica do Inventário: o filtro ativo não tem botão; os demais em duas colunas.
    filters = [
        (str(_index(item)), _profession_label(item)) for item in active_professions
    ] + [(FILTER_ALL, "📚 Todos")]
    buttons = [
        _button(label, f"craft:list:{key}:0") for key, label in filters if key != active_filter
    ]
    rows.extend(buttons[start : start + 2] for start in range(0, len(buttons), 2))
    rows.append([_button(RETURN, "prof:root")])
    return _screen(lines, rows, "crafting")


def _material_lines(ingredients: tuple[IngredientPreview, ...]) -> list[str]:
    return [
        f"{material_emoji(item.name)} {escape(item.name)} · {item.owned}/{item.required}"
        for item in ingredients
    ]


def _material_lines_molde(ingredients: tuple[IngredientPreview, ...]) -> list[str]:
    return [
        f"{material_emoji(item.name)} <b>{escape(item.name)}</b> · "
        f"{mono(f'{item.owned}/{item.required}')}"
        for item in ingredients
    ]


def _own_description(recipe: RecipeDefinition) -> str | None:
    """Descrição própria do produto da Receita (a mesma da Mochila), quando aprovada."""
    if own := equipment_description(recipe.output_name or recipe.name, recipe.output_id):
        return own
    if own := equipment_description(recipe.name):
        return own
    if recipe.output_kind == "rune" and recipe.name in RUNE_EMOJI_BY_NAME:
        return rune_description(recipe.name)
    if recipe.output_kind == "consumable":
        definition = consumable_definition(recipe.output_id or "")
        if definition is not None:
            return CONSUMABLE_DESCRIPTIONS.get(definition.family.value)
    return None


def render_recipe_detail(view: RecipeView, active_filter: str, page: int) -> Screen:
    """Molde de Receita (v4): título com emoji de raridade, atributos e Materiais."""
    recipe = view.recipe
    profession = PROFESSION_BY_ID[recipe.profession_id]
    recipe_index = RECIPE_DEFINITIONS.index(recipe)
    title_icon = _recipe_icon_rarity(recipe)
    description, tipo = RECIPE_TEXTS.get(recipe.name, ("", ""))
    description = _own_description(recipe) or description
    attributes: list[str] = []
    if tipo:
        attributes.append(f"🧩 <b>Tipo</b> · <code>{escape(tipo)}</code>")
    if recipe.rarity:
        emoji = rarity_emoji(recipe.rarity)
        attributes.append(f"{emoji} <b>Raridade</b> · <code>{escape(recipe.rarity)}</code>")
    attributes.append(f"⚒️ <b>Ofício</b> · <code>{escape(profession.name)}</code>")
    attributes.append(f"🔓 <b>Requisito</b> · <code>Nv. {recipe.required_level}</code>")
    lines = [
        f"<b>{title_icon} {escape(recipe.name)}</b>",
        "",
        *([f"<i>{escape(description)}</i>", ""] if description else []),
        *attributes,
        "",
        "📜 <b>Materiais Necessários:</b>",
        "",
        *_material_lines_molde(view.ingredients),
    ]
    rows = [
        [_button("🛠️ Criar", f"craft:pv:{recipe_index}:{active_filter}:{page}")],
        [_button(RETURN, f"craft:list:{active_filter}:{page}")],
        [_button("🏠 Menu Principal", HOME_CALLBACK)],
    ]
    return _screen(lines, rows, "crafting")


def craft_block_reason(reason: str | None) -> str:
    """Motivo do pop-up quando a Receita não pode ser criada agora."""
    return {
        "profession_inactive": "Ofício Inativo",
        "profession_level": "Requisito de Ofício",
        "character_level": "Requisito de Nível",
        "wrong_location": "Local Inapropriado",
        "foreground": "Indisponível durante a atividade",
        "delivery_blocked": "Entregas pendentes",
        "inventory_full": "Inventário Cheio",
        "materials": "Materiais Insuficientes",
        "crowns": "Coroas Insuficientes",
        "requires_equipment": "Aplicação pelo detalhe do Equipamento",
    }.get(reason or "", "Receita indisponível")


def _ingredient_lines(ingredients: tuple[IngredientPreview, ...]) -> list[str]:
    lines = []
    for ingredient in ingredients:
        lines.append(f"{escape(ingredient.name)} · {ingredient.owned}/{ingredient.required}")
        if ingredient.consumed_stacks:
            consumption = []
            for stack_id, quantity, bound in ingredient.consumed_stacks:
                suffix = " · Vinculado" if bound else " · Negociável"
                location = "Armazém" if stack_id.startswith("warehouse:") else "Inventário"
                consumption.append(f"{quantity} · {location}{suffix}")
            lines.append("  Consumir · " + ", ".join(consumption))
    return lines


def render_craft_preview(view: CraftPreviewView, active_filter: str, page: int) -> Screen:
    """Prévia já existente da Criação (GDD §27.2): stacks consumidos, custo, destino e bind."""
    recipe = view.recipe
    recipe_index = RECIPE_DEFINITIONS.index(recipe)
    item_name = recipe.output_name or recipe.name
    lines = ["🛠️ Criação · Preview", "", escape(item_name)]
    if recipe.rarity:
        output_label = {
            "equipment": recipe.output_slot or "Equipamento",
            "rune": "Runa",
            "enchantment": "Encantamento",
        }.get(recipe.output_kind, "Consumível")
        lines.append(f"{recipe.rarity} · {escape(output_label)}")
    if view.item_level is not None:
        lines.append(f"📈 Nível do Item · {view.item_level}")
    if recipe.output_kind == "enchantment":
        potency = enchantment_potency_for(
            recipe.output_family or "", recipe.rarity or "", recipe.grade
        )
        potency = displayed_potency(rune_attribute(recipe.output_family or "") or "", potency)
        lines.append(f"✨ Efeito · {escape(potency)} · Grau {recipe.grade}")
    elif recipe.output_kind == "rune":
        potency = rune_potency(recipe.output_family or "Brasa", recipe.rarity or "Rara")
        potency = displayed_potency(rune_attribute(recipe.output_family or "Brasa") or "", potency)
        lines.append(
            f"🔷 Família · {escape(recipe.output_family or '')} · Grau I · {escape(potency)}"
        )
    elif recipe.output_kind == "consumable":
        item = consumable_definition(recipe.output_id or "")
        if item is not None:
            lines.append(f"🧪 Grau {item.grade}")
    lines.extend(["", "🧱 Materiais", *_ingredient_lines(view.ingredients)])
    lines.extend(
        [
            f"🪙 Coroas · {_money(view.crown_cost)}",
            f"🎒 Destino · {escape(view.delivery)}",
        ]
    )
    if recipe.output_kind in {"equipment", "rune", "enchantment"}:
        lines.append("🔗 Vinculado" if view.result_bound else "🔓 Negociável")
    if recipe.output_kind == "equipment":
        lines.append("✨ Secundários · Gerados uma vez ao confirmar")
    rows = [
        [_button("Criar", f"craft:cf:{view.receipt_id.hex}:{active_filter}:{page}")],
        [_button(RETURN, f"craft:r:{recipe_index}:{active_filter}:{page}")],
    ]
    return _screen(lines, rows, "crafting")


def render_craft_result(view: CraftPreviewView, active_filter: str, page: int) -> Screen:
    payload = view.output_payload or {}
    lines = ["✅ Criação concluída", "", escape(view.recipe.output_name or view.recipe.name)]
    if view.item_level is not None:
        lines.append(f"{view.recipe.rarity} · Nv.{view.item_level}")
    elif view.recipe.output_kind in {"rune", "enchantment"}:
        rune = payload.get("rune", {})
        lines.append(
            f"{escape(str(rune.get('rarity', view.recipe.rarity)))} · "
            f"Grau {rune.get('grade', view.recipe.grade)}"
        )
        lines.append("🔗 Vinculado" if rune.get("bound") else "🔓 Negociável")
    if view.recipe.output_kind == "consumable":
        item = consumable_definition(view.recipe.output_id or "")
        if item is not None:
            lines.append(f"🧪 {item.name} · +1")
    lines.append(f"🎒 Destino · {escape(str(payload.get('delivery', view.delivery)))}")
    if view.pxp_gained:
        lines.append(f"📈 PXP · +{view.pxp_gained}")
    if view.new_profession_level and view.new_profession_level > view.profession_level:
        lines.append(f"✨ Ofício · Nv.{view.new_profession_level}")
    recipe_index = RECIPE_DEFINITIONS.index(view.recipe)
    rows = [[_button(RETURN, f"craft:r:{recipe_index}:{active_filter}:{page}")]]
    return _screen(lines, rows, "crafting")


# --- Trocar Ofícios --------------------------------------------------------------------------














def change_block_reason(reason: str | None) -> str:
    """Motivo do pop-up quando a troca não pode ser confirmada."""
    return {
        "wrong_location": "Local Inapropriado",
        "foreground": "Indisponível durante a atividade",
        "insufficient_crowns": "Coroas Insuficientes",
    }.get(reason or "", "A confirmação ficou desatualizada; revise a configuração.")
