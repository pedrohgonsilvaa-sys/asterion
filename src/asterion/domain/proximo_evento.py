"""Próximo evento de horário fixo para o botão do menu principal.

Horários de Brasília. Eventos com início:

- Arena da Vigília: todo dia, em ``ARENA_WINDOWS`` (com fim).
- Ruptura do Véu: terça, quinta e sábado, em ``SCHEDULE_TIMES``; dura ``DEADLINE``.
- Expedição: segunda, 18h (só início; a duração de 72 h não entra no botão).
- Juramento: sexta, 18h (só início; a janela de 48 h não entra no botão).
- Batalha de Guildas: quarta e domingo, 21h, dura 2 h no botão (``BATALHA_DURACAO``).

Eventos sem fim aparecem só com o horário de início, como 🔴. Depois que começam,
saem do botão e o próximo aparece. Assim nunca há dois eventos ao mesmo tempo.
Funções puras: não falam com o banco nem com o Telegram.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta

from asterion.domain.arena import ARENA_TIMEZONE, ARENA_WINDOWS
from asterion.domain.expeditions import EXPEDITION_TIMEZONE
from asterion.domain.expeditions import START_TIME as EXPEDITION_START
from asterion.domain.expeditions import START_WEEKDAY as EXPEDITION_WEEKDAY
from asterion.domain.guild_battle import (
    BATTLE_START_TIME,
    BATTLE_WEEKDAYS,
    GUILD_BATTLE_TIMEZONE,
)
from asterion.domain.oaths import OATH_TIMEZONE, OPENING_TIME, OPENING_WEEKDAY
from asterion.domain.world_events import DEADLINE, SCHEDULE_TIMES, SCHEDULE_WEEKDAYS

# Duração da Batalha de Guildas só para o botão (decisão do autor, 2026-12-26).
BATALHA_DURACAO = timedelta(hours=2)


@dataclass(frozen=True)
class EventoProximo:
    nome: str
    inicio: datetime
    fim: datetime | None  # None: só horário de início
    destino: str | None  # callback_data da tela do evento; None se só início
    aberto: bool


def _ocorrencias(local: datetime) -> list[EventoProximo]:
    ocorrencias: list[EventoProximo] = []
    for deslocamento in range(-1, 8):
        dia = (local + timedelta(days=deslocamento)).date()
        for hora_ini, hora_fim in ARENA_WINDOWS:
            ini = datetime.combine(dia, hora_ini, ARENA_TIMEZONE)
            fim = datetime.combine(dia, hora_fim, ARENA_TIMEZONE)
            ocorrencias.append(EventoProximo("Arena da Vigília", ini, fim, "pvp:hub", False))
        if dia.weekday() in SCHEDULE_WEEKDAYS:
            for hora in SCHEDULE_TIMES:
                ini = datetime.combine(dia, hora, ARENA_TIMEZONE)
                ocorrencias.append(
                    EventoProximo("Ruptura do Véu", ini, ini + DEADLINE, "wev:hub", False)
                )
        if dia.weekday() == EXPEDITION_WEEKDAY:
            ini = datetime.combine(dia, EXPEDITION_START, EXPEDITION_TIMEZONE)
            ocorrencias.append(EventoProximo("Expedição", ini, None, None, False))
        if dia.weekday() == OPENING_WEEKDAY:
            ini = datetime.combine(dia, OPENING_TIME, OATH_TIMEZONE)
            ocorrencias.append(EventoProximo("Juramento", ini, None, None, False))
        if dia.weekday() in BATTLE_WEEKDAYS:
            # Decisão do autor (2026-12-26): a Batalha de Guildas dura 2 horas no botão.
            ini = datetime.combine(dia, BATTLE_START_TIME, GUILD_BATTLE_TIMEZONE)
            ocorrencias.append(
                EventoProximo("Batalha de Guildas", ini, ini + BATALHA_DURACAO, "guild:root", False)
            )
    return ocorrencias


def proximo_evento(now: datetime) -> EventoProximo:
    """Evento aberto agora (com fim); se nenhum, o próximo a começar."""
    local = now.astimezone(ARENA_TIMEZONE)
    ocorrencias = _ocorrencias(local)
    abertos = sorted(
        (o for o in ocorrencias if o.fim is not None and o.inicio <= local < o.fim),
        key=lambda o: o.inicio,
    )
    if abertos:
        return EventoProximo(
            abertos[0].nome, abertos[0].inicio, abertos[0].fim, abertos[0].destino, True
        )
    futuros = sorted((o for o in ocorrencias if o.inicio > local), key=lambda o: o.inicio)
    return futuros[0]
