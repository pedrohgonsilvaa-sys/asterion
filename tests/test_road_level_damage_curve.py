"""Item 4 (curva por nível do Roedor de Escombro) e item 9 (raça neutra, log do golpe).

Decisões: docs/decisoes/FINAL_ITEM4.md e FINAL_DESIGN.md (item 9).
"""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

import pytest

from asterion.domain.combat_math import defense_reduction, direct_damage
from asterion.domain.road import (
    LEVEL_DAMAGE_CURVE,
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


def test_only_the_roedor_has_a_curve():
    assert set(LEVEL_DAMAGE_CURVE) == {"roedor_escombro"}
    for creature_id in (
        "lesma_turfa", "broto_estrangulador", "lebre_marco_torto", "aferidor_solto",
        "caramujo_horto", "enguia_tubo",
    ):
        assert level_damage_factor(creature_id, creature_for(creature_id).unlock_level) == 1
        assert level_damage_factor(creature_id, creature_for(creature_id).max_level) == 1


def test_roedor_factor_by_level():
    assert level_damage_factor("roedor_escombro", 1) == D("0.88")
    assert level_damage_factor("roedor_escombro", 5) == D("0.90")
    assert level_damage_factor("roedor_escombro", 3) == D("0.89")
    assert level_damage_factor("roedor_escombro", 8) == D("0.90")  # acima do teto: trava


@pytest.mark.parametrize(("level", "factor"), [(1, D("0.88")), (5, D("0.90"))])
def test_roedor_combat_actions_use_the_level_factor(level, factor):
    base = creature_for("roedor_escombro").actions
    actions = _combat("roedor_escombro", level).enemy_actions
    assert actions
    for specification in base:
        assert actions[specification[0]].coefficient == D(specification[2]) * factor


def test_other_entry_creature_keeps_its_kit_coefficients():
    base = creature_for("caramujo_horto").actions
    actions = _combat("caramujo_horto", 31).enemy_actions
    for specification in base:
        assert actions[specification[0]].coefficient == D(specification[2])


def test_twenty_damage_hit_cannot_come_from_dog_level_3():
    """Reproduz domain/combat_math.py:319-342 para o Cão Nv.3 (ATQ 16) contra DEF 9.

    ATQ x coef (x1,5 crítico) x (1 - DEF/(DEF + 120 x G(nível))) x (1 - mitigação), teto.
    """
    attack, defense, level = D(16), D(9), 3
    reduction = defense_reduction(defense, level)
    assert D("0.51") < reduction < D("0.53")  # 9 / (9 + 8,2)
    normal = direct_damage(attack, D("1.00"), defense, level)
    best_crit = direct_damage(attack, D("1.10"), defense, level, critical=True)
    assert normal == 8  # 16 x 0,478 = 7,6 -> 8
    assert best_crit == 13  # 16 x 1,10 x 1,5 x 0,478 = 12,6 -> 13
    assert best_crit < 20
    # Para chegar a 20 com estes números faltaria ATQ ou DEF diferentes (ex.: DEF 0).
    assert direct_damage(attack, D("1.10"), D(0), level, critical=True) == 27
    # Defender (mitigação 0,45) reduz ainda mais.
    assert direct_damage(attack, D("1.00"), defense, level, mitigation=D("0.45")) == 5
