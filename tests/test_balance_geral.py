"""Balanceamento geral: números centrais, nível do inimigo, Contra-ataque, passivas e PvP."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID

import pytest

from asterion.application.road import RoadService
from asterion.domain import balance, road, world_events
from asterion.domain.combat import act, allowed_actions, contra_ataque_ready
from asterion.domain.combat_math import enemy_stats
from asterion.domain.consumables import REGIONAL_HEALING_POTIONS, healing_potion_for_level
from asterion.domain.consumables import definition as consumable_definition


def test_new_event_gets_ready_stats_from_level_category_and_players():
    solo = balance.encounter_stats(20, "elite")
    assert solo == enemy_stats(20, balance.CATEGORY["elite"], balance.ARCHETYPE["balanced"])
    group = balance.encounter_stats(20, "elite", players=4)
    assert group.hp > 3 * solo.hp
    # +40% de ATQ por jogador extra: com 4 jogadores, 2,2 vezes o do Solo.
    assert Decimal("2.1") * solo.attack < group.attack < Decimal("2.3") * solo.attack


@pytest.mark.parametrize("players", [5, 20, 60])
def test_event_scale_is_the_same_used_by_world_events(players):
    assert balance.player_scale(players) == world_events.phase_scale(players)


def test_encounter_without_players_is_refused():
    with pytest.raises(ValueError):
        balance.player_scale(0)


@pytest.mark.parametrize("player_level", range(1, 11))
def test_enemy_never_passes_the_level_gap(player_level):
    gap = balance.enemy_level_gap(player_level)
    assert gap == {1: 0, 2: 1, 3: 1, 4: 1}.get(player_level, 2)
    for profile in (road.BOSQUE_PROFILE, road.ROAD_PROFILE):
        for index in range(60):
            seed = f"gap:{index}"
            creature = road.select_creature(seed, player_level, profile=profile)
            level = road.hunt_enemy_level(profile, creature, player_level, seed=seed)
            assert 1 <= level <= player_level + gap


def test_damage_factors_are_real_creatures_and_only_soften():
    for creature_id, factors in balance.CREATURE_DAMAGE.items():
        assert road.creature_for(creature_id)
        assert all(Decimal("0.5") <= factor <= 1 for factor in factors)


def test_each_region_has_its_healing_potion():
    assert [healing_potion_for_level(level) for level in (1, 11, 21, 31, 41, 60)] == list(
        REGIONAL_HEALING_POTIONS
    )
    for potion_id in REGIONAL_HEALING_POTIONS:
        assert consumable_definition(potion_id).name
    assert balance.POTION_DROP_CHANCE == {"common": 5, "uncommon": 8, "elite": 25, "boss": 60}


def test_defending_a_prepared_blow_makes_the_next_hit_stronger():
    creature = road.creature_for("alfa_cinereo")
    for index in range(40):
        state = road.create_road_combat(
            UUID(int=index + 1), "Teste", "sentinela", "Humano", Decimal(9999), creature, 4, None,
            player_level=30,
        )
        for _ in range(12):
            if state.result:
                break
            prepared = state.prepared_action is not None and state.response_window_seen
            if not prepared or "defend" not in allowed_actions(state):
                state = act(state, "attack", target_id="enemy")
                continue
            state = act(state, "defend", target_id="player")
            if state.result or not contra_ataque_ready(state.fighters["player"]):
                break
            state = act(state, "attack", target_id="enemy")
            hit = [e for e in state.events if e.actor == "player" and e.action == "attack"][-1]
            assert "contra_ataque.consumido" in hit.path_triggers
            assert hit.path_power_multiplier >= 1 + balance.CONTRA_ATAQUE_BONUS
            assert not contra_ataque_ready(state.fighters["player"])
            return
    pytest.fail("nenhuma luta chegou a um golpe preparado defendido")


@pytest.mark.asyncio
@pytest.mark.parametrize("room", [True, False])
async def test_potion_drop_follows_the_chance_and_never_disappears(room):
    pending = []

    class Service:
        async def _deliver_consumable_to_inventory(self, s, c, potion_id, quantity):
            return 0 if room else quantity

        async def _pending(self, *args):
            pending.append(args)

    drops = 0
    for index in range(2000):
        context = SimpleNamespace(seed=f"pocao:{index}", category="elite", enemy_level=15)
        components = []
        name = await RoadService._drop_healing_potion(
            Service(), None, SimpleNamespace(id=1), context, components, False, "origem"
        )
        assert bool(name) == bool(components)
        drops += bool(name)
    assert 0.22 < drops / 2000 < 0.28
    assert len(pending) == (0 if room else drops)


def test_contra_ataque_expires_after_the_next_turn():
    class Actor:
        opportunity = 4
        path_state = {"contra_ataque": {"expires_opportunity": 5}}

    assert contra_ataque_ready(Actor)
    Actor.opportunity = 6
    assert not contra_ataque_ready(Actor)
