"""Critérios de aceite da fatia 1 da escala Nv.1-60 v1.0.0 FINAL (Baseline v2.0)."""

from decimal import Decimal

import pytest

from asterion.domain.campaign_combat import campaign_boss_multipliers
from asterion.domain.combat_math import (
    CURRENT_COMBAT_RULESET,
    StatMultipliers,
    direct_damage,
    enemy_stats,
    growth,
    resolve_combat_stats,
)
from asterion.domain.dungeons import dungeon_crowns
from asterion.domain.economy import (
    ceil_crowns,
    crowns_per_level,
    path_switch_cost,
    respec_cost,
)
from asterion.domain.equipment_modifications import ENHANCEMENT_BASE, SECONDARY_SCALE
from asterion.domain.equipment_stats import EquipmentStatContribution
from asterion.domain.leveling import level_xp
from asterion.domain.market import cumulative_fee
from asterion.domain.road import (
    ARCHETYPE,
    CATEGORY,
    crowns,
    enemy_xp,
    equipment_core,
    fixed_quest_xp,
)
from asterion.domain.rounding import ceil_10, ceil_int, game_ceil
from asterion.domain.vigor import max_vigor_for

D = Decimal


def _kit(level: int) -> EquipmentStatContribution:
    """Arma Principal + Cabeça, Torso, Mãos e Pés Comum +0 do nível."""
    pieces = [
        equipment_core("Principal", level),
        equipment_core("Cabeça", level),
        equipment_core("Torso", level),
        equipment_core("Mãos", level),
        equipment_core("Pés", level),
    ]
    total = {"HP": 0, "ATQ": 0, "DEF": 0, "AGI": 0}
    for piece in pieces:
        for key, value in piece.items():
            total[key] += value
    return EquipmentStatContribution(
        D(total["HP"]), D(total["ATQ"]), D(total["DEF"]), D(total["AGI"])
    )


def _ints(stats) -> tuple[int, ...]:
    return tuple(int(value) for value in stats.values())


def test_rounding_helpers_cut_at_nine_places_then_ceil():
    assert game_ceil(D("7.000000001")) == 7
    assert game_ceil(D("7.01")) == 8
    assert game_ceil(D(7)) == 7
    assert ceil_10(115) == 120
    assert ceil_10(120) == 120
    assert ceil_int(D("10.34")) == 11


def test_ca1_growth_endpoints():
    assert growth(1) == D("0.0625")
    assert growth(60) == 1


def test_ca2_pure_class_vectors():
    assert _ints(resolve_combat_stats("errante", 1, "velado")) == (39, 8, 5, 6)
    assert _ints(resolve_combat_stats("errante", 60, "velado")) == (614, 126, 77, 87)
    assert _ints(resolve_combat_stats("sentinela", 60, "velado")) == (698, 109, 89, 73)


def test_ca3_errante_with_level_kit():
    assert _ints(resolve_combat_stats("errante", 1, "velado", _kit(1))) == (47, 10, 8, 7)
    assert _ints(resolve_combat_stats("errante", 60, "velado", _kit(60))) == (742, 148, 93, 93)


def test_ca4_creature_categories():
    balanced = ARCHETYPE["balanced"]
    assert _ints(enemy_stats(1, CATEGORY["common"], balanced)) == (40, 14, 5, 5)
    assert _ints(enemy_stats(60, CATEGORY["common"], balanced)) == (640, 210, 72, 76)
    assert _ints(enemy_stats(60, CATEGORY["boss"], balanced)) == (1280, 180, 88, 80)


def test_ca5_remanescente_errante():
    assert _ints(resolve_combat_stats("errante", 1, "remanescente")) == (39, 8, 5, 6)
    assert _ints(resolve_combat_stats("errante", 60, "remanescente")) == (624, 128, 79, 89)


def test_ca6_scales_enter_before_the_single_ceil():
    # K × escala exata: 507 × 0,20 = 101,4 vira 102, nunca 101.
    unit = StatMultipliers(D(1), D(1), D(1), D(1))
    target_hp = D(507) / (D(640) * growth(60))
    stats = enemy_stats(60, StatMultipliers(target_hp, D(1), D(1), D(1)), unit)
    assert stats.hp == 507
    add = enemy_stats(
        60,
        StatMultipliers(target_hp, D(1), D(1), D(1)),
        StatMultipliers(D("0.20"), D(1), D("0.80"), D(1)),
    )
    assert add.hp == 102


def test_campaign_boss_scale_is_a_multiplier_before_the_ceil():
    scale = campaign_boss_multipliers(2)
    assert scale.values() == (D("1.55"), D("1.04"), D(1), D(1))
    assert campaign_boss_multipliers(1).values() == (D(1), D(1), D(1), D(1))


def test_ca7_errante_level_one_against_common_level_one():
    errante = resolve_combat_stats("errante", 1, "velado", _kit(1))
    common = enemy_stats(1, CATEGORY["common"], ARCHETYPE["balanced"])
    assert direct_damage(errante.attack, D(1), common.defense, 1) == 6
    assert direct_damage(common.attack, D(1), errante.defense, 1) == 7


def test_ca8_potion_heals_ceil_of_22_percent():
    assert ceil_int(D(47) * D("0.22")) == 11


def test_ca9_level_xp_curve():
    assert level_xp(1) == 120
    assert level_xp(59) == 990
    assert sum(level_xp(level) for level in range(1, 60)) == 32_600


def test_ca10_creature_xp():
    assert enemy_xp(1, "common") == 6
    assert enemy_xp(1, "boss") == 36
    assert enemy_xp(59, "elite") == 22


def test_fixed_quest_xp_uses_ceil():
    assert fixed_quest_xp(10, 12) == 7  # 10 × 0,70


def test_ca11_crowns_unit_and_creature_rewards():
    assert crowns_per_level(1) == D("11.5")
    assert crowns_per_level(60) == 100
    assert crowns(1, "common") == 1
    assert crowns(60, "boss") == 60
    assert crowns(1, "boss") == 7


def test_ca12_path_switch_and_respec():
    assert path_switch_cost(1) == 18
    assert respec_cost(1) == 23
    assert path_switch_cost(60) == 150
    assert respec_cost(60) == 200


def test_c_derived_values_use_a_single_ceil():
    assert ceil_crowns(D("0.15"), 1) == 2
    assert dungeon_crowns(1, next(iter(_difficulties()))) >= 1
    assert ENHANCEMENT_BASE == (3, 6, 10, 16, 24, 34)


def _difficulties():
    from asterion.domain.dungeons import DIFFICULTIES

    return DIFFICULTIES


def test_ca14_frozen_vigor_with_ceil():
    assert max_vigor_for("sentinela", 1) == 34
    assert max_vigor_for("errante", 1) == 33
    assert max_vigor_for("sentinela", 60) == 135


def test_ca15_market_fee_ceil():
    assert cumulative_fee(5) == 1
    assert cumulative_fee(0) == 0
    assert cumulative_fee(100) == 5
    assert cumulative_fee(101) == 6


@pytest.mark.parametrize(
    "slot, level, expected",
    [
        ("Principal", 1, {"ATQ": 1}),
        ("Principal", 60, {"ATQ": 16}),
        ("2H", 30, {"ATQ": 6}),
        ("Torso", 1, {"HP": 4, "DEF": 1}),
        ("Torso", 50, {"HP": 41, "DEF": 6}),
        ("Artefato", 40, {"HP": 13, "ATQ": 3, "DEF": 2, "AGI": 2}),
    ],
)
def test_equipment_core_table(slot, level, expected):
    assert equipment_core(slot, level) == expected


def test_flat_secondary_scale_and_escudo_template():
    assert SECONDARY_SCALE["HP"] == D("5.5")
    assert SECONDARY_SCALE["ATQ"] == D("0.86")
    assert SECONDARY_SCALE["DEF"] == D("1.5")
    assert SECONDARY_SCALE["AGI"] == D("2.25")
    assert equipment_core("Secundária", 60, "weapon.type.base.escudo") == {"HP": 16, "DEF": 6}


def test_new_ruleset_label():
    assert CURRENT_COMBAT_RULESET.endswith("baseline-2.0")
