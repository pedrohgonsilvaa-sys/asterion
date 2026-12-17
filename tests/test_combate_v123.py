"""v1.23: arte do combate travada, giro por turno e narração do Códice."""

from types import SimpleNamespace
from uuid import UUID, uuid4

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
    assert with_codex != plain and "Códice" not in with_codex  # sem termos do sistema
    for seed in range(7):
        v = SimpleNamespace(
            activity_id=UUID(int=seed), creature="Aranha de Cinza", location="Charneca"
        )
        for text in (_victory_narration(v), _victory_narration(v, codex=True)):
            assert len(text.split("\n\n")) <= 2 and len(text) < 520


def test_boss_phase_turn_appears_in_history_short_bold_italic():
    from asterion.bot.boss_phase_texts import SHORT_LOG_TEXTS
    from asterion.bot.combat_duel_hud import _phase_turn_lines

    trigger_id = "galleries.last_order"
    state = SimpleNamespace(
        party_mode=False,
        fighters={},
        mechanic_events=[
            SimpleNamespace(round=2, action=f"phase:{trigger_id}"),
            SimpleNamespace(round=2, action=f"phase:{trigger_id}:barrier"),
            SimpleNamespace(round=3, action=f"phase:{trigger_id}"),
        ],
    )
    lines = _phase_turn_lines(state, 2)
    assert lines == [f"⚠️ <b><i>{SHORT_LOG_TEXTS[trigger_id]}</i></b>"]
    assert _phase_turn_lines(state, 1) == []


def test_guard_auras_appear_in_history_when_they_show_up():
    from decimal import Decimal

    from asterion.bot.combat_duel_hud import _aura_turn_lines

    boss = SimpleNamespace(hp=100, name="Custódio do Primeiro Selo")
    state = SimpleNamespace(
        fighters={
            "enemy": boss,
            "fragment_1": SimpleNamespace(hp=5),
            "fragment_2": SimpleNamespace(hp=5),
        },
        damage_auras=(
            SimpleNamespace(
                aura_id="galleries.fragments.boss_damage_reduction",
                source_fighter_keys=("fragment_1", "fragment_2"),
                target_fighter_keys=("enemy",),
                reduction_per_source=Decimal("0.05"),
                reduction_mode="per_source",
            ),
        ),
        stat_auras=(),
        mechanic_events=[
            SimpleNamespace(round=3, action="phase:galleries.order_of_containment"),
        ],
    )
    assert _aura_turn_lines(state, 3) == [
        "🧩 Os Fragmentos de Guarda concedem <b>-10%</b> de dano recebido a "
        "Custódio do Primeiro Selo."
    ]
    assert _aura_turn_lines(state, 2) == []
