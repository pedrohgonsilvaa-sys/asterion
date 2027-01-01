from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from aiogram import Bot, Dispatcher, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.methods import AnswerCallbackQuery
from aiogram.types import (
    CallbackQuery,
    Chat,
    Message,
    Update,
    User,
)

from asterion.bot.combat_timer import CombatTicker
from asterion.bot.creation_handlers import _present
from asterion.bot.creation_ui import Screen
from asterion.bot.refresh import (
    _VIEW_CALLBACK,
    REFRESH_CALLBACK,
    SHORTCUTS,
    CommandTapMiddleware,
    LastViewMiddleware,
    refresh_router,
)


def _calm() -> AsyncMock:
    return AsyncMock(return_value=None)


def test_only_view_callbacks_are_replayed():
    for view in ("menu:back", "guild:root", "exp:hub", "belt:root:1", "pvp:ref"):
        assert _VIEW_CALLBACK.match(view)
    for action in ("road:pvpve:prey:" + "0" * 32, "tdo:explore:back", "trd:add", "exp:go"):
        assert not _VIEW_CALLBACK.match(action)


async def test_tap_reopens_the_last_view_and_never_repeats_an_action():
    road = SimpleNamespace(resume=AsyncMock(return_value=None))
    bot = Bot(token="1:test")
    dispatcher = Dispatcher(disable_fsm=True)
    views = LastViewMiddleware()
    dispatcher.callback_query.outer_middleware(views)
    dispatcher.include_router(refresh_router(dispatcher, views, road, {}, _calm()))
    seen: list[str] = []
    router = Router()

    @router.callback_query()
    async def screen(query: CallbackQuery) -> None:
        seen.append(query.data)

    @router.message()
    async def menu(message: Message) -> None:
        seen.append(message.text)

    dispatcher.include_router(router)
    user = User(id=7, is_bot=False, first_name="a")
    message = Message(
        message_id=1, date=datetime.now(UTC), chat=Chat(id=7, type="private"), text="t"
    )

    async def tap(data: str) -> None:
        query = CallbackQuery(
            id="1", from_user=user, chat_instance="c", data=data, message=message
        )
        await dispatcher.feed_update(bot, Update(update_id=1, callback_query=query))

    with patch.object(CallbackQuery, "answer", AsyncMock()):
        await tap("guild:root")
        await tap(REFRESH_CALLBACK)
        assert seen == ["guild:root", "guild:root"]
        seen.clear()
        await tap("trd:add")
        await tap(REFRESH_CALLBACK)
    assert seen == ["trd:add", "/menu"]
    await bot.session.close()


async def test_live_screen_survives_a_failed_read():
    calls: list[int] = []

    async def refresh():
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("banco indisponível")
        return None

    async def sleep(_seconds: float) -> None:
        return None

    await CombatTicker(sleep=sleep).watch(None, 1, 1, refresh, refresh)
    assert len(calls) == 2


async def test_blue_menu_commands_act_like_the_main_menu_buttons():
    road = SimpleNamespace(resume=AsyncMock(return_value=None))
    bot = Bot(token="1:test")
    dispatcher = Dispatcher(disable_fsm=True)
    views = LastViewMiddleware()
    dispatcher.callback_query.outer_middleware(views)
    dispatcher.include_router(refresh_router(dispatcher, views, road, {}, _calm()))
    seen: list[str] = []
    router = Router()

    @router.callback_query()
    async def screen(query: CallbackQuery) -> None:
        seen.append(query.data)

    @router.message()
    async def menu(message: Message) -> None:
        seen.append(message.text)

    dispatcher.include_router(router)
    user = User(id=7, is_bot=False, first_name="a")

    async def send(text: str) -> None:
        message = Message(
            message_id=1,
            date=datetime.now(UTC),
            chat=Chat(id=7, type="private"),
            from_user=user,
            text=text,
        )
        await dispatcher.feed_update(bot, Update(update_id=1, message=message))

    for command in SHORTCUTS:
        await send(f"/{command}")
    assert seen == list(SHORTCUTS.values())
    seen.clear()
    await send("/guilda")
    await send("/atualizar")
    assert seen == ["guild:root", "guild:root"]
    seen.clear()
    await send("oi")
    await send("/atualizar")
    assert seen == ["oi", "/menu"]
    await bot.session.close()


async def test_blue_menu_never_leaves_a_fight():
    road = SimpleNamespace(resume=AsyncMock(return_value=None))
    bot = Bot(token="1:test")
    seen: list[str] = []
    user = User(id=7, is_bot=False, first_name="a")

    for kind, expected in (("activity", "/menu"), ("flagelo", "flg:fight")):
        dispatcher = Dispatcher(disable_fsm=True)
        views = LastViewMiddleware()
        fight = AsyncMock(return_value=kind)
        dispatcher.include_router(refresh_router(dispatcher, views, road, {}, fight))
        router = Router()

        @router.callback_query()
        async def screen(query: CallbackQuery) -> None:
            seen.append(query.data)

        @router.message()
        async def menu(message: Message) -> None:
            seen.append(message.text)

        dispatcher.include_router(router)
        seen.clear()
        for command in (*SHORTCUTS, "atualizar"):
            message = Message(
                message_id=1,
                date=datetime.now(UTC),
                chat=Chat(id=7, type="private"),
                from_user=user,
                text=f"/{command}",
            )
            await dispatcher.feed_update(bot, Update(update_id=1, message=message))
        assert seen == [expected] * (len(SHORTCUTS) + 1)
    await bot.session.close()


async def test_command_tap_popup_becomes_a_message():
    bot = MagicMock()
    bot.send_message = AsyncMock()
    make_request = AsyncMock()
    middleware = CommandTapMiddleware(LastViewMiddleware())

    popup = AnswerCallbackQuery(callback_query_id="cmd:7:1", text="Aviso", show_alert=True)
    assert await middleware(make_request, bot, popup) is True

    make_request.assert_not_awaited()
    bot.send_message.assert_awaited_once_with(7, "Aviso", parse_mode=None)


async def test_shortcut_screen_with_art_is_sent_as_new_message():
    """A mensagem do atalho é do jogador: o Telegram não deixa trocar a mídia dela."""
    refused = TelegramBadRequest(
        method=MagicMock(), message="Bad Request: message media can't be edited"
    )
    message = MagicMock(photo=None, chat=Chat(id=7, type="private"), message_id=1)
    message.edit_media = AsyncMock(side_effect=refused)
    message.answer_photo = AsyncMock(return_value=MagicMock(message_id=2, photo=[]))

    with patch(
        "asterion.bot.creation_handlers._screen_media",
        AsyncMock(return_value=("file-id", None, None)),
    ):
        assert await _present(message, Screen("t", "menu", None), {}, edit=True) == 2

    message.answer_photo.assert_awaited_once()
