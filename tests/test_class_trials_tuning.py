"""Calibração das Provas de Classe (seção G.3 de docs/balance/ASTERION_ESCALA_PENDENCIAS_*).

Fixa os valores absolutos por Prova e estágio. Os pares ATQ/HP/DEF são fechados: a vitória
é um degrau (1 ponto de ATQ muda ~80% para ~20%), então qualquer mudança aqui exige nova
simulação e aprovação do autor.
"""

from decimal import Decimal

import pytest

from asterion.domain.class_trials import (
    LUMINAR_ALLY_ENTITY_ID,
    LUMINAR_ALLY_TUNED_HP,
    TRIAL_TUNING,
    errante_stage_definition,
    luminar_enemy_actions,
    luminar_stage_definition,
    oraculo_stage_definition,
    sentinel_stage_definition,
    tecelao_stage_definition,
    vigia_stage_definition,
)

D = Decimal

# (HP, ATQ, DEF, AGI) de cada inimigo hostil, na ordem das entidades (tabela G.3).
EXPECTED = {
    ("sentinela", 1): [(72, 28, 8, 7)],
    ("sentinela", 2): [(68, 21, 12, 7)],
    ("sentinela", 3): [(77, 24, 9, 7)],
    ("errante", 1): [(64, 33, 8, 8)],
    ("errante", 2): [(68, 20, 8, 8)],
    ("errante", 3): [(82, 35, 8, 8)],
    ("vigia", 1): [(66, 20, 13, 7)],
    ("vigia", 2): [(72, 24, 10, 7)],
    ("vigia", 3): [(80, 15, 8, 8)],
    ("tecelao", 1): [(62, 28, 8, 7), (20, 0, 6, 0), (20, 0, 6, 0)],
    ("tecelao", 2): [(26, 14, 6, 7), (26, 14, 6, 7), (26, 15, 6, 7)],
    ("tecelao", 3): [(75, 30, 8, 8)],
    ("oraculo", 1): [(68, 24, 10, 8)],
    ("oraculo", 2): [(72, 25, 8, 8)],
    ("oraculo", 3): [(83, 22, 8, 8)],
    ("luminar", 1): [(66, 18, 8, 7)],
    ("luminar", 2): [(75, 30, 8, 7)],
    ("luminar", 3): [(84, 30, 8, 8)],
}

DEFINITIONS = {
    "sentinela": sentinel_stage_definition,
    "errante": errante_stage_definition,
    "vigia": vigia_stage_definition,
    "tecelao": tecelao_stage_definition,
    "oraculo": oraculo_stage_definition,
    "luminar": luminar_stage_definition,
}


def _hostiles(trial: str, stage: int):
    definition = DEFINITIONS[trial](stage)
    return [
        (
            int(entity.max_hp),
            int(entity.stats["attack"]),
            int(entity.stats["defense"]),
            int(entity.stats["agility"]),
        )
        for entity in definition.entities
        if entity.team == "hostile"
    ]


@pytest.mark.parametrize(("trial", "stage"), sorted(EXPECTED))
def test_trial_stage_values_match_the_calibrated_table(trial, stage):
    assert _hostiles(trial, stage) == EXPECTED[(trial, stage)]


def test_tuning_table_covers_every_trial_stage_with_the_approved_overrides():
    assert TRIAL_TUNING == {
        ("sentinela", 1): ({"attack": 28},),
        ("sentinela", 2): ({"attack": 21},),
        ("sentinela", 3): ({"attack": 24},),
        ("errante", 1): ({"attack": 33},),
        ("errante", 2): ({"attack": 20},),
        ("errante", 3): ({"hp": 82, "attack": 35},),
        ("vigia", 1): ({"attack": 20, "defense": 13},),
        ("vigia", 2): ({"attack": 24, "defense": 10},),
        ("vigia", 3): ({"hp": 80, "attack": 15},),
        ("tecelao", 1): ({"attack": 28},),
        ("tecelao", 2): ({"attack": 14}, {"attack": 14}, {"attack": 15}),
        ("tecelao", 3): ({"attack": 30},),
        ("oraculo", 1): ({"attack": 24, "defense": 10},),
        ("oraculo", 2): ({"attack": 25},),
        ("oraculo", 3): ({"hp": 83},),
        ("luminar", 1): ({"attack": 18},),
        ("luminar", 2): ({"attack": 30},),
        ("luminar", 3): ({"attack": 30},),
    }


@pytest.mark.parametrize("stage", [1, 3])
def test_luminar_ally_has_74_hp_and_defense_7(stage):
    ally = next(
        entity
        for entity in luminar_stage_definition(stage).entities
        if entity.entity_id == LUMINAR_ALLY_ENTITY_ID
    )
    assert LUMINAR_ALLY_TUNED_HP == D(74)
    assert ally.max_hp == D(74)
    assert ally.stats["defense"] == D(7)


def test_luminar_enemy_recovery_coefficients_are_030_and_015():
    actions = luminar_enemy_actions()
    assert actions["trial.luminar.recuperacao_treino"].heal_coefficient == D("0.30")
    assert actions["trial.luminar.recuperacao_prioridade"].heal_coefficient == D("0.15")

