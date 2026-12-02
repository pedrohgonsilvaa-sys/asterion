"""Telegram flows for Vínculos, Benefícios and Comunidade (GDD v1.6.0 §31, §32)."""

from __future__ import annotations

from aiogram.methods import EditMessageText, SendMessage

from asterion.bot.benefits_ui import render_community
from tests.test_guilds_telegram import _message_update, callback_update

_CHAT = -100555
_TOPIC = 77


class _Client:

    async def click(self, actor, data):
        self.update_id += 1
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, actor=actor, update_id=self.update_id)
        )
        return self.last(actor)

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
            self.bot, _message_update(text, actor=actor, update_id=self.update_id, reply_to=reply)
        )
        return self.last(actor)

    def last(self, actor):
        for call in reversed(self.bot.session.make_request.call_args_list):
            method = call.args[1]
            if isinstance(method, (SendMessage, EditMessageText)) and method.chat_id == actor:
                return method
        return None

    def alerts(self):
        return [
            call.args[1].text
            for call in self.bot.session.make_request.call_args_list
            if type(call.args[1]).__name__ == "AnswerCallbackQuery" and call.args[1].text
        ]


def _labels(screen):
    return {button.text for row in screen.reply_markup.inline_keyboard for button in row}


























def test_community_without_link_says_so():
    assert "não foi configurado" in render_community(None).text
