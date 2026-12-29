"""Expedição assíncrona (GDD v1.6.0 §22.2, §49.15).

Windows, the score scale and the rewards come from §49.15. The author decided on
2026-11-09 what the source leaves open:

- the Leader or an Officer picks the roster, up to Monday 18:00;
- each stage offers three options, whose text hints at the best one;
- a stage's score is the roster average; a missing answer uses the default.

Decisões do autor em 2026-12-24: depois do terceiro estágio, o grupo enfrenta um chefe, todos
ao mesmo tempo. A luta começa duas horas após a viagem, ou antes, se todos entrarem. Vencer
garante ao menos Concluída e dá XP; perder derruba o resultado em um nível.

As Rotas ficam em ``expedition_catalog.EXPEDITION_ROUTE_CATALOG``.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from decimal import Decimal
from enum import StrEnum
from zoneinfo import ZoneInfo

from asterion.domain.balance import belt_attack
from asterion.domain.combat_math import CombatStats, StatMultipliers, enemy_stats
from asterion.domain.economy import ceil_crowns
from asterion.domain.engagement import Bundle
from asterion.domain.leveling import level_xp
from asterion.domain.oaths import BOSS_BASE, GROUP_ATTACK_STEP, GROUP_HP_STEP, level_factor
from asterion.domain.road import ARCHETYPE, CATEGORY, Creature
from asterion.domain.rounding import ceil_int
from asterion.domain.world_events import reward_xp as _fixed_percent_xp

D = Decimal

EXPEDITION_TIMEZONE = ZoneInfo("America/Sao_Paulo")
RULESET = "expedition_v1"

# Monday is 0.
START_WEEKDAY = 0
START_TIME = time(18, 0)
DURATION = timedelta(hours=72)
STAGE_DURATION = timedelta(hours=24)
STAGE_COUNT = 3
ROSTER_MIN = 3
ROSTER_MAX = 6
MIN_ACTIVE_STAGES = 2
DEFAULT_POINTS = 20
# A sala do chefe abre no fim da viagem; a luta começa depois desta espera.
BOSS_DELAY = timedelta(hours=2)
# Atraso normal do agendador; além disto (servidor fora do ar) a espera recomeça inteira.
_ON_TIME = timedelta(minutes=5)
# Rodadas seguidas sem escolher até sair da luta, como no Flagelo.
IDLE_ROUNDS = 3
# Trava técnica: uma luta que nunca termina não pode segurar a Guilda até a semana seguinte.
FIGHT_LIMIT = timedelta(hours=24)


class OptionQuality(StrEnum):
    FAVORABLE = "favorable"
    NEUTRAL = "neutral"
    POOR = "poor"


QUALITY_POINTS = {
    OptionQuality.FAVORABLE: 100,
    OptionQuality.NEUTRAL: 50,
    OptionQuality.POOR: 25,
}


class ExpeditionResult(StrEnum):
    FAILED = "failed"
    COMPLETED = "completed"
    DEEP = "deep"
    EXCEPTIONAL = "exceptional"


RESULT_LABELS = {
    ExpeditionResult.FAILED: "Fracassada",
    ExpeditionResult.COMPLETED: "Concluída",
    ExpeditionResult.DEEP: "Profunda",
    ExpeditionResult.EXCEPTIONAL: "Excepcional",
}
TREASURY_BY_RESULT = {
    ExpeditionResult.FAILED: 0,
    ExpeditionResult.COMPLETED: 15,
    ExpeditionResult.DEEP: 30,
    ExpeditionResult.EXCEPTIONAL: 50,
}
_REWARDS = {
    ExpeditionResult.COMPLETED: (D("0.50"), 3, 0),
    ExpeditionResult.DEEP: (D("0.80"), 5, 1),
    ExpeditionResult.EXCEPTIONAL: (D("1.25"), 8, 3),
}


@dataclass(frozen=True, slots=True)
class ExpeditionOption:
    option_id: str
    label: str
    quality: OptionQuality
    emoji: str = "🧭"


@dataclass(frozen=True, slots=True)
class ExpeditionStage:
    flavor: str
    options: tuple[ExpeditionOption, ...]

    def __post_init__(self) -> None:
        if sorted(option.quality for option in self.options) != sorted(OptionQuality):
            raise ValueError("A stage has one favorable, one neutral and one poor option.")
        if len({option.option_id for option in self.options}) != len(self.options):
            raise ValueError("Option ids must be unique within a stage.")

    def option(self, option_id: str) -> ExpeditionOption | None:
        return next((row for row in self.options if row.option_id == option_id), None)


@dataclass(frozen=True, slots=True)
class ExpeditionBoss:
    """O chefe do fim da Rota e os textos de cada tela dele."""

    creature: Creature
    emoji: str
    approach: str
    room: str
    combat: str
    defeat: str
    crowd_found: tuple[str, ...]  # variantes do aviso; 2 parágrafos, com {guild}
    crowd_won: str
    crowd_lost: str

    @property
    def name(self) -> str:
        return self.creature.name


@dataclass(frozen=True, slots=True)
class ExpeditionRoute:
    route_id: str
    name: str
    stages: tuple[ExpeditionStage, ...]
    return_flavor: str
    lore: str = ""
    boss: ExpeditionBoss | None = None

    def __post_init__(self) -> None:
        if len(self.stages) != STAGE_COUNT:
            raise ValueError("A Route has exactly three stages.")

    def stage(self, number: int) -> ExpeditionStage:
        return self.stages[number - 1]


def next_start(now: datetime) -> datetime:
    """The first Monday 18:00 strictly after ``now``."""
    local = now.astimezone(EXPEDITION_TIMEZONE)
    for days_ahead in range(0, 9):
        day = (local + timedelta(days=days_ahead)).date()
        if day.weekday() != START_WEEKDAY:
            continue
        slot = datetime.combine(day, START_TIME, EXPEDITION_TIMEZONE)
        if slot > local:
            return slot
    raise RuntimeError("The weekly schedule always has a next start.")


def week_key(start: datetime) -> str:
    return start.astimezone(EXPEDITION_TIMEZONE).strftime("%Y%m%d")


def route_for_start(
    catalog: tuple[ExpeditionRoute, ...], start: datetime
) -> ExpeditionRoute | None:
    """Deterministic rotation, so every process picks the same Route."""
    if not catalog:
        return None
    week = start.astimezone(EXPEDITION_TIMEZONE).date().toordinal() // 7
    return catalog[week % len(catalog)]


def stage_at(starts_at: datetime, now: datetime) -> int:
    """The stage open at ``now``; 0 before the start, 4 after the end."""
    if now < starts_at:
        return 0
    return min(STAGE_COUNT + 1, int((now - starts_at) / STAGE_DURATION) + 1)


def stage_ends_at(starts_at: datetime, stage: int) -> datetime:
    return starts_at + STAGE_DURATION * stage


def final_score(points_by_stage: Iterable[Iterable[int]]) -> int:
    """Sum of each stage's roster average, rounded down once at the end."""
    total = sum((D(sum(points)) / D(len(points)) for points in map(tuple, points_by_stage)), D(0))
    return int(total)


def result_for(score: int) -> ExpeditionResult:
    if score >= 240:
        return ExpeditionResult.EXCEPTIONAL
    if score >= 180:
        return ExpeditionResult.DEEP
    if score >= 100:
        return ExpeditionResult.COMPLETED
    return ExpeditionResult.FAILED


def treasury_reward(result: ExpeditionResult) -> int:
    return TREASURY_BY_RESULT[result]


def is_eligible(active_stages: int) -> bool:
    return active_stages >= MIN_ACTIVE_STAGES


def reward_bundle(level: int, result: ExpeditionResult) -> Bundle | None:
    reward = _REWARDS.get(result)
    if reward is None:
        return None
    multiplier, basics, fragments = reward
    return Bundle(
        crowns=ceil_crowns(multiplier, level),
        basics=basics,
        fragments=fragments,
    )


def boss_starts_at(ends_at: datetime, opened_at: datetime | None = None) -> datetime:
    """Hora em que a luta começa com quem estiver na sala."""
    late = opened_at is not None and opened_at - ends_at > _ON_TIME
    return (opened_at if late else ends_at) + BOSS_DELAY


def outcome_after_boss(travel: ExpeditionResult, *, won: bool) -> ExpeditionResult:
    """Vencer garante ao menos Concluída; perder derruba o resultado da viagem em um nível."""
    order = tuple(ExpeditionResult)
    index = order.index(travel)
    return order[max(index, 1)] if won else order[max(index - 1, 0)]


def reward_xp(level: int) -> int:
    """8% do XP do nível, só na vitória, como nos Flagelos."""
    return _fixed_percent_xp(level_xp(level))


def _group_scale(roster_size: int) -> StatMultipliers:
    """A conta de grupo do Juramento (§49.6), continuada até o limite da Expedição."""
    if not 1 <= roster_size <= ROSTER_MAX:
        raise ValueError("A luta da Expedição tem de um a seis participantes.")
    extra = roster_size - 1
    return StatMultipliers(
        D(1) + GROUP_HP_STEP * extra, D(1) + GROUP_ATTACK_STEP * extra, D(1), D(1)
    )


# Ajuste sobre a conta de grupo: é uma luta só, com vida e Poções cheias, então o chefe bate mais
# forte e tem menos HP que o do Juramento. Medir com ``scripts/sim_chefes.py``.
BOSS_HP_FACTOR = D("0.75")
BOSS_ATTACK_FACTOR = tuple(map(D, ("1.35", "1.75", "2.18", "2.40", "2.57", "2.56")))


def boss_level(levels: tuple[int, ...]) -> int:
    """The group's average level, pulled a sixth of the way to the strongest member.

    With the plain average, one strong player carried any mixed group: 100% of wins against
    62% to 71% for three players of the same level (``scripts/sim_chefes.py --mistura``).
    """
    if not levels:
        raise ValueError("A Expedição needs at least one participant.")
    average = D(sum(levels)) / len(levels)
    return ceil_int(average + (max(levels) - average) / 6)


def boss_stats(creature: Creature, level: int, roster_size: int) -> CombatStats:
    scale = _group_scale(roster_size)
    by_level = level_factor(level)
    return enemy_stats(
        level,
        BOSS_BASE,
        ARCHETYPE[creature.archetype],
        scale,
        StatMultipliers(
            BOSS_HP_FACTOR * by_level,
            BOSS_ATTACK_FACTOR[roster_size - 1] * by_level * belt_attack(level, "0.5"),
            D(1),
            D(1),
        ),
    )


def boss_engine_multipliers(roster_size: int) -> StatMultipliers:
    """Os mesmos fatores sobre a categoria de chefe do motor, para o turno de abertura."""
    scale = _group_scale(roster_size)
    return StatMultipliers(BOSS_BASE.hp / CATEGORY["boss"].hp * scale.hp, scale.attack, D(1), D(1))
