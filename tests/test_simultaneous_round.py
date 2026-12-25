"""Simultaneous round of the Batalha de Guildas: pure rules."""

from __future__ import annotations

from decimal import Decimal as D
from uuid import UUID

from asterion.domain.balance import GUILD_FALLEN_DAMAGE
from asterion.domain.combat import active_player_key, allowed_actions
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import PlayerCombatantSpec, create_player_versus_player_combat
from asterion.domain.simultaneous_round import (
    open_first_round,
    resolve_round,
    seat,
    standing,
    valid_choice,
)
from asterion.infrastructure.db.combat_codec import decode, encode


def _spec(key: str, character_class: str = "sentinela") -> PlayerCombatantSpec:
    return PlayerCombatantSpec(
        fighter_key=key,
        character_id=f"char-{key}",
        name=key.upper(),
        character_class=character_class,
        race="remanescente",
        level=30,
        hp=D(5000),
        equipment_configuration=EquipmentConfigurationSnapshot(0),
        active_art_ids=(),
    )


def _combat(size: int = 2):
    return open_first_round(
        create_player_versus_player_combat(
            UUID(int=7),
            tuple(_spec(f"a{i}") for i in range(1, size + 1)),
            tuple(_spec(f"b{i}", "vigia") for i in range(1, size + 1)),
            flavor="",
            full_hp=True,
        )
    )


def _attack_all(state, **overrides):
    choices = {
        key: ("attack", "b1" if key.startswith("a") else "a1") for key in standing(state)
    }
    choices.update(overrides)
    return {key: choice for key, choice in choices.items() if choice is not None}


def test_everybody_may_choose_in_the_same_round():
    state = _combat(3)
    assert set(standing(state)) == {"a1", "a2", "a3", "b1", "b2", "b3"}
    assert {fighter.opportunity for fighter in state.fighters.values()} == {1}
    for key in standing(state):
        seated = seat(state, key)
        assert active_player_key(seated) == key
        assert "attack" in allowed_actions(seated, key)
        assert valid_choice(state, key, ("attack", "b1" if key[0] == "a" else "a1"))
    assert not valid_choice(state, "a1", ("attack", "a2"))
    # Testing choices never changes the round.
    assert state.version == 0 and not state.events


def test_one_round_resolves_one_action_of_each_fighter():
    state = _combat(3)
    after = resolve_round(state, _attack_all(state))
    actions = [event for event in after.events if not event.internal]
    assert sorted(event.actor for event in actions) == ["a1", "a2", "a3", "b1", "b2", "b3"]
    assert {event.round for event in actions} == {1}
    assert (after.round, after.version) == (2, 1)
    assert {fighter.opportunity for fighter in after.fighters.values()} == {2}
    # The original round is untouched and the result does not depend on who chose first.
    assert state.version == 0 and not state.events
    again = resolve_round(state, dict(reversed(_attack_all(state).items())))
    assert encode(again) == encode(after)


def test_a_fighter_who_falls_still_delivers_the_chosen_action_without_a_draw():
    state = _combat(1)
    slow = min(state.fighters, key=lambda key: state.fighters[key].stat("agility"))
    fast = next(key for key in state.fighters if key != slow)
    state.fighters[slow].hp, state.fighters[fast].hp = D(2), D(1)
    # Whoever is slower would never act in a turn-by-turn fight: here both blows land.
    for seed in range(30):
        state.rng_cursor = seed
        after = resolve_round(state, _attack_all(state))
        blows = [event for event in after.events if event.action == "attack"]
        assert {event.actor for event in blows} == {"a1", "b1"}
        if not any(event.dodged for event in blows):
            break
    else:
        raise AssertionError("every blow was dodged")
    # Both would fall: whoever began the round with more HP stays up, even if slower.
    assert after.fighters[fast].hp == 0 and after.fighters[slow].hp == D(1)
    assert after.result and after.order == () and standing(after) == ()


def test_defend_protects_even_against_a_faster_rival():
    state = _combat(1)
    slow = min(state.fighters, key=lambda key: state.fighters[key].stat("agility"))
    fast = next(key for key in state.fighters if key != slow)
    choices = {slow: ("defend", None), fast: ("attack", slow)}
    open_hit = resolve_round(state, {fast: ("attack", slow)})
    guarded = resolve_round(state, choices)
    loss = {
        name: result.fighters[slow].stats.hp - result.fighters[slow].hp
        for name, result in (("open", open_hit), ("guarded", guarded))
    }
    assert 0 < loss["guarded"] < loss["open"]
    assert "defend" not in allowed_actions(seat(guarded, slow), slow)


def test_missing_choice_loses_the_action_and_absent_fighter_leaves():
    state = _combat(2)
    after = resolve_round(state, _attack_all(state, a2=None))
    assert [e.actor for e in after.events if e.action == "hold"] == ["a2"]
    after = resolve_round(state, _attack_all(state, a2=None), withdrawn=["a2"])
    assert after.fighters["a2"].hp == 0 and not after.result
    assert not any(event.actor == "a2" for event in after.events)
    assert set(standing(after)) == {"a1", "b1", "b2"}
    ended = resolve_round(state, {}, withdrawn=["a1", "a2"])
    assert ended.result and not ended.events
    assert all(ended.fighters[key].hp > 0 for key in ("b1", "b2"))


def test_action_on_a_fallen_target_is_lost():
    state = _combat(2)
    state.fighters["b1"].hp = D(1)
    for seed in range(30):
        state.rng_cursor = seed
        after = resolve_round(state, {"a1": ("attack", "b1"), "a2": ("attack", "b1")})
        if after.fighters["b1"].hp == 0:
            break
    lost = [event.actor for event in after.events if event.action == "hold"]
    hits = [event for event in after.events if event.action == "attack" and not event.dodged]
    assert len(hits) == 1 and hits[0].actor not in lost


def test_saved_round_keeps_the_same_choices_available():
    state = resolve_round(_combat(2), {})
    restored = decode(encode(state), state.id, state.ruleset, state.version)
    assert standing(restored) == standing(state)
    assert not restored.round_open
    choices = _attack_all(state)
    assert encode(resolve_round(restored, choices)) == encode(resolve_round(state, choices))


def test_a_full_fight_always_ends():
    state = _combat(3)
    for _ in range(200):
        if state.result:
            break
        sides = {
            side: next((k for k in standing(state) if k[0] == side), None) for side in "ab"
        }
        state = resolve_round(
            state,
            {k: ("attack", sides["b" if k[0] == "a" else "a"]) for k in standing(state)},
        )
    assert state.result


def test_the_last_blow_of_a_fallen_fighter_is_weaker(monkeypatch):
    monkeypatch.setattr("asterion.domain.combat.PVP_DAMAGE_SPREAD", D(0))
    monkeypatch.setattr("asterion.domain.combat.pvp_comeback", lambda own, target: D(1))
    state = _combat(1)
    slow = min(state.fighters, key=lambda key: state.fighters[key].stat("agility"))
    fast = next(key for key in state.fighters if key != slow)
    choices = _attack_all(state)

    def blow(after):
        return next(event for event in after.events if event.actor == slow)

    for seed in range(60):
        state.rng_cursor = seed
        state.fighters[slow].hp = state.fighters[slow].stats.hp
        standing_blow = blow(resolve_round(state, choices))
        state.fighters[slow].hp = D(1)
        after = resolve_round(state, choices)
        fallen_blow = blow(after)
        if (
            after.fighters[slow].hp == 0
            and standing_blow.damage
            and fallen_blow.damage
            and standing_blow.critical == fallen_blow.critical
        ):
            break
    else:
        raise AssertionError("no comparable pair of blows")
    share = D(fallen_blow.damage) / D(standing_blow.damage)
    assert abs(share - GUILD_FALLEN_DAMAGE) < D("0.03")
    assert after.blow_factor == 1 and after.fighters[fast].hp > 0
