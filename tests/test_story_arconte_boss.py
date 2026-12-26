"""Covil da Câmara do Arconte (História, Ato 3): duas fases e três Eixos. Sem banco."""

from dataclasses import replace
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

import pytest

from asterion.bot.boss_phase_texts import PHASE_TEXTS, SHORT_LOG_TEXTS
from asterion.domain.combat import (
    _fighter_stat,
    _resolve_phase_triggers,
    act,
    action_target_ids,
    active_player_key,
    pass_turn,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.nareth_bosses import ARCHON_AXES, ARCHON_PHASE_II
from asterion.domain.road import PlayerCombatantSpec
from asterion.domain.story_lair import ARCONTE_LAIR_ID, create_lair_combat
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal
EQUIPMENT = EquipmentConfigurationSnapshot(1, (), None, ())


def _lair(size=1):
    party = None
    if size > 1:
        party = tuple(
            PlayerCombatantSpec(
                f"p{seat}", f"id-{seat}", f"p{seat}", "sentinela", "remanescente", 28,
                D(100), EQUIPMENT, (), active=True,
            )
            for seat in range(1, size + 1)
        )
    return create_lair_combat(
        uuid5(NAMESPACE_URL, f"arconte:{size}"),
        family_id=ARCONTE_LAIR_ID,
        environment="salão",
        name="Sentinela",
        character_class="sentinela",
        race="remanescente",
        hp=D(100),
        level=28,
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


@pytest.mark.parametrize("size", (1, 4))
def test_phase_two_starts_at_half_life_and_opens_the_three_axes(size):
    state = _lair(size)
    actor = active_player_key(state)
    assert action_target_ids(state, "attack", actor_key=actor) == ("enemy",)
    boss = state.fighters["enemy"]
    boss.hp = boss.stats.hp * D("0.50") + 1
    _resolve_phase_triggers(state)
    assert state.phase_triggered_ids == set()

    _enter_phase_ii(state)

    assert state.phase_triggered_ids == {ARCHON_PHASE_II}
    assert set(action_target_ids(state, "attack", actor_key=actor)) == {"enemy", *ARCHON_AXES}


@pytest.mark.parametrize(
    ("axis", "stat"), zip(ARCHON_AXES, ("attack", "defense", "agility"), strict=True)
)
def test_each_axis_gives_fifteen_percent_while_standing(axis, stat):
    state = _lair()
    _enter_phase_ii(state)
    base = state.fighters["enemy"].stat(stat)
    assert _fighter_stat(state, "enemy", stat) == base * D("1.15")
    state.fighters[axis].hp = D(0)
    assert _fighter_stat(state, "enemy", stat) == base


def _damage_taken(state, broken=()):
    """Vida perdida pelo jogador nos turnos do chefe, com os mesmos sorteios."""
    boss = state.fighters["enemy"]
    boss.hp = boss.stats.hp * D("0.50")
    _resolve_phase_triggers(state)
    for key in broken:
        state.fighters[key].hp = D(0)
    player = state.fighters["player"]
    # Agilidade do jogador alta: só assim a do chefe pesa no golpe de raspão.
    player.stats = replace(player.stats, hp=D(10**6), agility=boss.stats.agility * 2)
    player.hp = D(10**6)
    for _ in range(8):
        state = pass_turn(state, active_player_key(state))
    return D(10**6) - state.fighters["player"].hp


@pytest.mark.parametrize("axis", (ARCHON_AXES[0], ARCHON_AXES[2]), ids=("carga", "ritmo"))
def test_attack_and_agility_axes_change_the_damage_of_the_hits(axis):
    assert _damage_taken(_lair()) > _damage_taken(_lair(), (axis,))


@pytest.mark.parametrize("size", (1, 4))
def test_killing_the_boss_wins_with_the_axes_standing(size):
    state = _lair(size)
    _enter_phase_ii(state)
    boss = state.fighters["enemy"]
    boss.hp = D(1)
    boss.barrier = D(0)
    boss.stats = replace(boss.stats, evasion=D(0), block=D(0))

    done = act(state, "attack", target_id="enemy", actor_key=active_player_key(state))

    assert done.result == "victory"
    assert all(done.fighters[key].hp > 0 for key in ARCHON_AXES)


def test_phase_two_survives_the_codec():
    state = _lair()
    _enter_phase_ii(state)
    back = decode(encode(state), combat_id=state.id, ruleset=state.ruleset, version=state.version)
    for field in ("fighters", "stat_auras", "phase_triggers", "phase_triggered_ids", "phase_id"):
        assert getattr(back, field) == getattr(state, field), field


def test_phase_texts_cover_the_lair_turn():
    solo, group = PHASE_TEXTS[ARCHON_PHASE_II]
    assert solo == group
    assert solo.startswith("<i>") and solo.endswith("</i>")
    assert SHORT_LOG_TEXTS[ARCHON_PHASE_II] == (
        "Carga, Guarda e Ritmo se erguem em volta do Arconte."
    )
