"""Missões Secundárias: regras puras, catálogo gerado e telas."""

import json
import re

import pytest

from asterion.domain import side_missions as side
from asterion.domain import story
from asterion.domain.region_hubs import REGION_HUBS
from asterion.domain.side_missions import SideError, SideState
from scripts.build_story_catalog import (
    SIDE_SOURCES,
    SIDE_TARGET,
    SOURCES,
    TARGETS,
    build_all,
    build_side,
)

IDS = [f"S{region}.{order}" for region in range(1, 7) for order in (1, 2, 3)]


def test_catalogs_match_the_approved_documents():
    assert json.loads(SIDE_TARGET.read_text(encoding="utf-8")) == build_side()
    for act in SOURCES:  # as telas da história principal saem idênticas
        assert json.loads(TARGETS[act].read_text(encoding="utf-8")) == build_all(act)


def test_eighteen_missions_three_per_region():
    assert sorted(side.catalog()) == IDS
    for region in REGION_HUBS:
        assert len(side.missions_of(region)) == 3


def test_every_text_line_of_the_documents_is_in_the_catalog():
    shown = {
        text
        for data in side.catalog().values()
        for screen in data["screens"].values()
        for _kind, text in screen["body"]
    } | {text for data in side.catalog().values() for text in data["diary"].values()}
    for source in SIDE_SOURCES:
        for line in source.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if re.fullmatch(r"_.+_", line):
                assert line[1:-1] in shown, line
            elif line.startswith("— "):
                assert line in shown, line


@pytest.mark.parametrize("mission", IDS)
def test_mission_walks_to_done_and_has_a_fight(mission):
    data = side.catalog()[mission]
    assert any(option["fight"] for scene in data["scenes"].values() for option in scene)
    state = side.accept(SideState(mission))
    state = side.search(state, 0)
    for _ in data["scenes"]:
        state = side.choose(state, 0)
        assert side.screen_id(state) == data["scenes"][str(state.step + 1)][0]["screen"]
        state = side.proceed(state, fight_won=True)
    assert state.node == "report"
    assert side.delivery_screen(state) in data["screens"]
    assert side.deliver(state).node == "done"


def test_search_is_25_percent_and_guaranteed_on_the_eighth():
    state = side.accept(SideState("S1.1"))
    assert side.search(state, 24).node == "screen:1"
    for _ in range(7):
        state = side.search(state, 25)
        assert state.node == "find:1"
    assert side.search(state, 99).node == "screen:1"


def test_fight_answer_needs_victory_and_abandon_keeps_progress():
    state = side.search(side.accept(SideState("S1.1")), 0)
    state = side.choose(state, 0)  # Virar a Caixa leva à luta
    with pytest.raises(SideError):
        side.proceed(state)
    left = side.abandon(state)
    assert not left.active
    with pytest.raises(SideError):
        side.proceed(left, fight_won=True)
    assert side.accept(left) == state


@pytest.mark.parametrize(
    ("mission", "expected"),
    [
        ("S1.1", (30, 6)), ("S1.2", (53, 11)), ("S1.3", (63, 13)),
        ("S2.1", (68, 14)), ("S3.2", (128, 26)), ("S4.3", (175, 35)),
        ("S5.1", (180, 36)), ("S6.3", (250, 50)),
    ],
)
def test_rewards_follow_the_approved_table(mission, expected):
    assert side.rewards(mission) == expected


def test_rewards_of_all_missions_add_up():
    totals = [sum(side.rewards(mission)[i] for mission in IDS) for i in (0, 1)]
    assert totals == [2562, 516]


def test_third_mission_needs_the_act_and_the_confins_the_epilogue():
    assert side.unlocked("S3.1", story.StoryState())
    assert not side.unlocked("S3.3", story.StoryState(3, "report:3"))
    assert side.unlocked("S3.3", story.StoryState(3, "meet:3"))
    assert side.unlocked("S3.3", story.StoryState(4, "offer:1"))
    assert not side.unlocked("S6.3", story.StoryState(6, "screen:4.1"))
    assert side.unlocked("S6.3", story.StoryState(6, "done:3"))
