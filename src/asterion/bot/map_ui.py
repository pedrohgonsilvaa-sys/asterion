"""Telas do Mapa (Contrato Mestre de Telas UI v1.0.0 §15).

O Mapa é navegação, geografia e acesso: registra o que já foi conhecido. Não mostra
nível na Região, nem Braseiro, nem ``Ir para o Local``; Explorar é outro sistema.
Os estados (Regiões e Locais conhecidos) vêm do handler, que lê os serviços.
"""

from __future__ import annotations

from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import blocks, button, column, home, keyboard, narrative

TDO_REGION = "Terras do Ocaso"
LOCKED_MARK = "🔒"
LOCKED_NOTICE = "Você ainda precisa encontrar o caminho para esta Região."
CHARNECA_LABEL = "Charneca da Fuligem"
RUINS_LABEL = "Ruínas do Vigia"

MAP_TEXT = (
    "O mapa é um couro gasto, dobrado tantas vezes que as linhas quase somem nas dobras. "
    "Cada região que você alcança ganha um traço novo a carvão; o resto ainda é mancha e "
    "boato. Toque num nome, e a estrada até ele se abre diante de você."
)
REGION_ICONS = {TDO_REGION: "🌘"}


def _suffix(from_local: bool) -> str:
    return ":fromlocal" if from_local else ""


def map_image_key(region_key: str | None) -> str:
    """Asset do Mapa: o da Região atual (``region.<chave>``); sem Região, o ``map`` base."""
    return f"region.{region_key}" if region_key else "map"


# Decisão do autor 2026-11-29: tocar na Região teleporta o personagem até ela (sem lista
# de Locais). Decisão do autor 2026-12-24: na Região atual, o toque abre o HUD dela; Região
# ainda não liberada aparece com cadeado e só avisa.
MAP_GO_PREFIX = "world:map:go:"


def render_map(
    regions: list[tuple[str, str, str]],
    *,
    from_local: bool = False,
    region_key: str | None = None,
    locked: frozenset[str] = frozenset(),
) -> Screen:
    """Raiz do Mapa: um botão por Região (``(nome, chave, ícone)``); ``locked`` ganha 🔒."""
    rows = column(
        *(
            button(
                f"{LOCKED_MARK} {icon} {name}" if key in locked else f"{icon} {name}",
                f"{MAP_GO_PREFIX}{key}",
            )
            for name, key, icon in regions
        )
    )
    return Screen(
        blocks("🗺️ <b>Mapa</b>", narrative(MAP_TEXT)),
        map_image_key(region_key),
        keyboard(*rows, home()),
        "HTML",
    )
