"""Telas de Ofícios: Edran, o Mestre das Mãos (ASTERION_OFICIOS_FLUXO_COMPLETO.md).

Os textos, botões e emojis seguem o arquivo de fluxo aprovado. Bloqueios (local, atividade,
Coroas, Receita indisponível) não ganham linha na tela: viram pop-up ao tocar o botão.
"""

import re
from dataclasses import dataclass, replace
from html import escape
from uuid import UUID

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.crafting import (
    CraftPreviewView,
    IngredientPreview,
    RecipeView,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.inventory_ui import page_buttons, page_slice
from asterion.bot.item_lines import consumable_level, level_line, rarity_emoji
from asterion.bot.material_hints import material_hint
from asterion.bot.recipe_texts import RECIPE_TEXTS
from asterion.bot.ui_format import HOME_CALLBACK, mono
from asterion.domain.approved_texts import RUNE_EMOJI_BY_NAME
from asterion.domain.armor_proficiency import ARMOR_CLASS_LABELS
from asterion.domain.consumables import LEVEL_BY_GRADE
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.equipment_modifications import (
    enchantment_potency_for,
    rune_potency_for,
)
from asterion.domain.flagelo_catalog import TEMPLATES_BY_ID as FLAGELO_TEMPLATES_BY_ID
from asterion.domain.item_descriptions import (
    consumable_origin,
    consumable_text,
    equipment_description,
    material_description,
    rune_description,
)
from asterion.domain.item_names import consumable_emoji, material_emoji
from asterion.domain.item_passives import OPTIONS_KEY
from asterion.domain.professions import (
    CONSUMABLE_INGREDIENT,
    PROFESSION_BY_ID,
    PROFESSION_IDS,
    RECIPE_DEFINITIONS,
    RUNE_INGREDIENT,
    RecipeDefinition,
    is_mastery,
)
from asterion.domain.region_passage import REGION_NAMES
from asterion.domain.regional_equipment import regional_template
from asterion.domain.weapon_metadata import weapon_definition

RETURN = "↩️ Retornar"
# Ofícios fica no refúgio da Região (Contrato Mestre de Telas UI v1.0.0 §7).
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
_RECIPE_KIND_ICON = {"enchantment": "🧶", "rune": "🔷", "consumable": "🧪", "material": "🧱"}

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
    if recipe.output_kind == "material":
        return material_emoji(recipe.name)
    return _RECIPE_KIND_ICON.get(recipe.output_kind, "📜")


def _recipe_icon_rarity(recipe: RecipeDefinition) -> str:
    """Emoji de raridade da Receita (⚪️ Comum etc.); sem raridade, o ícone do tipo."""
    return rarity_emoji(recipe.rarity) if recipe.rarity else recipe_icon(recipe)


def recipe_tipo(recipe: RecipeDefinition) -> str:
    """Tipo do produto: o texto aprovado ou, no catálogo regional, a arma ou a Classe."""
    if recipe.output_kind == "material":
        return f"Componente de Ofício · {_REGION_LABELS[recipe.grade - 1]}"
    if is_mastery(recipe):
        return "Runa Dupla" if recipe.output_kind == "rune" else "Grande Mistura"
    template = regional_template(recipe.output_id)
    if piece := FLAGELO_TEMPLATES_BY_ID.get(recipe.output_id or ""):
        if weapon := weapon_definition(piece.weapon_type_id):
            return weapon.form_label
        template = piece
    if template is None:
        return RECIPE_TEXTS.get(recipe.name, ("", ""))[1]
    if weapon := weapon_definition(getattr(template, "weapon_type_id", None)):
        return weapon.item_name
    if armor_class := getattr(template, "armor_class", None):
        label = ARMOR_CLASS_LABELS[armor_class]
        return label if armor_class == "veste" else f"Armadura {label}"
    return template.slot


def recipe_level_line(
    recipe: RecipeDefinition, item_level: int | None = None, character_level: int = 0
) -> str | None:
    """Nível do item criado. O do equipamento só se sabe com o personagem: ele nasce no Nível
    de quem cria, dentro da faixa do Grau; sem ele, mostra o começo da faixa."""
    if recipe.output_kind == "consumable":
        return level_line(consumable_level(recipe.output_id), character_level)
    if recipe.output_kind != "equipment":
        return None
    return level_line(item_level or LEVEL_BY_GRADE[recipe.grade - 1], character_level)


def _recipe_entry(recipe: RecipeDefinition) -> str:
    tipo = recipe_tipo(recipe)
    rows = [f"<b>{_recipe_icon_rarity(recipe)} {escape(recipe.name)}</b>"]
    if tipo:
        rows.append(f"🧩 <b>Tipo</b> · {mono(tipo)}")
    if level := recipe_level_line(recipe):
        rows.append(level)
    rows.append(f"🔓 <b>Requisito</b> · {mono(f'Nv. {recipe.required_level}')}")
    return "\n".join(rows)


_FILTER = re.compile(r"(all|\d)(?:g([1-6]))?(?:r([0-4]))?")
_FILTER_RARITIES = (
    ("⚪️", {"Comum"}),
    ("🔵", {"Raro", "Rara"}),
    ("🟣", {"Épico", "Épica"}),
    ("🟠", {"Lendário", "Lendária"}),
    ("🔴", {"Mítico", "Mítica"}),
)
_FILTER_RARITY_NAMES = ("Comum", "Raro", "Épico", "Lendário", "Mítico")
_REGION_LABELS = tuple(REGION_NAMES.values())


@dataclass(frozen=True, slots=True)
class RecipeFilter:
    """Filtro da lista: Ofício, Região (o Grau da Receita) e Raridade.

    Vai no botão como ``<ofício>[g<grau>][r<raridade>]``: ``all``, ``0``, ``0g3``, ``0g3r1``.
    """

    profession: str = FILTER_ALL
    grade: int | None = None
    rarity: int | None = None

    def __str__(self) -> str:
        grade = f"g{self.grade}" if self.grade is not None else ""
        rarity = f"r{self.rarity}" if self.rarity is not None else ""
        return f"{self.profession}{grade}{rarity}"

    def accepts(self, recipe: RecipeDefinition) -> bool:
        return (
            (
                self.profession == FILTER_ALL
                or recipe.profession_id == PROFESSION_IDS[int(self.profession)]
            )
            and (self.grade is None or recipe.grade == self.grade)
            and (self.rarity is None or recipe.rarity in _FILTER_RARITIES[self.rarity][1])
        )


def parse_recipe_filter(value: str) -> RecipeFilter | None:
    match = _FILTER.fullmatch(value)
    if match is None:
        return None
    profession, grade, rarity = match.groups()
    if profession != FILTER_ALL and int(profession) >= len(PROFESSION_IDS):
        return None
    return RecipeFilter(
        profession,
        int(grade) if grade is not None else None,
        int(rarity) if rarity is not None else None,
    )


def filter_label(active_filter: str) -> str:
    state = parse_recipe_filter(active_filter) or RecipeFilter()
    parts = [
        "Todos"
        if state.profession == FILTER_ALL
        else PROFESSION_BY_ID[PROFESSION_IDS[int(state.profession)]].name
    ]
    if state.grade is not None:
        parts.append(_REGION_LABELS[state.grade - 1])
    if state.rarity is not None:
        parts.append(_FILTER_RARITY_NAMES[state.rarity])
    return " · ".join(parts)


def _recipe_filter_rows(
    active_professions: tuple[str, ...],
    recipes: tuple[RecipeDefinition, ...],
    state: RecipeFilter,
) -> list[list[InlineKeyboardButton]]:
    """O filtro ativo não tem botão; os demais ficam em duas colunas. Raridade, em três."""

    def option(label: str, **change) -> InlineKeyboardButton:
        return _button(label, f"craft:list:{replace(state, **change)}:0")

    def columns(buttons: list[InlineKeyboardButton]) -> list[list[InlineKeyboardButton]]:
        return [buttons[start : start + 2] for start in range(0, len(buttons), 2)]

    professions = [
        option(_profession_label(item), profession=str(_index(item)))
        for item in active_professions
        if state.profession != str(_index(item))
    ]
    if state.profession != FILTER_ALL:
        professions.append(option("📚 Todos", profession=FILTER_ALL))
    in_profession = [r for r in recipes if replace(state, grade=None, rarity=None).accepts(r)]
    grades = sorted({r.grade for r in in_profession})
    regions = []
    if len(grades) > 1:
        regions = [
            option(f"🗺️ {_REGION_LABELS[grade - 1]}", grade=grade)
            for grade in grades
            if grade != state.grade
        ]
        if state.grade is not None:
            regions.append(option("🗺️ Todas as Regiões", grade=None))
    rarities = []
    if any(r.rarity for r in in_profession):
        rarities = [
            option(f"{emoji} {name}", rarity=index)
            for index, ((emoji, _), name) in enumerate(
                zip(_FILTER_RARITIES, _FILTER_RARITY_NAMES, strict=True)
            )
            if index != state.rarity
        ]
        if state.rarity is not None:
            rarities.append(option("✨ Todas", rarity=None))
    return columns(professions) + columns(regions) + [
        rarities[start : start + 3] for start in range(0, len(rarities), 3)
    ]


def render_recipe_list(
    active_professions: tuple[str, ...],
    recipes: tuple[RecipeDefinition, ...],
    active_filter: str,
    page: int,
) -> Screen:
    """Lista única de Receitas conhecidas, com filtro por Ofício como no Inventário."""
    state = parse_recipe_filter(active_filter) or RecipeFilter()
    known = recipes
    # Regiões na ordem da jornada, sem separar o Ofício Principal do Secundário.
    recipes = tuple(
        sorted(
            (item for item in known if state.accepts(item)),
            key=lambda item: (
                active_professions.index(item.profession_id)
                if item.profession_id in active_professions
                else len(active_professions),
                item.grade,
            ),
        )
    )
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
    rows.extend(_recipe_filter_rows(active_professions, known, state))
    rows.append([_button(RETURN, "prof:root")])
    return _screen(lines, rows, "crafting")


def _ingredient_emoji(item: IngredientPreview) -> str:
    """Material; na Mestria, também Runa ou frasco pronto."""
    if item.material_id.startswith(RUNE_INGREDIENT):
        return rarity_emoji(item.material_id.split(":")[2])
    if item.material_id.startswith(CONSUMABLE_INGREDIENT):
        return consumable_emoji(item.name)
    return material_emoji(item.name)


def _material_lines(ingredients: tuple[IngredientPreview, ...]) -> list[str]:
    return [
        f"{material_emoji(item.name)} {escape(item.name)} · {item.owned}/{item.required}"
        for item in ingredients
    ]


def _material_lines_molde(ingredients: tuple[IngredientPreview, ...]) -> list[str]:
    lines = []
    for item in ingredients:
        lines.append(
            f"{_ingredient_emoji(item)} <b>{escape(item.name)}</b> · "
            f"{mono(f'{item.owned}/{item.required}')}"
        )
        if item.owned < item.required and (hint := material_hint(item.material_id)):
            lines.append(f"🔎 <i>{escape(hint)}</i>")
    return lines


def _own_description(recipe: RecipeDefinition) -> str | None:
    """Descrição própria do produto da Receita (a mesma da Mochila), quando aprovada."""
    if own := equipment_description(recipe.output_name or recipe.name, recipe.output_id):
        return own
    if own := equipment_description(recipe.name):
        return own
    if recipe.output_kind == "rune" and recipe.name in RUNE_EMOJI_BY_NAME:
        return rune_description(recipe.name)
    if recipe.output_kind == "rune" and is_mastery(recipe):
        return rune_description(recipe.name)
    if recipe.output_kind == "material":
        return material_description(recipe.output_id or "")
    if recipe.output_kind == "consumable":
        definition = consumable_definition(recipe.output_id or "")
        if definition is not None:
            text = consumable_text(definition.id)
            origin = consumable_origin(definition.id)
            return f"{text} {origin}" if text and origin else text
    return None


def _component_effect(recipe: RecipeDefinition) -> str | None:
    """O que a Runa ou o Encantamento dá: é o que muda de uma raridade para outra."""
    if recipe.output_kind not in {"rune", "enchantment"}:
        return None
    from asterion.application.inventory import InventoryEntry
    from asterion.bot.inventory_ui import rune_effect_line

    return rune_effect_line(
        InventoryEntry(kind="rune", key="x", title=recipe.name, rarity=recipe.rarity,
                       grade=recipe.grade)
    )


def render_recipe_detail(view: RecipeView, active_filter: str, page: int) -> Screen:
    """Molde de Receita (v4): título com emoji de raridade, atributos e Materiais."""
    recipe = view.recipe
    profession = PROFESSION_BY_ID[recipe.profession_id]
    recipe_index = RECIPE_DEFINITIONS.index(recipe)
    title_icon = _recipe_icon_rarity(recipe)
    description, tipo = RECIPE_TEXTS.get(recipe.name, ("", ""))[0], recipe_tipo(recipe)
    description = _own_description(recipe) or description
    attributes: list[str] = []
    if tipo:
        attributes.append(f"🧩 <b>Tipo</b> · <code>{escape(tipo)}</code>")
    if recipe.rarity:
        emoji = rarity_emoji(recipe.rarity)
        attributes.append(f"{emoji} <b>Raridade</b> · <code>{escape(recipe.rarity)}</code>")
    if level := recipe_level_line(recipe, view.item_level, view.character_level):
        attributes.append(level)
    if effect := _component_effect(recipe):
        attributes.append(effect)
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
        lines.append(f"📈 Nível · {view.item_level}")
    if recipe.output_kind == "enchantment":
        potency = enchantment_potency_for(
            recipe.output_family or "", recipe.rarity or "", recipe.grade
        )
        lines.append(f"✨ Efeito · {escape(potency)} · Grau {recipe.grade}")
    elif recipe.output_kind == "rune":
        potency = rune_potency_for(
            recipe.output_family or "Brasa", recipe.rarity or "Rara", recipe.grade
        )
        lines.append(
            f"🔷 Família · {escape(recipe.output_family or '')} · "
            f"Grau {recipe.grade} · {escape(potency)}"
        )
    elif recipe.output_kind == "consumable":
        item = consumable_definition(recipe.output_id or "")
        if item is not None:
            lines.append(f"🧪 Grau {item.grade}")
            lines.append(f"📈 Nível · {item.required_level}")
    lines.extend(["", "🧱 Materiais", *_ingredient_lines(view.ingredients)])
    lines.extend(
        [
            f"🪙 Coroas · {_money(view.crown_cost)}",
            f"🎒 Destino · {escape(view.delivery)}",
        ]
    )
    if recipe.output_kind in {"equipment", "rune", "enchantment", "material"}:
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
    if view.recipe.output_kind == "material":
        lines.append(f"{recipe_icon(view.recipe)} {escape(view.recipe.name)} · +1")
    if view.recipe.output_kind == "consumable":
        item = consumable_definition(view.recipe.output_id or "")
        if item is not None:
            lines.append(f"🧪 {item.name} · +1 · Nv.{item.required_level}")
    lines.append(f"🎒 Destino · {escape(str(payload.get('delivery', view.delivery)))}")
    if view.basics_saved:
        lines.append("🍀 Seu Ofício poupou os materiais básicos desta fabricação.")
    if view.pxp_gained:
        lines.append(f"📈 PXP · +{view.pxp_gained}")
    if view.new_profession_level and view.new_profession_level > view.profession_level:
        lines.append(f"✨ Ofício · Nv.{view.new_profession_level}")
    recipe_index = RECIPE_DEFINITIONS.index(view.recipe)
    rows = [[_button(RETURN, f"craft:r:{recipe_index}:{active_filter}:{page}")]]
    equipment = payload.get("equipment") or {}
    if equipment.get(OPTIONS_KEY):
        lines.append("🌟 Mestria · Escolha a passiva da peça")
        # A peça que foi para as Entregas Pendentes escolhe depois, na tela dela.
        if payload.get("delivery") == "Inventário":
            token = UUID(payload["equipment_item_id"]).hex
            rows.insert(0, [_button("🌟 Escolher Passiva", f"em:p:{token}")])
    return _screen(lines, rows, "crafting")


# --- Trocar Ofícios --------------------------------------------------------------------------














def change_block_reason(reason: str | None) -> str:
    """Motivo do pop-up quando a troca não pode ser confirmada."""
    return {
        "wrong_location": "Local Inapropriado",
        "foreground": "Indisponível durante a atividade",
        "insufficient_crowns": "Coroas Insuficientes",
    }.get(reason or "", "A confirmação ficou desatualizada; revise a configuração.")
