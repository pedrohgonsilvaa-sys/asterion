"""Refúgio (hub seguro) de cada Região: a ficha que as telas e os serviços consultam.

Decisão do autor 2026-12-24: tudo o que existe nas Terras do Ocaso existe nas outras cinco
Regiões, com o nome e os NPCs da Fonte Regional de cada uma. Lojas, Contratos e Missões
futuras entram pela função (``NpcRole``) do NPC, sem criar tela nova por Região.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class NpcRole(StrEnum):
    """Função do NPC no refúgio; o valor é o sufixo do callback ``refuge:<valor>``.

    Os valores são os nomes dos NPCs do Ocaso porque os botões já enviados os usam.
    """

    LEADER = "alda"
    REGISTRAR = "oren"
    TRAINER = "darian"
    MERCHANT = "sila"
    MENTOR = "vael"


@dataclass(frozen=True, slots=True)
class RegionHub:
    key: str
    region: str
    emoji: str
    hub: str
    # Preposição + artigo antes do nome do refúgio: "na Vigília do Vale".
    at: str
    brazier_id: str
    merchant: str


REGION_HUBS: dict[str, RegionHub] = {
    row.key: row
    for row in (
        RegionHub(
            "tdo", "Terras do Ocaso", "🌘", "Refúgio do Ocaso", "no",
            "tdo.brazier.refugio_do_ocaso", "Sila",
        ),
        RegionHub(
            "vde", "Vales dos Enforcados", "🪢", "Vigília do Vale", "na",
            "vde.brazier.vigilia_do_vale", "Saera",
        ),
        RegionHub(
            "nareth", "Planícies de Nareth", "🌾", "Posto de Nareth", "no",
            "nareth.brazier.posto", "Lira",
        ),
        RegionHub(
            "varzeas", "Várzeas Carmesins", "🥀", "Porto da Salmoura", "no",
            "varzeas.brazier.porto", "Niva",
        ),
        RegionHub(
            "altos", "Altos Cinéreos", "🌋", "Abrigo do Peso", "no",
            "bonfire.altos.abrigo", "Rava",
        ),
        RegionHub(
            "confins", "Confins do Véu", "🌫️", "Último Refúgio", "no",
            "bonfire.confins.testemunha", "Haro",
        ),
    )
}
HUB_LABELS = frozenset(row.hub for row in REGION_HUBS.values())
_BY_REGION = {row.region: row for row in REGION_HUBS.values()}
_BY_HUB = {row.hub: row for row in REGION_HUBS.values()}


def hub_of_region(region: str | None) -> RegionHub | None:
    """Ficha pelo nome de tela da Região (``WorldState.region``)."""
    return _BY_REGION.get(region or "")


def hub_of_location(location: str | None) -> RegionHub | None:
    """Ficha do refúgio em que o personagem está; ``None`` fora de um refúgio."""
    return _BY_HUB.get(location or "")
