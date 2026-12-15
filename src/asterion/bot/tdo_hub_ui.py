"""Telas do hub das Terras do Ocaso v1.0.18 (UI v1.6.1, secao 66).

Estrutura de telas, rótulos e textos de interface. Regras e textos canônicos da
Câmara vêm de ``asterion.domain.tdo_hub``; o marcador de referência da Fonte
nunca aparece para o jogador.
"""

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.bot.asset_catalog import location_key
from asterion.bot.creation_ui import Screen
from asterion.domain.tdo_hub import (
    CAMARA_LABEL,
    camara_entry_text,
)

CAMARA_ICON = "🕯️"
BACK_TO_REFUGE = "↩️ Retornar"
BACK_TO_REFUGE_CALLBACK = "road:route:refuge"

TEXT_NOTHING_TO_EXPLORE = "Não há mais o que explorar por aqui."
TEXT_WAIT = "Aguarde um instante."
TEXT_EXPLORE_FOR_PLACE = "Explore para encontrar este lugar."

_ICONS = {
    "Estrada das Cinzas": "🔥",
    # Contrato Mestre de Telas UI v1.0.0 §15–§16.
    "Charneca da Fuligem": "🌫️",
    "Bosque Calcinado": "🌲",
    "Ruínas do Vigia": "🏚️",
    CAMARA_LABEL: CAMARA_ICON,
}
_ROUTE_KEYS = {
    "Estrada das Cinzas": "road",
    "Charneca da Fuligem": "charneca",
    "Bosque Calcinado": "bosque",
    "Ruínas do Vigia": "ruinas",
    CAMARA_LABEL: "camara",
}


def hub_route_key(label: str) -> str | None:
    return _ROUTE_KEYS.get(label)


def hub_icon(label: str) -> str:
    return _ICONS.get(label, "📍")


def back_to_refuge_row() -> list[InlineKeyboardButton]:
    return [InlineKeyboardButton(text=BACK_TO_REFUGE, callback_data=BACK_TO_REFUGE_CALLBACK)]


def refuge_hub_rows(
    route_destinations: tuple[str, ...],
    *,
    explore_remaining: int | None,
    can_hunt: bool = True,
    known_dungeons: bool = True,
) -> tuple[list[str], list[list[InlineKeyboardButton]]]:
    """Linhas de texto e botões do hub na tela do Refúgio (66.1 item 2)."""
    lines: list[str] = []
    rows: list[list[InlineKeyboardButton]] = []
    first_row: list[InlineKeyboardButton] = []
    # Decisão do autor: Desbravar é o novo nome de Explorar e abre o menu Desbravar;
    # todos os Locais já nascem descobertos, então não há mais status de revelação.
    first_row.append(InlineKeyboardButton(text="Desbravar", callback_data="tdo:explore"))
    first_row.append(InlineKeyboardButton(text="Mapa", callback_data="world:map"))
    rows.append(first_row)
    activities_row: list[InlineKeyboardButton] = []
    if known_dungeons:
        activities_row.append(InlineKeyboardButton(text="Masmorra", callback_data="dungeon:known"))
    if activities_row:
        rows.append(activities_row)
    if route_destinations:
        lines.extend(["", "📍 Locais descobertos"])
    for label in route_destinations:
        key = hub_route_key(label)
        if key is None:
            continue
        lines.append(f"{hub_icon(label)} {escape(label)}")
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{hub_icon(label)} {label}", callback_data=f"road:route:{key}"
                )
            ]
        )
    return lines, rows


def refuge_global_rows() -> list[list[InlineKeyboardButton]]:
    """Entradas do Menu Principal mantidas como atalhos no Refúgio."""
    pairs = (
        (("Personagem", "character:root"), ("Guilda", "guild:root")),
        (("Mercado", "mkt:root"), ("Arena", "pvp:hub")),
        (("Códice", "knowledge:codex"), ("Eventos", "wev:hub")),
        (("Classificação", "pvp:rank"), ("Benefícios", "bn:root")),
        (("Comunidade", "community:open"), ("Configurações", "settings:root")),
    )
    return [
        [InlineKeyboardButton(text=label, callback_data=callback) for label, callback in pair]
        for pair in pairs
    ]


def render_camara(p6_completed: bool) -> Screen:
    """Entrada na Câmara do Poente (66.3): texto pré ou pós P6 de quem vê."""
    text = f"{CAMARA_ICON} {CAMARA_LABEL}\n\n{camara_entry_text(p6_completed)}"
    keyboard = InlineKeyboardMarkup(inline_keyboard=[back_to_refuge_row()])
    return Screen(text, location_key(CAMARA_LABEL), keyboard)
