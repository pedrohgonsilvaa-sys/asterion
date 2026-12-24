"""Telas da história em 6 atos (moldes em ``docs/MOLDES_HISTORIA_6_ATOS.md``).

Os textos vêm do catálogo gerado do documento aprovado; aqui só há formatação.
"""

from __future__ import annotations

from html import escape

from asterion.application.story import StoryView
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back_home, blocks, button, column, keyboard, number, reward_line
from asterion.domain import story

CB_TALK = "story:talk"
CB_NEXT = "story:next"
CB_ALDA = "refuge:alda"
CONTINUE_LABEL = "👣 Continuar"
FAR_AWAY = "Sua história continua nas Terras do Ocaso."
STALE = "Esta tela é antiga. Toque em Desbravar para seguir a história."
# Cenas que ainda não têm arte própria (roteiro §12.3) usam a da porta.
_FALLBACK_IMAGE = {"2.4": "p5_a_porta_do_poente.v02.jpg", "3.4": "p6_o_vigia_partido.v02.jpg"}
_ACCEPT = frozenset(("1.1", "2.1", "3.1"))
_REPORT = frozenset(("1.5", "2.5A", "2.5B", "2.5C", "3.6"))
_PAID = frozenset(("1.6", "1.6B", "2.6"))


def _image(screen: str) -> str:
    if screen in _ACCEPT | _REPORT | _PAID:
        return npc_key("alda veyr")
    scene = screen[:3]
    name = story.screens()[scene]["image"] or _FALLBACK_IMAGE[scene]
    return f"story:{name}"


def _body(screen: dict) -> list[str]:
    tags = {"narration": "<i>{}</i>", "strong": "<b>{}</b>", "speech": "{}"}
    # Os textos vão para o corpo da mensagem, não para atributos: aspas ficam como estão.
    return [tags[kind].format(escape(text, quote=False)) for kind, text in screen["body"]]


def render_story(view: StoryView) -> Screen:
    screen = story.screens()[view.screen]
    parts = [f"<b>{escape(screen['title'], quote=False)}</b>", *_body(screen)]
    if view.rewards is not None:
        xp, crowns = view.rewards
        parts.append("🎁 <b>Recompensas:</b>")
        parts.append(
            "\n".join(
                (
                    reward_line("✨", f"{number(xp)} XP"),
                    reward_line("🪙", f"{number(crowns)} Coroas"),
                )
            )
        )
    if view.screen == story.LAIR_SCREEN:
        rows = [
            [button("👤 Solo", "story:enter:s")],
            [button("👥 Grupo", "story:enter:g")],
            *back_home("adv:hub"),
        ]
    elif view.screen in _ACCEPT:
        action = button("✍️ Aceitar Missão", f"story:accept:{view.version}")
        rows = [[action], *back_home(CB_ALDA)]
    elif view.screen in _REPORT:
        action = button("✅ Concluir Missão", f"story:deliver:{view.version}")
        rows = [[action], *back_home(CB_ALDA)]
    elif view.screen in _PAID:
        rows = back_home(CB_ALDA)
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
