"""Fome Hemária: a cura aparece no Histórico e vale no Flagelo e na Ruptura."""

from decimal import Decimal as D
from types import SimpleNamespace
from uuid import uuid4

from asterion.application.world_event_veu_combat import EngineRoundSimulator
from asterion.bot.combat_duel_hud import history_lines
from asterion.bot.flagelo_ui import history_lines as flagelo_history
from asterion.domain import flagelos as fl
from asterion.domain import veu_combat as vc
from tests.test_combat_engine import act, battle


def _strike():
    state = battle(race="hemario")
    state.fighters["player"].hp = D(130)
    state.fighters["enemy"].hp = D(10000)
    return act(state, "attack")


def test_vampirism_shows_in_combat_history():
    lines = history_lines(_strike(), "player")
    assert any("recuperou <b>5 de HP</b>" in line for line in lines)


def test_flagelo_and_ruptura_keep_the_strike_heal():
    who = uuid4()
    ctx = SimpleNamespace(
        character=SimpleNamespace(id=who),
        unit=SimpleNamespace(passive=lambda _id: D(0)),
    )
    intent = vc.PlayerIntent(who, "attack", "x", 5)
    results = EngineRoundSimulator._after_strike(ctx, intent, _strike())
    assert [(r.kind, r.amount, r.target) for r in results] == [("heal", 5, who)]
    item = {
        "kind": "player_action",
        "character": str(who),
        "action": "attack",
        "damage": 5,
        "support": [{"kind": "heal", "target": str(who), "amount": 1, "turns": 0}],
    }
    lines = flagelo_history([item], {str(who): "Luiken"}, fl.REGIONS[0], viewer=str(who))
    assert any("1 de HP" in line for line in lines)
