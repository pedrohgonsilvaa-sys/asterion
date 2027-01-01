from decimal import Decimal
from uuid import UUID, uuid4

from asterion.domain.combat import DotState, act, allowed_actions
from asterion.domain.road import (
    CATEGORY,
    CREATURES,
    anti_repeat_weight,
    enemy_xp,
    materialize_equipment,
    road_enemy_stats,
    road_pool,
    rune_potency,
    select_creature,
    select_variant,
    weighted_recent_choice,
)


def test_road_pool_gates_and_weights_are_authoritative():
    assert [c.creature_id for c in road_pool(1)] == ["dog_cinereo", "corvo_fuligem"]
    assert [c.creature_id for c in road_pool(2)] == [
        "dog_cinereo",
        "corvo_fuligem",
        "peregrino_calcinado",
    ]
    assert [c.creature_id for c in road_pool(3)] == [c.creature_id for c in CREATURES]
    assert sum(c.weight for c in road_pool(1)) == 67


def test_road_enemy_regression_vectors():
    dog, crow, pilgrim, alpha = CREATURES
    assert road_enemy_stats(dog, 1).values() == tuple(Decimal(v) for v in (360, 145, 41, 57))
    assert road_enemy_stats(crow, 1).values() == tuple(Decimal(v) for v in (360, 145, 41, 57))
    assert road_enemy_stats(pilgrim, 2).values() == tuple(Decimal(v) for v in (420, 138, 48, 50))
    assert road_enemy_stats(alpha, 3).values() == tuple(Decimal(v) for v in (594, 136, 52, 68))


def test_enemy_xp_and_variant_are_deterministic():
    assert enemy_xp(1, "common") == 6
    assert enemy_xp(5, "common") == 7
    dog = CREATURES[0]
    first = select_creature("stable-seed", 1)
    assert first == select_creature("stable-seed", 1)
    assert select_variant("stable-seed", dog) == select_variant("stable-seed", dog)
    assert CATEGORY["common"].hp == Decimal("1.00")
    assert enemy_xp(1, "common", player_level=5) < enemy_xp(1, "common", player_level=1)


def test_variant_subdraws_and_materialization_are_deterministic():
    dog = CREATURES[0]
    assert select_variant("stable-seed", dog) == select_variant("stable-seed", dog)
    item = materialize_equipment("equipment-seed", "Raro", 2)
    assert item["item_level"] == 2
    assert item["enhancement"] == 0
    assert item["rune"] is None
    assert len(item["secondaries"]) == 1
    assert rune_potency("Brasa", "Rara") == "2.20%"
    assert weighted_recent_choice("seed", (("a", 50), ("b", 50)), ("a",)) == "b"


def test_anti_repeat_weights_keep_exact_hundredths_without_intermediate_rounding():
    assert anti_repeat_weight(33, "recent", ("other", "recent")) == 1155
    assert anti_repeat_weight(25, "recent", ("other", "recent")) == 875
    assert anti_repeat_weight(33, "normal", ("other",)) == 3300
    assert anti_repeat_weight(25, "previous", ("previous", "recent")) == 0


def test_equipment_secondary_scales_and_rounds_by_attribute_family():
    seen_flat = False
    seen_percent = False
    for level in range(1, 6):
        item = materialize_equipment(f"scale-{level}", "Lendário", level)
        for secondary in item["secondaries"]:
            value = Decimal(secondary["value"])
            if secondary["attribute"] in {"PER", "CRIT", "Esquiva", "Bloqueio"}:
                seen_percent = True
                assert value >= Decimal("0.25")
                assert (value * 4) == (value * 4).to_integral_value()
            else:
                seen_flat = True
                assert value == value.to_integral_value()
    assert seen_flat and seen_percent


def test_equipment_regression_vector_level_one_keeps_final_numeric_values():
    item = materialize_equipment("scale-1", "Lendário", 1)
    assert item["slot"] == "Secundária"
    assert item["core"] == {"ATQ": 9, "DEF": 8}
    assert item["secondaries"] == [
        {"attribute": "CRIT", "value": "0.50"},
        {"attribute": "PER", "value": "0.50"},
        {"attribute": "Bloqueio", "value": "0.75"},
    ]


def test_anti_repeat_removes_a_category_with_its_only_eligible_result():
    from asterion.domain.road import select_exploration_result

    for seed in ("anti-repeat-a", "anti-repeat-b", "anti-repeat-c"):
        assert select_exploration_result(seed, 1, recent=("marco_viajantes",)) != "marco_viajantes"


def test_road_combat_has_normal_actions_and_no_tutorial():
    from asterion.domain.road import create_road_combat

    state = create_road_combat(
        uuid4(), "Heroa", "sentinela", "remanescente", Decimal(702), CREATURES[0], 1, None
    )
    assert state.tutorial is None
    assert {"attack", "defend", "art"}.issubset(set(allowed_actions(state)))


def prepared_alpha():
    from asterion.domain.road import create_road_combat

    state = create_road_combat(
        UUID(int=7), "Heroa", "sentinela", "remanescente", Decimal(702), CREATURES[3], 3, None
    )
    state.fighters["enemy"].cooldowns["rend"] = 99
    state.fighters["enemy"].hp = Decimal("10000")
    state = act(state, "attack")
    assert state.prepared_action == "leap"
    return state


def assert_prepared_action_cleared(state):
    assert state.prepared_action is None
    assert state.prepared_source is None
    assert state.prepared_target is None
    assert not state.resolving_prepared
    assert not state.response_window_seen


def test_prepared_action_commits_cooldown_once_and_expires_by_enemy_opportunity():
    state = prepared_alpha()
    enemy = state.fighters["enemy"]
    # Desbravar abre com o jogador: a criatura prepara na 1ª oportunidade dela. Regra
    # v1.92: um ataque por rodada, então cada ação do jogador traz uma oportunidade nova
    # da criatura.
    preparation_opportunity = enemy.opportunity
    committed_cooldown = enemy.cooldowns["leap"]

    assert committed_cooldown == preparation_opportunity + 4

    state = act(state, "defend")
    enemy = state.fighters["enemy"]
    assert enemy.opportunity == preparation_opportunity + 1
    assert enemy.cooldowns["leap"] == committed_cooldown
    assert [event.action for event in state.events].count("leap") == 1

    for opportunity in range(enemy.opportunity + 1, committed_cooldown):
        state = act(state, "attack")
        assert state.fighters["enemy"].opportunity == opportunity
        assert state.events[-1].action == "bite"

    state = act(state, "attack")
    assert state.fighters["enemy"].opportunity == committed_cooldown
    assert state.prepared_action == "leap"
    assert [event.action for event in state.events].count("prepare:leap") == 2


def test_prepared_action_snapshot_reconnect_preserves_committed_cooldown():
    from asterion.infrastructure.db.combat_codec import decode, encode

    state = prepared_alpha()
    committed_cooldown = state.fighters["enemy"].cooldowns["leap"]
    restored = decode(encode(state), state.id, state.ruleset, state.version)

    assert restored == state
    resolved = act(restored, "defend")
    assert resolved.fighters["enemy"].cooldowns["leap"] == committed_cooldown
    assert [event.action for event in resolved.events].count("leap") == 1


def test_prepared_action_clears_telegraph_when_source_is_defeated_before_resolution():
    state = prepared_alpha()
    committed_cooldown = state.fighters["enemy"].cooldowns["leap"]
    state.fighters["enemy"].hp = Decimal(1)

    result = act(state, "attack")

    assert result.result == "victory"
    assert_prepared_action_cleared(result)
    assert result.fighters["enemy"].cooldowns["leap"] == committed_cooldown
    assert [event.action for event in result.events].count("leap") == 0


def test_prepared_action_clears_telegraph_when_target_is_defeated_before_resolution():
    state = prepared_alpha()
    committed_cooldown = state.fighters["enemy"].cooldowns["leap"]
    state.fighters["player"].hp = Decimal(1)
    state.dot_states["player"] = [
        DotState(
            "burn",
            1,
            1,
            Decimal("10000"),
            "enemy",
            [Decimal("10000")],
        )
    ]

    result = act(state, "attack")

    assert result.result == "defeat"
    assert_prepared_action_cleared(result)
    assert result.fighters["enemy"].cooldowns["leap"] == committed_cooldown
    assert [event.action for event in result.events].count("leap") == 0


def test_prepared_action_clears_resolving_state_when_resolution_ends_combat():
    state = prepared_alpha()
    committed_cooldown = state.fighters["enemy"].cooldowns["leap"]
    state.fighters["player"].hp = Decimal(1)
    state.dot_states["player"] = []

    result = act(state, "defend")

    assert result.result == "defeat"
    assert_prepared_action_cleared(result)
    assert result.fighters["enemy"].cooldowns["leap"] == committed_cooldown
    assert [event.action for event in result.events].count("leap") == 1


def test_all_class_race_pairs_have_a_legal_victory_path():
    from uuid import UUID

    from asterion.domain.combat_math import resolve_combat_stats
    from asterion.domain.equipment_stats import EquipmentStatContribution
    from asterion.domain.road import create_road_combat, equipment_core

    # Baseline v2.0: o personagem novo luta com o kit inicial (arma + 4 peças Comum).
    totals = {"HP": 0, "ATQ": 0, "DEF": 0, "AGI": 0}
    for slot in ("Principal", "Cabeça", "Torso", "Mãos", "Pés"):
        for attribute, value in equipment_core(slot, 1).items():
            totals[attribute] += value
    kit = EquipmentStatContribution(
        *(Decimal(totals[name]) for name in ("HP", "ATQ", "DEF", "AGI"))
    )
    races = ("remanescente", "velado", "cinereo", "hemario", "alvorano")
    classes = ("sentinela", "errante", "vigia", "tecelao", "oraculo", "luminar")
    for character_class in classes:
        for race in races:
            stats = resolve_combat_stats(character_class, 1, race, kit)
            results = []
            for seed in range(1, 6):
                state = create_road_combat(
                    UUID(int=seed), "Heroa", character_class, race, stats.hp,
                    CREATURES[0], 1, None,
                )
                state.fighters["player"].stats = stats
                for _ in range(80):
                    if state.result:
                        break
                    actions = allowed_actions(state)
                    assert actions
                    state = act(state, "art" if "art" in actions else "attack")
                results.append(state.result)
            assert "victory" in results, (character_class, race)
