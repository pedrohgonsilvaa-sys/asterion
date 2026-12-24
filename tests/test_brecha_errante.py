"""Brecha, recurso de classe do Errante (spec Recursos de Classe, Parte 1; CA1 a CA9)."""

from dataclasses import replace
from decimal import Decimal
from uuid import UUID

from asterion.bot.combat_duel_hud import class_tokens
from asterion.domain.class_resources import (
    BRECHA_BONUS_BASE,
    BRECHA_BONUS_CARRASCO,
    BRECHA_BONUS_SABOTADOR,
    BRECHA_DURATION,
    OPORTUNISMO_BONUS,
    OPORTUNISMO_BONUS_AMPLIADO,
)
from asterion.domain.combat import (
    Action,
    ActionEffect,
    Effect,
    _clear_class_mechanics_for_death,
    _finish_combat,
    _perform,
    _tick_path_resources,
)
from asterion.domain.combat_math import (
    CURRENT_COMBAT_RULESET,
    resolve_combat_stats,
)
from asterion.domain.prologue import PROFILE

D = Decimal
MARCA_CHAIN = "errante.carrasco.marca_da_morte"


def _battle(selected_path: str | None = None):
    stats = resolve_combat_stats("errante", 10, "remanescente")
    state = PROFILE.create(
        UUID("f77365ce-14b2-467f-bcd4-395ac6e8f3a5"),
        "Kael",
        "errante",
        "remanescente",
        stats.hp,
    )
    state.tutorial = None
    player = state.fighters["player"]
    player.selected_path = selected_path
    player.stats = replace(
        player.stats,
        hp=D(1000),
        attack=D(100),
        defense=D(0),
        agility=D(100),
        per=D(0),
        crit=D(0),
        evasion=D(0),
        block=D(0),
    )
    player.hp = D(1000)
    enemy = state.fighters["enemy"]
    enemy.stats = replace(
        enemy.stats,
        hp=D(10000),
        attack=D(100),
        defense=D(100),
        agility=D(0),
        per=D(0),
        crit=D(0),
        evasion=D(0),
        block=D(0),
    )
    enemy.hp = D(10000)
    enemy.side = "enemy"
    state.ruleset = CURRENT_COMBAT_RULESET
    debuff = ActionEffect("fraco", "attack", D("0.10"), 2, "debuff")
    state.player_actions = {
        "attack": Action("attack", "Ataque Básico", D(1)),
        "art": Action("class_art.errante.dano", "Corte", D(1)),
        "debuff": Action(
            "class_art.errante.debuff", "Enfraquecer", D(0), target_effects=(debuff,)
        ),
        "strike_debuff": Action(
            "class_art.errante.misto", "Corte Sujo", D("0.50"), target_effects=(debuff,)
        ),
        "multi": Action("class_art.errante.multi", "Rajada", D("0.30"), hit_count=2),
    }
    state.enemy_actions = {"hit": Action("enemy.test", "Golpe", D(1))}
    state.ai_cycle = ("hit",)
    return state


def _second_enemy(state):
    second = replace(
        state.fighters["enemy"],
        id="enemy-2",
        name="Outro Eco",
        hp=D(10000),
        side="enemy",
        effects=[],
        cooldowns={},
        path_state={},
    )
    state.fighters["enemy-2"] = second
    return second


def _give_brecha(state, target_id: str, remaining: int = BRECHA_DURATION):
    state.fighters["player"].path_state["errante_brecha"] = {
        "target_id": target_id,
        "remaining": remaining,
        "applied_opportunity": 0,
    }


def _damage_after(state, action_key: str = "art") -> tuple[int, tuple[str, ...]]:
    before = state.fighters["enemy"].hp
    _perform(state, "player", action_key)
    event = next(e for e in state.events if e.actor == "player" and e.target)
    assert state.fighters["enemy"].hp < before
    return int(event.damage), event.path_triggers


# --- CA1 --------------------------------------------------------------------------
def test_art_with_debuff_generates_one_brecha_on_the_target():
    state = _battle()
    enemy = state.fighters["enemy"]
    _perform(state, "player", "debuff")
    brecha = state.fighters["player"].path_state["errante_brecha"]
    assert brecha["target_id"] == enemy.id
    assert brecha["remaining"] == BRECHA_DURATION == 2
    assert any("errante.brecha_gerada" in e.path_triggers for e in state.events)
    # Não é Buff/Debuff: a Brecha não aparece entre os efeitos do alvo.
    assert all("brecha" not in effect.id for effect in enemy.effects)


def test_basic_attack_defend_and_plain_damage_art_do_not_generate_brecha():
    state = _battle()
    _perform(state, "player", "attack")
    _perform(state, "player", "defend")
    _perform(state, "player", "art")
    assert "errante_brecha" not in state.fighters["player"].path_state


def test_basic_attack_does_not_consume_brecha():
    state = _battle()
    _give_brecha(state, state.fighters["enemy"].id)
    _perform(state, "player", "attack")
    assert "errante_brecha" in state.fighters["player"].path_state


# --- CA2 --------------------------------------------------------------------------
def test_next_direct_art_consumes_brecha_with_path_bonus():
    results = {}
    def _strong(path):
        # Ataque alto: com dano de 1 dígito, o arredondamento empata os três bônus.
        state = _battle(path)
        player = state.fighters["player"]
        player.stats = replace(player.stats, attack=D(5000))
        state.fighters["enemy"].hp = state.fighters["enemy"].max_hp = D(10_000_000)
        return state

    for path in (None, "carrasco", "sabotador"):
        state = _strong(path)
        baseline, _ = _damage_after(state)
        state = _strong(path)
        _give_brecha(state, state.fighters["enemy"].id)
        boosted, triggers = _damage_after(state)
        assert "errante.brecha_consumida" in triggers
        assert "errante_brecha" not in state.fighters["player"].path_state
        results[path] = (baseline, boosted)
    assert BRECHA_BONUS_BASE == D("0.10")
    assert BRECHA_BONUS_CARRASCO == D("0.15")
    assert BRECHA_BONUS_SABOTADOR == D("0.10")
    assert results[None][1] > results[None][0]
    assert results["sabotador"][1] > results["sabotador"][0]
    # Carrasco (+15%) > base e Sabotador (+10%), sobre o mesmo dano de base.
    gain = {path: boosted - baseline for path, (baseline, boosted) in results.items()}
    assert gain["carrasco"] > gain[None] == gain["sabotador"] > 0


def test_brecha_is_spent_at_commit_even_if_the_hit_does_not_land():
    # O consumo acontece no commit da Arte (antes da resolução): errar não devolve.
    state = _battle()
    _give_brecha(state, state.fighters["enemy"].id)
    state.fighters["enemy"].stats = replace(state.fighters["enemy"].stats, evasion=D(100))
    _perform(state, "player", "art")
    assert "errante_brecha" not in state.fighters["player"].path_state


# --- CA3 --------------------------------------------------------------------------
def test_brecha_expires_after_two_opportunities_of_the_errante():
    state = _battle()
    player = state.fighters["player"]
    _perform(state, "player", "debuff")
    player.opportunity += 1
    _tick_path_resources(state, "player")
    assert player.path_state["errante_brecha"]["remaining"] == 1
    player.opportunity += 1
    _tick_path_resources(state, "player")
    assert "errante_brecha" not in player.path_state


def test_new_brecha_on_another_target_replaces_the_previous_one():
    state = _battle()
    second = _second_enemy(state)
    first_id = state.fighters["enemy"].id
    _perform(state, "player", "debuff", target_id=first_id)
    assert state.fighters["player"].path_state["errante_brecha"]["target_id"] == first_id
    _perform(state, "player", "debuff", target_id=second.id)
    assert state.fighters["player"].path_state["errante_brecha"]["target_id"] == second.id


def test_regenerating_on_the_same_target_renews_to_two_turns():
    state = _battle()
    player = state.fighters["player"]
    _perform(state, "player", "debuff")
    player.path_state["errante_brecha"]["remaining"] = 1
    _perform(state, "player", "debuff")
    assert player.path_state["errante_brecha"]["remaining"] == BRECHA_DURATION


# --- CA4 --------------------------------------------------------------------------
def test_multi_hit_consumes_the_brecha_only_once():
    state = _battle()
    _give_brecha(state, state.fighters["enemy"].id)
    _perform(state, "player", "multi")
    rows = [
        row
        for event in state.events
        for row in event.class_resource_changes
        if row[0] == "errante_brecha"
    ]
    assert len(rows) == 1
    assert "errante_brecha" not in state.fighters["player"].path_state


def test_aoe_generates_brecha_only_on_the_primary_target():
    state = _battle()
    second = _second_enemy(state)
    state.player_actions["aoe"] = Action(
        "class_art.errante.aoe",
        "Rede",
        D("0.50"),
        target_mode="all_opponents",
        target_effects=(ActionEffect("fraco", "attack", D("0.10"), 2, "debuff"),),
    )
    _perform(state, "player", "aoe", target_id=second.id)
    assert state.fighters["player"].path_state["errante_brecha"]["target_id"] == second.id


def test_direct_art_with_debuff_consumes_then_generates_again():
    state = _battle()
    _give_brecha(state, state.fighters["enemy"].id, remaining=1)
    _perform(state, "player", "strike_debuff")
    brecha = state.fighters["player"].path_state["errante_brecha"]
    assert brecha["remaining"] == BRECHA_DURATION


# --- CA5 --------------------------------------------------------------------------
def test_art_receiving_marca_da_morte_keeps_the_brecha_stored():
    state = _battle("carrasco")
    player = state.fighters["player"]
    player.action_chains[MARCA_CHAIN] = {
        "remaining": 2,
        "duration": 2,
        "applied_opportunity": 0,
        "prepared_by_action_id": "outra_arte",
    }
    state.player_actions["art"] = Action(
        "class_art.errante.dano",
        "Corte",
        D(1),
        consumes_chain=MARCA_CHAIN,
        chain_power_bonus_damage=D("0.12"),
    )
    _give_brecha(state, state.fighters["enemy"].id)
    _, triggers = _damage_after(state)
    assert "errante.brecha_consumida" not in triggers
    assert player.path_state["errante_brecha"]["remaining"] == BRECHA_DURATION


def test_brecha_stacks_with_sentenca_on_a_weakened_target():
    state = _battle("carrasco")
    state.fighters["enemy"].hp = D(3000)
    sentenca_only, triggers = _damage_after(state)
    assert "carrasco.sentenca" in triggers

    state = _battle("carrasco")
    state.fighters["enemy"].hp = D(3000)
    _give_brecha(state, state.fighters["enemy"].id)
    both, triggers = _damage_after(state)
    assert {"carrasco.sentenca", "errante.brecha_consumida"} <= set(triggers)
    assert both > sentenca_only


# --- CA6 e CA7 --------------------------------------------------------------------
def test_brecha_does_not_count_as_negative_effect_for_oportunismo():
    state = _battle()
    _give_brecha(state, state.fighters["enemy"].id)
    _, triggers = _damage_after(state)
    assert "oportunismo" not in triggers


def test_oportunismo_base_is_eight_and_amplified_is_twelve():
    assert OPORTUNISMO_BONUS == D("0.08")
    assert OPORTUNISMO_BONUS_AMPLIADO == D("0.12")
    state = _battle()
    state.fighters["enemy"].effects.append(Effect("lento", "attack", D("0.10"), 2, 0))
    _perform(state, "player", "art")
    event = next(e for e in state.events if e.actor == "player" and e.target)
    assert "oportunismo" in event.path_triggers
    assert event.path_final_damage_bonus == D("0.08")


def test_sabotador_interferencia_does_not_extend_the_brecha():
    state = _battle("sabotador")
    _perform(state, "player", "debuff")
    assert state.fighters["player"].path_state["errante_brecha"]["remaining"] == 2
    # Interferência estende o Debuff para 3T, nunca a Brecha.
    assert max(e.remaining for e in state.fighters["enemy"].effects) == 3


# --- CA8 --------------------------------------------------------------------------
def test_end_of_combat_clears_the_brecha():
    state = _battle()
    _give_brecha(state, state.fighters["enemy"].id)
    _finish_combat(state, "victory")
    assert "errante_brecha" not in state.fighters["player"].path_state


def test_death_of_the_marked_target_clears_the_brecha():
    state = _battle()
    second = _second_enemy(state)
    _give_brecha(state, second.id)
    second.hp = D(0)
    _clear_class_mechanics_for_death(state, "enemy-2")
    assert "errante_brecha" not in state.fighters["player"].path_state


# --- CA9 --------------------------------------------------------------------------
def test_enemy_card_shows_brecha_token_only_to_the_errante_side():
    state = _battle()
    enemy = state.fighters["enemy"]
    _give_brecha(state, enemy.id)
    ally = replace(
        state.fighters["player"], id="ally-1", name="Aliado", side="player", path_state={}
    )
    state.fighters["ally"] = ally
    assert "🔪 1 (2)" in class_tokens(state, "enemy", "player")
    assert "🔪 1 (2)" in class_tokens(state, "enemy", "ally")
    # O próprio inimigo olhando para si não enxerga o estado privado do Errante.
    assert not any("🔪" in token for token in class_tokens(state, "enemy", "enemy"))
