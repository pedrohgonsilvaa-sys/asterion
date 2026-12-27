"""Covil da Câmara da Matriz (História, Ato 4): duas fases, virada em 50% da vida. Sem banco."""

from dataclasses import replace
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

import pytest

from asterion.bot.boss_phase_texts import PHASE_TEXTS, SHORT_LOG_TEXTS
from asterion.domain.combat import (
    _enemy_action,
    _resolve_phase_triggers,
    act,
    active_player_key,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import PlayerCombatantSpec
from asterion.domain.story_lair import MATRIZ_LAIR_ID, create_lair_combat
from asterion.domain.varzeas_bosses import MATRIX_LAIR_PHASE_II, varzeas_boss_phase_evidence
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal
EQUIPMENT = EquipmentConfigurationSnapshot(1, (), None, ())


def _lair(size=1):
    party = None
    if size > 1:
        party = tuple(
            PlayerCombatantSpec(
                f"p{seat}", f"id-{seat}", f"p{seat}", "sentinela", "remanescente", 38,
                D(100), EQUIPMENT, (), active=True,
            )
            for seat in range(1, size + 1)
        )
    return create_lair_combat(
        uuid5(NAMESPACE_URL, f"matriz:{size}"),
        family_id=MATRIZ_LAIR_ID,
        environment="câmara",
        name="Sentinela",
        character_class="sentinela",
        race="remanescente",
        hp=D(100),
        level=38,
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


def _choose(state, **changes):
    """Próxima ação do chefe com o estado dado."""
    boss = state.fighters["enemy"]
    for name, value in changes.items():
        setattr(boss, name, value)
    return _enemy_action(state, "enemy")


@pytest.mark.parametrize("size", (1, 4))
def test_phase_two_starts_at_half_life_and_only_once(size):
    state = _lair(size)
    boss = state.fighters["enemy"]
    boss.hp = boss.stats.hp * D("0.50") + 1
    _resolve_phase_triggers(state)
    assert state.phase_id == "I" and state.phase_triggered_ids == set()

    _enter_phase_ii(state)
    _resolve_phase_triggers(state)

    assert state.phase_id == "II"
    assert state.phase_triggered_ids == {MATRIX_LAIR_PHASE_II}


def test_phase_one_never_uses_the_phase_two_arts():
    state = _lair()
    cooldowns = dict.fromkeys(
        ("transferencia_externa", "coleta_dirigida", "pulso_regulador"), 99
    )
    assert _choose(state, cooldowns=cooldowns) == "membrana_contencao"


def _only(state, action_id):
    """Deixa só uma Arte fora de recarga."""
    return dict.fromkeys((a for a in state.enemy_actions if a != action_id), 99)


def test_heal_respects_barrier_and_limit_of_three():
    state = _lair()
    _enter_phase_ii(state)
    heal = "regulacao_emergencia"
    assert _choose(state, cooldowns=_only(state, heal)) == heal
    assert _choose(state, barrier=D(10), barrier_remaining=2) != heal
    assert _choose(state, barrier=D(0), action_use_counts={heal: 3}) != heal


@pytest.mark.parametrize(("phase", "size"), (("I", 4), ("II", 7)))
def test_the_rotation_reaches_every_art_of_the_phase(phase, size):
    state = _lair()
    if phase == "II":
        _enter_phase_ii(state)
    seen = {_choose(state, last_action=None, cooldowns={}) for _ in range(size)}
    assert len(seen) == size


@pytest.mark.parametrize(
    ("last", "forbidden"),
    (
        ("membrana_contencao", "sobrecarga_matriz"),
        ("transferencia_externa", "sobrecarga_matriz"),
        ("sobrecarga_matriz", "membrana_contencao"),
        ("sobrecarga_matriz", "transferencia_externa"),
    ),
)
def test_no_two_prepared_in_a_row_and_membrane_apart_from_overload(last, forbidden):
    state = _lair()
    _enter_phase_ii(state)
    others = dict.fromkeys(
        (a for a in state.enemy_actions if a != forbidden), 99
    )
    assert _choose(state, last_action=last, cooldowns=others) != forbidden


def test_heal_is_four_percent_of_the_boss_life():
    state = _lair(4)
    boss = state.fighters["enemy"]
    heal = state.enemy_actions["regulacao_emergencia"]
    assert abs(heal.heal_coefficient * boss.stats.attack - boss.stats.hp * D("0.04")) < D("0.001")


def test_coefficients_carry_the_kit_cut():
    actions = _lair().enemy_actions
    assert {key: value.coefficient for key, value in actions.items() if value.coefficient} == {
        "pulso_regulador": D("0.62"),
        "coleta_dirigida": D("0.78"),
        "transferencia_externa": D("1.29"),
        "sobrecarga_matriz": D("0.86"),
        "triagem_terminal": D("1.05"),
    }


@pytest.mark.parametrize("size", (1, 4))
def test_killing_the_boss_wins(size):
    state = _lair(size)
    _enter_phase_ii(state)
    boss = state.fighters["enemy"]
    boss.hp = D(1)
    boss.barrier = D(0)
    boss.stats = replace(boss.stats, evasion=D(0), block=D(0))

    done = act(state, "attack", target_id="enemy", actor_key=active_player_key(state))

    assert done.result == "victory"


def test_phase_two_survives_the_codec_and_gives_no_campaign_evidence():
    state = _lair()
    _enter_phase_ii(state)
    back = decode(encode(state), combat_id=state.id, ruleset=state.ruleset, version=state.version)
    for field in ("fighters", "enemy_actions", "phase_triggers", "phase_triggered_ids", "phase_id"):
        assert getattr(back, field) == getattr(state, field), field
    assert not {"phase:persistencia", "phase:emergencia"} & set(varzeas_boss_phase_evidence(back))


def test_phase_texts_cover_the_lair_turn():
    solo, group = PHASE_TEXTS[MATRIX_LAIR_PHASE_II]
    assert solo.startswith("<i>") and solo.endswith("</i>")
    assert group.startswith("<i>") and group.endswith("</i>")
    assert SHORT_LOG_TEXTS[MATRIX_LAIR_PHASE_II] == (
        "A Matriz passa a se curar e a sobrecarregar os canos."
    )
