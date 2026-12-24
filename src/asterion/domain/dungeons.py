"""Shared deterministic rules for persistent dungeon runs."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256

from asterion.domain.economy import ceil_crowns
from asterion.domain.leveling import level_xp
from asterion.domain.rounding import ceil_int
from asterion.domain.vigor import VIGOR_COST_PER_ACTION

D = Decimal
CRYPT_FAMILY_ID = "dungeon.tdo.cripta_ocaso"
CRYPT_CONTENT_VERSION = "tdo-1.0.11"
CRYPT_RULESET_VERSION = "dungeon-1.0"
CRYPT_RECIPE_UNLOCK = "recipe.tdo.cripta.relicario_sem_nome"
CRYPT_CORE_ID = "material.tdo.nucleo_cripta_ocaso"
CRYPT_BRAZIER_LABEL = "Braseiro do Silêncio"
BASIC_MATERIALS = (
    "material.tdo.ferro_de_fuligem",
    "material.tdo.couro_escoriado",
    "material.tdo.erva_cinzenta",
    "material.tdo.residuo_ocaso",
)
# Masmorras v1.0 §2: dificuldade única. Runs novas sempre usam este perfil;
# "fractured" e "rupture" ficam só para resolver runs antigas.
DEFAULT_DIFFICULTY = "stable"


@dataclass(frozen=True, slots=True)
class DungeonDifficulty:
    key: str
    label: str
    vigor: int
    consumable_limit: int
    brazier_percent: int
    reference_level: int
    duration_minutes: Decimal
    efficiency: Decimal
    crowns_factor: Decimal
    basic_materials: int
    catalysts: int
    cores: int
    fragments: int
    pity_points: int
    equipment_bands: tuple[tuple[int, str], ...]
    rune_chance: int
    rune_rarity_bands: tuple[tuple[int, str], ...]
    recipe_chance: int
    pressure_start: int
    boss_hp_multiplier: Decimal
    boss_attack_multiplier: Decimal


DIFFICULTIES = {
    "stable": DungeonDifficulty(
        "stable",
        "Estável",
        VIGOR_COST_PER_ACTION,
        6,
        70,
        6,
        D(30),
        D(1),
        D("0.80"),
        8,
        2,
        1,
        2,
        1,
        ((2500, "Comum"), (5000, "Raro"), (2200, "Épico"), (280, "Lendário"), (20, "Mítico")),
        20,
        ((7000, "Rara"), (2800, "Épica"), (200, "Lendária")),
        8,
        12,
        D(1),
        D(1),
    ),
    "fractured": DungeonDifficulty(
        "fractured",
        "Fraturada",
        VIGOR_COST_PER_ACTION,
        5,
        40,
        6,
        D(35),
        D("1.05"),
        D("1.20"),
        11,
        3,
        2,
        4,
        2,
        ((1000, "Comum"), (4500, "Raro"), (3800, "Épico"), (650, "Lendário"), (50, "Mítico")),
        35,
        ((5500, "Rara"), (4000, "Épica"), (500, "Lendária")),
        15,
        10,
        D("1.15"),
        D("1.08"),
    ),
    "rupture": DungeonDifficulty(
        "rupture",
        "Ruptura",
        VIGOR_COST_PER_ACTION,
        4,
        20,
        60,
        D("42.5"),
        D("1.10"),
        D("1.80"),
        14,
        4,
        4,
        7,
        4,
        ((0, "Comum"), (2000, "Raro"), (6000, "Épico"), (1900, "Lendário"), (100, "Mítico")),
        50,
        ((3500, "Rara"), (5500, "Épica"), (1000, "Lendária")),
        25,
        8,
        D("1.30"),
        D("1.15"),
    ),
}


def stable_draw(seed: str, purpose: str, modulo: int) -> int:
    if modulo < 1:
        raise ValueError("A deterministic draw requires a positive range.")
    return int.from_bytes(sha256(f"{seed}:{purpose}".encode()).digest()[:8], "big") % modulo


def stable_percent(seed: str, purpose: str) -> bool:
    return stable_draw(seed, purpose, 10_000) < 100


def dungeon_completion_xp(
    reference_level: int,
    difficulty: str,
    *,
    first_clear: bool = False,
    legacy_factor: Decimal | None = None,
) -> int:
    profile = DIFFICULTIES[difficulty]
    h = D("0.905903") + D("0.094097") * reference_level
    xp_requirement = D(level_xp(reference_level))
    xp_per_hour = xp_requirement / h
    raw = xp_per_hour * profile.duration_minutes / D(60) * profile.efficiency
    if first_clear:
        raw *= D("1.60")
    if legacy_factor is not None:
        raw *= legacy_factor
    return ceil_int(raw)


def dungeon_crowns(reference_level: int, difficulty: str) -> int:
    profile = DIFFICULTIES[difficulty]
    return ceil_crowns(profile.crowns_factor, reference_level)


def roll_weighted(seed: str, purpose: str, bands: tuple[tuple[int, str], ...]) -> str:
    draw = stable_draw(seed, purpose, 10_000)
    cursor = 0
    for weight, value in bands:
        cursor += weight
        if draw < cursor:
            return value
    if cursor != 10_000:
        raise ValueError("Dungeon reward weights must total 10000 basis points.")
    return bands[-1][1]


def roll_brazier(seed: str, difficulty: str) -> bool:
    return (
        stable_draw(seed, "brazier.exists", 10_000) < DIFFICULTIES[difficulty].brazier_percent * 100
    )


def rarity_with_pity(
    seed: str,
    difficulty: str,
    legendary_plus_points: int,
    mythic_points: int,
) -> tuple[str, int, int]:
    """Roll one guaranteed reward and settle independent global Dungeon pity."""
    profile = DIFFICULTIES[difficulty]
    rarity = roll_weighted(seed, "equipment.rarity", profile.equipment_bands)
    legendary_progress = legendary_plus_points + profile.pity_points
    mythic_progress = mythic_points + profile.pity_points
    if mythic_progress >= 200:
        return "Mítico", 0, 0
    if rarity == "Mítico":
        return rarity, 0, 0
    if rarity == "Lendário":
        return rarity, 0, mythic_progress
    if legendary_progress >= 24:
        return "Lendário", 0, mythic_progress
    return rarity, legendary_progress, mythic_progress


def material_for_ordinal(
    seed: str, ordinal: int, pool: tuple[str, ...] = BASIC_MATERIALS
) -> str:
    if not pool:
        raise ValueError("Dungeon basic-material pools cannot be empty.")
    return pool[stable_draw(seed, f"material.basic.{ordinal}", len(pool))]


def weighted_material_for_ordinal(
    seed: str,
    ordinal: int,
    pool: tuple[tuple[str, int], ...],
) -> str:
    """Draw one basic material deterministically from a basis-point pool."""
    if not pool or any(weight < 0 for _material_id, weight in pool):
        raise ValueError("Dungeon weighted material pools must be non-empty and non-negative.")
    if sum(weight for _material_id, weight in pool) != 10_000:
        raise ValueError("Dungeon weighted material weights must total 10000 basis points.")
    draw = stable_draw(seed, f"material.basic.{ordinal}", 10_000)
    cursor = 0
    for material_id, weight in pool:
        cursor += weight
        if draw < cursor:
            return material_id
    raise AssertionError("A validated weighted material pool must resolve a draw.")


def rune_grade(reference_level: int) -> int:
    return min(6, max(1, (reference_level - 1) // 10 + 1))


# Prefixo e Grau de Pó e Catalisador, como caem na Caçada e como as receitas pedem.
_GRADE_MATERIALS = (
    ("tdo", "i"), ("vde", "ii"), ("nareth", "iii"), ("varzeas", "iv"), ("tdo", "v"), ("tdo", "vi")
)  # fmt: skip


def fragment_material_id(reference_level: int) -> str:
    region, roman = _GRADE_MATERIALS[rune_grade(reference_level) - 1]
    return f"material.{region}.fragmento_aprimoramento_{roman}"


def legacy_fragment_material_id(reference_level: int) -> str:
    """Pó dos Graus II a IV entregue pela desmontagem até 2026-12-23, com o id do Ocaso."""
    _, roman = _GRADE_MATERIALS[rune_grade(reference_level) - 1]
    return f"material.tdo.fragmento_aprimoramento_{roman}"


# Códigos antigos (Graus II a IV com o prefixo do Ocaso) que jogadores ainda podem ter.
LEGACY_GRADE_MATERIALS = {
    f"material.tdo.{kind}_{roman}": f"material.{region}.{kind}_{roman}"
    for region, roman in _GRADE_MATERIALS
    if region != "tdo"
    for kind in ("fragmento_aprimoramento", "catalisador_elite")
}


def current_material_id(material_id: str) -> str:
    return LEGACY_GRADE_MATERIALS.get(material_id, material_id)


def catalyst_material_id(reference_level: int) -> str:
    region, roman = _GRADE_MATERIALS[rune_grade(reference_level) - 1]
    return f"material.{region}.catalisador_elite_{roman}"
