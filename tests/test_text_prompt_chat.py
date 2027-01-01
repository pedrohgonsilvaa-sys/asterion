"""O pedido de texto só aceita resposta na conversa em que foi aberto."""

from datetime import UTC, datetime

import pytest
from aiogram.types import Chat, Message, User

from asterion.bot.text_prompt import PROMPTS, HasPrompt

ACTOR = 987_654
GROUP = -100_123


def _message(chat_id: int, chat_type: str) -> Message:
    return Message(
        message_id=10,
        date=datetime.now(UTC),
        chat=Chat(id=chat_id, type=chat_type),
        from_user=User(id=ACTOR, is_bot=False, first_name="x"),
        text="Nome",
    )


@pytest.mark.asyncio
async def test_group_message_does_not_answer_private_prompt():
    PROMPTS.open(ACTOR, "so:search", _message(ACTOR, "private"))
    try:
        assert await HasPrompt("so:search")(_message(GROUP, "supergroup")) is False
        # O pedido continua aberto no privado.
        assert await HasPrompt("so:search")(_message(ACTOR, "private"))
    finally:
        PROMPTS.close(ACTOR)
