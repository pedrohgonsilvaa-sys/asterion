"""Fase 6 do balanceamento: Agilidade, Raças, Barreira do Rúnico, Crônica, Ruptura e consumíveis."""

from dataclasses import replace
from decimal import Decimal
from uuid import uuid4

import pytest

from asterion.domain import combat as engine
from asterion.domain import road
from asterion.domain.balance import (
    AGILITY_DAMAGE_CEILING,
    AGILITY_DAMAGE_FLOOR,
    CHRONICLE_ENCOUNTER,
    PVP_BARRIER_RATE,
    PVP_RUNICO_BARRIER_RATE,
    agility_damage,
    chronicle_encounter_factors,
    veu_level_aid,
)
from asterion.domain.chronicle_encounters import enemy_specs
from asterion.domain.class_trials import TECELAO_ART_IDS, class_player_actions
from asterion.domain.combat import DotState, start_combat, use_combat_consumable
from asterion.domain.combat_math import resolve_combat_stats
from asterion.domain.road import CREATURES, Creature, create_road_combat
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal


def _road(level=30, cls="tecelao"):
    return create_road_combat(
        uuid4(), "Ana", cls, "velado", D(10**6), CREATURES[0], level, None
    )


def test_agility_only_moves_monster_damage_a_little():
    typical = agility_damage(30, D(100), D(63))
    assert typical == 1
    assert agility_damage(30, D(130), D(63)) < 1 < agility_damage(30, D(85), D(63))
    assert agility_damage(30, D(10**6), D(1)) == AGILITY_DAMAGE_FLOOR
    assert agility_damage(30, D(1), D(10**6)) == AGILITY_DAMAGE_CEILING
    assert agility_damage(30, D(0), D(10)) == 1


def test_agility_does_not_inflate_small_hits(monkeypatch):
    """+2% de AGI vira no máximo uns 3% de dano, mesmo arredondando para cima."""
    combat = _road(level=1)

    def hits(factor):
        monkeypatch.setattr(engine, "agility_damage", lambda *_: D(factor))
        state = combat
        for _ in range(6):
            state = engine.act(state, "attack", target_id="enemy")
        return [event.damage for event in state.events if event.target == "player"]

    base = hits("1")
    assert any(base)
    for raised, damage in zip(hits("1.02"), base, strict=True):
        assert damage <= raised <= damage * 1.035


def test_races_keep_small_and_different_bonuses():
    def stats(race):
        return resolve_combat_stats("sentinela", 60, race)

    plain = stats("hemario")
    assert stats("velado").evasion == plain.evasion + 2
    assert plain.defense < stats("remanescente").defense < stats("cinereo").defense
    assert stats("alvorano").agility > stats("remanescente").agility > plain.agility
    assert stats("remanescente").hp > plain.hp == stats("cinereo").hp


def test_runico_barrier_is_smaller_only_for_himself_in_pvp():
    assert PVP_RUNICO_BARRIER_RATE < PVP_BARRIER_RATE


def test_lone_target_power_only_counts_with_one_enemy_and_survives_the_codec():
    art = TECELAO_ART_IDS["ruptura_da_trama"]
    action = class_player_actions("tecelao", (art,), None)[art]
    assert action.lone_target_power == D("0.50")
    state = _road()
    state.player_actions = class_player_actions("tecelao", (art,), None)
    copy = decode(encode(state), state.id, state.ruleset, state.version)
    assert copy.player_actions[art].lone_target_power == D("0.50")
    assert start_combat(copy) is not None


def test_chronicle_factors_use_real_creature_ids_and_group_size():
    creatures = {
        item.creature_id: item for item in vars(road).values() if isinstance(item, Creature)
    }
    for creature_id, factors in CHRONICLE_ENCOUNTER.items():
        creature = creatures[creature_id]
        assert enemy_specs(creature, 30, 1)[0].stat_multipliers is not None
        assert chronicle_encounter_factors(creature_id, 4) == factors[-1]
    assert chronicle_encounter_factors("creature.outra") == (1, 1)
    assert chronicle_encounter_factors("creature.outra", 1, 10) == (1, 1)


def test_chronicle_attack_peaks_at_level_ten_and_is_flat_from_thirty():
    creature_id = next(iter(CHRONICLE_ENCOUNTER))
    hp, attack = chronicle_encounter_factors(creature_id)
    by_level = {n: chronicle_encounter_factors(creature_id, 1, n) for n in (1, 5, 10, 20, 30, 60)}
    assert {value[0] for value in by_level.values()} == {hp}
    assert by_level[1] == by_level[5] and by_level[5][1] < attack
    assert by_level[10][1] > by_level[20][1] > by_level[30][1] == by_level[60][1] == attack


def test_veu_aid_helps_only_below_level_thirty():
    assert veu_level_aid(30) == veu_level_aid(60) == 1
    assert veu_level_aid(1) == veu_level_aid(10) > veu_level_aid(20) > 1


@pytest.mark.parametrize(
    "item_id", ("consumable.antidote.tdo.i", "consumable.purification")
)
def test_cleansing_also_heals_a_little(item_id):
    state = _road()
    player = state.fighters["player"]
    player.stats = replace(player.stats, hp=D(1000))
    player.hp = D(500)
    state.fighters["enemy"].takes_turn = False
    assert engine.consumable_effect_options(state, item_id) == ()
    state.dot_states[player.id] = [DotState("poison", 1, 3, D(0), "x")]
    option = engine.consumable_effect_options(state, item_id)[0][0]
    after = use_combat_consumable(state, item_id, effect_id=option)
    assert after.fighters["player"].hp == 600
    assert not after.dot_states.get(player.id)


