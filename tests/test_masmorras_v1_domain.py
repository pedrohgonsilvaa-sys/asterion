"""Masmorras v1.0 §2: uma regra só; custo de entrada pela regra geral de Vigor."""

from types import SimpleNamespace

import pytest

from asterion.application.dungeons import DUNGEON_FAMILIES, _encounter_specs
from asterion.domain import dungeons
from asterion.domain.dungeons import DUNGEON_DIFFICULTY_COLUMN, DUNGEON_RULES
from asterion.domain.vigor import VIGOR_COST_PER_ACTION


def test_there_is_a_single_set_of_rules():
    assert DUNGEON_RULES.vigor == VIGOR_COST_PER_ACTION == 1
    for retired in ("DIFFICULTIES", "DEFAULT_DIFFICULTY", "difficulty_gate"):
        assert not hasattr(dungeons, retired)


@pytest.mark.parametrize("saved", ("fractured", "rupture"))
def test_an_old_saved_run_still_opens_with_the_single_rules(saved):
    for family_id in DUNGEON_FAMILIES:
        rows = [
            SimpleNamespace(
                dungeon_family_id=family_id, difficulty=difficulty, initial_group_size=2,
                reference_level=60,
            )
            for difficulty in (saved, DUNGEON_DIFFICULTY_COLUMN)
        ]
        for ordinal in range(1, 6):
            old, current = (_encounter_specs(row, ordinal) for row in rows)
            assert [spec.stat_multipliers for spec in old] == [
                spec.stat_multipliers for spec in current
            ]
