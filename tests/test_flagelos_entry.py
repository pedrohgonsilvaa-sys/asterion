"""Acesso do jogador ao hub de O Despertar dos Flagelos pelo Dispatcher real do aiogram.

Cobre a entrada player-facing (Aventura → Eventos Mundiais → hub, deep link
``/start flagelo``) com os roteadores na mesma ordem do ``runtime``: o roteador do Flagelo
fica antes do ``creation_router``, cujo ``/start`` genérico abre o Menu Principal.
Abrir o hub só lê o estado: não grava contribuição, não cria participante nem rodada.
"""

from __future__ import annotations

from aiogram.methods import EditMessageText, SendMessage
from sqlalchemy import func, select

from asterion.bot.world_ui import refuge_menu_keyboard
from asterion.infrastructure.db.models import (
    FlageloContribution,
    FlageloEvent,
    FlageloParticipant,
    FlageloRegionProgress,
    FlageloRound,
)
from tests.test_character_surfaces_telegram import _message_update
from tests.test_creation_ui import callback_update


class _Client:
    """Mesma ordem do ``runtime``: Véu, Flagelo e, por último, o ``/start`` da criação."""


    def _screen(self):
        for call in reversed(self.bot.session.make_request.call_args_list):
            method = call.args[1]
            if isinstance(method, (SendMessage, EditMessageText)):
                return method
        raise AssertionError("Telegram did not receive a screen")

    async def click(self, actor, data):
        self.update_id += 1
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, update_id=self.update_id, actor=actor)
        )
        return self._screen()

    async def say(self, actor, text):
        self.update_id += 1
        await self.dispatcher.feed_raw_update(
            self.bot, _message_update(text, actor=actor, update_id=self.update_id)
        )
        return self._screen()


def _callbacks(screen) -> list[str]:
    return [b.callback_data for row in screen.reply_markup.inline_keyboard for b in row]


def _labels(screen) -> list[str]:
    return [b.text for row in screen.reply_markup.inline_keyboard for b in row]


async def _snapshot(database):
    """Tudo que uma contribuição, um spawn ou uma entrada em combate alteraria."""
    async with database[1]() as session:
        bars = (
            await session.execute(
                select(
                    FlageloRegionProgress.region_id,
                    FlageloRegionProgress.current_points,
                    FlageloRegionProgress.active_flagelo_id,
                ).order_by(FlageloRegionProgress.region_id)
            )
        ).all()
        counts = []
        for model in (FlageloContribution, FlageloEvent, FlageloParticipant, FlageloRound):
            counts.append(await session.scalar(select(func.count()).select_from(model)))
        return tuple(bars), tuple(counts)




def test_main_menu_events_button_opens_the_world_events_screen():
    keyboard = refuge_menu_keyboard(gift_available=False).inline_keyboard
    assert "wev:hub" in [b.callback_data for row in keyboard for b in row]






