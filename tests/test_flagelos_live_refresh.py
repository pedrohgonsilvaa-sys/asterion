"""O combate do Flagelo se redesenha sozinho quando a rodada muda (sem tocar em Atualizar)."""

import asyncio
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

from asterion.application.flagelos import CombatScreen, FlageloError
from asterion.bot import combat_timer
from asterion.bot.flagelo_handlers import _combat_timer


class _Service:
    """Serviço falso: devolve a próxima visão da lista a cada leitura."""

    def __init__(self, views):
        self.views = list(views)

    async def combat_screen(self, actor):
        if not self.views:
            raise FlageloError("not_in_combat")  # o serviço real também levanta isto ao sair
        return self.views.pop(0)

    async def names(self, ids):
        return {}

    async def outcome(self, actor, event_id=None):
        return None  # saiu por vontade própria: não há tela de fim de luta


def _view(round_number, **overrides) -> CombatScreen:
    view = CombatScreen(
        uuid4(),
        "Varkhenn, o Flagelo das Cinzas",
        round_number,
        10,
        1_000,
        2_640,
        "Ana",
        400,
        500,
        ((1, "Impacto Resoluto"),),
        False,
        False,
        None,
        (),
        1,
        personal_turn=round_number,
    )
    return replace(view, **overrides)


def test_round_change_redraws_the_combat_message_without_a_button_press():
    async def scenario():
        event_id = uuid4()
        views = [_view(1, event_id=event_id), _view(2, event_id=event_id)]
        service = _Service(views)
        refresh_factory = _combat_timer(service)
        refresh, expire = refresh_factory(SimpleNamespace(chat=SimpleNamespace(id=5)), event_id)

        bot = SimpleNamespace(
            edit_message_caption=AsyncMock(return_value=True),
            edit_message_text=AsyncMock(return_value=True),
        )

        async def no_wait(seconds):
            return None

        ticker = combat_timer.CombatTicker(sleep=no_wait)
        # Lê a rodada 1, espera o prazo, lê a rodada 2 e para (sem mais visões).
        await ticker._run(bot, 5, 99, refresh, expire, redraw_first=False)
        return bot

    bot = asyncio.run(scenario())
    edits = bot.edit_message_caption.await_args_list + bot.edit_message_text.await_args_list
    assert edits, "a mensagem não foi redesenhada sozinha"
    assert "Turno 2" in edits[-1].kwargs["caption" if "caption" in edits[-1].kwargs else "text"]
