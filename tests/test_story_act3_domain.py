"""História em 6 atos, Ato 3: catálogo, variantes, marcas, telas e imagens. Sem banco."""

import re
import runpy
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
from asterion.domain.story import StoryState
from asterion.domain.story_lair import ARCONTE_LAIR_ID

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs/specs/ASTERION_HISTORIA_ATO_3_TELAS_PROPOSTA_2026-12-25.md"
ACT = story.ACTS[3]
SCREENS = story.screens(3)
PLAYABLE = [key for key in SCREENS if key != story.ITEM_SCREEN]


def _plain(text):
    return re.sub(r"<[^>]+>", "", text)


def _buttons(screen):
    return {b.text: b.callback_data for row in screen.keyboard.inline_keyboard for b in row}


def _at(node, *marks):
    return StoryState(3, node, frozenset(marks))


def test_catalog_matches_the_approved_document():
    builder = runpy.run_path(str(ROOT / "scripts/build_story_catalog.py"))
    assert builder["build_all"](3) == {"screens": SCREENS, "diary": story.diary(3)}


def test_approved_rewards():
    assert [story.mission_rewards(3, m) for m in (1, 2, 3)] == [(210, 42), (255, 64), (495, 110)]


def test_every_scene_button_is_the_approved_one_and_fight_answers():
    for scene, options in ACT.scenes.items():
        assert {o.label for o in options} == set(SCREENS[scene]["buttons"])
        assert all(option.screen in SCREENS for option in options)
    for versions in ACT.variants.values():
        assert all(version.screen in SCREENS for version in versions)
    assert story.fight_screens(3) == {"1.2C", "1.3A", "2.2B", "2.3C"}


@pytest.mark.parametrize("key", PLAYABLE)
def test_screen_fits_a_telegram_caption_and_its_buttons(key):
    options = tuple(enumerate(o.label for o in ACT.scenes.get(key, ())))
    paid = key in story.paid_screens(3)
    view = StoryView(key, 999999, None, 3, options=options, rewards=(900, 200) if paid else None)
    screen = render_story(view)
    assert len(_plain(screen.text)) <= 1024
    assert sorted(_buttons(screen)) == sorted(SCREENS[key]["buttons"])
    assert all(len(data.encode()) <= 64 for data in _buttons(screen).values())
    assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)


@pytest.mark.parametrize(
    ("base", "marks", "expected"),
    [
        ("1.1", ("tessa",), "1.1A"),
        ("1.1", ("folha",), "1.1B"),
        ("1.1", ("rosto_coberto",), "1.1C"),
        ("1.1", ("folha", "rosto_coberto"), "1.1B"),
        ("1.5", ("estrada_aberta",), "1.5A"),
        ("1.5", ("nomes_copiados",), "1.5B"),
        ("1.5", ("berco_contornado", "orsk_livre"), "1.5C"),
        ("1.5", ("berco_contornado", "orsk_expulso"), "1.5D"),
        ("1.5", ("nomes_copiados", "orsk_expulso"), "1.5B"),
        ("2.1", ("orsk_livre",), "2.1A"),
        ("2.1", ("orsk_expulso",), "2.1B"),
        ("2.5", ("medicoes",), "2.5A"),
        ("2.5", ("livro",), "2.5B"),
        ("3.1", ("brisa_ajuda",), "3.1A"),
        ("3.1", ("brisa_exposta",), "3.1B"),
        ("3.1", ("talen_deve",), "3.1C"),
        ("3.6", (), "3.6A"),
        ("3.6", ("segunda_viagem",), "3.6B"),
    ],
)
def test_variant_follows_the_marks(base, marks, expected):
    assert story.variant(3, base, frozenset(marks)).screen == expected


@pytest.mark.parametrize(
    ("screen", "mark", "scene"),
    [
        ("1.3B", "raspado", "1.4D"),
        ("2.1A", "cordel", "2.2D"),
        ("2.3A", "chute", "2.4D"),
    ],
)
def test_scene_version_follows_the_mark(screen, mark, scene):
    if screen == "2.1A":
        state = story.search(_at("find:2.2", mark), 0)
    else:
        state = story.proceed(_at(f"screen:{screen}", mark))
    assert state.node == f"screen:{scene}"


def test_variant_answers_scenes_and_marks():
    assert story.proceed(_at("screen:2.2A", "suspeita")).node == "screen:2.3D"
    assert story.choose(_at("screen:1.4D", "raspado"), 0).node == "screen:1.4E"
    assert "brisa_exposta" in story.choose(_at("screen:1.4D", "raspado"), 0).marks
    assert story.choose(_at("screen:2.2", "brisa_ajuda"), 2).node == "screen:2.2E"
    assert story.choose(_at("screen:2.2D", "cordel"), 2).node == "screen:2.2C"
    assert story.enter_lair(_at("lair:3.2", "medicoes"), group=False).node == "screen:3.3D"
    for index, answer in enumerate(("3.5D", "3.5E", "3.5F")):
        chosen = story.choose(_at("screen:3.5", "talen_deve"), index)
        assert chosen.node == f"screen:{answer}"
        assert story.proceed(chosen).node == "report:3"
    assert "verdade_rotas" in story.choose(_at("screen:3.5"), 2).marks


def test_older_lair_marks_do_not_skip_the_scene_of_act_three():
    old = _at("lair:3.2", "linha", "em_grupo", "a2_velha", "a2_em_grupo")
    assert not story.lair_ready(old)
    answered = story.proceed(story.choose(story.enter_lair(old, group=True), 0))
    assert answered.node == "lair:3.2" and story.lair_ready(answered)
    assert "a3_em_grupo" in answered.marks


def test_next_act_opens_after_act_two():
    done = StoryState(2, "done:3", frozenset({"folha"}))
    assert story.next_act(done) == 3
    begun = story.begin_act(done, 3)
    assert (begun.act, begun.node, begun.marks) == (3, "offer:1", done.marks)
    assert story.next_act(StoryState(3, "done:3")) is None


def test_every_screen_is_reachable():
    seen: set[str] = set()
    starts = product(
        ((), ("raspado", "cordel", "suspeita"), ("chute", "medicoes")),
        ((), ("brisa_ajuda",), ("talen_deve",)),
    )
    pending = [
        _at(f"screen:{story.variant(3, scene, frozenset(a + b)).screen}", *a, *b)
        for a, b in starts
        for scene in ("1.2", "2.2", "2.4", "3.3", "3.4")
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
    others = story.accept_screens(3) | story.report_screens(3) | story.paid_screens(3)
    assert seen == set(PLAYABLE) - others - {"0.1", "3.2", "3.9"}


def test_diary_pages_fit():
    texts = story.diary(3)
    first = DiaryPage(1, "Terras do Ocaso", (story.diary()["done"]["act"],), None, None)
    for moment, found in texts.items():
        page = DiaryPage(3, "Planícies de Nareth", (found.get("act", texts["1"]["act"]),),
                         "A Vila Apagada", found.get("mission"))
        screen = render_diary_main((first, page))
        assert "🌾 <b>Ato 3, Planícies de Nareth</b>" in screen.text
        assert len(_plain(screen.text)) <= 1024, moment
    assert set(texts) == set(story.diary(2))


def test_lair_texts_are_the_ones_in_the_document():
    section = SPEC.read_text(encoding="utf-8").split("# TEXTOS DA LUTA NA CÂMARA")[1]
    approved = {
        line[1:-1]
        for line in section.split("# IMAGENS QUE FALTAM")[0].splitlines()
        if line.startswith("_")
    }
    shown = {LAIR_CLOSED[ARCONTE_LAIR_ID]}
    for value in LAIR_TEXTS[ARCONTE_LAIR_ID].values():
        for found in value.values():
            found = found if isinstance(found, dict) else {0: found}
            for text in found.values():
                for part in (text,) if isinstance(text, str) else text:
                    shown.update(re.findall(r"<i>(.*?)</i>", part))
    # A virada de fase é do chefe (``boss_phase_texts``), não do covil.
    phase = {line for line in approved if "Carga" in line}
    assert len(phase) == 2 and shown == approved - phase


def test_nera_and_the_nareth_hub_show_the_story():
    nera = render_region_npc("nareth", NpcRole.LEADER, mission="🏚️ A Vila Apagada")
    assert _buttons(nera)["🏚️ A Vila Apagada"] == "story:talk"
    hub = render_refuge_local("nareth", ("🍞 Ansel", 3))
    assert _buttons(hub)["🍞 Ansel"] == "story:begin:3"
    adventure = render_adventure("nareth", ACT.lair_label)
    assert _buttons(adventure)[ACT.lair_label] == "story:lair:3"
    assert "Nareth" in FAR_AWAY[3]


def test_missing_art_uses_the_placeholder_and_the_final_file_enters_by_itself(tmp_path):
    def touch(path):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_bytes(b"x")

    folder = "missions/planicies de nareth"
    for name in ("s15_sob_o_mesmo_ceu.v01", "p17_medir_o_que_permanece.v01",
                 "p18_o_arconte_invertido.v04"):
        touch(f"{folder}/{name}.jpg")
    touch("maps/planicies de nareth/posto.v01.jpg")
    touch("npcs/planicies_de_nareth/nera_voss.jpg")
    touch("npcs/planicies_de_nareth/talen_orm.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(3, "1.3")].endswith("s15_sob_o_mesmo_ceu.v01.jpg")
    assert images[story_art_key(3, "0.1")].endswith("posto.v01.jpg")
    assert images[story_art_key(3, "3.1B")].endswith("p17_medir_o_que_permanece.v01.jpg")
    assert images[story_art_key(3, "1.4C")].endswith("talen_orm.jpg")
    assert images[story_art_key(3, "3.4")].endswith("p18_o_arconte_invertido.v04.jpg")
    assert images[story_art_key(3, "item")] == images[npc_key("nera voss")]
    assert images[ARCONTE_LAIR_ID].endswith("p18_o_arconte_invertido.v04.jpg")
    touch(f"{folder}/a3_tres_pocos.v01.jpg")
    touch("npcs/planicies_de_nareth/retrato_brisa_kol.v01.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(3, "1.3C")] == f"file:{folder}/a3_tres_pocos.v01.jpg"
    assert images[story_art_key(3, "2.2E")].endswith("retrato_brisa_kol.v01.jpg")


def test_every_act_three_image_exists_in_the_assets():
    assets = next(
        (p / "assets" for p in (ROOT, *ROOT.parents) if (p / "assets/missions").is_dir()), None
    )
    if assets is None:
        pytest.skip("sem a pasta assets")
    images = build_asset_images((), assets)
    for key in PLAYABLE:
        image = render_story(StoryView(key, 1, None, 3)).image_key
        assert image in images, (key, image)
    assert ARCONTE_LAIR_ID in images
