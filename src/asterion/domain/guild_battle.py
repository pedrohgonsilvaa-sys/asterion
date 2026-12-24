"""Batalha de Guildas pure rules (GDD v1.6.0 §15, §49.14).

Author decisions for gaps the GDD leaves open (2026-11-09):

- only the Leader registers the Guild (§55.5);
- Inscrição opens 30 minutes before the battle (20:30) and closes at its start
  (21:00), America/Sao_Paulo, the Arena time zone; pairing runs when it closes and
  the battle starts right away, with no Entry Confirmation (author, 2026-12-18);
- registered Guilds are sorted by technical rating and neighbours are paired;
- nobody is left out of an odd count (author, 2026-12-24): the last three Guilds form a
  trio and all fight each other, one battle at a time. Each trio battle gives half of
  the points, and the trio counts as one real battle. Only a Guild that registers
  alone still gets the bye;
- the technical rating uses the Arena Elo, ``round(K x (S - E))``, with S 1/0.5/0
  and no floor;
- both Fronts start at 21:00; the Champion fights after both have ended;
- a combatant who is no longer eligible at pairing is replaced by an eligible
  reserve; a busy combatant still enters; a side with no valid combatant for a Front
  loses it, and both sides absent score 0/0 on it;
- an AFK combatant is withdrawn as defeated and the team fights on;
- inside each Front everybody acts at the same time: one shared 30 s round, resolved
  early when all have chosen (author, 2026-12-23; domain/simultaneous_round.py);
- Render leaves the fight for good, when the round resolves (author, 2026-12-24);
- final rewards are cosmetic only (§15: no power snowball), delivered when the
  Crônica is finalized; the author delegated the tiers and names on 2026-11-11.
- standings tie-break by technical rating, then by Guild id.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from decimal import Decimal
from enum import StrEnum
from uuid import UUID
from zoneinfo import ZoneInfo

from asterion.domain.arena import _rating_delta

GUILD_BATTLE_TIMEZONE = ZoneInfo("America/Sao_Paulo")
# Wednesday and Sunday, 21:00 (§49.14). Python weekday(): Monday is 0.
BATTLE_WEEKDAYS = frozenset({2, 6})
BATTLE_START_TIME = time(21, 0)
REGISTRATION_OPENS_BEFORE = timedelta(minutes=30)  # 20:30
REGISTRATION_CLOSES_BEFORE = timedelta(0)  # 21:00, the start of the battle

# Decisão do autor 2026-11-26 §34.1: a Batalha de Guildas não exige nível mínimo.
# Rodada simultânea (autor, 2026-12-23): todos escolhem juntos, em até 30 s; a rodada
# resolve antes se todos já tiverem escolhido.
TURN_TTL = timedelta(seconds=30)
COMBATANTS = 5
MAX_RESERVES = 2

INITIAL_RATING = 1500
RATING_K_EARLY = 48
RATING_K_LATE = 32
RATING_EARLY_BATTLES = 5

WIN_POINTS = 3
DRAW_POINTS = 1
LOSS_POINTS = 0
BYE_POINTS = 0
MIN_REAL_BATTLES_FOR_REWARD = 10
MIN_INDIVIDUAL_PARTICIPATIONS = 4

HALF = Decimal("0.5")


class FightKind(StrEnum):
    FRONT_I = "front_1"
    FRONT_II = "front_2"
    CHAMPION = "champion"


FRONT_SIZES: dict[FightKind, int] = {FightKind.FRONT_I: 2, FightKind.FRONT_II: 3}
FRONTS: tuple[FightKind, ...] = (FightKind.FRONT_I, FightKind.FRONT_II)


@dataclass(frozen=True, slots=True)
class BattleSchedule:
    starts_at: datetime
    registration_opens_at: datetime
    registration_closes_at: datetime


def schedule_for(starts_at: datetime) -> BattleSchedule:
    return BattleSchedule(
        starts_at,
        starts_at - REGISTRATION_OPENS_BEFORE,
        starts_at - REGISTRATION_CLOSES_BEFORE,
    )


def next_battle_start(now: datetime) -> datetime:
    """The first Batalha de Guildas that starts strictly after ``now``."""
    local = now.astimezone(GUILD_BATTLE_TIMEZONE)
    for offset in range(8):
        day = (local + timedelta(days=offset)).date()
        if day.weekday() not in BATTLE_WEEKDAYS:
            continue
        start = datetime.combine(day, BATTLE_START_TIME, GUILD_BATTLE_TIMEZONE)
        if start > now:
            return start.astimezone(now.tzinfo)
    raise AssertionError("A battle day exists in every week.")


def open_registration(now: datetime) -> BattleSchedule | None:
    """The battle whose registration window holds ``now``, if any."""
    schedule = schedule_for(next_battle_start(now))
    if schedule.registration_opens_at <= now < schedule.registration_closes_at:
        return schedule
    return None


def rating_k(real_battles: int) -> int:
    return RATING_K_EARLY if real_battles < RATING_EARLY_BATTLES else RATING_K_LATE


def rating_after_battle(rating: int, opponent: int, score: Decimal, real_battles: int) -> int:
    """Technical Guild rating after one real battle; ``real_battles`` is before it."""
    return rating + _rating_delta(rating_k(real_battles), rating, opponent, score)


def classification_points(score: Decimal, *, trio: bool = False) -> Decimal:
    points = WIN_POINTS if score == 1 else DRAW_POINTS if score == HALF else LOSS_POINTS
    # A trio Guild fights twice: half of each battle is the average of both.
    return Decimal(points) * HALF if trio else Decimal(points)


@dataclass(frozen=True, slots=True)
class PairingCandidate:
    guild_id: UUID
    rating: int


@dataclass(frozen=True, slots=True)
class Pairing:
    pairs: tuple[tuple[UUID, UUID], ...]
    trio: tuple[UUID, UUID, UUID] | None = None
    bye: UUID | None = None


def pair_guilds(candidates: Sequence[PairingCandidate]) -> Pairing:
    """Pair neighbours by rating; an odd count ends in a trio of the last three."""
    ordered = [
        item.guild_id
        for item in sorted(candidates, key=lambda item: (-item.rating, item.guild_id))
    ]
    if len(ordered) == 1:
        return Pairing((), bye=ordered[0])
    trio = None
    if len(ordered) % 2:
        first, second, third = ordered[-3:]
        trio = (first, second, third)
        del ordered[-3:]
    return Pairing(tuple(zip(ordered[::2], ordered[1::2], strict=True)), trio)


def trio_battles(trio: tuple[UUID, UUID, UUID]) -> tuple[tuple[UUID, UUID], ...]:
    """The three battles, in order. Each Guild is side a once and side b once."""
    first, second, third = trio
    return ((first, second), (second, third), (third, first))


def front_points(winner_side: str | None, *, absent_a: bool, absent_b: bool) -> tuple[Decimal, ...]:
    """Points of one finished Front for sides a and b."""
    if absent_a and absent_b:
        return (Decimal(0), Decimal(0))
    if winner_side == "a":
        return (Decimal(1), Decimal(0))
    if winner_side == "b":
        return (Decimal(0), Decimal(1))
    return (HALF, HALF)


def no_show_winner(absent_a: bool, absent_b: bool) -> str | None:
    """Winner of a fight decided before it starts; ``None`` when both are absent."""
    if absent_a and not absent_b:
        return "b"
    if absent_b and not absent_a:
        return "a"
    return None


def battle_score(winner_side: str | None) -> tuple[Decimal, Decimal]:
    if winner_side == "a":
        return (Decimal(1), Decimal(0))
    if winner_side == "b":
        return (Decimal(0), Decimal(1))
    return (HALF, HALF)


@dataclass(frozen=True, slots=True)
class StandingCandidate:
    guild_id: UUID
    points: Decimal
    rating: int


def order_standings(rows: Sequence[StandingCandidate]) -> list[StandingCandidate]:
    return sorted(rows, key=lambda row: (-row.points, -row.rating, row.guild_id))


def reward_eligible(real_battles: int) -> bool:
    return real_battles >= MIN_REAL_BATTLES_FOR_REWARD


def individual_reward_eligible(participations: int) -> bool:
    return participations >= MIN_INDIVIDUAL_PARTICIPATIONS


# Final rewards (author delegation 2026-11-11). Only Guildas with the minimum of
# real battles rank; a character must have the individual minimum of
# participations fighting for that Guild in the cycle (§30.4, §49.14).
REWARD_CHAMPION = "champion"  # 1st
REWARD_PODIUM = "podium"  # 2nd-3rd
REWARD_TOP_TEN = "top10"  # 4th-10th
REWARD_VETERAN = "veteran"  # any other eligible Guild

TITLE_CHAMPION = "cosmetic.title.gvg.campeao_da_vigilia"
FRAME_CHAMPION = "cosmetic.frame.gvg.estandarte_invicto"
TITLE_PODIUM = "cosmetic.title.gvg.linha_que_nao_cedeu"
FRAME_TOP_TEN = "cosmetic.frame.gvg.frente_firme"
TITLE_VETERAN = "cosmetic.title.gvg.veterano_das_frentes"

GUILD_BATTLE_COSMETICS: tuple[tuple[str, str, str], ...] = (
    (TITLE_CHAMPION, "title", "Campeão da Vigília"),
    (FRAME_CHAMPION, "frame", "Estandarte Invicto"),
    (TITLE_PODIUM, "title", "Linha que Não Cedeu"),
    (FRAME_TOP_TEN, "frame", "Frente Firme"),
    (TITLE_VETERAN, "title", "Veterano das Frentes"),
)

REWARD_COSMETICS: dict[str, tuple[str, ...]] = {
    REWARD_CHAMPION: (TITLE_CHAMPION, FRAME_CHAMPION, TITLE_VETERAN),
    REWARD_PODIUM: (TITLE_PODIUM, TITLE_VETERAN),
    REWARD_TOP_TEN: (FRAME_TOP_TEN, TITLE_VETERAN),
    REWARD_VETERAN: (TITLE_VETERAN,),
}


def guild_reward_tier(eligible_rank: int) -> str:
    """Tier from the rank among reward-eligible Guildas only (1 = best)."""
    if eligible_rank < 1:
        raise ValueError("rank must be positive")
    if eligible_rank == 1:
        return REWARD_CHAMPION
    if eligible_rank <= 3:
        return REWARD_PODIUM
    if eligible_rank <= 10:
        return REWARD_TOP_TEN
    return REWARD_VETERAN
