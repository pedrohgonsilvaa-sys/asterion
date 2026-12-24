from decimal import Decimal
from uuid import UUID

from asterion.domain.balance import region_damage_factor
from asterion.domain.road import (
    MATERIAL_POOLS,
    VDE_BASIC_MATERIAL_CREATURE_IDS,
    create_road_combat,
    creature_for,
    material_for,
    weighted_choice,
)
from asterion.infrastructure.db.combat_codec import decode, encode

VDE_BASIC_MATERIAL_POOLS = {
    "lobo_musgoso": (("material.vde.couro_musgoso", 100),),
    "gralha_vale": (
        ("material.vde.erva_de_turfa", 70),
        ("material.vde.resina_enredada", 30),
    ),
    "peregrino_enredado": (
        ("material.vde.ferro_enredado", 70),
        ("material.vde.resina_enredada", 30),
    ),
    "aranha_cipo": (
        ("material.vde.erva_de_turfa", 60),
        ("material.vde.resina_enredada", 40),
    ),
    "cervo_no": (("material.vde.couro_musgoso", 100),),
    "sanguessuga_turfa": (
        ("material.vde.erva_de_turfa", 80),
        ("material.vde.resina_enredada", 20),
    ),
    "casca_errante": (
        ("material.vde.resina_enredada", 80),
        ("material.vde.erva_de_turfa", 20),
    ),
    "mariposa_breu_verde": (
        ("material.vde.erva_de_turfa", 65),
        ("material.vde.resina_enredada", 35),
    ),
    "vigia_enraizado": (
        ("material.vde.ferro_enredado", 90),
        ("material.vde.resina_enredada", 10),
    ),
    "no_feroz": (
        ("material.vde.couro_musgoso", 80),
        ("material.vde.resina_enredada", 20),
    ),
    "viuva_cipos": (
        ("material.vde.erva_de_turfa", 60),
        ("material.vde.resina_enredada", 40),
    ),
    "carrasco_casca": (
        ("material.vde.resina_enredada", 70),
        ("material.vde.ferro_enredado", 30),
    ),
}


def test_vde_basic_material_pools_match_the_regional_authority():
    # As criaturas de entrada dos Locais vazios copiam o pool da Sanguessuga de Turfa.
    entry_creatures = {"lesma_turfa", "broto_estrangulador"}
    assert VDE_BASIC_MATERIAL_CREATURE_IDS == frozenset(VDE_BASIC_MATERIAL_POOLS) | entry_creatures
    for creature_id in entry_creatures:
        assert MATERIAL_POOLS[creature_id] == VDE_BASIC_MATERIAL_POOLS["sanguessuga_turfa"]
    for creature_id, expected_pool in VDE_BASIC_MATERIAL_POOLS.items():
        assert MATERIAL_POOLS[creature_id] == expected_pool
        assert sum(weight for _, weight in expected_pool) == 100
        allowed = {material for material, _ in expected_pool}
        assert {
            material_for(creature_id, f"vde-pool-check:{index}")
            for index in range(256)
        } <= allowed

    assert material_for("lobo_musgoso", "seed-a") == "material.vde.couro_musgoso"
    assert material_for("cervo_no", "seed-b") == "material.vde.couro_musgoso"
    assert MATERIAL_POOLS["vigia_enraizado"] == (
        ("material.vde.ferro_enredado", 90),
        ("material.vde.resina_enredada", 10),
    )
    assert MATERIAL_POOLS["casca_errante"] == (
        ("material.vde.resina_enredada", 80),
        ("material.vde.erva_de_turfa", 20),
    )


def test_vde_material_unit_subdraws_are_ordinal_deterministic_and_allow_repeats():
    base_seed = "persisted-economic-seed"
    pool = VDE_BASIC_MATERIAL_POOLS["peregrino_enredado"]
    actual = tuple(
        material_for("peregrino_enredado", f"{base_seed}:material.basic.{ordinal}")
        for ordinal in range(4)
    )
    expected = tuple(
        weighted_choice(f"{base_seed}:material.basic.{ordinal}", pool)
        for ordinal in range(4)
    )
    assert actual == expected
    assert actual == tuple(
        material_for("peregrino_enredado", f"{base_seed}:material.basic.{ordinal}")
        for ordinal in range(4)
    )
    repeatable = tuple(
        material_for("lobo_musgoso", f"{base_seed}:material:{ordinal}")
        for ordinal in range(4)
    )
    assert repeatable == ("material.vde.couro_musgoso",) * 4











def test_vde_conditional_creature_actions_survive_combat_snapshot_round_trip():
    expected_actions = {
        "gralha_vale": "assedio",
        "no_feroz": "cacada_ferido",
        "viuva_cipos": "veneno_concentrado",
    }
    combats = {}
    for creature_id, action_id in expected_actions.items():
        creature = creature_for(creature_id)
        combat = create_road_combat(
            UUID(int=len(combats) + 1),
            "Aventureiro",
            "sentinela",
            "remanescente",
            Decimal(1000),
            creature,
            creature.unlock_level,
            None,
        )
        action = combat.enemy_actions[action_id]
        factor = region_damage_factor(creature.unlock_level)
        if creature_id == "gralha_vale":
            assert action.coefficient == Decimal("0.88") * factor
            assert action.cooldown == 3
            assert action.actor_per_bonus_if_target_hp_fraction_at_most == Decimal("0.10")
            assert action.actor_per_bonus_hp_fraction_threshold == Decimal("0.40")
        elif creature_id == "no_feroz":
            assert action.coefficient == Decimal("1.08") * factor
            assert action.cooldown == 3
            assert action.actor_per_bonus_if_target_bleeding == Decimal("0.10")
        else:
            assert action.coefficient == Decimal("0.79") * factor
            assert action.cooldown == 3
            assert action.native_dot_kind == "poison"
            assert action.native_dot_stacks_if_target_poisoned == 1
        combats[creature_id] = combat

    for index, combat in enumerate(combats.values(), start=1):
        restored = decode(encode(combat), UUID(int=index + 10), combat.ruleset, combat.version)
        for action in restored.enemy_actions.values():
            if action.id == "assedio":
                assert action.actor_per_bonus_if_target_hp_fraction_at_most == Decimal("0.10")
            elif action.id == "cacada_ferido":
                assert action.actor_per_bonus_if_target_bleeding == Decimal("0.10")
            elif action.id == "veneno_concentrado":
                assert action.native_dot_stacks_if_target_poisoned == 1














