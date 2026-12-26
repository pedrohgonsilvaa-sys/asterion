"""História em 6 atos, Ato 5: catálogo, variantes, marcas, telas e imagens. Sem banco."""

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
from asterion.domain.story_lair import COLOSSO_LAIR_ID

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs/specs/ASTERION_HISTORIA_ATO_5_TELAS_PROPOSTA_2026-12-26.md"
ACT = story.ACTS[5]
# Marcas que o jogador pode trazer dos atos anteriores.
CARRIED = (
    (),
    ("hemaris_porto", "verdade_praca", "ouviu", "folha"),
    ("hemaris_lacrado", "verdade_lacrada", "hesitou", "tessa", "confiou", "limite"),
    ("hemaris_casas", "verdade_rotas", "confiou", "espelho", "suspeita"),
    ("confiou",),
    ("limite",),
    ("espelho",),
)


def _screens():
    return story.screens(5)


def _playable():
    return [key for key in _screens() if key != story.ITEM_SCREEN]


def _plain(text):
    return re.sub(r"<[^>]+>", "", text)


def _buttons(screen):
    return {b.text: b.callback_data for row in screen.keyboard.inline_keyboard for b in row}


def _at(node, *marks):
    return StoryState(5, node, frozenset(marks))


def _walk():
    """Todas as rotas do ato, do aceite à última entrega."""
    pending = [StoryState(5, "offer:1", frozenset(marks)) for marks in CARRIED]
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
            shown |= {story.talk_screen(state), story.paid_screen(5, mission, state.marks)}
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
    assert builder["build_all"](5) == {"screens": _screens(), "diary": story.diary(5)}


def test_approved_rewards():
    assert [story.mission_rewards(5, m) for m in (1, 2, 3)] == [(360, 72), (405, 101), (765, 170)]


def test_every_scene_button_is_the_approved_one_and_fight_answers():
    for scene, options in ACT.scenes.items():
        assert {o.label for o in options} == set(_screens()[scene]["buttons"]), scene
    assert story.fight_screens(5) == {"1.2B", "1.4A", "2.2B"}


def test_every_route_ends_and_every_screen_is_reachable():
    visited, shown = _walk()
    ended = {state.kind for state in visited}
    assert "reward" in ended
    # A 3.9 e as versões dela são do Desbravar depois da recompensa.
    playable = set(_playable()) - {"0.1", "3.2", "3.7", "3.9", "3.9B", "3.9C"}
    assert shown == playable
    versions = {v.screen for found in ACT.variants.values() for v in found}
    assert versions - {"3.9B", "3.9C"} <= shown


@pytest.mark.parametrize(
    ("base", "marks", "expected"),
    [
        ("1.1", ("hemaris_porto",), "1.1A"),
        ("1.1", ("hemaris_lacrado",), "1.1B"),
        ("1.1", ("hemaris_casas",), "1.1C"),
        ("1.3", ("avo",), "1.3D"),
        ("1.4", ("cinzas",), "1.4D"),
        ("1.4C", ("formacao", "hald_sabe"), "1.4E"),
        ("1.4C", ("hald_sabe",), "1.4F"),
        ("1.4C", (), "1.4C"),
        ("1.5", ("cabo_dois",), "1.5D"),
        ("1.5", ("cabo_turno",), "1.5B"),
        ("1.5", ("cabo_caiu",), "1.5C"),
        ("1.5", ("cabo_abrigo",), "1.5A"),
        ("1.6", ("hald_vivo",), "1.6B"),
        ("2.4", ("suspeita",), "2.4D"),
        ("2.5", ("hemaris_lacrado",), "2.5B"),
        ("2.5", ("hemaris_casas",), "2.5C"),
        ("2.5", ("hemaris_porto",), "2.5A"),
        ("3.0", ("folha", "tessa"), "3.0B"),
        ("3.0", ("tessa",), "3.0C"),
        ("3.0", (), "3.0A"),
        ("3.1", ("hald_vivo",), "3.1B"),
        ("3.1", (), "3.1A"),
        ("3.5", ("confiou", "limite"), "3.5G"),
        ("3.5", ("confiou", "espelho"), "3.5H"),
        ("3.5", ("limite",), "3.5D"),
        ("3.5", ("espelho",), "3.5E"),
        ("3.5", ("confiou",), "3.5F"),
        ("3.5", (), "3.5"),
        ("3.6", ("mao_fechada",), "3.6B"),
        ("3.6", ("placas_tessa",), "3.6C"),
        ("3.6", ("placas_entregues",), "3.6A"),
        ("3.9", ("mao_fechada",), "3.9B"),
        ("3.9", ("placas_tessa",), "3.9C"),
        ("3.9", ("placas_entregues",), "3.9"),
    ],
)
def test_variant_follows_the_marks(base, marks, expected):
    assert story.variant(5, base, frozenset(marks)).screen == expected


@pytest.mark.parametrize(
    ("marks", "screen", "saved"),
    [
        (("formacao",), "1.4E", {"cabo_dois", "hald_vivo"}),
        (("hald_sabe",), "1.4F", {"cabo_dois", "hald_vivo"}),
        ((), "1.4C", {"cabo_caiu", "hald_morto"}),
    ],
)
def test_holding_both_sides_saves_the_marks_of_the_answer(marks, screen, saved):
    chosen = story.choose(_at("screen:1.4", *marks), 2)
    assert chosen.node == f"screen:{screen}"
    assert chosen.marks == frozenset(marks) | saved
    assert story.proceed(chosen).node == "report:1"


@pytest.mark.parametrize(
    ("node", "marks", "after"),
    [
        ("screen:2.3A", ("verdade_praca",), "screen:2.3D"),
        ("screen:2.3B", ("verdade_lacrada",), "screen:2.3E"),
        ("screen:2.3C", ("verdade_rotas",), "screen:2.3F"),
        ("screen:2.3D", ("verdade_praca",), "screen:2.4"),
        ("screen:2.3F", ("verdade_rotas", "suspeita"), "screen:2.4D"),
        ("screen:2.4A", ("ouviu",), "screen:2.4F"),
        ("screen:2.4E", (), "report:2"),
        ("screen:2.4F", ("ouviu",), "report:2"),
        ("screen:3.4", ("hemaris_casas",), "screen:3.4B"),
        ("screen:3.4B", ("hemaris_casas", "folha"), "screen:3.0B"),
        ("screen:3.0B", ("hesitou",), "screen:3.0D"),
        ("screen:3.0D", ("hesitou", "limite"), "screen:3.5D"),
        ("screen:3.0A", (), "screen:3.5"),
        ("screen:3.5A", ("placas_entregues", "suspeita"), "screen:3.5I"),
        ("screen:3.5B", ("mao_fechada", "preparado"), "screen:3.5I"),
        ("screen:3.5C", ("placas_tessa",), "screen:3.5J"),
        ("screen:3.5I", ("placas_tessa", "suspeita"), "report:3"),
        ("screen:3.5J", ("placas_tessa",), "report:3"),
    ],
)
def test_extra_screens_in_order(node, marks, after):
    assert story.proceed(_at(node, *marks)).node == after


def test_the_big_choice_saves_its_mark_in_every_version():
    for screen in ("3.5", "3.5D", "3.5E", "3.5F", "3.5G", "3.5H"):
        for index, mark in enumerate(("placas_entregues", "mao_fechada", "placas_tessa")):
            assert mark in story.choose(_at(f"screen:{screen}"), index).marks


def test_the_diary_counts_the_boss_as_done_after_the_plate():
    for node in ("screen:3.4", "screen:3.4B", "screen:3.0B", "screen:3.5J"):
        assert story.diary_moment(_at(node)) == ("3", "3.report", 3, False)


def test_older_lair_marks_do_not_skip_the_scene_of_act_five():
    old = _at("lair:3.2", "linha", "a2_velha", "a3_medida", "a4_triagem", "a4_em_grupo")
    assert not story.lair_ready(old)
    answered = story.proceed(story.choose(story.enter_lair(old, group=True), 0))
    assert answered.node == "lair:3.2" and story.lair_ready(answered)
    assert "a5_em_grupo" in answered.marks


def test_next_act_opens_after_act_four():
    done = StoryState(4, "done:3", frozenset({"hemaris_porto"}))
    assert story.next_act(done) == 5
    begun = story.begin_act(done, 5)
    assert (begun.act, begun.node, begun.marks) == (5, "offer:1", done.marks)
    assert story.next_act(StoryState(5, "done:3")) is None


def test_every_screen_fits_a_telegram_caption_and_its_buttons():
    for key in _playable():
        options = tuple(enumerate(o.label for o in ACT.scenes.get(key, ())))
        paid = key in story.paid_screens(5)
        view = StoryView(
            key, 999999, None, 5, options=options, rewards=(900, 200) if paid else None
        )
        screen = render_story(view)
        assert len(_plain(screen.text)) <= 1024, key
        assert sorted(_buttons(screen)) == sorted(_screens()[key]["buttons"]), key
        assert all(len(data.encode()) <= 64 for data in _buttons(screen).values())
        assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)
        assert not re.search(r"<i>(?:(?!</i>).)*(<b>|\*\*)", screen.text, re.S), key


def test_words_that_must_not_appear():
    text = str(_screens()) + str(story.diary(5)) + str(LAIR_TEXTS[COLOSSO_LAIR_ID])
    forbidden = "Oren Thorin Regente Avesso Fratura Cael Neris Lis Mirela".split()
    for word in forbidden:
        assert not re.search(rf"\b{word}\b", text, re.I), word


def test_diary_pages_fit():
    texts = story.diary(5)
    first = DiaryPage(1, "Terras do Ocaso", (story.diary()["done"]["act"],), None, None)
    for moment, found in texts.items():
        page = DiaryPage(5, "Altos Cinéreos", (found.get("act", texts["1"]["act"]),),
                         "O Turno de Hald", found.get("mission"))
        screen = render_diary_main((first, page))
        assert "🌋 <b>Ato 5, Altos Cinéreos</b>" in screen.text
        assert len(_plain(screen.text)) <= 1024, moment
    assert set(texts) == set(story.diary(4))


def test_lair_texts_are_the_ones_in_the_document():
    section = SPEC.read_text(encoding="utf-8").split("# TEXTOS DA LUTA NO CORAÇÃO")[1]
    approved = {
        line[1:-1]
        for line in section.split("# IMAGENS QUE FALTAM")[0].splitlines()
        if line.startswith("_") and line.endswith("_")
    }
    shown = {LAIR_CLOSED[COLOSSO_LAIR_ID]}
    for value in LAIR_TEXTS[COLOSSO_LAIR_ID].values():
        for found in value.values():
            found = found if isinstance(found, dict) else {0: found}
            for text in found.values():
                for part in (text,) if isinstance(text, str) else text:
                    shown.update(re.findall(r"<i>(.*?)</i>", part))
    # A virada de fase é do chefe (``boss_phase_texts``), não do covil.
    phase = {
        re.sub(r"<[^>]+>", "", PHASE_TEXTS["altos.colosso.lair.ii"][0]),
        SHORT_LOG_TEXTS["altos.colosso.lair.ii"],
    }
    assert phase <= approved and shown == approved - phase


def test_maro_and_the_shelter_show_the_story():
    maro = render_region_npc("altos", NpcRole.LEADER, mission="🌉 O Turno de Hald")
    assert _buttons(maro)["🌉 O Turno de Hald"] == "story:talk"
    hub = render_refuge_local("altos", ("🍞 Ansel", 5))
    assert _buttons(hub)["🍞 Ansel"] == "story:begin:5"
    adventure = render_adventure("altos", ACT.lair_label)
    assert _buttons(adventure)[ACT.lair_label] == "story:lair:5"
    assert FAR_AWAY[5] == "Sua história continua nos Altos Cinéreos."


@pytest.mark.parametrize("screen", ["3.9", "3.9B", "3.9C"])
def test_every_version_of_the_meeting_offers_desbravar(screen):
    drawn = render_story(StoryView(screen, 1, None, 5))
    assert _buttons(drawn)["⚔️ Desbravar"] == "tdo:explore"


def test_missing_art_uses_the_placeholder_and_the_final_file_enters_by_itself(tmp_path):
    def touch(path):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_bytes(b"x")

    folder = "missions/altos cinereos"
    for name in ("p30_o_colosso_cinereo.v01", "p30_o_colosso_cinereo.v04",
                 "p29_antes_da_convergencia.v04"):
        touch(f"{folder}/{name}.jpg")
    touch("maps/altos cinereos/abrigo.v01.jpg")
    touch("npcs/altos_cinereos/maro_keln.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(5, "0.1")].endswith("abrigo.v01.jpg")
    assert images[story_art_key(5, "3.0D")].endswith("p29_antes_da_convergencia.v04.jpg")
    assert images[story_art_key(5, "3.4B")].endswith("p30_o_colosso_cinereo.v04.jpg")
    assert images[story_art_key(5, "3.5J")].endswith("p30_o_colosso_cinereo.v01.jpg")
    assert images[story_art_key(5, "item")] == images[npc_key("maro keln")]
    assert images[COLOSSO_LAIR_ID].endswith("p30_o_colosso_cinereo.v04.jpg")
    touch(f"{folder}/a5_ansel_no_precipicio.v01.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(5, "3.5")] == f"file:{folder}/a5_ansel_no_precipicio.v01.jpg"


def test_every_act_five_image_exists_in_the_assets():
    assets = next(
        (p / "assets" for p in (ROOT, *ROOT.parents) if (p / "assets/missions").is_dir()), None
    )
    if assets is None:
        pytest.skip("sem a pasta assets")
    images = build_asset_images((), assets)
    for key in _playable():
        image = render_story(StoryView(key, 1, None, 5)).image_key
        assert image in images, (key, image)
    assert COLOSSO_LAIR_ID in images
