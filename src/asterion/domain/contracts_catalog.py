"""Catálogo dos Contratos Regionais: pool diário de Caça por região.

Direção aprovada pelo autor em 2026-12-09 (spec: docs/specs/ASTERION_CONTRATOS_CACA_DIARIA_*).
Cada região tem BOARD_OFFERS contratos de Caça. O texto abaixo é provisório:
o roteirista escreve as variações depois. Sem números de jogo aqui.
"""

from __future__ import annotations

from dataclasses import dataclass

from asterion.domain.contracts_config import (
    BOARD_OFFERS,
    REGION_CODES,
    REGION_NAMES,
    REWARD_PROFILES,
    TARGET_CREATURES,
)

TYPE_LABEL = {"CACA": "Caça"}

_ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII")


@dataclass(frozen=True, slots=True)
class ContractDefinition:
    definition_id: str
    name: str
    contract_type: str
    region: str  # R1..R6
    description: str

    @property
    def reward_profile(self) -> str:
        return f"REWARD_{self.region}_{self.contract_type}"


def _caca(region: str, index: int) -> ContractDefinition:
    region_name = REGION_NAMES[region]
    return ContractDefinition(
        definition_id=f"CON_{region}_CACA_{index:02d}",
        name=f"Caça encomendada {_ROMAN[index - 1]}",
        contract_type="CACA",
        region=region,
        description=(
            f"Elimine {TARGET_CREATURES} criaturas de {region_name} "
            "e confirme a conclusão."
        ),
    )


CATALOG: tuple[ContractDefinition, ...] = tuple(
    _caca(region, index) for region in REGION_CODES for index in range(1, BOARD_OFFERS + 1)
)

BY_ID = {item.definition_id: item for item in CATALOG}


def definitions_for(region: str) -> tuple[ContractDefinition, ...]:
    return tuple(item for item in CATALOG if item.region == region)


def validate_catalog() -> None:
    if len(BY_ID) != len(CATALOG):
        raise ValueError("catalog ids must be unique")
    for region in REGION_CODES:
        if len(definitions_for(region)) != BOARD_OFFERS:
            raise ValueError(f"{region} must hold {BOARD_OFFERS} contracts")
    for item in CATALOG:
        if item.contract_type != "CACA":
            raise ValueError(f"{item.definition_id}: only Caça is active")
        if item.reward_profile not in REWARD_PROFILES:
            raise ValueError(f"{item.definition_id}: unknown reward profile")


validate_catalog()
