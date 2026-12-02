from copy import deepcopy
from decimal import Decimal
from uuid import uuid4

from asterion.application.bestiary import CONFINS_ARQUIVO_BOSS_MASTERY
from asterion.application.dungeons import (
    CONFINS_ARQUIVO_FAMILY_ID,
    DUNGEON_FAMILIES,
    _encounter_specs,
    _enemy_rewards_for,
)
from asterion.domain.combat import (
    CombatEvent,
    _resolve_phase_triggers,
    act,
    action_target_ids,
    active_player_key,
    allowed_actions,
)
from asterion.domain.confins_arquivo_dungeon import (
    CONFINS_ARQUIVO_BASIC_MATERIAL_WEIGHTS,
    CONFINS_ARQUIVO_BOSS,
    CONFINS_ARQUIVO_CORE_ID,
    CONFINS_ARQUIVO_DISCOVERY_UNLOCK,
    CONFINS_ARQUIVO_ENVIRONMENTS,
    CONFINS_ARQUIVO_PHASE_II,
    CONFINS_ARQUIVO_PHASE_III,
    CONFINS_ARQUIVO_RECIPE_UNLOCK,
    create_confins_arquivo_combat,
)
from asterion.domain.confins_arquivo_dungeon import (
    CONFINS_ARQUIVO_FAMILY_ID as DOMAIN_FAMILY_ID,
)
from asterion.domain.dungeons import (
    DIFFICULTIES,
    catalyst_material_id,
    fragment_material_id,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.professions import canonical_recipe, recipe_crown_cost
from asterion.domain.road import (
    CONFINS_ARQUIVO_ECO,
    CONFINS_ARQUIVO_GUARDIAN,
    CONFINS_ESTRADAS_AUSENTES,
)
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal


def _combat(ordinal: int, *, difficulty: str = "stable", group_size: int = 1):
    return create_confins_arquivo_combat(
        uuid4(),
        name="Aventureiro",
        character_class="sentinela",
        race="remanescente",
        hp=D(5000),
        level=60 if difficulty == "rupture" else 57,
        difficulty=difficulty,
        equipment=EquipmentConfigurationSnapshot(0),
        active_art_ids=(),
        ordinal=ordinal,
        run_seed=f"confins-arquivo:{ordinal}:{difficulty}:{group_size}",
        initial_group_size=group_size,
    )




def test_confins_arquivo_family_roster_rewards_and_recipe_are_canonical():
    family = DUNGEON_FAMILIES[CONFINS_ARQUIVO_FAMILY_ID]
    assert family.family_id == DOMAIN_FAMILY_ID == "dungeon.confins.arquivo_retorno"
    assert family.name == "Arquivo do Retorno"
    assert family.entry_location == CONFINS_ESTRADAS_AUSENTES
    assert family.discovery_unlock == CONFINS_ARQUIVO_DISCOVERY_UNLOCK
    assert family.required_quest_ids == ("P32",)
    assert (family.reference_level, family.encounter_count) == (
        57,
        5,
    )
    assert dict(family.completion_xp_by_difficulty) == {
        "stable": 14_870,
        "fractured": 18_220,
        "rupture": 24_240,
    }
    assert dict(family.first_clear_xp_by_difficulty) == {
        "stable": 23_792,
        "fractured": 29_152,
        "rupture": 38_784,
    }
    assert dict(family.crowns_by_difficulty) == {
        "stable": 770,
        "fractured": 1_150,
        "rupture": 1_800,
    }
    assert family.basic_material_weights == CONFINS_ARQUIVO_BASIC_MATERIAL_WEIGHTS
    assert [DIFFICULTIES[key].vigor for key in ("stable", "fractured", "rupture")] == [
        1,
        1,
        1,
    ]
    assert [DIFFICULTIES[key].consumable_limit for key in ("stable", "fractured", "rupture")] == [
        6,
        5,
        4,
    ]
    assert [DIFFICULTIES[key].brazier_percent for key in ("stable", "fractured", "rupture")] == [
        70,
        40,
        20,
    ]
    assert [DIFFICULTIES[key].basic_materials for key in ("stable", "fractured", "rupture")] == [
        8,
        11,
        14,
    ]
    assert [DIFFICULTIES[key].catalysts for key in ("stable", "fractured", "rupture")] == [
        2,
        3,
        4,
    ]
    assert [DIFFICULTIES[key].cores for key in ("stable", "fractured", "rupture")] == [1, 2, 4]
    assert [DIFFICULTIES[key].fragments for key in ("stable", "fractured", "rupture")] == [
        2,
        4,
        7,
    ]
    assert [DIFFICULTIES[key].pity_points for key in ("stable", "fractured", "rupture")] == [
        1,
        2,
        4,
    ]
    assert [DIFFICULTIES[key].rune_chance for key in ("stable", "fractured", "rupture")] == [
        20,
        35,
        50,
    ]
    assert [DIFFICULTIES[key].recipe_chance for key in ("stable", "fractured", "rupture")] == [
        8,
        15,
        25,
    ]
    assert DIFFICULTIES["stable"].equipment_bands == (
        (2_500, "Comum"),
        (5_000, "Raro"),
        (2_200, "Épico"),
        (280, "Lendário"),
        (20, "Mítico"),
    )
    assert DIFFICULTIES["fractured"].equipment_bands == (
        (1_000, "Comum"),
        (4_500, "Raro"),
        (3_800, "Épico"),
        (650, "Lendário"),
        (50, "Mítico"),
    )
    assert DIFFICULTIES["rupture"].equipment_bands == (
        (0, "Comum"),
        (2_000, "Raro"),
        (6_000, "Épico"),
        (1_900, "Lendário"),
        (100, "Mítico"),
    )

    expected = {
        1: [(CONFINS_ARQUIVO_ECO, 54)],
        2: [(CONFINS_ARQUIVO_ECO, 55), (CONFINS_ARQUIVO_ECO, 55)],
        3: [(CONFINS_ARQUIVO_GUARDIAN, 56)],
        4: [(CONFINS_ARQUIVO_ECO, 57)],
        5: [(CONFINS_ARQUIVO_BOSS, 57)],
    }
    run = type(
        "Run",
        (),
        {
            "dungeon_family_id": CONFINS_ARQUIVO_FAMILY_ID,
            "difficulty": "rupture",
            "initial_group_size": 4,
            "reference_level": 60,
        },
    )()
    for ordinal, expected_creatures in expected.items():
        specs = _encounter_specs(run, ordinal)
        assert [(spec.creature.creature_id, spec.level) for spec in specs] == expected_creatures
        assert len(_enemy_rewards_for(run, ordinal)) == len(expected_creatures)
    assert set(_enemy_rewards_for(run, 4)[0]) == {CONFINS_ARQUIVO_ECO, 57, "common"}
    assert "Placa de Registro de Entrada" in CONFINS_ARQUIVO_ENVIRONMENTS[4]
    assert "Placa de Registro de Saída" in CONFINS_ARQUIVO_ENVIRONMENTS[4]

    recipe = canonical_recipe(CONFINS_ARQUIVO_RECIPE_UNLOCK)
    assert recipe is not None
    assert recipe.output_id == "equipment.confins.special.relicario_entrada_duplicada"
    assert recipe.output_slot == "Artefato" and recipe.rarity == "Raro"
    assert recipe.grade == 6 and recipe.required_level == 15 and recipe.sw == 2
    assert recipe.fixed_materials == (
        type(recipe.fixed_materials[0])("material.confins.ferro_baliza", 10),
        type(recipe.fixed_materials[0])("material.confins.po_referencia", 6),
        type(recipe.fixed_materials[0])("material.tdo.fragmento_aprimoramento_vi", 8, False),
        type(recipe.fixed_materials[0])(CONFINS_ARQUIVO_CORE_ID, 1),
    )
    assert recipe_crown_cost(recipe, 60) == 700
    assert catalyst_material_id(57).endswith("catalisador_elite_vi")
    assert fragment_material_id(57).endswith("fragmento_aprimoramento_vi")


def test_confins_arquivo_boss_actions_scaling_and_three_persistent_phases():
    eco = _combat(1)
    assert set(eco.enemy_actions) == {
        "sinal_presenca",
        "passagem_repetida",
        "rasura_registro",
    }
    assert eco.enemy_actions["sinal_presenca"].coefficient == D("0.95")
    assert eco.enemy_actions["passagem_repetida"].coefficient == D("1.10")
    assert eco.enemy_actions["passagem_repetida"].cooldown == 2
    assert eco.enemy_actions["rasura_registro"].coefficient == D("0.85")
    assert eco.enemy_actions["rasura_registro"].effect_stat == "per"
    assert eco.enemy_actions["rasura_registro"].attack_debuff == D("0.10")
    assert eco.enemy_actions["rasura_registro"].duration == 2
    assert eco.enemy_actions["rasura_registro"].cooldown == 3

    guardian = _combat(3)
    assert guardian.enemy_actions["reconstituir_postura"].self_barrier_coefficient == D("1.00")
    assert guardian.enemy_actions["reconstituir_postura"].cooldown == 3
    assert guardian.enemy_actions["revisao_retorno"].coefficient == D("0.90")
    assert guardian.enemy_actions["revisao_retorno"].attack_debuff == D("0.10")
    assert guardian.enemy_actions["revisao_retorno"].effect_stat == "defense"
    assert guardian.enemy_actions["volta_indevida"].prepared
    assert guardian.enemy_actions["volta_indevida"].coefficient == D("1.75")
    assert guardian.enemy_actions["volta_indevida"].cooldown == 4

    book = _combat(4)
    dungeon_context = book.configuration_snapshot["dungeon"]
    assert dungeon_context["contextual_evidence"] == [
        "codex.fragment.confins.arquivo.placa_entrada",
        "codex.fragment.confins.arquivo.placa_saida",
    ]
    assert len([fighter for fighter in book.fighters.values() if fighter.side == "enemy"]) == 1
    restored_book = decode(encode(book), book.id, book.ruleset, book.version)
    assert restored_book.configuration_snapshot["dungeon"]["contextual_evidence"] == (
        dungeon_context["contextual_evidence"]
    )

    solo = _combat(5, difficulty="stable", group_size=1)
    group = _combat(5, difficulty="stable", group_size=4)
    fractured = _combat(5, difficulty="fractured", group_size=1)
    boss = solo.fighters["enemy"]
    assert boss.name == "O Que Chega Antes"
    assert set(solo.enemy_actions) == {
        "marca_chegada",
        "registro_antecipado",
        "cobertura_anterior",
        "queda_retorno",
        "retorno_sem_ida",
    }
    assert solo.enemy_actions["marca_chegada"].coefficient == D("1.00")
    registro = solo.enemy_actions["registro_antecipado"]
    assert registro.coefficient == D("0.90") and registro.effect_stat == "agility"
    assert registro.attack_debuff == D("0.10") and registro.duration == 2
    assert registro.cooldown == 3
    cobertura = solo.enemy_actions["cobertura_anterior"]
    assert cobertura.self_barrier_hp_fraction == D("0.08")
    assert cobertura.cooldown == 4 and cobertura.max_uses_per_combat == 2
    assert cobertura.phase_ids == ("II", "III")
    assert solo.enemy_actions["queda_retorno"].coefficient == D("0.80")
    assert solo.enemy_actions["queda_retorno"].target_mode == "all_opponents"
    prepared = solo.enemy_actions["retorno_sem_ida"]
    assert prepared.prepared and prepared.coefficient == D("1.80")
    assert prepared.cooldown == 5 and prepared.phase_ids == ("III",)
    assert boss.stats.hp < group.fighters["enemy"].stats.hp
    assert fractured.fighters["enemy"].stats.hp > boss.stats.hp
    assert solo.phase_id == "I"
    assert [
        (trigger.hp_fraction_at_most, trigger.phase_id)
        for trigger in solo.phase_triggers
    ] == [(D("0.70"), "II"), (D("0.35"), "III")]
    assert CONFINS_ARQUIVO_BOSS_MASTERY[CONFINS_ARQUIVO_BOSS] == {
        "first_victory",
        "phase:registro_antecipado",
        "phase:registro_refeito",
        "action:queda_retorno",
        "stable_first_clear",
    }

    boss.hp = boss.stats.hp * D("0.70")
    _resolve_phase_triggers(solo)
    assert solo.phase_id == "II"
    phase_ii_triggers = set(solo.phase_triggered_ids)
    _resolve_phase_triggers(solo)
    assert solo.phase_triggered_ids == phase_ii_triggers
    boss.hp = boss.stats.hp * D("0.35")
    _resolve_phase_triggers(solo)
    assert solo.phase_id == "III"
    restored = decode(encode(solo), solo.id, solo.ruleset, solo.version)
    assert restored.phase_id == "III"
    assert {CONFINS_ARQUIVO_PHASE_II, CONFINS_ARQUIVO_PHASE_III}.issubset(
        restored.phase_triggered_ids
    )
    assert restored.enemy_actions["retorno_sem_ida"].prepared

    telegraph = _combat(5)
    telegraph.fighters["enemy"].hp = (
        telegraph.fighters["enemy"].stats.hp * D("0.35")
    )
    _resolve_phase_triggers(telegraph)
    for action_id in (
        "cobertura_anterior",
        "registro_antecipado",
        "queda_retorno",
        "marca_chegada",
    ):
        telegraph.fighters["enemy"].cooldowns[action_id] = 999
    actor_key = active_player_key(telegraph)
    target = action_target_ids(telegraph, "attack", actor_key=actor_key)[0]
    telegraph = act(telegraph, "attack", target_id=target, actor_key=actor_key)
    assert telegraph.prepared_action == "retorno_sem_ida"
    assert telegraph.prepared_source == "enemy"
    restored_telegraph = decode(
        encode(telegraph), telegraph.id, telegraph.ruleset, telegraph.version
    )
    assert restored_telegraph.prepared_action == "retorno_sem_ida"
    assert restored_telegraph.prepared_source == "enemy"


def _scripted_result(state, action_id, *, target_id=None, actor_key=None, defeat=False):
    actor_key = actor_key or "player"
    if action_id not in allowed_actions(state, actor_key):
        return state
    if target_id not in action_target_ids(state, action_id, actor_key=actor_key):
        return state
    updated = deepcopy(state)
    active = updated.fighters[actor_key]
    updated.events.append(
        CombatEvent(
            len(updated.events),
            updated.round,
            actor_key,
            action_id,
            target=target_id,
            actor_entity_id=active.id,
        )
    )
    if defeat:
        updated.fighters[actor_key].hp = D(0)
        updated.result = "defeat"
    else:
        for fighter in updated.fighters.values():
            if fighter.side == "enemy" and fighter.required_for_victory:
                fighter.hp = D(0)
        updated.result = "victory"
    updated.version += 1
    return updated


def _script_actions(
    monkeypatch, *, brazier_by_difficulty, fail_once=None, action_calls=None
):
    brazier_rolls = []
    attempts = set()

    def roll_brazier(seed, difficulty):
        brazier_rolls.append((seed, difficulty))
        return brazier_by_difficulty[difficulty]

    def act(state, action_id, *, target_id=None, actor_key=None, effect_id=None):
        if action_calls is not None:
            action_calls.append((action_id, target_id, actor_key, effect_id))
        ordinal = state.configuration_snapshot["dungeon"]["ordinal"]
        should_fail = fail_once == ordinal and ordinal not in attempts
        attempts.add(ordinal)
        return _scripted_result(
            state,
            action_id,
            target_id=target_id,
            actor_key=actor_key,
            defeat=should_fail,
        )

    monkeypatch.setattr("asterion.application.dungeons.roll_brazier", roll_brazier)
    monkeypatch.setattr("asterion.application.dungeons.act", act)
    return brazier_rolls




async def _clear_run(service, actor: int):
    current = await service.start_solo(actor, family_id=CONFINS_ARQUIVO_FAMILY_ID)
    assert current is not None and current.run_id is not None
    run_id = current.run_id
    assert current.has_brazier is None
    for ordinal in range(1, 6):
        if current.kind == "brazier":
            current = await service.activate_brazier(actor, run_id, current.state_version)
            assert current is not None and current.kind in {"ready", "combat"}
        fight = await service.begin_encounter(actor, run_id, current.state_version)
        assert fight is not None and fight.kind == "combat" and fight.combat is not None
        assert fight.activity_id is not None
        assert fight.combat.configuration_snapshot["dungeon"]["ordinal"] == ordinal
        enemies = [fighter for fighter in fight.combat.fighters.values() if fighter.side == "enemy"]
        expected_names = {
            1: ["Eco sem Origem"],
            2: ["Eco sem Origem", "Eco sem Origem"],
            3: ["Guardião do Retorno"],
            4: ["Eco sem Origem"],
            5: ["O Que Chega Antes"],
        }[ordinal]
        assert sorted(fighter.name for fighter in enemies) == sorted(expected_names)
        if ordinal == 2:
            assert len(enemies) == 2
            assert fight.combat.configuration_snapshot["dungeon"]["initial_group_size"] == 1
        target = action_target_ids(fight.combat, "attack", actor_key="player")[0]
        current = await service.action(
            actor,
            run_id,
            fight.activity_id,
            fight.combat.version,
            "attack",
            target,
        )
        assert current is not None
        if ordinal == 3:
            assert current.kind == "brazier" and current.has_brazier is True
            current = await service.activate_brazier(actor, run_id, current.state_version)
            assert current is not None and current.kind in {"ready", "combat"}
    assert current.kind == "completed"
    return current, run_id








