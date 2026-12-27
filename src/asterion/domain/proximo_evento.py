"""Próximo evento de horário fixo para o botão do menu principal.

Só horários de Brasília (America/Sao_Paulo). Eventos com horário fixo:

- Arena da Vigília: todo dia, em ``ARENA_WINDOWS``.
- Ruptura do Véu: terça, quinta e sábado, em ``SCHEDULE_TIMES``; dura ``DEADLINE``.

Os eventos não se sobrepõem, então sempre há um evento só para mostrar.
Funções puras: não falam com o banco nem com o Telegram.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta

from asterion.domain.arena import ARENA_TIMEZONE, ARENA_WINDOWS
from asterion.domain.world_events import DEADLINE, SCHEDULE_TIMES, SCHEDULE_WEEKDAYS


@dataclass(frozen=True)
class EventoProximo:
    nome: str
    inicio: datetime
    fim: datetime
    destino: str  # callback_data da tela do evento
    aberto: bool


def _ocorrencias(local: datetime) -> list[tuple[str, datetime, datetime, str]]:
    ocorrencias: list[tuple[str, datetime, datetime, str]] = []
    for deslocamento in range(-1, 8):
        dia = (local + timedelta(days=deslocamento)).date()
        for hora_ini, hora_fim in ARENA_WINDOWS:
            ini = datetime.combine(dia, hora_ini, ARENA_TIMEZONE)
            fim = datetime.combine(dia, hora_fim, ARENA_TIMEZONE)
            ocorrencias.append(("Arena da Vigília", ini, fim, "pvp:hub"))
        if dia.weekday() in SCHEDULE_WEEKDAYS:
            for hora in SCHEDULE_TIMES:
                ini = datetime.combine(dia, hora, ARENA_TIMEZONE)
                ocorrencias.append(("Ruptura do Véu", ini, ini + DEADLINE, "wev:hub"))
    return ocorrencias


def proximo_evento(now: datetime) -> EventoProximo:
    """Evento aberto agora; se nenhum, o próximo a começar."""
    local = now.astimezone(ARENA_TIMEZONE)
    ocorrencias = _ocorrencias(local)
    abertos = sorted(o for o in ocorrencias if o[1] <= local < o[2])
    if abertos:
        nome, ini, fim, destino = abertos[0]
        return EventoProximo(nome, ini, fim, destino, aberto=True)
    futuros = sorted(o for o in ocorrencias if o[1] > local)
    nome, ini, fim, destino = futuros[0]
    return EventoProximo(nome, ini, fim, destino, aberto=False)
