"""Aviso do botão do próximo evento quando o evento está fechado (horário de Brasília)."""

from __future__ import annotations

from datetime import UTC, datetime

from aiogram import F, Router
from aiogram.types import CallbackQuery

from asterion.bot.proximo_evento_ui import EVENTO_FECHADO_CALLBACK
from asterion.domain.arena import ARENA_TIMEZONE
from asterion.domain.proximo_evento import proximo_evento


def proximo_evento_router() -> Router:
    router = Router(name="proximo_evento")

    @router.callback_query(F.data == EVENTO_FECHADO_CALLBACK)
    async def closed(query: CallbackQuery) -> None:
        """Botão antigo (menu aberto antes) ou evento que abriu depois do menu."""
        evento = proximo_evento(datetime.now(UTC))
        if evento.aberto:
            await query.answer(
                "O evento já está aberto. Abra o menu de novo para entrar.", show_alert=True
            )
            return
        inicio = evento.inicio.astimezone(ARENA_TIMEZONE).strftime("%H:%M")
        await query.answer(
            f"{evento.nome} ainda não começou. Começa às {inicio} (horário de Brasília).",
            show_alert=True,
        )

    return router
