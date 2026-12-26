"""História em 6 atos, Ato 4: catálogo, variantes, marcas, telas e imagens. Sem banco."""

import re
import runpy
from pathlib import Path

import pytest

from asterion.application.story import DiaryPage, StoryView
from asterion.bot.asset_catalog import build_asset_images, npc_key, story_art_key
from asterion.bot.boss_phase_texts import PHASE_TEXTS, SHORT_LOG_TEXTS
from asterion.bot.refuge_ui import render_refuge_local, render_region_npc
from asterion.bot.story_lair_texts import LAIR_CLOSED, LAIR_TEXTS
from asterion.bot.story_ui import FAR_AWAY, render_diary_main, render_story
from asterion.bot.world_ui import render_adventure
from asterion.domain import story
from asterion.domain.region_hubs import NpcRole
from asterion.domain.story import StoryState
from asterion.domain.story_lair import MATRIZ_LAIR_ID

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs/specs/ASTERION_HISTORIA_ATO_4_TELAS_PROPOSTA_2026-12-26.md"
ACT = story.ACTS[4]
CARRIED = (
    (),
    ("verdade_praca",),
    ("verdade_lacrada",),
    ("verdade_rotas", "suspeita"),
)


def _screens():
    return story.screens(4)


def _playable():
    return [key for key in _screens() if key != story.ITEM_SCREEN]


def _plain(text):
    return re.sub(r"<[^>]+>", "", text)


def _buttons(screen):
    return {b.text: b.callback_data for row in screen.keyboard.inline_keyboard for b in row}


def _at(node, *marks):
    return StoryState(4, node, frozenset(marks))


def _walk():
    """Todas as rotas do ato, do aceite à última entrega."""
    pending = [StoryState(4, "offer:1", frozenset(marks)) for marks in CARRIED]
    visited, shown = set(), set()
    while pending:
        state = pending.pop()
        if state in visited:
            continue
        visited.add(state)
        if state.kind == "offer":
            shown.add(story.talk_screen(state))
            pending.append(story.accept(state))
        elif state.kind == "find":
            found = story.search(state, 0)
            pending.append(found)
        elif state.kind == "lair":
            if story.lair_ready(state):
                pending.append(story.lair_won(state))
            else:
                pending += [story.enter_lair(state, group=group) for group in (False, True)]
        elif state.kind == "report":
            mission = story.mission_of(state)
            shown |= {story.talk_screen(state), story.paid_screen(4, mission, state.marks)}
            pending.append(story.deliver(state))
        elif state.kind == "screen":
            shown.add(state.value)
            if options := story.scene_options(state):
                pending += [story.choose(state, index) for index in range(len(options))]
            else:
                pending.append(story.proceed(state, fight_won=True))
    return visited, shown


def test_catalog_matches_the_approved_document():
    builder = runpy.run_path(str(ROOT / "scripts/build_story_catalog.py"))
    assert builder["build_all"](4) == {"screens": _screens(), "diary": story.diary(4)}


def test_approved_rewards():
    assert [story.mission_rewards(4, m) for m in (1, 2, 3)] == [(285, 57), (330, 82), (630, 140)]


def test_every_scene_button_is_the_approved_one_and_fight_answers():
    for scene, options in ACT.scenes.items():
        assert {o.label for o in options} == set(_screens()[scene]["buttons"]), scene
    assert story.fight_screens(4) == {"1.2B", "1.4B", "2.2A", "2.2C", "2.4C"}


def test_every_route_ends_and_every_screen_is_reachable():
    visited, shown = _walk()
    ended = {state.kind for state in visited}
    assert "reward" in ended
    playable = set(_playable()) - {"0.1", "3.2", "3.7", "3.9"}
    assert shown == playable
    versions = {v.screen for found in ACT.variants.values() for v in found}
    assert versions <= shown


@pytest.mark.parametrize(
    ("base", "marks", "expected"),
    [
        ("1.1", ("verdade_praca",), "1.1A"),
        ("1.1", ("verdade_lacrada",), "1.1B"),
        ("1.1", ("verdade_rotas",), "1.1C"),
        ("1.1", (), "1.1A"),
        ("1.3", ("cano_quebrado",), "1.3D"),
        ("1.3", ("ramal",), "1.3E"),
        ("1.3", ("ritmo",), "1.3"),
        ("1.5", ("edda_levada", "ajuste"), "1.5D"),
        ("1.5", ("ajuste",), "1.5C"),
        ("1.5", ("edda_levada",), "1.5B"),
        ("1.5", (), "1.5A"),
        ("1.6", ("ramal",), "1.6B"),
        ("2.1", ("verdade_lacrada",), "2.1B"),
        ("2.1", ("verdade_rotas",), "2.1C"),
        ("2.1", (), "2.1A"),
        ("2.2A", ("ritmo",), "2.2D"),
        ("2.3", ("suspeita",), "2.3D"),
        ("2.4", ("edda_levada", "edda_sabe"), "2.4E"),
        ("2.4", ("edda_sabe",), "2.4D"),
        ("2.4B", ("edda_levada",), "2.4F"),
        ("2.5", ("pagina",), "2.5B"),
        ("2.5", (), "2.5A"),
        ("3.0", ("despedida", "miro_ouve"), "3.0E"),
        ("3.0", ("despedida",), "3.0B"),
        ("3.0", ("prometeu",), "3.0C"),
        ("3.0", ("miro_ouve",), "3.0A"),
        ("3.1", ("miro_ouve",), "3.1B"),
        ("3.1", (), "3.1A"),
        ("3.3A", ("desligar",), "3.3D"),
        ("3.5B", ("nomes",), "3.5D"),
        ("3.6", ("edda_levada",), "3.6B"),
        ("3.6", (), "3.6A"),
    ],
)
def test_variant_follows_the_marks(base, marks, expected):
    assert story.variant(4, base, frozenset(marks)).screen == expected


def test_rhythm_skips_the_fight_in_the_ward():
    assert story.needs_fight(story.choose(_at("screen:2.2"), 0))
    calm = story.choose(_at("screen:2.2", "ritmo"), 0)
    assert calm.node == "screen:2.2D" and not story.needs_fight(calm)
    assert story.proceed(calm).node == "screen:2.3"


def test_telling_the_truth_keeps_the_mark_in_both_versions():
    for marks, screen in (((), "2.4B"), (("edda_levada",), "2.4F")):
        chosen = story.choose(_at("screen:2.4", *marks), 1)
        assert chosen.node == f"screen:{screen}" and "despedida" in chosen.marks


def test_the_night_comes_between_the_plate_and_the_big_choice():
    night = story.proceed(_at("screen:3.4", "prometeu"))
    assert night.node == "screen:3.0C"
    assert story.diary_moment(night) == ("3", "3.report", 3, False)
    assert story.proceed(night).node == "screen:3.5"
    # Os outros atos continuam indo da placa direto para a escolha.
    for act in (1, 2, 3):
        assert story.proceed(StoryState(act, "screen:3.4")).node.startswith("screen:3.5")


def test_older_lair_marks_do_not_skip_the_scene_of_act_four():
    old = _at("lair:3.2", "linha", "a2_velha", "a3_medida", "a3_em_grupo")
    assert not story.lair_ready(old)
    answered = story.proceed(story.choose(story.enter_lair(old, group=True), 0))
    assert answered.node == "lair:3.2" and story.lair_ready(answered)
    assert "a4_em_grupo" in answered.marks


def test_next_act_opens_after_act_three():
    done = StoryState(3, "done:3", frozenset({"verdade_praca"}))
    assert story.next_act(done) == 4
    begun = story.begin_act(done, 4)
    assert (begun.act, begun.node, begun.marks) == (4, "offer:1", done.marks)
    assert story.next_act(StoryState(4, "done:3")) is None


def test_every_screen_fits_a_telegram_caption_and_its_buttons():
    for key in _playable():
        options = tuple(enumerate(o.label for o in ACT.scenes.get(key, ())))
        paid = key in story.paid_screens(4)
        view = StoryView(
            key, 999999, None, 4, options=options, rewards=(900, 200) if paid else None
        )
        screen = render_story(view)
        assert len(_plain(screen.text)) <= 1024, key
        assert sorted(_buttons(screen)) == sorted(_screens()[key]["buttons"]), key
        assert all(len(data.encode()) <= 64 for data in _buttons(screen).values())
        assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)
        assert not re.search(r"<i>(?:(?!</i>).)*(<b>|\*\*)", screen.text, re.S), key


def test_words_that_must_not_appear():
    text = str(_screens()) + str(story.diary(4)) + str(LAIR_TEXTS[MATRIZ_LAIR_ID])
    for word in ("Oren", "Thorin", "Regência", "Convergência", "sabotagem"):
        assert not re.search(rf"\b{word}\b", text, re.I), word


def test_diary_pages_fit():
    texts = story.diary(4)
    first = DiaryPage(1, "Terras do Ocaso", (story.diary()["done"]["act"],), None, None)
    for moment, found in texts.items():
        page = DiaryPage(4, "Várzeas Carmesins", (found.get("act", texts["1"]["act"]),),
                         "O Pulso sob a Lama", found.get("mission"))
        screen = render_diary_main((first, page))
        assert "🥀 <b>Ato 4, Várzeas Carmesins</b>" in screen.text
        assert len(_plain(screen.text)) <= 1024, moment
    assert set(texts) == set(story.diary(3))


def test_lair_texts_are_the_ones_in_the_document():
    section = SPEC.read_text(encoding="utf-8").split("# TEXTOS DA LUTA NA CÂMARA")[1]
    approved = {
        line[1:-1]
        for line in section.split("# IMAGENS QUE FALTAM")[0].splitlines()
        if line.startswith("_") and line.endswith("_")
    }
    shown = {LAIR_CLOSED[MATRIZ_LAIR_ID]}
    for value in LAIR_TEXTS[MATRIZ_LAIR_ID].values():
        for found in value.values():
            found = found if isinstance(found, dict) else {0: found}
            for text in found.values():
                for part in (text,) if isinstance(text, str) else text:
                    shown.update(re.findall(r"<i>(.*?)</i>", part))
    # A virada de fase é do chefe (``boss_phase_texts``), não do covil.
    phase = {
        re.sub(r"<[^>]+>", "", PHASE_TEXTS["varzeas.matriz.lair.ii"][0]),
        SHORT_LOG_TEXTS["varzeas.matriz.lair.ii"],
    }
    assert phase <= approved and shown == approved - phase


def test_sera_morn_and_the_port_show_the_story():
    morn = render_region_npc("varzeas", NpcRole.LEADER, mission="🫀 O Pulso sob a Lama")
    assert _buttons(morn)["🫀 O Pulso sob a Lama"] == "story:talk"
    hub = render_refuge_local("varzeas", ("🍞 Ansel", 4))
    assert _buttons(hub)["🍞 Ansel"] == "story:begin:4"
    adventure = render_adventure("varzeas", ACT.lair_label)
    assert _buttons(adventure)[ACT.lair_label] == "story:lair:4"
    assert "Várzeas" in FAR_AWAY[4]


def test_missing_art_uses_the_placeholder_and_the_final_file_enters_by_itself(tmp_path):
    def touch(path):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_bytes(b"x")

    folder = "missions/varzeas carmesins"
    for name in ("p20_o_pulso_sob_a_lama.v04", "s23_fluxo_de_emergencia.v02",
                 "p24_a_matriz_rubra.v04", "s22_protocolos_sem_paciente.v01"):
        touch(f"{folder}/{name}.jpg")
    touch("maps/varzeas carmesins/porto.v01.jpg")
    touch("npcs/varzeas_carmesins/sera_morn.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(4, "0.1")].endswith("porto.v01.jpg")
    assert images[story_art_key(4, "1.3B")].endswith("p20_o_pulso_sob_a_lama.v04.jpg")
    assert images[story_art_key(4, "3.0C")].endswith("s22_protocolos_sem_paciente.v01.jpg")
    assert images[story_art_key(4, "2.4F")].endswith("s23_fluxo_de_emergencia.v02.jpg")
    assert images[story_art_key(4, "3.4")].endswith("p24_a_matriz_rubra.v04.jpg")
    assert images[story_art_key(4, "item")] == images[npc_key("sera morn")]
    assert images[MATRIZ_LAIR_ID].endswith("p24_a_matriz_rubra.v04.jpg")
    touch(f"{folder}/a4_a_casa_de_edda.v01.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(4, "1.3E")] == f"file:{folder}/a4_a_casa_de_edda.v01.jpg"


def test_every_act_four_image_exists_in_the_assets():
    assets = next(
        (p / "assets" for p in (ROOT, *ROOT.parents) if (p / "assets/missions").is_dir()), None
    )
    if assets is None:
        pytest.skip("sem a pasta assets")
    images = build_asset_images((), assets)
    for key in _playable():
        image = render_story(StoryView(key, 1, None, 4)).image_key
        assert image in images, (key, image)
    assert MATRIZ_LAIR_ID in images
