"""Telas das Missões Secundárias. Os textos vêm do catálogo; aqui só há formatação."""

from __future__ import annotations

from dataclasses import replace
from html import escape

from aiogram.types import InlineKeyboardMarkup

from asterion.application.side_missions import SideDiary, SideView
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.item_lines import level_suffix, rarity_emoji
from asterion.bot.region_npcs import REFUGES
from asterion.bot.ui_format import (
    CHARACTER_SKIN,
    back_home,
    blocks,
    button,
    column,
    field,
    keyboard,
    number,
    page_nav,
    reward_line,
)
from asterion.domain import side_missions as side
from asterion.domain import story
from asterion.domain.item_names import consumable_emoji
from asterion.domain.region_hubs import NpcRole

CONTINUE_LABEL = "👣 Continuar"
STALE = "Esta tela está desatualizada."
DIARY_TITLE = "<b>🪶 Missões Secundárias</b>"
DIARY_EMPTY = "Nenhuma missão secundária anotada por enquanto."
DIARY_TEXT = "Favores e assuntos de quem cruzou o seu caminho, guardados por Região."
_CAPTION_LIMIT = 1024
# Alda, Darian e Sila ficam fora de ``REFUGES``.
_TDO_ROLES = {
    "alda veyr": NpcRole.LEADER,
    "darian veyr": NpcRole.TRAINER,
    "sila renn": NpcRole.MERCHANT,
}


def far_away(mission: str) -> str:
    return f"Este pedido continua em {story.ACTS[side.region_number(mission)].region_label}."


def npc_role(mission: str) -> NpcRole:
    portrait = side.catalog()[mission]["npc"]
    refuge = REFUGES.get(side.region_key(mission))
    if refuge is None:
        return _TDO_ROLES[portrait]
    role = next(npc.role for npc in refuge.npcs if npc.portrait == portrait)
    # O Registrador não aparece no Refúgio: quem entrega as missões dele é o líder.
    return NpcRole.LEADER if role is NpcRole.REGISTRAR else role


def _back(mission: str) -> str:
    return f"refuge:{npc_role(mission).value}"


def add_mission_buttons(screen: Screen, role: NpcRole, missions: tuple[str, ...]) -> Screen:
    """Põe no topo do menu do NPC o botão das missões dele."""
    rows = column(
        *(
            button(side.title(mission), f"side:talk:{mission}")
            for mission in missions
            if npc_role(mission) is role
        )
    )
    if not rows:
        return screen
    return replace(
        screen,
        keyboard=InlineKeyboardMarkup(inline_keyboard=[*rows, *screen.keyboard.inline_keyboard]),
    )


def _image(screen: dict) -> str:
    name = screen["image"]
    if name.startswith(("s", "p")) and ".v" in name:
        return f"story:{name}"  # arte de cena
    return npc_key(name.rsplit(".", 1)[0].replace("_", " "))


def _italic(text: str) -> str:
    return f"<i>{escape(text, quote=False)}</i>"


def render_side(view: SideView) -> Screen:
    screens = side.catalog()[view.mission]["screens"]
    screen = screens[view.screen]
    tags = {"narration": "<i>{}</i>", "strong": "<b>{}</b>", "speech": "{}"}
    parts = [
        f"<b>{escape(screen['title'], quote=False)}</b>",
        *(tags[kind].format(escape(text, quote=False)) for kind, text in screen["body"]),
    ]
    ref = f"{view.mission}:{view.version}"
    if view.kind == "offer":
        rows = [
            [button("✍️ Aceitar Missão", f"side:accept:{ref}")],
            *back_home(_back(view.mission)),
        ]
    elif view.kind == "reminder":
        # A conversa do pedido continua à vista, com o que falta fazer logo abaixo.
        parts.append(f"🎯 {_italic(side.catalog()[view.mission]['diary']['active'])}")
        rows = [[button("❌ Abandonar", f"side:abandon:{ref}")], *back_home(_back(view.mission))]
    elif view.kind == "deliver":
        rows = [
            [button("✅ Concluir Missão", f"side:deliver:{ref}")],
            *back_home(_back(view.mission)),
        ]
    elif view.kind == "paid":
        xp, crowns = view.rewards
        parts.append("🎁 <b>Recompensas:</b>")
        parts.append(
            "\n".join(
                (
                    reward_line("✨", f"{number(xp)} XP"),
                    reward_line("🪙", f"{number(crowns)} Coroas"),
                    *(
                        [
                            reward_line(rarity_emoji(view.item[0]), view.item[1])
                            + level_suffix(view.item[1], 10 * side.region_number(view.mission))
                        ]
                        if view.item
                        else []
                    ),
                    *(
                        [
                            reward_line(consumable_emoji(view.potion), view.potion)
                            + level_suffix(view.potion)
                        ]
                        if view.potion
                        else []
                    ),
                    *([reward_line("📜", view.recipe)] if view.recipe else []),
                )
            )
        )
        rows = back_home(_back(view.mission))
    elif view.kind == "scene":
        rows = column(
            *(button(label, f"side:pick:{ref}:{index}") for index, label in view.options)
        )
    else:
        rows = [[button(CONTINUE_LABEL, f"side:go:{ref}")]]
    return Screen(blocks(*parts), _image(screen), keyboard(*rows), "HTML")


def _entry(mission: str, status: str) -> str:
    data = side.catalog()[mission]
    emoji, name = data["emoji"], data["name"]
    if status == "done":
        heading, text = f"{emoji} <b>{escape(name)}</b>", data["diary"]["done"]
    else:
        heading = (
            field(emoji, "Abandonada", name)
            if status == "abandoned"
            else f"{emoji} <b>{escape(name)}</b>"
        )
        text = data["diary"]["report" if status == "report" else "active"]
    return f"{heading}\n\n{_italic(text)}"


def _visible_length(parts: list) -> int:
    plain = blocks(*parts)
    for tag in ("<b>", "</b>", "<i>", "</i>", "<code>", "</code>"):
        plain = plain.replace(tag, "")
    return len(plain.encode("utf-16-le")) // 2


def _diary_pages(diary: SideDiary) -> list[tuple[str, list[str]]]:
    """(Região, missões) por página: a legenda da foto não pode passar do limite."""
    pages: list[tuple[str, list[str]]] = []
    for region, entries in diary.regions:
        pages.append((region, []))
        for entry in entries:
            text = _entry(entry.mission, entry.status)
            # Folga para o título, a Região, as duas descrições e o número da página.
            if pages[-1][1] and _visible_length([*pages[-1][1], text]) > _CAPTION_LIMIT - 300:
                pages.append((region, []))
            pages[-1][1].append(text)
    return pages


def render_diary_side(diary: SideDiary, page: int | None = None) -> Screen:
    """Uma página por Região. Sem ``page``, abre na Região atual."""
    pages = _diary_pages(diary)
    if not pages:
        return Screen(
            blocks(DIARY_TITLE, f"<i>{DIARY_TEXT}</i>", f"<i>{DIARY_EMPTY}</i>"),
            CHARACTER_SKIN,
            keyboard(*back_home("story:diary")),
            "HTML",
        )
    if page is None:
        page = next((i for i, (region, _) in enumerate(pages) if region == diary.current), 0)
    page = min(max(page, 0), len(pages) - 1)
    region, entries = pages[page]
    number, act = next((n, act) for n, act in story.ACTS.items() if act.region == region)
    nav = page_nav(page, len(pages), lambda target: f"story:diary:side:{target}")
    text = blocks(
        DIARY_TITLE,
        f"<i>{DIARY_TEXT}</i>",
        field("📄", "Página", f"{page + 1}/{len(pages)}") if len(pages) > 1 else None,
        f"{act.region_emoji} <b>{escape(act.region_label)}</b>",
        f"<i>{story.REGION_DESCRIPTIONS[number]}</i>",
        *entries,
    )
    return Screen(
        text,
        CHARACTER_SKIN,
        keyboard(*([nav] if nav else []), *back_home("story:diary")),
        "HTML",
    )
