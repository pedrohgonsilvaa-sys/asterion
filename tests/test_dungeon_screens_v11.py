"""v1.1: Masmorra (ordem, numeração, recompensas) e Braseiro em 2 parágrafos."""

from types import SimpleNamespace

from asterion.bot.combat_ui import (
    _dungeon_living_enemy_keys,
    dungeon_enemy_names,
    dungeon_narration_with_emoji,
)
from asterion.bot.dungeon_ui import _reward
from asterion.bot.prologue_ui import BRAZIER_NARRATIONS
from asterion.bot.refuge_ui import BRAZIER_TEXT


def _fighter(name, fighter_id, hp):
    return SimpleNamespace(
        name=name,
        id=fighter_id,
        side="enemy",
        hp=hp,
        stats=SimpleNamespace(hp=hp),
        encounter_hidden=False,
        takes_turn=True,
    )


def _state():
    return SimpleNamespace(
        fighters={
            "player": SimpleNamespace(side="player", hp=10, stats=SimpleNamespace(hp=10)),
            "c1": _fighter("Condutor de Guarda", "condutor_1", 18),
            "c2": _fighter("Condutor de Guarda", "condutor_2", 18),
            "p": _fighter("Preceptor Rachado", "preceptor", 84),
        }
    )


def test_strongest_enemy_comes_first_and_repeated_names_are_numbered():
    state = _state()
    assert _dungeon_living_enemy_keys(state) == ["p", "c1", "c2"]
    names = dungeon_enemy_names(state)
    assert names["c1"] == "Condutor de Guarda (1)"
    assert names["c2"] == "Condutor de Guarda (2)"
    assert names["p"] == "Preceptor Rachado"


def test_narration_starts_with_the_main_monster_emoji():
    text = dungeon_narration_with_emoji("<i>Texto.</i>", _state(), None)
    assert text.endswith(" <i>Texto.</i>") and not text.startswith("<i>")
    assert dungeon_narration_with_emoji("", _state(), None) == ""


def test_dungeon_equipment_reward_has_rarity_emoji_and_quantity_without_level():
    view = SimpleNamespace(family_id="x")
    assert _reward("🛡️ Selo Enegrecido · Épico · Nv.9", view) == (
        "🟣 <code>1 Selo Enegrecido</code>"
    )


def test_brazier_narrations_are_split_in_two_paragraphs():
    assert BRAZIER_TEXT.count("\n\n") == 1
    assert all("\n\n" in text for text in BRAZIER_NARRATIONS)
