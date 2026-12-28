"""Bloco de missões do Menu Principal."""

from types import SimpleNamespace

from asterion.application.contracts import CLAIMED
from asterion.application.side_missions import SideDiary, SideEntry
from asterion.bot import hud_missions
from asterion.domain import story


def test_main_line_shows_the_next_step():
    first = hud_missions.main_line(story.StoryState())
    assert first == "🌟 <b>Mãos na Fuligem</b> · <code>Falar com Alda</code>"
    searching = hud_missions.main_line(story.StoryState(node="find:1"))
    assert searching.endswith("<code>Desbravar na Região</code>")


def test_main_line_covers_every_act_and_node():
    for number in story.ACTS:
        for node in ("offer:1", "report:2", "meet", "done"):
            hud_missions.main_line(story.StoryState(number, node))


def test_side_lines_put_delivery_first_and_count_the_rest():
    entries = tuple(
        SideEntry(mission, status)
        for mission, status in (("S1.1", "active"), ("S1.2", "report"), ("S1.3", "abandoned"))
    )
    other = (SideEntry("S2.1", "active"), SideEntry("S2.2", "active"))
    lines = hud_missions.side_lines(SideDiary((("tdo", entries), ("vde", other)), "tdo"))
    assert lines[0] == "🧭 <b>Luz Fria</b> · <code>Entregar a Darian</code>"
    assert lines[1].startswith("🧭 <b>Carga Perdida</b>")
    assert lines[2] == "➕ <code>mais 2 no Diário</code>"


def test_claimed_contracts_leave_the_menu():
    def view(state):
        return SimpleNamespace(
            state=state, progress=0, target=1, definition=SimpleNamespace(name="O Alfa")
        )

    assert hud_missions.contract_lines([view(CLAIMED)]) == []
    assert hud_missions.contract_lines([view("active")]) == [
        "📜 <b>O Alfa</b> · <code>0/1</code>"
    ]


def test_empty_block_is_left_out():
    assert hud_missions.missions_block([], [], []) is None
