"""Telegram flows for Mercado, Loja Pessoal and Negociação (GDD v1.6.0 §28, §29)."""

from __future__ import annotations

from unittest.mock import AsyncMock

from aiogram import Bot, Dispatcher
from aiogram.methods import EditMessageText, GetMe, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage

from asterion.application.market import MarketService
from asterion.application.trades import TradeService
from asterion.bot.market_handlers import market_router
from asterion.bot.market_ui import (
    ERROR_FALLBACK,
    ERROR_MESSAGES,
    error_text,
    parse_ref,
    parse_whole,
    with_ref,
)
from tests.test_guilds_telegram import _message_update, callback_update


class _Client:
    def __init__(self, database, chat_id=None, topic_id=None, fail_community=False):
        self.market = MarketService(database[1], "ocaso")
        self.trades = TradeService(database[1], "ocaso")
        self.dispatcher = Dispatcher(disable_fsm=True)
        self.dispatcher.include_router(
            market_router(
                self.market,
                self.trades,
                {},
                community_chat_id=chat_id,
                community_topic_id=topic_id,
            )
        )
        self.bot = Bot("123456:local-test-token")
        self.update_id = 0
        self.ids = iter(range(5000, 6000))
        self.sent = []

        async def respond(_bot, method, **_kwargs):
            if isinstance(method, GetMe):
                return User(id=123456, is_bot=True, first_name="Asterion", username="asterion_bot")
            if isinstance(method, (SendMessage, EditMessageText)):
                chat = getattr(method, "chat_id", None)
                if isinstance(method, SendMessage):
                    if fail_community and chat == chat_id:
                        from aiogram.exceptions import TelegramBadRequest

                        raise TelegramBadRequest(method=method, message="chat not found")
                    self.sent.append(method)
                return TelegramMessage(
                    message_id=getattr(method, "message_id", None) or next(self.ids),
                    date=1,
                    chat=Chat(id=chat or 1, type="private"),
                    from_user=User(id=123456, is_bot=True, first_name="Asterion"),
                    text=method.text,
                )
            return True

        self.bot.session.make_request = AsyncMock(side_effect=respond)

    async def click(self, actor, data):
        self.update_id += 1
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, actor=actor, update_id=self.update_id)
        )
        return self._screen_of(actor)

    async def say(self, actor, text, reply_prompt=None):
        self.update_id += 1
        reply = None
        if reply_prompt is not None:
            reply = {
                "message_id": 700,
                "date": 1,
                "chat": {"id": actor, "type": "private"},
                "from": {"id": 123456, "is_bot": True, "first_name": "Asterion"},
                "text": reply_prompt,
            }
        await self.dispatcher.feed_raw_update(
            self.bot,
            _message_update(text, actor=actor, update_id=self.update_id, reply_to=reply),
        )
        return self._screen_of(actor)

    def _screen_of(self, actor):
        """The last screen shown to this player, skipping notices sent to the other one."""
        for call in reversed(self.bot.session.make_request.call_args_list):
            method = call.args[1]
            if isinstance(method, (SendMessage, EditMessageText)) and method.chat_id == actor:
                return method
        return None


def test_every_reference_round_trips():
    assert parse_ref(with_ref("Texto", "mkt:price:AbC-_d")) == ("mkt", "price", "AbC-_d")
    assert parse_ref("Mensagem qualquer") is None
    assert parse_ref(None) is None


def test_parse_whole_accepts_only_whole_numbers():
    assert parse_whole("1.000") == 1000
    assert parse_whole(" 15 ") == 15
    assert parse_whole("-3") is None
    assert parse_whole("1,5") is None
    assert parse_whole("9" * 20) is None


def test_every_known_error_has_a_message():
    assert error_text("not_a_code") == ERROR_FALLBACK
    assert all(message for message in ERROR_MESSAGES.values())




















