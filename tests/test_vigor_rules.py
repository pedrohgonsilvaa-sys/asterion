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
        ("sentinela", 1, 34),
        ("sentinela", 60, 135),
        ("errante", 1, 33),
        ("errante", 60, 129),
        ("tecelao", 1, 31),
        ("tecelao", 60, 123),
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


def test_max_vigor_uses_frozen_table_and_ceil():
    # Tabela antiga congelada (escala FINAL §2.6), ceil no total.
    # Tecelão Nv.60: HP 2418 / 27 + AGI 300 / 9 = 89,56 + 33,33 = 122,89 -> 123.
    # Tecelão Nv.1: HP 605 / 27 + AGI 75 / 9 = 22,41 + 8,33 = 30,74 -> 31.
    assert max_vigor_for("tecelao", 60) == 123
    assert max_vigor_for("tecelao", 1) == 31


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
    assert VIGOR_XP_PENALTY_FACTOR == Decimal("0.15")
    assert VIGOR_CROWNS_PENALTY_FACTOR == Decimal("0.5")
    assert VIGOR_DROP_CHANCE_PENALTY_FACTOR == Decimal("0.5")


def test_has_enough_vigor():
    assert not has_enough_vigor(0)
    assert has_enough_vigor(1)
    assert has_enough_vigor(35)


# --- Sincronização do máximo (application/vigor.py) -------------------------------
from datetime import UTC, datetime, timedelta  # noqa: E402
from types import SimpleNamespace  # noqa: E402

from asterion.application.vigor import sync_max_vigor  # noqa: E402

NOW = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


def _char(**overrides):
    values = {
        "character_class": "sentinela",
        "level": 1,
        "vigor": 34,
        "max_vigor": 34,
        "vigor_regen_at": NOW,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_sync_does_nothing_when_max_is_already_correct():
    character = _char()
    assert sync_max_vigor(character, now=NOW) is False
    assert (character.vigor, character.max_vigor) == (34, 34)


def test_level_up_raises_max_but_not_current_vigor():
    character = _char(level=2, vigor=20)
    assert sync_max_vigor(character, now=NOW) is True
    assert character.max_vigor == max_vigor_for("sentinela", 2)
    assert character.max_vigor > 34
    assert character.vigor == 20


def test_raising_max_does_not_release_time_banked_at_cap():
    # Estava no cap há 10 horas, com a âncora velha. Subir o máximo não pode
    # transformar essas horas em Vigor.
    character = _char(level=2, vigor=34, vigor_regen_at=NOW - timedelta(hours=10))
    sync_max_vigor(character, now=NOW)
    assert character.vigor == 34
    assert character.vigor_regen_at == NOW


def test_pending_regeneration_is_applied_before_changing_max():
    from asterion.application.vigor import REGEN_INTERVAL_SECONDS

    elapsed = timedelta(seconds=2 * REGEN_INTERVAL_SECONDS + 50)
    character = _char(level=2, vigor=30, vigor_regen_at=NOW - elapsed)
    sync_max_vigor(character, now=NOW)
    assert character.vigor == 32  # 2 ticks, aplicados com o máximo antigo


def test_lower_max_clamps_current_vigor():
    character = _char(level=60, vigor=135, max_vigor=135)
    character.level = 1
    assert sync_max_vigor(character, now=NOW) is True
    assert (character.vigor, character.max_vigor) == (34, 34)


def test_consolidate_level_updates_max_vigor_on_level_up():
    from decimal import Decimal as D

    from asterion.application.progression import consolidate_level
    from asterion.domain.leveling import level_requirement

    character = SimpleNamespace(
        character_class="sentinela",
        race="remanescente",
        level=1,
        xp=level_requirement(1),
        hp=D(702),
        max_hp=D(702),
        vigor=10,
        max_vigor=34,
        vigor_regen_at=datetime.now(UTC),
    )
    assert consolidate_level(character) == 1
    assert character.level == 2
    assert character.max_vigor == max_vigor_for("sentinela", 2)
    # Subir de nível recupera a vida, mas não o Vigor.
    assert character.vigor == 10
    assert character.hp == character.max_hp


def test_spend_action_vigor_never_blocks_and_never_goes_below_zero():
    from asterion.application.vigor import spend_action_vigor

    full = _char(vigor=5)
    assert spend_action_vigor(full) is True and full.vigor == 4
    empty = _char(vigor=0)
    assert spend_action_vigor(empty) is False and empty.vigor == 0
    assert spend_action_vigor(_char(vigor=3), cost=2) is True


def test_penalty_helpers_halve_crowns_and_drop_chance():
    from asterion.application.road import _drop_material_entries
    from asterion.domain.vigor import (
        vigor_keep_drop as _vigor_keep_drop,
    )
    from asterion.domain.vigor import (
        vigor_scaled as _vigor_scaled,
    )
    from asterion.domain.vigor import (
        vigor_units as _vigor_units,
    )

    assert _vigor_scaled(20, penalized=False) == 20
    assert _vigor_scaled(20, penalized=True) == 10
    assert _vigor_scaled(25, penalized=True) == 13  # arredonda para cima
    assert _vigor_scaled(0, penalized=True) == 0

    seeds = [f"seed-{n}" for n in range(2000)]
    kept = sum(_vigor_keep_drop(seed, "k", True) for seed in seeds)
    assert 0.45 < kept / len(seeds) < 0.55
    assert all(_vigor_keep_drop(seed, "k", False) for seed in seeds)
    assert _vigor_units(3, "x", False) == 3
    assert 0 <= _vigor_units(3, "x", True) <= 3
    # Determinístico: a mesma semente dá sempre o mesmo resultado.
    assert _vigor_units(4, "y", True) == _vigor_units(4, "y", True)

    components = [("xp", None, 1, {}), ("material", "m", 1, {})]
    lines = ["✨ XP · 1", "📦 M · 1"]
    _drop_material_entries(components, lines)
    assert components == [("xp", None, 1, {})] and lines == ["✨ XP · 1"]


def test_potion_usable_below_half_and_restores_quarter_rounded_up():
    from asterion.domain.consumables import vigor_potion_restore, vigor_potion_usable

    # Sentinela Nv.1 (35): 8,75 sobe para 9; só usável abaixo de 17,5, ou seja, até 17.
    assert vigor_potion_restore(35) == 9
    assert vigor_potion_usable(34, 35) and not vigor_potion_usable(35, 35)
    # Máximo par: exatamente 50% não é "abaixo".
    assert vigor_potion_usable(70, 140) and not vigor_potion_usable(140, 140)
    assert vigor_potion_restore(140) == 35
    for character_class in ("sentinela", "tecelao"):
        for level in (1, 30, 60):
            maximum = max_vigor_for(character_class, level)
            restored = vigor_potion_restore(maximum)
            assert maximum / 4 <= restored < maximum / 4 + 1
