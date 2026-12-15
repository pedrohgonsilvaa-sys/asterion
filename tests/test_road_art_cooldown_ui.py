"""Combate do Desbravar: Arte em recarga fica visível e o clique só avisa."""

from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Bot, Dispatcher

from asterion.application.prologue import CombatView
from asterion.bot.combat_handlers import combat_router
from asterion.bot.combat_ui import art_cooldown_notice, render_combat
from asterion.domain.arts import SENTINEL_ART_IDS
from asterion.domain.combat import allowed_actions
from asterion.domain.road import (
    create_road_combat,
    creature_for,
    eligible_creature_weights,
    hunt_profile_for_location,
)
from tests.test_creation_ui import callback_update

ART_IDS = (
    SENTINEL_ART_IDS["golpe_de_guarda"],
    SENTINEL_ART_IDS["quebra_postura"],
    SENTINEL_ART_IDS["muralha_breve"],
)


def _combat():
    profile = hunt_profile_for_location("Estrada das Cinzas")
    creature = creature_for(eligible_creature_weights(profile, 5)[0][0])
    combat = create_road_combat(
        uuid4(), "T", "sentinela", "remanescente", Decimal(700), creature, 5, None,
        player_level=5, active_art_ids=ART_IDS,
    )
    combat.configuration_snapshot = {
        "active_arts": [{"slot": i, "art_id": art} for i, art in enumerate(ART_IDS, 1)]
    }
    return combat


def _view(combat, context="road"):
    return CombatView(uuid4(), uuid4(), uuid4(), combat, "road", 0, context=context)


def _buttons(screen):
    return [
        (button.text, button.callback_data)
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]


def _labels(screen):
    return [text for text, _ in _buttons(screen)]


def _suffixes(screen):
    return [data.rsplit(":", 1)[1] for _, data in _buttons(screen)]


def test_art_in_cooldown_stays_visible_in_place_without_cd_text():
    combat = _combat()
    before = render_combat(_view(combat))
    player = combat.fighters["player"]
    player.cooldowns[ART_IDS[1]] = player.opportunity + 2
    assert ART_IDS[1] not in allowed_actions(combat)  # o domínio continua barrando

    during = render_combat(_view(combat))

    # Só o nome da Arte em recarga muda: vira "⏳✨ Nome (2)"; as outras ficam iguais.
    labels = _labels(during)
    assert [text for text in labels if "⏳" in text] == [
        next(text for text in labels if "Quebra-Postura" in text)
    ]
    assert next(text for text in labels if "Quebra-Postura" in text).startswith("⏳")
    assert next(text for text in labels if "Quebra-Postura" in text).endswith("(2)")
    assert [text for text in _labels(before) if "⏳" in text] == []
    assert _suffixes(during) == _suffixes(before) == [
        "attack", "defend", "a1", "a2", "a3", "flee",
    ]
    assert "CD" not in during.text and "⏳" not in during.text


def test_art_becomes_usable_again_after_cooldown_ends():
    combat = _combat()
    player = combat.fighters["player"]
    player.cooldowns[ART_IDS[1]] = player.opportunity + 1
    assert art_cooldown_notice(combat, "a2") is not None
    player.cooldowns[ART_IDS[1]] = player.opportunity
    assert art_cooldown_notice(combat, "a2") is None
    assert ART_IDS[1] in allowed_actions(combat)


def test_cooldown_notice_names_the_art_and_the_remaining_turns():
    combat = _combat()
    player = combat.fighters["player"]
    player.cooldowns[ART_IDS[1]] = player.opportunity + 2
    notice = art_cooldown_notice(combat, "a2")
    assert "Quebra-Postura" in notice and "recarga" in notice and "2" in notice
    assert art_cooldown_notice(combat, "a1") is None
    assert art_cooldown_notice(combat, "attack") is None
    assert art_cooldown_notice(combat, "defend") is None


def test_other_contexts_keep_their_own_cooldown_rendering():
    combat = _combat()
    player = combat.fighters["player"]
    player.cooldowns[ART_IDS[1]] = player.opportunity + 2
    screen = render_combat(_view(combat, context="p2"))
    assert "CD" in screen.text
    assert "a2" not in _suffixes(screen)


def _dungeon_view(combat):
    view = _view(combat, context="dungeon")
    # Na masmorra o teclado só aparece para o jogador da vez (combat_actor_key).
    fields = {**vars(view), "run_id": uuid4(), "family_id": "", "combat_actor_key": "player"}
    return SimpleNamespace(**fields)


def test_dungeon_art_and_defend_never_disappear_when_on_cooldown():
    combat = _combat()
    player = combat.fighters["player"]
    ready = render_combat(_dungeon_view(combat))
    assert len(_buttons(ready)) == 5
    player.cooldowns[ART_IDS[1]] = player.opportunity + 2
    player.last_action = "defend"

    screen = render_combat(_dungeon_view(combat))
    labels = _labels(screen)

    assert len(labels) == 5
    assert "⏳🛡️ Defender (1)" in labels
    art = next(text for text in labels if "Quebra-Postura" in text)
    assert art.startswith("⏳") and art.endswith("(2)")
    blocked = [data for text, data in _buttons(screen) if text.startswith("⏳")]
    assert len(blocked) == 2 and all(data.endswith(":b") for data in blocked)


def test_prologue_uses_the_shared_combat_keyboard():
    import inspect

    from asterion.bot import prologue_ui

    # O Prólogo não monta teclado: recebe o do molde e só troca a camada narrativa.
    assert "base.keyboard" in inspect.getsource(render_combat)
    assert "InlineKeyboardButton" not in inspect.getsource(prologue_ui.render_prologue_combat)
    assert "keyboard: InlineKeyboardMarkup | None" in inspect.getsource(
        prologue_ui.render_prologue_combat
    )


def _dispatcher(road):
    dispatcher = Dispatcher()
    dispatcher.include_router(combat_router(
            SimpleNamespace(action=AsyncMock(return_value=None)), {}, road=road
        ))
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    return dispatcher, bot


def _answers(bot):
    return [
        call.args[1]
        for call in bot.session.make_request.call_args_list
        if type(call.args[1]).__name__ == "AnswerCallbackQuery"
    ]


@pytest.mark.asyncio
async def test_clicking_art_in_cooldown_warns_and_does_not_act():
    combat = _combat()
    player = combat.fighters["player"]
    player.cooldowns[ART_IDS[1]] = player.opportunity + 2
    activity_id = uuid4()
    road = SimpleNamespace(
        resume=AsyncMock(
            return_value=SimpleNamespace(kind="combat", combat=combat, activity_id=activity_id)
        ),
        action=AsyncMock(),
    )
    dispatcher, bot = _dispatcher(road)

    await dispatcher.feed_raw_update(
        bot,
        callback_update(f"fight:{activity_id.hex}:{combat.version}:a2", update_id=5, actor=10),
    )

    road.action.assert_not_called()
    answers = _answers(bot)
    assert len(answers) == 1
    assert answers[0].show_alert is True
    assert "Quebra-Postura" in answers[0].text and "recarga" in answers[0].text


@pytest.mark.asyncio
async def test_available_art_and_basic_actions_still_reach_the_domain():
    combat = _combat()
    activity_id = uuid4()
    road = SimpleNamespace(
        resume=AsyncMock(
            return_value=SimpleNamespace(kind="combat", combat=combat, activity_id=activity_id)
        ),
        action=AsyncMock(return_value=None),
    )
    dispatcher, bot = _dispatcher(road)

    for update_id, action in enumerate(("a2", "attack", "defend"), start=10):
        await dispatcher.feed_raw_update(
            bot,
            callback_update(
                f"fight:{activity_id.hex}:{combat.version}:{action}",
                update_id=update_id,
                actor=10,
            ),
        )

    assert [call.args[3] for call in road.action.call_args_list] == ["a2", "attack", "defend"]
    assert all(answer.text is None for answer in _answers(bot))
