"""Masmorras v1.0 §2: dificuldade única; custo de entrada pela regra geral de Vigor."""

from asterion.domain import dungeons
from asterion.domain.dungeons import DEFAULT_DIFFICULTY, DIFFICULTIES
from asterion.domain.vigor import VIGOR_COST_PER_ACTION


def test_default_difficulty_is_stable_and_old_profiles_still_resolve():
    assert DEFAULT_DIFFICULTY == "stable"
    assert DIFFICULTIES[DEFAULT_DIFFICULTY].vigor == VIGOR_COST_PER_ACTION == 1
    # Runs antigas continuam resolvendo pelo próprio perfil.
    assert {"stable", "fractured", "rupture"} <= set(DIFFICULTIES)


def test_difficulty_gate_left_the_flow():
    assert not hasattr(dungeons, "difficulty_gate")

