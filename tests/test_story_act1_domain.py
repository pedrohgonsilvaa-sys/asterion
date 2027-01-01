"""História em 6 atos, Ato 1: catálogo de telas e regras puras."""

import re
import runpy
from dataclasses import replace
from pathlib import Path

import pytest

from asterion.application.story import DiaryPage, StoryView
from asterion.bot.story_ui import render_diary_main, render_story
from asterion.domain import story
from asterion.domain.story import StoryError, StoryState

ROOT = Path(__file__).resolve().parents[1]
# 3.7 (escolha do item) é montada com os itens e testada contra o banco.
PLAYABLE = [key for key in story.screens() if key != "3.7"]


def test_catalog_matches_the_approved_document():
    builder = runpy.run_path(str(ROOT / "scripts/build_story_catalog.py"))
    assert builder["build_all"]() == {"screens": story.screens(), "diary": story.diary()}


def test_every_scene_button_is_the_approved_one_and_leads_to_a_screen():
    for scene, options in story.ACTS[1].scenes.items():
        assert {o.label for o in options} == set(story.screens()[scene]["buttons"])
        assert all(option.screen in story.screens() for option in options)


@pytest.mark.parametrize("key", PLAYABLE)
def test_screen_fits_a_telegram_caption_and_never_has_two_speeches_in_a_row(key):
    options = tuple(enumerate(o.label for o in story.ACTS[1].scenes.get(key, ())))
    rewards = (900, 200) if key in {"1.6", "1.6B", "2.6", "3.8"} else None
    screen = render_story(StoryView(key, 1, None, options=options, rewards=rewards))
    assert len(re.sub(r"<[^>]+>", "", screen.text)) <= 1024
    kinds = [kind for kind, _ in story.screens()[key]["body"]]
    assert ("speech", "speech") not in zip(kinds, kinds[1:], strict=False)
    labels = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert sorted(labels) == sorted(story.screens()[key]["buttons"])
    assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)


def test_approved_rewards_table():
    assert [story.mission_rewards(1, m) for m in (1, 2, 3)] == [(60, 12), (105, 26), (225, 50)]
    assert [story.mission_rewards(6, m) for m in (1, 2, 3)] == [(435, 87), (480, 120), (900, 200)]


def test_scene_is_found_by_chance_or_on_the_eighth_try():
    state = story.accept(StoryState())
    assert story.search(state, 24).node == "screen:1.2"
    for tries in range(7):
        assert state.misses == tries
        state = story.search(state, 25)
        assert state.node == "find:1.2"
    assert story.search(state, 99).node == "screen:1.2"


def test_extra_screens_and_learned_step_follow_the_marks():
    at = StoryState(node="screen:1.3A", marks=frozenset({"contou"}))
    assert story.proceed(at).node == "screen:1.3D"
    assert story.proceed(story.proceed(at)).node == "screen:1.4"
    assert story.proceed(replace(at, marks=frozenset({"tessa_seguiu"}))).node == "screen:1.3E"
    assert story.proceed(replace(at, marks=frozenset())).node == "screen:1.4"
    step = StoryState(node="screen:2.2")
    assert story.choose(step, 0).node == "screen:2.2B"
    assert story.choose(replace(step, marks=frozenset({"vael"})), 0).node == "screen:2.2A"
    read = StoryState(node="screen:2.4A", marks=frozenset({"folha", "suspeita", "no"}))
    assert story.proceed(read).node == "screen:2.4E"
    quiet = StoryState(node="screen:2.4C", marks=frozenset({"rosto_coberto"}))
    assert story.proceed(quiet).node == "report:2"


def test_fight_screens_only_advance_with_a_victory():
    state = StoryState(node="screen:1.2A")
    with pytest.raises(StoryError):
        story.proceed(state)
    assert story.proceed(state, fight_won=True).node == "screen:1.3"


def test_every_path_reaches_the_npc_or_the_lair():
    pending = [StoryState(node=f"screen:{scene}") for scene in ("1.2", "2.2", "3.3", "3.4")]
    seen, ends = set(), set()
    while pending:
        state = pending.pop()
        if state in seen:
            continue
        seen.add(state)
        if state.kind == "lair":
            ends.add(state.node)
        elif state.kind == "report":
            assert story.talk_screen(state) in story.screens()
            ends.add(state.node)
        elif options := story.scene_options(state):
            pending += [story.choose(state, index) for index in range(len(options))]
        else:
            pending.append(story.proceed(state, fight_won=True))
    assert ends == {"report:1", "report:2", "report:3", "lair:3.2"}
    assert {s.value for s in seen if s.kind == "screen"} | {"2.2A"} == {
        key for key in PLAYABLE if key[:3] in story.ACTS[1].scenes or key == "3.4"
    }


def test_diary_follows_the_story_and_fits_the_caption():
    texts = story.diary()
    nodes = {
        "offer:2": ("2", "", 2, True),
        "find:1.2": ("1", "1", 1, False),
        "screen:2.4D": ("2", "2", 2, False),
        "report:1": ("1", "1.report", 1, False),
        "lair:3.2": ("3", "3", 3, False),
        "screen:3.5A": ("3", "3.report", 3, False),
        "reward:3": ("3", "3.report", 3, False),
        "done:3": ("done", "", None, False),
    }
    for node, expected in nodes.items():
        assert story.diary_moment(StoryState(node=node)) == expected
        act, mission_key, mission, _waiting = expected
        name = story.ACTS[1].missions[mission][0] if mission else None
        objective = texts[mission_key]["mission"] if mission_key else None
        page = DiaryPage(1, "Terras do Ocaso", (texts[act]["act"],), name, objective)
        text = render_diary_main((page,)).text
        assert "<b>Ato 1, Terras do Ocaso</b>" in text
        assert "Missão Atual" not in text
        assert (f"<b>{name}</b>" in text) is (mission is not None)
        assert "1/6" in text  # sempre uma página por ato
        two = render_diary_main((page, page), 1)
        assert "2/6" in two.text and len(re.sub(r"<[^>]+>", "", two.text)) <= 1024
        labels = [b.text for row in two.keyboard.inline_keyboard for b in row]
        assert labels == ["◀️ Anterior", "▶️ Próxima", "↩️ Retornar", "🏠 Menu Principal"]
    assert "em branco" in render_diary_main(()).text
