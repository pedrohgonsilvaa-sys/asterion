"""Telas do Mapa (Contrato Mestre de Telas UI v1.0.0 §15).

O Mapa é navegação, geografia e acesso: registra o que já foi conhecido. Não mostra
nível na Região, nem Braseiro, nem ``Ir para o Local``; Explorar é outro sistema.
Os estados (Regiões e Locais conhecidos) vêm do handler, que lê os serviços.
"""

from __future__ import annotations

from asterion.bot.asset_catalog import location_key
from asterion.bot.creation_ui import Screen
from asterion.bot.refuge_ui import REFUGE_TEXT
from asterion.bot.ui_format import back, back_home, blocks, button, column, keyboard, narrative
from asterion.domain.tdo_hub import (
    BOSQUE_LABEL,
    CAMARA_LABEL,
    REFUGE_LABEL,
    camara_entry_text,
)

TDO_REGION = "Terras do Ocaso"
CHARNECA_LABEL = "Charneca da Fuligem"
RUINS_LABEL = "Ruínas do Vigia"

MAP_TEXT = (
    "O mapa é um couro gasto, dobrado tantas vezes que as linhas quase somem nas dobras. "
    "Cada região que você alcança ganha um traço novo a carvão; o resto ainda é mancha e "
    "boato. Toque num nome, e a estrada até ele se abre diante de você."
)
TDO_REGION_TEXT = (
    "Fuligem no céu, pedra escurecida no chão e árvores que queimaram de pé. Entre trilhas "
    "antigas e ruínas que se recusam a cair, o Refúgio do Ocaso ainda mantém o fogo aceso, o "
    "último lugar seguro antes das terras que ninguém mapeou direito."
)
CHARNECA_TEXT = (
    "Uma extensa região coberta por cinzas se estende além das árvores. O terreno "
    "permanece silencioso, marcado por trilhas antigas e sinais de passagem. Entre a "
    "vegetação calcinada e os caminhos abandonados, vestígios de antigas construções "
    "ainda podem ser encontrados."
)
# Ordem e ícones dos Locais das Terras do Ocaso no Mapa (§15).
TDO_LOCALS = (
    (REFUGE_LABEL, "refuge", "🛖"),
    (CHARNECA_LABEL, "charneca", "🌫️"),
    (BOSQUE_LABEL, "bosque", "🌲"),
    (RUINS_LABEL, "ruinas", "🏚️"),
    (CAMARA_LABEL, "camara", "🕯️"),
)
TDO_LOCAL_BY_KEY = {key: (label, icon) for label, key, icon in TDO_LOCALS}
REGION_ICONS = {TDO_REGION: "🌘"}


def _suffix(from_local: bool) -> str:
    return ":fromlocal" if from_local else ""


def map_image_key(region_key: str | None) -> str:
    """Asset do Mapa: o da Região atual (``region.<chave>``); sem Região, o ``map`` base."""
    return f"region.{region_key}" if region_key else "map"


# Decisão do autor 2026-11-29: tocar na Região teleporta o personagem até ela (sem lista
# de Locais). Na Região atual, o toque não faz nada.
MAP_GO_PREFIX = "world:map:go:"


def render_map(
    regions: list[tuple[str, str, str]],
    *,
    back_callback: str,
    from_local: bool = False,
    region_key: str | None = None,
) -> Screen:
    """Raiz do Mapa: um botão por Região conhecida (``(nome, chave, ícone)``)."""
    rows = column(
        *(
            button(f"{icon} {name}", f"{MAP_GO_PREFIX}{key}")
            for name, key, icon in regions
        )
    )
    return Screen(
        blocks("🗺️ <b>Mapa</b>", narrative(MAP_TEXT)),
        map_image_key(region_key),
        keyboard(*rows, *back_home(back_callback)),
        "HTML",
    )


def render_tdo_region(known: set[str], *, from_local: bool = False) -> Screen:
    """Terras do Ocaso: só os Locais já conhecidos, sem nível nem Braseiro."""
    rows = column(
        *(
            button(f"{icon} {label}", f"world:map:local:{key}{_suffix(from_local)}")
            for label, key, icon in TDO_LOCALS
            if label in known
        )
    )
    return Screen(
        blocks(f"{REGION_ICONS[TDO_REGION]} <b>{TDO_REGION}</b>", narrative(TDO_REGION_TEXT)),
        "region.tdo",
        keyboard(*rows, *back_home(f"world:map{_suffix(from_local)}")),
        "HTML",
    )


def tdo_local_text(label: str, *, p6_completed: bool = False) -> str | None:
    """Descrição canônica do Local; sem texto na Fonte, nenhuma descrição é inventada."""
    if label == REFUGE_LABEL:
        return REFUGE_TEXT
    if label == CHARNECA_LABEL:
        return CHARNECA_TEXT
    if label == CAMARA_LABEL:
        return camara_entry_text(p6_completed)
    return None


def render_tdo_local(key: str, *, p6_completed: bool = False, from_local: bool = False) -> Screen:
    """Local das Terras do Ocaso no Mapa: título, descrição e ``↩️ Retornar``."""
    label, icon = TDO_LOCAL_BY_KEY[key]
    description = tdo_local_text(label, p6_completed=p6_completed)
    return Screen(
        blocks(f"{icon} <b>{label}</b>", narrative(description) if description else None),
        location_key(label),
        keyboard(back(f"world:map:region:tdo{_suffix(from_local)}")),
        "HTML",
    )
