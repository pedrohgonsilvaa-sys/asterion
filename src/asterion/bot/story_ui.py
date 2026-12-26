"""Telas da história em 6 atos (moldes em ``docs/MOLDES_HISTORIA_6_ATOS.md``).

Os textos vêm do catálogo gerado do documento aprovado; aqui só há formatação.
"""

from __future__ import annotations

from dataclasses import replace
from html import escape

from asterion.application.equipment_view import EquipmentDetailView
from asterion.application.story import DiaryPage, StoryView
from asterion.bot.asset_catalog import npc_key, story_art_key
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
from asterion.domain.story_lair import LAIR_ACT

CB_TALK = "story:talk"
CB_NEXT = "story:next"
CB_ALDA = "refuge:alda"  # líder do refúgio da Região do ato: Alda, Dara, Nera
CB_HUB = "refuge:local"
CONTINUE_LABEL = "👣 Continuar"
FAR_AWAY = {
    1: "Sua história continua nas Terras do Ocaso.",
    2: "Sua história continua nos Vales dos Enforcados.",
    3: "Sua história continua nas Planícies de Nareth.",
}
STALE = "Esta tela é antiga. Toque em Desbravar para seguir a história."
# Retrato de quem dá e paga as missões de cada ato.
_NPC = {1: "alda veyr", 2: "dara venn", 3: "nera voss"}
# Telas do Ato 1 sem imagem marcada no documento (roteiro §12.3).
_FALLBACK_IMAGE = {(1, "2.4"): "p5_a_porta_do_poente.v02.jpg",
                   (1, "3.9"): "p1_vozes_na_estrada.v04.jpg"}
DIARY_LABEL = "📖 Diário de Missões"
# Fala do Oren (decisão do autor 2026-12-25).
DIARY_EMPTY = (
    "— Suas páginas ainda estão em branco. Vá procurar a Alda no Refúgio do Ocaso: ela precisa "
    "de alguém que possa sair pela estrada e fazer uma pergunta."
)
DIARY_WAITING = "Alda espera por você no Refúgio do Ocaso. Fale com ela para saber o que vem agora."


def _diary_waiting(act: int) -> str:
    """Missão ainda não aceita. Do Ato 2 em diante o texto vem do documento do ato."""
    return DIARY_WAITING if act == 1 else story.diary(act)["waiting"]["mission"]


def _lair_fight(act: int, mode: str) -> str:
    """A luta do covil usa a máquina das Masmorras (``dungeon_handlers``), inclusive o Grupo
    puxado pelo Líder."""
    family = next(family for family, number in LAIR_ACT.items() if number == act)
    return f"dungeon:{mode}:{family_key(family)}"


def _image(act: int, screen: str) -> str:
    if key := story_art_key(act, screen):
        return key
    npc_screens = story.accept_screens(act) | story.report_screens(act) | story.paid_screens(act)
    if screen in npc_screens or screen == story.ITEM_SCREEN:
        return npc_key(_NPC[act])
    scene = screen[:3]
    name = story.screens(act)[scene]["image"] or _FALLBACK_IMAGE[act, scene]
    return f"story:{name}"


def _body(screen: dict) -> list[str]:
    tags = {"narration": "<i>{}</i>", "strong": "<b>{}</b>", "speech": "{}"}
    # Os textos vão para o corpo da mensagem, não para atributos: aspas ficam como estão.
    return [tags[kind].format(escape(text, quote=False)) for kind, text in screen["body"]]


def _level_notice(act: int, item) -> str | None:
    """Do Ato 2 em diante, avisa quem ainda não tem o Nível da peça."""
    if act < 2 or item.eligible:
        return None
    return f"⚠️ <b>Equipa no Nv. {item.item_level}</b>"


def _render_items(view: StoryView, title: str, narration: list[str]) -> Screen:
    """Os 3 itens, cada um com os atributos que o Inventário mostra."""
    parts = [title, *narration]
    for item in view.items:
        stats = [
            field(emoji, label, value)
            for emoji, label, value in stat_parts(item.contribution, attack_icon="🗡️")
        ]
        head = f"{rarity_emoji(item.rarity)} <b>{escape(item.name, quote=False)}</b>"
        notice = _level_notice(view.act, item)
        parts.append("\n".join((head, *stats, *([notice] if notice else []))))
    # A joia é acessório nos atos ímpares e artefato nos pares.
    emojis = ("⚔️", "🛡️", "💍" if view.act % 2 else "🔮")
    rows = [
        [button(f"{emoji} {item.name}", f"story:item:{view.version}:{index}")]
        for index, (emoji, item) in enumerate(zip(emojis, view.items, strict=True))
    ]
    image = _image(view.act, story.ITEM_SCREEN)
    return Screen(blocks(*parts), image, keyboard(*rows, home()), "HTML")


def render_story_item(view: StoryView, index: int) -> Screen:
    """Detalhe igual ao do Inventário, com Escolher no lugar das ações de dono."""
    detail = render_equipment_detail(
        EquipmentDetailView(view.character_id, 0, 0, view.items[0]), context="s"
    )
    take = button("✅ Escolher Item", f"story:take:{view.version}:{index}")
    notice = _level_notice(view.act, view.items[0])
    return replace(
        detail,
        text=f"{detail.text}\n\n{notice}" if notice else detail.text,
        image_key=story_art_key(view.act, "item") or _image(view.act, story.ITEM_SCREEN),
        keyboard=keyboard([take], *back_home(CB_TALK)),
    )


def render_diary(pages: tuple[DiaryPage, ...], page: int | None = None) -> Screen:
    """Uma página por ato, em ordem. Sem ``page``, abre na última: a do momento atual."""
    title = f"<b>{DIARY_LABEL}</b>"
    intro = f"<i>{escape(story.diary()['intro'], quote=False)}</i>"
    if not pages:
        parts, rows = [title, intro, escape(DIARY_EMPTY, quote=False)], []
    else:
        if page is None:
            page = len(pages) - 1
        page = min(max(page, 0), len(pages) - 1)
        shown = pages[page]
        parts = [
            title,
            intro,
            field("📄", "Página", f"{page + 1}/{len(pages)}") if len(pages) > 1 else None,
            field(story.ACTS[shown.act].region_emoji, f"Ato {shown.act}", shown.region),
            f"<i>{escape(shown.narration, quote=False)}</i>",
        ]
        if shown.mission is not None:
            parts.append(field(story.MISSION_EMOJI, "Missão Atual", shown.mission))
            objective = shown.objective or _diary_waiting(shown.act)
            parts.append(f"<i>{escape(objective, quote=False)}</i>")
        rows = [
            [item] for item in page_nav(page, len(pages), lambda target: f"story:diary:{target}")
        ]
    rows.extend(back_home("refuge:oren"))
    return Screen(blocks(*parts), npc_key("oren cal"), keyboard(*rows), "HTML")


def render_story(view: StoryView) -> Screen:
    act = view.act
    screen = story.screens(act)[view.screen]
    title = f"<b>{escape(screen['title'], quote=False)}</b>"
    if view.screen == story.ITEM_SCREEN:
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
            (_lair_fight(act, "solo"), _lair_fight(act, "group"))
            if view.lair_ready
            else ("story:enter:s", "story:enter:g")
        )
        rows = [
            [button("👤 Solo", solo)],
            [button("👥 Grupo", group)],
            *back_home("adv:hub"),
        ]
    elif view.enter is not None:
        rows = [[button(CONTINUE_LABEL, _lair_fight(act, view.enter))]]
    elif view.screen == story.INTRO_SCREEN:
        rows = back_home(CB_HUB)
    elif view.screen in story.accept_screens(act):
        action = button("✍️ Aceitar Missão", f"story:accept:{view.version}")
        rows = [[action], *back_home(CB_ALDA)]
    elif view.screen in story.report_screens(act):
        action = button("✅ Concluir Missão", f"story:deliver:{view.version}")
        rows = [[action], *back_home(CB_ALDA)]
    elif view.screen in story.paid_screens(act):
        rows = back_home(CB_ALDA)
    elif view.screen == story.MEET_SCREEN:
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
    return Screen(blocks(*parts), _image(act, view.screen), keyboard(*rows), "HTML")
