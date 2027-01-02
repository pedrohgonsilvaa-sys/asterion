"""Pure Baseline v2.0 arithmetic (escala Nv.1-60 v1.0.0 FINAL). No economy/XP here."""

from dataclasses import dataclass
from decimal import Decimal, localcontext
from hashlib import sha256
from uuid import UUID

from asterion.domain.equipment_stats import EquipmentStatContribution
from asterion.domain.growth import (  # noqa: F401  (reexport)
    GROWTH_BASE,
    LEGACY_GROWTH_BASE,
    growth,
    growth_with_base,
    point_secondary_scale,
)
from asterion.domain.paths import PATH_DEFINITIONS
from asterion.domain.rounding import game_ceil
from asterion.domain.talents import (
    static_talent_modifiers,
    static_talent_secondary_modifiers,
)

D = Decimal
ZERO = D(0)
PRECISION = 50
STAT_NAMES = ("hp", "attack", "defense", "agility")
COMBAT_STAT_NAMES = STAT_NAMES + ("per", "crit", "evasion", "block")
# Baseline v2.0 (escala FINAL §2.1): Classe no Nv.60. Desde 2027-01-01 (pedido do Pedro), HP, ATQ,
# DEF, AGI e dano valem 10 vezes a tabela original: com números de 6 a 9 no Nv.1, o arredondamento
# escondia a diferença entre um golpe de 100% e um de 110%. As proporções são as mesmas.
CLASS_60 = {
    "sentinela": (6980, 1090, 890, 730),
    "errante": (6140, 1260, 770, 870),
    "vigia": (6270, 1250, 790, 850),
    "tecelao": (6010, 1300, 750, 790),
    "oraculo": (6390, 1190, 800, 820),
    "luminar": (6650, 1140, 840, 760),
}
# "Personagem médio" K(n) no Nv.60, usado para montar criaturas (§2.2).
NEUTRAL_60 = (6400, 1200, 800, 800)
# Redução por DEF: DEF / (DEF + 1200 × G(nível do atacante)) (§2.4).
DEFENSE_CONSTANT_60 = 1200
# Teto de Defender + Bloqueio somados, à parte a DEF.
ACTIVE_MITIGATION_CAP = D("0.70")


@dataclass(frozen=True)
class CombatStats:
    hp: Decimal
    attack: Decimal
    defense: Decimal
    agility: Decimal
    # Secondary combat attributes are percentage points, not fractions.
    per: Decimal = ZERO
    crit: Decimal = D(5)
    evasion: Decimal = ZERO
    block: Decimal = ZERO

    def values(self) -> tuple[Decimal, ...]:
        return self.hp, self.attack, self.defense, self.agility

    def combat_values(self) -> tuple[Decimal, ...]:
        return self.values() + (self.per, self.crit, self.evasion, self.block)


@dataclass(frozen=True)
class StatMultipliers:
    """Multiplicative enemy vectors; neutral factors are 1, unlike CombatStats."""

    hp: Decimal
    attack: Decimal
    defense: Decimal
    agility: Decimal

    def values(self) -> tuple[Decimal, ...]:
        return self.hp, self.attack, self.defense, self.agility


# Kept as a source-compatible domain name for existing callers and snapshots.
Stats = CombatStats


LEGACY_COMBAT_RULESET = "gdd-1.4.3-baseline-1.0"
# Ruleset anterior à Baseline v2.0: combates gravados com ele mantêm as regras
# de Arte/Caminho do ruleset atual (só a escala numérica mudou).
PREVIOUS_COMBAT_RULESET = "gdd-1.4.9-baseline-1.0"
CURRENT_COMBAT_RULESET = "gdd-1.7.1-baseline-2.0"
SUPPORTED_LEGACY_COMBAT_RULESETS = frozenset(
    {
        LEGACY_COMBAT_RULESET,
        "gdd-1.4.2-baseline-1.0",
        "gdd-1.4.6-baseline-1.0",
        PREVIOUS_COMBAT_RULESET,
    }
)
# Rulesets que usam as mecânicas atuais de Arte/Caminho no motor de combate.
CURRENT_MECHANICS_COMBAT_RULESETS = frozenset(
    {CURRENT_COMBAT_RULESET, PREVIOUS_COMBAT_RULESET}
)


def class_stats(character_class: str, level: int) -> CombatStats:
    """Classe(n) = CLASS_60 × G(n), exato: o ceil é feito só no fim da composição."""
    with localcontext() as ctx:
        ctx.prec = PRECISION
        return CombatStats(*(D(value) * growth(level) for value in CLASS_60[character_class]))


# Bônus permanentes de cada Raça; o resto da passiva (Eco do Véu, Tenacidade, Fome Hemária e
# Primeiro Clarão) fica em ``combat``. Medir com scripts/sim_variantes.py racas: nenhuma Raça
# deve passar as outras por mais que uns 5 pontos de vitória na Arena.
RACE_BONUSES: dict[str, dict[str, Decimal]] = {
    "remanescente": dict.fromkeys(STAT_NAMES, D("0.01")),
    "velado": {"evasion_points": D(2)},
    "cinereo": {"defense": D("0.03")},
    "alvorano": {"agility": D("0.05")},
}


def racial_stats(stats: CombatStats, race: str) -> CombatStats:
    # Racial composition keeps full precision; the central resolver performs
    # the single final primary-stat rounding step after all static modifiers.
    with localcontext() as ctx:
        ctx.prec = PRECISION
        bonus = RACE_BONUSES.get(race)
        if bonus is not None:
            return CombatStats(
                stats.hp * (1 + bonus.get("hp", ZERO)),
                stats.attack * (1 + bonus.get("attack", ZERO)),
                stats.defense * (1 + bonus.get("defense", ZERO)),
                stats.agility * (1 + bonus.get("agility", ZERO)),
                stats.per,
                stats.crit,
                stats.evasion + bonus.get("evasion_points", ZERO),
                stats.block,
            )
        return stats


def finalize_primary_stats(stats: CombatStats) -> CombatStats:
    """Close final static HP/ATQ/DEF/AGI to integers: cut at 9 places, then ceil."""
    with localcontext() as ctx:
        ctx.prec = PRECISION
        hp, attack, defense, agility = (game_ceil(value) for value in stats.values())
        return CombatStats(
            max(D(1), hp),
            max(ZERO, attack),
            max(ZERO, defense),
            max(ZERO, agility),
            stats.per,
            stats.crit,
            stats.evasion,
            stats.block,
        )


def resolve_combat_stats(
    character_class: str,
    level: int,
    race: str,
    equipment: EquipmentStatContribution | None = None,
    selected_path: str | None = None,
    talent_ids: tuple[str, ...] = (),
) -> CombatStats:
    """Validate saved Talent choices, then resolve all static attribute stages."""
    modifiers = static_talent_modifiers(character_class, level, talent_ids)
    secondary_modifiers = static_talent_secondary_modifiers(
        character_class, level, talent_ids
    )
    return _resolve_combat_stats_with_static_talent_modifiers(
        character_class,
        level,
        race,
        equipment,
        selected_path,
        modifiers,
        secondary_modifiers,
    )


def _resolve_combat_stats_with_static_talent_modifiers(
    character_class: str,
    level: int,
    race: str,
    equipment: EquipmentStatContribution | None,
    selected_path: str | None,
    talent_modifiers: tuple[Decimal, Decimal, Decimal, Decimal],
    secondary_talent_modifiers: tuple[Decimal, Decimal, Decimal, Decimal] = (
        ZERO,
        ZERO,
        ZERO,
        ZERO,
    ),
) -> CombatStats:
    """Compose already-authorized static modifiers without intermediate rounding.

    Kept private so tests can exercise a tier's pure arithmetic while the normal
    entry point continues to reject selections whose tier is not enabled.
    """
    base = class_stats(character_class, level)
    path = PATH_DEFINITIONS.get(selected_path or "")
    if path is not None:
        if path.character_class != character_class:
            raise ValueError("Selected Path does not belong to the character Class.")
        # Inherent Path percentages affect the class portion only and do not add
        # a new intermediate rounding step before flat equipment is composed.
        base = CombatStats(
            base.hp * (D(1) + path.hp),
            base.attack * (D(1) + path.attack),
            base.defense * (D(1) + path.defense),
            base.agility * (D(1) + path.agility),
            base.per,
            base.crit,
            base.evasion,
            base.block,
        )
    attack_percent, hp_percent, defense_percent, agility_percent = talent_modifiers
    if any(talent_modifiers):
        base = CombatStats(
            base.hp * (D(1) + hp_percent),
            base.attack * (D(1) + attack_percent),
            base.defense * (D(1) + defense_percent),
            base.agility * (D(1) + agility_percent),
            base.per,
            base.crit,
            base.evasion,
            base.block,
        )
    if any(secondary_talent_modifiers):
        base = CombatStats(
            *base.values(),
            base.per + secondary_talent_modifiers[0],
            base.crit + secondary_talent_modifiers[1],
            base.evasion + secondary_talent_modifiers[2],
            base.block + secondary_talent_modifiers[3],
        )
    equipment = equipment or EquipmentStatContribution()
    with localcontext() as ctx:
        ctx.prec = PRECISION
        composed = CombatStats(
            *(
                left + right
                for left, right in zip(base.combat_values(), equipment.values(), strict=True)
            )
        )
        # Rune and Enchantment powers are distinct post-enhancement stages.
        # Main attributes are fractions of the currently composed total;
        # secondary combat chances are additive percentage points.
        composed = CombatStats(
            *(
                value * (D(1) + percent) + points
                for value, percent, points in zip(
                    composed.combat_values(),
                    equipment.rune_percent,
                    equipment.rune_points,
                    strict=True,
                )
            )
        )
        composed = CombatStats(
            *(
                value * (D(1) + percent) + points
                for value, percent, points in zip(
                    composed.combat_values(),
                    equipment.enchantment_percent,
                    equipment.enchantment_points,
                    strict=True,
                )
            )
        )
        composed = CombatStats(
            *(
                value * (D(1) + percent) + points
                for value, percent, points in zip(
                    composed.combat_values(),
                    equipment.buff_percent,
                    equipment.buff_points,
                    strict=True,
                )
            )
        )
    return finalize_primary_stats(racial_stats(composed, race))


def neutral_stats(level: int) -> CombatStats:
    with localcontext() as ctx:
        ctx.prec = PRECISION
        return CombatStats(*(D(value) * growth(level) for value in NEUTRAL_60))


def enemy_stats(level: int, *multipliers: StatMultipliers) -> CombatStats:
    with localcontext() as ctx:
        ctx.prec = PRECISION
        values = list(neutral_stats(level).values())
        for multiplier in multipliers:
            values = [
                value * factor
                for value, factor in zip(
                    values,
                    multiplier.values(),
                    strict=True,
                )
            ]
        # Um ceil só, depois de todas as escalas (categoria, arquétipo, variante,
        # grupo, dificuldade, Masmorra, Evento...).
        return CombatStats(*(game_ceil(value) for value in values))


def effective_defense(defense: Decimal, per: Decimal = ZERO) -> Decimal:
    """Apply attacker PER in percentage points before natural DEF mitigation."""
    with localcontext() as ctx:
        ctx.prec = PRECISION
        penetration = min(D(30), max(ZERO, per))
        return max(ZERO, defense) * (D(1) - penetration / D(100))


def combine_active_mitigation(*reductions: Decimal) -> Decimal:
    """Combine active reductions multiplicatively, capped separately from DEF."""
    with localcontext() as ctx:
        ctx.prec = PRECISION
        remaining = D(1)
        for reduction in reductions:
            remaining *= D(1) - min(D(1), max(ZERO, reduction))
        return min(ACTIVE_MITIGATION_CAP, max(ZERO, D(1) - remaining))


def chance_from_percentage_points(value: Decimal) -> Decimal:
    """Convert a percentage-point chance to a probability in [0, 1]."""
    return min(D(100), max(ZERO, value)) / D(100)


def defense_reduction(defense: Decimal, attacker_level: int) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = PRECISION
        return defense / (defense + D(DEFENSE_CONSTANT_60) * growth(attacker_level))


def direct_damage(
    attack: Decimal,
    coefficient: Decimal,
    defense: Decimal,
    attacker_level: int,
    *,
    critical: bool = False,
    mitigation: Decimal = ZERO,
    penetration: Decimal = ZERO,
    explicitly_zero: bool = False,
) -> int:
    if explicitly_zero:
        return 0
    with localcontext() as ctx:
        ctx.prec = PRECISION
        raw = attack * coefficient
        if critical:
            raw *= D("1.5")
        effective = effective_defense(defense, penetration)
        active_mitigation = min(ACTIVE_MITIGATION_CAP, max(ZERO, mitigation))
        value = (
            raw * (D(1) - defense_reduction(effective, attacker_level)) * (D(1) - active_mitigation)
        )
        return max(1, int(game_ceil(value)))


def dot_damage(
    snapshots: list[Decimal] | tuple[Decimal, ...],
    coefficient: Decimal,
    defense: Decimal,
    attacker_level: int,
    *,
    penetration: Decimal = ZERO,
) -> int:
    """Official DoT tick: ATQ snapshot(s), no crit, using 50% effective normal DEF."""
    if not snapshots:
        return 0
    with localcontext() as ctx:
        ctx.prec = PRECISION
        raw = sum((snapshot * coefficient for snapshot in snapshots), ZERO)
        effective = effective_defense(defense, penetration)
        value = raw * (D(1) - defense_reduction(effective * D("0.50"), attacker_level))
        return max(1, int(game_ceil(value)))


def stable_priority(combat_id: UUID, fighter_id: str) -> int:
    return int.from_bytes(sha256(f"{combat_id}:initiative:{fighter_id}".encode()).digest())


@dataclass
class CombatRng:
    combat_id: UUID
    cursor: int = 0

    def chance(self, probability: Decimal, purpose: str) -> bool:
        """Counter-based SHA-256 draws, with rejection to avoid modulo bias."""
        if not D(0) <= probability <= D(1):
            raise ValueError("Invalid probability")
        numerator, denominator = probability.as_integer_ratio()
        limit = (2**256 // denominator) * denominator
        attempt = 0
        while True:
            seed = f"{self.combat_id}:{self.cursor}:{purpose}:{attempt}"
            value = int.from_bytes(sha256(seed.encode()).digest())
            if value < limit:
                self.cursor += 1
                return value % denominator < numerator
            attempt += 1

    def spread(self, width: Decimal, purpose: str) -> Decimal:
        """A factor drawn evenly from ``1 - width`` to ``1 + width`` (201 steps).

        It keeps the cursor still, so the hit and critical rolls stay the same.
        """
        seed = f"{self.combat_id}:{self.cursor}:{purpose}:spread"
        step = int.from_bytes(sha256(seed.encode()).digest()) % 201 - 100
        return D(1) + width * step / 100
