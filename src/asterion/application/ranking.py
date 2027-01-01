"""Classificação (auditoria visual, Fase C3 §24/O/7): listas de Nível, Classe e Raça.

Só o molde visual: a regra completa da Classificação entra na Fase E4. A ordem é a do
Pedro (25/12/2026): Legado primeiro, depois Nível, com o XP acumulado como
desempate antes do ``id`` estável. Cinco aventureiros por página.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import String, case, cast, func, literal, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.flagelos import FlageloService, RankingLine
from asterion.application.progression import level_requirement
from asterion.application.pvp import friend_ids
from asterion.domain.creation import CLASSES, RACES
from asterion.domain.flagelo_lore import FLAGELO_EMOJI
from asterion.domain.guilds import (
    DEFAULT_GUILD_SYMBOL,
    LODGING_CAPACITY,
    Recruitment,
    accepts_entry,
)
from asterion.domain.professions import PROFESSION_IDS
from asterion.infrastructure.db.models import (
    Character,
    CharacterProfession,
    DungeonRun,
    DungeonRunMember,
    Guild,
    GuildApplication,
    GuildBattleProfile,
    GuildHonor,
    GuildMember,
)

RANKING_PAGE_SIZE = 8


@dataclass(frozen=True, slots=True)
class LevelBoardRow:
    position: int
    name: str
    character_class: str
    level: int
    total_xp: int
    guild_tag: str | None
    legacy_level: int = 0
    # Para os botões de perfil, grupo e amizade; vazio não mostra botões.
    character_id: UUID | None = None
    is_friend: bool = False
    is_self: bool = False
    kills: int = 0
    dungeons: int = 0
    craft_level: int = 0


@dataclass(frozen=True, slots=True)
class LevelBoardView:
    rows: tuple[LevelBoardRow, ...]
    page: int
    pages: int
    own_position: int | None


@dataclass(frozen=True, slots=True)
class GuildBoardRow:
    position: int
    guild_id: UUID
    name: str
    tag: str
    symbol: str
    member_count: int
    wins: int
    draws: int
    losses: int
    is_own: bool = False
    can_apply: bool = False
    pending_application: UUID | None = None
    honor: int = 0


@dataclass(frozen=True, slots=True)
class GuildBoardView:
    rows: tuple[GuildBoardRow, ...]
    page: int
    pages: int
    own_position: int | None


def total_xp(level: int, xp: int) -> int:
    """XP somado de todos os níveis já passados mais o XP do nível atual."""
    return sum(level_requirement(value) for value in range(1, level)) + xp


@dataclass(frozen=True, slots=True)
class FlageloBoardView:
    rankings: tuple[RankingLine, ...]
    flagelo_name: str | None
    viewer_id: UUID | None
    friends: frozenset[UUID]
    page: int = 0
    pages: int = 1
    flagelo_emoji: str = "🐉"


class RankingService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        if not server_id or len(server_id) > 64:
            raise ValueError("server_id must contain 1..64 characters")
        self.sessions = sessions
        self.server_id = server_id

    async def flagelo_board(self, actor: int, *, page: int = 0) -> FlageloBoardView:
        async with self.sessions() as session:
            me = await session.scalar(
                select(Character.id).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            friends = set() if me is None else await friend_ids(session, me)
        flagelos = FlageloService(self.sessions, self.server_id)
        lines, name, page, pages, flagelo_id = await flagelos.ranking_history(page)
        emoji = FLAGELO_EMOJI.get(flagelo_id, "🐉")
        return FlageloBoardView(lines, name, me, frozenset(friends), page, pages, emoji)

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
        filters = []
        if character_class is not None:
            filters.append(Character.character_class == character_class)
        if race is not None:
            filters.append(Character.race == race)
        order = (
            Character.legacy_level.desc(),
            Character.level.desc(),
            Character.xp.desc(),
            Character.id,
        )
        return await self._character_board(actor, filters, order, page)

    async def kills_board(self, actor: int, *, page: int = 0) -> LevelBoardView:
        """Abates no Desbravar; Legado e Nível desempatam. Sem abate, fica de fora."""
        order = (
            Character.road_kills.desc(),
            Character.legacy_level.desc(),
            Character.level.desc(),
            Character.xp.desc(),
            Character.id,
        )
        return await self._character_board(actor, [Character.road_kills > 0], order, page)

    async def dungeon_board(self, actor: int, *, page: int = 0) -> LevelBoardView:
        """Masmorras concluídas com recompensa; Legado e Nível desempatam."""
        done = (
            select(func.count())
            .select_from(DungeonRunMember)
            .join(DungeonRun, DungeonRun.id == DungeonRunMember.run_id)
            .where(
                DungeonRunMember.character_id == Character.id,
                DungeonRun.status == "completed",
                DungeonRun.progress["reward_lines_by_character"].has_key(
                    cast(Character.id, String)
                ),
            )
            .correlate(Character)
            .scalar_subquery()
        )
        order = (
            done.desc(),
            Character.legacy_level.desc(),
            Character.level.desc(),
            Character.xp.desc(),
            Character.id,
        )
        return await self._character_board(actor, [done > 0], order, page, extra=done)

    async def craft_board(
        self, actor: int, profession_id: str, *, page: int = 0
    ) -> LevelBoardView:
        """Nível do Ofício e o progresso nele; Legado e Nível desempatam. Sem ele, fica fora."""
        if profession_id not in PROFESSION_IDS:
            raise ValueError("Unknown profession")

        def of(column):
            return (
                select(column)
                .where(
                    CharacterProfession.character_id == Character.id,
                    CharacterProfession.profession_id == profession_id,
                )
                .correlate(Character)
                .scalar_subquery()
            )

        level = of(CharacterProfession.level)
        order = (
            level.desc(),
            of(CharacterProfession.pxp).desc(),
            Character.legacy_level.desc(),
            Character.level.desc(),
            Character.xp.desc(),
            Character.id,
        )
        return await self._character_board(
            actor, [level.is_not(None)], order, page, extra=level, extra_field="craft_level"
        )

    async def _character_board(
        self, actor: int, filters, order, page: int, *, extra=None, extra_field="dungeons"
    ) -> LevelBoardView:
        filters = [Character.server_id == self.server_id, *filters]
        async with self.sessions() as session:
            total = int(
                await session.scalar(select(func.count()).select_from(Character).where(*filters))
                or 0
            )
            pages = max(1, -(-total // RANKING_PAGE_SIZE))
            page = min(max(0, page), pages - 1)
            found = (
                await session.execute(
                    select(Character, literal(0) if extra is None else extra)
                    .where(*filters)
                    .order_by(*order)
                    .offset(page * RANKING_PAGE_SIZE)
                    .limit(RANKING_PAGE_SIZE)
                )
            ).all()
            tags = await _guild_tags(session, [character.id for character, _ in found])
            me = await session.scalar(
                select(Character.id).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            friends = set() if me is None else await friend_ids(session, me)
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
                character.id,
                character.id in friends,
                character.id == me,
                character.road_kills,
                **{extra_field: value},
            )
            for index, (character, value) in enumerate(found, start=1)
        )
        return LevelBoardView(rows, page, pages, int(own) if own is not None else None)

    async def guild_board(self, actor: int, *, page: int = 0) -> GuildBoardView:
        """Guildas ativas por Honra; no empate, a ordem do Ranking de Batalhas.

        Empatadas em Honra, quem batalhou vem antes (pontos, depois rating), e as demais por
        número de Membros e nome.
        """
        counts = (
            select(GuildMember.guild_id, func.count().label("members"))
            .group_by(GuildMember.guild_id)
            .subquery()
        )
        members = func.coalesce(counts.c.members, 0)
        fought = func.coalesce(GuildBattleProfile.real_battles, 0) > 0
        honor = func.coalesce(GuildHonor.total, 0)
        order = (
            honor.desc(),
            case((fought, 0), else_=1),
            case((fought, GuildBattleProfile.points), else_=0).desc(),
            case((fought, GuildBattleProfile.rating), else_=0).desc(),
            case((fought, 0), else_=members).desc(),
            func.lower(Guild.name),
            Guild.id,
        )
        active = (Guild.server_id == self.server_id, Guild.status == "active")
        async with self.sessions() as session:
            total = int(
                await session.scalar(select(func.count()).select_from(Guild).where(*active)) or 0
            )
            pages = max(1, -(-total // RANKING_PAGE_SIZE))
            page = min(max(0, page), pages - 1)
            joined = (
                select(Guild, members, GuildBattleProfile, honor)
                .outerjoin(counts, counts.c.guild_id == Guild.id)
                .outerjoin(GuildBattleProfile, GuildBattleProfile.guild_id == Guild.id)
                .outerjoin(GuildHonor, GuildHonor.guild_id == Guild.id)
                .where(*active)
            )
            found = (
                await session.execute(
                    joined.order_by(*order)
                    .offset(page * RANKING_PAGE_SIZE)
                    .limit(RANKING_PAGE_SIZE)
                )
            ).all()
            me = await session.scalar(
                select(Character.id).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            own_guild = await session.scalar(
                select(GuildMember.guild_id)
                .join(Guild, Guild.id == GuildMember.guild_id)
                .where(GuildMember.character_id == me, Guild.status == "active")
            )
            pending = dict(
                (
                    await session.execute(
                        select(GuildApplication.guild_id, GuildApplication.id).where(
                            GuildApplication.character_id == me,
                            GuildApplication.status == "pending",
                        )
                    )
                ).all()
            )
            ranked = (
                select(Guild.id.label("id"), func.row_number().over(order_by=order).label("n"))
                .outerjoin(counts, counts.c.guild_id == Guild.id)
                .outerjoin(GuildBattleProfile, GuildBattleProfile.guild_id == Guild.id)
                .outerjoin(GuildHonor, GuildHonor.guild_id == Guild.id)
                .where(*active)
                .subquery()
            )
            own = await session.scalar(select(ranked.c.n).where(ranked.c.id == own_guild))
        rows = tuple(
            GuildBoardRow(
                page * RANKING_PAGE_SIZE + index,
                guild.id,
                guild.name,
                guild.tag,
                guild.symbol or DEFAULT_GUILD_SYMBOL,
                int(count),
                profile.wins if profile else 0,
                profile.draws if profile else 0,
                profile.losses if profile else 0,
                guild.id == own_guild,
                me is not None
                and own_guild is None
                and guild.recruitment == Recruitment.OPEN.value
                and accepts_entry(int(count), LODGING_CAPACITY[guild.lodging_level]),
                pending.get(guild.id),
                int(total_honor),
            )
            for index, (guild, count, profile, total_honor) in enumerate(found, start=1)
        )
        return GuildBoardView(rows, page, pages, int(own) if own is not None else None)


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
