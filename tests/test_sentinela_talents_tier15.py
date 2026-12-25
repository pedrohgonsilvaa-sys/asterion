from dataclasses import replace
from decimal import ROUND_CEILING, Decimal
from uuid import UUID

import pytest

from asterion.domain.combat import Action, Combat, Fighter, act, game_ceil, start_combat
from asterion.domain.combat_math import (
    CURRENT_COMBAT_RULESET,
    CombatStats,
    _resolve_combat_stats_with_static_talent_modifiers,
    class_stats,
    resolve_combat_stats,
)
from asterion.domain.equipment_stats import EquipmentStatContribution
from asterion.domain.paths import PATH_DEFINITIONS
from asterion.domain.talents import (
    IMPLEMENTED_TALENT_LEVELS,
    TALENT_DEFINITIONS,
    TalentSelectionError,
    _static_talent_modifier_totals,
    validate_active_talent_ids,
    validate_talent_choices,
)
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal
ZERO = D(0)
COMBAT_ID = UUID("01234567-89ab-cdef-0123-456789abcdef")
PONTA = "talent.sentinela.ponta_revidada"
PLACAS = "talent.sentinela.placas_internas"
GUARDA = "talent.sentinela.guarda_preparada"


def _battle(
    *,
    talents: tuple[str, ...] = (),
    evasion: Decimal = ZERO,
    retaliation: bool = False,
    pvp: bool = False,
    enemy_hit_count: int = 1,
) -> Combat:
    player = Fighter(
        "player.entity",
        "Sentinela",
        34,
        CombatStats(D(1000), D(120), D(80), D(100), per=D(0), crit=D(0)),
        D(1000),
        race="remanescente",
        character_class="sentinela",
        talent_ids=talents,
        retaliation_charges=int(retaliation),
        retaliation_remaining=int(retaliation),
        retaliation_activation_id="test:retaliation" if retaliation else "",
        retaliation_source_type="defender" if retaliation else "",
        retaliation_source_event_id="test:defender" if retaliation else "",
        retaliation_source_actor_id="enemy.entity" if retaliation else "",
    )
    enemy = Fighter(
        "enemy.entity",
        "Eco",
        34,
        CombatStats(D(5000), D(100), D(100), D(10), per=D(0), crit=D(0), evasion=evasion),
        D(5000),
        side="enemy",
    )
    return start_combat(
        Combat(
            id=COMBAT_ID,
            ruleset=CURRENT_COMBAT_RULESET,
            fighters={"player": player, "enemy": enemy},
            player_actions={
                "attack": Action("attack", "Ataque Básico", D(1)),
                "test_art": Action(
                    "class_art.sentinela.talent_test",
                    "Arte de teste",
                    D(1),
                ),
                "wall_a": Action(
                    "wall_a",
                    "Barreira A",
                    D(0),
                    target_mode="ally",
                    target_barrier_coefficient=D("0.50"),
                    target_barrier_duration=2,
                ),
                "wall_b": Action(
                    "wall_b",
                    "Barreira B",
                    D(0),
                    target_mode="ally",
                    target_barrier_coefficient=D("0.50"),
                    target_barrier_duration=3,
                ),
            },
            enemy_actions={
                "smash": Action(
                    "smash", "Golpe", D("1.00"), hit_count=enemy_hit_count
                ),
                "hold": Action("hold", "Aguardar", D(0), target_mode="self"),
            },
            ai_cycle=("smash",),
            pvp_mode=pvp,
        )
    )


def _player_event(state: Combat, action_id: str):
    return next(
        event
        for event in reversed(state.events)
        if event.actor_entity_id == state.fighters["player"].id
        and event.action == action_id
    )


def _prime_guard(state: Combat) -> Combat:
    guarded = act(state, "defend")
    incoming = next(
        event
        for event in guarded.events
        if event.actor_entity_id == guarded.fighters["enemy"].id
        and event.action == "smash"
    )
    assert incoming.defender_prevented_damage > 0
    return guarded


def _guard_layers(state: Combat):
    return [
        layer
        for layer in state.fighters["player"].barrier_layers
        if layer.identity == ("player.entity", GUARDA)
    ]


@pytest.mark.parametrize(
    ("action_id", "event_action", "retaliation", "expected_penetration"),
    [
        ("attack", "attack", True, D(8)),
        ("attack", "attack", False, D(0)),
        ("test_art", "test_art", True, D(8)),
    ],
)
def test_ponta_revidada_adds_eight_percentage_points_only_to_committed_retaliation_action(
    action_id, event_action, retaliation, expected_penetration
):
    state = _battle(talents=(PONTA,), retaliation=retaliation)
    resolved = act(state, action_id, target_id="enemy")
    event = _player_event(resolved, event_action)
    if retaliation:
        from asterion.domain.combat_math import direct_damage

        expected = direct_damage(
            D(120), D("1.30"), D(100), 34, penetration=expected_penetration
        )
    else:
        from asterion.domain.combat_math import direct_damage

        expected = direct_damage(D(120), D(1), D(100), 34)
    assert event.calculated_damage == expected


def test_ponta_revidada_does_not_become_a_persistent_stat_or_apply_to_defender():
    state = _battle(talents=(PONTA,), retaliation=True)
    defended = act(state, "defend")
    assert defended.fighters["player"].retaliation_charges == 1
    assert defended.fighters["player"].stats.per == D(0)
    attacked = act(defended, "attack", target_id="enemy")
    assert attacked.fighters["player"].retaliation_charges == 0
    assert attacked.fighters["player"].stats.per == D(0)


def test_ponta_revidada_uses_snapshot_and_consumes_on_dodge_or_full_barrier():
    dodged = _battle(talents=(PONTA,), retaliation=True, evasion=D(100))
    dodged = act(dodged, "attack", target_id="enemy")
    assert _player_event(dodged, "attack").dodged
    assert dodged.fighters["player"].retaliation_charges == 0

    barriered = _battle(talents=(PONTA,), retaliation=True)
    enemy = barriered.fighters["enemy"]
    enemy.barrier = D(10000)
    enemy.barrier_remaining = 2
    enemy.barrier_source = "test:barrier"
    barriered = act(barriered, "attack", target_id="enemy")
    event = _player_event(barriered, "attack")
    assert event.barrier_absorbed >= event.calculated_damage
    assert barriered.fighters["player"].retaliation_charges == 0


def test_placas_internas_is_defined_and_authoritatively_available_at_level_15():
    definition = TALENT_DEFINITIONS[PLACAS]
    assert definition.level == 15
    assert definition.defense_percent == D("0.05")
    assert IMPLEMENTED_TALENT_LEVELS == frozenset({5, 15, 25, 35, 45, 55})
    assert validate_active_talent_ids("sentinela", 15, (PLACAS,)) == (PLACAS,)
    assert validate_talent_choices("sentinela", 15, ((1, PLACAS),)) == ((1, PLACAS),)
    with pytest.raises(TalentSelectionError):
        validate_active_talent_ids("sentinela", 14, (PLACAS,))


def test_placas_internas_composes_with_path_equipment_and_single_final_rounding():
    equipment = EquipmentStatContribution(
        defense=D("13.25"),
        rune_percent=(D(0), D(0), D("0.035"), D(0), D(0), D(0), D(0), D(0)),
        rune_points=(D(0), D(0), D("0.4"), D(0), D(0), D(0), D(0), D(0)),
        enchantment_percent=(D(0), D(0), D("0.025"), D(0), D(0), D(0), D(0), D(0)),
        enchantment_points=(D(0), D(0), D("0.3"), D(0), D(0), D(0), D(0), D(0)),
    )
    definition = TALENT_DEFINITIONS[PLACAS]
    modifiers = _static_talent_modifier_totals([definition])
    baseline_modifiers = (D(0), D(0), D(0), D(0))
    baseline = _resolve_combat_stats_with_static_talent_modifiers(
        "sentinela", 34, "remanescente", equipment, "bastiao", baseline_modifiers
    )
    actual = _resolve_combat_stats_with_static_talent_modifiers(
        "sentinela", 34, "remanescente", equipment, "bastiao", modifiers
    )

    base_defense = class_stats("sentinela", 34).defense
    path = PATH_DEFINITIONS["bastiao"]
    raw = (
        (base_defense * (D(1) + path.defense) * D("1.05") + equipment.defense)
        * (D(1) + equipment.rune_percent[2])
        + equipment.rune_points[2]
    )
    raw = (raw * (D(1) + equipment.enchantment_percent[2])
           + equipment.enchantment_points[2]) * D("1.01")
    expected = raw.quantize(D(1), rounding=ROUND_CEILING)

    assert actual.defense == expected
    # Baseline v2.0: +2% de DEF pode não mudar o inteiro depois do ceil.
    assert actual.defense >= baseline.defense
    assert (actual.hp, actual.attack, actual.agility) == (
        baseline.hp,
        baseline.attack,
        baseline.agility,
    )
    public = resolve_combat_stats(
        "sentinela", 34, "remanescente", equipment, "bastiao", (PLACAS,)
    )
    assert public == actual


def test_placas_internas_static_result_survives_combat_snapshot_roundtrip():
    definition = TALENT_DEFINITIONS[PLACAS]
    stats = _resolve_combat_stats_with_static_talent_modifiers(
        "sentinela",
        34,
        "remanescente",
        None,
        None,
        _static_talent_modifier_totals([definition]),
    )
    state = _battle()
    state.fighters["player"].stats = stats
    restored = decode(encode(state), state.id, state.ruleset, state.version)
    assert restored.fighters["player"].stats == stats


def test_guarda_preparada_turns_a_defended_hit_into_a_four_percent_barrier():
    guarded = _prime_guard(_battle(talents=(GUARDA,)))
    player = guarded.fighters["player"]
    layers = _guard_layers(guarded)
    assert len(layers) == 1
    assert layers[0].remaining == 2
    assert player.barrier == game_ceil(player.stats.hp * D("0.04"))
    assert any(
        "sentinela.guarda_preparada" in event.path_triggers
        for event in guarded.mechanic_events
    )
    assert _guard_layers(_prime_guard(_battle())) == []


def test_guarda_preparada_needs_real_reduction_and_keeps_one_layer():
    dodged = _battle(talents=(GUARDA,))
    dodged.fighters["player"].stats = replace(
        dodged.fighters["player"].stats, evasion=D(100)
    )
    assert _guard_layers(act(dodged, "defend")) == []

    many_hits = _prime_guard(_battle(talents=(GUARDA,), enemy_hit_count=3))
    assert len(_guard_layers(many_hits)) == 1
    assert len(_guard_layers(_prime_guard(many_hits))) == 1


def test_guarda_preparada_barrier_expires_and_survives_the_codec():
    state = _prime_guard(_battle(talents=(GUARDA,)))
    restored = decode(encode(state), state.id, state.ruleset, state.version)
    assert _guard_layers(restored) == _guard_layers(state)
    restored.ai_cycle = ("hold",)
    for _ in range(2):
        restored = act(restored, "attack", target_id="enemy")
    assert _guard_layers(restored) == []


def test_tier_15_25_and_35_choices_are_valid_at_their_levels():
    assert IMPLEMENTED_TALENT_LEVELS == frozenset({5, 15, 25, 35, 45, 55})
    for slot, talent_id in enumerate((PONTA, PLACAS, GUARDA), 1):
        assert validate_active_talent_ids("sentinela", 15, (talent_id,)) == (talent_id,)
        assert validate_talent_choices("sentinela", 15, ((slot, talent_id),)) == (
            (slot, talent_id),
        )

    valid_nv5 = "talent.sentinela.aco_desperto"
    assert validate_active_talent_ids("sentinela", 15, (valid_nv5,)) == (valid_nv5,)
    tier35 = next(
        definition.talent_id
        for definition in TALENT_DEFINITIONS.values()
        if definition.character_class == "sentinela" and definition.level == 35
    )
    tier25 = next(
        definition.talent_id
        for definition in TALENT_DEFINITIONS.values()
        if definition.character_class == "sentinela" and definition.level == 25
    )
    assert validate_active_talent_ids("sentinela", 25, (tier25,)) == (tier25,)
    assert validate_active_talent_ids("sentinela", 35, (tier35,)) == (tier35,)
    assert validate_active_talent_ids("sentinela", 60, (tier35,)) == (tier35,)
