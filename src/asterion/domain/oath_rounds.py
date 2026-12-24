"""Rodada simultânea da Provação do Juramento (decisão do autor, 2026-12-23).

Todos os participantes vivos escolhem na mesma janela de 30 s. A rodada fecha quando todos
escolheram ou quando o prazo acaba, e as escolhas são resolvidas de uma vez pelo motor de
combate de sempre, na ordem de iniciativa. Quem não escolheu perde a vez.

O motor guarda um relógio por turno individual; aqui o prazo é da rodada inteira, então o
relógio individual fica sempre desligado (``turn_deadline = None``).
"""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from asterion.domain.combat import (
    Combat,
    act,
    active_player_key,
    pass_turn,
    use_combat_consumable,
)
from asterion.domain.turn_clock import TURN_SECONDS

ROUND_WINDOW = timedelta(seconds=TURN_SECONDS)
STAT_KEYS = ("damage", "healed", "barrier")

Intent = Mapping[str, Any]


@dataclass(frozen=True, slots=True)
class RoundOutcome:
    combat: Combat
    # Participantes cujo Consumível foi mesmo usado: só esses gastam o item.
    consumed: frozenset[str]
    # A luta foi vencida antes da vez deles: escolheram, mas não chegaram a agir.
    unreached: frozenset[str]


def viewer_combat(combat: Combat, actor_key: str, *, can_act: bool) -> Combat:
    """Cópia do combate vista por um participante, como se fosse a vez dele.

    Serve para montar botões e validar a escolha; nunca é gravada.
    """
    seen = deepcopy(combat)
    seen.turn_deadline = None
    if not can_act or seen.result:
        seen.order = ()
        seen.turn_index = 0
        return seen
    if active_player_key(combat) != actor_key:
        # A oportunidade dele só abre na vez dele; as recargas já contam com ela.
        seen.fighters[actor_key].opportunity += 1
    seen.order = (actor_key,)
    seen.turn_index = 0
    return seen


def apply_intent(
    combat: Combat, actor_key: str, intent: Intent, *, consumable_budget: int = 0
) -> Combat:
    """Aplica uma escolha registrada; devolve o mesmo combate se ela não vale mais."""
    if intent.get("item"):
        return use_combat_consumable(
            combat,
            str(intent["item"]),
            target_id=intent.get("target"),
            effect_id=intent.get("effect"),
            # O motor conta os usos do grupo todo; o limite da Provação é por personagem.
            budget_limit=combat.consumable_uses + consumable_budget,
            actor_key=actor_key,
        )
    return act(combat, str(intent["action"]), target_id=intent.get("target"), actor_key=actor_key)


def resolve_round(
    combat: Combat, intents: Mapping[str, Intent], budgets: Mapping[str, int]
) -> RoundOutcome:
    """Cada participante vivo age uma vez, na iniciativa do motor; os inimigos também."""
    done: set[str] = set()
    consumed: set[str] = set()
    combat.turn_deadline = None
    while not combat.result:
        key = active_player_key(combat)
        if key is None or key in done:
            break
        done.add(key)
        intent = intents.get(key)
        updated = combat
        if intent is not None:
            updated = apply_intent(combat, key, intent, consumable_budget=budgets.get(key, 0))
            if updated.version != combat.version and intent.get("item"):
                consumed.add(key)
        if updated.version == combat.version:
            updated = pass_turn(combat, key)
        updated.turn_deadline = None
        combat = updated
    unreached = (
        frozenset(key for key in intents if key not in done and combat.fighters[key].hp > 0)
        if combat.result == "victory"
        else frozenset()
    )
    return RoundOutcome(combat, frozenset(consumed), unreached)


def round_stats(
    combat: Combat, actor_key: str, *, events_from: int, mechanics_from: int
) -> dict[str, int]:
    """Dano (com o dano contínuo), cura e barreira que o participante fez no trecho."""
    totals = dict.fromkeys(STAT_KEYS, 0)
    for event in combat.events[events_from:]:
        if event.actor != actor_key or event.internal:
            continue
        totals["damage"] += int(max(event.effective_damage, event.damage))
        totals["healed"] += int(event.healed)
        totals["barrier"] += int(event.barrier_value)
    for event in combat.mechanic_events[mechanics_from:]:
        if event.actor == actor_key and event.action.startswith("dot:"):
            totals["damage"] += int(event.effective_damage)
    return totals


def add_stats(current: Mapping[str, int] | None, gained: Mapping[str, int]) -> dict[str, int]:
    base = current or {}
    return {key: int(base.get(key, 0)) + int(gained.get(key, 0)) for key in STAT_KEYS}
