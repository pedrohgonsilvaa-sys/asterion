import asyncio
from unittest.mock import AsyncMock, MagicMock

from aiogram import Bot, Dispatcher
from aiogram.methods import SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage

from asterion.application.groups import GroupService
from asterion.bot.groups_handlers import groups_router
from asterion.bot.groups_ui import revision36
from asterion.bot.invite_notices import send_answer_notice
from tests.test_creation_ui import callback_update
from tests.test_groups import _seed_characters


async def test_answer_notice_is_sent_and_then_deleted():
    bot = MagicMock()
    bot.send_message = AsyncMock(return_value=MagicMock(message_id=77))
    bot.delete_message = AsyncMock(return_value=True)

    await send_answer_notice(bot, 555, "✅ Bravo aceitou seu convite para o Grupo.", seconds=0)
    await asyncio.sleep(0.05)

    bot.send_message.assert_awaited_once()
    assert bot.send_message.await_args.args[0] == 555
    bot.delete_message.assert_awaited_once_with(555, 77)


async def test_answer_notice_skips_missing_telegram_id():
    bot = MagicMock()
    bot.send_message = AsyncMock()
    await send_answer_notice(bot, None, "texto")
    bot.send_message.assert_not_awaited()


async def test_group_accept_notifies_inviter_with_invitee_name(database):
    actors = await _seed_characters(database)
    inviter = actors["Alpha"]
    invitee = actors["Bravo"]
    sessions = database[1]
    service = GroupService(sessions, "ocaso")
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(groups_router(service, {}))
    bot = Bot("123456:local-test-token")
    sent: list[SendMessage] = []

    async def telegram_response(_bot, method, **_kwargs):
        if isinstance(method, SendMessage):
            sent.append(method)
            return TelegramMessage(
                message_id=len(sent),
                date=1,
                chat=Chat(id=method.chat_id, type="private"),
                from_user=User(id=123456, is_bot=True, first_name="Asterion"),
                text=method.text,
            )
        return True

    bot.session.make_request = AsyncMock(side_effect=telegram_response)

    group = await service.open_group(inviter)
    invite = await service.invite(inviter, "Bravo", expected_group_revision=group.revision)
    data = f"group:invite:a:{invite.invite_id.hex}:{revision36(invite.revision)}"
    await dispatcher.feed_raw_update(bot, callback_update(data, actor=invitee, update_id=9))

    answers = [m for m in sent if m.chat_id == inviter]
    assert any("Bravo aceitou seu convite para o Grupo." in m.text for m in answers)
