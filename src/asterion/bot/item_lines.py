"""Linhas de item compartilhadas por Inventário, Entregas Pendentes, Armazém e Seleção.

Só apresentação: nenhum número de jogo nasce aqui. Os atributos vêm da contribuição de
domínio já existente (``equipment_stat_contribution``) e as quantidades dos catálogos.
"""

from __future__ import annotations

from decimal import Decimal
from html import escape
from typing import Any

from asterion.bot.ui_format import mono, roman
from asterion.domain.consumables import CONSUMABLE_CATALOG, percent
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.equipment import assignment_for_item_slot, parse_equipment_slot
from asterion.domain.equipment_stats import (
    EquipmentStatContribution,
    equipment_stat_contribution,
    item_snapshot_from_persisted,
)
from asterion.domain.item_descriptions import DOT_NAMES
from asterion.domain.item_names import (
    consumable_emoji,
    display_name,
    material_emoji,
    rune_emoji,
)
from asterion.domain.item_passives import (
    passive_line,
    passive_of,
    set_description,
    set_of,
)
from asterion.domain.regional_equipment import armor_class_of
from asterion.domain.special_components import SPECIALS
from asterion.domain.weapon_metadata import resolve_weapon_metadata, weapon_definition

RARITY_EMOJI = {"Comum": "⚪️", "Raro": "🔵", "Épico": "🟣", "Lendário": "🟠", "Mítico": "🔴"}
RARITY_NAMES = {
    "comum": "Comum",
    "common": "Comum",
    "raro": "Raro",
    "rare": "Raro",
    "rara": "Raro",
    "épico": "Épico",
    "epic": "Épico",
    "épica": "Épico",
    "lendário": "Lendário",
    "legendary": "Lendário",
    "lendária": "Lendário",
    "mítico": "Mítico",
    "mythic": "Mítico",
    "mítica": "Mítico",
}
# (campo da contribuição, emoji, rótulo, é percentual)
STAT_ROWS = (
    ("attack", "⚔️", "ATQ", False),
    ("hp", "❤️", "HP", False),
    ("defense", "🛡️", "DEF", False),
    ("agility", "💨", "AGI", False),
    ("per", "🎯", "Precisão", True),
    ("crit", "💥", "Crítico", True),
    ("evasion", "⚡️", "Esquiva", True),
    ("block", "💢", "Bloqueio", True),
)
# Atributo de runa/encantamento → (emoji, rótulo).
COMPONENT_STATS = {
    "HP": ("❤️", "HP"),
    "ATQ": ("⚔️", "ATQ"),
    "DEF": ("🛡️", "DEF"),
    "AGI": ("💨", "AGI"),
    "PER": ("🎯", "Precisão"),
    "CRIT": ("💥", "Crítico"),
    "Esquiva": ("⚡️", "Esquiva"),
    "Bloqueio": ("💢", "Bloqueio"),
    **{item.effect_id: ("✨", item.label) for item in SPECIALS},
}
# Resumo de uma linha dos Consumíveis; os valores entram pelo Grau de cada item.
CONSUMABLE_SUMMARY = {
    "healing": ("❤️", "Cura {heal} HP"),
    "purification": ("✨", "Purifica 1 Efeito Negativo e cura {heal}"),
    "antidote": ("☣️", "Remove 1 DoT e cura {heal}"),
    "vigor": ("⚡", "Vigor +25%"),
    "protection": ("🔰", "Barreira {barrier} HP"),
    "dispeller": ("✨", "Dissipa Efeito Positivo · {dispels}"),
    "warding": ("🛡️", "Resguardo {wards} · 2T"),
    "blood_stone": ("❤️", "Cura {heal} HP e Barreira {barrier} · 2T"),
    "dew": ("💧", "Cura {regeneration} HP por turno · 3T"),
    "war": ("⚔️", "+{attack} ATQ e DEF · 3T"),
    "purity": ("✨", "Remove 1 Efeito Negativo e impede o tipo · {turns}T"),
    "fury": ("⚔️", "+{attack} ATQ e -{defense} DEF · 3T"),
    "last_breath": ("❤️", "Cura {heal} HP, só abaixo de 30%"),
    "oil": ("{dot_emoji}", "{dot} nos próximos 3 golpes"),
    "bomb": ("{dot_emoji}", "50% do ATQ e 2 de {dot} no inimigo"),
    "guard_break": ("🛡️", "-15% DEF do inimigo · 3T (Chefe: metade)"),
    "blinding_ash": ("⚔️", "-12% ATQ do inimigo · 3T (Chefe: metade)"),
    "hunt_oil": ("🏹", "+15% de dano em Elite e Chefe · 3 golpes"),
    "duel": ("🥃", "-10% de dano de jogador · 3T (só PvP)"),
    "gag": ("🤐", "Rival sem frascos · 2T (só PvP)"),
    "belt_upgrade": ("🎒", "Abre o {step}º espaço do Cinto"),
    "vigor_upgrade": ("⚡", "{step} Poções de Vigor por dia"),
}
DOT_EMOJI = {"poison": "☣️", "bleed": "🩸", "burn": "🔥"}
MATERIAL_ICONS = {
    "Metal": "⛏️",
    "Couro": "🐾",
    "Reagente": "🌿",
    "Essência": "💧",
}
KIND_ICON = {"consumable": "🧪", "material": "🧱", "rune": "🔷"}


def rarity_name(value: str | None) -> str | None:
    return RARITY_NAMES.get(value.casefold()) if value else None


def rarity_emoji(value: str | None) -> str:
    return RARITY_EMOJI.get(rarity_name(value) or "", "⚪️")


def decimal_text(value: Decimal) -> str:
    rendered = format(value, "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    return rendered or "0"


def equipment_name(name: str, enhancement: int) -> str:
    """``+0`` nunca aparece; só aprimoramento real."""
    return f"{name} +{enhancement}" if enhancement > 0 else name


def stat_parts(
    contribution: EquipmentStatContribution, *, attack_icon: str = "⚔️"
) -> list[tuple[str, str, str]]:
    """(emoji, rótulo, valor) de cada atributo não nulo, ex. ``("🎯", "Precisão", "+2%")``."""
    parts = []
    for attribute, icon, label, percentage in STAT_ROWS:
        value = getattr(contribution, attribute)
        if value == 0:
            continue
        parts.append(
            (attack_icon if attribute == "attack" else icon, label,
             f"+{decimal_text(value)}{'%' if percentage else ''}")
        )  # fmt: skip
    return parts


def stat_lines(
    contribution: EquipmentStatContribution | None,
    *,
    attack_icon: str = "⚔️",
    full: EquipmentStatContribution | None = None,
) -> list[str]:
    """Molde único dos atributos de uma peça (Inventário, Equipamentos e Trocar equipamento).

    Primários (ATQ, HP, DEF, AGI) ficam lado a lado, 2 por linha, sempre antes dos
    subatributos. Cada subatributo (Precisão, Crítico, Esquiva, Bloqueio) fica sozinho
    na própria linha. ``full``: valor cheio da arma usada na Secundária, entre parênteses.
    """
    if contribution is None:
        return []
    cheio = (
        {label: value for _, label, value in stat_parts(full, attack_icon=attack_icon)}
        if full is not None
        else {}
    )
    primary, secondary = [], []
    for (_, _, _, percentage), (icon, label, value) in zip(
        [row for row in STAT_ROWS if getattr(contribution, row[0]) != 0],
        stat_parts(contribution, attack_icon=attack_icon),
        strict=True,
    ):
        if cheio.get(label, value) != value:
            value = f"{value} ({cheio[label].lstrip('+')})"
        text = f"{icon} {mono(f'{value} {label}')}"
        (secondary if percentage else primary).append(text)
    lines = [" · ".join(primary[i : i + 2]) for i in range(0, len(primary), 2)]
    return lines + secondary


def stat_line(contribution: EquipmentStatContribution | None, *, attack_icon: str = "⚔️") -> str:
    """Atributos em linhas separadas pelo molde de ``stat_lines``."""
    return "\n".join(stat_lines(contribution, attack_icon=attack_icon))


def contribution_from_payload(
    *, item_id: str, slot: str | None, item_level: int | None, rarity: str | None,
    payload: dict[str, Any] | None,
) -> EquipmentStatContribution | None:  # fmt: skip
    """Contribuição de um equipamento persistido; ``None`` se o registro não for legível."""
    payload = payload or {}
    label = rarity_name(rarity)
    assignment = assignment_for_item_slot(slot or "")
    if label is None or assignment is None or item_level is None:
        return None
    try:
        snapshot = item_snapshot_from_persisted(
            item_instance_id=str(payload.get("item_instance_id") or item_id),
            equipped_slot=assignment.slot.value,
            item_slot=slot or "",
            item_level=item_level,
            rarity=label,
            payload=payload,
        )
        return equipment_stat_contribution(snapshot)
    except Exception:  # noqa: BLE001 - registro ilegível só perde a linha de atributos
        return None


def set_block(set_key: str) -> str:
    return f"🧩 {escape(set_description(set_key))}"


def passive_text(
    *, item_id: str, slot: str | None, rarity: str | None, payload: dict[str, Any] | None
) -> str | None:
    """A passiva e o set da peça; ``None`` se ela não tem nenhum."""
    label, payload = rarity_name(rarity), payload or {}
    if label is None:
        return None
    passive_id = passive_of(payload, item_instance_id=item_id, item_slot=slot or "", rarity=label)
    lines = [f"🌟 {escape(passive_line(passive_id, label))}"] if passive_id else []
    if set_key := set_of(payload.get("template_id")):
        lines.append(set_block(set_key))
    return "\n".join(lines) or None


def component_stat(attribute: str, potency: str) -> str:
    """``("PER", "2.00 p.p.")`` → ``🎯 `+2% Precisão` ``."""
    icon, label = COMPONENT_STATS.get(attribute, ("✨", attribute))
    amount = potency.replace("p.p.", "").replace("%", "").strip()
    try:
        amount = decimal_text(Decimal(amount))
    except ArithmeticError:
        return ""
    return f"{icon} {mono(f'+{amount}% {label}')}"


def _consumable_id(entry: Any) -> str:
    return (entry.payload or {}).get("consumable_id") or getattr(entry, "key", "")


def consumable_effect(item_id: str) -> tuple[str, str]:
    """``(emoji, efeito em uma linha)`` do Consumível, com os números do próprio item."""
    definition = consumable_definition(item_id)
    return ("", "") if definition is None else _definition_effect(definition)


def _definition_effect(definition) -> tuple[str, str]:
    if definition.parts:
        return "🌟", " · ".join(_definition_effect(part)[1] for part in definition.parts)
    emoji, text = CONSUMABLE_SUMMARY.get(definition.family.value, ("🧪", "Consumível"))
    text = text.format(
        heal=percent(definition.heal_fraction),
        barrier=percent(definition.barrier_fraction),
        dispels=definition.dispel_count,
        wards=definition.ward_charges,
        regeneration=percent(definition.regeneration_fraction),
        attack=percent(definition.attack_bonus),
        defense=percent(-definition.defense_change),
        turns=definition.mixture_turns,
        dot=DOT_NAMES.get(definition.dot_kind or "", ""),
        step=definition.step,
    )
    return emoji.format(dot_emoji=DOT_EMOJI.get(definition.dot_kind or "", "")), text


def _consumable_line(entry: Any) -> str:
    emoji, text = consumable_effect(_consumable_id(entry))
    return f"{emoji} {mono(text)}" if text else ""


def level_line(required: int | None, character_level: int | None = None) -> str | None:
    """``📈 Nível · 21`` de todo item que exige nível, também para quem está abaixo dele.

    Regra única das telas de item (decisão do autor, 2026-12-30).
    """
    if not required:
        return None
    return f"📈 <b>Nível</b> · {mono(str(required))}"


def consumable_level(consumable_id: str | None) -> int | None:
    item = consumable_definition(consumable_id or "")
    return item.required_level if item is not None else None


def level_suffix(name: str, item_level: int | None = None) -> str:
    """`` · Nv.21`` no fim de uma linha de recompensa; vazio se o item não exige nível."""
    if item_level is None:
        shown = display_name(name)
        item_level = next(
            (item.required_level for item in CONSUMABLE_CATALOG.values() if item.name == shown),
            None,
        )
    return f" · Nv.{item_level}" if item_level else ""


def _material_line(entry: Any) -> str:
    from asterion.bot.inventory_ui import MATERIAL_META

    payload = entry.payload or {}
    _, meta = MATERIAL_META.get(payload.get("material_id") or getattr(entry, "key", ""), ("🧱", "Material"))  # noqa: E501
    if "Grau " in meta:
        return f"✨ {mono('Grau ' + meta.split('Grau ', 1)[1])}"
    return f"🧱 {mono(meta)}"


def item_icon(entry: Any) -> str:
    """Materiais usam o emoji próprio (Fase C1); o 🧱 fica só no filtro Materiais."""
    if entry.kind == "material":
        return material_emoji(getattr(entry, "title", "") or "")
    if entry.kind == "consumable":
        return consumable_emoji(getattr(entry, "title", "") or "")
    if entry.kind == "rune":
        if getattr(entry, "rarity", None):
            return rarity_emoji(entry.rarity)  # a Runa usa o emoji da raridade (v1.4)
        return rune_emoji(getattr(entry, "title", "") or "")
    return KIND_ICON.get(entry.kind, "📦")


def list_item(position: int, entry: Any, item_id: str, *, blocked: bool = False) -> str:
    """Bloco aprovado de um item de lista:

    ``#2 🧪 **Poção de Vida** · `×4` `` + linha de atributos/efeito.
    ``entry`` é um ``InventoryEntry`` ou ``WarehouseEntry``; ``blocked`` marca ⚠️.
    """
    kind = (entry.payload or {}).get("delivery_kind") if entry.kind == "blocked_delivery" else entry.kind  # noqa: E501
    kind = kind or entry.kind
    warning = "⚠️ " if blocked else ""
    quantity = f" · {mono(f'×{entry.quantity}')}"
    if kind == "equipment":
        payload = entry.payload or {}
        name = escape(equipment_name(entry.title, int(payload.get("enhancement", 0) or 0)))
        lines = [f"#{position} {warning}{rarity_emoji(entry.rarity)} <b>{name}</b>{quantity}"]
        attributes = stat_line(
            contribution_from_payload(
                item_id=item_id, slot=entry.slot, item_level=entry.item_level,
                rarity=entry.rarity, payload=payload,
            ),
            attack_icon="🗡️",
        )  # fmt: skip
        if attributes:
            lines.append(attributes)
        if level := level_line(entry.item_level):
            lines.append(level)
        return "\n".join(lines)
    if kind == "consumable":
        icon = consumable_emoji(entry.title)
        lines = [f"#{position} {warning}{icon} <b>{escape(entry.title)}</b>{quantity}"]
        if line := _consumable_line(entry):
            lines.append(line)
        if level := level_line(consumable_level(_consumable_id(entry))):
            lines.append(level)
        return "\n".join(lines)
    if kind == "material":
        lines = [f"#{position} {warning}{item_icon(entry)} <b>{escape(entry.title)}</b>{quantity}"]
        lines.append(_material_line(entry))
        return "\n".join(lines)
    if kind == "rune":
        lines = [f"#{position} {warning}{item_icon(entry)} <b>{escape(entry.title)}</b>{quantity}"]
        if entry.grade:
            lines.append(f"✨ {mono('Grau ' + roman(int(entry.grade)))}")
        return "\n".join(lines)
    return f"#{position} {warning}📦 <b>{escape(entry.title)}</b>{quantity}"


ARMOR_TYPE_LABELS = {"veste": "Vestes", "leve": "Leve", "media": "Média", "pesada": "Pesada"}


def equipment_type_label(
    *,
    slot: str | None,
    template_id: str | None = None,
    name: str | None = None,
    payload: dict | None = None,
    weapon_type_id: str | None = None,
) -> str:
    """O que a peça é: forma da arma (Adaga), classe da armadura (Leve) ou nome do slot."""
    from asterion.bot.equipment_ui import SLOT_LABELS

    weapon = weapon_definition(weapon_type_id) if weapon_type_id else None
    if weapon is None and payload:
        weapon = resolve_weapon_metadata(payload).definition
    if weapon is not None:
        return weapon.form_label
    armor_class = (payload or {}).get("armor_class") or armor_class_of(
        slot=slot, template_id=template_id, item_name=name
    )
    if armor_class is not None:
        return ARMOR_TYPE_LABELS.get(armor_class, "Equipamento")
    try:
        return SLOT_LABELS.get(parse_equipment_slot(slot), "Equipamento")
    except ValueError:
        return "Equipamento"
