"""Botão do próximo evento de horário fixo, no menu principal (horário de Brasília)."""

from __future__ import annotations

from datetime import datetime

from aiogram.types import InlineKeyboardButton

from asterion.domain.arena import ARENA_TIMEZONE
from asterion.domain.proximo_evento import EventoProximo, proximo_evento

# Botão de evento fechado: a resposta é um aviso na tela (ver proximo_evento_handlers).
EVENTO_FECHADO_CALLBACK = "evt:closed"


def texto_botao(evento: EventoProximo) -> str:
    emoji = "🟢" if evento.aberto else "🔴"
    inicio = evento.inicio.astimezone(ARENA_TIMEZONE).strftime("%H:%M")
    if evento.fim is None:
        return f"{emoji} {evento.nome}, {inicio}"
    fim = evento.fim.astimezone(ARENA_TIMEZONE).strftime("%H:%M")
    return f"{emoji} {evento.nome}, {inicio} às {fim}"


def botao_proximo_evento(now: datetime) -> InlineKeyboardButton:
    evento = proximo_evento(now)
    callback = evento.destino if evento.aberto and evento.destino else EVENTO_FECHADO_CALLBACK
    return InlineKeyboardButton(text=texto_botao(evento), callback_data=callback)
