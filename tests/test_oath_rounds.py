"""Rodada simultânea do Juramento: motor puro e tela de alvo, sem banco."""

from __future__ import annotations

import re
from decimal import Decimal
from uuid import UUID

from asterion.application.oaths import OathCombatView, OathRoundInfo
from asterion.bot.combat_ui import OathCombatCallback
from asterion.bot.oath_ui import render_oath, render_targets
from asterion.domain.combat import act, active_player_key
from asterion.domain.equipment_stats import equipment_configuration_from_data
from asterion.domain.oath_rounds import resolve_round, viewer_combat
from asterion.domain.oaths import OATH_TRIAL_CATALOG
from asterion.domain.road import (
    RULESET,
    CreatureCombatantSpec,
    PlayerCombatantSpec,
    create_creature_party_combat,
)

RENEWAL = "class_art.luminar.renovacao"
CLASSES = ("luminar", "vigia", "sentinela", "tecelao")


def _combat():
    fight = OATH_TRIAL_CATALOG[0].encounter(1)
    party = tuple(
        PlayerCombatantSpec(
            fighter_key=f"p{index}",
            character_id=str(UUID(int=index)),
            name=f"Jogador {index}",
            character_class=name,
            race="humano",
            level=30,
            hp=Decimal(10_000),
            equipment_configuration=equipment_configuration_from_data({}),
            active_art_ids=(RENEWAL,) if name == "luminar" else (),
            active=True,
        )
        for index, name in enumerate(CLASSES, start=1)
    )
    combat = create_creature_party_combat(
        UUID(int=99),
        "Jogador 1",
        "luminar",
        "humano",
        Decimal(10_000),
        (CreatureCombatantSpec(fight.creature, 30, "enemy"),),
        player_level=30,
        ruleset_version=RULESET,
        flavor=fight.flavor,
        opening_log=fight.flavor,
        party=party,
    )
    for key, fighter in combat.fighters.items():
        fighter.hp = fighter.stats.hp if key != "enemy" else Decimal(999_999)
    return combat


def _view(combat, key="p1", **info) -> OathCombatView:
    fields = {"acted": False, "down": False, "acted_keys": frozenset()} | info
    return OathCombatView(
        UUID(int=5),
        combat.id,
        UUID(int=6),
        viewer_combat(combat, key, can_act=not fields["acted"]),
        "",
        0,
        context="oath_trial",
        combat_actor_key=key,
        round=OathRoundInfo(UUID(int=8), "Provação", 1, 30, **fields),
    )


def test_everyone_acts_exactly_once_per_round_for_many_rounds():
    combat = _combat()
    for _ in range(6):
        start = len(combat.events)
        living = {k for k, f in combat.fighters.items() if k != "enemy" and f.hp > 0}
        combat = resolve_round(
            combat, dict.fromkeys(living, {"action": "attack", "target": "enemy"})
        ).combat
        if combat.result:
            break
        attacks = [e.actor for e in combat.events[start:] if e.action == "attack"]
        fallen = {k for k in living if combat.fighters[k].hp <= 0}
        assert len(attacks) == len(set(attacks))
        assert living - fallen <= set(attacks) <= living
        assert combat.turn_deadline is None


def test_missing_choice_is_a_lost_turn_and_an_invalid_one_too():
    combat = _combat()
    combat = resolve_round(combat, {"p1": {"action": "inexistente", "target": None}}).combat
    actions = {e.actor: e.action for e in combat.events if e.actor.startswith("p")}
    assert set(actions.values()) == {"hold"} and len(actions) == 4


def test_every_player_sees_their_own_turn_open_without_touching_the_fight():
    combat = _combat()
    before = active_player_key(combat)
    for key in ("p1", "p2", "p3", "p4"):
        seen = viewer_combat(combat, key, can_act=True)
        assert active_player_key(seen) == key
        assert act(seen, "attack", target_id="enemy", actor_key=key).version > seen.version
    assert active_player_key(combat) == before


def test_ally_art_opens_the_standard_target_screen():
    view = _view(_combat())
    packed = [
        OathCombatCallback.unpack(button.callback_data)
        for row in render_oath(view).keyboard.inline_keyboard
        for button in row
        if button.callback_data.startswith("oa:")
    ]
    chooser = [item for item in packed if item.target == "s"]
    assert len(chooser) == 1
    screen = render_targets(view, chooser[0].action_index)
    assert "Escolha o Alvo" not in screen.text and "<i>" in screen.text
    rows = screen.keyboard.inline_keyboard
    assert len(rows) == 5 and all(len(row) == 1 for row in rows)
    assert rows[-1][0].text == "↩️ Retornar"
    assert rows[0][0].text.startswith("☀️ ") and "☀️ <b>" in screen.text


def test_screen_fits_the_photo_caption_with_four_players():
    combat = _combat()
    start = len(combat.events), len(combat.mechanic_events)
    choice = {"action": "attack", "target": "enemy"}
    combat = resolve_round(combat, dict.fromkeys(("p1", "p2", "p3", "p4"), choice)).combat
    screen = render_oath(_view(combat, events_from=start[0], mechanics_from=start[1]))
    assert len(re.sub("<[^>]+>", "", screen.text)) <= 1024
    assert screen.text.count("🟩") >= 4 and "🐺" not in screen.text
    assert screen.text.count("prepara um golpe pesado") <= 1
    done = render_oath(_view(combat, acted=True, acted_keys=frozenset({"p1"})))
    assert "Ação registrada" not in done.text
    assert [row[0].callback_data for row in done.keyboard.inline_keyboard] == ["oath:go"]
    assert "✅" in done.text
