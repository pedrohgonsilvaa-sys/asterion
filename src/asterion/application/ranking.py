"""Classificação (auditoria visual, Fase C3 §24/O/7): listas de Nível, Classe e Raça.

Só o molde visual: a regra completa da Classificação entra na Fase E4. A ordem é a do
Ranking de Nível que já existia (Nível, depois Legado), com o XP acumulado como
desempate antes do ``id`` estável. Cinco aventureiros por página.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.progression import level_xp
from asterion.domain.creation import CLASSES, RACES
from asterion.infrastructure.db.models import Character, Guild, GuildMember

RANKING_PAGE_SIZE = 5


@dataclass(frozen=True, slots=True)
class LevelBoardRow:
    position: int
    name: str
    character_class: str
    level: int
    total_xp: int
    guild_tag: str | None
    legacy_level: int = 0


@dataclass(frozen=True, slots=True)
class LevelBoardView:
    rows: tuple[LevelBoardRow, ...]
    page: int
    pages: int
    own_position: int | None


def total_xp(level: int, xp: int) -> int:
    """XP somado de todos os níveis já passados mais o XP do nível atual."""
    return sum(level_xp(value) for value in range(1, level)) + xp


class RankingService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        if not server_id or len(server_id) > 64:
            raise ValueError("server_id must contain 1..64 characters")
        self.sessions = sessions
        self.server_id = server_id

    async def level_board(
        self,
        actor: int,
        *,
        page: int = 0,
        character_class: str | None = None,
        race: str | None = None,
    ) -> LevelBoardView:
        """Lista de Nível; ``character_class`` ou ``race`` filtram a mesma consulta."""
        if character_class is not None and character_class not in CLASSES:
            raise ValueError("Unknown class")
        if race is not None and race not in RACES:
            raise ValueError("Unknown race")
        filters = [Character.server_id == self.server_id]
        if character_class is not None:
            filters.append(Character.character_class == character_class)
        if race is not None:
            filters.append(Character.race == race)
        order = (
            Character.level.desc(),
            Character.legacy_level.desc(),
            Character.xp.desc(),
            Character.id,
        )
        async with self.sessions() as session:
            total = int(
                await session.scalar(select(func.count()).select_from(Character).where(*filters))
                or 0
            )
            pages = max(1, -(-total // RANKING_PAGE_SIZE))
            page = min(max(0, page), pages - 1)
            found = (
                await session.execute(
                    select(Character)
                    .where(*filters)
                    .order_by(*order)
                    .offset(page * RANKING_PAGE_SIZE)
                    .limit(RANKING_PAGE_SIZE)
                )
            ).scalars().all()
            tags = await _guild_tags(session, [character.id for character in found])
            ranked = (
                select(
                    Character.telegram_id.label("telegram_id"),
                    func.row_number().over(order_by=order).label("position"),
                )
                .where(*filters)
                .subquery()
            )
            own = await session.scalar(
                select(ranked.c.position).where(ranked.c.telegram_id == actor)
            )
        rows = tuple(
            LevelBoardRow(
                page * RANKING_PAGE_SIZE + index,
                character.name,
                character.character_class,
                character.level,
                total_xp(character.level, character.xp),
                tags.get(character.id),
                character.legacy_level,
            )
            for index, character in enumerate(found, start=1)
        )
        return LevelBoardView(rows, page, pages, int(own) if own is not None else None)


async def _guild_tags(session: AsyncSession, character_ids: list[UUID]) -> dict[UUID, str]:
    if not character_ids:
        return {}
    return dict(
        (
            await session.execute(
                select(GuildMember.character_id, Guild.tag)
                .join(Guild, Guild.id == GuildMember.guild_id)
                .where(GuildMember.character_id.in_(character_ids), Guild.status == "active")
            )
        ).all()
    )
