import html
import json
import re
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.methods import (
    EditMessageCaption,
    EditMessageMedia,
    EditMessageText,
    SendMessage,
    SendPhoto,
)
from aiogram.types import Chat, Message

from asterion.bot.creation_handlers import creation_router, present
from asterion.bot.creation_ui import (
    CLASS_CONTENT,
    RACE_CONTENT,
    CreationCallback,
    render,
)
from asterion.bot.prologue_ui import render_scene
from asterion.domain.class_resources import CLASS_RESOURCES
from asterion.domain.creation import CLASSES, PROLOGUE, RACES, Creation, navigate


def test_creation_catalog_covers_all_official_entities():
    assert set(RACE_CONTENT) == set(RACES)
    assert set(CLASS_CONTENT) == set(CLASSES)
    assert all(item["passive"]["name"] for item in RACE_CONTENT.values())
    assert all(len(item["paths"]) == 2 for item in CLASS_CONTENT.values())


@pytest.mark.parametrize(
    "step",
    ["name", "gender", "race", "class", "confirm", PROLOGUE]
    + [f"race:{race}" for race in RACES]
    + [f"class:{cls}" for cls in CLASSES],
)
def test_render_all_pages_with_telegram_limits_and_no_image_placeholders(step):
    screen = render(
        Creation(
            uuid4(),
            version=2_147_483_647,
            step=step,
            name="Luiken",
            gender="masculino",
            race="remanescente",
            character_class="errante",
        )
    )
    # O Telegram conta só os caracteres visíveis da legenda, sem as marcas HTML.
    visible = html.unescape(re.sub(r"<[^>]+>", "", screen.text))
    assert len(visible.encode("utf-16-le")) // 2 <= 1024
    assert "[Imagem" not in screen.text
    assert "Guilda" not in screen.text and "Aparência" not in screen.text
    if screen.keyboard:
        for row in screen.keyboard.inline_keyboard:
            for button in row:
                assert len(button.callback_data.encode()) <= 64
                if step != PROLOGUE:
                    data = CreationCallback.unpack(button.callback_data)
                    assert data.version == 2_147_483_647


def test_intro_comes_first_and_leads_to_the_name():
    state = Creation(uuid4(), step="intro")
    screen = render(state)
    assert screen.text.startswith("🔥 <b>Asterion, a Terra das Cinzas</b>\n\n<i>")
    assert "MMORPG" in screen.text and "Souls-like" in screen.text
    assert screen.text.count("<i>") == 3 and len(screen.text) <= 1024
    assert screen.image_key == "intro" and screen.fallback_image_key == "name"
    button = screen.keyboard.inline_keyboard[0][0]
    assert button.text == "⚔️ Começar Jornada"
    assert navigate(state, CreationCallback.unpack(button.callback_data).action).step == "name"
    assert navigate(replace(state, step="name"), "begin") is None


@pytest.mark.parametrize("step", ["race", "class"])
def test_race_and_class_lists_have_two_paragraphs(step):
    assert render(Creation(uuid4(), step=step)).text.count("<i>") == 2


def test_name_errors_and_confirmation_exact_copy():
    base = Creation(
        uuid4(),
        name="Luiken",
        gender="masculino",
        race="remanescente",
        character_class="errante",
    )
    assert "👤 <b>Nome</b>" in render(base).text
    format_screen = render(replace(base, error="format"))
    assert "👤 <b>Nome</b>" in format_screen.text
    assert "_Nome inválido" not in format_screen.text
    assert "<i>Nome inválido. Envie outro nome no chat." in format_screen.text
    assert (
        "<i>Nome inválido. Envie outro nome no chat. Utilize de 3 a 16 caracteres; apenas letras e "
        "espaços; sem números, símbolos ou nome repetido.</i>"
    ) in format_screen.text
    unavailable_screen = render(replace(base, error="unavailable", rejected_name="Luiken"))
    assert "👤 <b>Nome</b>" in unavailable_screen.text
    assert "<i>Nome indisponível. Digite outro nome no chat." in unavailable_screen.text
    assert "Envie no chat o nome desejado." not in unavailable_screen.text
    assert "Luiken" not in unavailable_screen.text
    assert "· Indisponível" not in unavailable_screen.text
    assert "Tente outro nome novamente" not in unavailable_screen.text
    assert unavailable_screen.keyboard is None
    assert "· Indisponível" not in unavailable_screen.text
    confirm = render(replace(base, step="confirm"))
    assert "📜 <b>Revisar Personagem</b>" in confirm.text
    assert [[button.text for button in row] for row in confirm.keyboard.inline_keyboard] == [
        ["✅ Confirmar"],
        ["↩️ Voltar"],
    ]
    assert "HP" not in confirm.text and "ATQ" not in confirm.text


@pytest.mark.parametrize("race", RACES)
@pytest.mark.parametrize("cls", CLASSES)
def test_confirmation_uses_selected_race_passive_and_class(race, cls):
    screen = render(
        Creation(
            uuid4(),
            step="confirm",
            name="Aster",
            gender="feminino",
            race=race,
            character_class=cls,
        )
    )
    assert (
        "Gênero, Raça e Classe não poderão ser alterados após a confirmação do personagem.</i>"
        in screen.text
    )
    assert CLASS_CONTENT[cls]["name"] in screen.text
    assert "👤 <b>Nome</b> · <code>Aster</code>" in screen.text
    assert "🎭 <b>Gênero</b> · <code>Feminino</code>" in screen.text
    assert "Passiva" not in screen.text
    assert (
        f"{RACE_CONTENT[race]['emoji']} <b>Raça</b> · <code>{RACE_CONTENT[race]['name']}</code>"
        in screen.text
    )
    assert f"⚜️ <b>Classe</b> · <code>{CLASS_CONTENT[cls]['name']}</code>" in screen.text
    assert "🧿" not in screen.text


def test_creation_layout_and_navigation_follow_contract():
    gender = render(Creation(uuid4(), step="gender"))
    assert [[button.text for button in row] for row in gender.keyboard.inline_keyboard] == [
        ["🚹 Masculino", "🚺 Feminino"],
        ["↩️ Retornar"],
    ]
    assert "🎭 <b>Gênero</b>" in gender.text
    assert "<i>Uma poça parada devolve o seu reflexo" in gender.text
    race = render(Creation(uuid4(), step="race"))
    assert [[button.text for button in row] for row in race.keyboard.inline_keyboard] == [
        ["🕯️ Remanescente"],
        ["🌘 Velado"],
        ["🌪️ Cinéreo"],
        ["🩸 Hemário"],
        ["☀️ Alvorano"],
        ["↩️ Retornar"],
    ]
    assert "🧿 <b>Raça</b>" in race.text
    assert "Identidade Flexível" not in race.text
    name = render(Creation(uuid4(), step="name"))
    assert name.keyboard is None


@pytest.mark.parametrize("race", RACES)
def test_race_detail_shows_title_flavor_and_passive_paragraph(race):
    data = RACE_CONTENT[race]
    screen = render(Creation(uuid4(), step=f"race:{race}"))
    assert f"{data['emoji']} <b>{data['name']}</b>" in screen.text
    assert "<i>" in screen.text
    assert (
        f"{data['passive']['emoji']} <b>{data['passive']['name']}</b> · <code>Passiva</code>"
        in screen.text
    )
    assert "🧭 Para quem é" not in screen.text
    assert [[b.text for b in row] for row in screen.keyboard.inline_keyboard] == [
        ["✅ Confirmar"],
        ["↩️ Retornar"],
    ]


@pytest.mark.parametrize("cls", CLASSES)
def test_class_detail_uses_future_paths_without_class_arts(cls):
    screen = render(Creation(uuid4(), step=f"class:{cls}"))
    assert f"{CLASS_CONTENT[cls]['emoji']} <b>{CLASS_CONTENT[cls]['name']}</b>" in screen.text
    assert "<i>" in screen.text
    assert "🎭 <b>Caminhos Futuros</b>" not in screen.text
    assert "🎴 Artes de Classe" not in screen.text
    assert "🧭 Para quem é" not in screen.text
    info = CLASS_RESOURCES[cls]
    assert f"{info.emoji} <b>{info.name}</b> · <code>Passiva</code>" in screen.text
    assert all(path["name"] in screen.text for path in CLASS_CONTENT[cls]["paths"])
    assert all(path["description"] in screen.text for path in CLASS_CONTENT[cls]["paths"])
    assert [[b.text for b in row] for row in screen.keyboard.inline_keyboard] == [
        ["✅ Confirmar"],
        ["↩️ Retornar"],
    ]


def test_class_list_back_goes_to_races_and_confirm_edit_buttons_return_to_confirm():
    class_list = render(Creation(uuid4(), step="class"))
    assert class_list.keyboard.inline_keyboard[-1][0].text == "↩️ Retornar"
    base = Creation(
        uuid4(), step="confirm", name="Aster", gender="feminino",
        race="velado", character_class="errante",
    )
    for action in ("name", "gender", "race", "class"):
        step = action
        edit = navigate(base, action)
        assert edit.step == step and edit.editing
        assert (edit.name, edit.gender, edit.race, edit.character_class) == (
            "Aster", "feminino", "velado", "errante",
        )
    edit = navigate(navigate(base, "gender"), "g0")
    assert edit.step == "confirm" and edit.gender == "masculino"
    assert navigate(navigate(base, "race"), "r2").step == "race:cinereo"
    done = navigate(navigate(base, "race"), "r2")
    done = navigate(done, "choose")
    assert done.step == "confirm" and done.race == "cinereo"
    done = navigate(navigate(navigate(base, "class"), "c2"), "choose")
    assert done.step == "confirm" and done.character_class == "vigia"


async def test_present_optional_media_text_only_and_message_edits():
    message = AsyncMock()
    message.photo = None
    screen = render(Creation(uuid4(), step="race"))
    await present(message, screen, {})
    message.answer.assert_awaited_once_with(
        screen.text,
        reply_markup=screen.keyboard,
        parse_mode="HTML",
    )
    assert not message.answer_photo.called
    await present(message, screen, {}, edit=True)
    message.edit_text.assert_awaited_once()
    await present(message, screen, {"race": "official-telegram-file-id"}, edit=True)
    message.edit_media.assert_awaited_once()
    media = message.edit_media.call_args.args[0]
    assert media.media == "official-telegram-file-id" and media.caption == screen.text


@pytest.mark.parametrize("reason", ["message to edit not found", "message can't be edited"])
async def test_uneditable_message_falls_back_without_losing_state(reason):
    message = AsyncMock()
    message.photo = None
    message.edit_text.side_effect = TelegramBadRequest(
        method=EditMessageText(text="x"),
        message=reason,
    )
    await present(message, render(Creation(uuid4(), step="race")), {}, edit=True)
    message.answer.assert_awaited_once()


async def test_unchanged_message_does_not_send_duplicate():
    message = AsyncMock()
    message.photo = None
    message.edit_text.side_effect = TelegramBadRequest(
        method=EditMessageText(text="x"),
        message="message is not modified",
    )
    await present(message, render(Creation(uuid4(), step="race")), {}, edit=True)
    assert not message.answer.called


async def test_missing_official_file_uses_text_fallback():
    message = AsyncMock()
    screen = render(Creation(uuid4()))
    await present(
        message,
        screen,
        {"name": "file:tests/__missing_official_image_for_fallback_test__.png"},
    )
    message.answer.assert_awaited_once()
    assert not message.answer_photo.called


@pytest.mark.parametrize("edit", [False, True])
async def test_unavailable_telegram_asset_uses_text_fallback(edit):
    message = AsyncMock()
    message.photo = None
    error = TelegramBadRequest(
        method=SendPhoto(chat_id=1, photo="unavailable-file-id"),
        message="wrong file identifier/HTTP URL specified",
    )
    message.edit_media.side_effect = error
    message.answer_photo.side_effect = error
    screen = render(Creation(uuid4()))
    await present(message, screen, {"name": "unavailable-file-id"}, edit=edit)
    message.answer.assert_awaited_once_with(
        screen.text,
        reply_markup=screen.keyboard,
        parse_mode=screen.parse_mode,
    )


def message_update(text, update_id=1, actor=10, chat_type="private"):
    return {
        "update_id": update_id,
        "message": {
            "message_id": 100,
            "date": 1,
            "from": {"id": actor, "is_bot": False, "first_name": "Player"},
            "chat": {"id": actor, "type": chat_type},
            "text": text,
            "entities": [{"type": "bot_command", "offset": 0, "length": 6}]
            if text == "/start"
            else [],
        },
    }


def callback_update(data, update_id=2, actor=10):
    message = message_update("bot screen", actor=actor)["message"]
    message["from"] = {"id": 123456, "is_bot": True, "first_name": "Asterion"}
    return {
        "update_id": update_id,
        "callback_query": {
            "id": str(update_id),
            "from": {"id": actor, "is_bot": False, "first_name": "P"},
            "chat_instance": "device-independent",
            "data": data,
            "message": message,
        },
    }


SENT_MESSAGE_ID = 555


def _message(chat_id: int, message_id: int) -> Message:
    return Message(
        message_id=message_id,
        date=datetime(2026, 11, 22, tzinfo=UTC),
        chat=Chat(id=chat_id, type="private"),
    )


def _fake_telegram(bot, method, timeout=None):
    """Telegram replies: sends and edits return a Message, other methods True."""
    if isinstance(method, (SendMessage, SendPhoto)):
        return _message(method.chat_id, SENT_MESSAGE_ID)
    if isinstance(method, (EditMessageText, EditMessageCaption, EditMessageMedia)):
        return _message(method.chat_id, method.message_id)
    return True


@pytest.fixture
def telegram():
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(side_effect=_fake_telegram)
    return bot


def _methods(telegram):
    return [c.args[1] for c in telegram.session.make_request.call_args_list if len(c.args) > 1]


def _sends(telegram):
    return [m for m in _methods(telegram) if isinstance(m, (SendMessage, SendPhoto))]


def _texts(telegram):
    return [
        text
        for m in _methods(telegram)
        for text in (getattr(m, "text", None), getattr(m, "caption", None))
        if text
    ]


async def test_real_dispatcher_uses_sender_and_backend_state(telegram):
    service = AsyncMock()
    state = Creation(uuid4())
    service.start.return_value = state
    service.name.return_value = replace(state, step="race")
    service.callback.return_value = replace(state, step="race:remanescente")
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(creation_router(service, {}))
    await dispatcher.feed_raw_update(telegram, message_update("/start"))
    service.start.assert_awaited_once_with(10)
    await dispatcher.feed_raw_update(telegram, message_update("Luiken", 2))
    service.name.assert_awaited_once_with(10, "Luiken", 2)
    data = CreationCallback(draft=state.id.hex, version=7, action="r0").pack()
    await dispatcher.feed_raw_update(telegram, callback_update(data))
    service.callback.assert_awaited_once_with(10, state.id, 7, "r0")
    service.reset_mock()
    await dispatcher.feed_raw_update(telegram, message_update("/start", chat_type="group"))
    assert not service.start.called
    for malformed in ("cc:broken", "cc:no-uuid:1:r0", "cc:bad:negative:r0"):
        await dispatcher.feed_raw_update(telegram, callback_update(malformed))
    assert not service.callback.called


UNAVAILABLE_INSTRUCTION = (
    "<i>Nome indisponível. Digite outro nome no chat. Utilize de 3 a 16 caracteres; apenas "
    "letras e espaços; sem números, símbolos ou nome repetido.</i>"
)
IMAGES = {"name": "official-telegram-file-id"}


async def test_unavailable_name_edits_existing_screen_in_place(telegram):
    service = AsyncMock()
    state = Creation(
        uuid4(), step="name", error="unavailable", rejected_name="Pedro", screen_message_id=321
    )
    service.name.return_value = state
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(creation_router(service, IMAGES))

    await dispatcher.feed_raw_update(telegram, message_update("Pedro", 2))

    edits = [m for m in _methods(telegram) if isinstance(m, EditMessageMedia)]
    assert len(edits) == 1
    # Same message, same photo; only the caption changes.
    assert edits[0].message_id == 321 and edits[0].chat_id == 10
    assert edits[0].media.media == "official-telegram-file-id"
    caption = edits[0].media.caption
    assert caption == render(state).text
    assert caption.splitlines()[-1] == UNAVAILABLE_INSTRUCTION
    # No second message, and nothing from the rejected name or internal reason.
    assert _sends(telegram) == []
    assert not any(isinstance(m, EditMessageText) for m in _methods(telegram))
    assert not any("Pedro" in t or "Luiken" in t for t in _texts(telegram))
    assert not any("· Indisponível" in t for t in _texts(telegram))
    assert not any("Tente outro nome" in t for t in _texts(telegram))
    # Still on the name step, so the player can send another name.
    assert state.step == "name"
    service.remember_screen.assert_not_called()


async def test_valid_name_after_unavailable_continues_without_old_error(telegram):
    service = AsyncMock()
    draft = uuid4()
    rejected = Creation(
        draft, step="name", error="unavailable", rejected_name="Pedro", screen_message_id=321
    )
    accepted = Creation(draft, step="gender", name="Aster", screen_message_id=321)
    service.name.side_effect = [rejected, accepted]
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(creation_router(service, IMAGES))

    await dispatcher.feed_raw_update(telegram, message_update("Pedro", 2))
    assert len([m for m in _methods(telegram) if isinstance(m, EditMessageMedia)]) == 1
    assert _sends(telegram) == []

    await dispatcher.feed_raw_update(telegram, message_update("Aster", 3))

    # Normal flow: the gender screen is sent as a new message, without the error.
    sent = _sends(telegram)
    assert len(sent) == 1
    assert sent[0].text == render(accepted).text  # gender has no image in IMAGES
    assert UNAVAILABLE_INSTRUCTION not in sent[0].text
    assert len([m for m in _methods(telegram) if isinstance(m, EditMessageMedia)]) == 1
    # The new screen becomes the one the bot edits from now on.
    service.remember_screen.assert_awaited_once_with(10, draft, SENT_MESSAGE_ID)


async def test_format_error_still_sends_new_screen_unchanged(telegram):
    service = AsyncMock()
    draft = uuid4()
    state = Creation(draft, step="name", error="format", screen_message_id=321)
    service.name.return_value = state
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(creation_router(service, IMAGES))

    await dispatcher.feed_raw_update(telegram, message_update("a!", 2))

    assert not any(isinstance(m, EditMessageMedia) for m in _methods(telegram))
    assert len(_sends(telegram)) == 1
    assert _sends(telegram)[0].caption == render(state).text
    assert "<i>Nome inválido. Envie outro nome no chat." in _sends(telegram)[0].caption
    service.remember_screen.assert_awaited_once_with(10, draft, SENT_MESSAGE_ID)


async def test_unavailable_name_falls_back_to_new_screen_when_old_message_is_gone(telegram):
    def gone(bot, method, timeout=None):
        if isinstance(method, EditMessageMedia):
            raise TelegramBadRequest(method=method, message="message to edit not found")
        return _fake_telegram(bot, method, timeout)

    telegram.session.make_request.side_effect = gone
    service = AsyncMock()
    draft = uuid4()
    state = Creation(
        draft, step="name", error="unavailable", rejected_name="Pedro", screen_message_id=321
    )
    service.name.return_value = state
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(creation_router(service, IMAGES))

    await dispatcher.feed_raw_update(telegram, message_update("Pedro", 2))

    sent = _sends(telegram)
    assert len(sent) == 1
    assert isinstance(sent[0], SendPhoto)
    assert sent[0].caption.splitlines()[-1] == UNAVAILABLE_INSTRUCTION
    service.remember_screen.assert_awaited_once_with(10, draft, SENT_MESSAGE_ID)



async def test_dispatcher_start_restores_each_persistent_screen(service, telegram):
    from tests.test_creation_persistence import click

    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(creation_router(service, {}))
    state = await service.start(10)
    for action in (None, "name-input", "g1", "r2", "choose", "c3", "choose", "confirm"):
        if action == "name-input":
            state = await service.name(10, "Luiken", 1)
        elif action:
            state = await click(service, 10, state, action)
        telegram.session.make_request.reset_mock()
        await dispatcher.feed_raw_update(telegram, message_update("/start"))
        sent = telegram.session.make_request.call_args.args[1]
        assert sent.text == render(state).text
    assert state.step == PROLOGUE


async def test_telegram_failure_after_commit_is_recoverable(service, telegram):
    from tests.test_creation_persistence import ready

    state = await ready(service, 10)
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(creation_router(service, {}))
    data = CreationCallback(draft=state.id.hex, version=state.version, action="confirm").pack()
    telegram.session.make_request.side_effect = TelegramForbiddenError(
        method=EditMessageText(text="x"),
        message="bot blocked",
    )
    with pytest.raises(TelegramForbiddenError):
        await dispatcher.feed_raw_update(telegram, callback_update(data))
    # Após a confirmação o rascunho vira o personagem, com outro ID: a semente da cena é esse ID.
    prologue_state = await service.start(10)
    assert prologue_state.step == PROLOGUE
    telegram.session.make_request.side_effect = None
    await dispatcher.feed_raw_update(telegram, message_update("/start"))
    assert telegram.session.make_request.call_args.args[1].text == render_scene(
        "cinzas", seed=prologue_state.id.hex
    ).text


def test_packaged_copy_is_valid_json():
    catalog = json.loads(
        Path("src/asterion/bot/creation_catalog.json").read_text(encoding="utf-8")
    )
    assert set(catalog["races"]) == set(RACES)
    assert set(catalog["classes"]) == set(CLASSES)
