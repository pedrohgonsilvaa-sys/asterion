from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

from asterion.application.bestiary import ALTOS_PEDREIRA_DISTINCTIVE_BOSS_MASTERY
from asterion.application.dungeons import (
    ALTOS_PEDREIRA_FAMILY_ID,
    DUNGEON_FAMILIES,
    _encounter_specs,
    _enemy_rewards_for,
)
from asterion.domain.altos_pedreira_dungeon import (
    ALTOS_PEDREIRA_BASIC_MATERIAL_WEIGHTS,
    ALTOS_PEDREIRA_CORE_ID,
    ALTOS_PEDREIRA_FIRST_CLEAR_PREFIX,
    ALTOS_PEDREIRA_RECIPE_UNLOCK,
    altos_pedreira_encounter_specs,
    create_altos_pedreira_combat,
)
from asterion.domain.balance import HARD_DUNGEON_SOLO
from asterion.domain.combat import (
    _fighter_stat,
)
from asterion.domain.dungeons import (
    DIFFICULTIES,
    weighted_material_for_ordinal,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.professions import canonical_recipe
from asterion.domain.road import (
    ALTOS_ESCARAVELHO_BASALTO,
    ALTOS_PEDREIRA_OPERARIO,
    ALTOS_PEDREIRA_PESO_SEM_FIM,
    ALTOS_PEDREIRA_PRENSOR,
)
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal


def _combat(ordinal: int, *, difficulty: str = "stable", group_size: int = 1):
    return create_altos_pedreira_combat(
        uuid4(),
        name="Aventureiro",
        character_class="sentinela",
        race="remanescente",
        hp=D(5000),
        level=47,
        difficulty=difficulty,
        equipment=EquipmentConfigurationSnapshot(0),
        active_art_ids=(),
        ordinal=ordinal,
        run_seed=f"altos-pedreira:{ordinal}:{difficulty}:{group_size}",
        initial_group_size=group_size,
    )


def test_altos_pedreira_family_and_difficulty_gates_are_canonical():
    family = DUNGEON_FAMILIES[ALTOS_PEDREIRA_FAMILY_ID]
    assert family.family_id == "dungeon.altos.pedreira_contrapeso"
    assert family.entry_location == "Pedreiras Suspensas"
    assert family.discovery_unlock == "unlock.dungeon.altos.pedreira_contrapeso"
    assert (family.reference_level, family.encounter_count) == (
        47,
        5,
    )


def test_altos_pedreira_has_five_exact_encounters_and_zero_economy_for_elements():
    expected = {
        1: {ALTOS_PEDREIRA_OPERARIO},
        2: {ALTOS_PEDREIRA_OPERARIO, ALTOS_ESCARAVELHO_BASALTO},
        3: {ALTOS_PEDREIRA_PRENSOR},
        4: {ALTOS_PEDREIRA_OPERARIO, "encounter_element.altos.pedreira.trava_carga"},
        5: {ALTOS_PEDREIRA_PESO_SEM_FIM},
    }
    for ordinal, creature_ids in expected.items():
        run = SimpleNamespace(
            dungeon_family_id=ALTOS_PEDREIRA_FAMILY_ID,
            difficulty="rupture",
            initial_group_size=4,
            reference_level=60,
        )
        specs = _encounter_specs(run, ordinal)
        assert {spec.creature.creature_id for spec in specs} == creature_ids
        expected_level = 45 if ordinal < 3 else 46 if ordinal < 5 else 47
        assert {spec.level for spec in specs} == {expected_level}
        assert {
            creature_id for creature_id, _level, _category in _enemy_rewards_for(run, ordinal)
        } == {spec.creature.creature_id for spec in specs if spec.required_for_victory}
    fourth = altos_pedreira_encounter_specs(4, "stable", 1)
    travas = [spec for spec in fourth if spec.fighter_key.startswith("trava_")]
    assert len(travas) == 3
    assert all(spec.passive and not spec.required_for_victory for spec in travas)
    assert all(spec.stat_multipliers.hp == D("0.20") * HARD_DUNGEON_SOLO[0] for spec in travas)
    assert all(spec.stat_multipliers.defense == D("0.80") for spec in travas)
    assert [row[1] for row in _enemy_rewards_for(run, 4)] == [46]


def test_altos_pedreira_travas_supply_per_active_four_percent_defense():
    combat = _combat(4)
    operator_defense = combat.fighters["operario"].stats.defense
    assert len(combat.stat_auras) == 1
    assert combat.stat_auras[0].source_fighter_keys == ("trava_1", "trava_2", "trava_3")
    assert _fighter_stat(combat, "operario", "defense") == operator_defense * D("1.12")
    combat.fighters["trava_2"].hp = D(0)
    assert _fighter_stat(combat, "operario", "defense") == operator_defense * D("1.08")


def test_altos_pedreira_creatures_use_published_actions_and_boss_phases():
    first = _combat(1)
    assert set(first.enemy_actions) == {"ferramenta_inercial", "golpe_arrasto"}
    assert first.enemy_actions["ferramenta_inercial"].coefficient == D("1.06")
    assert first.enemy_actions["golpe_arrasto"].coefficient == D("0.90")
    assert first.enemy_actions["golpe_arrasto"].effect_stat == "defense"
    assert first.enemy_actions["golpe_arrasto"].attack_debuff == D("0.10")
    assert first.enemy_actions["golpe_arrasto"].duration == 2
    assert first.enemy_actions["golpe_arrasto"].cooldown == 3

    elite = _combat(3)
    assert set(elite.enemy_actions) == {
        "impacto_prensa",
        "placa_compressao",
        "pressao_trilho",
        "curso_completo",
    }
    assert elite.enemy_actions["placa_compressao"].self_barrier_coefficient == D("0.95")
    assert elite.enemy_actions["pressao_trilho"].coefficient == D("1.30")
    assert elite.enemy_actions["curso_completo"].prepared is True
    assert elite.enemy_actions["curso_completo"].coefficient == D("1.75")

    boss = _combat(5, difficulty="rupture", group_size=4)
    assert set(boss.enemy_actions) == {
        "impacto_carro",
        "cabo_tensao",
        "contrapeso_elevado",
        "contrapeso_baixo",
        "queda_massa",
    }
    assert boss.phase_id == "I"
    assert [(trigger.hp_fraction_at_most, trigger.phase_id) for trigger in boss.phase_triggers] == [
        (D("0.65"), "II"),
        (D("0.30"), "III"),
    ]
    elevated = boss.enemy_actions["contrapeso_elevado"]
    low = boss.enemy_actions["contrapeso_baixo"]
    fall = boss.enemy_actions["queda_massa"]
    assert elevated.cooldown == low.cooldown == 5
    assert elevated.self_effects[0].magnitude == D("0.08")
    assert elevated.self_effects[1].magnitude == D("0.08")
    assert elevated.skip_if_any_self_effect_active == (
        "altos.pedreira.contrapeso_elevado.attack",
        "altos.pedreira.contrapeso_baixo.attack",
    )
    assert low.self_barrier_hp_fraction == D("0.08")
    assert low.self_barrier_duration == 2 and low.skip_if_barrier_active
    assert low.skip_if_self_effect_active == "altos.pedreira.contrapeso_elevado.attack"
    assert low.phase_ids == ("I", "II")
    assert fall.prepared is True and fall.coefficient == D("1.88") and fall.cooldown == 5
    assert fall.skip_if_actor_last_action == ("queda_massa",)
    assert boss.phase_triggers[0].ai_priority != boss.phase_triggers[1].ai_priority
    assert boss.configuration_snapshot["dungeon"]["initial_group_size"] == 4
    assert boss.fighters["peso_sem_fim"].stats.hp > _combat(5).fighters["peso_sem_fim"].stats.hp


def test_altos_pedreira_boss_constraints_survive_combat_snapshot_codec():
    combat = _combat(5)
    restored = decode(encode(combat), combat.id, combat.ruleset, combat.version)
    elevated = restored.enemy_actions["contrapeso_elevado"]
    assert elevated.skip_if_any_self_effect_active == (
        "altos.pedreira.contrapeso_elevado.attack",
        "altos.pedreira.contrapeso_baixo.attack",
    )
    assert restored.phase_triggers[0].ai_priority == combat.phase_triggers[0].ai_priority
    assert restored.enemy_actions["queda_massa"].skip_if_actor_last_action == ("queda_massa",)


def test_altos_pedreira_settlement_recipe_and_knowledge_contracts():
    family = DUNGEON_FAMILIES[ALTOS_PEDREIRA_FAMILY_ID]
    assert dict(family.completion_xp_by_difficulty) == {
        "stable": 76,
        "fractured": 94,
        "rupture": 147,
    }
    assert dict(family.first_clear_xp_by_difficulty) == {
        "stable": 122,
        "fractured": 150,
        "rupture": 235,
    }
    assert dict(family.crowns_by_difficulty) == {"stable": 65, "fractured": 97, "rupture": 180}
    assert family.basic_material_weights == ALTOS_PEDREIRA_BASIC_MATERIAL_WEIGHTS
    assert DIFFICULTIES["rupture"].reference_level == 60
    assert DIFFICULTIES["rupture"].cores == 4
    assert DIFFICULTIES["rupture"].catalysts == 4
    assert DIFFICULTIES["rupture"].fragments == 7
    assert ALTOS_PEDREIRA_CORE_ID == family.core_id
    assert ALTOS_PEDREIRA_FIRST_CLEAR_PREFIX == family.first_clear_prefix
    assert ALTOS_PEDREIRA_RECIPE_UNLOCK == family.recipe_unlock

    materials = {material_id for material_id, _weight in family.basic_material_weights}
    results = [
        weighted_material_for_ordinal("fixed-seed", i, family.basic_material_weights)
        for i in range(100)
    ]
    assert set(results) <= materials
    assert results == [
        weighted_material_for_ordinal("fixed-seed", i, family.basic_material_weights)
        for i in range(100)
    ]

    recipe = canonical_recipe("recipe.altos.pedreira.relicario_peso_suspenso")
    assert recipe is not None
    # Nome próprio: "Relicário do Peso Suspenso" é só o do Flagelo (autor, 2026-12-25).
    assert recipe.name == recipe.output_name == "Relicário da Pedra-Lastro"
    assert (
        recipe.output_id,
        recipe.profession_id,
        recipe.required_level,
        recipe.grade,
        recipe.rarity,
        recipe.output_slot,
        recipe.sw,
    ) == (
        "equipment.altos.special.relicario_peso_suspenso",
        "jeweler",
        12,
        5,
        "Raro",
        "Artefato",
        2,
    )
    assert [(row.material_id, row.quantity) for row in recipe.fixed_materials] == [
        ("material.altos.ferro_contrapeso", 10),
        ("material.altos.cinza_basalto", 6),
        ("material.tdo.fragmento_aprimoramento_v", 8),
        (ALTOS_PEDREIRA_CORE_ID, 1),
    ]
    assert ALTOS_PEDREIRA_DISTINCTIVE_BOSS_MASTERY[ALTOS_PEDREIRA_PESO_SEM_FIM] == {
        "first_victory",
        "action:contrapeso_elevado",
        "action:contrapeso_baixo",
        "action:queda_massa",
    }


