"""Criaturas de entrada dos Locais do Desbravar que ficavam vazios.

Fontes: ``docs/specs/ASTERION_CRIATURAS_LOCAIS_VAZIOS_PROPOSTA_v0.1.0.md`` e
``docs/balance/ASTERION_NUMEROS_CRIATURAS_LOCAIS_VAZIOS_v0.1.0_PARA_APROVACAO.md``.
"""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

import pytest

from asterion.application.knowledge_catalog import CREATURE_PRESENTATION
from asterion.domain.road import (
    ALTOS_BASTILHA_LOCATION,
    ALTOS_POMBO_SELO,
    CONFINS_CARANGUEJO_REFERENCIA,
    CONFINS_FRATURAS_LIMIAR_LOCATION,
    CONFINS_LEBRE_DOBRA,
    CONFINS_NO_CENTRAL_LOCATION,
    CONFINS_SANGUESSUGA_PALIDA,
    EXPLORATION_PROFILES,
    HUNT_PROFILES,
    LOCATION_LEVEL_BANDS,
    MATERIAL_POOLS,
    NARETH_CAMPOS_LOCATION,
    NARETH_OBSERVATORIO_LOCATION,
    NARETH_POSTO,
    NARETH_POSTO_LOCATION,
    NARETH_POSTO_PROFILE,
    RUINS_LOCATION,
    VARIANT_POOL,
    VARZEAS_GALERIAS_LOCATION,
    VARZEAS_HORTOS_LOCATION,
    VDE_BAIXIOS_LOCATION,
    VDE_CLAUSTRO_LOCATION,
    create_road_combat,
    creature_for,
    eligible_creature_weights,
    is_tdo_hunt_local,
    material_for,
    road_enemy_stats,
    select_exploration_result,
)

# (Local, criatura nova, unlock_level, max_level, peso na Caçada)
ENTRIES = (
    (RUINS_LOCATION, "roedor_escombro", 1, 5, 25),
    (VDE_BAIXIOS_LOCATION, "lesma_turfa", 11, 14, 20),
    (VDE_CLAUSTRO_LOCATION, "broto_estrangulador", 11, 15, 35),
    (NARETH_CAMPOS_LOCATION, "lebre_marco_torto", 21, 24, 20),
    (NARETH_OBSERVATORIO_LOCATION, "aferidor_solto", 21, 25, 35),
    (VARZEAS_HORTOS_LOCATION, "caramujo_horto", 31, 34, 19),
    (VARZEAS_GALERIAS_LOCATION, "enguia_tubo", 31, 35, 34),
    (ALTOS_BASTILHA_LOCATION, ALTOS_POMBO_SELO, 41, 44, 24),
    (CONFINS_FRATURAS_LIMIAR_LOCATION, CONFINS_LEBRE_DOBRA, 51, 54, 14),
    (CONFINS_NO_CENTRAL_LOCATION, CONFINS_CARANGUEJO_REFERENCIA, 51, 55, 10),
)
NAMES = {
    "roedor_escombro": "Roedor de Escombro",
    "lesma_turfa": "Lesma de Turfa",
    "broto_estrangulador": "Broto Estrangulador",
    "lebre_marco_torto": "Lebre de Marco Torto",
    "aferidor_solto": "Aferidor Solto",
    "caramujo_horto": "Caramujo de Horto",
    "enguia_tubo": "Enguia de Tubo",
    ALTOS_POMBO_SELO: "Pombo de Selo",
    CONFINS_LEBRE_DOBRA: "Lebre de Dobra",
    CONFINS_CARANGUEJO_REFERENCIA: "Caranguejo de Referência",
}
# HP / ATQ / DEF / AGI de uma Comum equilibrada (Escala §3.4) nos níveis de entrada e de teto.
EXPECTED_STATS = {
    ("roedor_escombro", 1): (40, 14, 5, 5),
    ("roedor_escombro", 5): (49, 16, 6, 6),
    ("lesma_turfa", 11): (64, 21, 8, 8),
    ("lesma_turfa", 14): (74, 25, 9, 9),
    ("broto_estrangulador", 11): (64, 21, 8, 8),
    ("broto_estrangulador", 15): (78, 26, 9, 10),
    ("lebre_marco_torto", 21): (103, 34, 12, 13),
    ("lebre_marco_torto", 24): (118, 39, 14, 14),
    ("aferidor_solto", 21): (103, 34, 12, 13),
    ("aferidor_solto", 25): (124, 41, 14, 15),
    ("caramujo_horto", 31): (164, 54, 19, 20),
    ("caramujo_horto", 34): (189, 62, 22, 23),
    ("enguia_tubo", 31): (164, 54, 19, 20),
    ("enguia_tubo", 35): (198, 65, 23, 24),
    (ALTOS_POMBO_SELO, 41): (263, 86, 30, 32),
    (ALTOS_POMBO_SELO, 44): (302, 100, 34, 36),
    (CONFINS_LEBRE_DOBRA, 51): (420, 138, 48, 50),
    (CONFINS_LEBRE_DOBRA, 54): (483, 159, 55, 58),
    (CONFINS_CARANGUEJO_REFERENCIA, 51): (420, 138, 48, 50),
    (CONFINS_CARANGUEJO_REFERENCIA, 55): (506, 167, 57, 61),
}
ENTRY_IDS = {creature_id for _, creature_id, *_ in ENTRIES}


def _direct_pool(profile, level):
    """Pool pelo filtro ``unlock_level <= nível``, sem o fallback de "menor unlock"."""
    return tuple(
        creature_id
        for creature_id, _ in profile.creature_weights
        if creature_for(creature_id).unlock_level <= level
    )


@pytest.mark.parametrize(("local_id", "creature_id", "unlock", "max_level", "weight"), ENTRIES)
def test_entry_creature_definition_and_hunt_weight(
    local_id, creature_id, unlock, max_level, weight
):
    creature = creature_for(creature_id)
    assert creature.name == NAMES[creature_id]
    assert (creature.category, creature.archetype) == ("common", "balanced")
    assert (creature.unlock_level, creature.max_level) == (unlock, max_level)
    profile = HUNT_PROFILES[local_id]
    assert dict(profile.creature_weights)[creature_id] == weight
    assert sum(w for _, w in profile.creature_weights) == 100
    assert creature_id in VARIANT_POOL
    assert creature_id in MATERIAL_POOLS
    assert material_for(creature_id, "seed:material.basic.0") in {
        material for material, _ in MATERIAL_POOLS[creature_id]
    }


@pytest.mark.parametrize(("local_id", "creature_id", "unlock", "_max", "_weight"), ENTRIES)
def test_every_empty_local_has_an_eligible_creature_at_entry_level(
    local_id, creature_id, unlock, _max, _weight
):
    profile = HUNT_PROFILES[local_id]
    direct = _direct_pool(profile, unlock)
    # O fallback "menor unlock_level" não é usado: o pool direto já tem a criatura nova.
    assert creature_id in direct
    eligible = {cid for cid, _ in eligible_creature_weights(profile, unlock)}
    assert creature_id in eligible
    if not is_tdo_hunt_local(local_id):
        assert eligible == set(direct)
        # Um nível antes o pool direto é vazio: é o buraco que esta criatura fecha.
        assert _direct_pool(profile, unlock - 1) == ()


@pytest.mark.parametrize(("local_id", "creature_id", "unlock", "_max", "_weight"), ENTRIES)
def test_desbravar_offers_a_combat_at_entry_level(local_id, creature_id, unlock, _max, _weight):
    profile = EXPLORATION_PROFILES[local_id]
    combat = [item for item in profile.results if item.category == "combat"]
    assert min(item.min_level for item in combat) == unlock
    keys = {select_exploration_result(f"entry-{i}", unlock, profile=profile) for i in range(300)}
    assert any(profile.result(key).category == "combat" for key in keys)
    if profile.results and all(item.creature_id for item in combat):
        # Locais com um resultado por criatura: o da criatura nova abre no nível de entrada
        # e os pesos de combate continuam somando 100.
        mine = next(item for item in combat if item.creature_id == creature_id)
        assert mine.min_level == unlock
        assert sum(item.weight for item in combat) == 100


def test_posto_de_nareth_has_no_creature_and_no_desbravar_combat():
    assert NARETH_POSTO_PROFILE.creature_weights == ()
    assert HUNT_PROFILES[NARETH_POSTO_LOCATION].creature_weights == ()
    assert NARETH_POSTO_LOCATION not in EXPLORATION_PROFILES
    assert not any(
        "posto" in habitat
        for creature_id in ENTRY_IDS
        for habitat in CREATURE_PRESENTATION[creature_id].habitats
    )
    assert all(
        creature_id not in {c for c, _ in HUNT_PROFILES[NARETH_POSTO_LOCATION].creature_weights}
        for creature_id in ENTRY_IDS
    )
    assert NARETH_POSTO  # o Posto continua existindo como hub, só sem combate


@pytest.mark.parametrize("creature_id", sorted(ENTRY_IDS))
def test_entry_creature_barrier_matches_its_kit_decision(creature_id):
    creature = creature_for(creature_id)
    assert creature.actions
    if creature_id == ALTOS_POMBO_SELO:
        # Pombo de Selo: kit da Sanguessuga Palida como esta (medido com 1 Pocao: basico 30,8%
        # e 38,3%; recursos 15,7% e 22,8%, nos niveis 41 e 44).
        assert creature.actions == creature_for(CONFINS_SANGUESSUGA_PALIDA).actions
        assert creature.ai == creature_for(CONFINS_SANGUESSUGA_PALIDA).ai
    else:
        for action in creature.actions:
            if len(action) > 13:
                assert action[12] == Decimal(0)
                assert action[13] == 0
    assert set(creature.ai) <= {action[0] for action in creature.actions} | {"defend"}
    combat = create_road_combat(
        UUID("00000000-0000-0000-0000-0000000000a1"),
        "Tester", "sentinela", "cinereo", Decimal(1000), creature, creature.unlock_level, None,
        player_level=creature.unlock_level,
    )
    assert combat.fighters["enemy"].name == creature.name


@pytest.mark.parametrize(("creature_id", "level"), sorted(EXPECTED_STATS))
def test_entry_creature_stats_match_the_scale(creature_id, level):
    stats = road_enemy_stats(creature_for(creature_id), level)
    assert (stats.hp, stats.attack, stats.defense, stats.agility) == EXPECTED_STATS[
        (creature_id, level)
    ]


def test_location_level_bands_are_unchanged():
    assert LOCATION_LEVEL_BANDS["Ruínas do Vigia"] == (8, 10)
    assert LOCATION_LEVEL_BANDS["Baixios Enredados"] == (15, 18)
    assert LOCATION_LEVEL_BANDS["Claustro das Raízes"] == (18, 20)
    assert LOCATION_LEVEL_BANDS["Hortos Hemaris"] == (35, 39)
    assert LOCATION_LEVEL_BANDS["Galerias de Transferência"] == (37, 40)
