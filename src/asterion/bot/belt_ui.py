"""Tela do Cinto: o que está nele, a montagem e o que falta."""

from __future__ import annotations

from html import escape

from asterion.application.belt import BeltEntry, BeltView
from asterion.bot.combat_ui import consumable_summary
from asterion.bot.creation_ui import Screen
from asterion.bot.inventory_ui import CHARACTER_SKIN
from asterion.bot.item_lines import level_line
from asterion.bot.ui_format import (
    back_home,
    blocks,
    button,
    field,
    keyboard,
    page_bounds,
    page_nav,
)
from asterion.domain.consumables import BELT_UPGRADES, CONSUMABLE_CATALOG
from asterion.domain.item_names import consumable_emoji, consumable_short_name, pluralize_item

PAGE_SIZE = 8
BELT_TEXT = (
    "Tiras de couro gasto, uma alça para cada frasco. Na luta não há tempo de abrir a bolsa: só "
    "vale o que está aqui. Quando o combate termina, ou quando você descansa, as alças vazias se "
    "enchem de novo com o que a bolsa ainda guarda."
)
AUTOMATIC_TEXT = (
    "⚙️ <b>Montagem automática</b> · as suas Poções de Cura mais fortes. Escolha um frasco para "
    "montar do seu jeito."
)
LOCKED_TEXT = "⚔️ <i>O Cinto não muda durante uma luta ou uma atividade.</i>"
EMPTY_TEXT = "Nenhum frasco no Cinto nem na bolsa. A loja da Região vende os primeiros."
ERRORS = {
    "locked": "O Cinto não muda durante uma luta ou uma atividade.",
    "full": "Não há mais espaço no Cinto. Tire um frasco primeiro.",
    "grand": "Só cabe 1 Grande Mistura no Cinto.",
    "level": "Seu nível ainda não alcança este frasco.",
    "bag_full": "A bolsa já tem 99 deste frasco. Não cabe mais nenhum.",
    "unavailable": "Este frasco não está mais disponível.",
}

# O índice no catálogo cabe no botão; o id inteiro passaria do limite do Telegram.
_IDS = tuple(CONSUMABLE_CATALOG)


def belt_item_id(index: str) -> str | None:
    return _IDS[int(index)] if index.isdecimal() and int(index) < len(_IDS) else None


def _missing(entry: BeltEntry) -> str:
    name = pluralize_item(entry.name, entry.missing)
    verb = "Falta" if entry.missing == 1 else "Faltam"
    return f"⚠️ {verb} {entry.missing} {escape(name)}"


def _block(entry: BeltEntry, level: int) -> str:
    return "\n".join(
        part
        for part in (
            f"{consumable_emoji(entry.name)} <b>{escape(entry.name)}</b>",
            consumable_summary(entry.item_id),
            level_line(entry.required_level, level),
            field("🎒", "No Cinto", f"{entry.on_belt}/{entry.target}"),
            field("📦", "Na bolsa", f"{entry.in_bag}"),
            _missing(entry) if entry.missing else None,
        )
        if part
    )


def _next_slot(view: BeltView) -> str | None:
    """Como abrir o próximo espaço, com o Nível que ele pede."""
    if view.slots + 1 not in BELT_UPGRADES:
        return None
    level, profession, _ = BELT_UPGRADES[view.slots + 1]
    source = (
        "à venda na loja e com Alquimistas"
        if view.slots < 5
        else f"feito por Alquimistas de Ofício {profession}"
    )
    return (
        f"🎗️ <b>Próximo espaço</b> · Frasco Reforçado ({view.slots + 1}º espaço), {source}\n"
        f"{level_line(level, view.level)}"
    )


def render_belt(view: BeltView, page: int = 0) -> Screen:
    page, pages, start = page_bounds(len(view.entries), page, PAGE_SIZE)
    shown = view.entries[start : start + PAGE_SIZE]
    rows = []
    if not view.locked:
        for entry in shown:
            index = _IDS.index(entry.item_id)
            label = f"{consumable_emoji(entry.name)} {consumable_short_name(entry.name)}"
            rows.append(
                [
                    button("➖", f"belt:set:{index}:{max(0, entry.target - 1)}:{page}"),
                    button(f"{label} · {entry.target}", f"inventory:consumable:{entry.item_id}"),
                    button("➕", f"belt:set:{index}:{entry.target + 1}:{page}"),
                ]
            )
        if any(entry.missing and entry.in_bag for entry in view.entries):
            rows.append([button("🧪 Encher agora", "belt:fill")])
    listing = "\n\n".join(_block(entry, view.level) for entry in shown)
    return Screen(
        blocks(
            "🧪 <b>Cinto</b>",
            f"<i>{escape(BELT_TEXT)}</i>",
            field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
            field("🗳️", "Espaços", f"{view.used}/{view.slots}"),
            _next_slot(view),
            LOCKED_TEXT if view.locked else None,
            None if view.configured else AUTOMATIC_TEXT,
            listing or f"<i>{escape(EMPTY_TEXT)}</i>",
        ),
        CHARACTER_SKIN,
        keyboard(
            *rows,
            *([nav] if (nav := page_nav(page, pages, lambda n: f"belt:root:{n}")) else []),
            *back_home("inventory:root"),
        ),
        "HTML",
    )
