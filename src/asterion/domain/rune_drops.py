"""Runa e Encantamento de Masmorra, Flagelo e Ruptura do Véu (autor, 2026-12-31)."""

from __future__ import annotations

from hashlib import sha256
from typing import Any

from asterion.domain.equipment_modifications import (
    ENCHANTMENT_RARITIES,
    RUNE_RARITIES,
    enchantment_potency_for,
    rune_potency_for,
)
from asterion.domain.item_names import rune_names_by_family
from asterion.domain.npc_shop import REGION_ORDER
from asterion.domain.professions import enchantment_names_by_grade
from asterion.domain.special_components import special_families, special_value

# fonte: (chance em %, ((peso em %, raridade da Runa), ...)). A chance vale para Runa ou
# Encantamento, metade para cada (autor, 2026-12-31, fase 4b).
DROP_TABLES = {
    "masmorra": (12, ((70, "Rara"), (27, "Épica"), (3, "Lendária"))),
    "flagelo": (12, ((85, "Épica"), (14, "Lendária"), (1, "Mítica"))),
    "ruptura": (8, ((65, "Rara"), (31, "Épica"), (4, "Lendária"))),
}
_ENCHANTMENT_RARITY = dict(zip(RUNE_RARITIES, ENCHANTMENT_RARITIES, strict=True))


def _number(digest: bytes, part: int, modulo: int) -> int:
    return int.from_bytes(digest[part * 8 : part * 8 + 8], "big") % modulo


def component_drop(source: str, grade: int, seed: str) -> dict[str, Any] | None:
    """Runa ou Encantamento sorteado (payload da bolsa) ou ``None``. Determinístico."""
    chance, bands = DROP_TABLES[source]
    digest = sha256(f"{seed}:rune".encode()).digest()
    if _number(digest, 0, 100) >= chance:
        return None
    roll = _number(digest, 1, 100)
    rarity = bands[-1][1]
    for weight, name in bands:
        if roll < weight:
            rarity = name
            break
        roll -= weight
    enchantment = _number(digest, 3, 2) == 1
    kind = "enchantment" if enchantment else "rune"
    families = (
        enchantment_names_by_grade(grade) if enchantment else tuple(rune_names_by_family(grade))
    )
    if special_value("Caçador", rarity) is not None:  # Épica ou melhor
        families = (*families, *special_families(kind))
    family = families[_number(digest, 2, len(families))]
    if enchantment:
        rarity = _ENCHANTMENT_RARITY[rarity]
    potency = enchantment_potency_for if enchantment else rune_potency_for
    return {
        "family": family,
        "rarity": rarity,
        "grade": grade,
        "potency": potency(family, rarity, grade),
        "bound": False,
    }


def event_rune(source: str, region_key: str, seed: str) -> dict[str, Any] | None:
    return component_drop(source, REGION_ORDER.index(region_key) + 1, seed)
