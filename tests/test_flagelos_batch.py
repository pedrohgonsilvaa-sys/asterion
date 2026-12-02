"""Extensões do lote compartilhado (``veu_combat.resolve_batch``) usadas pelos Flagelos."""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from asterion.application.flagelo_combat import BossDot, BossEffects, next_boss_state, tick_boss
from asterion.domain.combat import DotState, Effect
from asterion.domain.combat_math import CombatStats, dot_damage

D = Decimal
A, B = UUID(int=1), UUID(int=2)




















def test_boss_dot_ticks_credit_the_source_and_fresh_effects_wait_a_round():
    state = DotState("poison", 1, 3, D(200), "player", [D(200)])
    before = BossEffects([], [BossDot(state, str(A), 30)])
    aged, ticks = tick_boss(BossEffects.from_data(before.to_data()), D(160))
    assert ticks == [(str(A), dot_damage([D(200)], D("0.12"), D(160), 30))]
    assert aged.dots[0].state.remaining == 2
    fresh = Effect("debuff:def", "defense", D("0.10"), 2, 0)
    merged = BossEffects([fresh], list(before.dots))
    nxt, _ = next_boss_state(before, merged, D(160))
    assert [(e.id, e.remaining) for e in nxt.effects] == [("debuff:def", 2)]
    # O debuff aplicado por jogador reduz a DEF do Flagelo pelo ``Fighter.stat`` do motor.
    assert BossEffects([fresh]).stat(CombatStats(D(1), D(100), D(160), D(10)), "defense") == D(144)


