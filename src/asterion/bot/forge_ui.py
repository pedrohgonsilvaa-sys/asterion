"""Forja de Equipamento (refúgio): Runas, Encantamentos, Aprimorar e Desmontar (MD Mercado §10).

Só apresentação. A Forja abre num menu de ações; cada ação lista os equipamentos e a escolha
de uma peça abre a tela da operação (``equipment_modification_ui``, callbacks ``em:*``).
"""

from html import escape
from uuid import UUID

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.inventory import InventoryEntry
from asterion.bot.creation_ui import Screen
from asterion.bot.equipment_modification_ui import (
    DISMANTLE_TITLE,
    ELEVATE_TITLE,
    ENCHANTMENTS_TEXT,
    ENCHANTMENTS_TITLE,
    ENHANCE_TITLE,
    RUNES_TEXT,
    RUNES_TITLE,
)
from asterion.bot.inventory_ui import PAGE_SIZE, page_line, page_slice
from asterion.bot.item_lines import (
    contribution_from_payload,
    rarity_emoji,
    stat_parts,
)
from asterion.bot.ui_format import home, page_nav
from asterion.domain.professions import ELEVATION_TARGET

FORGE_TITLE = "⚒️ Forja Pública"
FORGE_TEXT = (
    "Prepare seus equipamentos para a próxima etapa da jornada. A Forja Pública faz o serviço "
    "na hora, mas cobra caro: o artesão de outro aventureiro costuma sair mais em conta. "
    "Procure os Serviços nas Lojas."
)
ENHANCE_LIST_TEXT = (
    "Escolha um equipamento para aumentar sua etapa de aprimoramento. Ao selecionar uma peça, "
    "a Forja Pública mostra o próximo nível, o aumento de atributo e os Fragmentos e Coroas "
    "necessários para realizar a operação."
)
DISMANTLE_LIST_TEXT = (
    "Escolha um equipamento elegível para desmontá-lo e recuperar parte dos materiais "
    "previstos pela regra de Desmontagem. A operação destrói o equipamento permanentemente "
    "e não gera Coroas."
)
REROLL_TITLE = "🎲 Reroll"
REROLL_LIST_TEXT = "Escolha um equipamento para rerrolar um de seus atributos secundários."
ELEVATE_LIST_TEXT = (
    "Escolha um equipamento Raro ou Épico para subir a raridade dele. A operação sempre dá "
    "certo e a peça ganha 1 atributo secundário. Você precisa do Ofício que fabrica a peça."
)
EMPTY_TEXT = "Nenhum equipamento disponível para esta operação."
BACK_TO_TRAINER = "refuge:darian"
# ação → (título, texto, prefixo do callback da operação, mostra o aprimoramento)
FORGE_ACTIONS = {
    "r": (RUNES_TITLE, RUNES_TEXT, "em:r", False),
    "e": (ENCHANTMENTS_TITLE, ENCHANTMENTS_TEXT, "em:e", False),
    "h": (ENHANCE_TITLE, ENHANCE_LIST_TEXT, "em:h", True),
    "d": (DISMANTLE_TITLE, DISMANTLE_LIST_TEXT, "em:d", True),
    "l": (REROLL_TITLE, REROLL_LIST_TEXT, "em:l", False),
    "v": (ELEVATE_TITLE, ELEVATE_LIST_TEXT, "em:v", True),
}


def render_forge_root() -> Screen:
    rows = [
        [
            InlineKeyboardButton(text="🔮 Runas", callback_data="forge:l:r:0"),
            InlineKeyboardButton(text="✨ Encantamentos", callback_data="forge:l:e:0"),
        ],
        [
            InlineKeyboardButton(text="⚒️ Aprimorar", callback_data="forge:l:h:0"),
            InlineKeyboardButton(text="🔧 Desmontar", callback_data="forge:l:d:0"),
        ],
        [
            InlineKeyboardButton(text="🎲 Reroll", callback_data="forge:l:l:0"),
            InlineKeyboardButton(text="🌟 Elevar", callback_data="forge:l:v:0"),
        ],
        [InlineKeyboardButton(text="↩️ Retornar", callback_data=BACK_TO_TRAINER)],
        home(),
    ]
    return Screen(
        f"<b>{FORGE_TITLE}</b>\n\n<i>{escape(FORGE_TEXT)}</i>",
        "menu.forja",
        InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
    )


def _entry_block(entry: InventoryEntry, *, show_enhancement: bool, always: bool) -> str:
    payload = entry.payload or {}
    enhancement = int(payload.get("enhancement", 0) or 0)
    title = f"{rarity_emoji(entry.rarity)} <b>{escape(entry.title)}</b>"
    if show_enhancement and (always or enhancement > 0):
        title += f" · <code>+{enhancement}</code>"
    lines = [title]
    contribution = contribution_from_payload(
        item_id=entry.key, slot=entry.slot, item_level=entry.item_level,
        rarity=entry.rarity, payload=payload,
    )  # fmt: skip
    if contribution is not None:
        for icon, label, value in stat_parts(contribution):
            lines.append(f"{icon} <b>{label}</b> · <code>{value.lstrip('+')}</code>")
    return "\n".join(lines)


def render_forge_list(
    entries: tuple[InventoryEntry, ...], action: str, page: int = 0
) -> Screen:
    title, text, prefix, show_enhancement = FORGE_ACTIONS[action]
    equipment = tuple(entry for entry in entries if entry.kind == "equipment")
    if action == "h":
        equipment = tuple(
            entry
            for entry in equipment
            if int((entry.payload or {}).get("enhancement", 0) or 0) < 10
        )
    if action == "v":
        equipment = tuple(entry for entry in equipment if entry.rarity in ELEVATION_TARGET)
    page, pages, _, shown = page_slice(equipment, page)
    rows = []
    blocks = []
    for entry in shown:
        try:
            token = UUID(entry.key).hex
        except (ValueError, TypeError):
            continue
        blocks.append(_entry_block(entry, show_enhancement=show_enhancement, always=action == "h"))
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{rarity_emoji(entry.rarity)} {entry.title}",
                    callback_data=f"{prefix}:{token}",
                )
            ]
        )
    nav = page_nav(page, pages, lambda target: f"forge:l:{action}:{target}")
    if nav:
        rows.append(nav)
    rows.append([InlineKeyboardButton(text="↩️ Retornar", callback_data="forge:root")])
    rows.append(home())
    parts = [f"<b>{escape(title)}</b>", f"<i>{escape(text)}</i>"]
    if blocks:
        parts.extend(page_line(page, pages))
        parts.append("\n\n".join(blocks))
    else:
        parts.append(EMPTY_TEXT)
    return Screen(
        "\n\n".join(parts),
        "market",
        InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
    )


__all__ = ["FORGE_ACTIONS", "PAGE_SIZE", "render_forge_list", "render_forge_root"]
