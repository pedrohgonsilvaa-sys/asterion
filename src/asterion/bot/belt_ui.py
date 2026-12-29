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
from asterion.domain.item_names import consumable_emoji

PAGE_SIZE = 8
BELT_EMOJI = "👝"
BELT_TEXT = (
    "Tiras de couro gasto, uma alça para cada frasco. Na luta não há tempo de procurar mais "
    "nada: só vale o que está aqui. Quando o combate termina, ou quando você descansa, as alças "
    "vazias se enchem de novo com o que ainda há no Inventário."
)
AUTOMATIC_TEXT = (
    "Se você não escolher nada, a próxima luta começa com as suas Poções de Cura mais fortes. "
    "Mas o Cinto é seu: escolha o que vai em cada alça."
)
LOCKED_TEXT = "⚔️ <i>O Cinto não muda durante uma luta ou uma atividade.</i>"
EMPTY_TEXT = "Nenhum frasco no Cinto nem no Inventário. A loja da Região vende os primeiros."
ERRORS = {
    "locked": "O Cinto não muda durante uma luta ou uma atividade.",
    "full": "Não há mais espaço no Cinto. Tire um frasco primeiro.",
    "grand": "Só cabe 1 Grande Mistura no Cinto.",
    "level": "Seu nível ainda não alcança este frasco.",
    "bag_full": "O Inventário já tem 99 deste frasco. Não cabe mais nenhum.",
    "unavailable": "Este frasco não está mais disponível.",
}

# O índice no catálogo cabe no botão; o id inteiro passaria do limite do Telegram.
_IDS = tuple(CONSUMABLE_CATALOG)


def belt_item_id(index: str) -> str | None:
    return _IDS[int(index)] if index.isdecimal() and int(index) < len(_IDS) else None


def _missing(entry: BeltEntry) -> str:
    verb = "Falta" if entry.missing == 1 else "Faltam"
    return f"⚠️ {verb} {entry.missing} deste item."


def _block(number: int, entry: BeltEntry, level: int) -> str:
    return "\n".join(
        part
        for part in (
            f"#{number} {consumable_emoji(entry.name)} <b>{escape(entry.name)}</b>",
            level_line(entry.required_level, level),
            consumable_summary(entry.item_id),
            field("🎒", "Cinto", f"{entry.on_belt}/{entry.target}") if entry.target else None,
            field("📦", "Inventário", f"{entry.in_bag}"),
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
        for number, entry in enumerate(shown, start + 1):
            index = _IDS.index(entry.item_id)
            label = f"#{number} {consumable_emoji(entry.name)}"
            rows.append(
                [
                    button(label, f"belt:item:{index}:{page}"),
                    button("➕", f"belt:set:{index}:{entry.target + 1}:{page}"),
                    button("➖", f"belt:set:{index}:{max(0, entry.target - 1)}:{page}"),
                ]
            )
        if any(entry.missing and entry.in_bag for entry in view.entries):
            rows.append([button(f"{BELT_EMOJI} Encher agora", "belt:fill")])
    listing = "\n\n".join(
        _block(number, entry, view.level) for number, entry in enumerate(shown, start + 1)
    )
    return Screen(
        blocks(
            f"{BELT_EMOJI} <b>Cinto</b>",
            f"<i>{escape(BELT_TEXT if view.configured else f'{BELT_TEXT} {AUTOMATIC_TEXT}')}</i>",
            field("📄", "Página", f"{page + 1}/{pages}") if pages > 1 else None,
            "\n".join(
                (
                    field("🗳️", "Espaços", f"{view.used}/{view.slots}"),
                    field("🎒", "Cinto", f"{view.loaded}"),
                    field("📦", "Inventário", f"{sum(entry.in_bag for entry in view.entries)}"),
                )
            ),
            _next_slot(view),
            LOCKED_TEXT if view.locked else None,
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
