"""Bloco de missões do Menu Principal (formato aprovado pelo autor em 2026-12-28).

Um emoji por tipo, os mesmos do Diário: 🌟 principal, 🧭 secundária, 📜 contrato.
"""

from __future__ import annotations

from html import escape

from asterion.application.contracts import CLAIMED
from asterion.application.side_missions import SideDiary
from asterion.bot.region_npcs import REFUGES
from asterion.bot.ui_format import mono
from asterion.domain import side_missions as side
from asterion.domain import story
from asterion.domain.region_hubs import NpcRole

SIDE_LIMIT = 2  # o resto fica no Diário: a legenda da foto tem limite
SEARCH = "Desbravar na Região"


def _line(emoji: str, name: str, status: str) -> str:
    return f"{emoji} <b>{escape(name, quote=False)}</b> · {mono(status)}"


def _leader(region: str) -> str:
    refuge = REFUGES.get(region)
    if refuge is None:  # Alda, nas Terras do Ocaso, fica fora de ``REFUGES``
        return "Alda"
    portrait = next(npc.portrait for npc in refuge.npcs if npc.role is NpcRole.LEADER)
    return portrait.split()[0].title()


def main_line(state: story.StoryState) -> str | None:
    """A missão principal e o próximo passo; ``None`` com a história encerrada."""
    if state.kind == "done":
        following = story.next_act(state)
        if following is None:
            return None
        act = story.ACTS[following]
        return _line("🌟", act.missions[1][0], f"Ir para {act.region_label}")
    act = story.ACTS[state.act]
    if state.kind == "meet":
        mission, status = 3, SEARCH
    else:
        mission = 3 if story.epilogue_open(state) else story.mission_of(state)
        if state.kind in {"offer", "report", "reward"}:
            status = f"Falar com {_leader(act.region)}"
        elif state.kind == "lair":
            status = "Enfrentar o Covil"
        else:
            status = SEARCH
    return _line("🌟", act.missions[mission][0], status)


def side_lines(diary: SideDiary) -> list[str]:
    """Primeiro as prontas para entregar, depois as da Região atual."""
    open_ones = [
        (entry.status != "report", region != diary.current, entry.mission, entry.status)
        for region, entries in diary.regions
        for entry in entries
        if entry.status in {"active", "report"}
    ]
    lines = []
    for _, _, mission, status in sorted(open_ones)[:SIDE_LIMIT]:
        data = side.catalog()[mission]
        step = f"Entregar a {data['npc'].split()[0].title()}" if status == "report" else SEARCH
        lines.append(_line("🧭", data["name"], step))
    if len(open_ones) > SIDE_LIMIT:
        lines.append(f"➕ {mono(f'mais {len(open_ones) - SIDE_LIMIT} no Diário')}")
    return lines


def contract_lines(views) -> list[str]:
    return [
        _line("📜", view.definition.name, f"{view.progress}/{view.target}")
        for view in views
        if view.state != CLAIMED
    ]


def missions_block(*groups: list[str]) -> str | None:
    """Os grupos separados por uma linha em branco, como no modelo."""
    return "\n\n".join("\n".join(group) for group in groups if group) or None
