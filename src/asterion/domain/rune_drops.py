"""Runa de Flagelo e Ruptura do Véu (autor, 2026-12-31): só para quem foi premiado."""

from __future__ import annotations

from hashlib import sha256
from typing import Any

from asterion.domain.equipment_modifications import rune_potency_for
from asterion.domain.item_names import rune_names_by_family
from asterion.domain.npc_shop import REGION_ORDER

# fonte: (chance em %, ((peso em %, raridade), ...)).
EVENT_RUNE_DROPS = {
    "flagelo": (25, ((75, "Épica"), (22, "Lendária"), (3, "Mítica"))),
    "ruptura": (15, ((40, "Rara"), (48, "Épica"), (11, "Lendária"), (1, "Mítica"))),
}


def event_rune(source: str, region_key: str, seed: str) -> dict[str, Any] | None:
    """A Runa sorteada (payload da bolsa) ou ``None``. Determinística pela semente."""
    chance, bands = EVENT_RUNE_DROPS[source]
    digest = sha256(f"{seed}:rune".encode()).digest()
    if int.from_bytes(digest[:8], "big") % 100 >= chance:
        return None
    roll = int.from_bytes(digest[8:16], "big") % 100
    rarity = bands[-1][1]
    for weight, name in bands:
        if roll < weight:
            rarity = name
            break
        roll -= weight
    grade = REGION_ORDER.index(region_key) + 1
    families = tuple(rune_names_by_family(grade))
    family = families[int.from_bytes(digest[16:24], "big") % len(families)]
    return {
        "family": family,
        "rarity": rarity,
        "grade": grade,
        "potency": rune_potency_for(family, rarity, grade),
        "bound": False,
    }
