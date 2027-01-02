"""Beber um Elixir e consultar os ativos."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.item_escrow import require_trading_character
from asterion.domain.elixirs import ELIXIR_DURATION, ELIXIRS, Elixir
from asterion.infrastructure.db.models import CharacterBuff, ConsumableStack


class ElixirError(ValueError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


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


class ElixirService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        self.sessions = sessions
        self.server_id = server_id

    async def drink(
        self, actor: int, elixir_id: str, *, now: datetime | None = None
    ) -> tuple[Elixir, datetime]:
        """Gasta 1 frasco. Mesmo Elixir soma tempo; Grau maior substitui o menor."""
        now = now or datetime.now(UTC)
        elixir = ELIXIRS.get(elixir_id)
        if elixir is None:
            raise ElixirError("unavailable")
        async with self.sessions.begin() as session:
            character = await require_trading_character(
                session, actor, self.server_id, lock=True, guard=True, error=ElixirError
            )
            if character.level < elixir.required_level:
                raise ElixirError("level")
            stack = await session.scalar(
                select(ConsumableStack)
                .where(
                    ConsumableStack.character_id == character.id,
                    ConsumableStack.consumable_id == elixir_id,
                )
                .with_for_update()
            )
            if stack is None or stack.quantity <= 0:
                raise ElixirError("empty")
            buff = await session.get(CharacterBuff, (character.id, elixir.stat))
            running = buff is not None and buff.expires_at > now
            current = ELIXIRS.get(buff.elixir_id) if running else None
            if current is not None and current.grade > elixir.grade:
                raise ElixirError("stronger_active")
            start = buff.expires_at if current is not None and current.id == elixir.id else now
            expires = start + ELIXIR_DURATION
            if buff is None:
                session.add(
                    CharacterBuff(
                        character_id=character.id,
                        stat=elixir.stat,
                        elixir_id=elixir.id,
                        expires_at=expires,
                    )
                )
            else:
                buff.elixir_id = elixir.id
                buff.expires_at = expires
            stack.quantity -= 1
            return elixir, expires
