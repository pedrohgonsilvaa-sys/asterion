"""Telas da história em 6 atos (moldes em ``docs/MOLDES_HISTORIA_6_ATOS.md``).

Os textos vêm do catálogo gerado do documento aprovado; aqui só há formatação.
"""

from __future__ import annotations

from dataclasses import replace
from html import escape

from asterion.application.equipment_view import EquipmentDetailView
from asterion.application.story import DiaryPage, StoryView
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.dungeon_ui import family_key
from asterion.bot.equipment_ui import render_equipment_detail
from asterion.bot.item_lines import rarity_emoji, stat_parts
from asterion.bot.ui_format import (
    back_home,
    blocks,
    button,
    column,
    field,
    home,
    keyboard,
    number,
    page_nav,
    reward_line,
)
from asterion.domain import story
from asterion.domain.story_lair import CAMARA_LAIR_ID

CB_TALK = "story:talk"
CB_NEXT = "story:next"
CB_ALDA = "refuge:alda"
CONTINUE_LABEL = "👣 Continuar"
# A luta do covil usa a máquina das Masmorras (``dungeon_handlers``), inclusive o Grupo
# puxado pelo Líder.
LAIR_SOLO = f"dungeon:solo:{family_key(CAMARA_LAIR_ID)}"
LAIR_GROUP = f"dungeon:group:{family_key(CAMARA_LAIR_ID)}"
FAR_AWAY = "Sua história continua nas Terras do Ocaso."
STALE = "Esta tela é antiga. Toque em Desbravar para seguir a história."
# Cenas que ainda não têm arte própria (roteiro §12.3) usam a da porta.
_FALLBACK_IMAGE = {"2.4": "p5_a_porta_do_poente.v02.jpg", "3.4": "p6_o_vigia_partido.v02.jpg"}
_ACCEPT = frozenset(("1.1", "2.1", "3.1"))
_REPORT = frozenset(("1.5", "2.5A", "2.5B", "2.5C", "3.6"))
_PAID = frozenset(("1.6", "1.6B", "2.6", "3.8"))
_ITEM_EMOJI = ("⚔️", "🛡️", "💍")
DIARY_LABEL = "📖 Diário de Missões"
# Fala do Oren (decisão do autor 2026-12-25).
DIARY_EMPTY = (
    "— Suas páginas ainda estão em branco. Vá procurar a Alda no Refúgio do Ocaso: ela precisa "
    "de alguém que possa sair pela estrada e fazer uma pergunta."
)
DIARY_WAITING = "Alda espera por você no Refúgio do Ocaso. Fale com ela para saber o que vem agora."
_REGION_EMOJI = {1: "🌘"}


def _image(screen: str) -> str:
    if screen in _ACCEPT | _REPORT | _PAID | {"3.7"}:
        return npc_key("alda veyr")
    if screen == "3.9":
        return "story:p1_vozes_na_estrada.v04.jpg"
    scene = screen[:3]
    name = story.screens()[scene]["image"] or _FALLBACK_IMAGE[scene]
    return f"story:{name}"


def _body(screen: dict) -> list[str]:
    tags = {"narration": "<i>{}</i>", "strong": "<b>{}</b>", "speech": "{}"}
    # Os textos vão para o corpo da mensagem, não para atributos: aspas ficam como estão.
    return [tags[kind].format(escape(text, quote=False)) for kind, text in screen["body"]]


def _render_items(view: StoryView, title: str, narration: list[str]) -> Screen:
    """Os 3 itens, cada um com os atributos que o Inventário mostra."""
    parts = [title, *narration]
    for item in view.items:
        stats = [
            field(emoji, label, value)
            for emoji, label, value in stat_parts(item.contribution, attack_icon="🗡️")
        ]
        head = f"{rarity_emoji(item.rarity)} <b>{escape(item.name, quote=False)}</b>"
        parts.append("\n".join((head, *stats)))
    rows = [
        [button(f"{emoji} {item.name}", f"story:item:{view.version}:{index}")]
        for index, (emoji, item) in enumerate(zip(_ITEM_EMOJI, view.items, strict=True))
    ]
    return Screen(blocks(*parts), _image("3.7"), keyboard(*rows, home()), "HTML")


def render_story_item(view: StoryView, index: int) -> Screen:
    """Detalhe igual ao do Inventário, com Escolher no lugar das ações de dono."""
    detail = render_equipment_detail(
        EquipmentDetailView(view.character_id, 0, 0, view.items[0]), context="s"
    )
    take = button("✅ Escolher Item", f"story:take:{view.version}:{index}")
    return replace(
        detail, image_key=_image("3.7"), keyboard=keyboard([take], *back_home(CB_TALK))
    )


def render_diary(pages: tuple[DiaryPage, ...], page: int = 0) -> Screen:
    title = f"<b>{DIARY_LABEL}</b>"
    intro = f"<i>{escape(story.diary()['intro'], quote=False)}</i>"
    if not pages:
        parts, rows = [title, intro, escape(DIARY_EMPTY, quote=False)], []
    else:
        page = min(max(page, 0), len(pages) - 1)
        shown = pages[page]
        parts = [
            title,
            intro,
            field("📄", "Página", f"{page + 1}/{len(pages)}") if len(pages) > 1 else None,
            field(_REGION_EMOJI[shown.act], f"Ato {shown.act}", shown.region),
            f"<i>{escape(shown.narration, quote=False)}</i>",
        ]
        if shown.mission is not None:
            parts.append(field(story.MISSION_EMOJI, "Missão Atual", shown.mission))
            objective = shown.objective or DIARY_WAITING
            parts.append(f"<i>{escape(objective, quote=False)}</i>")
        rows = [
            [item] for item in page_nav(page, len(pages), lambda target: f"story:diary:{target}")
        ]
    rows.extend(back_home("refuge:oren"))
    return Screen(blocks(*parts), npc_key("oren cal"), keyboard(*rows), "HTML")


def render_story(view: StoryView) -> Screen:
    screen = story.screens()[view.screen]
    title = f"<b>{escape(screen['title'], quote=False)}</b>"
    if view.screen == "3.7":
        return _render_items(view, title, _body(screen))
    parts = [title, *_body(screen)]
    if view.rewards is not None:
        xp, crowns = view.rewards
        parts.append("🎁 <b>Recompensas:</b>")
        lines = [
            reward_line("✨", f"{number(xp)} XP"),
            reward_line("🪙", f"{number(crowns)} Coroas"),
            *(reward_line(rarity_emoji(item.rarity), item.name) for item in view.items),
        ]
        parts.append("\n".join(lines))
    if view.screen == story.LAIR_SCREEN:
        solo, group = (
            (LAIR_SOLO, LAIR_GROUP) if view.lair_ready else ("story:enter:s", "story:enter:g")
        )
        rows = [
            [button("👤 Solo", solo)],
            [button("👥 Grupo", group)],
            *back_home("adv:hub"),
        ]
    elif view.enter is not None:
        rows = [[button(CONTINUE_LABEL, LAIR_GROUP if view.enter == "group" else LAIR_SOLO)]]
    elif view.screen in _ACCEPT:
        action = button("✍️ Aceitar Missão", f"story:accept:{view.version}")
        rows = [[action], *back_home(CB_ALDA)]
    elif view.screen in _REPORT:
        action = button("✅ Concluir Missão", f"story:deliver:{view.version}")
        rows = [[action], *back_home(CB_ALDA)]
    elif view.screen in _PAID:
        rows = back_home(CB_ALDA)
    elif view.screen == "3.9":
        rows = [[button("⚔️ Desbravar", "tdo:explore")], *back_home("adv:hub")]
    elif view.options:
        rows = column(
            *(
                button(label, f"story:pick:{view.version}:{index}")
                for index, label in view.options
            )
        )
    else:
        rows = [[button(CONTINUE_LABEL, f"story:go:{view.version}")]]
    return Screen(blocks(*parts), _image(view.screen), keyboard(*rows), "HTML")
