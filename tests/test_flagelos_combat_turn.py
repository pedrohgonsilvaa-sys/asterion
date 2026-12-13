"""Combate do Flagelo: balanceamento vivo, narração do primeiro turno, emoji, Arte e prazo."""

from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

from asterion.application.flagelos import CombatScreen, _rebase_to_definition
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
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_rebase_moves_a_live_flagelo_to_the_current_balance_keeping_hp_fraction():
    event = _event()
    assert _rebase_to_definition(event) is True
    definition = fl.FLAGELOS_BY_ID["varkhenn"].flagelo
    assert event.base_hp == definition.hp == 2_640
    assert event.max_hp == 2_640
    assert event.attack == definition.attack
    # 15.545 de 63.108 (24,6%) vira 650 de 2.640: a fração da luta é preservada.
    assert event.hp_current == 650
    # Já alinhado: nada a fazer.
    assert _rebase_to_definition(event) is False


def test_rebase_keeps_the_scaling_already_earned():
    scaling = fl.scaling_for_steps(2)
    event = _event(
        max_hp=0,
        hp_current=0,
        hp_scaling_bonus=scaling.hp_bonus,
        atq_scaling_bonus=scaling.atq_bonus,
    )
    _rebase_to_definition(event)
    assert event.max_hp == fl.effective_max_hp(2_640, scaling.hp_bonus)
    assert event.hp_current == 0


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
        "first_turn": False,
    }
    values.update(overrides)
    return CombatScreen(**values)


def test_full_narration_on_the_first_turn_and_short_one_after():
    from asterion.domain.flagelo_lore import COMBAT_NARRATIONS

    full = COMBAT_NARRATIONS["varkhenn"]
    first = render_combat(_screen(first_turn=True))
    assert f"<i>{full}</i>" in first.text
    later = render_combat(_screen(first_turn=False))
    assert full not in later.text
    assert "<i>Varkhenn se ergue da cinza" in later.text


def test_short_narration_keeps_whole_sentences_within_three_lines():
    from asterion.bot.flagelo_ui import SHORT_NARRATION_MAX, short_narration
    from asterion.domain.flagelo_lore import COMBAT_NARRATIONS

    for text in COMBAT_NARRATIONS.values():
        short = short_narration(text)
        assert short and text.startswith(short)
        assert short.endswith((".", "!", "?"))
        assert len(short) <= SHORT_NARRATION_MAX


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
    assert "causou <b>149 de dano</b>" in text


def test_damage_over_time_shows_its_name_and_stacks():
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
    assert "Veneno" in text
    assert "2 acúmulos" in text
    assert "dano contínuo" not in text


def test_combat_message_is_registered_for_live_refresh():
    view = _screen()
    assert render_combat(view).timer == f"flagelo:{view.event_id.hex}"
