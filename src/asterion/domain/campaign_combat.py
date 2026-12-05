"""Shared rules for campaign boss encounters."""

from decimal import Decimal, localcontext

from asterion.domain.combat_math import PRECISION, CombatStats, StatMultipliers
from asterion.domain.rounding import game_ceil

D = Decimal

CAMPAIGN_BOSS_HP_SCALE = (D("1.00"), D("1.55"), D("2.10"), D("2.65"))
CAMPAIGN_BOSS_ATTACK_SCALE = (D("1.00"), D("1.04"), D("1.08"), D("1.12"))


def campaign_boss_scaling(group_size: int) -> tuple[Decimal, Decimal]:
    """Return the frozen HP and ATQ factors for a one-to-four person roster."""
    if not 1 <= group_size <= 4:
        raise ValueError("Campaign boss rosters contain one to four characters.")
    return CAMPAIGN_BOSS_HP_SCALE[group_size - 1], CAMPAIGN_BOSS_ATTACK_SCALE[group_size - 1]


def campaign_boss_multipliers(group_size: int) -> StatMultipliers:
    """HP/ATQ factors as an enemy scale, applied before the single final ceil."""
    hp_factor, attack_factor = campaign_boss_scaling(group_size)
    return StatMultipliers(hp_factor, attack_factor, D(1), D(1))


def scale_campaign_boss_stats(stats: CombatStats, group_size: int) -> CombatStats:
    """Scale already-closed Solo HP/ATQ and close both with the global ceil.

    Combat creation applies ``campaign_boss_multipliers`` inside ``enemy_stats``
    instead (one ceil only); this helper is kept for displays of closed stats.

    DEF, AGI and percentage-point statistics retain the canonical Solo values.
    A Solo encounter returns the materialized canonical stats byte-for-byte.
    """
    hp_factor, attack_factor = campaign_boss_scaling(group_size)
    if group_size == 1:
        return stats
    with localcontext() as context:
        context.prec = PRECISION
        return CombatStats(
            game_ceil(stats.hp * hp_factor),
            game_ceil(stats.attack * attack_factor),
            stats.defense,
            stats.agility,
            stats.per,
            stats.crit,
            stats.evasion,
            stats.block,
        )
