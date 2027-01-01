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
    ("sentinela", 1): [(712, 220, 76, 66)],
    ("sentinela", 2): [(680, 170, 114, 61)],
    ("sentinela", 3): [(767, 190, 84, 70)],
    ("errante", 1): [(636, 260, 72, 74)],
    ("errante", 2): [(680, 190, 72, 74)],
    ("errante", 3): [(820, 280, 76, 78)],
    ("vigia", 1): [(658, 180, 110, 70)],
    ("vigia", 2): [(712, 170, 100, 70)],
    ("vigia", 3): [(800, 120, 76, 74)],
    ("tecelao", 1): [(614, 170, 76, 70), (198, 0, 59, 0), (198, 0, 59, 0)],
    ("tecelao", 2): [(252, 120, 55, 66), (252, 120, 55, 66), (252, 120, 55, 66)],
    ("tecelao", 3): [(745, 230, 76, 74)],
    ("oraculo", 1): [(680, 190, 100, 74)],
    ("oraculo", 2): [(712, 210, 76, 74)],
    ("oraculo", 3): [(830, 180, 80, 78)],
    ("luminar", 1): [(658, 170, 72, 70)],
    ("luminar", 2): [(640, 270, 76, 70)],
    ("luminar", 3): [(720, 250, 80, 74)],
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
        ("sentinela", 1): ({"attack": 220},),
        ("sentinela", 2): ({"attack": 170},),
        ("sentinela", 3): ({"attack": 190},),
        ("errante", 1): ({"attack": 260},),
        ("errante", 2): ({"attack": 190},),
        ("errante", 3): ({"hp": 820, "attack": 280},),
        ("vigia", 1): ({"attack": 180, "defense": 110},),
        ("vigia", 2): ({"attack": 170, "defense": 100},),
        ("vigia", 3): ({"hp": 800, "attack": 120},),
        ("tecelao", 1): ({"attack": 170},),
        ("tecelao", 2): ({"attack": 120}, {"attack": 120}, {"attack": 120}),
        ("tecelao", 3): ({"attack": 230},),
        ("oraculo", 1): ({"attack": 190, "defense": 100},),
        ("oraculo", 2): ({"attack": 210},),
        ("oraculo", 3): ({"hp": 830, "attack": 180},),
        ("luminar", 1): ({"attack": 170},),
        ("luminar", 2): ({"hp": 640, "attack": 270},),
        ("luminar", 3): ({"hp": 720, "attack": 250},),
    }


@pytest.mark.parametrize("stage", [1, 3])
def test_luminar_ally_has_740_hp_and_defense_of_the_kit(stage):
    ally = next(
        entity
        for entity in luminar_stage_definition(stage).entities
        if entity.entity_id == LUMINAR_ALLY_ENTITY_ID
    )
    assert LUMINAR_ALLY_TUNED_HP == D(740)
    assert ally.max_hp == D(740)
    assert ally.stats["defense"] == D(68)


def test_luminar_enemy_recovery_coefficients_are_030_and_015():
    actions = luminar_enemy_actions()
    assert actions["trial.luminar.recuperacao_treino"].heal_coefficient == D("0.30")
    assert actions["trial.luminar.recuperacao_prioridade"].heal_coefficient == D("0.15")

