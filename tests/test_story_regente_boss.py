"""Covil da Câmara da Regência (História, Ato 6): duas fases e as 2 Âncoras. Sem banco."""

from dataclasses import replace
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

import pytest

from asterion.bot.boss_phase_texts import PHASE_TEXTS, SHORT_LOG_TEXTS
from asterion.bot.combat_ui import _dungeon_living_enemy_keys
from asterion.domain.combat import (
    _damage_aura_reduction,
    _resolve_phase_triggers,
    act,
    action_target_ids,
    active_player_key,
)
from asterion.domain.confins_regent import ANCHOR_KEYS, REGENT_LAIR_PHASE_II
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import CONFINS_REGENT_BOSS, PlayerCombatantSpec
from asterion.domain.story_lair import REGENCIA_LAIR_ID, create_lair_combat
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal
EQUIPMENT = EquipmentConfigurationSnapshot(1, (), None, ())


def _lair(size=1):
    party = None
    if size > 1:
        party = tuple(
            PlayerCombatantSpec(
                f"p{seat}", f"id-{seat}", f"p{seat}", "sentinela", "remanescente", 58,
                D(100), EQUIPMENT, (), active=True,
            )
            for seat in range(1, size + 1)
        )
    return create_lair_combat(
        uuid5(NAMESPACE_URL, f"regente:{size}"),
        family_id=REGENCIA_LAIR_ID,
        environment="câmara",
        name="Sentinela",
        character_class="sentinela",
        race="remanescente",
        hp=D(100),
        level=58,
        equipment=EQUIPMENT,
        active_art_ids=(),
        run_seed="seed",
        initial_group_size=size,
        party=party,
    )


def _enter_phase_ii(state):
    boss = state.fighters["enemy"]
    boss.hp = boss.stats.hp * D("0.10")
    _resolve_phase_triggers(state)


@pytest.mark.parametrize("size", (1, 4))
def test_one_turn_raises_the_two_anchors_once(size):
    state = _lair(size)
    assert state.phase_id == "I" and len(state.phase_triggers) == 1
    assert state.phase_triggers[0].trigger_id == REGENT_LAIR_PHASE_II
    _resolve_phase_triggers(state)
    assert state.phase_id == "I" and state.phase_triggered_ids == set()
    assert all(state.fighters[k].hp == 0 and state.fighters[k].encounter_hidden
               for k in ANCHOR_KEYS)
    assert _dungeon_living_enemy_keys(state) == ["enemy"]
    assert _damage_aura_reduction(state, "enemy") == 0

    _enter_phase_ii(state)
    _resolve_phase_triggers(state)

    assert state.phase_id == "II"
    assert state.phase_triggered_ids == {REGENT_LAIR_PHASE_II}
    assert all(state.fighters[k].hp > 0 and not state.fighters[k].encounter_hidden
               for k in ANCHOR_KEYS)
    assert _damage_aura_reduction(state, "enemy") == D("0.36")
    assert {state.fighters[k].hp for k in ANCHOR_KEYS} == {D(640)}
    # O chefe vem primeiro em todas as telas.
    assert _dungeon_living_enemy_keys(state)[0] == "enemy"


def test_a_fallen_anchor_leaves_the_screen_and_the_protection():
    state = _lair()
    _enter_phase_ii(state)
    full = _damage_aura_reduction(state, "enemy")
    state.fighters[ANCHOR_KEYS[0]].hp = D(0)
    assert ANCHOR_KEYS[0] not in _dungeon_living_enemy_keys(state)
    assert _damage_aura_reduction(state, "enemy") == full - D("0.18")
    targets = action_target_ids(state, "attack", actor_key=active_player_key(state))
    assert state.fighters[ANCHOR_KEYS[0]].id not in targets
    assert ANCHOR_KEYS[0] not in targets


def test_hidden_anchors_are_not_targets_in_phase_one():
    state = _lair()
    targets = action_target_ids(state, "attack", actor_key=active_player_key(state))
    assert len(targets) == 1


def test_phase_one_has_no_phase_two_arts():
    state = _lair()
    for action_id in ("leitura_duas_ordens", "desfecho_ultima_ordem"):
        assert state.enemy_actions[action_id].phase_ids == ("II",)


@pytest.mark.parametrize("size", (1, 4))
def test_killing_the_boss_wins_with_the_anchors_standing(size):
    state = _lair(size)
    _enter_phase_ii(state)
    boss = state.fighters["enemy"]
    boss.hp = D(1)
    boss.barrier = D(0)
    boss.stats = replace(boss.stats, evasion=D(0), block=D(0))

    done = act(state, "attack", target_id="enemy", actor_key=active_player_key(state))

    assert done.result == "victory"


def test_phase_two_survives_the_codec():
    state = _lair()
    _enter_phase_ii(state)
    back = decode(encode(state), combat_id=state.id, ruleset=state.ruleset, version=state.version)
    for field in ("fighters", "enemy_actions", "phase_triggers", "phase_triggered_ids",
                  "phase_id", "damage_auras"):
        assert getattr(back, field) == getattr(state, field), field


def test_phase_texts_cover_the_lair_turn():
    solo, group = PHASE_TEXTS[REGENT_LAIR_PHASE_II]
    assert solo.startswith("<i>") and solo.endswith("</i>")
    assert group.startswith("<i>") and group.endswith("</i>")
    assert SHORT_LOG_TEXTS[REGENT_LAIR_PHASE_II]


def test_arts_carry_the_cut_only_in_the_lair():
    actions = _lair().enemy_actions
    cut = {
        "ordem_sobreposta": "0.78", "marca_divergencia": "0.70", "leitura_duas_ordens": "0.62",
        "ancoragem_conflito": "1.01", "desfecho_ultima_ordem": "1.44",
    }
    full = {action[0]: action[2] for action in CONFINS_REGENT_BOSS.actions}
    for action_id, coefficient in cut.items():
        assert actions[action_id].coefficient == D(coefficient)
        assert D(coefficient) < D(str(full[action_id]))  # a ficha comum segue cheia
