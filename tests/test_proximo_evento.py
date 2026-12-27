"""Próximo evento de horário fixo no botão do menu principal (horário de Brasília)."""

from datetime import datetime
from zoneinfo import ZoneInfo

from asterion.bot.proximo_evento_ui import (
    EVENTO_FECHADO_CALLBACK,
    botao_proximo_evento,
    texto_botao,
)
from asterion.domain.proximo_evento import proximo_evento

SP = ZoneInfo("America/Sao_Paulo")


def _at(day: int, hour: int, minute: int = 0) -> datetime:
    # 2026-12-29 é terça-feira; 2026-12-30 é quarta-feira.
    return datetime(2026, 12, day, hour, minute, tzinfo=SP)


def test_arena_fechada_mostra_proxima_janela() -> None:
    evento = proximo_evento(_at(29, 10))
    assert evento.nome == "Arena da Vigília"
    assert evento.aberto is False
    assert evento.inicio == _at(29, 11)


def test_arena_aberta_no_horario_da_janela() -> None:
    evento = proximo_evento(_at(29, 11, 30))
    assert evento.nome == "Arena da Vigília"
    assert evento.aberto is True
    assert evento.destino == "pvp:hub"


def test_ruptura_aberta_em_dia_de_evento() -> None:
    # Terça às 12:30: a Ruptura começa às 12:00 e dura 60 min.
    evento = proximo_evento(_at(29, 12, 30))
    assert evento.nome == "Ruptura do Véu"
    assert evento.aberto is True
    assert evento.destino == "wev:hub"
    assert evento.fim == _at(29, 13)


def test_quarta_nao_tem_ruptura() -> None:
    # Quarta às 13:30: sem Ruptura; a próxima é a Arena às 19:00.
    evento = proximo_evento(_at(30, 13, 30))
    assert evento.nome == "Arena da Vigília"
    assert evento.aberto is False
    assert evento.inicio == _at(30, 19)


def test_texto_do_botao_fechado_e_aberto() -> None:
    fechado = proximo_evento(_at(29, 10))
    assert texto_botao(fechado) == "🔴 Arena da Vigília, 11:00 às 12:00"
    aberto = proximo_evento(_at(29, 19, 30))
    assert texto_botao(aberto) == "🟢 Arena da Vigília, 19:00 às 20:00"


def test_expedicao_so_com_inicio_e_some_ao_comecar() -> None:
    # Segunda 28/12: Expedição às 18h, sem fim no botão.
    antes = proximo_evento(_at(28, 17))
    assert antes.nome == "Expedição"
    assert antes.fim is None
    assert texto_botao(antes) == "🔴 Expedição, 18:00"
    depois = proximo_evento(_at(28, 18, 30))
    assert depois.nome == "Arena da Vigília"
    assert depois.inicio == _at(28, 19)


def test_batalha_de_guildas_dura_duas_horas() -> None:
    # Quarta 30/12: Batalha às 21h, 2 horas no botão.
    aberta = proximo_evento(_at(30, 21, 30))
    assert aberta.nome == "Batalha de Guildas"
    assert aberta.aberto is True
    assert texto_botao(aberta) == "🟢 Batalha de Guildas, 21:00 às 23:00"
    depois = proximo_evento(_at(30, 23))
    assert depois.nome == "Arena da Vigília"
    assert depois.inicio == _at(31, 11)


def test_callback_do_botao() -> None:
    fechado = botao_proximo_evento(_at(29, 10))
    assert fechado.callback_data == EVENTO_FECHADO_CALLBACK
    aberto = botao_proximo_evento(_at(29, 11, 30))
    assert aberto.callback_data == "pvp:hub"
