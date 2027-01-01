"""Telas da história em 6 atos (moldes em ``docs/MOLDES_HISTORIA_6_ATOS.md``).

Os textos vêm do catálogo gerado do documento aprovado; aqui só há formatação.
"""

from __future__ import annotations

from dataclasses import replace
from html import escape

from asterion.application.contracts import ContractView
from asterion.application.equipment_view import EquipmentDetailView
from asterion.application.story import DiaryPage, StoryView
from asterion.bot.asset_catalog import npc_key, story_art_key
from asterion.bot.contracts_ui import contract_heading, entry_button, goal_lines, region_line
from asterion.bot.creation_ui import Screen
from asterion.bot.dungeon_ui import family_key
from asterion.bot.equipment_ui import render_equipment_detail
from asterion.bot.item_lines import level_suffix, rarity_emoji
from asterion.bot.ui_format import (
    CHARACTER_SKIN,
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
from asterion.domain import contracts_config as cfg
from asterion.domain import story
from asterion.domain.story_lair import LAIR_ACT

CB_TALK = "story:talk"
CB_NEXT = "story:next"
# Líder do refúgio da Região do ato: Alda, Dara, Nera, Sera Morn, Maro Keln e Sera Nol.
CB_ALDA = "refuge:alda"
CB_HUB = "refuge:local"
CONTINUE_LABEL = "👣 Continuar"
FAR_AWAY = {
    1: "Sua história continua nas Terras do Ocaso.",
    2: "Sua história continua nos Vales dos Enforcados.",
    3: "Sua história continua nas Planícies de Nareth.",
    4: "Sua história continua nas Várzeas Carmesins.",
    5: "Sua história continua nos Altos Cinéreos.",
    6: "Sua história continua nos Confins do Véu.",
}
STALE = "Esta tela é antiga. Toque em Desbravar para seguir a história."
FINISHED = "Sua história já foi contada até o fim. Ela está no Diário, no menu Personagem."
# Retrato de quem dá e paga as missões de cada ato.
_NPC = {
    1: "alda veyr", 2: "dara venn", 3: "nera voss",
    4: "sera morn", 5: "maro keln", 6: "sera nol",
}
# Telas do Ato 1 sem imagem marcada no documento (roteiro §12.3).
_FALLBACK_IMAGE = {(1, "2.4"): "p5_a_porta_do_poente.v02.jpg",
                   (1, "3.9"): "p1_vozes_na_estrada.v04.jpg"}
DIARY_LABEL = "📖 Diário de Missões"
DIARY_EMPTY = (
    "— Suas páginas ainda estão em branco. Vá procurar a Alda no Refúgio do Ocaso: ela precisa "
    "de alguém que possa sair pela estrada e fazer uma pergunta."
)
DIARY_MENU_TEXT = (
    "Um caderno de capa gasta, com o seu nome na primeira folha. Aqui fica o que a estrada "
    "já contou e o que ainda falta fazer: a história que você segue, os pedidos de quem "
    "cruzou o seu caminho e os contratos tirados do mural."
)
DIARY_SIDE_EMPTY = "Nenhuma missão secundária anotada por enquanto."
DIARY_CONTRACTS_EMPTY = "Nenhum contrato em andamento."
DIARY_MAIN_TEXT = "A história que você segue, capítulo por capítulo, na ordem em que foi vivida."
DIARY_CONTRACTS_TEXT = "Os papéis tirados do mural, e o que cada um ainda pede de você."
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


def _render_items(view: StoryView, title: str, narration: list[str]) -> Screen:
    """Os 3 itens só nos botões: atributos e efeito ficam no detalhe de cada um."""
    # A joia é acessório nos atos ímpares e artefato nos pares.
    emojis = ("⚔️", "🛡️", "💍" if view.act % 2 else "🔮")
    rows = [
        [button(f"{emoji} {item.name}", f"story:item:{view.version}:{index}")]
        for index, (emoji, item) in enumerate(zip(emojis, view.items, strict=True))
    ]
    image = _image(view.act, story.ITEM_SCREEN)
    return Screen(blocks(title, *narration), image, keyboard(*rows, home()), "HTML")


def render_story_item(view: StoryView, index: int) -> Screen:
    """Detalhe igual ao do Inventário, com Escolher no lugar das ações de dono."""
    detail = render_equipment_detail(
        EquipmentDetailView(view.character_id, 0, 0, view.items[0]), context="s"
    )
    take = button("✅ Escolher Item", f"story:take:{view.version}:{index}")
    return replace(
        detail,
        image_key=story_art_key(view.act, "item") or _image(view.act, story.ITEM_SCREEN),
        keyboard=keyboard([take], *back_home(CB_TALK)),
    )


def _diary_screen(parts: list, rows: list) -> Screen:
    return Screen(blocks(*parts), CHARACTER_SKIN, keyboard(*rows), "HTML")


def render_diary_menu(
    *, contracts: bool = True, finished: bool = False, main: bool = True
) -> Screen:
    """Capa do Diário: o que ele guarda e uma entrada por tipo de missão."""
    rows = [
        *([[button("🌟 Missões Principais", "story:diary:main")]] if main else []),
        [button("🪶 Missões Secundárias", "story:diary:side")],
        *([[button("📜 Contratos", "story:diary:ctr")]] if contracts else []),
        *back_home("character:root"),
    ]
    # Com a história contada até o fim, o Diário já está nas mãos do jogador (tela 4.8).
    intro = story.diary(6)["intro_done"]["act"] if finished else DIARY_MENU_TEXT
    return _diary_screen([f"<b>{DIARY_LABEL}</b>", f"<i>{escape(intro, quote=False)}</i>"], rows)


def _pages(page: int, total: int, kind: str) -> tuple[list, str | None]:
    """Botões Anterior/Próxima com Retornar à capa, e a linha ``Página X/Y``."""
    nav = page_nav(page, total, lambda target: f"story:diary:{kind}:{target}")
    rows = [*([nav] if nav else []), *back_home("story:diary")]
    return rows, field("📄", "Página", f"{page + 1}/{total}") if total > 1 else None


DIARY_LOCKED = "Este capítulo ainda não foi escrito na sua estrada."


def render_diary_main(pages: tuple[DiaryPage, ...], page: int | None = None) -> Screen:
    """Uma página por ato. Sem ``page``, abre na última: a do momento atual."""
    title = f"<b>🌟 Missões Principais</b>\n\n<i>{DIARY_MAIN_TEXT}</i>"
    if not pages:
        return _diary_screen(
            [title, f"<i>{escape(DIARY_EMPTY, quote=False)}</i>"], back_home("story:diary")
        )
    # Sempre uma página por ato; as dos atos ainda não abertos ficam fechadas.
    total = len(story.ACTS)
    page = len(pages) - 1 if page is None else min(max(page, 0), total - 1)
    rows, number_line = _pages(page, total, "main")
    if page >= len(pages):
        ahead = story.ACTS[page + 1]
        locked = [
            f"{ahead.region_emoji} <b>Ato {page + 1}, {escape(ahead.region_label)}</b>",
            f"<i>{DIARY_LOCKED}</i>",
        ]
        return _diary_screen([title, number_line, *locked], rows)
    shown = pages[page]
    act = story.ACTS[shown.act]
    heading = f"{act.region_emoji} <b>Ato {shown.act}, {escape(shown.region)}</b>"
    region = f"<i>{escape(story.REGION_DESCRIPTIONS[shown.act], quote=False)}</i>"
    told = [f"<i>{escape(text, quote=False)}</i>" for text in shown.narration]
    mission = []
    if shown.mission is not None:
        objective = shown.objective or _diary_waiting(shown.act)
        emoji = story.MISSION_EMOJIS[shown.mission]
        mission = [
            f"{emoji} <b>{escape(shown.mission)}</b>",
            f"<i>{escape(objective, quote=False)}</i>",
        ]
    return _diary_screen([title, number_line, heading, region, *told, *mission], rows)


def render_diary_side() -> Screen:
    """O jogo ainda não tem missões secundárias."""
    return _diary_screen(
        ["<b>🪶 Missões Secundárias</b>", f"<i>{DIARY_SIDE_EMPTY}</i>"], back_home("story:diary")
    )


def render_diary_contracts(views: tuple[ContractView, ...], page: int = 0) -> Screen:
    """Todos os aceitos numa tela, com a Região; cada botão abre o seu contrato."""
    title = f"<b>📜 Contratos</b>\n\n<i>{DIARY_CONTRACTS_TEXT}</i>"
    if not views:
        return _diary_screen([title, f"<i>{DIARY_CONTRACTS_EMPTY}</i>"], back_home("story:diary"))
    # Os do dia cabem numa página; só pagina se sobrarem muitos de dias anteriores.
    size = cfg.MINE_PAGE_SIZE
    pages = -(-len(views) // size)
    page = min(max(page, 0), pages - 1)
    shown = views[page * size : (page + 1) * size]
    rows, number_line = _pages(page, pages, "ctr")
    parts = [
        title,
        number_line,
        *(
            f"{contract_heading(view)}\n{region_line(view)}\n{goal_lines(view)}" for view in shown
        ),
    ]
    return _diary_screen(parts, [*([entry_button(view, "o", ":d")] for view in shown), *rows])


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
            *(
                reward_line(rarity_emoji(item.rarity), item.name)
                + level_suffix(item.name, item.item_level)
                for item in view.items
            ),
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
    elif view.screen[:3] == story.INTRO_SCREEN:
        rows = back_home(CB_HUB)
    elif view.screen in story.accept_screens(act):
        action = button("✍️ Aceitar Missão", f"story:accept:{view.version}")
        rows = [[action], *back_home(CB_ALDA)]
    elif view.screen in story.report_screens(act):
        action = button("✅ Concluir Missão", f"story:deliver:{view.version}")
        rows = [[action], *back_home(CB_ALDA)]
    elif view.screen == story.FINAL_SCREEN and story.ACTS[act].epilogue:
        # A recompensa final abre o epílogo, que já está gravado.
        rows = [[button(CONTINUE_LABEL, CB_NEXT)], *back_home(CB_ALDA)]
    elif view.screen in story.paid_screens(act):
        rows = back_home(CB_ALDA)
    elif view.screen[:3] == story.MEET_SCREEN:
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
