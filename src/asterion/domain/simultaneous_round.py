"""Simultaneous rounds on top of the turn engine (Batalha de Guildas, author 2026-12-23).

Everybody picks one action for the same round; the round resolves once, together:

1. fighters withdrawn for absence leave first;
2. Defender takes effect before any blow, whoever is faster;
3. the other actions resolve in Agility order, and **every** action counts: a fighter
   who falls during the round still delivers the action they had chosen, from the state
   they had when the round started, but its Direct Damage is cut to
   ``GUILD_FALLEN_DAMAGE``. Nothing that action does to them brings them back;
4. damage over time, durations and resources tick once for each fighter still standing;
5. only then is the result decided. When both sides fall in the same round, whoever began it
   with the larger share of HP stays up with 1 HP, so few duels end in a draw and speed does
   not decide them. Equal shares are still a draw.

An action whose target has already fallen is lost, without spending its cooldown.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from copy import copy, deepcopy
from decimal import localcontext

from asterion.domain import combat as engine
from asterion.domain.balance import GUILD_FALLEN_DAMAGE
from asterion.domain.combat import Combat

# (action id, internal key of the target or None); a flask also carries the chosen effect:
# ("consumable:<item id>", target, effect id or None)
Choice = tuple[str | None, ...]


def standing(state: Combat) -> tuple[str, ...]:
    """Fighters who must pick an action in the open round."""
    if state.result:
        return ()
    return tuple(key for key in state.order if state.fighters[key].hp > 0)


def seat(state: Combat, fighter_key: str) -> Combat:
    """The same combat with ``fighter_key`` holding the turn, to list or test actions.

    Shares the fighters with ``state``: read it, never change it.
    """
    if fighter_key not in standing(state):
        return state
    seated = copy(state)
    seated.turn_index = state.order.index(fighter_key)
    return seated


def valid_choice(state: Combat, fighter_key: str, choice: Choice) -> bool:
    """Whether the engine would accept this action right now."""
    if fighter_key not in standing(state):
        return False
    action, target = choice[:2]
    seated = seat(state, fighter_key)
    if action.startswith(engine.CONSUMABLE_ACTION):
        return engine.combat_consumable_usable(
            seated,
            action.removeprefix(engine.CONSUMABLE_ACTION),
            target_id=target,
            effect_id=choice[2] if len(choice) > 2 else None,
            actor_key=fighter_key,
        )
    tried = engine.act(seated, action, target_id=target, actor_key=fighter_key)
    return tried.version != seated.version


def open_first_round(state: Combat) -> Combat:
    """Open the turn of everyone else; ``start_combat`` opened only the first one."""
    opened = deepcopy(state)
    with localcontext() as ctx:
        ctx.prec = engine.PRECISION
        _open_turns(opened, skip_first=True)
    return opened


def resolve_round(
    state: Combat, choices: Mapping[str, Choice], *, withdrawn: Collection[str] = ()
) -> Combat:
    """Resolve the open round; a standing fighter without a choice loses the action."""
    if state.result or not state.order:
        return state
    with localcontext() as ctx:
        ctx.prec = engine.PRECISION
        updated = deepcopy(state)
        updated.turn_deadline = None
        for key in withdrawn:
            updated.fighters[key].hp = engine.ZERO
        engine._refresh_result(updated)
        if not updated.result:
            _resolve_actions(updated, choices)
        if updated.result:
            updated.order = ()
            updated.turn_index = 0
        else:
            updated.round += 1
            updated.order = engine.initiative(updated)
            _open_turns(updated)
        updated.version += 1
        return updated


def _resolve_actions(state: Combat, choices: Mapping[str, Choice]) -> None:
    actors = standing(state)
    opening = {key: deepcopy(state.fighters[key]) for key in actors}
    state.round_open = True
    try:
        # sorted() is stable: Defender first, then the Agility order of the round.
        for key in sorted(actors, key=lambda item: _action_of(choices, item) != "defend"):
            _resolve_one(state, key, choices.get(key), opening[key])
        for key in actors:
            if state.fighters[key].hp > 0:
                engine._settle_turn(state, key)
        _break_double_fall(state, opening)
    finally:
        state.round_open = False
    engine._refresh_result(state)


def _break_double_fall(state: Combat, opening) -> None:
    """Both sides fell together: the healthiest fighter at the start of the round stays up."""
    if any(fighter.hp > 0 for fighter in state.fighters.values()):
        return
    share = {key: fighter.hp / fighter.stats.hp for key, fighter in opening.items()}
    best = max(share.values(), default=engine.ZERO)
    leaders = [key for key, value in share.items() if value == best]
    if len({state.fighters[key].side for key in leaders}) == 1:
        state.fighters[leaders[0]].hp = engine.D(1)


def _action_of(choices: Mapping[str, Choice], key: str) -> str | None:
    choice = choices.get(key)
    return choice[0] if choice is not None else None


def _resolve_one(state: Combat, key: str, choice: Choice | None, opening) -> None:
    fallen = state.fighters[key] if state.fighters[key].hp <= 0 else None
    if fallen is not None:
        if choice is None:
            return
        state.fighters[key] = opening
        state.blow_factor = GUILD_FALLEN_DAMAGE
    try:
        if choice is None or not _commit(state, key, *choice):
            engine._perform(state, key, "hold")
    finally:
        state.blow_factor = Combat.blow_factor
        if fallen is not None:
            state.fighters[key] = fallen


def _commit(
    state: Combat, key: str, action_id: str, target: str | None, effect: str | None = None
) -> bool:
    """What ``combat.act`` does for one action, without moving the turn."""
    if action_id.startswith(engine.CONSUMABLE_ACTION):
        item_id = action_id.removeprefix(engine.CONSUMABLE_ACTION)
        return engine.commit_round_consumable(state, key, item_id, target, effect)
    action = engine.player_actions_for(state, key).get(action_id)
    removal_plan: tuple[tuple[str, str], ...] = ()
    targets: tuple[str, ...] = ()
    if action is not None:
        targets = engine._resolve_action_targets(state, key, action, target)
        if not targets:
            return False
        valid, removal_plan = engine._prepare_action_effect_removal(
            state, action, targets, actor_key=key, effect_id=None, effect_selections=()
        )
        if not valid:
            return False
    event_start = len(state.events)
    if not engine._perform(state, key, action_id, target_id=target):
        return False
    if action is not None and action.effect_removal is not None:
        engine._resolve_action_effect_removal(
            state, key, action_id, action, removal_plan, targets, event_start=event_start
        )
    engine._record_devastador_charge(state, key, event_start, action_id)
    return True


def _open_turns(state: Combat, *, skip_first: bool = False) -> None:
    for index in range(1 if skip_first else 0, len(state.order)):
        state.turn_index = index
        engine._begin_turn(state)
    state.turn_index = 0
    # The round has one shared deadline, kept by the service that runs it.
    state.turn_deadline = None
