"""Item 4 (curva por nível do Roedor de Escombro) e item 9 (raça neutra, log do golpe).

Decisões: docs/decisoes/FINAL_ITEM4.md e FINAL_DESIGN.md (item 9).
"""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

import pytest

from asterion.domain.balance import CREATURE_DAMAGE, region_damage_factor
from asterion.domain.combat_math import defense_reduction, direct_damage
from asterion.domain.road import (
    CREATURE_CATALOG,
    create_road_combat,
    creature_for,
    level_damage_factor,
)

D = Decimal
NEUTRAL_RACE = "velado"  # sem bônus de atributo; nenhuma raça é 100% neutra (ver simulador)


def _combat(creature_id: str, level: int):
    creature = creature_for(creature_id)
    return create_road_combat(
        UUID("00000000-0000-0000-0000-0000000000b1"),
        "Tester", "sentinela", NEUTRAL_RACE, D(1000), creature, level, None,
        player_level=level,
    )


def test_creatures_outside_the_table_only_get_the_region_factor():
    for creature_id in (
        "lesma_turfa", "broto_estrangulador", "lebre_marco_torto", "aferidor_solto",
        "caramujo_horto", "enguia_tubo",
    ):
        for level in (creature_for(creature_id).unlock_level, creature_for(creature_id).max_level):
            assert level_damage_factor(creature_id, level) == region_damage_factor(level)


def test_dungeon_and_boss_creatures_do_not_get_the_region_factor():
    for creature_id in ("custodio_enredado", "alfa_cinereo"):
        creature = next((c for c in CREATURE_CATALOG if c.creature_id == creature_id), None)
        roaming = creature_id == "alfa_cinereo"
        assert creature is not None
        assert (level_damage_factor(creature_id, 20) > 1) is roaming
    for creature in CREATURE_CATALOG:
        if creature.category == "boss" and creature.creature_id not in CREATURE_DAMAGE:
            assert level_damage_factor(creature.creature_id, 20) == 1


def test_roedor_factor_by_level():
    assert level_damage_factor("roedor_escombro", 1) == D("0.86")
    assert level_damage_factor("roedor_escombro", 5) == D("0.92") * region_damage_factor(5)
    assert level_damage_factor("roedor_escombro", 3) == D("0.89") * region_damage_factor(3)
    # acima do teto: trava
    assert level_damage_factor("roedor_escombro", 8) == D("0.92") * region_damage_factor(8)


@pytest.mark.parametrize(("level", "factor"), [(1, D("0.86")), (5, D("0.92"))])
def test_roedor_combat_actions_use_the_level_factor(level, factor):
    base = creature_for("roedor_escombro").actions
    actions = _combat("roedor_escombro", level).enemy_actions
    assert actions
    for specification in base:
        expected = D(specification[2]) * factor * region_damage_factor(level)
        assert actions[specification[0]].coefficient == pytest.approx(expected)


def test_other_entry_creature_keeps_its_kit_coefficients():
    base = creature_for("caramujo_horto").actions
    actions = _combat("caramujo_horto", 31).enemy_actions
    for specification in base:
        expected = D(specification[2]) * region_damage_factor(31)
        assert actions[specification[0]].coefficient == pytest.approx(expected)


def test_two_hundred_damage_hit_cannot_come_from_dog_level_3():
    """Reproduz domain/combat_math.py:319-342 para o Cão Nv.3 (ATQ 160) contra DEF 90.

    ATQ x coef (x1,5 crítico) x (1 - DEF/(DEF + 1200 x G(nível))) x (1 - mitigação), teto.
    """
    attack, defense, level = D(160), D(90), 3
    reduction = defense_reduction(defense, level)
    assert D("0.51") < reduction < D("0.53")  # 90 / (90 + 82)
    normal = direct_damage(attack, D("1.00"), defense, level)
    best_crit = direct_damage(attack, D("1.10"), defense, level, critical=True)
    assert normal == 77  # 160 x 0,478 = 76,4 -> 77
    assert best_crit == 127  # 160 x 1,10 x 1,5 x 0,478 = 126
    assert best_crit < 200
    # Para chegar a 200 com estes números faltaria ATQ ou DEF diferentes (ex.: DEF 0).
    assert direct_damage(attack, D("1.10"), D(0), level, critical=True) == 264
    # Defender (mitigação 0,60) reduz ainda mais.
    assert direct_damage(attack, D("1.00"), defense, level, mitigation=D("0.60")) == 31
