"""História em 6 atos, Ato 2: catálogo, variantes, marcas do Ato 1, telas e imagens."""

import re
import runpy
from dataclasses import replace
from itertools import product
from pathlib import Path

import pytest

from asterion.application.story import DiaryPage, StoryView
from asterion.bot.asset_catalog import build_asset_images, npc_key, story_art_key
from asterion.bot.refuge_ui import render_refuge_local, render_region_npc
from asterion.bot.story_lair_texts import LAIR_CLOSED, LAIR_TEXTS
from asterion.bot.story_ui import FAR_AWAY, render_diary_main, render_story
from asterion.bot.world_ui import render_adventure
from asterion.domain import story
from asterion.domain.region_hubs import NpcRole
from asterion.domain.story import StoryError, StoryState
from asterion.domain.story_lair import BERCO_LAIR_ID

ROOT = Path(__file__).resolve().parents[1]
ACT = story.ACTS[2]
SCREENS = story.screens(2)
PLAYABLE = [key for key in SCREENS if key != story.ITEM_SCREEN]


def _plain(text):
    return re.sub(r"<[^>]+>", "", text)


def _buttons(screen):
    return {b.text: b.callback_data for row in screen.keyboard.inline_keyboard for b in row}


def _at(node, *marks):
    return StoryState(2, node, frozenset(marks))


def test_catalog_matches_the_approved_document():
    builder = runpy.run_path(str(ROOT / "scripts/build_story_catalog.py"))
    assert builder["build_all"](2) == {"screens": SCREENS, "diary": story.diary(2)}


def test_every_scene_button_is_the_approved_one_and_leads_to_a_screen():
    for scene, options in ACT.scenes.items():
        assert {o.label for o in options} == set(SCREENS[scene]["buttons"])
        assert all(option.screen in SCREENS for option in options)
    for versions in ACT.variants.values():
        assert all(version.screen in SCREENS for version in versions)


@pytest.mark.parametrize("key", PLAYABLE)
def test_screen_fits_a_telegram_caption_and_its_buttons(key):
    options = tuple(enumerate(o.label for o in ACT.scenes.get(key, ())))
    paid = key in story.paid_screens(2)
    view = StoryView(key, 999999, None, 2, options=options, rewards=(900, 200) if paid else None)
    screen = render_story(view)
    assert len(_plain(screen.text)) <= 1024
    assert sorted(_buttons(screen)) == sorted(SCREENS[key]["buttons"])
    assert all(len(data.encode()) <= 64 for data in _buttons(screen).values())
    assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)
    assert "story:lair" not in _buttons(screen).values()


@pytest.mark.parametrize(
    ("base", "marks", "expected"),
    [
        ("1.1", ("porta_fechada", "folha"), "1.1A"),
        ("1.1", ("porta_aberta", "tessa"), "1.1B"),
        ("1.1", ("porta_tessa", "tessa"), "1.1C"),
        ("1.1", ("porta_tessa", "folha"), "1.1D"),
        ("1.1", ("porta_tessa", "rosto_coberto"), "1.1E"),
        ("1.5", ("orsk_livre",), "1.5A"),
        ("1.5", ("orsk_expulso",), "1.5B"),
        ("1.5", ("orsk_livre", "raizes"), "1.5C"),
        ("1.5", ("orsk_expulso", "raizes"), "1.5D"),
        ("1.6", (), "1.6"),
        ("1.6", ("ponte",), "1.6B"),
        ("2.5", ("caderno", "orsk_livre"), "2.5A"),
        ("2.5", ("caderno", "orsk_expulso"), "2.5B"),
        ("2.5", ("segredo", "orsk_expulso"), "2.5C"),
        ("2.5", ("fogo", "orsk_expulso"), "2.5D"),
    ],
)
def test_variant_follows_the_marks(base, marks, expected):
    assert story.variant(2, base, frozenset(marks)).screen == expected


def test_variant_scenes_and_answers():
    assert story.proceed(_at("screen:1.2B", "corte")).node == "screen:1.3D"
    assert story.proceed(_at("screen:1.2C", "ponte")).node == "screen:1.3"
    for mark in ("resina", "faca"):
        assert story.proceed(_at("screen:1.3A", mark), fight_won=True).node == "screen:1.4D"
    taught = story.choose(_at("screen:1.4", "no"), 1)
    assert taught.node == "screen:1.4E" and {"orsk_livre", "suspeita"} <= taught.marks
    plain = story.choose(_at("screen:1.4"), 1)
    assert plain.node == "screen:1.4B" and "suspeita" not in plain.marks
    # O "vael" do Ato 1 não mexe na 2.2B do Ato 2, que tem o mesmo número.
    assert story.choose(_at("screen:2.2", "vael"), 1).node == "screen:2.2B"
    assert story.choose(_at("screen:3.3", "ilse"), 1).node == "screen:3.3D"
    assert story.proceed(_at("screen:3.4", "porta_tessa")).node == "screen:3.5D"
    assert story.choose(_at("screen:3.5D", "porta_tessa"), 2).node == "screen:3.5C"
    assert story.choose(_at("screen:3.5", "orsk_expulso"), 2).node == "screen:3.5E"


def test_act_one_lair_marks_do_not_skip_the_scene_of_act_two():
    old = _at("lair:3.2", "linha", "em_grupo")
    assert not story.lair_ready(old)
    entered = story.enter_lair(old, group=False)
    assert entered.node == "screen:3.3"
    answered = story.proceed(story.choose(entered, 0))
    assert answered.node == "lair:3.2" and story.lair_ready(answered)
    assert ACT.lair_group not in answered.marks
    # E as marcas do Ato 1 continuam valendo o mesmo lá.
    assert story.lair_ready(replace(old, act=1))


def test_next_act_opens_only_after_the_previous_one_is_done():
    done = StoryState(1, "done:3", frozenset({"linha", "porta_aberta"}), 3)
    assert story.next_act(done) == 2
    begun = story.begin_act(done, 2)
    assert (begun.act, begun.node, begun.misses) == (2, "offer:1", 0)
    assert begun.marks == done.marks
    for state in (StoryState(1, "meet:3"), begun, StoryState(max(story.ACTS), "done:3")):
        assert story.next_act(state) is None
        with pytest.raises(StoryError):
            story.begin_act(state, 2)


def test_every_path_reaches_the_npc_or_the_lair():
    seen: set[str] = set()
    starts = product(
        ("porta_fechada", "porta_aberta", "porta_tessa"), ((), ("no", "ilse", "orsk_expulso"))
    )
    pending = [
        _at(f"screen:{scene}", door, *extra)
        for door, extra in starts
        for scene in ("1.2", "2.2", "3.3", "3.4")
    ]
    visited = set()
    while pending:
        state = pending.pop()
        if state in visited:
            continue
        visited.add(state)
        if state.kind == "screen":
            seen.add(state.value)
        if state.kind == "report":
            assert story.talk_screen(state) in SCREENS
        elif state.kind == "lair":
            continue
        elif options := story.scene_options(state):
            pending += [story.choose(state, index) for index in range(len(options))]
        else:
            pending.append(story.proceed(state, fight_won=True))
    others = story.accept_screens(2) | story.report_screens(2) | story.paid_screens(2)
    assert seen == set(PLAYABLE) - others - {"0.1", "3.2", "3.9"}


def test_diary_pages_fit_and_open_on_the_current_act():
    texts = story.diary(2)
    pages = [
        DiaryPage(1, "Terras do Ocaso", (story.diary()["done"]["act"],), None, None),
        DiaryPage(2, "Vales dos Enforcados", (texts["1"]["act"],), "Cordas na Névoa", None),
    ]
    screen = render_diary_main(tuple(pages))
    assert "2/6" in screen.text and "🪢 <b>Ato 2, Vales dos Enforcados</b>" in screen.text
    assert texts["waiting"]["mission"] in screen.text and "Alda" not in screen.text
    assert "1/6" in render_diary_main(tuple(pages), 0).text
    assert "<b>Ato 6, Confins do Véu</b>" in render_diary_main(tuple(pages), 5).text
    for moment, found in texts.items():
        page = DiaryPage(2, "Vales dos Enforcados", (found.get("act", texts["1"]["act"]),),
                         "Cordas na Névoa", found.get("mission"))
        assert len(_plain(render_diary_main((pages[0], page)).text)) <= 1024, moment


def test_lair_texts_are_the_ones_in_the_document():
    document = (ROOT / "docs/specs/ASTERION_HISTORIA_ATO_2_TELAS_PROPOSTA_2026-12-25.md")
    section = document.read_text(encoding="utf-8").split("# TEXTOS DA LUTA NO BERÇO")[1]
    approved = {
        line[1:-1]
        for line in section.split("# IMAGENS QUE FALTAM")[0].splitlines()
        if line.startswith("_")
    }
    shown = {LAIR_CLOSED[BERCO_LAIR_ID]}
    for value in LAIR_TEXTS[BERCO_LAIR_ID].values():
        for found in value.values():
            found = found if isinstance(found, dict) else {0: found}
            for text in found.values():
                for part in (text,) if isinstance(text, str) else text:
                    shown.update(re.findall(r"<i>(.*?)</i>", part))
    # A virada de fase é do chefe (``boss_phase_texts``), não do covil.
    phase = {line for line in approved if "três raízes" in line.lower()}
    assert shown == approved - phase


def test_each_region_leader_shows_only_its_own_story():
    dara = render_region_npc("vde", NpcRole.LEADER, mission="🌫️ Cordas na Névoa")
    assert _buttons(dara)["🌫️ Cordas na Névoa"] == "story:talk"
    assert "Alda" not in dara.text
    hub = render_refuge_local("vde", ("🍞 Ansel", 2))
    assert _buttons(hub)["🍞 Ansel"] == "story:begin:2"
    assert "🍞 Ansel" not in _buttons(render_refuge_local("vde"))
    assert _buttons(render_adventure("vde", ACT.lair_label))[ACT.lair_label] == "story:lair:2"
    old = _buttons(render_adventure("tdo", "🚪 Câmara do Poente"))
    assert old["🚪 Câmara do Poente"] == "story:lair"
    assert "Ocaso" not in FAR_AWAY[2]


def test_missing_art_uses_the_placeholder_and_the_final_file_enters_by_itself(tmp_path):
    def touch(path):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_bytes(b"x")

    vales = "missions/vales dos enforcados"
    touch(f"{vales}/s12_os_nomes_presos_a_madeira.v04.jpg")
    touch("maps/vales dos enforcados/vigilia.v01.jpg")
    touch("npcs/vales_dos_enforcados/dara_venn.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(2, "2.2")].endswith("s12_os_nomes_presos_a_madeira.v04.jpg")
    assert images[story_art_key(2, "0.1")].endswith("vigilia.v01.jpg")
    assert images[story_art_key(2, "item")] == images[npc_key("dara venn")]
    touch(f"{vales}/a2_a_raiz_dos_nomes.v01.jpg")
    touch("npcs/vales_dos_enforcados/retrato_ansel_tarn.v01.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(2, "2.2C")] == f"file:{vales}/a2_a_raiz_dos_nomes.v01.jpg"
    assert images[story_art_key(2, "0.1")].endswith("retrato_ansel_tarn.v01.jpg")


def test_every_story_image_exists_in_the_repository():
    if not (ROOT / "assets/missions").is_dir():
        pytest.skip("sem a pasta assets")
    images = build_asset_images((), ROOT / "assets")
    for act in story.ACTS:
        for key in story.screens(act):
            if key == story.ITEM_SCREEN:
                continue
            image = render_story(StoryView(key, 1, None, act)).image_key
            assert image in images, (act, key, image)
    assert images[BERCO_LAIR_ID].endswith("p12_a_matriarca_das_raizes.v02.jpg")


def test_diary_menu_and_empty_sections():
    from asterion.bot.story_ui import (
        render_diary_contracts,
        render_diary_menu,
        render_diary_side,
    )

    menu = _buttons(render_diary_menu())
    assert [data for data in menu.values() if data.startswith("story:")] == [
        "story:diary:main",
        "story:diary:side",
        "story:diary:ctr",
    ]
    assert "story:diary:ctr" not in _buttons(render_diary_menu(contracts=False)).values()
    for screen in (render_diary_side(), render_diary_contracts(())):
        assert "story:diary" in _buttons(screen).values()
