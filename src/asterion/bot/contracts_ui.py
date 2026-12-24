"""Telas de Telegram dos Contratos Regionais (Documento B §22 a §27).

Nas Terras do Ocaso quem entrega os contratos é o Oren (decisão do autor 2026-12-23); nas
outras Regiões, o quadro da vila. Botoes carregam ids empacotados e a versao vista; nunca
autoridade. O backend revalida tudo (ContractService). Nenhuma tela passa de MAX_BUTTONS botoes.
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
    hunting_grounds,
)
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.map_ui import map_image_key
from asterion.bot.ui_format import blocks
from asterion.domain.contracts_config import MAX_BUTTONS, REGION_NAMES
from asterion.domain.flagelos import REGIONS_BY_CONTRACT

OREN_REGION = "R1"
IMAGE_KEY = "adventure"
BACK_LABEL = "↩️ Retornar"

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


def _image(region: str | None) -> str:
    if region == OREN_REGION:
        return npc_key("oren cal")
    if region in REGIONS_BY_CONTRACT:
        return map_image_key(REGIONS_BY_CONTRACT[region].region_id)
    return IMAGE_KEY


def _screen(
    text: str, rows: list[list[InlineKeyboardButton]], region: str | None = None
) -> Screen:
    if sum(len(row) for row in rows) > MAX_BUTTONS:
        raise ValueError("contract screen exceeds the button limit")
    return Screen(text, _image(region), InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


def _ref(view: ContractView) -> str:
    return f"{pack(view.instance_id)}:{view.version}"


def number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def reward_text(view: ContractView) -> str:
    return (
        f"✨ <code>{number(view.xp)} XP</code>\n🪙 <code>{number(view.crowns)} Coroas</code>"
    )


def progress_text(view: ContractView) -> str:
    return (
        f"🎯 {escape(view.definition.creature_name)} · "
        f"<code>{view.progress}/{view.target}</code>"
    )


def _where(view: ContractView) -> str:
    return (
        f"🗺️ {escape(REGION_NAMES[view.definition.region])}\n"
        f"📍 {escape(', '.join(hunting_grounds(view.definition)))}"
    )


def render_board(board: BoardView, notice: str | None = None) -> Screen:
    oren = board.region == OREN_REGION
    title = "📜 <b>Contratos do Oren</b>" if oren else "📜 <b>Quadro de Contratos</b>"
    back = [_button(BACK_LABEL, "refuge:oren" if oren else "menu:back")]
    region = f"🗺️ {escape(board.region_name)}"
    if not board.eligible:
        text = blocks(
            title,
            escape(notice) if notice else None,
            region,
            "O Quadro desta região ainda está fechado. Alcance o nível mínimo da região.",
        )
        return _screen(text, [back], board.region)
    text = blocks(
        title,
        escape(notice) if notice else None,
        f"{region}\n🔖 Aceitos hoje · <code>{board.accepted_today}/{board.daily_limit}</code>",
        "Escolha uma caçada para ver os detalhes. O Quadro renova às 06h."
        if board.offers
        else "Nenhum contrato disponível agora. O Quadro renova às 06h.",
    )
    rows = [
        [
            _button(
                f"{offer.definition.name} · {offer.target}x {offer.definition.creature_name}",
                f"ctr:d:{_ref(offer)}",
            )
        ]
        for offer in board.offers
    ]
    rows.append([_button("📜 Meus Contratos", "ctr:m")])
    rows.append(back)
    return _screen(text, rows, board.region)


def render_detail(view: ContractView) -> Screen:
    definition = view.definition
    text = blocks(
        f"📜 <b>{escape(definition.name)}</b>",
        f"<i>{escape(definition.description)}</i>",
        f"🎯 Derrote <code>{view.target}</code> · {escape(definition.creature_name)}\n"
        f"{_where(view)}",
        f"🎁 <b>Recompensas:</b>\n\n{reward_text(view)}",
        "Vale o Desbravar solo, até as 06h.",
    )
    return _screen(
        text,
        [[_button("✅ Aceitar", f"ctr:a:{_ref(view)}")], [_button(BACK_LABEL, "ctr:b")]],
        definition.region,
    )


def render_mine(views: tuple[ContractView, ...]) -> Screen:
    text = blocks(
        "📜 <b>Meus Contratos</b>",
        "Escolha um contrato para ver o andamento."
        if views
        else "Você não tem contratos aceitos hoje.",
    )
    rows = [
        [
            _button(
                ("✅ " if v.state in (COMPLETED, CLAIMED) else "")
                + f"{v.definition.name} · {v.progress}/{v.target}",
                f"ctr:o:{_ref(v)}",
            )
        ]
        for v in views
    ]
    rows.append([_button(BACK_LABEL, "ctr:b")])
    return _screen(text, rows, views[0].definition.region if views else None)


def render_contract(view: ContractView, notice: str | None = None) -> Screen:
    region = view.definition.region
    if view.state in (COMPLETED, CLAIMED):
        text = blocks(
            "✅ <b>Contrato concluído</b>",
            f"<b>{escape(view.definition.name)}</b>\n{progress_text(view)}",
            f"🎁 <b>Recebido:</b>\n\n{reward_text(view)}",
        )
        return _screen(text, [[_button(BACK_LABEL, "ctr:b")]], region)
    state = "Aceito" if view.state == ACCEPTED else "Em andamento"
    text = blocks(
        f"📜 <b>{escape(view.definition.name)}</b>",
        f"Estado · {state}\n{progress_text(view)}\n{_where(view)}",
        "Vá ao Desbravar: com o contrato ativo, o rastro leva até a criatura com mais "
        "frequência. A recompensa cai ao concluir.",
        escape(notice) if notice else None,
    )
    return _screen(
        text,
        [
            [_button("❌ Abandonar", f"ctr:x:{_ref(view)}")],
            [_button(BACK_LABEL, "ctr:b")],
        ],
        region,
    )


def render_abandon(view: ContractView) -> Screen:
    text = blocks(
        "⚠️ <b>Abandonar o contrato?</b>",
        f"<b>{escape(view.definition.name)}</b>\n{progress_text(view)}",
        "O progresso se perde e a recompensa não será recebida. A vaga do dia fica livre.",
    )
    return _screen(
        text,
        [
            [_button("❌ Confirmar abandono", f"ctr:z:{_ref(view)}")],
            [_button("📜 Manter contrato", f"ctr:o:{_ref(view)}")],
        ],
        view.definition.region,
    )
