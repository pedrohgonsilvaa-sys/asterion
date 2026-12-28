from decimal import Decimal
from math import ceil
from uuid import uuid4

import pytest

from asterion.application.dungeons import (
    DUNGEON_FAMILIES,
)
from asterion.application.knowledge_catalog import (
    CODEX_BY_ID,
    CREATURE_PRESENTATION,
    LOCATION_LABELS,
)
from asterion.domain.balance import HARD_DUNGEON_SOLO, dungeon_scale, tuned_boss
from asterion.domain.combat import (
    _damage_aura_reduction,
    _enemy_action,
    _fighter_stat,
    _perform,
    _resolve_phase_triggers,
    action_target_ids,
)
from asterion.domain.combat_math import StatMultipliers
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.nareth_bosses import configure_nareth_campaign_boss
from asterion.domain.nareth_dungeons import (
    NARETH_GALLERIES_FAMILY_ID,
    NARETH_GALLERIES_PHASE_II,
    NARETH_GALLERIES_PHASE_III,
    NARETH_GALLERIES_RETURN_RESOLVED,
    NARETH_OBSERVATORY_FAMILY_ID,
    NARETH_OBSERVATORY_PHASE_II,
    NARETH_OBSERVATORY_PHASE_III,
    create_nareth_dungeon_combat,
    nareth_dungeon_encounter_specs,
)
from asterion.domain.road import (
    CREATURE_CATALOG,
    NARETH_ARCONTE_INVERTIDO,
    NARETH_DUNGEON_BESTIARY_CREATURES,
    RULESET,
    CreatureCombatantSpec,
    create_creature_party_combat,
    creature_for,
    road_enemy_stats,
)
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal


def _combat(creature):
    return create_creature_party_combat(
        uuid4(),
        "Iona",
        "sentinela",
        "remanescente",
        D(3000),
        (CreatureCombatantSpec(creature, creature.unlock_level, "enemy"),),
        player_level=creature.unlock_level,
        ruleset_version=RULESET,
    )


def _dungeon_combat(family_id, ordinal, *, group_size=1):
    return create_nareth_dungeon_combat(
        uuid4(),
        family_id=family_id,
        name="Iona",
        character_class="sentinela",
        race="remanescente",
        hp=D(5000),
        level=30,
        reference_level=26 if family_id == NARETH_GALLERIES_FAMILY_ID else 29,
        equipment=EquipmentConfigurationSnapshot(0),
        active_art_ids=(),
        ordinal=ordinal,
        run_seed=f"nareth-{family_id}-{ordinal}-{group_size}",
        initial_group_size=group_size,
    )


def test_nareth_barrier_durations_are_explicitly_two_turns_without_global_default():
    expected = {
        "escaravelho_canal": ("carapaca_baixa", D("0.70"), D(0), 4, None),
        "casco_invertido": ("placas_contrarias", D("0.85"), D(0), 3, None),
        "vigia_meridiano": ("egide_meridiano", D("0.90"), D(0), 3, None),
        "custodio_invertido": ("couraça_referencia", D("0.50"), D(0), 3, None),
        "escavador_eixo": ("travar_trilho", D("0.85"), D(0), 3, None),
        "o_que_retorna": ("casco_ciclo", D(0), D("0.08"), 4, 2),
        "custodio_meridiano": ("travar_referencia", D("0.90"), D(0), 3, None),
        "guardiao_referencia": ("ancora_local", D(0), D("0.08"), 4, 2),
    }
    by_id = {creature.creature_id: creature for creature in CREATURE_CATALOG}
    by_id.update(
        {
            creature.creature_id: creature
            for creature in NARETH_DUNGEON_BESTIARY_CREATURES
        }
    )

    for creature_id, (
        action_id,
        coefficient,
        hp_fraction,
        cooldown,
        max_uses,
    ) in expected.items():
        action = _combat(by_id[creature_id]).enemy_actions[action_id]
        assert action.self_barrier_duration == 2
        assert action.self_barrier_coefficient == coefficient
        assert action.self_barrier_hp_fraction == hp_fraction
        assert action.cooldown == cooldown
        assert action.max_uses_per_combat == max_uses

    archon = configure_nareth_campaign_boss(
        _combat(NARETH_ARCONTE_INVERTIDO), "arconte_invertido", shared=False
    )
    protocol = archon.enemy_actions["protocolo_continuidade"]
    assert protocol.self_barrier_duration == 2
    assert protocol.self_barrier_hp_fraction == D("0.08")
    assert protocol.cooldown == 5
    assert protocol.max_uses_per_combat == 2
    assert protocol.skip_if_barrier_active is True
    assert protocol.phase_ids == ("II",)


@pytest.mark.parametrize(
    ("family_id", "expected"),
    (
        (
            NARETH_GALLERIES_FAMILY_ID,
            (
                ("escaravelho_canal",),
                ("errante_valas", "escaravelho_canal"),
                ("escavador_eixo",),
                (
                    "casco_invertido",
                    "nareth_service_beacon_mechanic",
                    "nareth_service_beacon_mechanic",
                    "nareth_service_beacon_mechanic",
                ),
                (
                    "o_que_retorna",
                    "nareth_return_marker_mechanic",
                    "nareth_return_marker_mechanic",
                ),
            ),
        ),
        (
            NARETH_OBSERVATORY_FAMILY_ID,
            (
                ("vigia_meridiano",),
                ("vigia_meridiano", "casco_invertido"),
                ("custodio_meridiano",),
                (
                    "preceptor_eixo",
                    "nareth_calibration_beacon_mechanic",
                    "nareth_calibration_beacon_mechanic",
                    "nareth_calibration_beacon_mechanic",
                    "nareth_calibration_beacon_mechanic",
                ),
                (
                    "guardiao_referencia",
                    "nareth_calibration_axis_mechanic",
                    "nareth_calibration_axis_mechanic",
                    "nareth_calibration_axis_mechanic",
                ),
            ),
        ),
    ),
)
def test_nareth_dungeon_rosters_are_exact_and_mechanical_entities_are_not_cataloged(
    family_id, expected
):
    for ordinal, expected_ids in enumerate(expected, start=1):
        specs = nareth_dungeon_encounter_specs(family_id, ordinal, 1, 29)
        assert tuple(spec.creature.creature_id for spec in specs) == expected_ids
        assert all(spec.variant is None for spec in specs)

    catalog_ids = {creature.creature_id for creature in CREATURE_CATALOG}
    assert {
        "nareth_service_beacon_mechanic",
        "nareth_return_marker_mechanic",
        "nareth_calibration_beacon_mechanic",
        "nareth_calibration_axis_mechanic",
    }.isdisjoint(catalog_ids)
    assert creature_for("o_que_retorna").name == "O Que Retorna"
    assert creature_for("guardiao_referencia").name == "Guardião da Referência"


def test_nareth_dungeon_barriers_and_recalibration_follow_published_values():
    excavator = _dungeon_combat(NARETH_GALLERIES_FAMILY_ID, 3)
    assert excavator.enemy_actions["travar_trilho"].self_barrier_coefficient == D("0.85")
    assert excavator.enemy_actions["travar_trilho"].self_barrier_duration == 2
    assert excavator.enemy_actions["travar_trilho"].cooldown == 3

    returning = _dungeon_combat(NARETH_GALLERIES_FAMILY_ID, 5)
    shell = returning.enemy_actions["e0_casco_ciclo"]
    assert shell.self_barrier_hp_fraction == D("0.08")
    assert shell.self_barrier_duration == 2
    assert shell.cooldown == 4
    assert shell.max_uses_per_combat == 2
    assert shell.skip_if_barrier_active is True

    custodian = _dungeon_combat(NARETH_OBSERVATORY_FAMILY_ID, 3)
    lock = custodian.enemy_actions["travar_referencia"]
    assert lock.self_barrier_coefficient == D("0.90")
    assert lock.self_barrier_duration == 2
    assert lock.cooldown == 3

    preceptor = _dungeon_combat(NARETH_OBSERVATORY_FAMILY_ID, 4)
    recalibrate = preceptor.enemy_actions["e0_recalibrar_baliza"]
    assert recalibrate.revive_fighter_keys == (
        "calibration_1",
        "calibration_2",
        "calibration_3",
        "calibration_4",
    )
    assert recalibrate.revive_hp_fraction == D("0.50")
    assert recalibrate.max_uses_per_combat == 1

    guardian = _dungeon_combat(NARETH_OBSERVATORY_FAMILY_ID, 5)
    anchor = guardian.enemy_actions["e0_ancora_local"]
    assert anchor.self_barrier_hp_fraction == D("0.08")
    assert anchor.self_barrier_duration == 2
    assert anchor.cooldown == 4
    assert anchor.max_uses_per_combat == 2
    assert anchor.phase_ids == ("I", "II")
    assert guardian.enemy_actions["e0_referencia_absoluta"].phase_ids == ("III",)


def test_nareth_preceptor_recalibrates_exactly_one_destroyed_beacon():
    combat = _dungeon_combat(NARETH_OBSERVATORY_FAMILY_ID, 4)
    beacons = tuple(combat.fighters[f"calibration_{index}"] for index in range(1, 5))
    beacons[0].hp = D(0)
    beacons[1].hp = D(0)

    action_id = _enemy_action(combat, "preceptor")
    assert action_id == "e0_recalibrar_baliza"
    assert _perform(combat, "preceptor", action_id)
    assert sum(beacon.hp > 0 for beacon in beacons) == 3
    assert sum(beacon.hp == ceil(beacon.stats.hp * D("0.50")) for beacon in beacons) == 1
    assert sum(beacon.hp == 0 for beacon in beacons) == 1
    assert combat.fighters["preceptor"].action_use_counts[action_id] == 1


def test_nareth_dungeon_bosses_use_global_dungeon_scaling_and_preserve_phase_entities():
    for family_id, ordinal, key in (
        (NARETH_GALLERIES_FAMILY_ID, 5, "enemy"),
        (NARETH_OBSERVATORY_FAMILY_ID, 5, "guardian"),
    ):
        for size in range(1, 5):
            state = _dungeon_combat(family_id, ordinal, group_size=size)
            hp_group = D(1) + D("0.78") * (size - 1)
            attack_group = D(1) + D("0.40") * (size - 1)
            creature = next(
                spec.creature
                for spec in nareth_dungeon_encounter_specs(family_id, ordinal, 1, 29)
                if spec.fighter_key == key
            )
            solo = _combat(creature).fighters["enemy"].stats
            # A escala de Masmorra (3 / 2,20) não muda na Baseline v2.0; todas as
            # escalas entram antes do ceil único.
            expected_hp_factor = (
                D(3)
                / D("2.20")
                * hp_group
            )
            expected_attack_factor = attack_group
            if size == 1 and family_id == NARETH_OBSERVATORY_FAMILY_ID:
                expected_hp_factor *= HARD_DUNGEON_SOLO[0]
                expected_attack_factor *= HARD_DUNGEON_SOLO[1]
            expected = road_enemy_stats(
                creature,
                creature.unlock_level,
                None,
                tuned_boss(
                    StatMultipliers(expected_hp_factor, expected_attack_factor, D(1), D(1)),
                    ("nareth.observatorio" if family_id == NARETH_OBSERVATORY_FAMILY_ID
                     else "nareth.galerias"),
                    size,
                ),
                dungeon_scale(size, boss=True, level=creature.unlock_level),
            )
            assert state.fighters[key].stats.hp == expected.hp
            assert state.fighters[key].stats.attack == expected.attack
            assert state.fighters[key].stats.defense == solo.defense
            assert state.fighters[key].stats.agility == solo.agility

    galleries = _dungeon_combat(NARETH_GALLERIES_FAMILY_ID, 5)
    galleries.fighters["enemy"].hp = galleries.fighters["enemy"].stats.hp * D("0.70")
    _resolve_phase_triggers(galleries)
    assert galleries.phase_id == "II"
    assert NARETH_GALLERIES_PHASE_II in galleries.phase_triggered_ids
    assert {key for key in ("marker_1", "marker_2") if galleries.fighters[key].hp > 0} == {
        "marker_1",
        "marker_2",
    }
    galleries.fighters["enemy"].hp = galleries.fighters["enemy"].stats.hp * D("0.35")
    hp_before = galleries.fighters["enemy"].hp
    _resolve_phase_triggers(galleries)
    assert galleries.phase_id == "III"
    assert NARETH_GALLERIES_PHASE_III in galleries.phase_triggered_ids
    assert galleries.fighters["enemy"].hp == min(
        galleries.fighters["enemy"].stats.hp,
        hp_before + galleries.fighters["enemy"].stats.hp * D("0.06"),
    )
    assert all(galleries.fighters[key].hp == 0 for key in ("marker_1", "marker_2"))
    hp_after = galleries.fighters["enemy"].hp
    _resolve_phase_triggers(galleries)
    assert galleries.fighters["enemy"].hp == hp_after
    assert sum(
        event.action == f"phase:{NARETH_GALLERIES_RETURN_RESOLVED}"
        for event in galleries.mechanic_events
    ) == 1

    observatory = _dungeon_combat(NARETH_OBSERVATORY_FAMILY_ID, 5)
    boss = observatory.fighters["guardian"]
    boss.hp = boss.stats.hp * D("0.70")
    _resolve_phase_triggers(observatory)
    assert observatory.phase_id == "II"
    assert NARETH_OBSERVATORY_PHASE_II in observatory.phase_triggered_ids
    axes = ("axis_1", "axis_2", "axis_3")
    assert all(observatory.fighters[key].hp > 0 for key in axes)
    assert len(observatory.damage_auras) == 1
    boss.hp = boss.stats.hp * D("0.35")
    _resolve_phase_triggers(observatory)
    assert observatory.phase_id == "III"
    assert NARETH_OBSERVATORY_PHASE_III in observatory.phase_triggered_ids
    assert all(observatory.fighters[key].hp > 0 for key in axes)


def test_nareth_dungeon_mechanics_are_targetable_and_aura_stacks_are_live():
    circuit = _dungeon_combat(NARETH_GALLERIES_FAMILY_ID, 4)
    targets = set(action_target_ids(circuit, "attack", actor_key="player"))
    beacons = tuple(circuit.fighters[f"beacon_{index}"] for index in range(1, 4))
    assert all(beacon.id in targets for beacon in beacons)
    casco_defense = circuit.fighters["casco"].stats.defense
    assert _fighter_stat(circuit, "casco", "defense") == casco_defense * D("1.15")
    beacons[0].hp = 0
    assert _fighter_stat(circuit, "casco", "defense") == casco_defense * D("1.10")

    recalibration = _dungeon_combat(NARETH_OBSERVATORY_FAMILY_ID, 4)
    targets = set(action_target_ids(recalibration, "attack", actor_key="player"))
    calibration_beacons = tuple(
        recalibration.fighters[f"calibration_{index}"] for index in range(1, 5)
    )
    assert all(beacon.id in targets for beacon in calibration_beacons)
    preceptor_defense = recalibration.fighters["preceptor"].stats.defense
    assert _fighter_stat(recalibration, "preceptor", "defense") == (
        preceptor_defense * D("1.20")
    )

    guardian = _dungeon_combat(NARETH_OBSERVATORY_FAMILY_ID, 5)
    axes = tuple(guardian.fighters[f"axis_{index}"] for index in range(1, 4))
    targets = set(action_target_ids(guardian, "attack", actor_key="player"))
    assert all(axis.id not in targets for axis in axes)
    boss = guardian.fighters["guardian"]
    boss.hp = boss.stats.hp * D("0.70")
    _resolve_phase_triggers(guardian)
    targets = set(action_target_ids(guardian, "attack", actor_key="player"))
    assert all(axis.id in targets for axis in axes)
    assert _damage_aura_reduction(guardian, "guardian") == D("0.12")
    axes[0].hp = 0
    assert _damage_aura_reduction(guardian, "guardian") == D("0.08")


def test_nareth_dungeon_phase_and_mechanical_state_survive_codec_round_trip():
    galleries = _dungeon_combat(NARETH_GALLERIES_FAMILY_ID, 5)
    galleries.fighters["enemy"].hp = galleries.fighters["enemy"].stats.hp * D("0.70")
    _resolve_phase_triggers(galleries)
    galleries.fighters["enemy"].hp = galleries.fighters["enemy"].stats.hp * D("0.35")
    _resolve_phase_triggers(galleries)
    restored = decode(encode(galleries), galleries.id, galleries.ruleset, galleries.version)
    assert restored.phase_id == "III"
    assert restored.phase_triggered_ids == galleries.phase_triggered_ids
    assert restored.mechanic_events == galleries.mechanic_events
    assert {key: restored.fighters[key].hp for key in ("marker_1", "marker_2")} == {
        key: galleries.fighters[key].hp for key in ("marker_1", "marker_2")
    }

    observatory = _dungeon_combat(NARETH_OBSERVATORY_FAMILY_ID, 5)
    observatory.fighters["guardian"].hp = (
        observatory.fighters["guardian"].stats.hp * D("0.70")
    )
    _resolve_phase_triggers(observatory)
    restored = decode(
        encode(observatory), observatory.id, observatory.ruleset, observatory.version
    )
    assert restored.phase_id == "II"
    assert restored.damage_auras == observatory.damage_auras
    assert {key: restored.fighters[key].hp for key in ("axis_1", "axis_2", "axis_3")} == {
        key: observatory.fighters[key].hp for key in ("axis_1", "axis_2", "axis_3")
    }


def test_old_phase_trigger_snapshots_decode_without_nareth_extension_fields():
    combat = _dungeon_combat(NARETH_GALLERIES_FAMILY_ID, 5)
    payload = encode(combat)
    for trigger in payload["phase_triggers"]:
        trigger.pop("resolution_id", None)
        trigger.pop("heal_source_per_active_fighter_fraction", None)
        trigger.pop("consume_active_fighter_keys", None)

    restored = decode(payload, combat.id, combat.ruleset, combat.version)
    assert all(trigger.resolution_id is None for trigger in restored.phase_triggers)
    assert all(
        trigger.heal_source_per_active_fighter_fraction == 0
        and trigger.consume_active_fighter_keys == ()
        for trigger in restored.phase_triggers
    )


def test_nareth_dungeon_families_recipes_codex_and_bestiary_habitats_are_registered():
    expected = {
        NARETH_GALLERIES_FAMILY_ID: (
            "Galerias do Meridiano",
            "Nv.24–27",
            "Canais Secos",
            26,
            "recipe.nareth.galerias.relicario_circuito_retornado",
        ),
        NARETH_OBSERVATORY_FAMILY_ID: (
            "Observatório Afundado",
            "Nv.28–30",
            "Observatório do Eixo",
            29,
            "recipe.nareth.observatorio.guarda_referencia",
        ),
    }
    for family_id, values in expected.items():
        family = DUNGEON_FAMILIES[family_id]
        assert (
            family.name,
            family.range_label,
            family.entry_location,
            family.reference_level,
            family.recipe_unlock,
        ) == values

    for entry_id in (
        "codex.location.galerias_do_meridiano",
        "codex.history.juncao_circular",
        "codex.history.circuitos_de_servico",
        "codex.history.o_que_retorna",
        "codex.history.marcos_de_retorno",
        "codex.location.observatorio_afundado",
        "codex.history.sala_de_recalibracao",
        "codex.history.eixos_de_calibracao",
        "codex.history.guardiao_referencia",
        "codex.history.referencias_afundadas",
    ):
        assert entry_id in CODEX_BY_ID

    creature_ids = {
        creature.creature_id for creature in NARETH_DUNGEON_BESTIARY_CREATURES
    }
    assert creature_ids <= CREATURE_PRESENTATION.keys()
    for creature_id in creature_ids:
        assert all(
            location in LOCATION_LABELS
            for location in CREATURE_PRESENTATION[creature_id].habitats
        )






