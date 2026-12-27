"""História em 6 atos, Ato 6: catálogo, rotas, chegadas, epílogo, telas e imagens. Sem banco."""

import itertools
import re
import runpy
from pathlib import Path

import pytest

from asterion.application.story import DiaryPage, StoryView
from asterion.bot.asset_catalog import (
    _STORY_NEW_ART,
    build_asset_images,
    npc_key,
    story_art_key,
)
from asterion.bot.boss_phase_texts import PHASE_TEXTS, SHORT_LOG_TEXTS
from asterion.bot.refuge_ui import render_refuge_local, render_region_npc
from asterion.bot.story_lair_texts import LAIR_CLOSED, LAIR_TEXTS
from asterion.bot.story_ui import (
    DIARY_MENU_TEXT,
    FAR_AWAY,
    render_diary_main,
    render_diary_menu,
    render_story,
)
from asterion.bot.world_ui import render_adventure
from asterion.domain import story
from asterion.domain.region_hubs import NpcRole
from asterion.domain.story import StoryState
from asterion.domain.story_lair import REGENCIA_LAIR_ID

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs/specs/ASTERION_HISTORIA_ATO_6_TELAS_PROPOSTA_2026-12-26.md"
ACT = story.ACTS[6]
EDDA = ("despedida", "edda_deve", "prometeu", "edda_silencio", "edda_levada")
# Sem marca nenhuma e três trajetos que, juntos, passam por todas as versões.
CARRIED = (
    (),
    ("casa", "pao", "lenco", "orsk_livre", "segredo", "brisa_ajuda", "despedida", "hald_vivo",
     "porta_aberta", "datas", "regencia", "manifesto", "as_duas", "abalado", "pagina",
     "mao_fechada", "tessa", "suspeita", "ordem_falsa", "nomes_copiados", "verdade_lacrada",
     "hemaris_lacrado", "porta_tessa"),
    ("placas_tessa", "brisa_exposta", "edda_deve", "hald_morto", "verdade_rotas",
     "hemaris_casas", "berco_contornado", "orsk_expulso"),
    ("placas_entregues", "prometeu", "berco_contornado", "orsk_livre"),
    ("edda_levada", "orsk_livre", "porta_tessa", "berco_contornado", "orsk_expulso"),
)


def _screens():
    return story.screens(6)


def _playable():
    return [key for key in _screens() if key != story.ITEM_SCREEN]


def _plain(text):
    return re.sub(r"<[^>]+>", "", text)


def _buttons(screen):
    return {b.text: b.callback_data for row in screen.keyboard.inline_keyboard for b in row}


def _at(node, *marks):
    return StoryState(6, node, frozenset(marks))


def _follow(state):
    """Continuar até a próxima cena com escolhas, ou até sair das telas."""
    seen = []
    while state.kind == "screen" and not story.scene_options(state):
        seen.append(state.value)
        state = story.proceed(state, fight_won=True)
    return seen, state


def _walk(carried):
    """Todas as rotas do ato, do aceite à última tela do epílogo."""
    pending = [StoryState(6, "offer:1", frozenset(marks)) for marks in carried]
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
            pending.append(story.search(state, 0))
        elif state.kind == "lair":
            if story.lair_ready(state):
                pending.append(story.lair_won(state))
            else:
                pending += [story.enter_lair(state, group=group) for group in (False, True)]
        elif state.kind == "report":
            mission = story.mission_of(state)
            shown |= {story.talk_screen(state), story.paid_screen(6, mission, state.marks)}
            pending.append(story.deliver(state))
        elif state.kind == "reward":
            pending.append(story.take_reward(state))
        elif state.kind == "screen":
            shown.add(state.value)
            if options := story.scene_options(state):
                pending += [story.choose(state, index) for index in range(len(options))]
            else:
                pending.append(story.proceed(state, fight_won=True))
        else:
            assert state.node == "done:3", state  # nenhum beco sem saída
    return visited, shown


def test_catalog_matches_the_approved_document():
    builder = runpy.run_path(str(ROOT / "scripts/build_story_catalog.py"))
    assert builder["build_all"](6) == {"screens": _screens(), "diary": story.diary(6)}


def test_approved_rewards():
    assert [story.mission_rewards(6, m) for m in (1, 2, 3)] == [(435, 87), (480, 120), (900, 200)]


def test_every_scene_button_is_the_approved_one_and_fight_answers():
    for scene, options in ACT.scenes.items():
        assert {o.label for o in options} == set(_screens()[scene]["buttons"]), scene
    assert story.fight_screens(6) == {"1.2B", "1.3C", "1.4B", "2.0B", "2.4B"}


@pytest.mark.parametrize("carried", CARRIED, ids=["sem_marcas", "a", "b", "c", "d"])
def test_every_route_reaches_the_end(carried):
    visited, _shown = _walk((carried,))
    assert any(state.node == "done:3" for state in visited)


def test_every_screen_is_reachable():
    shown = set().union(*(_walk((marks,))[1] for marks in CARRIED))
    # 0.1 é do hub, 3.2 é o covil e 3.7 é a escolha do item.
    hub_and_code = {"0.1", "0.1B", "0.1C", "3.2", "3.7"}
    missing = set(_playable()) - hub_and_code - shown
    assert not missing, missing


def test_a_player_without_any_mark_sees_no_arrival_and_the_default_epilogue():
    found = story.search(_at("find:2.2"), 0)
    seen, scene = _follow(found)
    assert seen == ["2.2"] and scene.node == "screen:2.0"
    seen, done = _follow(story.take_reward(_at("reward:3")))
    assert seen == [f"4.{n}" for n in range(1, 9)] and done.node == "done:3"


def test_every_combination_of_arrivals_appears_in_order():
    groups = (
        [((), None), (("lenco",), "2.2C")],
        [((), None), (("orsk_livre",), "2.2D"), (("orsk_livre", "segredo"), "2.2E")],
        [((), None), (("brisa_ajuda",), "2.2F"), (("brisa_exposta",), "2.2G")],
        [((), None), (("despedida",), "2.2H"), (("edda_deve",), "2.2I"),
         (("prometeu",), "2.2J"), (("edda_silencio",), "2.2K"), (("edda_levada",), "2.2K")],
        [((), None), (("hald_vivo",), "2.2L"), (("hald_morto",), "2.2M")],
        [((), None), (("porta_aberta",), "2.2N")],
    )
    for act_five in ((), ("mao_fechada",), ("placas_tessa",)):
        for combination in itertools.product(*groups):
            marks = [m for found, _screen in combination for m in found] + list(act_five)
            seen, scene = _follow(story.search(_at("find:2.2", *marks), 0))
            first = "2.2B" if act_five else "2.2"
            assert seen == [first, *(s for _m, s in combination if s)], marks
            assert scene.node == "screen:2.0"


def test_edda_precedence():
    for marks, screen in (
        (EDDA, "2.2H"),
        (("edda_deve", "prometeu", "edda_levada"), "2.2I"),
        (("prometeu", "edda_silencio"), "2.2J"),
    ):
        assert _follow(story.search(_at("find:2.2", *marks), 0))[0] == ["2.2", screen]


@pytest.mark.parametrize(
    ("base", "marks", "expected"),
    [
        ("4.1", (), "4.1"), ("4.1", ("porta_fechada",), "4.1"),
        ("4.1", ("porta_aberta",), "4.1B"), ("4.1", ("porta_tessa",), "4.1C"),
        ("4.2", ("estrada_aberta",), "4.2"), ("4.2", ("nomes_copiados",), "4.2B"),
        ("4.2", ("berco_contornado", "orsk_expulso"), "4.2C"),
        ("4.2", ("berco_contornado", "orsk_livre"), "4.2D"),
        ("4.3", ("verdade_praca",), "4.3"), ("4.3", ("verdade_lacrada",), "4.3B"),
        ("4.3", ("verdade_rotas",), "4.3C"),
        ("4.4", ("hemaris_porto",), "4.4"), ("4.4", ("hemaris_lacrado",), "4.4B"),
        ("4.4", ("hemaris_casas",), "4.4C"),
        ("4.5", ("placas_entregues",), "4.5"), ("4.5", ("mao_fechada",), "4.5B"),
        ("4.5", ("placas_tessa",), "4.5C"),
        ("4.6", ("ansel_solto", "ansel_partiu"), "4.6"),
        ("4.6", ("ansel_puxado", "ansel_voltou"), "4.6B"),
        ("4.6", ("ansel_tessa", "ansel_voltou"), "4.6C"),
        ("4.6", ("ansel_tessa", "ansel_partiu"), "4.6D"),
        ("4.7", ("ordem_parar",), "4.7"), ("4.7", ("ordem_nossa",), "4.7B"),
        ("4.7", ("ordem_ninguem",), "4.7C"),
    ],
)
def test_epilogue_follows_the_choice_of_each_act(base, marks, expected):
    number = int(base[2])
    previous = "reward:3" if number == 1 else f"screen:4.{number - 1}"
    state = _at(previous, *marks)
    reached = story.take_reward(state) if number == 1 else story.proceed(state)
    assert reached.node == f"screen:{expected}"
    assert story.epilogue_open(reached)
    seen, done = _follow(reached)
    assert [s[:3] for s in seen] == [f"4.{n}" for n in range(number, 9)]
    assert done.node == "done:3" and story.next_act(done) is None


@pytest.mark.parametrize(
    ("node", "marks", "after"),
    [
        ("screen:1.2A", ("pao",), "screen:1.2E"),
        ("screen:1.2E", ("pao",), "screen:1.0"),
        ("screen:1.0", (), "screen:1.3"),
        ("screen:2.7", (), "screen:2.4"),
        ("screen:2.4G", ("pagina",), "screen:2.4E"),
        ("screen:2.4E", ("pagina",), "report:2"),
        ("screen:3.4B", ("vozes", "sentou"), "screen:3.0D"),
        ("screen:3.0A", ("suspeita",), "screen:3.0H"),
        ("screen:3.0H", ("suspeita", "ordem_falsa"), "screen:3.5D"),
        ("screen:3.5A", ("ordem_parar",), "screen:3.5F"),
        ("screen:3.5A", ("ordem_parar", "marca_nova"), "screen:3.5E"),
        ("screen:3.5E", ("ordem_parar", "marca_nova"), "report:3"),
        ("screen:3.5F", ("ordem_parar",), "report:3"),
    ],
)
def test_extra_screens_in_order(node, marks, after):
    assert story.proceed(_at(node, *marks)).node == after


@pytest.mark.parametrize(
    ("marks", "gains"),
    [
        ((), {"ansel_tessa", "ansel_partiu"}),
        (("tessa",), {"ansel_tessa", "ansel_voltou"}),
        (("placas_tessa",), {"ansel_tessa", "ansel_voltou"}),
    ],
)
def test_giving_the_hand_to_tessa_depends_on_the_marks(marks, gains):
    for screen in ("3.0", "3.0D"):
        chosen = story.choose(_at(f"screen:{screen}", *marks), 2)
        assert chosen.marks - frozenset(marks) == gains
        assert chosen.value == ("3.0G" if marks else "3.0C")


def test_older_lair_marks_do_not_skip_the_scene_of_act_six():
    old = _at("lair:3.2", "linha", "a2_velha", "a3_medida", "a4_triagem", "a5_carga")
    assert not story.lair_ready(old)
    answered = story.proceed(story.choose(story.enter_lair(old, group=True), 0))
    assert answered.node == "lair:3.2" and story.lair_ready(answered)
    assert "a6_em_grupo" in answered.marks


def test_older_acts_still_meet_ansel_after_the_reward():
    for act in range(1, 6):
        assert story.take_reward(StoryState(act, "reward:3")).node == "meet:3"


def test_next_act_opens_after_act_five_and_nothing_after_six():
    done = StoryState(5, "done:3", frozenset({"mao_fechada"}))
    assert story.next_act(done) == 6
    begun = story.begin_act(done, 6)
    assert (begun.act, begun.node, begun.marks) == (6, "offer:1", done.marks)
    assert story.next_act(StoryState(6, "done:3")) is None


def test_the_diary_moments():
    for node in ("screen:3.4", "screen:3.4B", "screen:3.0H", "screen:3.5F"):
        assert story.diary_moment(_at(node)) == ("3", "3.report", 3, False)
    assert story.diary_moment(_at("screen:4.5B")) == ("3", "3.epilogue", 3, False)
    assert story.diary_moment(_at("done:3")) == ("done", "", None, False)


def test_every_screen_fits_a_telegram_caption_and_its_buttons():
    for key in _playable():
        options = tuple(enumerate(o.label for o in ACT.scenes.get(key, ())))
        paid = key in story.paid_screens(6)
        view = StoryView(
            key, 999999, None, 6, options=options, rewards=(900, 200) if paid else None
        )
        screen = render_story(view)
        assert len(_plain(screen.text)) <= 1024, key
        assert sorted(_buttons(screen)) == sorted(_screens()[key]["buttons"]), key
        assert all(len(data.encode()) <= 64 for data in _buttons(screen).values())
        assert all(len(row) == 1 for row in screen.keyboard.inline_keyboard)
        assert not re.search(r"<i>(?:(?!</i>).)*(<b>|\*\*)", screen.text, re.S), key


def test_the_final_reward_continues_to_the_epilogue():
    drawn = render_story(StoryView("3.8", 1, None, 6, rewards=(900, 200)))
    assert list(_buttons(drawn).items())[0] == ("👣 Continuar", "story:next")


def test_words_that_must_not_appear():
    text = str(_screens()) + str(story.diary(6)) + str(LAIR_TEXTS[REGENCIA_LAIR_ID])
    for word in ("Oren", "Thorin", "nível 61"):
        assert not re.search(rf"\b{word}\b", text, re.I), word


def test_diary_pages_fit_and_the_cover_after_the_end():
    texts = story.diary(6)
    first = DiaryPage(1, "Terras do Ocaso", (story.diary()["done"]["act"],), None, None)
    for moment, found in texts.items():
        page = DiaryPage(6, "Confins do Véu", (found.get("act", texts["1"]["act"]),),
                         "Câmara da Regência", found.get("mission"))
        screen = render_diary_main((first, page))
        assert "🌫️ <b>Ato 6, Confins do Véu</b>" in screen.text
        assert len(_plain(screen.text)) <= 1024, moment
    assert set(texts) == set(story.diary(5)) | {"3.epilogue", "intro_done"}
    assert DIARY_MENU_TEXT in render_diary_menu().text
    ended = render_diary_menu(finished=True).text
    assert texts["intro_done"]["act"] in ended and DIARY_MENU_TEXT not in ended


def test_lair_texts_are_the_ones_in_the_document():
    section = SPEC.read_text(encoding="utf-8").split("# TEXTOS DA LUTA NA CÂMARA")[1]
    approved = {
        line[1:-1]
        for line in section.split("# IMAGENS QUE FALTAM")[0].splitlines()
        if line.startswith("_") and line.endswith("_")
    }
    shown = {LAIR_CLOSED[REGENCIA_LAIR_ID]}
    for value in LAIR_TEXTS[REGENCIA_LAIR_ID].values():
        for found in value.values():
            found = found if isinstance(found, dict) else {0: found}
            for text in found.values():
                for part in (text,) if isinstance(text, str) else text:
                    shown.update(re.findall(r"<i>(.*?)</i>", part))
    # A virada de fase é do chefe (``boss_phase_texts``), não do covil.
    phase = {
        _plain(PHASE_TEXTS["confins.regent.lair.ii"][0]),
        SHORT_LOG_TEXTS["confins.regent.lair.ii"],
    }
    assert phase <= approved and shown == approved - phase


def test_sera_and_the_last_refuge_show_the_story():
    sera = render_region_npc("confins", NpcRole.LEADER, mission="🧱 A Casa que Não Chegou")
    assert "Sera" in sera.text
    assert _buttons(sera)["🧱 A Casa que Não Chegou"] == "story:talk"
    hub = render_refuge_local("confins", ("🍞 O Embrulho", 6))
    assert _buttons(hub)["🍞 O Embrulho"] == "story:begin:6"
    adventure = render_adventure("confins", ACT.lair_label)
    assert _buttons(adventure)[ACT.lair_label] == "story:lair:6"
    assert FAR_AWAY[6] == "Sua história continua nos Confins do Véu."


def _assets():
    return next(
        (p / "assets" for p in (ROOT, *ROOT.parents) if (p / "assets/missions").is_dir()), None
    )


def test_every_placeholder_file_exists():
    assets = _assets()
    if assets is None:
        pytest.skip("sem a pasta assets")
    images = build_asset_images((), assets)
    for (act, screen), (_name, fallback) in _STORY_NEW_ART.items():
        if act != 6:
            continue
        if fallback.startswith("npc:"):
            assert npc_key(fallback.removeprefix("npc:")) in images, screen
        else:
            assert (assets / "missions/confins do veu" / fallback).is_file(), (screen, fallback)
        assert story_art_key(6, screen) in images, screen


def test_every_act_six_image_exists_in_the_assets():
    assets = _assets()
    if assets is None:
        pytest.skip("sem a pasta assets")
    images = build_asset_images((), assets)
    for key in [*_playable(), story.ITEM_SCREEN]:
        if key != story.ITEM_SCREEN:
            image = render_story(StoryView(key, 1, None, 6)).image_key
            assert image in images, (key, image)
    assert REGENCIA_LAIR_ID in images


def test_the_final_art_file_enters_by_itself(tmp_path):
    def touch(path):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_bytes(b"x")

    folder = "missions/confins do veu"
    touch("npcs/confins_do_veu/sera_nol.jpg")
    touch(f"{folder}/p36_o_regente_fraturado.v02.jpg")
    touch("missions/terras do ocaso/p6_o_vigia_partido.v01.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(6, "0.1")].endswith("sera_nol.jpg")
    assert images[story_art_key(6, "3.4B")].endswith("p36_o_regente_fraturado.v02.jpg")
    assert images[REGENCIA_LAIR_ID].endswith("p36_o_regente_fraturado.v02.jpg")
    # O epílogo usa a arte de outra Região.
    drawn = render_story(StoryView("4.1", 1, None, 6))
    assert images[drawn.image_key] == "file:missions/terras do ocaso/p6_o_vigia_partido.v01.jpg"
    touch(f"{folder}/a6_o_diario.v01.jpg")
    images = build_asset_images((), tmp_path)
    assert images[story_art_key(6, "4.8")] == f"file:{folder}/a6_o_diario.v01.jpg"
