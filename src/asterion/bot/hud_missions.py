"""Bloco de missões do Menu Principal (formato do autor, 2026-12-28).

Título com o emoji do tipo, os mesmos do Diário: 🌟 principal, 🪶 secundária,
📜 contrato. Cada linha começa com o emoji da Região.
"""

from __future__ import annotations

from html import escape

from asterion.application.contracts import CLAIMED
from asterion.application.side_missions import SideDiary
from asterion.domain import side_missions as side
from asterion.domain import story

SIDE_LIMIT = 2  # o resto fica no Diário: a legenda da foto tem limite


def _line(act: story.Act, name: str, detail: str) -> str:
    return f"{act.region_emoji} {escape(f'{name} ({detail})', quote=False)}"


def main_line(state: story.StoryState) -> str | None:
    """A missão principal e o seu Ato; ``None`` com a história encerrada."""
    if state.kind == "done":
        number = story.next_act(state)
        if number is None:
            return None
        mission = 1
    else:
        number = state.act
        if state.kind == "meet" or story.epilogue_open(state):
            mission = 3
        else:
            mission = story.mission_of(state)
    act = story.ACTS[number]
    return _line(act, act.missions[mission][0], f"Ato {number}")


def side_lines(diary: SideDiary) -> list[str]:
    """Primeiro as prontas para entregar, depois as da Região atual."""
    open_ones = [
        (entry.status != "report", region != diary.current, entry.mission)
        for region, entries in diary.regions
        for entry in entries
        if entry.status in {"active", "report"}
    ]
    lines = []
    for _, _, mission in sorted(open_ones)[:SIDE_LIMIT]:
        act = story.ACTS[side.region_number(mission)]
        lines.append(_line(act, side.catalog()[mission]["name"], act.region_label))
    if len(open_ones) > SIDE_LIMIT:
        lines.append(f"➕ mais {len(open_ones) - SIDE_LIMIT} no Diário")
    return lines


def contract_lines(views) -> list[str]:
    return [
        _line(
            story.ACTS[int(view.definition.region[1:])],  # "R1".."R6"
            view.definition.name,
            f"{view.progress}/{view.target}",
        )
        for view in views
        if view.state != CLAIMED
    ]


def missions_block(main: str | None, sides: list[str], contracts: list[str]) -> str | None:
    """Um grupo por tipo, com título, separados por uma linha em branco."""
    groups = (
        ("🌟 Missão Principal", [main] if main else []),
        ("🪶 Missões Secundárias", sides),
        ("📜 Contratos", contracts),
    )
    text = "\n\n".join(
        "\n".join([f"<b>{title}</b>", *lines]) for title, lines in groups if lines
    )
    return text or None
