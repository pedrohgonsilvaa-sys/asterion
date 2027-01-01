"""Server-authoritative continuous character Vigor regeneration."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from asterion.domain.vigor import (
    BASE_REGEN_INTERVAL_SECONDS,
    VIGOR_COST_PER_ACTION,
    max_vigor_for,
    regen_interval,
)
from asterion.infrastructure.db.models import Character

# Intervalo padrão (600 s). O cálculo real passa por ``regen_interval(personagem)``.
REGEN_INTERVAL_SECONDS = BASE_REGEN_INTERVAL_SECONDS


def utcnow() -> datetime:
    """Clock boundary kept replaceable for deterministic service tests."""
    return datetime.now(UTC)


def _aware(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


def reconcile_vigor_state(character: Character, *, now: datetime | None = None) -> int:
    """Apply elapsed regeneration to an already locked Character row.

    Partial time is carried forward while below cap. Time spent at cap and
    future-skewed anchors are discarded so they can never bank Vigor.
    The caller must hold a row lock before persisting this mutation.
    """
    current_time = _aware(now or utcnow())
    anchor = character.vigor_regen_at
    if anchor is None:
        # Defensive compatibility for transient instances created outside ORM
        # defaults; persisted rows are NOT NULL after migration 0021.
        character.vigor_regen_at = current_time
        return 0

    anchor = _aware(anchor)
    vigor = max(0, min(int(character.vigor), int(character.max_vigor)))
    character.vigor = vigor

    if vigor >= character.max_vigor:
        character.vigor_regen_at = current_time
        return 0

    if anchor > current_time:
        character.vigor_regen_at = current_time
        return 0

    interval = regen_interval(character)
    elapsed_seconds = (current_time - anchor).total_seconds()
    ticks = int(elapsed_seconds // interval)
    if ticks <= 0:
        return 0

    gained = min(ticks, int(character.max_vigor) - vigor)
    character.vigor = vigor + gained
    if character.vigor >= character.max_vigor:
        # Reaching cap discards excess elapsed ticks and fractional time.
        character.vigor_regen_at = current_time
    else:
        # Carry only the sub-interval remainder into the next window.
        character.vigor_regen_at = anchor + timedelta(seconds=ticks * interval)
    return gained


def add_vigor_state(character: Character, amount: int, *, now: datetime | None = None) -> int:
    """Apply a non-regeneration Vigor gain after natural reconciliation."""
    if amount <= 0:
        return 0
    current_time = _aware(now or utcnow())
    before = int(character.vigor)
    character.vigor = min(int(character.max_vigor), before + int(amount))
    gained = character.vigor - before
    if character.vigor >= character.max_vigor:
        # A potion/refund that reaches cap cannot leave old time banked.
        character.vigor_regen_at = current_time
    return gained


def spend_action_vigor(character: Character, cost: int = VIGOR_COST_PER_ACTION) -> bool:
    """Debita até ``cost`` de Vigor, sem nunca passar de zero e sem bloquear a ação.

    Devolve ``True`` quando o custo inteiro estava disponível. O chamador deve ter
    reconciliado a regeneração antes e segurar o lock da linha.
    """
    available = max(0, int(character.vigor))
    character.vigor = max(0, available - cost)
    return available >= cost


def sync_max_vigor(character: Character, *, now: datetime | None = None) -> bool:
    """Alinha ``max_vigor`` à classe e ao nível atuais (decisão de 2026-11-30).

    Aplica antes a regeneração pendente com o máximo antigo, para que subir o
    máximo nunca libere tempo que estava descartado no cap. O Vigor atual não
    sobe sozinho; se o máximo cair (Ascensão volta ao Nv.1), o Vigor é limitado
    ao novo máximo. Devolve ``True`` quando o máximo mudou.
    """
    new_max = max_vigor_for(character.character_class, int(character.level))
    if character.max_vigor == new_max:
        return False
    current_time = _aware(now or utcnow())
    reconcile_vigor_state(character, now=current_time)
    character.max_vigor = new_max
    character.vigor = min(int(character.vigor), new_max)
    if character.vigor >= new_max:
        character.vigor_regen_at = current_time
    return True


def vigor_short(character: Character) -> bool:
    """Sem Vigor para uma ação: recompensa repetível reduzida. Reconcilie antes."""
    return int(character.vigor) < VIGOR_COST_PER_ACTION


async def reconcile_character_vigor(
    session: AsyncSession,
    character: Character,
    *,
    now: datetime | None = None,
) -> int:
    """Lock the character and reconcile Vigor exactly once transactionally."""
    locked = await session.scalar(
        select(Character)
        .where(Character.id == character.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if locked is None:
        return 0
    return reconcile_vigor_state(locked, now=now)