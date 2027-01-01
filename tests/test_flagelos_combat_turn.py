"""Combate do Flagelo: balanceamento vivo, narração do primeiro turno, emoji, Arte e prazo."""

from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

from asterion.application.flagelos import CombatScreen, _rebase_to_definition, _scale_to_fighters
from asterion.bot.flagelo_ui import render_combat
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain import flagelos as fl


def _event(**overrides) -> SimpleNamespace:
    """Evento ativo com os números do nascimento antigo (Varkhenn com HP 63.108)."""
    values = {
        "flagelo_id": "varkhenn",
        "base_hp": 63_108,
        "base_atq": 27,
        "base_def": 9,
        "base_agi": 8,
        "max_hp": 63_108,
        "attack": 27,
        "hp_current": 15_545,
        "hp_scaling_bonus": Decimal(0),
        "atq_scaling_bonus": Decimal(0),
        "abandonment_steps": 0,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_rebase_moves_a_live_flagelo_to_the_current_balance_keeping_hp_fraction():
    event = _event()
    assert _rebase_to_definition(event) is True
    definition = fl.FLAGELOS_BY_ID["varkhenn"].flagelo
    assert event.base_hp == definition.hp == 8_530
    assert event.max_hp == 8_530
    assert event.attack == definition.attack
    # 15.545 de 63.108 (24,6%) vira 2.101 de 8.530: a fração da luta é preservada.
    assert event.hp_current == 2101
    # Já alinhado: nada a fazer.
    assert _rebase_to_definition(event) is False


def test_a_flagelo_boosted_by_the_old_rule_goes_back_to_normal():
    definition = fl.FLAGELOS_BY_ID["varkhenn"].flagelo
    base = {
        "base_hp": definition.hp,
        "base_atq": definition.attack,
        "base_def": definition.defense,
        "base_agi": definition.agility,
        "max_hp": 1_422,
        "attack": 73,
        "hp_scaling_bonus": Decimal("0.80"),
        "atq_scaling_bonus": Decimal("0.30"),
        "abandonment_steps": 10,
    }
    event = _event(**base, hp_current=600)
    assert _rebase_to_definition(event) is True
    assert (event.max_hp, event.attack, event.hp_current) == (8_530, definition.attack, 600)
    assert (event.abandonment_steps, event.hp_scaling_bonus, event.atq_scaling_bonus) == (0, 0, 0)
    assert _rebase_to_definition(event) is False


def test_flagelo_hp_grows_with_the_fighters_and_keeps_the_hp_fraction():
    event = _event(base_hp=790, max_hp=790, hp_current=395)
    _scale_to_fighters(event, 5)
    assert (event.max_hp, event.hp_current) == (790, 395)
    _scale_to_fighters(event, 15)  # 10 a mais × 15% = 2,5 vezes o HP base
    assert (event.max_hp, event.hp_current) == (1975, 987)
    _scale_to_fighters(event, 7)  # nunca desce
    assert event.max_hp == 1975
    event.hp_current = 0
    _scale_to_fighters(event, 30)  # Flagelo já derrotado não volta
    assert (event.max_hp, event.hp_current) == (1975, 0)


def _screen(**overrides) -> CombatScreen:
    values = {
        "event_id": uuid4(),
        "name": "Varkhenn, o Flagelo das Cinzas",
        "round_number": 7,
        "seconds_left": 12,
        "boss_hp": 1_000,
        "boss_max_hp": 2_640,
        "self_name": "Ana",
        "self_hp": 400,
        "self_max_hp": 500,
        "art_slots": ((1, "Impacto Resoluto"),),
        "acted": False,
        "waiting": False,
        "telegraph": None,
        "history": (),
        "participation_points": 0,
        "self_class": next(iter(CLASS_EMOJI)),
    }
    values.update(overrides)
    return CombatScreen(**values)


def test_player_line_uses_the_class_emoji_and_no_countdown():
    cls, emoji = next(iter(CLASS_EMOJI.items()))
    screen = render_combat(_screen(self_class=cls))
    assert f"{emoji} <b>Ana</b>" in screen.text
    assert "🧙" not in screen.text
    assert "⏱" not in screen.text
    assert " s</code>" not in screen.text


def test_art_buttons_show_the_equipped_art_name_not_the_slot():
    screen = render_combat(_screen())
    labels = [button.text for row in screen.keyboard.inline_keyboard for button in row]
    assert any("Impacto Resoluto" in label for label in labels)
    assert not any("Arte 1" in label for label in labels)


def test_damage_of_an_action_is_shown_once_in_the_history():
    history = (
        {
            "kind": "player_action",
            "character": "c1",
            "action": "attack",
            "label": "Atacar",
            "damage": 66,
            "effects": [],
        },
        {"kind": "enemy_damaged", "enemy": "varkhenn", "amount": 66},
    )
    text = render_combat(_screen(history=history)).text
    assert "sofreu" not in text
    assert text.count("66") == 1


def test_art_history_line_shows_the_result_not_the_art_name():
    history = (
        {
            "kind": "player_action",
            "character": "c1",
            "action": "art",
            "label": "Fio Cortante",
            "damage": 149,
            "effects": [],
        },
    )
    text = render_combat(_screen(history=history)).text
    assert "Fio Cortante" not in text
    assert "causou <b>149.</b>" in text


def test_damage_over_time_shows_its_name():
    history = (
        {
            "kind": "player_dot",
            "dot": "poison",
            "stacks": 2,
            "character": "c1",
            "amount": 30,
        },
    )
    text = render_combat(_screen(history=history)).text
    assert "sofreu <b>30</b> por Veneno." in text
    assert "dano contínuo" not in text


def test_combat_message_is_registered_for_live_refresh():
    view = _screen()
    assert render_combat(view).timer == f"flagelo:{view.event_id.hex}"


def test_burn_on_the_flagelo_shows_its_name_not_bleeding():
    history = ({"kind": "boss_dot", "amount": 2, "dot": "burn"},)
    text = render_combat(_screen(history=history)).text
    assert "🔥 Varkhenn sofreu <b>2</b> por Queimadura." in text
    assert "🩸" not in text
