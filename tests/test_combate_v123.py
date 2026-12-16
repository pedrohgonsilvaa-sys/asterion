"""v1.23: arte do combate travada, giro por turno e narração do Códice."""

from types import SimpleNamespace
from uuid import uuid4

from asterion.bot.asset_catalog import _enemy_for_turn, with_creature_art
from asterion.bot.combat_ui import _class_resource_update_line
from asterion.bot.creation_ui import Screen
from asterion.bot.road_ui import _victory_narration


def test_enemy_art_rotates_only_with_several_opponents():
    one = ["a"]
    assert all(_enemy_for_turn(SimpleNamespace(round=n), one) == one for n in range(1, 6))
    two = ["a", "b"]
    assert _enemy_for_turn(SimpleNamespace(round=1), two)[0] == "a"
    assert _enemy_for_turn(SimpleNamespace(round=2), two)[0] == "b"
    assert _enemy_for_turn(SimpleNamespace(round=3), two)[0] == "a"
    assert _enemy_for_turn(SimpleNamespace(round=1), []) == []


def test_creature_art_media_seed_is_stable_for_the_combat():
    combat = SimpleNamespace(id=uuid4(), round=1, fighters={}, variant=None)
    screen = with_creature_art(Screen("x", "road", None), combat, "charneca")
    assert screen.image_key == "road"  # sem criatura conhecida, nada muda


def test_resource_update_line_is_always_empty():
    assert _class_resource_update_line(None, None, "player") == ""


def test_victory_narration_mentions_codex_only_when_updated():
    view = SimpleNamespace(activity_id=uuid4(), creature="Aranha de Cinza", location="Charneca")
    plain = _victory_narration(view)
    with_codex = _victory_narration(view, codex=True)
    assert with_codex.startswith(plain)
    assert "Códice" in with_codex and "Códice" not in plain
