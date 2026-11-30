from decimal import Decimal

import pytest

from asterion.domain.combat_math import CLASS_60
from asterion.domain.vigor import (
    VIGOR_COST_PER_ACTION,
    VIGOR_CROWNS_PENALTY_FACTOR,
    VIGOR_DROP_CHANCE_PENALTY_FACTOR,
    VIGOR_XP_PENALTY_FACTOR,
    has_enough_vigor,
    max_vigor_for,
    regen_interval,
)


@pytest.mark.parametrize(
    ("character_class", "level", "expected"),
    [
        ("sentinela", 1, 35),
        ("sentinela", 60, 140),
        ("tecelao", 1, 30),
        ("tecelao", 60, 121),
    ],
)
def test_max_vigor_matches_approved_examples(character_class, level, expected):
    assert max_vigor_for(character_class, level) == expected


def test_max_vigor_is_a_plain_int_and_never_decreases_with_level():
    for character_class in CLASS_60:
        values = [max_vigor_for(character_class, level) for level in range(1, 61)]
        assert all(type(value) is int for value in values)
        assert values == sorted(values)
        assert values[0] >= 1


def test_max_vigor_rounds_half_up():
    # HP base Nv.1 = 605 (604,5 arredondado por class_stats) -> 605/20 = 30,25 -> 30.
    # Nv.60: 2418 / 20 = 120,9 -> 121.
    assert max_vigor_for("tecelao", 1) == 30
    assert max_vigor_for("tecelao", 60) == 121


def test_max_vigor_rejects_invalid_level_or_class():
    with pytest.raises(ValueError):
        max_vigor_for("sentinela", 0)
    with pytest.raises(ValueError):
        max_vigor_for("sentinela", 61)
    with pytest.raises(KeyError):
        max_vigor_for("inexistente", 1)


def test_regen_interval_is_600_seconds_for_everyone():
    assert regen_interval() == 600
    assert regen_interval(object()) == 600


def test_cost_and_penalty_constants():
    assert VIGOR_COST_PER_ACTION == 1
    assert VIGOR_XP_PENALTY_FACTOR == Decimal("0.5")
    assert VIGOR_CROWNS_PENALTY_FACTOR == Decimal("0.5")
    assert VIGOR_DROP_CHANCE_PENALTY_FACTOR == Decimal("0.5")


def test_has_enough_vigor():
    assert not has_enough_vigor(0)
    assert has_enough_vigor(1)
    assert has_enough_vigor(35)
