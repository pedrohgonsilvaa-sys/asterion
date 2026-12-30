from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from aiogram import Bot, Dispatcher, Router
from aiogram.types import (
    CallbackQuery,
    Chat,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    Update,
    User,
)

from asterion.bot.combat_timer import CombatTicker
from asterion.bot.refresh import (
    _VIEW_CALLBACK,
    REFRESH_CALLBACK,
    LastViewMiddleware,
    refresh_router,
    with_refresh,
)


def _markup(*labels: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=text, callback_data="x")] for text in labels]
    )


def test_refresh_is_the_last_row_and_is_not_duplicated():
    done = with_refresh(_markup("↩️ Retornar", "🏠 Menu Principal"))
    assert done.inline_keyboard[-1][0].callback_data == REFRESH_CALLBACK
    assert with_refresh(done) == done
    own = with_refresh(_markup("Atualizar"))
    assert [[b.text for b in row] for row in own.inline_keyboard] == [["🔄 Atualizar"]]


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
    dispatcher.include_router(refresh_router(dispatcher, views, road, {}))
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
