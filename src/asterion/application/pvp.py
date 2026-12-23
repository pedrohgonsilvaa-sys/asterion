"""Duelo and Arena da Vigília (GDD v1.6.0 §13, §14, §39, §44, §49.14).

Lock order (every write follows it, which rules out deadlocks):
server advisory lock -> Characters in ascending id order -> PvpMatch -> ArenaProfiles
in ascending character id order. A path may skip a level but never go back up.
The advisory lock serialises the queue: pairing, entry, exit and the return of a
player to the queue after a cancelled Confirmation.

The Combat Configuration lock is the shared GameActivity row, read by
``combat_configuration_guard``. The Arena takes it on queue entry; the Duelo takes
it only when both sides have accepted. A match never writes ``Character.hp``, so
the world state is intact when it ends.

Linked accounts are only flagged (§36); nothing here blocks them.
"""

from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.account_risk import record_linked_cooccurrence
from asterion.application.active_arts import load_active_art_configuration
from asterion.application.campaign_coop import campaign_action_intent
from asterion.application.combat_configuration_guard import find_combat_configuration_blocker
from asterion.application.combat_names import (
    combat_display_name,
    guild_tag_of,
    guild_tags_of,
)
from asterion.application.competitive_cycle import entry_closed
from asterion.application.conquest_shop import earn_arena_match
from asterion.application.equipment_configuration import load_equipment_configuration
from asterion.application.prologue import CombatView
from asterion.application.social_graph import blocked_between, record_recent_contacts
from asterion.application.vigor import reconcile_character_vigor, spend_action_vigor
from asterion.domain.arena import (
    AFK_CONSECUTIVE_TIMEOUTS,
    AFK_TOTAL_TIMEOUTS,
    DECAY_INACTIVITY,
    DECAY_MIN_RENOME,
    DODGE_WINDOW,
    DUEL_INVITE_TTL,
    INITIAL_MMR,
    PLACEMENT_MATCHES,
    RECENT_REMATCH,
    ROOM_CODE_ALPHABET,
    ROOM_CODE_LENGTH,
    ROOM_SIZES,
    ROOM_TTL,
    SURRENDER_MIN_ROUND,
    TURN_TTL,
    decayed_renome,
    dodge_cooldown,
    elo_for,
    is_arena_window_open,
    is_pairing_compatible,
    latest_decay_boundary,
    mmr_after_match,
    placement_renome,
    renome_after_match,
)
from asterion.domain.combat import Combat, act, active_player_key, pass_turn
from asterion.domain.road import (
    RULESET,
    PlayerCombatantSpec,
    create_player_versus_player_combat,
)
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    ArenaDodge,
    ArenaProfile,
    ArenaQueueEntry,
    Character,
    ChronicleCycle,
    GameActivity,
    Guild,
    GuildMember,
    PvpMatch,
    PvpMatchMember,
    VigilHallEntry,
)

ARENA_QUEUE_CONTENT = "arena_queue"
PVP_MATCH_CONTENT = "pvp_match"
_PVP_CONTENTS = (ARENA_QUEUE_CONTENT, PVP_MATCH_CONTENT)
_ROOM_OPEN = ("lobby", "organizing")
# A turn overdue by more than this means the service itself was down (§43):
# the deadline is renewed instead of charging a timeout to the player.
DOWNTIME_GRACE = timedelta(seconds=60)
_SCORES = {"win": Decimal(1), "loss": Decimal(0), "draw": Decimal("0.5")}


class PvpError(ValueError):
    """A PvP action is invalid for the current, revalidated state."""

    def __init__(self, code: str, until: datetime | None = None):
        self.code = code
        self.until = until
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class DuelInviteView:
    match_id: UUID
    incoming: bool
    opponent_name: str
    opponent_level: int
    opponent_class: str
    seconds_left: int
    opponent_guild_tag: str | None = None


@dataclass(frozen=True, slots=True)
class PvpHubView:
    name: str
    level: int
    renome: int
    elo: str | None
    placement_played: int
    wins: int
    losses: int
    draws: int
    window_open: bool
    blocked_until: datetime | None
    invite: DuelInviteView | None
    guild_tag: str | None = None


@dataclass(frozen=True, slots=True)
class DuelPreviewView:
    character_id: UUID
    name: str
    level: int
    character_class: str
    guild_tag: str | None = None


@dataclass(frozen=True, slots=True)
class QueueView:
    waited_seconds: int


@dataclass(frozen=True, slots=True)
class ConfirmationView:
    match_id: UUID
    accepted: bool
    seconds_left: int


@dataclass(frozen=True, slots=True)
class PvpCombatView:
    battle: CombatView
    match_id: UUID
    kind: str
    my_turn: bool
    seconds_left: int
    can_surrender: bool


@dataclass(frozen=True, slots=True)
class PvpResultView:
    kind: str
    outcome: str
    reason: str
    name: str
    opponent: str
    renome_before: int | None = None
    renome_after: int | None = None
    placed_before: bool | None = None
    placed_after: bool | None = None
    placement_played: int | None = None
    character_class: str = ""
    opponent_class: str = ""
    room: bool = False
    guild_tag: str | None = None
    opponent_guild_tag: str | None = None


@dataclass(frozen=True, slots=True)
class RoomMemberView:
    name: str
    character_class: str
    guild_tag: str | None
    side: str
    ready: bool
    leader: bool
    me: bool


@dataclass(frozen=True, slots=True)
class RoomView:
    """Sala privada (MD da Arena §7, §9, §10 e §11)."""

    match_id: UUID
    code: str
    size: int
    status: str  # "lobby" ou "organizing"
    members: tuple[RoomMemberView, ...]
    leader: bool

    @property
    def capacity(self) -> int:
        return self.size * 2

    @property
    def full(self) -> bool:
        return len(self.members) == self.capacity

    @property
    def all_ready(self) -> bool:
        return all(member.ready for member in self.members)

    def team(self, side: str) -> tuple[RoomMemberView, ...]:
        return tuple(member for member in self.members if member.side == side)

    @property
    def teams_complete(self) -> bool:
        return all(len(self.team(side)) == self.size for side in ("a", "b"))


@dataclass(frozen=True, slots=True)
class PvpMessageView:
    code: str
    until: datetime | None = None
    name: str | None = None


PvpView = (
    PvpHubView
    | DuelPreviewView
    | DuelInviteView
    | QueueView
    | ConfirmationView
    | PvpCombatView
    | PvpResultView
    | PvpMessageView
    | RoomView
)


@dataclass(frozen=True, slots=True)
class PvpNotice:
    telegram_id: int
    view: PvpView


@dataclass(frozen=True, slots=True)
class PvpOutcome:
    view: PvpView
    notices: tuple[PvpNotice, ...] = ()


@dataclass(frozen=True, slots=True)
class RankingRow:
    position: int
    name: str
    elo: str
    renome: int
    character_class: str = ""
    guild_tag: str | None = None


@dataclass(frozen=True, slots=True)
class RankingView:
    highlights: tuple[RankingRow, ...]
    own: RankingRow | None
    own_placement_played: int
    page: int = 0
    has_more: bool = False
    pages: int = 1


@dataclass(frozen=True, slots=True)
class HistoryRow:
    name: str
    character_class: str
    opponent: str
    opponent_class: str
    outcome: str  # "win", "loss" ou "draw"
    renome_delta: int | None  # None enquanto a partida é de Colocação
    elo: str | None
    placement_played: int | None
    guild_tag: str | None = None
    opponent_guild_tag: str | None = None


@dataclass(frozen=True, slots=True)
class HistoryView:
    """📜 Histórico da Arena (MD da Arena §12): partidas da Vigília, mais recentes antes."""

    rows: tuple[HistoryRow, ...]
    page: int = 0
    pages: int = 1


@dataclass(frozen=True, slots=True)
class HallView:
    """🏛️ Salão da Vigília (MD da Arena §15): Top 10 de uma Crônica encerrada por página."""

    number: int  # ordinal da Crônica (1 = Crônica I); 0 sem Crônica encerrada
    pages: int
    rows: tuple[RankingRow, ...]


@dataclass(frozen=True, slots=True)
class LevelRankingRow:
    position: int
    name: str
    character_class: str
    level: int
    legacy_level: int
    elo: str | None  # Elo real da Arena; None quando o personagem ainda não tem Elo.
    guild_tag: str | None = None


@dataclass(frozen=True, slots=True)
class LevelRankingView:
    rows: tuple[LevelRankingRow, ...]
    page: int = 0
    has_more: bool = False


RANKING_PAGE_SIZE = 50
# MD da Arena §5: "Página 1/10" com cinco competidores por página, Top 50 da Crônica.
VIGIL_PAGE_SIZE = 5
VIGIL_TOP = 50
# MD da Arena §15: Top 10 de cada Crônica encerrada, sem páginas internas.
HALL_TOP = 10


def _utcnow(now: datetime | None) -> datetime:
    return now or datetime.now(UTC)


def _seconds_left(deadline: datetime | None, now: datetime) -> int:
    return 0 if deadline is None else max(0, int((deadline - now).total_seconds()))


def _is_placed(profile: ArenaProfile) -> bool:
    return profile.placement_played >= PLACEMENT_MATCHES


class PvpService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        if not server_id or len(server_id) > 64:
            raise ValueError("server_id must contain 1..64 characters")
        self.sessions = sessions
        self.server_id = server_id

    # ----------------------------------------------------------------- views

    async def foreground(self, actor: int, *, now: datetime | None = None) -> PvpView | None:
        """The PvP activity that must be resumed, for /start and /menu (§39.4)."""
        now = _utcnow(now)
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            return await self._foreground_view(session, character, now)

    async def resume(self, actor: int, *, now: datetime | None = None) -> PvpView:
        now = _utcnow(now)
        async with self.sessions() as session:
            character = await self._require_character(session, actor)
            view = await self._foreground_view(session, character, now)
            return view if view is not None else await self._hub(session, character, now)

    async def level_ranking(self, *, page: int = 0) -> LevelRankingView:
        """Ranking de Nível (decisão do autor 2026-11-26 §34.3), 50 por página.

        Ordem: Nível atual, depois Legado, com ``character_id`` como desempate estável.
        """
        page = max(0, page)
        async with self.sessions() as session:
            rows = (
                await session.execute(
                    select(Character, ArenaProfile)
                    .outerjoin(ArenaProfile, ArenaProfile.character_id == Character.id)
                    .where(Character.server_id == self.server_id)
                    .order_by(
                        Character.level.desc(), Character.legacy_level.desc(), Character.id
                    )
                    .offset(page * RANKING_PAGE_SIZE)
                    .limit(RANKING_PAGE_SIZE + 1)
                )
            ).all()
        tags = await guild_tags_of(session, [character.id for character, _ in rows])
        items = tuple(
            LevelRankingRow(
                page * RANKING_PAGE_SIZE + index,
                character.name,
                character.character_class,
                character.level,
                character.legacy_level,
                elo_for(profile.renome) if profile is not None and _is_placed(profile) else None,
                tags.get(character.id),
            )
            for index, (character, profile) in enumerate(rows[:RANKING_PAGE_SIZE], start=1)
        )
        return LevelRankingView(items, page, len(rows) > RANKING_PAGE_SIZE)

    async def ranking(self, actor: int, *, page: int = 0) -> RankingView:
        """Classificação da Vigília (MD da Arena §5): Top 50, cinco por página."""
        async with self.sessions() as session:
            character = await self._require_character(session, actor)
            placed = (
                ArenaProfile.server_id == self.server_id,
                ArenaProfile.placement_played >= PLACEMENT_MATCHES,
            )
            total = min(
                VIGIL_TOP,
                int(
                    await session.scalar(
                        select(func.count()).select_from(ArenaProfile).where(*placed)
                    )
                    or 0
                ),
            )
            pages = max(1, -(-total // VIGIL_PAGE_SIZE))
            page = min(max(0, page), pages - 1)
            rows = (
                await session.execute(
                    select(ArenaProfile, Character.name, Character.character_class)
                    .join(Character, Character.id == ArenaProfile.character_id)
                    .where(*placed)
                    .order_by(ArenaProfile.renome.desc(), ArenaProfile.character_id)
                    .offset(page * VIGIL_PAGE_SIZE)
                    .limit(min(VIGIL_PAGE_SIZE, max(0, total - page * VIGIL_PAGE_SIZE)))
                )
            ).all()
            tags = await guild_tags_of(session, [profile.character_id for profile, _, _ in rows])
            highlights = tuple(
                RankingRow(
                    page * VIGIL_PAGE_SIZE + index,
                    name,
                    elo_for(profile.renome),
                    profile.renome,
                    character_class,
                    tags.get(profile.character_id),
                )
                for index, (profile, name, character_class) in enumerate(rows, start=1)
            )
            has_more = page + 1 < pages
            mine = await session.get(ArenaProfile, character.id)
            if mine is None or not _is_placed(mine):
                played = 0 if mine is None else mine.placement_played
                return RankingView(highlights, None, played, page, has_more, pages)
            ahead = await session.scalar(
                select(func.count())
                .select_from(ArenaProfile)
                .where(*placed, ArenaProfile.renome > mine.renome)
            )
            return RankingView(
                highlights,
                RankingRow(
                    int(ahead or 0) + 1,
                    character.name,
                    elo_for(mine.renome),
                    mine.renome,
                    character.character_class,
                    await guild_tag_of(session, character.id),
                ),
                mine.placement_played,
                page,
                has_more,
                pages,
            )

    async def history(self, actor: int, *, page: int = 0) -> HistoryView:
        """Partidas encerradas da Arena da Vigília do personagem (MD da Arena §12)."""
        async with self.sessions() as session:
            character = await self._require_character(session, actor)
            mine = (
                PvpMatchMember.character_id == character.id,
                PvpMatch.kind == "arena",
                PvpMatch.status == "finished",
            )
            total = int(
                await session.scalar(
                    select(func.count())
                    .select_from(PvpMatchMember)
                    .join(PvpMatch, PvpMatch.id == PvpMatchMember.match_id)
                    .where(*mine)
                )
                or 0
            )
            pages = max(1, -(-total // VIGIL_PAGE_SIZE))
            page = min(max(0, page), pages - 1)
            matches = (
                await session.execute(
                    select(PvpMatch, PvpMatchMember)
                    .join(PvpMatchMember, PvpMatchMember.match_id == PvpMatch.id)
                    .where(*mine)
                    .order_by(PvpMatch.finished_at.desc(), PvpMatch.id)
                    .offset(page * VIGIL_PAGE_SIZE)
                    .limit(VIGIL_PAGE_SIZE)
                )
            ).all()
            rows = []
            for match, member in matches:
                opponent = await session.scalar(
                    select(Character)
                    .join(PvpMatchMember, PvpMatchMember.character_id == Character.id)
                    .where(
                        PvpMatchMember.match_id == match.id,
                        PvpMatchMember.side != member.side,
                    )
                    .limit(1)
                )
                outcome = (
                    "draw"
                    if match.winner_side is None
                    else "win"
                    if match.winner_side == member.side
                    else "loss"
                )
                placed = bool(member.placed_before) and bool(member.placed_after)
                delta = (
                    (member.renome_after or 0) - (member.renome_before or 0) if placed else None
                )
                rows.append(
                    HistoryRow(
                        character.name,
                        character.character_class,
                        opponent.name if opponent is not None else "—",
                        opponent.character_class if opponent is not None else "",
                        outcome,
                        delta,
                        elo_for(member.renome_after or 0) if member.placed_after else None,
                        member.placement_played_after,
                        await guild_tag_of(session, character.id),
                        await guild_tag_of(session, opponent.id) if opponent is not None else None,
                    )
                )
            return HistoryView(tuple(rows), page, pages)

    async def hall(self, *, page: int | None = None) -> HallView:
        """Top 10 de cada Crônica encerrada; a página é a Crônica (MD da Arena §15)."""
        async with self.sessions() as session:
            closed = list(
                (
                    await session.scalars(
                        select(ChronicleCycle.chronicle_id)
                        .where(
                            ChronicleCycle.server_id == self.server_id,
                            ChronicleCycle.finalized_at.is_not(None),
                        )
                        .order_by(ChronicleCycle.day1, ChronicleCycle.chronicle_id)
                    )
                ).all()
            )
            if not closed:
                return HallView(0, 0, ())
            index = len(closed) - 1 if page is None else min(max(0, page), len(closed) - 1)
            entries = (
                await session.execute(
                    select(VigilHallEntry, Character.character_class)
                    .outerjoin(Character, Character.id == VigilHallEntry.subject_id)
                    .where(
                        VigilHallEntry.server_id == self.server_id,
                        VigilHallEntry.chronicle_id == closed[index],
                        VigilHallEntry.kind == "arena",
                        VigilHallEntry.position <= HALL_TOP,
                    )
                    .order_by(VigilHallEntry.position)
                )
            ).all()
            tags = await guild_tags_of(
                session, [entry.subject_id for entry, _ in entries if entry.subject_id]
            )
            rows = tuple(
                RankingRow(
                    entry.position,
                    entry.name,
                    entry.elo or elo_for(entry.rating),
                    entry.rating,
                    character_class or "",
                    tags.get(entry.subject_id) if entry.subject_id else None,
                )
                for entry, character_class in entries
            )
            return HallView(index + 1, len(closed), rows)

    async def _hub(self, session, character: Character, now: datetime) -> PvpHubView:
        profile = await session.get(ArenaProfile, character.id)
        placed = profile is not None and _is_placed(profile)
        blocked = profile.queue_blocked_until if profile is not None else None
        return PvpHubView(
            name=character.name,
            level=character.level,
            renome=profile.renome if profile is not None else 0,
            elo=elo_for(profile.renome) if placed else None,
            placement_played=profile.placement_played if profile is not None else 0,
            wins=profile.wins if profile is not None else 0,
            losses=profile.losses if profile is not None else 0,
            draws=profile.draws if profile is not None else 0,
            window_open=is_arena_window_open(now),
            blocked_until=blocked if blocked is not None and blocked > now else None,
            invite=await self._open_invite(session, character, now),
            guild_tag=await guild_tag_of(session, character.id),
        )

    async def _open_invite(
        self, session, character: Character, now: datetime
    ) -> DuelInviteView | None:
        row = (
            await session.execute(
                select(PvpMatch, PvpMatchMember)
                .join(PvpMatchMember, PvpMatchMember.match_id == PvpMatch.id)
                .where(
                    PvpMatchMember.character_id == character.id,
                    PvpMatch.kind == "duel",
                    PvpMatch.status == "invited",
                    PvpMatch.deadline_at > now,
                )
                .limit(1)
            )
        ).first()
        if row is None:
            return None
        match, member = row
        opponent = await session.scalar(
            select(Character)
            .join(PvpMatchMember, PvpMatchMember.character_id == Character.id)
            .where(PvpMatchMember.match_id == match.id, Character.id != character.id)
        )
        if opponent is None:
            return None
        return self._invite_view(
            match,
            not member.is_challenger,
            opponent,
            now,
            await guild_tag_of(session, opponent.id),
        )

    @staticmethod
    def _invite_view(
        match: PvpMatch,
        incoming: bool,
        opponent: Character,
        now: datetime,
        opponent_tag: str | None = None,
    ) -> DuelInviteView:
        return DuelInviteView(
            match.id,
            incoming,
            opponent.name,
            opponent.level,
            opponent.character_class,
            _seconds_left(match.deadline_at, now),
            opponent_tag,
        )

    async def _foreground_view(self, session, character: Character, now: datetime):
        activity = await session.scalar(
            select(GameActivity).where(
                GameActivity.character_id == character.id,
                GameActivity.status == "active",
                GameActivity.content_id.in_(_PVP_CONTENTS),
            )
        )
        if activity is None:
            return None
        row = (
            await session.execute(
                select(PvpMatch, PvpMatchMember)
                .join(PvpMatchMember, PvpMatchMember.match_id == PvpMatch.id)
                .where(
                    PvpMatchMember.game_activity_id == activity.id,
                    PvpMatch.status.in_(("confirming", "active")),
                )
                .limit(1)
            )
        ).first()
        if row is None:
            entry = await session.scalar(
                select(ArenaQueueEntry).where(
                    ArenaQueueEntry.game_activity_id == activity.id,
                    ArenaQueueEntry.status == "waiting",
                )
            )
            waited = 0 if entry is None else int((now - entry.entered_at).total_seconds())
            return QueueView(max(0, waited))
        match, member = row
        if match.status == "confirming":
            return ConfirmationView(
                match.id, member.accepted_at is not None, _seconds_left(match.deadline_at, now)
            )
        return self._combat_view(character, activity.id, match, member, self._decode(match), now)

    @staticmethod
    def _decode(match: PvpMatch) -> Combat:
        return decode(
            match.combat_snapshot, match.combat_id, match.ruleset_version, match.state_version
        )

    @staticmethod
    def _combat_view(
        character: Character,
        activity_id: UUID,
        match: PvpMatch,
        member: PvpMatchMember,
        combat: Combat,
        now: datetime,
    ) -> PvpCombatView:
        battle = CombatView(
            activity_id,
            match.id,
            character.id,
            combat,
            "pvp",
            0,
            context="pvp_room" if match.room_code is not None else f"pvp_{match.kind}",
            combat_actor_key=member.actor_key,
        )
        return PvpCombatView(
            battle,
            match.id,
            match.kind,
            active_player_key(combat) == member.actor_key,
            _seconds_left(match.deadline_at, now),
            combat.round >= SURRENDER_MIN_ROUND,
        )

    # ----------------------------------------------------------------- arena

    async def enter_queue(self, actor: int, *, now: datetime | None = None) -> PvpOutcome:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            await self._queue_lock(session)
            character = await self._lock_actor(session, actor)
            current = await self._foreground_view(session, character, now)
            if current is not None:
                return PvpOutcome(current)
            # MD da Arena 2026-11-29 §2: qualquer nível entra na Arena da Vigília.
            if not is_arena_window_open(now):
                raise PvpError("window_closed")
            if await entry_closed(session, self.server_id, now):
                raise PvpError("cycle_closed")
            profile = await self._profile(session, character)
            if profile.queue_blocked_until is not None and profile.queue_blocked_until > now:
                raise PvpError("queue_blocked", profile.queue_blocked_until)
            if await find_combat_configuration_blocker(session, character.id) is not None:
                raise PvpError("busy")
            equipment = await load_equipment_configuration(session, character)
            arts = await load_active_art_configuration(session, character)
            activity = self._new_activity(character, ARENA_QUEUE_CONTENT, now)
            session.add(activity)
            await session.flush()
            entry = ArenaQueueEntry(
                id=uuid4(),
                server_id=self.server_id,
                character_id=character.id,
                account_id=character.telegram_id,
                game_activity_id=activity.id,
                level=character.level,
                mmr=profile.mmr,
                configuration_snapshot=equipment.to_data(RULESET)
                | {"active_arts": [slot.to_data() for slot in arts.slots]},
                status="waiting",
                entered_at=now,
            )
            session.add(entry)
            await session.flush()
            notices = await self._pair_waiting(session, now)
            view = await self._foreground_view(session, character, now)
            return PvpOutcome(
                view,
                tuple(item for item in notices if item.telegram_id != actor),
            )

    async def leave_queue(self, actor: int, *, now: datetime | None = None) -> PvpOutcome:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            await self._queue_lock(session)
            character = await self._require_character(session, actor)
            entry = await session.scalar(
                select(ArenaQueueEntry)
                .where(
                    ArenaQueueEntry.character_id == character.id,
                    ArenaQueueEntry.status == "waiting",
                )
                .with_for_update()
            )
            if entry is not None:
                await self._close_entry(session, entry, "left", now)
            view = await self._foreground_view(session, character, now)
            if view is None:
                view = await self._hub(session, character, now)
            return PvpOutcome(view)

    async def accept(
        self, actor: int, match_id: UUID, *, now: datetime | None = None
    ) -> PvpOutcome:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character_ids = list(
                (
                    await session.scalars(
                        select(PvpMatchMember.character_id)
                        .where(PvpMatchMember.match_id == match_id)
                        .order_by(PvpMatchMember.character_id)
                    )
                ).all()
            )
            characters = await self._lock_characters(session, character_ids)
            match = await self._lock_match(session, match_id)
            character = next((row for row in characters if row.telegram_id == actor), None)
            if match is None or character is None:
                raise PvpError("not_found")
            members = await self._members(session, match.id)
            member = next(row for row in members if row.character_id == character.id)
            if match.status == "invited" and match.kind == "duel" and not member.is_challenger:
                if await blocked_between(
                    session, characters[0].id, characters[-1].id
                ):
                    raise PvpError("expired")
                return await self._accept_duel(session, match, members, characters, character, now)
            if match.status != "confirming":
                raise PvpError("expired")
            if match.deadline_at is not None and now >= match.deadline_at:
                raise PvpError("expired")
            member.accepted_at = member.accepted_at or now
            if all(row.accepted_at is not None for row in members):
                return await self._start_match(session, match, members, characters, now, actor)
            await session.flush()
            view = await self._foreground_view(session, character, now)
            return PvpOutcome(view)

    async def decline(
        self, actor: int, match_id: UUID, *, now: datetime | None = None
    ) -> PvpOutcome:
        """Refuse or cancel a Duelo invite, or refuse an Entry Confirmation."""
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            await self._queue_lock(session)
            character = await self._require_character(session, actor)
            match = await self._lock_match(session, match_id)
            if match is None:
                raise PvpError("not_found")
            members = await self._members(session, match.id)
            member = next((row for row in members if row.character_id == character.id), None)
            if member is None:
                raise PvpError("not_found")
            if match.status == "invited":
                other = next(row for row in members if row.character_id != character.id)
                match.status = "cancelled"
                match.finished_at = now
                match.deadline_at = None
                return PvpOutcome(
                    await self._hub(session, character, now),
                    (
                        PvpNotice(
                            other.account_id, PvpMessageView(
                                "duel_declined", name=await combat_display_name(session, character)
                            )
                        ),
                    ),
                )
            if match.status != "confirming":
                raise PvpError("expired")
            notices = await self._cancel_confirmation(session, match, members, {character.id}, now)
            notices += await self._pair_waiting(session, now)
            own = next((item for item in notices if item.telegram_id == actor), None)
            view = own.view if own is not None else await self._hub(session, character, now)
            return PvpOutcome(view, tuple(item for item in notices if item.telegram_id != actor))

    async def _pair_waiting(self, session, now: datetime) -> list[PvpNotice]:
        if not is_arena_window_open(now):
            return []
        entries = list(
            (
                await session.scalars(
                    select(ArenaQueueEntry)
                    .where(
                        ArenaQueueEntry.server_id == self.server_id,
                        ArenaQueueEntry.status == "waiting",
                    )
                    .order_by(ArenaQueueEntry.entered_at, ArenaQueueEntry.id)
                    .with_for_update()
                )
            ).all()
        )
        if len(entries) < 2:
            return []
        recent = await self._recent_pairs(session, now)
        used: set[UUID] = set()
        notices: list[PvpNotice] = []
        for index, first in enumerate(entries):
            if first.id in used:
                continue
            waited = (now - first.entered_at).total_seconds()
            candidates = [
                second
                for second in entries[index + 1 :]
                if second.id not in used
                and second.account_id != first.account_id
                and is_pairing_compatible(
                    waited_seconds=waited,
                    first_mmr=first.mmr,
                    first_level=first.level,
                    second_mmr=second.mmr,
                    second_level=second.level,
                )
            ]
            if not candidates:
                continue
            best = min(
                candidates,
                key=lambda second: (
                    frozenset((first.account_id, second.account_id)) in recent,
                    abs(first.mmr - second.mmr),
                    abs(first.level - second.level),
                    second.entered_at,
                ),
            )
            used.update((first.id, best.id))
            notices.extend(await self._start_pairing(session, first, best, now))
        return notices

    async def _recent_pairs(self, session, now: datetime) -> set[frozenset[int]]:
        rows = (
            await session.execute(
                select(PvpMatchMember.match_id, PvpMatchMember.account_id)
                .join(PvpMatch, PvpMatch.id == PvpMatchMember.match_id)
                .where(
                    PvpMatch.server_id == self.server_id,
                    PvpMatch.kind == "arena",
                    PvpMatch.status == "finished",
                    PvpMatch.finished_at > now - RECENT_REMATCH,
                )
            )
        ).all()
        by_match: dict[UUID, list[int]] = {}
        for match_id, account_id in rows:
            by_match.setdefault(match_id, []).append(account_id)
        return {frozenset(accounts) for accounts in by_match.values()}

    async def _start_pairing(
        self, session, first: ArenaQueueEntry, second: ArenaQueueEntry, now: datetime
    ) -> list[PvpNotice]:
        """Par achado: a luta começa na hora, sem Confirmação de Entrada (v1.78)."""
        match = PvpMatch(
            id=uuid4(),
            server_id=self.server_id,
            kind="arena",
            status="confirming",
            deadline_at=None,
            created_at=now,
            state_version=0,
        )
        session.add(match)
        await session.flush()
        for side, entry in (("a", first), ("b", second)):
            entry.status = "matched"
            session.add(
                PvpMatchMember(
                    match_id=match.id,
                    character_id=entry.character_id,
                    account_id=entry.account_id,
                    side=side,
                    actor_key=f"{side}1",
                    is_challenger=False,
                    game_activity_id=entry.game_activity_id,
                    queue_entry_id=entry.id,
                    consecutive_timeouts=0,
                    total_timeouts=0,
                    accepted_at=now,
                )
            )
        await session.flush()
        characters = await self._lock_characters(session, [first.character_id, second.character_id])
        members = await self._members(session, match.id)
        await self._start_match(session, match, members, characters, now, None)
        notices = []
        for character in characters:
            view = await self._foreground_view(session, character, now)
            notices.append(PvpNotice(character.telegram_id, view))
        return notices

    async def _cancel_confirmation(
        self, session, match, members, dodgers: set[UUID], now: datetime
    ) -> list[PvpNotice]:
        """Dissolve a pairing. Whoever did not dodge goes back to the queue."""
        match.status = "cancelled"
        match.finished_at = now
        match.deadline_at = None
        notices: list[PvpNotice] = []
        window_open = is_arena_window_open(now)
        for member in sorted(members, key=lambda row: row.character_id):
            entry = await session.get(ArenaQueueEntry, member.queue_entry_id)
            if entry is None:
                continue
            if member.character_id in dodgers:
                session.add(
                    ArenaDodge(
                        id=uuid4(),
                        character_id=member.character_id,
                        match_id=match.id,
                        occurred_at=now,
                    )
                )
                await session.flush()
                count = await session.scalar(
                    select(func.count())
                    .select_from(ArenaDodge)
                    .where(
                        ArenaDodge.character_id == member.character_id,
                        ArenaDodge.occurred_at > now - DODGE_WINDOW,
                    )
                )
                until = None
                cooldown = dodge_cooldown(int(count or 1))
                if cooldown > timedelta(0):
                    until = now + cooldown
                    profile = await self._lock_profile(session, member.character_id)
                    if profile is not None:
                        profile.queue_blocked_until = until
                await self._close_entry(session, entry, "left", now)
                notices.append(PvpNotice(member.account_id, PvpMessageView("dodged", until)))
            elif window_open:
                entry.status = "waiting"
                notices.append(PvpNotice(member.account_id, PvpMessageView("requeued")))
            else:
                await self._close_entry(session, entry, "released", now)
                notices.append(PvpNotice(member.account_id, PvpMessageView("queue_released")))
        return notices

    async def _close_entry(
        self, session, entry: ArenaQueueEntry, status: str, now: datetime
    ) -> None:
        entry.status = status
        entry.resolved_at = now
        activity = await session.get(GameActivity, entry.game_activity_id)
        if activity is not None and activity.status == "active":
            activity.status = "completed"
            activity.last_valid_action_at = now

    # ----------------------------------------------------------------- duelo

    async def duel_preview(self, actor: int, target_name: str) -> DuelPreviewView:
        """Show level and Class before the challenge is sent (§14.2)."""
        async with self.sessions() as session:
            character = await self._require_character(session, actor)
            target = await self._find_by_name(session, target_name)
            if target is None:
                raise PvpError("target_not_found")
            self._check_duel_pair(character, target)
            return DuelPreviewView(
                target.id,
                target.name,
                target.level,
                target.character_class,
                await guild_tag_of(session, target.id),
            )

    async def challenge(
        self, actor: int, target_id: UUID, *, now: datetime | None = None
    ) -> PvpOutcome:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            actor_id = await session.scalar(
                select(Character.id).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            if actor_id is None:
                raise PvpError("no_character")
            characters = await self._lock_characters(session, sorted({actor_id, target_id}))
            by_id = {row.id: row for row in characters}
            character, target = by_id[actor_id], by_id.get(target_id)
            if target is None or target.server_id != self.server_id:
                raise PvpError("target_not_found")
            self._check_duel_pair(character, target)
            # Author decision 2026-11-08: a Duel challenge is a direct invite.
            if await blocked_between(session, character.id, target.id):
                raise PvpError("opponent_busy")
            if await find_combat_configuration_blocker(session, character.id) is not None:
                raise PvpError("busy")
            if await find_combat_configuration_blocker(session, target.id) is not None:
                raise PvpError("opponent_busy")
            for row in (character, target):
                if await self._open_invite(session, row, now) is not None:
                    raise PvpError("invite_open" if row is character else "opponent_busy")
            match = PvpMatch(
                id=uuid4(),
                server_id=self.server_id,
                kind="duel",
                status="invited",
                deadline_at=now + DUEL_INVITE_TTL,
                created_at=now,
                state_version=0,
            )
            session.add(match)
            await session.flush()
            for side, row, challenger in (("a", character, True), ("b", target, False)):
                session.add(
                    PvpMatchMember(
                        match_id=match.id,
                        character_id=row.id,
                        account_id=row.telegram_id,
                        side=side,
                        actor_key=f"{side}1",
                        is_challenger=challenger,
                        consecutive_timeouts=0,
                        total_timeouts=0,
                    )
                )
            await session.flush()
            tags = await guild_tags_of(session, [character.id, target.id])
            return PvpOutcome(
                self._invite_view(match, False, target, now, tags.get(target.id)),
                (
                    PvpNotice(
                        target.telegram_id,
                        self._invite_view(match, True, character, now, tags.get(character.id)),
                    ),
                ),
            )

    @staticmethod
    def _check_duel_pair(character: Character, target: Character) -> None:
        # Decisão do autor 2026-11-29: Duelo, Salas e Vigília sem nível mínimo.
        if character.id == target.id or character.telegram_id == target.telegram_id:
            raise PvpError("duel_self")

    async def _accept_duel(self, session, match, members, characters, character, now):
        if match.deadline_at is not None and now >= match.deadline_at:
            raise PvpError("expired")
        for row in characters:
            if await find_combat_configuration_blocker(session, row.id) is not None:
                raise PvpError("busy" if row is character else "opponent_busy")
        for member in members:
            row = next(item for item in characters if item.id == member.character_id)
            activity = self._new_activity(row, PVP_MATCH_CONTENT, now)
            session.add(activity)
            await session.flush()
            member.game_activity_id = activity.id
            member.accepted_at = now
        return await self._start_match(
            session, match, members, characters, now, character.telegram_id
        )

    # ---------------------------------------------------------------- combat

    async def _start_match(self, session, match, members, characters, now, actor) -> PvpOutcome:
        by_id = {row.id: row for row in characters}
        specs: dict[str, list[PlayerCombatantSpec]] = {"a": [], "b": []}
        for member in sorted(members, key=lambda row: row.actor_key):
            character = by_id[member.character_id]
            equipment = await load_equipment_configuration(session, character)
            arts = await load_active_art_configuration(session, character)
            specs[member.side].append(
                PlayerCombatantSpec(
                    fighter_key=member.actor_key,
                    character_id=character.id.hex,
                    name=await combat_display_name(session, character),
                    character_class=character.character_class,
                    race=character.race,
                    level=character.level,
                    hp=character.hp,
                    equipment_configuration=equipment,
                    active_art_ids=arts.art_ids,
                    active_art_snapshots=tuple(slot.to_data() for slot in arts.slots),
                )
            )
        combat = create_player_versus_player_combat(
            uuid4(),
            tuple(specs["a"]),
            tuple(specs["b"]),
            ruleset_version=RULESET,
            flavor="",
            opening_log="⚔️ O combate começa.",
            full_hp=True,
        )
        for member in members:
            # Partida de PvP custa 1 Vigor por jogador; falta de Vigor não bloqueia.
            await reconcile_character_vigor(session, by_id[member.character_id], now=now)
            spend_action_vigor(by_id[member.character_id])
        match.status = "active"
        match.combat_id = combat.id
        match.ruleset_version = RULESET
        match.started_at = now
        self._store_combat(match, combat, now)
        await session.flush()
        await self._sync_activities(session, match, members, combat, now, content=True)
        await record_recent_contacts(session, [row.id for row in characters], now)
        await record_linked_cooccurrence(
            session,
            server_id=self.server_id,
            activity_kind="arena_match" if match.kind == "arena" else "duel",
            activity_reference=f"pvp:{match.id.hex}",
            characters=characters,
            now=now,
        )
        return self._combat_outcome(match, members, by_id, combat, now, actor)

    @staticmethod
    def _store_combat(match: PvpMatch, combat: Combat, now: datetime) -> None:
        match.combat_snapshot = encode(combat)
        match.state_version = combat.version
        match.deadline_at = now + TURN_TTL

    async def _sync_activities(self, session, match, members, combat, now, *, content=False):
        for member in members:
            activity = await session.get(GameActivity, member.game_activity_id)
            if activity is None:
                continue
            activity.state_version = combat.version
            activity.last_valid_action_at = now
            if content:
                activity.content_id = PVP_MATCH_CONTENT
                activity.ruleset_version = match.ruleset_version

    def _combat_outcome(self, match, members, by_id, combat, now, actor) -> PvpOutcome:
        views = {
            member.account_id: self._combat_view(
                by_id[member.character_id],
                member.game_activity_id,
                match,
                member,
                combat,
                now,
            )
            for member in members
        }
        notices = tuple(
            PvpNotice(telegram_id, view)
            for telegram_id, view in views.items()
            if telegram_id != actor
        )
        return PvpOutcome(views.get(actor, next(iter(views.values()))), notices)

    async def action(
        self,
        actor: int,
        match_id: UUID,
        version: int,
        action_index: int,
        target_code: str,
        *,
        now: datetime | None = None,
    ) -> PvpOutcome:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            match, members, by_id, member, character = await self._match_context(
                session, actor, match_id
            )
            if match.status != "active" or member is None:
                return PvpOutcome(await self._after_match(session, character, now))
            combat = self._decode(match)
            current = PvpOutcome(
                self._combat_view(character, member.game_activity_id, match, member, combat, now)
            )
            if version != match.state_version or active_player_key(combat) != member.actor_key:
                return current
            intent = campaign_action_intent(combat, member.actor_key, action_index, target_code)
            if intent is None:
                return current
            chosen, target = intent
            updated = act(combat, chosen, target_id=target, actor_key=member.actor_key)
            if updated.version == combat.version:
                return current
            member.consecutive_timeouts = 0
            return await self._advance(session, match, members, by_id, updated, now, actor)

    async def _advance(self, session, match, members, by_id, combat, now, actor) -> PvpOutcome:
        self._store_combat(match, combat, now)
        await self._sync_activities(session, match, members, combat, now)
        if combat.result:
            alive = {
                side: any(
                    fighter.hp > 0 and fighter.side == side for fighter in combat.fighters.values()
                )
                for side in ("player", "enemy")
            }
            winner = (
                "a"
                if alive["player"] and not alive["enemy"]
                else "b"
                if alive["enemy"] and not alive["player"]
                else None
            )
            return await self._settle(session, match, members, by_id, winner, "combat", now, actor)
        return self._combat_outcome(match, members, by_id, combat, now, actor)

    async def surrender(
        self, actor: int, match_id: UUID, *, now: datetime | None = None
    ) -> PvpOutcome:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            match, members, by_id, member, character = await self._match_context(
                session, actor, match_id
            )
            if match.status != "active" or member is None:
                return PvpOutcome(await self._after_match(session, character, now))
            if self._decode(match).round < SURRENDER_MIN_ROUND:
                raise PvpError("surrender_round")
            winner = "b" if member.side == "a" else "a"
            return await self._settle(
                session, match, members, by_id, winner, "surrender", now, actor
            )

    async def _match_context(self, session, actor, match_id):
        match = await self._lock_match(session, match_id)
        character = await self._require_character(session, actor)
        if match is None:
            raise PvpError("not_found")
        members = await self._members(session, match.id)
        by_id = {
            row.id: row
            for row in (
                await session.scalars(
                    select(Character).where(
                        Character.id.in_([member.character_id for member in members])
                    )
                )
            ).all()
        }
        member = next((row for row in members if row.character_id == character.id), None)
        return match, members, by_id, member, character

    async def _after_match(self, session, character, now):
        view = await self._foreground_view(session, character, now)
        return view if view is not None else await self._hub(session, character, now)

    async def _settle(self, session, match, members, by_id, winner, reason, now, actor=None):
        match.status = "finished"
        match.winner_side = winner
        match.end_reason = reason
        match.finished_at = now
        match.deadline_at = None
        for member in members:
            activity = await session.get(GameActivity, member.game_activity_id)
            if activity is not None:
                activity.status = "completed"
                activity.last_valid_action_at = now
            if member.queue_entry_id is not None:
                entry = await session.get(ArenaQueueEntry, member.queue_entry_id)
                if entry is not None:
                    entry.status = "released"
                    entry.resolved_at = now
        if match.kind == "arena":
            await self._apply_ratings(session, members, winner, now, reason)
        await session.flush()
        tags = await guild_tags_of(session, [member.character_id for member in members])
        results = {
            member.account_id: self._result_view(match, member, members, by_id, reason, tags)
            for member in members
        }
        own = results.get(actor) if actor is not None else None
        notices = tuple(
            PvpNotice(telegram_id, view)
            for telegram_id, view in results.items()
            if telegram_id != actor
        )
        return PvpOutcome(own if own is not None else next(iter(results.values())), notices)

    async def _apply_ratings(self, session, members, winner, now, reason=None) -> None:
        ordered = sorted(members, key=lambda row: row.character_id)
        profiles = {}
        for member in ordered:
            profile = await self._lock_profile(session, member.character_id)
            if profile is None:
                profile = ArenaProfile(
                    character_id=member.character_id,
                    server_id=self.server_id,
                    renome=0,
                    mmr=INITIAL_MMR,
                    placement_played=0,
                    placement_wins=0,
                    matches_played=0,
                    cycle_matches=0,
                    wins=0,
                    losses=0,
                    draws=0,
                )
                session.add(profile)
                await session.flush()
            profiles[member.character_id] = profile
        before = {
            character_id: (
                profile.renome if _is_placed(profile) else placement_renome(profile.placement_wins),
                profile.mmr,
            )
            for character_id, profile in profiles.items()
        }
        for member in ordered:
            profile = profiles[member.character_id]
            other = next(row for row in ordered if row.character_id != member.character_id)
            opponent_renome, opponent_mmr = before[other.character_id]
            result = "draw" if winner is None else "win" if winner == member.side else "loss"
            score = _SCORES[result]
            placed = _is_placed(profile)
            member.renome_before = profile.renome
            member.placed_before = placed
            if placed:
                profile.renome = renome_after_match(profile.renome, opponent_renome, score)
            else:
                profile.placement_played += 1
                profile.placement_wins += 1 if result == "win" else 0
                if _is_placed(profile):
                    profile.renome = placement_renome(profile.placement_wins)
            profile.mmr = mmr_after_match(
                before[member.character_id][1], opponent_mmr, score, profile.matches_played
            )
            profile.matches_played += 1
            profile.cycle_matches += 1
            profile.wins += 1 if result == "win" else 0
            profile.losses += 1 if result == "loss" else 0
            profile.draws += 1 if result == "draw" else 0
            profile.last_match_at = now
            # Quem abandona por inatividade não recebe Marca; quem perde jogando recebe.
            if not (reason == "afk" and result == "loss"):
                await earn_arena_match(
                    session, member.character_id, other.character_id, member.match_id, result, now
                )
            member.renome_after = profile.renome
            member.placed_after = _is_placed(profile)
            member.placement_played_after = profile.placement_played

    @staticmethod
    def _result_view(match, member, members, by_id, reason, tags=None) -> PvpResultView:
        tags = tags or {}
        # Em times (Salas 2x2 a 4x4), o adversário exibido é o primeiro do outro time.
        other = min(
            (row for row in members if row.side != member.side),
            key=lambda row: row.actor_key,
        )
        outcome = (
            "draw"
            if match.winner_side is None
            else "win"
            if match.winner_side == member.side
            else "loss"
        )
        return PvpResultView(
            kind=match.kind,
            outcome=outcome,
            reason=reason,
            name=by_id[member.character_id].name,
            opponent=by_id[other.character_id].name,
            renome_before=member.renome_before,
            renome_after=member.renome_after,
            placed_before=member.placed_before,
            placed_after=member.placed_after,
            placement_played=member.placement_played_after,
            character_class=by_id[member.character_id].character_class,
            opponent_class=by_id[other.character_id].character_class,
            room=match.room_code is not None,
            guild_tag=tags.get(member.character_id),
            opponent_guild_tag=tags.get(other.character_id),
        )

    # ----------------------------------------------------------------- salas
    #
    # Arena de Duelo (MD da Arena §6 a §11; Fase C3 §15): uma ``PvpMatch`` do tipo Duelo
    # com código e formato. Desde a criação há Time A e Time B: entrar já põe o jogador
    # no time com vaga (sem o passo "Pronto"), cada um troca de lado enquanto o outro time
    # tiver vaga e o líder inicia com os dois times completos. ``organizing`` só existe em
    # Salas antigas. Durante a Arena, ``actor_key`` guarda a ordem de entrada
    # (``j1``..``j8``); o combate renumera para ``a1``.. e ``b1``... As regras do combate
    # são as do Duelo.

    async def room(self, actor: int) -> RoomView | None:
        async with self.sessions() as session:
            character = await self._require_character(session, actor)
            match = await self._open_room(session, character.id)
            if match is None:
                return None
            return await self._room_view(session, match, character.id)

    async def create_room(
        self, actor: int, size: int, *, now: datetime | None = None
    ) -> PvpOutcome:
        now = _utcnow(now)
        if size not in ROOM_SIZES:
            raise PvpError("not_found")
        async with self.sessions.begin() as session:
            await self._queue_lock(session)
            character = await self._lock_actor(session, actor)
            existing = await self._open_room(session, character.id)
            if existing is not None:
                return PvpOutcome(await self._room_view(session, existing, character.id))
            await self._check_room_entry(session, character, now)
            match = PvpMatch(
                id=uuid4(),
                server_id=self.server_id,
                kind="duel",
                status="lobby",
                deadline_at=now + ROOM_TTL,
                created_at=now,
                state_version=0,
                room_code=await self._new_room_code(session),
                room_size=size,
            )
            session.add(match)
            await session.flush()
            session.add(self._room_member(match, character, "a", 1, leader=True, now=now))
            await session.flush()
            return PvpOutcome(await self._room_view(session, match, character.id))

    async def join_room(
        self, actor: int, code: str, *, now: datetime | None = None
    ) -> PvpOutcome:
        now = _utcnow(now)
        code = "".join(code.split()).upper()
        async with self.sessions.begin() as session:
            await self._queue_lock(session)
            character = await self._lock_actor(session, actor)
            existing = await self._open_room(session, character.id)
            if existing is not None:
                if existing.room_code == code:
                    return PvpOutcome(await self._room_view(session, existing, character.id))
                raise PvpError("room_open")
            match = await session.scalar(
                select(PvpMatch)
                .where(
                    PvpMatch.server_id == self.server_id,
                    PvpMatch.room_code == code,
                    PvpMatch.status.in_(_ROOM_OPEN),
                )
                .with_for_update()
            )
            if match is None:
                raise PvpError("room_not_found")
            members = await self._members(session, match.id)
            if match.status != "lobby" or len(members) >= match.room_size * 2:
                raise PvpError("room_full")
            await self._check_room_entry(session, character, now)
            on_a = sum(1 for row in members if row.side == "a")
            side = "a" if on_a <= len(members) - on_a else "b"
            order = max(int(row.actor_key[1:]) for row in members) + 1
            session.add(self._room_member(match, character, side, order, leader=False, now=now))
            await session.flush()
            return await self._room_outcome(session, match, character.id)

    async def ready_room(self, actor: int, *, now: datetime | None = None) -> PvpOutcome:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character, match, _members, _chars, member = await self._room_context(session, actor)
            if match.status != "lobby":
                raise PvpError("expired")
            member.accepted_at = member.accepted_at or now
            await session.flush()
            return await self._room_outcome(session, match, character.id)

    async def leave_room(self, actor: int, *, now: datetime | None = None) -> PvpOutcome:
        """Participante sai; o líder que sai cancela a Sala para todos."""
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character, match, members, _chars, member = await self._room_context(session, actor)
            if member.is_challenger:
                return await self._close_room(session, match, members, actor, "room_cancelled", now)
            await session.delete(member)
            await session.flush()
            outcome = await self._room_outcome(session, match, character.id)
            return PvpOutcome(PvpMessageView("room_left"), outcome.notices)

    async def cancel_room(self, actor: int, *, now: datetime | None = None) -> PvpOutcome:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            _character, match, members, _chars, member = await self._room_context(session, actor)
            if not member.is_challenger:
                raise PvpError("room_leader")
            return await self._close_room(session, match, members, actor, "room_cancelled", now)

    async def start_room(self, actor: int, *, now: datetime | None = None) -> PvpOutcome:
        """⚔️ Iniciar Combate: só o líder, com os dois times completos, direto à luta."""
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character, match, members, chars, member = await self._room_context(session, actor)
            if not member.is_challenger:
                raise PvpError("room_leader")
            if match.status != "lobby":
                return await self._room_outcome(session, match, character.id)
            if len(members) != match.room_size * 2:
                raise PvpError("room_not_full")
            if any(
                sum(1 for row in members if row.side == side) != match.room_size
                for side in ("a", "b")
            ):
                raise PvpError("teams_incomplete")
            return await self._launch_room(session, match, members, chars, character, now)

    async def swap_team(self, actor: int, *, now: datetime | None = None) -> PvpOutcome:
        """🔄 Trocar Lado: move o próprio jogador para o outro time, se ele tiver vaga."""
        async with self.sessions.begin() as session:
            character, match, members, _chars, member = await self._room_context(session, actor)
            target = "b" if member.side == "a" else "a"
            if match.status == "lobby" and (
                sum(1 for row in members if row.side == target) >= match.room_size
            ):
                raise PvpError("team_full")
            member.side = target
            await session.flush()
            return await self._room_outcome(session, match, character.id)

    async def start_room_fight(
        self, actor: int, *, now: datetime | None = None
    ) -> PvpOutcome:
        """⚔️ Iniciar Luta: só o líder, com os dois times exatamente completos."""
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character, match, members, chars, member = await self._room_context(session, actor)
            if not member.is_challenger:
                raise PvpError("room_leader")
            if match.status != "organizing":
                raise PvpError("expired")
            if any(
                sum(1 for row in members if row.side == side) != match.room_size
                for side in ("a", "b")
            ):
                raise PvpError("teams_incomplete")
            return await self._launch_room(session, match, members, chars, character, now)

    async def _launch_room(self, session, match, members, characters, character, now):
        for row in characters:
            if await find_combat_configuration_blocker(session, row.id) is not None:
                raise PvpError("busy" if row.id == character.id else "room_busy")
        for side in ("a", "b"):
            team = sorted(
                (row for row in members if row.side == side),
                key=lambda row: int(row.actor_key[1:]),
            )
            for index, row in enumerate(team, start=1):
                row.actor_key = f"{side}{index}"
        await session.flush()
        by_id = {row.id: row for row in characters}
        for member in members:
            activity = self._new_activity(by_id[member.character_id], PVP_MATCH_CONTENT, now)
            session.add(activity)
            await session.flush()
            member.game_activity_id = activity.id
            member.accepted_at = member.accepted_at or now
        return await self._start_match(
            session, match, members, characters, now, character.telegram_id
        )

    async def _close_room(self, session, match, members, actor, code, now) -> PvpOutcome:
        match.status = "cancelled"
        match.finished_at = now
        match.deadline_at = None
        await session.flush()
        notices = tuple(
            PvpNotice(row.account_id, PvpMessageView(code))
            for row in members
            if row.account_id != actor
        )
        return PvpOutcome(PvpMessageView("room_left"), notices)

    async def _expire_room(self, match_id: UUID, now: datetime) -> list[PvpNotice]:
        async with self.sessions.begin() as session:
            await self._queue_lock(session)
            match = await self._lock_match(session, match_id)
            if match is None or match.status not in _ROOM_OPEN or match.deadline_at > now:
                return []
            members = await self._members(session, match.id)
            outcome = await self._close_room(session, match, members, None, "room_expired", now)
            return list(outcome.notices)

    async def _check_room_entry(self, session, character: Character, now: datetime) -> None:
        if await find_combat_configuration_blocker(session, character.id) is not None:
            raise PvpError("busy")
        if await self._open_invite(session, character, now) is not None:
            raise PvpError("invite_open")

    async def _new_room_code(self, session) -> str:
        while True:
            code = "".join(secrets.choice(ROOM_CODE_ALPHABET) for _ in range(ROOM_CODE_LENGTH))
            taken = await session.scalar(
                select(PvpMatch.id).where(
                    PvpMatch.server_id == self.server_id,
                    PvpMatch.room_code == code,
                    PvpMatch.status.in_(_ROOM_OPEN),
                )
            )
            if taken is None:
                return code

    @staticmethod
    def _room_member(match, character, side, order, *, leader, now) -> PvpMatchMember:
        return PvpMatchMember(
            match_id=match.id,
            character_id=character.id,
            account_id=character.telegram_id,
            side=side,
            actor_key=f"j{order}",
            is_challenger=leader,
            accepted_at=now,
            consecutive_timeouts=0,
            total_timeouts=0,
        )

    async def _open_room(self, session, character_id: UUID) -> PvpMatch | None:
        return await session.scalar(
            select(PvpMatch)
            .join(PvpMatchMember, PvpMatchMember.match_id == PvpMatch.id)
            .where(
                PvpMatchMember.character_id == character_id,
                PvpMatch.server_id == self.server_id,
                PvpMatch.status.in_(_ROOM_OPEN),
            )
            .limit(1)
        )

    async def _room_context(self, session, actor: int):
        """Advisory lock -> Personagens da Sala em ordem -> Sala (ordem de locks do módulo)."""
        await self._queue_lock(session)
        character = await self._require_character(session, actor)
        found = await self._open_room(session, character.id)
        if found is None:
            raise PvpError("room_not_found")
        ids = sorted(
            (
                await session.scalars(
                    select(PvpMatchMember.character_id).where(
                        PvpMatchMember.match_id == found.id
                    )
                )
            ).all()
        )
        characters = await self._lock_characters(session, ids)
        match = await self._lock_match(session, found.id)
        if match is None or match.status not in _ROOM_OPEN:
            raise PvpError("room_not_found")
        members = await self._members(session, match.id)
        member = next((row for row in members if row.character_id == character.id), None)
        if member is None:
            raise PvpError("room_not_found")
        character = next(row for row in characters if row.id == character.id)
        return character, match, members, characters, member

    async def _room_outcome(self, session, match, character_id: UUID) -> PvpOutcome:
        members = (
            await session.scalars(
                select(PvpMatchMember).where(PvpMatchMember.match_id == match.id)
            )
        ).all()
        own = await self._room_view(session, match, character_id)
        notices = []
        for row in members:
            if row.character_id != character_id:
                view = await self._room_view(session, match, row.character_id)
                notices.append(PvpNotice(row.account_id, view))
        return PvpOutcome(own, tuple(notices))

    async def _room_view(self, session, match: PvpMatch, character_id: UUID) -> RoomView:
        rows = (
            await session.execute(
                select(PvpMatchMember, Character)
                .join(Character, Character.id == PvpMatchMember.character_id)
                .where(PvpMatchMember.match_id == match.id)
            )
        ).all()
        rows = sorted(rows, key=lambda row: int(row[0].actor_key[1:]))
        tags = dict(
            (
                await session.execute(
                    select(GuildMember.character_id, Guild.tag)
                    .join(Guild, Guild.id == GuildMember.guild_id)
                    .where(
                        GuildMember.character_id.in_([member.character_id for member, _ in rows]),
                        Guild.status == "active",
                    )
                )
            ).all()
        )
        members = tuple(
            RoomMemberView(
                name=row.name,
                character_class=row.character_class,
                guild_tag=tags.get(row.id),
                side=member.side,
                ready=member.accepted_at is not None,
                leader=member.is_challenger,
                me=row.id == character_id,
            )
            for member, row in rows
        )
        return RoomView(
            match.id,
            match.room_code or "",
            match.room_size or 1,
            match.status,
            members,
            any(item.me and item.leader for item in members),
        )

    # ----------------------------------------------------------------- sweep

    async def run_maintenance(
        self, *, now: datetime | None = None, limit: int = 100
    ) -> list[PvpNotice]:
        """Expire deadlines, release the queue, pair and apply decay."""
        now = _utcnow(now)
        notices: list[PvpNotice] = []
        for status, handler in (
            ("lobby", self._expire_room),
            ("organizing", self._expire_room),
            ("invited", self._expire_invite),
            ("confirming", self._expire_confirmation),
            ("active", self._resolve_turn_timeout),
        ):
            async with self.sessions() as session:
                due = (
                    await session.scalars(
                        select(PvpMatch.id)
                        .where(
                            PvpMatch.server_id == self.server_id,
                            PvpMatch.status == status,
                            PvpMatch.deadline_at <= now,
                        )
                        .order_by(PvpMatch.deadline_at)
                        .limit(limit)
                    )
                ).all()
            for match_id in due:
                notices.extend(await handler(match_id, now))
        async with self.sessions.begin() as session:
            await self._queue_lock(session)
            if is_arena_window_open(now):
                notices.extend(await self._pair_waiting(session, now))
            else:
                notices.extend(await self._release_queue(session, now))
        await self._apply_decay(now, limit)
        return notices

    async def _expire_invite(self, match_id: UUID, now: datetime) -> list[PvpNotice]:
        async with self.sessions.begin() as session:
            match = await self._lock_match(session, match_id)
            if match is None or match.status != "invited" or match.deadline_at > now:
                return []
            match.status = "cancelled"
            match.finished_at = now
            match.deadline_at = None
            members = await self._members(session, match.id)
            return [
                PvpNotice(member.account_id, PvpMessageView("duel_expired")) for member in members
            ]

    async def _expire_confirmation(self, match_id: UUID, now: datetime) -> list[PvpNotice]:
        async with self.sessions.begin() as session:
            await self._queue_lock(session)
            match = await self._lock_match(session, match_id)
            if match is None or match.status != "confirming" or match.deadline_at > now:
                return []
            members = await self._members(session, match.id)
            dodgers = {row.character_id for row in members if row.accepted_at is None}
            return await self._cancel_confirmation(session, match, members, dodgers, now)

    async def _resolve_turn_timeout(self, match_id: UUID, now: datetime) -> list[PvpNotice]:
        async with self.sessions.begin() as session:
            match = await self._lock_match(session, match_id)
            if match is None or match.status != "active" or match.deadline_at > now:
                return []
            if now - match.deadline_at > DOWNTIME_GRACE:
                match.deadline_at = now + TURN_TTL
                return []
            members = await self._members(session, match.id)
            by_id = {
                row.id: row
                for row in (
                    await session.scalars(
                        select(Character).where(
                            Character.id.in_([member.character_id for member in members])
                        )
                    )
                ).all()
            }
            combat = self._decode(match)
            actor_key = active_player_key(combat)
            member = next((row for row in members if row.actor_key == actor_key), None)
            if member is None:
                return []
            member.consecutive_timeouts += 1
            member.total_timeouts += 1
            if (
                member.consecutive_timeouts >= AFK_CONSECUTIVE_TIMEOUTS
                or member.total_timeouts >= AFK_TOTAL_TIMEOUTS
            ):
                winner = "b" if member.side == "a" else "a"
                outcome = await self._settle(session, match, members, by_id, winner, "afk", now)
            else:
                outcome = await self._advance(
                    session, match, members, by_id, pass_turn(combat, member.actor_key), now, None
                )
            return list(outcome.notices)

    async def _release_queue(self, session, now: datetime) -> list[PvpNotice]:
        """Window closed: unmatched queue leaves with no penalty (§14.3)."""
        entries = (
            await session.scalars(
                select(ArenaQueueEntry)
                .where(
                    ArenaQueueEntry.server_id == self.server_id,
                    ArenaQueueEntry.status == "waiting",
                )
                .order_by(ArenaQueueEntry.id)
                .with_for_update()
            )
        ).all()
        notices = []
        for entry in entries:
            await self._close_entry(session, entry, "released", now)
            notices.append(PvpNotice(entry.account_id, PvpMessageView("queue_released")))
        return notices

    async def _apply_decay(self, now: datetime, limit: int) -> int:
        boundary = latest_decay_boundary(now)
        async with self.sessions.begin() as session:
            profiles = (
                await session.scalars(
                    select(ArenaProfile)
                    .where(
                        ArenaProfile.server_id == self.server_id,
                        ArenaProfile.renome >= DECAY_MIN_RENOME,
                        ArenaProfile.last_match_at <= boundary - DECAY_INACTIVITY,
                        (ArenaProfile.last_decay_at.is_(None))
                        | (ArenaProfile.last_decay_at < boundary),
                    )
                    .order_by(ArenaProfile.character_id)
                    .limit(limit)
                    .with_for_update()
                )
            ).all()
            for profile in profiles:
                profile.renome = decayed_renome(profile.renome)
                profile.last_decay_at = now
            return len(profiles)

    # --------------------------------------------------------------- helpers

    def _new_activity(self, character: Character, content: str, now: datetime) -> GameActivity:
        return GameActivity(
            id=uuid4(),
            character_id=character.id,
            content_id=content,
            status="active",
            state_version=0,
            ruleset_version=RULESET,
            last_valid_action_at=now,
        )

    async def _queue_lock(self, session) -> None:
        raw = int.from_bytes(sha256(f"arena:{self.server_id}".encode()).digest()[:8], "big")
        key = raw - (1 << 64) if raw >= (1 << 63) else raw
        await session.execute(select(func.pg_advisory_xact_lock(key)))

    async def _character(self, session, actor: int) -> Character | None:
        return await session.scalar(
            select(Character).where(
                Character.telegram_id == actor, Character.server_id == self.server_id
            )
        )

    async def _require_character(self, session, actor: int) -> Character:
        character = await self._character(session, actor)
        if character is None:
            raise PvpError("no_character")
        return character

    async def _lock_actor(self, session, actor: int) -> Character:
        character = await session.scalar(
            select(Character)
            .where(Character.telegram_id == actor, Character.server_id == self.server_id)
            .with_for_update()
        )
        if character is None:
            raise PvpError("no_character")
        return character

    async def _lock_characters(self, session, character_ids) -> list[Character]:
        if not character_ids:
            return []
        return list(
            (
                await session.scalars(
                    select(Character)
                    .where(Character.id.in_(list(character_ids)))
                    .order_by(Character.id)
                    .with_for_update()
                )
            ).all()
        )

    async def _lock_match(self, session, match_id: UUID) -> PvpMatch | None:
        return await session.scalar(
            select(PvpMatch)
            .where(PvpMatch.id == match_id, PvpMatch.server_id == self.server_id)
            .with_for_update()
        )

    async def _members(self, session, match_id: UUID) -> list[PvpMatchMember]:
        return list(
            (
                await session.scalars(
                    select(PvpMatchMember)
                    .where(PvpMatchMember.match_id == match_id)
                    .order_by(PvpMatchMember.character_id)
                    .with_for_update()
                )
            ).all()
        )

    async def _lock_profile(self, session, character_id: UUID) -> ArenaProfile | None:
        return await session.scalar(
            select(ArenaProfile).where(ArenaProfile.character_id == character_id).with_for_update()
        )

    async def _profile(self, session, character: Character) -> ArenaProfile:
        profile = await self._lock_profile(session, character.id)
        if profile is None:
            profile = ArenaProfile(
                character_id=character.id,
                server_id=self.server_id,
                renome=0,
                mmr=INITIAL_MMR,
                placement_played=0,
                placement_wins=0,
                matches_played=0,
                wins=0,
                losses=0,
                draws=0,
            )
            session.add(profile)
            await session.flush()
        return profile

    async def _find_by_name(self, session, name: str) -> Character | None:
        return await session.scalar(
            select(Character).where(
                Character.server_id == self.server_id,
                func.lower(Character.name) == name.strip().casefold(),
            )
        )
