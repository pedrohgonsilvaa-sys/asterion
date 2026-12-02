"""Proficiências de Armadura (spec Classes de Armadura v1.0.0 §5).

Four independent, permanent equip authorizations. Veste is the free initial one and
is implicit for every character (no row, no seeding). Like the weapon Proficiência it
grants no attribute: the Esquiva/Bloqueio of the armor class comes from the equipped
piece, not from learning it.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType

from asterion.domain.regional_equipment import ARMOR_CLASSES

INITIAL_ARMOR_CLASS = "veste"
# Only these Classes start with Veste (SOURCE_AUTHORITY.md, 2026-12-01); the others buy it.
VESTE_STARTING_CLASSES = frozenset({"tecelao", "oraculo"})

# Proficiência natural por Classe: concedida sem compra e sem nível (Errante → Leve).
NATURAL_ARMOR_BY_CLASS = MappingProxyType({"errante": frozenset({"leve"})})

ARMOR_CLASS_LABELS = MappingProxyType(
    {"veste": "Veste", "leve": "Leve", "media": "Média", "pesada": "Pesada"}
)


@dataclass(frozen=True, slots=True)
class ArmorTerms:
    armor_class: str
    min_level: int
    cost_crowns: int


# Override 2026-12-01 (SOURCE_AUTHORITY.md): no level gate; the Coroas cost stays.
ARMOR_TERMS = MappingProxyType(
    {
        "veste": ArmorTerms("veste", 1, 500),  # 500 Coroas: value chosen for author review
        "leve": ArmorTerms("leve", 1, 1_000),
        "media": ArmorTerms("media", 1, 4_000),
        "pesada": ArmorTerms("pesada", 1, 10_000),
    }
)

# Starting kit (SOURCE_AUTHORITY.md, 2026-12-01): the armor class each Classe starts with,
# all four pieces of it equipped. Keyed by the persisted class id (as in weapon_proficiency).
STARTING_ARMOR_CLASS = MappingProxyType(
    {
        "sentinela": "pesada",
        "errante": "leve",
        "vigia": "leve",
        "tecelao": "veste",
        "oraculo": "veste",
        "luminar": "media",
    }
)
STARTING_ARMOR_REGION = "tdo"


def parse_armor_class(value: str | None) -> str | None:
    return value if value in ARMOR_CLASSES else None
