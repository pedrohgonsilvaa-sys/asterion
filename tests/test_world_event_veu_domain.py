"""Domínio de A Ruptura do Véu: estados, Núcleos, N global, scaling, AFK, determinismo."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal

import pytest

from asterion.domain.veu_bestiary import (
    CREATURES_BY_CODE,
    VEU_CREATURES,
    Category,
    creature_stats,
    stats_for,
)
from asterion.domain.world_events import phase_scale

D = Decimal
NOW = datetime(2026, 11, 24, 15, 0, tzinfo=UTC)








































@pytest.mark.parametrize(
    "n,hp,attack",
    [(10, "7.59", "1.135"), (50, "31.27", "1.60"), (200, "105.90", "1.60")],
)
def test_qa_scaling_follows_the_formula_not_the_spec_examples(n, hp, attack):
    # §8.5 lista 30,90 (N=50) e 103,3 (N=200), mas N^0,88 dá 31,27 e 105,90.
    # A fórmula (§8.3 e GDD §49.15) é a regra; os exemplos da spec têm erro de conta.
    scale = phase_scale(n)
    assert scale.hp == D(n) ** D("0.88")
    assert abs(scale.hp - D(hp)) < D("0.01")
    assert scale.attack == D(attack)
    assert scale.defense == 1 and scale.agility == 1


def test_boss_profile_is_the_normal_boss_not_the_solo_dungeon_base():
    from asterion.domain.combat_math import StatMultipliers, enemy_stats
    from asterion.domain.road import ARCHETYPE

    stats = stats_for(Category.BOSS, "balanced", 1)
    normal = enemy_stats(
        30,
        StatMultipliers(D("2.20"), D("1.10"), D("1.10"), D("1.00")),
        ARCHETYPE["balanced"],
        phase_scale(1),
    )
    assert stats == normal
    solo = enemy_stats(
        30, StatMultipliers(D("3.00"), D("1.10"), D("1.10"), D("1.00")), phase_scale(1)
    )
    assert stats.hp < solo.hp


def test_creature_hp_follows_the_global_n_without_sintonization():
    mandibula = CREATURES_BY_CODE["VEU-01"]
    one = creature_stats(mandibula, 1)
    ten = creature_stats(mandibula, 10)
    assert ten.hp > one.hp * D("7.5")
    assert ten.attack == pytest.approx(one.attack * D("1.135"), rel=D("0.01"))
    assert ten.defense == one.defense


def test_every_creature_has_an_engine_profile_after_the_documented_mapping():
    assert [c.code for c in VEU_CREATURES if c.engine_archetype is None] == []
    assert CREATURES_BY_CODE["VEU-03"].engine_archetype == "armored"  # Resistente
    assert CREATURES_BY_CODE["VEU-09"].engine_archetype == "controller"  # Técnico
    assert CREATURES_BY_CODE["VEU-18"].engine_archetype == "balanced"  # Equilibrado/Controlador
    for creature in VEU_CREATURES:
        assert creature_stats(creature, 10).hp > 0
















