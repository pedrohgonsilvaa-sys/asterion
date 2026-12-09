"""Telas de Telegram dos Contratos Regionais (Documento B §22 a §27).

Botoes carregam ids empacotados e a versao vista; nunca autoridade. O backend
revalida tudo (ContractService). Nenhuma tela passa de MAX_BUTTONS botoes.
"""

from __future__ import annotations

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.contracts import (
    ACCEPTED,
    CLAIMED,
    COMPLETED,
    BoardView,
    ContractView,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.domain.contracts_catalog import TYPE_LABEL
from asterion.domain.contracts_config import MAX_BUTTONS, REGION_NAMES

IMAGE_KEY = "adventure"
BACK = "world:adventure"

ERROR_MESSAGES = {
    "disabled": "Os Contratos ainda não estão disponíveis.",
    "character_missing": "Crie um personagem antes de abrir o Quadro.",
    "market_locked": "O Quadro abre quando o Prólogo terminar.",
    "not_found": "Este Contrato não existe mais.",
    "stale": "Esta tela está desatualizada. Abra o Quadro de novo.",
    "state_changed": "Este Contrato mudou de estado. Abra o Quadro de novo.",
    "expired": "Este Contrato expirou.",
    "not_eligible": "Você ainda não pode usar os Contratos desta região.",
    "limit": "Você já aceitou os 3 Contratos de hoje. O Quadro renova às 06h.",
    "already_held": "Você já aceitou este Contrato hoje.",
    "no_region": "Não foi possível saber sua região.",
}
ERROR_FALLBACK = "Não foi possível concluir essa ação."


def error_text(code: str) -> str:
    return ERROR_MESSAGES.get(code, ERROR_FALLBACK)


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _screen(text: str, rows: list[list[InlineKeyboardButton]]) -> Screen:
    if sum(len(row) for row in rows) > MAX_BUTTONS:
        raise ValueError("contract screen exceeds the button limit")
    return Screen(text, IMAGE_KEY, InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


def _ref(view: ContractView) -> str:
    return f"{pack(view.instance_id)}:{view.version}"


def number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def reward_text(view: ContractView) -> str:
    return f"{number(view.xp)} XP\n{number(view.crowns)} Coroas"


def progress_text(view: ContractView) -> str:
    return f"{view.progress}/{view.target} criaturas derrotadas na região."


def render_board(board: BoardView, notice: str | None = None) -> Screen:
    head = "📜 <b>QUADRO DE CONTRATOS</b>\n\n"
    if notice:
        head += f"{escape(notice)}\n\n"
    if not board.eligible:
        text = (
            head + f"{escape(board.region_name)}: o Quadro desta região ainda está fechado.\n"
            "Alcance o nível mínimo da região para abrir o Quadro."
        )
        return _screen(text, [[_button("Voltar", BACK)]])
    text = head + f"Contratos aceitos hoje: {board.accepted_today}/{board.daily_limit}\n"
    if board.offers:
        text += "Escolha um contrato para ver seus detalhes."
    else:
        text += "Nenhum contrato disponível agora. O Quadro renova às 06h."
    rows = [[_button(offer.definition.name, f"ctr:d:{_ref(offer)}")] for offer in board.offers]
    rows.append([_button("Meus Contratos", "ctr:m")])
    rows.append([_button("Voltar", BACK)])
    return _screen(text, rows)


def render_detail(view: ContractView) -> Screen:
    definition = view.definition
    text = (
        "📜 <b>CONTRATO</b>\n\n"
        f"<b>{escape(definition.name)}</b>\n\n"
        f"Tipo: {TYPE_LABEL[definition.contract_type]}\n"
        f"Região: {escape(_region_name(definition.region))}\n\n"
        f"{escape(definition.description)}\n\n"
        f"Requisitos:\n{escape(view.requirement)}\n\n"
        f"Recompensa:\n{reward_text(view)}"
    )
    return _screen(
        text, [[_button("ACEITAR", f"ctr:a:{_ref(view)}")], [_button("VOLTAR", "ctr:b")]]
    )


def render_mine(views: tuple[ContractView, ...]) -> Screen:
    if not views:
        text = "📜 <b>MEUS CONTRATOS</b>\n\nVocê não tem contratos aceitos."
    else:
        text = "📜 <b>MEUS CONTRATOS</b>\n\nEscolha um contrato para ver o andamento."
    rows = [
        [
            _button(
                ("✅ " if v.state in (COMPLETED, CLAIMED) else "") + v.definition.name,
                f"ctr:o:{_ref(v)}",
            )
        ]
        for v in views
    ]
    rows.append([_button("Quadro", "ctr:b")])
    return _screen(text, rows)


def render_contract(view: ContractView, notice: str | None = None) -> Screen:
    if view.state in (COMPLETED, CLAIMED):
        text = (
            "✅ <b>CONTRATO CONCLUÍDO</b>\n\n"
            f"<b>{escape(view.definition.name)}</b>\n\nA recompensa foi creditada.\n\n"
            f"Recebido:\n{reward_text(view)}"
        )
        return _screen(text, [[_button("QUADRO", "ctr:b")]])
    state = "Aceito" if view.state == ACCEPTED else "Em andamento"
    text = (
        "📜 <b>MEU CONTRATO</b>\n\n"
        f"<b>{escape(view.definition.name)}</b>\n\n"
        f"Estado: {state}\n\nProgresso:\n{progress_text(view)}\n\n"
        "O progresso é automático: cace na região. A recompensa é paga ao concluir."
    )
    if notice:
        text += f"\n\n{escape(notice)}"
    return _screen(
        text,
        [
            [_button("ABANDONAR", f"ctr:x:{_ref(view)}")],
            [_button("QUADRO", "ctr:b")],
        ],
    )


def render_abandon(view: ContractView) -> Screen:
    text = (
        "⚠️ <b>ABANDONAR CONTRATO?</b>\n\n"
        "O progresso deste Contrato será encerrado.\nA recompensa não será recebida."
    )
    return _screen(
        text,
        [
            [_button("CONFIRMAR ABANDONO", f"ctr:z:{_ref(view)}")],
            [_button("MANTER CONTRATO", f"ctr:o:{_ref(view)}")],
        ],
    )


def _region_name(code: str) -> str:
    return REGION_NAMES[code]
