"""Histórico com a ação de cada jogador (Flagelo e Véu), sem banco."""

from __future__ import annotations

from decimal import Decimal as D
from uuid import UUID

from asterion.bot.action_history import action_line
from asterion.bot.flagelo_ui import history_lines
from asterion.domain import flagelos as fl
from asterion.domain import veu_combat as vc

A, B, C = UUID(int=1), UUID(int=2), UUID(int=3)


def _batch():
    enemy = vc.EnemyUnit("VEU-01", D(1000), D(1000), D(100), D(10))
    players = {c: vc.PlayerUnit(c, D(500), D(500), D(10)) for c in (A, B, C)}
    intents = [
        vc.PlayerIntent(A, "attack", "VEU-01", 80),
        vc.PlayerIntent(B, "defend", None, 0),
        vc.PlayerIntent(
            C, "consumable", None, 0, (vc.SupportResult(C, C, "heal", 50, credited=False),),
            label="Cura Menor",
        ),
    ]
    return vc.resolve_batch({"VEU-01": enemy}, players, intents, [])


def test_resolve_batch_records_each_players_action_first():
    history = _batch().history
    actions = [item for item in history if item["kind"] == "player_action"]
    assert history[: len(actions)] == actions
    by_character = {item["character"]: item for item in actions}
    assert by_character[str(A)]["action"] == "attack" and by_character[str(A)]["damage"] == 80
    assert by_character[str(B)]["action"] == "defend"
    assert by_character[str(C)]["label"] == "Cura Menor"
    assert by_character[str(C)]["effects"] == ["heal"]


def test_action_lines_cover_attack_defend_art_and_consumable():
    assert "80 de dano" in action_line("Ana", "attack", "", 80)
    assert "defendeu" in action_line("Bia", "defend", "", 0)
    art = action_line("Cai", "art", "Golpe Sombrio", 120)
    assert "Golpe Sombrio" in art and "120 de dano" in art
    heal = action_line("Dan", "art", "Luz", 0, ["heal"])
    assert "Luz" in heal and "curou" in heal
    assert "Poção" in action_line("Eva", "consumable", "Poção", 0)


def test_flagelo_history_line_renders_player_action():
    item = {"kind": "player_action", "character": "x", "action": "attack", "damage": 5}
    assert history_lines([item], {"x": "Ana"}, fl.REGIONS[0]) == ["⚔️ Ana atacou <b>5.</b>"]
