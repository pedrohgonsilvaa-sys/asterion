"""Covil do Berço (História, Ato 2): a Matriarca das Raízes em duas fases. Sem banco."""

from dataclasses import replace
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

import pytest

from asterion.bot.boss_phase_texts import PHASE_TEXTS, SHORT_LOG_TEXTS
from asterion.domain.combat import (
    _resolve_phase_triggers,
    act,
    action_target_ids,
    active_player_key,
    pass_turn,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import VDE_MATRIARCH, PlayerCombatantSpec
from asterion.domain.story_lair import (
    BERCO_LAIR_ID,
    CAMARA_LAIR_ID,
    create_lair_combat,
)
from asterion.domain.vde_matriarch import CONNECTION_KEYS, LAIR_PHASE_II_ID
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal
PHASE_I = set(VDE_MATRIARCH.ai_priority)
PHASE_II = {"varredura_raizes", "abraco_berco", "estrangulamento_vale"}
EQUIPMENT = EquipmentConfigurationSnapshot(1, (), None, ())


def _lair(family_id=BERCO_LAIR_ID, size=1):
    party = None
    if size > 1:
        party = tuple(
            PlayerCombatantSpec(
                f"p{seat}", f"id-{seat}", f"p{seat}", "sentinela", "remanescente", 18,
                D(100), EQUIPMENT, (), active=True,
            )
            for seat in range(1, size + 1)
        )
    return create_lair_combat(
        uuid5(NAMESPACE_URL, f"berco:{family_id}:{size}"),
        family_id=family_id,
        environment="câmara",
        name="Sentinela",
        character_class="sentinela",
        race="remanescente",
        hp=D(100),
        level=18,
        equipment=EQUIPMENT,
        active_art_ids=(),
        run_seed="seed",
        initial_group_size=size,
        party=party,
    )


def _enter_phase_ii(state):
    boss = state.fighters["enemy"]
    boss.hp = boss.stats.hp * D("0.50")
    _resolve_phase_triggers(state)


def _immortal(state):
    for key, fighter in state.fighters.items():
        if key != "enemy" and key not in CONNECTION_KEYS:
            fighter.stats = replace(fighter.stats, hp=D(10**6))
            fighter.hp = D(10**6)


def _boss_actions(state, turns):
    """Os jogadores só passam a vez; devolve o que a Matriarca fez."""
    for _ in range(turns):
        state = pass_turn(state, active_player_key(state))
        assert not state.result
    return {
        event.action.removeprefix("prepare:")
        for event in state.events
        if event.actor_entity_id == "enemy"
    }


@pytest.mark.parametrize("size", (1, 4))
def test_phase_two_starts_at_half_life_and_opens_the_connections(size):
    state = _lair(size=size)
    actor = active_player_key(state)
    assert action_target_ids(state, "attack", actor_key=actor) == ("enemy",)
    boss = state.fighters["enemy"]
    boss.hp = boss.stats.hp * D("0.50") + 1
    _resolve_phase_triggers(state)
    assert state.phase_triggered_ids == set()

    _enter_phase_ii(state)

    assert state.phase_triggered_ids == {LAIR_PHASE_II_ID}
    assert set(action_target_ids(state, "attack", actor_key=actor)) == {"enemy", *CONNECTION_KEYS}
    for key in CONNECTION_KEYS:
        connection = state.fighters[key]
        assert connection.hp == connection.stats.hp == connection.stats.hp.to_integral_value() > 0
        assert not connection.takes_turn
        assert not connection.encounter_hidden


@pytest.mark.parametrize("size", (1, 4))
def test_each_phase_uses_only_its_attacks(size):
    state = _lair(size=size)
    _immortal(state)
    first = _boss_actions(state, 12 * size)
    assert first and first <= PHASE_I

    state = _lair(size=size)
    _immortal(state)
    _enter_phase_ii(state)
    second = _boss_actions(state, 16 * size)
    assert PHASE_II <= second
    assert second <= PHASE_I | PHASE_II | {"hold"}


@pytest.mark.parametrize("size", (1, 4))
def test_killing_the_boss_wins_with_the_connections_alive(size):
    state = _lair(size=size)
    _immortal(state)
    _enter_phase_ii(state)
    state.fighters["enemy"].hp = D(1)
    state.fighters["enemy"].stats = replace(state.fighters["enemy"].stats, evasion=D(0), block=D(0))
    actor = active_player_key(state)

    done = act(state, "attack", target_id="enemy", actor_key=actor)

    assert done.result == "victory"
    assert all(done.fighters[key].hp > 0 for key in CONNECTION_KEYS)


@pytest.mark.parametrize("size", (1, 4))
def test_phase_two_survives_the_codec(size):
    state = _lair(size=size)
    _immortal(state)
    _enter_phase_ii(state)
    actor = active_player_key(state)
    state = act(state, "attack", target_id="connection_a", actor_key=actor)

    back = decode(
        encode(state), combat_id=state.id, ruleset=state.ruleset, version=state.version
    )

    for field in (
        "fighters", "damage_auras", "phase_triggers", "phase_triggered_ids", "phase_id",
        "enemy_actions", "ai_priorities", "ai_cycles", "order", "party_mode",
    ):
        assert getattr(back, field) == getattr(state, field), field


def test_solo_keeps_the_solo_turn_flow():
    assert _lair().party_mode is False


def test_act_one_lair_is_untouched():
    state = _lair(CAMARA_LAIR_ID)
    assert set(state.fighters) == {"player", "enemy"}
    assert state.damage_auras == ()
    assert state.phase_triggers == ()
    assert not PHASE_II & set(state.enemy_actions)


def test_phase_texts_cover_the_lair_turn():
    solo, group = PHASE_TEXTS[LAIR_PHASE_II_ID]
    assert solo == group
    assert solo.startswith("<i>") and solo.endswith("</i>")
    assert SHORT_LOG_TEXTS[LAIR_PHASE_II_ID] == "Três raízes passam a alimentar a Matriarca."
