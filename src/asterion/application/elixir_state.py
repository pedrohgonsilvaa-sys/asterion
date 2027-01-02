"""Leitura dos Elixires ativos (separada para a configuração de combate poder usar)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from asterion.domain.elixirs import ELIXIRS, Elixir
from asterion.infrastructure.db.models import CharacterBuff


async def active_elixirs(
    session: AsyncSession, character_id: UUID, *, now: datetime | None = None
) -> tuple[tuple[Elixir, datetime], ...]:
    now = now or datetime.now(UTC)
    rows = await session.scalars(
        select(CharacterBuff)
        .where(CharacterBuff.character_id == character_id, CharacterBuff.expires_at > now)
        .order_by(CharacterBuff.stat)
    )
    return tuple(
        (ELIXIRS[row.elixir_id], row.expires_at) for row in rows if row.elixir_id in ELIXIRS
    )
