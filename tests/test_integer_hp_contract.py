from decimal import Decimal
from types import SimpleNamespace

from asterion.application.equipment_configuration import (
    hp_after_equipment_change,
    reconcile_character_hp,
)
from asterion.application.progression import consolidate_level
from asterion.domain.combat import Fighter, _deal_damage
from asterion.domain.combat_math import CombatStats, resolve_combat_stats
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot

D = Decimal


def _character(*, hp: str, max_hp: str = "441", xp: int = 0):
    return SimpleNamespace(
        character_class="sentinela",
        level=1,
        race="remanescente",
        hp=D(hp),
        max_hp=D(max_hp),
        xp=xp,
    )


# Baseline v2.0 (escala FINAL §1): HP é inteiro e fecha com ceil; quem tem HP
# positivo fica com pelo menos 1.


def test_remanescente_sentinel_persists_closed_max_hp():
    stats = resolve_combat_stats("sentinela", 1, "remanescente")
    assert stats.hp == D(441)
    assert stats.hp == stats.hp.to_integral_value()


def test_reconcile_ceils_legacy_sub_one_hp_to_one():
    character = _character(hp="0.75")
    stats = reconcile_character_hp(character, EquipmentConfigurationSnapshot(0))
    assert stats.hp == D(441)
    assert character.max_hp == D(441)
    assert character.hp == D(1)


def test_reconcile_ceils_sub_one_hp_before_legacy_fractional_max_ratio_change():
    character = _character(hp="0.75", max_hp="440.6125")
    reconcile_character_hp(character, EquipmentConfigurationSnapshot(0))
    assert character.max_hp == D(441)
    assert character.hp == D(1)


def test_reconcile_ceils_fractional_current_hp_when_max_is_already_current():
    character = _character(hp="37.99")
    reconcile_character_hp(character, EquipmentConfigurationSnapshot(0))
    assert character.hp == D(38)


def test_equipment_boundary_never_preserves_fractional_hp_when_max_is_unchanged():
    character = _character(hp="1.99")
    assert hp_after_equipment_change(character, D(441)) == D(2)


def test_equipment_boundary_keeps_legacy_sub_one_hp_alive_during_max_change():
    character = _character(hp="0.99", max_hp="440.6125")
    # ceil(0,99 × 441 / 440,6125) = ceil(0,9909) = 1.
    assert hp_after_equipment_change(character, D(441)) == D(1)


def test_equipment_boundary_keeps_zero_hp_at_zero():
    character = _character(hp="0", max_hp="440.6125")
    assert hp_after_equipment_change(character, D(441)) == D(0)


def test_progression_boundary_normalizes_legacy_fractional_hp_without_level_up():
    character = _character(hp="0.99")
    assert consolidate_level(character) == 0
    assert character.hp == D(1)


def test_exact_whole_point_damage_has_unambiguous_survival_and_defeat():
    stats = CombatStats(D(10), D(1), D(0), D(1))
    fighter = Fighter("player", "Tester", 1, stats, D(2))

    damage, absorbed = _deal_damage(fighter, D(1))
    assert damage == D(1)
    assert absorbed == D(0)
    assert fighter.hp == D(1)

    damage, absorbed = _deal_damage(fighter, D(1))
    assert damage == D(1)
    assert absorbed == D(0)
    assert fighter.hp == D(0)
