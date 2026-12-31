"""Defender adianta em 1 turno a recarga das Artes, também no PvP."""

from uuid import UUID

import pytest

from asterion.domain import road
from asterion.domain.combat import act, allowed_actions


@pytest.mark.parametrize("pvp", [False, True])
def test_defending_hastens_art_cooldown(pvp):
    state = road.create_road_combat(
        UUID(int=1), "Teste", "sentinela", "Humano", 10**6,
        road.creature_for("alfa_cinereo"), 4, None, player_level=30,
    )
    state.pvp_mode = pvp
    art = next(key for key in allowed_actions(state) if key not in {"attack", "defend"})
    state = act(state, art, target_id="enemy")
    before = state.fighters["player"].cooldowns[art]
    state = act(state, "defend", target_id="player")
    assert state.fighters["player"].cooldowns[art] == before - 1
