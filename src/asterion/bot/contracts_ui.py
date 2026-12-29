"""Telas de Telegram dos Contratos Regionais (Documento B §22 a §27).

Quem entrega os contratos é o líder do refúgio: Alda no Ocaso e o NPC equivalente nas outras
Regiões (decisão do autor 2026-12-25). Botoes carregam ids
empacotados e a versao vista; nunca autoridade. O backend revalida tudo (ContractService).
Nenhuma tela passa de MAX_BUTTONS botoes.
"""

from __future__ import annotations

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.contracts import (
    CLAIMED,
    COMPLETED,
    BoardView,
    ContractView,
    hunting_grounds,
)
from asterion.bot.asset_catalog import npc_key
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.region_npcs import REFUGES
from asterion.bot.road_combat_text import creature_emoji_for_name
from asterion.bot.ui_format import back_home, blocks, column, field, mono, narrative, number
from asterion.domain.contracts_catalog import ContractDefinition
from asterion.domain.contracts_config import MAX_BUTTONS, REGION_NAMES
from asterion.domain.flagelos import REGIONS_BY_CONTRACT
from asterion.domain.region_hubs import NpcRole

IMAGE_KEY = "adventure"

BOARD_TEXT = (
    "Os pedidos se amontoam no mural, presos uns sobre os outros. Alguns ainda têm lama, outros "
    "têm sangue. Escolha uma caçada para ler o que pedem. Às 06h, novos pedidos tomam o lugar "
    "destes."
)
BOARD_EMPTY_TEXT = (
    "O mural está vazio. Restam só os pregos e a marca clara dos papéis arrancados. Novos "
    "pedidos chegam às 06h."
)
MINE_TEXT = (
    "Os papéis que você tirou do mural, dobrados no bolso. Cada um ainda espera um fim. Escolha "
    "um contrato para reler o pedido."
)
MINE_EMPTY_TEXT = (
    "O bolso está vazio. Hoje você ainda não tirou nenhum pedido do mural, e lá fora alguém "
    "continua esperando."
)
ABANDONED_TEXT = "Contrato abandonado."
CLAIMED_TEXT = "Recompensas recebidas."

ERROR_MESSAGES = {
    "disabled": "Os Contratos ainda não estão disponíveis.",
    "character_missing": "Crie um personagem antes de abrir o Quadro.",
    "market_locked": "O Quadro abre quando o Prólogo terminar.",
    "not_found": "Este Contrato não existe mais.",
    "stale": "Esta tela está desatualizada. Abra o Quadro de novo.",
    "state_changed": "Este Contrato mudou de estado. Abra o Quadro de novo.",
    "expired": "Este Contrato expirou.",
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
    if region not in REGIONS_BY_CONTRACT:
        return IMAGE_KEY
    refuge = REFUGES.get(REGIONS_BY_CONTRACT[region].region_id)
    if refuge is None:
        return npc_key("alda veyr")
    return npc_key(refuge.npc(NpcRole.LEADER).portrait)


def _screen(
    text: str, rows: list[list[InlineKeyboardButton]], region: str | None = None
) -> Screen:
    if sum(len(row) for row in rows) > MAX_BUTTONS:
        raise ValueError("contract screen exceeds the button limit")
    return Screen(
        text,
        f"menu.contratos.{region}",
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
        fallback_image_key=_image(region),
    )


def _ref(view: ContractView) -> str:
    return f"{pack(view.instance_id)}:{view.version}"


def _emoji(view: ContractView) -> str:
    """Emoji próprio da criatura, o mesmo do combate e do Bestiário."""
    return creature_emoji_for_name(view.definition.creature_name) or "🐾"


def _heading(view: ContractView) -> str:
    return f"{_emoji(view)} <b>{escape(view.definition.name)}</b>"


def _status(view: ContractView) -> str:
    done = view.state in (COMPLETED, CLAIMED)
    return f"🟩 {mono('Concluído')}" if done else f"⬜ {mono('Incompleto')}"


def _entry_button(view: ContractView, action: str) -> InlineKeyboardButton:
    return _button(f"{_emoji(view)} {view.definition.name}", f"ctr:{action}:{_ref(view)}")


def _rewards(view: ContractView) -> str:
    return (
        "🎁 <b>Recompensas:</b>\n\n"
        f"✨ {mono(f'{number(view.xp)} XP')}\n🪙 {mono(f'{number(view.crowns)} Coroas')}"
    )


# Preposição pelo começo do nome do Local ("na Estrada das Cinzas").
_PLACE_PREPOSITIONS = {
    "na": ("Estrada", "Charneca", "Garganta", "Mata", "Bastilha", "Escarpa", "Marcha"),
    "no": ("Bosque", "Claustro", "Observatório", "Nó"),
    "nas": ("Ruínas", "Campinas", "Galerias", "Pontes", "Pedreiras", "Estradas", "Fraturas"),
    "nos": ("Baixios", "Canais", "Campos", "Diques", "Brejos", "Hortos"),
}
_REGION_PREPOSITIONS = {
    "R1": "nas",
    "R2": "nos",
    "R3": "nas",
    "R4": "nas",
    "R5": "nos",
    "R6": "nos",
}


def _place(label: str) -> str:
    first = label.split()[0]
    preposition = next(key for key, words in _PLACE_PREPOSITIONS.items() if first in words)
    return f"{preposition} {label}"


def mission_text(definition: ContractDefinition) -> str:
    """O pedido em uma frase: quantidade, criatura, Locais e Região."""
    places = [_place(label) for label in hunting_grounds(definition)]
    where = places[0] if len(places) == 1 else f"{', '.join(places[:-1])} ou {places[-1]}"
    region = f"{_REGION_PREPOSITIONS[definition.region]} {REGION_NAMES[definition.region]}"
    return (
        f"Desbrave e derrote {definition.target} {escape(definition.target_name)} "
        f"{escape(where)}, {escape(region)}."
    )


def render_board(board: BoardView) -> Screen:
    """Mesmo molde em todas as Regiões (molde do autor, 2026-12-24)."""
    accepted = field("🔖", "Aceitos Hoje", f"{board.accepted_today}/{board.daily_limit}")
    text = blocks(
        "📜 <b>Contratos</b>",
        narrative(BOARD_TEXT if board.offers else BOARD_EMPTY_TEXT),
        accepted,
        *(
            f"{_heading(offer)}\n"
            f"🎯 {mono(f'{offer.target} {offer.definition.target_name}')}"
            for offer in board.offers
        ),
    )
    return _screen(
        text,
        [
            *([_entry_button(offer, "d")] for offer in board.offers),
            [_button("📜 Meus Contratos", "ctr:m")],
            *back_home("refuge:alda"),
        ],
        board.region,
    )


def _contract_screen(view: ContractView, *actions: InlineKeyboardButton) -> Screen:
    definition = view.definition
    text = blocks(
        f"📜 <b>{escape(definition.name)}</b>",
        f"<i>{escape(definition.description)}</i>",
        f"<i>{mission_text(definition)}</i>",
        _rewards(view),
    )
    return _screen(text, [*column(*actions), *back_home("ctr:b")], definition.region)


def render_detail(view: ContractView) -> Screen:
    return _contract_screen(view, _button("✅ Aceitar", f"ctr:a:{_ref(view)}"))


def render_contract(view: ContractView) -> Screen:
    if view.state in (COMPLETED, CLAIMED):
        text = blocks(_heading(view), narrative(view.definition.description), _rewards(view))
        actions = (
            [_button("✅ Concluir", f"ctr:c:{_ref(view)}")] if view.state == COMPLETED else []
        )
        return _screen(
            text, [*column(*actions), *back_home("ctr:m")], view.definition.region
        )
    return _contract_screen(view, _button("❌ Abandonar", f"ctr:x:{_ref(view)}"))


def render_mine(views: tuple[ContractView, ...]) -> Screen:
    text = blocks(
        "📜 <b>Meus Contratos</b>",
        narrative(MINE_TEXT if views else MINE_EMPTY_TEXT),
        *(
            f"{_heading(view)}\n🎯 {escape(view.definition.creature_name)} · "
            f"{mono(f'{view.progress}/{view.target}')}\n{_status(view)}"
            for view in views
        ),
    )
    return _screen(
        text,
        [*([_entry_button(view, "o")] for view in views), *back_home("ctr:b")],
        views[0].definition.region if views else None,
    )
