"""Pure Telegram rendering for the Character Equipment and item-detail flows."""

from decimal import Decimal
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.equipment_view import (
    EquipmentCandidatesView,
    EquipmentDetailView,
    EquipmentItemView,
    EquipmentRootView,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.item_lines import (
    component_stat,
    equipment_name,
    rarity_emoji,
    set_block,
    stat_parts,
)
from asterion.bot.item_lines import (
    stat_lines as _stat_lines,
)
from asterion.bot.ui_format import (
    CHARACTER_SKIN,
    back_home,
    page_bounds,
    page_nav,
    pairs,
    roman,
)
from asterion.domain.approved_texts import RUNE_EMOJI_BY_NAME
from asterion.domain.equipment import EquipmentSlot
from asterion.domain.equipment_modifications import (
    ENCHANTMENT_FAMILIES,
    component_potency,
    equipment_grade,
    rune_attributes,
)
from asterion.domain.item_descriptions import (
    EQUIPMENT_SLOT_DESCRIPTIONS,
    WEAPON_FORM_DESCRIPTIONS,
    equipment_description,
    rune_description,
)
from asterion.domain.item_names import display_name, rune_emoji, rune_title
from asterion.domain.mission_effects import EFFECT_TEXT

SLOT_PRESENTATION = (
    (EquipmentSlot.PRINCIPAL, "Arma Principal", "🗡️", "p"),
    (EquipmentSlot.SECUNDARIA, "Arma Secundária", "⚔️", "s"),
    (EquipmentSlot.CABECA, "Cabeça", "🪖", "h"),
    (EquipmentSlot.TORSO, "Torso", "🥋", "t"),
    (EquipmentSlot.MAOS, "Mãos", "🧤", "m"),
    (EquipmentSlot.PES, "Pés", "🥾", "f"),
    (EquipmentSlot.ACESSORIO, "Acessório", "💍", "a"),
    (EquipmentSlot.ARTEFATO, "Artefato", "🧿", "r"),
)
_HANDS = (EquipmentSlot.PRINCIPAL, EquipmentSlot.SECUNDARIA)
SLOT_LABELS = {slot: label for slot, label, _, _ in SLOT_PRESENTATION}
SLOT_CODES = {slot: code for slot, _, _, code in SLOT_PRESENTATION}
CODE_SLOTS = {code: slot for slot, _, _, code in SLOT_PRESENTATION}
RARITY_ICON = {
    "Comum": "⚪️",
    "Raro": "🔵",
    "Épico": "🟣",
    "Lendário": "🟠",
    "Mítico": "🔴",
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
ATTRIBUTE_PRESENTATION = (
    ("hp", "❤️", "HP", False),
    ("attack", "⚔️", "ATQ", False),
    ("defense", "🛡️", "DEF", False),
    ("agility", "💨", "AGI", False),
    ("per", "🗡️", "PRE", True),
    ("crit", "💥", "CRIT", True),
    ("evasion", "💨", "Esquiva", True),
    ("block", "🛡️", "Bloqueio", True),
)


# UI aprovada: Personagem → Equipamentos (2 páginas de 4), Detalhe e Seleção.
ROOT_TITLE = "🛡️ Equipamentos"
ROOT_TEXT = (
    "Cada peça que você carrega conta um pedaço da estrada: aço lascado, couro curtido "
    "pela fuligem, um amuleto que ainda guarda calor. É isso que fica entre a sua pele "
    "e o que espreita nas cinzas."
)
ROOT_SLOTS_PER_PAGE = 4
# (posição, rótulo na tela, emoji)
ROOT_SLOTS = (
    (EquipmentSlot.PRINCIPAL, "Principal", "✋"),
    (EquipmentSlot.SECUNDARIA, "Secundária", "🤚"),
    (EquipmentSlot.CABECA, "Cabeça", "🪖"),
    (EquipmentSlot.TORSO, "Torso", "🥋"),
    (EquipmentSlot.MAOS, "Mãos", "🧤"),
    (EquipmentSlot.PES, "Pés", "🥾"),
    (EquipmentSlot.ACESSORIO, "Acessório", "💍"),
    (EquipmentSlot.ARTEFATO, "Artefato", "🔮"),
)
ROOT_SLOT_EMOJI = {slot: emoji for slot, _, emoji in ROOT_SLOTS}


CANDIDATES_PER_PAGE = 6
HANDS_LABELS = {"1 mão": "1 Mão", "2 mãos": "2 Mãos"}
EMPTY_CANDIDATES_TEXT = (
    "Nenhuma peça da sua bolsa serve nesta posição. Novas peças surgem pela estrada, nas "
    "masmorras e nas mãos de quem forja."
)
CANDIDATES_TEXT = (
    "Estas são as peças da sua bolsa que cabem nesta posição. "
    "Toque no nome de uma peça e ela passa a vestir você na hora, no lugar da atual."
)
BLOCKED_SLOT_TEXT = "🔒 Bloqueada pela Principal (2H)"


def _field(emoji: str, label: str, value: str) -> str:
    return f"{emoji} <b>{escape(label)}</b> · <code>{escape(value)}</code>"


def _item_name(item: EquipmentItemView) -> str:
    return equipment_name(item.name, item.enhancement)


def stat_lines(item: EquipmentItemView) -> list[str]:
    """Atributos da peça pelo molde único de ``item_lines`` (primários juntos, subs separados)."""
    return _stat_lines(item.contribution, attack_icon="🗡️", full=item.full_contribution)


def slot_block(emoji: str, label: str, item: EquipmentItemView | None, *, blocked: bool) -> str:
    """``✋ **Principal:**`` e, na linha de baixo, a peça (ou Vazio/Bloqueada)."""
    head = f"{emoji} <b>{escape(label)}:</b>"
    if blocked:
        return f"{head}\n{escape(BLOCKED_SLOT_TEXT)}"
    if item is None:
        return f"{head}\n🚫 Vazio"
    favorite = "⭐" if item.favorite else ""
    lines = [head, f"{favorite}{rarity_emoji(item.rarity)} {escape(_item_name(item))}"]
    lines.append(_field("📈", "Nível", str(item.item_level)))
    lines.extend(stat_lines(item))
    return "\n".join(lines)


def render_equipment_root(view: EquipmentRootView, page: int = 0) -> Screen:
    """As 8 posições em 2 páginas de 4, com os atributos de cada peça."""
    pages = max(1, -(-len(view.slots) // ROOT_SLOTS_PER_PAGE))
    page = min(max(page, 0), pages - 1)
    start = page * ROOT_SLOTS_PER_PAGE
    blocks = []
    buttons = []
    for index in range(start, min(start + ROOT_SLOTS_PER_PAGE, len(view.slots))):
        slot_view = view.slots[index]
        slot, label, emoji = ROOT_SLOTS[index]
        blocks.append(
            slot_block(emoji, label, slot_view.item, blocked=slot_view.blocked_by_two_handed)
        )
        buttons.append(
            InlineKeyboardButton(
                text=f"{emoji} {label}",
                callback_data=f"eq:s:{SLOT_CODES[slot]}:{view.combat_configuration_version}",
            )
        )
    rows = pairs(buttons)  # grade 2x2
    rows.append(page_nav(page, pages, lambda target: "eq:r:1" if target else "eq:r"))
    rows.extend(back_home("character:root"))
    return Screen(
        "\n\n".join(
            part
            for part in (
                f"<b>{escape(ROOT_TITLE)}</b>",
                f"<i>{escape(ROOT_TEXT)}</i>",
                f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>" if pages > 1 else "",
                "\n\n".join(blocks),
            )
            if part
        ),
        CHARACTER_SKIN,
        InlineKeyboardMarkup(inline_keyboard=[row for row in rows if row]),
        parse_mode="HTML",
    )


def _proficiency(item: EquipmentItemView) -> str | None:
    if item.weapon_proficiency_label:
        return item.weapon_proficiency_label.split(" · ")[-1]
    return item.armor_class_label


def _component_lines(
    emoji: str, label: str, name: str, attributes: list[str], component: dict
) -> str:
    lines = [_field(emoji, label, name)]
    potencies = component_potency(component).split(" + ")
    for attribute, potency in zip(attributes, potencies, strict=False):
        if potency and (effect := component_stat(attribute, potency)):
            lines.append(effect)
    return "\n".join(lines)


def _default_description(item) -> str | None:
    """Descrição por tipo quando o item não traz texto próprio (``lore``)."""
    if item.slot in {EquipmentSlot.PRINCIPAL, EquipmentSlot.SECUNDARIA}:
        return WEAPON_FORM_DESCRIPTIONS.get(item.weapon_form_label or "")
    return EQUIPMENT_SLOT_DESCRIPTIONS.get(item.slot.value)


def render_equipment_detail(view: EquipmentDetailView, *, context: str) -> Screen:
    """Detalhe aprovado: ações somente Trocar, Desequipar, Favoritar e Retornar.

    Runas, Encantamento, Aprimoramento e Desmontagem pertencem ao fluxo da Forja e
    não são ações desta tela; Runa e Encantamento aparecem apenas como estado.
    """
    item = view.item
    rarity = _rarity_label(item.rarity)
    # Molde C1: o emoji do título é o da raridade, o mesmo da lista de Equipamentos.
    parts = [f"{rarity_emoji(item.rarity)} <b>{escape(_item_name(item))}</b>"]
    if description := (
        equipment_description(item.name, item.template_id)
        or item.lore
        or _default_description(item)
    ):
        parts.append(f"<i>{escape(description)}</i>")
    # Molde C1: atributos | Runa e Encantamento | Grau, Raridade, Quantidade,
    # Empunhadura, Proficiência e Vínculo num bloco só.
    stats = [
        _field(attr_icon, label, value)
        for attr_icon, label, value in stat_parts(item.contribution, attack_icon="🗡️")
    ]
    if stats:
        parts.append("\n".join(stats))
    # Efeito de missão logo abaixo dos atributos.
    mission_effect = item.special_line in EFFECT_TEXT.values()
    if mission_effect:
        parts.append(f"🌟 {escape(item.special_line)}")
    if item.passive_line:
        parts.append(f"🌟 {escape(item.passive_line)}")
    if item.set_key:
        parts.append(set_block(item.set_key))
    for rune in item.runes:
        family = str(rune.get("family") or "")
        attributes = rune_attributes(family, rune.get("grade"))
        name = display_name(
            str(
                rune.get("name")
                or (rune_title(family, rune.get("grade")) if family else "Runa")
            )
        )
        parts.append(
            _component_lines(
                rarity_emoji(rune.get("rarity")) if rune.get("rarity") else rune_emoji(name),
                "Runa", name, attributes, rune,
            )
        )
        if name in RUNE_EMOJI_BY_NAME:
            parts.append(f"<i>{escape(rune_description(name))}</i>")
    if item.enchantment:
        enchantment = item.enchantment
        family = str(enchantment.get("family") or "")
        name = str(enchantment.get("name") or family or "Encantamento")
        parts.append(
            _component_lines(
                "💫", "Encantamento", name, [ENCHANTMENT_FAMILIES.get(family, "")],
                enchantment,
            )  # fmt: skip
        )
    facts = [
        _field("📈", "Nível", str(item.item_level)),
        _field("✨", "Grau", roman(equipment_grade(item.item_level))),
        _field(RARITY_ICON.get(rarity, "⚪️"), "Raridade", rarity),
        # Cada equipamento é uma instância única: a quantidade é sempre 1.
        _field("📦", "Quantidade", "1"),
    ]
    if item.weapon_handedness_label:
        hands = HANDS_LABELS.get(item.weapon_handedness_label, item.weapon_handedness_label)
        facts.append(_field("✋", "Empunhadura", hands))
    if proficiency := _proficiency(item):
        facts.append(_field("🎓", "Proficiência", proficiency))
    if item.bound:
        facts.append(_field("🔗", "Vínculo", "Vinculado"))
    if item.crafted_by:
        facts.append(_field("⚒️", "Feito por", item.crafted_by))
    parts.append("\n".join(facts))
    if item.special_line and not mission_effect:
        parts.append(f"🌟 <b>{escape(item.special_line)}</b>")
    for ability in item.special_abilities:
        heading = f"🌟 <b>{escape(str(ability.get('name', '')))}</b>"
        if ability.get("type"):
            heading += f" · <code>{escape(str(ability['type']))}</code>"
        text = [heading]
        if ability.get("description"):
            text.append(f"\n<i>{escape(str(ability['description']))}</i>")
        parts.append("\n".join(text))

    version = view.combat_configuration_version
    token = item.item_instance_id.hex
    slot_code = SLOT_CODES[item.slot]
    swap = InlineKeyboardButton(text="🔄 Trocar", callback_data=f"eq:c:{slot_code}:{version}")
    rows: list[list[InlineKeyboardButton]] = []
    if item.passive_options:
        rows.append(
            [InlineKeyboardButton(text="🌟 Escolher Passiva", callback_data=f"em:p:{token}")]
        )
    rows.append([swap])
    if item.equipped:
        rows.append(
            [
                InlineKeyboardButton(
                    text="❌ Desequipar", callback_data=f"eq:u:{slot_code}:{version}:{context}"
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(
                text="⭐ Desfavoritar" if item.favorite else "⭐ Favoritar",
                callback_data=f"em:f:{token}:{item.item_version}:{version}",
            )
        ]
    )
    back = _root_callback(item.slot) if context == "s" else "inventory:back"
    rows.extend(back_home(back))
    return Screen(
        "\n\n".join(parts),
        CHARACTER_SKIN,
        InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
    )


def root_page_for_slot(slot: EquipmentSlot) -> int:
    """Página (0 ou 1) da lista de Equipamentos onde fica a posição."""
    index = next(i for i, (item_slot, _, _) in enumerate(ROOT_SLOTS) if item_slot == slot)
    return 1 if index >= ROOT_SLOTS_PER_PAGE else 0


def _root_callback(slot: EquipmentSlot) -> str:
    """Volta para a página de Equipamentos onde fica a posição."""
    return "eq:r:1" if root_page_for_slot(slot) else "eq:r"


def render_equipment_candidates(view: EquipmentCandidatesView, page: int = 0) -> Screen:
    """Seleção: até 6 peças compatíveis por página; o botão com o nome equipa direto."""
    back = back_home(_root_callback(view.slot))
    title = f"<b>{escape(ROOT_TITLE)}</b>"
    if view.blocked_by_two_handed or not view.candidates:
        text = (
            escape(BLOCKED_SLOT_TEXT)
            if view.blocked_by_two_handed
            else f"<i>{escape(EMPTY_CANDIDATES_TEXT)}</i>"
        )
        return Screen(
            f"{title}\n\n{text}",
            CHARACTER_SKIN,
            InlineKeyboardMarkup(inline_keyboard=back),
            parse_mode="HTML",
        )
    page, pages, start = page_bounds(len(view.candidates), page, CANDIDATES_PER_PAGE)
    shown = view.candidates[start : start + CANDIDATES_PER_PAGE]
    blocks = []
    for item in shown:
        lines = [f"{rarity_emoji(item.rarity)} <b>{escape(_item_name(item))}</b>"]
        lines.append(_field("📈", "Nível", str(item.item_level)))
        lines.extend(stat_lines(item))
        blocks.append("\n".join(lines))
    version = view.combat_configuration_version
    # Arma de 1 mão vai nas duas: o botão diz em qual mão equipar.
    hand = f":{SLOT_CODES[view.slot]}" if view.slot in _HANDS else ""
    rows = [
        [
            InlineKeyboardButton(
                text=f"{rarity_emoji(item.rarity)} {_item_name(item)}",
                callback_data=f"eq:e:{item.item_instance_id.hex}:{version}:s{hand}",
            )
        ]
        for item in shown
    ]
    code = SLOT_CODES[view.slot]
    rows.append(page_nav(page, pages, lambda target: f"eq:c:{code}:{version}:{target}"))
    rows.extend(back)
    page_line = f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>" if pages > 1 else ""
    return Screen(
        "\n\n".join(
            part
            for part in (
                title,
                f"<i>{escape(CANDIDATES_TEXT)}</i>",
                page_line,
                "\n\n".join(blocks),
            )
            if part
        ),
        CHARACTER_SKIN,
        InlineKeyboardMarkup(inline_keyboard=[row for row in rows if row]),
        parse_mode="HTML",
    )


def _origin_lines(item: EquipmentItemView) -> list[str]:
    lines = []
    if item.armor_class_label is not None:
        lines.append(f"🛡️ Classe de Armadura · {escape(item.armor_class_label)}")
    if item.region_label is not None:
        lines.append(f"🗺️ Região · {escape(item.region_label)}")
    return lines


def _attribute_lines(item: EquipmentItemView) -> list[str]:
    lines = []
    for attribute, icon, label, percentage in ATTRIBUTE_PRESENTATION:
        value = getattr(item.contribution, attribute)
        if value == 0:
            continue
        formatted = _decimal_text(value)
        suffix = "%" if percentage else ""
        lines.append(_field(icon, label, f"+{formatted}{suffix}"))
    return lines


def _decimal_text(value: Decimal) -> str:
    rendered = format(value, "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    return rendered or "0"


def _rarity_label(value: str) -> str:
    return RARITY_LABEL.get(value.casefold(), "Raridade desconhecida")
