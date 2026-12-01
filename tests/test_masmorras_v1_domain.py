"""Masmorras v1.0 §2 e §5: dificuldade única e Vigor insuficiente pela metade."""

from asterion.domain import dungeons
from asterion.domain.dungeons import DEFAULT_DIFFICULTY, DIFFICULTIES, vigor_short_quantity


def test_default_difficulty_is_stable_and_old_profiles_still_resolve():
    assert DEFAULT_DIFFICULTY == "stable"
    assert DIFFICULTIES[DEFAULT_DIFFICULTY].vigor == 25
    # Runs antigas continuam resolvendo pelo próprio perfil.
    assert {"stable", "fractured", "rupture"} <= set(DIFFICULTIES)


def test_difficulty_gate_left_the_flow():
    assert not hasattr(dungeons, "difficulty_gate")


def test_vigor_short_halves_and_rounds_down():
    assert vigor_short_quantity(8, False) == 8
    assert vigor_short_quantity(8, True) == 4
    assert vigor_short_quantity(7, True) == 3
    assert vigor_short_quantity(1, True) == 0
    assert vigor_short_quantity(0, True) == 0
    assert vigor_short_quantity(250, True) == 125
