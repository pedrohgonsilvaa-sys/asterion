"""PvPvE do Desbravar: busca curta, luta entre jogadores e a presa do vencedor.

As rodadas são simultâneas, como na Arena: os dois lados escolhem e a rodada resolve
junta. O prazo, as escolhas e as ausências ficam no próprio snapshot da colisão.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from uuid import UUID, uuid4

from sqlalchemy import and_, func, or_, select, tuple_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.account_risk import record_linked_cooccurrence
from asterion.application.active_arts import load_active_art_configuration
from asterion.application.belt import FLASK_ACTION, flask_choice, spend_used
from asterion.application.campaign_coop import campaign_action_intent
from asterion.application.combat_names import combat_display_name
from asterion.application.equipment_configuration import (
    load_equipment_configuration,
    reconcile_character_hp,
)
from asterion.application.road import (
    BRAZIER_DETAILS,
    BRAZIER_FOR_LOCATION,
    GROUP_HUNT_CONTENT,
    HUNT_CONTENT,
    PVPVE_CONTENT,
    PVPVE_QUEUE_CONTENT,
    RoadView,
    _location_label,
)
from asterion.domain import turn_clock
from asterion.domain.arena import (
    AFK_CONSECUTIVE_TIMEOUTS,
    AFK_TOTAL_TIMEOUTS,
)
from asterion.domain.combat import (
    CONSUMABLE_ACTION,
    Combat,
    action_target_ids,
    allowed_actions,
    choice_state,
    resolve_simultaneous_round,
    use_flask_now,
    withdraw_fighter,
)
from asterion.domain.economy import ceil_crowns
from asterion.domain.road import (
    RULESET,
    PlayerCombatantSpec,
    create_player_versus_player_combat,
    material_for,
)
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Character,
    CombatRecord,
    Encounter,
    ExplorationAttempt,
    GameActivity,
    GroupActivityParticipant,
    GroupActivityProposal,
    HuntContext,
    PvpveAccountCooldown,
    PvpveAccountPair,
    PvpveCollision,
    PvpveCollisionMember,
    PvpveDomainGrant,
    PvpveQueue,
    PvpveQueueMember,
    WorldState,
)

# Decisão do autor 2026-11-29 (Entrega 2b): recargas 2/5/15 min (antes 3/10/30).
PVP_COOLDOWN = timedelta(minutes=2)
REMATCH_COOLDOWN = timedelta(minutes=5)
DOMAIN_COOLDOWN = timedelta(minutes=15)
# Busca do Desbravar (decisão do autor 2026-12-29): 20 s, sem botão para pular.
SEARCH_WINDOW = timedelta(seconds=20)
# Blocos da barra da busca: um a cada dois segundos.
SEARCH_STEPS = 10
# A busca só abre se outro jogador desbravou a Região há pouco: sozinho, ninguém espera.
PRESENCE_WINDOW = timedelta(minutes=5)
# Exposição opcional do Grupo; o jogador pode seguir para o PvE a qualquer momento.
GROUP_MATCH_WINDOW = timedelta(minutes=20)
# Rodada simultânea (decisão do autor 2026-12-22): 30 s para os dois escolherem.
ROUND_TTL = timedelta(seconds=30)
# Prazo vencido há mais tempo que isto é queda do servidor, não ausência do jogador.
DOWNTIME_GRACE = timedelta(seconds=60)
# Dados da rodada simultânea, guardados junto do snapshot do combate.
_ROUND_KEY = "pvpve_round"
PVPVE_CONTENT_ID = PVPVE_CONTENT
PVPVE_QUEUE_CONTENT_ID = PVPVE_QUEUE_CONTENT


def _utcnow() -> datetime:
    return datetime.now(UTC)


def _region_of_local(local_id: str) -> str:
    from asterion.application.road import region_key_of
    from asterion.domain.road import hunt_profile_for_local_id

    try:
        return region_key_of(hunt_profile_for_local_id(local_id).label)
    except KeyError:
        return local_id


def _region_local_ids(local_id: str) -> tuple[str, ...]:
    """Locais da mesma Região: o Desbravar cruza caminhos entre Locais diferentes."""
    from asterion.domain.road import HUNT_PROFILES

    region = _region_of_local(local_id)
    return tuple(lid for lid in HUNT_PROFILES if _region_of_local(lid) == region)


def _region_level_cap(local_id: str) -> int:
    """Maior nível da faixa da Região (regra oculta: nunca aparece na tela)."""
    from asterion.application.road import region_key_of
    from asterion.domain.road import LOCATION_LEVEL_BANDS

    region = _region_of_local(local_id)
    return max(
        (
            high
            for label, (_low, high) in LOCATION_LEVEL_BANDS.items()
            if region_key_of(label) == region
        ),
        default=0,
    )


def _load_round(collision) -> tuple[Combat, dict]:
    """O combate e os dados da rodada aberta (prazo, escolhas e ausências)."""
    meta = dict((collision.combat_snapshot or {}).get(_ROUND_KEY) or {})
    combat = decode(
        collision.combat_snapshot,
        collision.combat_id,
        collision.ruleset_version,
        collision.state_version,
    )
    return combat, meta


def _store_round(collision, combat: Combat, meta: dict) -> None:
    collision.combat_snapshot = {**encode(combat), _ROUND_KEY: meta}
    collision.state_version = combat.version


def _new_round(now: datetime, missed: dict | None = None) -> dict:
    return {
        "deadline": (now + ROUND_TTL).isoformat(),
        "choices": {},
        "missed": missed or {},
    }


def _deadline(meta: dict) -> datetime | None:
    raw = meta.get("deadline")
    return datetime.fromisoformat(raw) if raw else None


def _standing(combat: Combat, member) -> bool:
    fighter = combat.fighters.get(member.actor_key)
    return fighter is not None and fighter.hp > 0


def _lock_key(server_id: str, local_id: str, roster_size: int) -> int:
    # A trava cobre a Região: filas do Desbravar de Locais vizinhos pareiam entre si.
    scope = _region_of_local(local_id)
    raw = int.from_bytes(
        sha256(f"pvpve:{server_id}:{scope}:{roster_size}".encode()).digest()[:8],
        "big",
    )
    return raw - (1 << 64) if raw >= (1 << 63) else raw


class PvpveService:
    """Owns queues, PVP collisions, Domain rewards, and their idempotency."""

    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str, road) -> None:
        self.sessions = sessions
        self.server_id = server_id
        self.road = road

    async def continue_queue(self, actor: int, queue_id: UUID) -> RoadView | None:
        """Encerra a espera e segue sem rival (fila do Grupo)."""
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            member = await session.scalar(
                select(PvpveQueueMember).where(
                    PvpveQueueMember.queue_id == queue_id,
                    PvpveQueueMember.character_id == character.id,
                )
            )
            if member is None:
                return None
            hint = await session.get(PvpveQueue, queue_id)
            activity = await session.get(GameActivity, member.game_activity_id)
            if hint is None or activity is None:
                return None
            await self._settle_waiting(session, hint, finish=True)
            return await self._view_after_queue_resolution(session, character, activity)

    async def _settle_waiting(self, session, hint, *, finish: bool = False) -> bool:
        """Procura um rival ou encerra a busca vencida. ``False`` se a fila já acabou.

        Ordem de travas única: Região, fila, personagens. Quem usa este caminho nunca
        trava o personagem antes.
        """
        await self._match_lock(session, hint.local_id, hint.roster_size)
        queue = await session.scalar(
            select(PvpveQueue)
            .where(PvpveQueue.id == hint.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        if queue is None or queue.status != "waiting":
            return False
        members, characters, activities = await self._lock_queue_roster(session, queue.id)
        now = _utcnow()
        if not members or len(members) != queue.roster_size:
            await self._cancel_queue(session, queue, members, activities, now)
            return False
        matched = not finish and await self._try_match(session, queue, now=now)
        if not matched and (finish or now >= queue.expires_at):
            if queue.source_type == "group":
                await self._materialize_queue_pve(
                    session, queue, members, characters, activities, now=now
                )
            else:
                await self._finish_search(session, queue, members[0], activities, now)
        await session.flush()
        return True

    async def _finish_search(self, session, queue, member, activities, now) -> None:
        """Sem rival: a busca sai de cena e o Desbravar entrega o que já estava sorteado."""
        queue.status = "expired"
        queue.resolved_at = now
        for activity in activities:
            activity.status = "completed"
            activity.last_valid_action_at = now
        await session.flush()
        await self.road.explore_in(session, member.account_id, after_search=queue)

    async def open_search(self, session, character, world, profile, seed: str) -> RoadView | None:
        """Abre a busca do Desbravar; ``None`` se não há com quem lutar agora.

        O id da fila é a semente do Desbravar: sem rival, o mesmo sorteio continua.
        """
        now = _utcnow()
        until = await session.scalar(
            select(PvpveAccountCooldown.pvp_until).where(
                PvpveAccountCooldown.account_id == character.telegram_id
            )
        )
        if until is not None and until > now:
            return None
        await self._match_lock(session, profile.local_id, 1)
        if not await self._rival_nearby(session, character, profile.local_id, now):
            return None
        queue = PvpveQueue(
            id=UUID(hex=seed),
            server_id=self.server_id,
            local_id=profile.local_id,
            roster_size=1,
            source_type="manual",
            roster_snapshot=[character.id.hex],
            created_at=now,
            expires_at=now + SEARCH_WINDOW,
        )
        session.add(queue)
        await session.flush()
        activity = GameActivity(
            id=uuid4(),
            character_id=character.id,
            content_id=PVPVE_QUEUE_CONTENT_ID,
            status="active",
            state_version=0,
            ruleset_version=RULESET,
            last_valid_action_at=now,
        )
        session.add(activity)
        await session.flush()
        session.add(
            PvpveQueueMember(
                queue_id=queue.id,
                character_id=character.id,
                account_id=character.telegram_id,
                game_activity_id=activity.id,
                actor_key="q1",
                ordinal=1,
            )
        )
        await session.flush()
        if await self._try_match(session, queue, now=now):
            await session.refresh(activity)
            return await self.view_for_activity(session, character, activity)
        return self._queue_view(character, activity, queue, now)

    async def _rival_nearby(self, session, character, local_id: str, now) -> bool:
        """Há outro jogador compatível buscando ou desbravando a mesma Região?"""
        from asterion.application.road import HUNT_PROFILES, _exploration_local_id

        locals_ = _region_local_ids(local_id)
        explored = {*locals_, *(_exploration_local_id(HUNT_PROFILES[lid]) for lid in locals_)}
        cap = _region_level_cap(local_id)
        searching = (
            select(PvpveQueueMember.character_id)
            .join(PvpveQueue, PvpveQueue.id == PvpveQueueMember.queue_id)
            .where(
                PvpveQueue.status == "waiting",
                PvpveQueue.source_type == "manual",
                PvpveQueue.expires_at > now,
                PvpveQueue.local_id.in_(locals_),
            )
        )
        exploring = select(ExplorationAttempt.character_id).where(
            ExplorationAttempt.local_id.in_(explored),
            ExplorationAttempt.created_at > now - PRESENCE_WINDOW,
        )
        resting = select(PvpveAccountCooldown.account_id).where(
            PvpveAccountCooldown.pvp_until > now
        )
        rival = await session.scalar(
            select(Character.id)
            .where(
                Character.server_id == self.server_id,
                Character.telegram_id != character.telegram_id,
                Character.level > cap if character.level > cap else Character.level <= cap,
                or_(Character.id.in_(searching), Character.id.in_(exploring)),
                Character.telegram_id.not_in(resting),
            )
            .limit(1)
        )
        return rival is not None

    async def queue_group_hunt(
        self, session, proposal: GroupActivityProposal, characters
    ) -> str:
        if not 2 <= len(characters) <= 4:
            raise ValueError("group PvPvE rosters require two to four participants")
        if len({item.telegram_id for item in characters}) != len(characters):
            raise ValueError("a PvPvE roster cannot contain two characters from one account")
        context = proposal.context_payload or {}
        local_id = context.get("local_id")
        if not isinstance(local_id, str) or not local_id:
            raise ValueError("group Hunt is missing its frozen Local")
        now = _utcnow()
        await self._match_lock(session, local_id, len(characters))
        queue = PvpveQueue(
            id=uuid4(),
            server_id=self.server_id,
            local_id=local_id,
            roster_size=len(characters),
            source_type="group",
            group_id=proposal.group_id,
            proposal_id=proposal.id,
            roster_snapshot=[item.id.hex for item in characters],
            created_at=now,
            expires_at=now + GROUP_MATCH_WINDOW,
        )
        session.add(queue)
        await session.flush()
        for ordinal, character in enumerate(characters, start=1):
            activity = GameActivity(
                id=uuid4(),
                character_id=character.id,
                content_id=PVPVE_QUEUE_CONTENT_ID,
                status="active",
                state_version=0,
                ruleset_version=RULESET,
                last_valid_action_at=now,
            )
            session.add(activity)
            await session.flush()
            session.add(
                PvpveQueueMember(
                    queue_id=queue.id,
                    character_id=character.id,
                    account_id=character.telegram_id,
                    game_activity_id=activity.id,
                    actor_key=f"q{ordinal}",
                    ordinal=ordinal,
                )
            )
        await session.flush()
        await self._try_match(session, queue, now=now)
        return queue.id.hex

    async def refresh_queue(
        self,
        actor: int,
        activity_id: UUID | None = None,
        *,
        queue_id: UUID | None = None,
    ) -> bool:
        """Refresh one queue without first locking its viewer's Character row."""
        if activity_id is None and queue_id is None:
            return False
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return False
            query = (
                select(PvpveQueueMember)
                .join(PvpveQueue, PvpveQueue.id == PvpveQueueMember.queue_id)
                .where(
                    PvpveQueueMember.character_id == character.id,
                    PvpveQueue.status == "waiting",
                )
            )
            if queue_id is not None:
                query = query.where(PvpveQueue.id == queue_id)
            else:
                query = query.where(PvpveQueueMember.game_activity_id == activity_id)
            seed = await session.scalar(
                query.order_by(PvpveQueue.created_at.desc(), PvpveQueue.id.desc())
                .limit(1)
            )
            if seed is None:
                return False
            queue_hint = await session.get(PvpveQueue, seed.queue_id)
            activity = await session.get(GameActivity, seed.game_activity_id)
            if (
                queue_hint is None
                or activity is None
                or activity.content_id != PVPVE_QUEUE_CONTENT_ID
            ):
                return False
            return await self._settle_waiting(session, queue_hint)

    async def cancel_queue(
        self,
        actor: int,
        activity_id: UUID | None = None,
        *,
        queue_id: UUID | None = None,
    ) -> RoadView | None:
        """Cancel a waiting queue before any PvP encounter or Vigor cost exists."""
        if activity_id is None and queue_id is None:
            return None
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            query = (
                select(PvpveQueueMember)
                .join(PvpveQueue, PvpveQueue.id == PvpveQueueMember.queue_id)
                .where(PvpveQueueMember.character_id == character.id)
            )
            if queue_id is not None:
                query = query.where(PvpveQueue.id == queue_id)
            else:
                query = query.where(
                    PvpveQueueMember.game_activity_id == activity_id,
                    PvpveQueue.status == "waiting",
                )
            seed = await session.scalar(
                query.order_by(PvpveQueue.created_at.desc(), PvpveQueue.id.desc())
                .limit(1)
            )
            if seed is None and queue_id is None:
                # A repeated legacy callback is a safe no-op; resolve it to the
                # latest cancelled attempt only after no current queue matched.
                seed = await session.scalar(
                    select(PvpveQueueMember)
                    .join(PvpveQueue, PvpveQueue.id == PvpveQueueMember.queue_id)
                    .where(
                        PvpveQueueMember.character_id == character.id,
                        PvpveQueueMember.game_activity_id == activity_id,
                        PvpveQueue.status == "cancelled",
                    )
                    .order_by(PvpveQueue.created_at.desc(), PvpveQueue.id.desc())
                    .limit(1)
                )
            if seed is None:
                return None
            queue_hint = await session.get(PvpveQueue, seed.queue_id)
            activity_id = seed.game_activity_id
            activity = await session.get(GameActivity, activity_id)
            if queue_hint is None or activity is None:
                return None
            if queue_hint.status != "waiting":
                return await self._view_after_queue_resolution(
                    session, character, activity
                )
            if activity.content_id != PVPVE_QUEUE_CONTENT_ID:
                return await self._route_activity(session, character, activity)
            await self._match_lock(session, queue_hint.local_id, queue_hint.roster_size)
            queue = await session.scalar(
                select(PvpveQueue)
                .where(PvpveQueue.id == seed.queue_id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
            if queue is None:
                return None
            members, _characters, activities = await self._lock_queue_roster(
                session, queue.id
            )
            now = _utcnow()
            if queue.status == "waiting":
                await self._cancel_queue(session, queue, members, activities, now)
                await session.flush()
            world = await session.scalar(
                select(WorldState).where(WorldState.character_id == character.id)
            )
            blocking = await self.road._road_blocking_view(session, character)
            if blocking is not None:
                return blocking
            return await self.road._view_for_world(session, character, world) if world else None

    async def _view_after_queue_resolution(self, session, character, activity):
        blocking = await self.road._road_blocking_view(session, character)
        if blocking is not None:
            return blocking
        refreshed = await session.get(GameActivity, activity.id, populate_existing=True)
        if refreshed is not None and refreshed.status == "active":
            routed = await self._route_activity(session, character, refreshed)
            if routed is not None:
                return routed
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == character.id)
        )
        return await self.road._view_for_world(session, character, world) if world else None

    async def view_for_activity(self, session, character, activity) -> RoadView | None:
        if activity.content_id == PVPVE_QUEUE_CONTENT_ID:
            member = await session.scalar(
                select(PvpveQueueMember)
                .join(PvpveQueue, PvpveQueue.id == PvpveQueueMember.queue_id)
                .where(
                    PvpveQueueMember.game_activity_id == activity.id,
                    PvpveQueueMember.character_id == character.id,
                    PvpveQueue.status == "waiting",
                )
                .order_by(PvpveQueue.created_at.desc(), PvpveQueue.id.desc())
                .limit(1)
            )
            if member is None:
                return None
            queue = await session.get(PvpveQueue, member.queue_id)
            world = await session.scalar(
                select(WorldState).where(WorldState.character_id == character.id)
            )
            if queue is None or queue.status != "waiting":
                refreshed = await session.get(GameActivity, activity.id, populate_existing=True)
                if refreshed is not None and refreshed.content_id != PVPVE_QUEUE_CONTENT_ID:
                    return await self._route_activity(session, character, refreshed)
                return await self.road._view_for_world(session, character, world) if world else None
            return self._queue_view(character, activity, queue, _utcnow())
        if activity.content_id == PVPVE_CONTENT_ID:
            return await self._collision_view_for_activity(session, character, activity)
        return None

    async def handle_action(
        self,
        actor: int,
        activity_id: UUID,
        version: int,
        action: str | None = None,
        *,
        consumable_id: str | None = None,
        target_id: str | None = None,
        effect_id: str | None = None,
        action_index: int | None = None,
        target_code: str | None = None,
    ) -> tuple[bool, RoadView | None]:
        async with self.sessions.begin() as session:
            seed_character = await self._character(session, actor)
            if seed_character is None:
                return False, None
            seed_activity = await session.scalar(
                select(GameActivity).where(
                    GameActivity.id == activity_id,
                    GameActivity.character_id == seed_character.id,
                )
            )
            if seed_activity is None or seed_activity.content_id != PVPVE_CONTENT_ID:
                return False, None
            seed_member = await session.scalar(
                select(PvpveCollisionMember).where(
                    PvpveCollisionMember.character_id == seed_character.id,
                    PvpveCollisionMember.game_activity_id == activity_id,
                )
            )
            if seed_member is None:
                return False, None
            collision, members, char_by_id, activity_by_id = await self._lock_collision(
                session, seed_member.collision_id
            )
            if collision is None:
                return True, None
            member = next((row for row in members if row.game_activity_id == activity_id), None)
            character = char_by_id.get(seed_character.id)
            activity = activity_by_id.get(activity_id)
            if member is None or character is None or activity is None:
                return True, None
            if collision.status != "active" or activity.status != "active":
                return True, await self._view_after_resolution(session, character, activity)
            combat, meta = _load_round(collision)
            choice = None
            # No PvP os frascos têm lista própria; o botão do Desbravar só redesenha a luta.
            open_now = collision.state_version == version and _standing(combat, member)
            if open_now and action_index == FLASK_ACTION:
                choice = await flask_choice(
                    session,
                    character.id,
                    choice_state(combat, member.actor_key),
                    member.actor_key,
                    target_code or "",
                )
            elif open_now and consumable_id is None:
                choice = self._choice(
                    combat, member.actor_key, action, target_id, action_index, target_code
                )
            if choice is None:
                return True, await self._combat_view(
                    session, character, activity, collision, member, combat, meta
                )
            now = _utcnow()
            if choice[0].startswith(CONSUMABLE_ACTION):
                # O frasco vale na hora; a ação da rodada continua aberta.
                updated = use_flask_now(
                    combat,
                    member.actor_key,
                    choice[0].removeprefix(CONSUMABLE_ACTION),
                    choice[1],
                    choice[2] if len(choice) > 2 else None,
                    pending_turn=True,
                )
                if updated is not None:
                    await spend_used(
                        session, character.id, member.actor_key,
                        updated.events[len(combat.events) :],
                    )
                    combat = updated
                    member.contributed = True
                    if combat.result:
                        await self._advance(
                            session, collision, members, char_by_id, activity_by_id,
                            combat, meta, now,
                        )
                    else:
                        character.hp = combat.fighters[member.actor_key].hp
                        _store_round(collision, combat, meta)
                    await session.flush()
                return True, await self._view_after_resolution(session, character, activity)
            missed = dict(meta.get("missed") or {})
            missed[member.actor_key] = [0, (missed.get(member.actor_key) or [0, 0])[1]]
            meta = {
                "deadline": meta.get("deadline") or (now + ROUND_TTL).isoformat(),
                "choices": {**(meta.get("choices") or {}), member.actor_key: list(choice)},
                "missed": missed,
            }
            member.contributed = True
            if all(
                row.actor_key in meta["choices"] for row in members if _standing(combat, row)
            ):
                await self._play_round(
                    session, collision, members, char_by_id, activity_by_id, combat, meta, now
                )
            else:
                _store_round(collision, combat, meta)
            await session.flush()
            return True, await self._view_after_resolution(session, character, activity)

    @staticmethod
    def _choice(combat, key, action, target_id, action_index, target_code):
        """``(ação, alvo)`` válidos para a rodada aberta, ou ``None``."""
        preview = choice_state(combat, key)
        if action_index is not None:
            return campaign_action_intent(preview, key, action_index, target_code or "x")
        if action not in allowed_actions(preview, key):
            return None
        if action == "defend":
            return action, None
        targets = action_target_ids(preview, action, actor_key=key)
        if target_id is None:
            target_id = targets[0] if targets else None
        return (action, target_id) if target_id in targets else None

    async def _lock_collision(self, session, collision_id: UUID):
        """Trava a colisão inteira: ``(colisão, membros, personagens, atividades)``."""
        collision = await session.scalar(
            select(PvpveCollision)
            .where(PvpveCollision.id == collision_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        if collision is None:
            return None, [], {}, {}
        members = list(
            (
                await session.scalars(
                    select(PvpveCollisionMember)
                    .where(PvpveCollisionMember.collision_id == collision_id)
                    .order_by(PvpveCollisionMember.character_id)
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
            ).all()
        )
        characters = await self._lock_characters(session, [row.character_id for row in members])
        activities = (
            await session.scalars(
                select(GameActivity)
                .where(GameActivity.id.in_([row.game_activity_id for row in members]))
                .order_by(GameActivity.id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
        ).all()
        return (
            collision,
            members,
            {row.id: row for row in characters},
            {row.id: row for row in activities},
        )

    async def _play_round(
        self, session, collision, members, characters, activities, combat, meta, now
    ) -> None:
        choices = {key: tuple(value) for key, value in (meta.get("choices") or {}).items()}
        updated = resolve_simultaneous_round(combat, choices)
        for row in members:
            await spend_used(
                session, row.character_id, row.actor_key, updated.events[len(combat.events) :]
            )
        await self._advance(
            session, collision, members, characters, activities, updated, meta, now
        )

    async def _advance(
        self, session, collision, members, characters, activities, combat, meta, now
    ) -> None:
        _store_round(collision, combat, _new_round(now, meta.get("missed")))
        for row in members:
            fighter = combat.fighters.get(row.actor_key)
            if fighter is not None:
                characters[row.character_id].hp = fighter.hp
            activity = activities[row.game_activity_id]
            activity.state_version = combat.version
            activity.last_valid_action_at = now
        if combat.result:
            await self._resolve_collision(
                session, collision, members, characters, activities, combat, now=now
            )

    async def resolve_overdue(self, collision_id: UUID, *, now: datetime | None = None) -> bool:
        """Prazo da rodada: quem não escolheu perde a vez; ausente repetido perde a luta."""
        now = now or _utcnow()
        async with self.sessions.begin() as session:
            collision, members, characters, activities = await self._lock_collision(
                session, collision_id
            )
            if collision is None or collision.status != "active":
                return False
            combat, meta = _load_round(collision)
            deadline = _deadline(meta)
            if deadline is not None and deadline > now:
                return False
            if deadline is None or now - deadline > DOWNTIME_GRACE:
                # Luta antiga ou servidor fora do ar: ninguém é punido, a rodada reabre.
                _store_round(
                    collision,
                    combat,
                    {**meta, "deadline": (now + ROUND_TTL).isoformat()},
                )
                return False
            choices = meta.get("choices") or {}
            missed = dict(meta.get("missed") or {})
            absent = []
            for row in members:
                if not _standing(combat, row) or row.actor_key in choices:
                    continue
                streak, total = missed.get(row.actor_key) or [0, 0]
                missed[row.actor_key] = [streak + 1, total + 1]
                if (
                    streak + 1 >= AFK_CONSECUTIVE_TIMEOUTS
                    or total + 1 >= AFK_TOTAL_TIMEOUTS
                ):
                    absent.append(row)
            meta = {**meta, "missed": missed}
            version = combat.version
            for row in absent:
                # Os dois lados podem sumir na mesma rodada: ninguém fica com a presa.
                combat.fighters[row.actor_key].hp = Decimal(0)
            sides = {row.side for row in members if _standing(combat, row)}
            if absent and len(sides) < 2:
                combat.result = "victory" if sides == {"a"} else "defeat"
                combat.order = ()
                combat.turn_index = 0
                combat.version = version + 1
                await self._advance(
                    session, collision, members, characters, activities, combat, meta, now
                )
                return True
            for row in absent:
                combat.fighters[row.actor_key].hp = Decimal(1)
                combat = withdraw_fighter(combat, row.actor_key)
            await self._play_round(
                session, collision, members, characters, activities, combat, meta, now
            )
            return True

    async def tick(self, activity_id: UUID, *, now: datetime | None = None) -> None:
        """Chamado pela tela viva: resolve a rodada se o prazo dela acabou."""
        async with self.sessions() as session:
            collision = await session.scalar(
                select(PvpveCollision)
                .join(
                    PvpveCollisionMember,
                    PvpveCollisionMember.collision_id == PvpveCollision.id,
                )
                .where(
                    PvpveCollisionMember.game_activity_id == activity_id,
                    PvpveCollision.status == "active",
                )
            )
            if collision is None:
                return
            deadline = _deadline((collision.combat_snapshot or {}).get(_ROUND_KEY) or {})
        if deadline is None or deadline <= (now or _utcnow()):
            await self.resolve_overdue(collision.id, now=now)

    async def run_maintenance(self, *, now: datetime | None = None) -> int:
        """Fecha buscas e rodadas vencidas mesmo sem nenhuma tela aberta (ex.: reinício)."""
        moment = now or _utcnow()
        async with self.sessions() as session:
            overdue = [
                row.id
                for row in (
                    await session.scalars(
                        select(PvpveCollision).where(
                            PvpveCollision.server_id == self.server_id,
                            PvpveCollision.status == "active",
                        )
                    )
                ).all()
                if (deadline := _deadline((row.combat_snapshot or {}).get(_ROUND_KEY) or {}))
                is None
                or deadline <= moment
            ]
            searches = (
                await session.scalars(
                    select(PvpveQueue.id).where(
                        PvpveQueue.server_id == self.server_id,
                        PvpveQueue.status == "waiting",
                        PvpveQueue.source_type == "manual",
                        PvpveQueue.expires_at <= moment,
                    )
                )
            ).all()
        for collision_id in overdue:
            await self.resolve_overdue(collision_id, now=now)
        for queue_id in searches:
            async with self.sessions.begin() as session:
                hint = await session.get(PvpveQueue, queue_id)
                if hint is not None:
                    await self._settle_waiting(session, hint)
        return len(overdue) + len(searches)

    async def action_intent(
        self, actor: int, activity_id: UUID, version: int, action_index: int, target_code: str
    ) -> RoadView | None:
        handled, view = await self.handle_action(
            actor,
            activity_id,
            version,
            action_index=action_index,
            target_code=target_code,
        )
        return view if handled else None

    async def consumable_selection(
        self, actor: int, activity_id: UUID, version: int, **_kwargs
    ) -> RoadView | None:
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            activity = await session.scalar(
                select(GameActivity).where(
                    GameActivity.id == activity_id,
                    GameActivity.character_id == character.id,
                    GameActivity.content_id == PVPVE_CONTENT_ID,
                )
            )
            if activity is None:
                return None
            view = await self._collision_view_for_activity(session, character, activity)
            if view is None or view.kind != "combat":
                return view
            return view

    async def acknowledge_defeat(self, session, character) -> bool:
        member = await session.scalar(
            select(PvpveCollisionMember)
            .join(PvpveCollision, PvpveCollisionMember.collision_id == PvpveCollision.id)
            .where(
                PvpveCollisionMember.character_id == character.id,
                PvpveCollisionMember.status == "defeated",
                PvpveCollisionMember.result_acknowledged.is_(False),
            )
            .order_by(PvpveCollision.created_at.desc(), PvpveCollision.id.desc())
            .limit(1)
            .with_for_update()
        )
        if member is None:
            return False
        member.result_acknowledged = True
        return True

    async def settle_domain(
        self, session, character, activity, context, event, components, *, paid
    ):
        collision_id = context.pvpve_collision_id
        if collision_id is None or not context.pvpve_domain_eligible:
            return
        collision = await session.scalar(
            select(PvpveCollision)
            .where(PvpveCollision.id == collision_id)
            .with_for_update()
        )
        existing = await session.get(PvpveDomainGrant, (collision_id, character.id))
        if existing is not None:
            return
        member = await session.get(PvpveCollisionMember, (collision_id, character.id))
        if member is None or collision is None or member.status != "prey":
            return
        if not paid:
            session.add(
                PvpveDomainGrant(
                    collision_id=collision_id,
                    character_id=character.id,
                    crowns=0,
                    material_id=None,
                    status="no_economic_reward",
                )
            )
            return
        opposing_accounts = list(
            (
                await session.scalars(
                    select(PvpveCollisionMember.account_id)
                    .where(
                        PvpveCollisionMember.collision_id == collision_id,
                        PvpveCollisionMember.side != member.side,
                    )
                    .order_by(PvpveCollisionMember.account_id)
                )
            ).all()
        )
        pairs = sorted(
            {
                (min(member.account_id, account_id), max(member.account_id, account_id))
                for account_id in opposing_accounts
                if account_id != member.account_id
            }
        )
        if not pairs:
            session.add(
                PvpveDomainGrant(
                    collision_id=collision_id,
                    character_id=character.id,
                    crowns=0,
                    material_id=None,
                    status="no_opponent",
                )
            )
            return
        await session.execute(
            insert(PvpveAccountPair)
            .values([{"account_a": a, "account_b": b} for a, b in pairs])
            .on_conflict_do_nothing(index_elements=["account_a", "account_b"])
        )
        pair_rows = list(
            (
                await session.scalars(
                    select(PvpveAccountPair)
                    .where(
                        tuple_(PvpveAccountPair.account_a, PvpveAccountPair.account_b).in_(
                            pairs
                        )
                    )
                    .order_by(PvpveAccountPair.account_a, PvpveAccountPair.account_b)
                    .with_for_update()
                )
            ).all()
        )
        now = _utcnow()
        if any(row.domain_until is not None and row.domain_until > now for row in pair_rows):
            session.add(
                PvpveDomainGrant(
                    collision_id=collision_id,
                    character_id=character.id,
                    crowns=0,
                    material_id=None,
                    status="locked",
                )
            )
            return
        reference = context.pvpve_reference_level or context.enemy_level
        bonus_crowns = ceil_crowns(Decimal("0.05"), reference)
        material_id = material_for(
            context.creature_id,
            f"pvpve-domain:{collision_id.hex}:{character.id.hex}",
        )
        character.crowns += bonus_crowns
        await self.road._deliver_material(
            session,
            character,
            material_id,
            1,
            f"pvpvd:{collision_id.hex}:{character.id.hex}:m",
        )
        session.add(
            PvpveDomainGrant(
                collision_id=collision_id,
                character_id=character.id,
                crowns=bonus_crowns,
                material_id=material_id,
                status="granted",
            )
        )
        components.extend(
            [
                ("crowns", None, bonus_crowns, {"source": "dominio_do_rastro"}),
                (
                    "material",
                    material_id,
                    1,
                    {"material_id": material_id, "bound": False, "source": "dominio_do_rastro"},
                ),
            ]
        )
        until = now + DOMAIN_COOLDOWN
        for row in pair_rows:
            row.domain_until = max(row.domain_until or until, until)

    async def finish_prey(self, session, collision_id: UUID, *, victory: bool) -> None:
        collision = await session.scalar(
            select(PvpveCollision)
            .where(PvpveCollision.id == collision_id)
            .with_for_update()
        )
        if collision is None or collision.status in {"completed", "failed"}:
            return
        members = list(
            (
                await session.scalars(
                    select(PvpveCollisionMember)
                    .where(
                        PvpveCollisionMember.collision_id == collision_id,
                        PvpveCollisionMember.status == "prey",
                    )
                    .with_for_update()
                )
            ).all()
        )
        now = _utcnow()
        for member in members:
            member.status = "settled"
            member.prey_result = "victory" if victory else "defeat"
            member.settled_at = now
        collision.status = "completed" if victory else "failed"
        collision.resolved_at = now
        await self._finish_group_proposals(session, collision, now, victory=victory)
        await session.flush()

    async def finish_prey_member(
        self,
        session,
        collision_id: UUID,
        character_id: UUID,
        *,
        victory: bool,
    ) -> None:
        collision = await session.scalar(
            select(PvpveCollision)
            .where(PvpveCollision.id == collision_id)
            .with_for_update()
        )
        if collision is None or collision.status in {"completed", "failed"}:
            return
        member = await session.scalar(
            select(PvpveCollisionMember)
            .where(
                PvpveCollisionMember.collision_id == collision_id,
                PvpveCollisionMember.character_id == character_id,
            )
            .with_for_update()
        )
        if member is None or member.status != "prey":
            return
        member.status = "settled"
        member.prey_result = "victory" if victory else "defeat"
        member.settled_at = _utcnow()
        remaining = await session.scalar(
            select(func.count(PvpveCollisionMember.character_id)).where(
                PvpveCollisionMember.collision_id == collision_id,
                PvpveCollisionMember.status == "prey",
            )
        )
        if not remaining:
            await self.finish_prey(session, collision_id, victory=victory)

    async def _route_activity(self, session, character, activity):
        if activity.content_id == GROUP_HUNT_CONTENT:
            return await self.road.group_hunts.view_for_activity(session, character, activity)
        if activity.content_id == HUNT_CONTENT:
            return await self.victory_view(
                session, character, activity
            ) or await self.road._combat_view(session, character, activity)
        if activity.content_id == PVPVE_CONTENT_ID:
            return await self._collision_view_for_activity(session, character, activity)
        return None

    async def _collision_view_for_activity(self, session, character, activity):
        member = await session.scalar(
            select(PvpveCollisionMember).where(
                PvpveCollisionMember.game_activity_id == activity.id,
                PvpveCollisionMember.character_id == character.id,
            )
        )
        if member is None:
            return None
        if member.status == "defeated" and not member.result_acknowledged:
            return await self._defeat_view(session, character, activity, member)
        if member.status != "active":
            return None
        collision = await session.get(PvpveCollision, member.collision_id)
        if collision is None or collision.status != "active":
            return None
        combat, meta = _load_round(collision)
        return await self._combat_view(
            session, character, activity, collision, member, combat, meta
        )

    async def _combat_view(
        self, session, character, activity, collision, member, combat, meta
    ):
        return RoadView(
            "combat",
            character.id,
            _location_label(collision.local_id),
            activity.id,
            collision.id,
            collision.combat_id,
            combat,
            state_version=collision.state_version,
            vigor=character.vigor,
            max_vigor=character.max_vigor,
            name=await combat_display_name(session, character),
            hp=character.hp,
            max_hp=character.max_hp,
            consumable_options=(),
            consumable_quantities=(),
            combat_context="pvpve",
            combat_actor_key=member.actor_key,
            pvpve_ready=tuple(meta.get("choices") or {}),
            pvpve_choice=tuple((meta.get("choices") or {}).get(member.actor_key) or ()),
            pvpve_rival_ids=await self._rival_ids(session, member),
        )

    async def _rival_ids(self, session, member) -> tuple[int, ...]:
        """Telegram dos adversários, na ordem da luta: é deles o retrato da tela."""
        rows = await session.scalars(
            select(PvpveCollisionMember.account_id)
            .where(
                PvpveCollisionMember.collision_id == member.collision_id,
                PvpveCollisionMember.side != member.side,
            )
            .order_by(PvpveCollisionMember.actor_key)
        )
        return tuple(rows.all())

    async def _rival_name(self, session, member) -> str:
        rivals = (
            await session.scalars(
                select(Character)
                .join(PvpveCollisionMember, PvpveCollisionMember.character_id == Character.id)
                .where(
                    PvpveCollisionMember.collision_id == member.collision_id,
                    PvpveCollisionMember.side != member.side,
                )
                .order_by(PvpveCollisionMember.actor_key)
            )
        ).all()
        return ", ".join([await combat_display_name(session, rival) for rival in rivals])

    async def victory_view(self, session, character, activity) -> RoadView | None:
        """Vitória sobre o rival, antes da presa. ``None`` depois que o jogador segue."""
        row = (
            await session.execute(
                select(PvpveCollisionMember, PvpveCollision)
                .join(PvpveCollision, PvpveCollision.id == PvpveCollisionMember.collision_id)
                .where(
                    PvpveCollisionMember.game_activity_id == activity.id,
                    PvpveCollisionMember.character_id == character.id,
                    PvpveCollisionMember.status == "prey",
                    PvpveCollisionMember.result_acknowledged.is_(False),
                )
            )
        ).first()
        if row is None:
            return None
        member, collision = row
        if (
            collision.resolved_at is None
            or activity.last_valid_action_at > collision.resolved_at
        ):
            # A luta contra a presa já começou.
            return None
        return RoadView(
            "pvpve_victory",
            character.id,
            _location_label(collision.local_id),
            activity_id=activity.id,
            name=await combat_display_name(session, character),
            hp=character.hp,
            max_hp=character.max_hp,
            combat_context="pvpve",
            rival_name=await self._rival_name(session, member),
        )

    async def begin_prey(self, actor: int, activity_id: UUID) -> None:
        """O vencedor segue o rastro: a presa aparece com o turno inteiro pela frente."""
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return
            member = await session.scalar(
                select(PvpveCollisionMember)
                .where(
                    PvpveCollisionMember.game_activity_id == activity_id,
                    PvpveCollisionMember.character_id == character.id,
                    PvpveCollisionMember.status == "prey",
                    PvpveCollisionMember.result_acknowledged.is_(False),
                )
                .with_for_update()
            )
            if member is None:
                return
            member.result_acknowledged = True
            activity = await session.get(GameActivity, activity_id, with_for_update=True)
            record = await session.scalar(
                select(CombatRecord)
                .join(Encounter, Encounter.id == CombatRecord.encounter_id)
                .where(Encounter.game_activity_id == activity_id)
                .with_for_update()
            )
            activity.last_valid_action_at = _utcnow()
            if record is not None and record.snapshot.get("turn_deadline") is not None:
                record.snapshot = {
                    **record.snapshot,
                    "turn_deadline": turn_clock.now() + turn_clock.TURN_SECONDS,
                }

    async def leave_prey(self, actor: int, activity_id: UUID) -> None:
        """O vencedor vai embora antes de encontrar a presa: sem recompensa e sem custo."""
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return
            activity = await session.scalar(
                select(GameActivity)
                .where(
                    GameActivity.id == activity_id,
                    GameActivity.character_id == character.id,
                    GameActivity.content_id == HUNT_CONTENT,
                    GameActivity.status == "active",
                )
                .with_for_update()
            )
            if activity is None or await self.victory_view(session, character, activity) is None:
                return
            context = await session.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == activity_id)
                .with_for_update()
            )
            activity.status = "completed"
            activity.last_valid_action_at = _utcnow()
            context.result_acknowledged = True
            await self.finish_prey_member(
                session, context.pvpve_collision_id, character.id, victory=False
            )

    async def _defeat_view(self, session, character, activity, member):
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == character.id)
        )
        recovery_location = world.location if world is not None else None
        recovery_brazier = None
        if recovery_location in BRAZIER_FOR_LOCATION:
            brazier_id = BRAZIER_FOR_LOCATION[recovery_location]
            recovery_brazier = BRAZIER_DETAILS[brazier_id][1]
        return RoadView(
            "hunt_defeat",
            character.id,
            _location_label(
                await session.scalar(
                    select(PvpveCollision.local_id).where(
                        PvpveCollision.id == member.collision_id
                    )
                )
            ),
            activity_id=activity.id,
            name=await combat_display_name(session, character),
            hp=character.hp,
            max_hp=character.max_hp,
            recovery_brazier=recovery_brazier,
            recovery_location=recovery_location,
            combat_context="pvpve",
            rival_name=await self._rival_name(session, member),
        )

    async def _view_after_resolution(self, session, character, activity):
        if activity.content_id == PVPVE_CONTENT_ID and activity.status == "failed":
            return await self._collision_view_for_activity(session, character, activity)
        return await self._route_activity(session, character, activity)

    async def _try_match(self, session, current, *, now) -> bool:
        if current.status != "waiting" or current.expires_at <= now:
            return False
        candidates = list(
            (
                await session.scalars(
                    select(PvpveQueue)
                    .where(
                        PvpveQueue.server_id == current.server_id,
                        (
                            or_(
                                PvpveQueue.local_id == current.local_id,
                                and_(
                                    PvpveQueue.source_type == "manual",
                                    PvpveQueue.local_id.in_(_region_local_ids(current.local_id)),
                                ),
                            )
                            if current.source_type == "manual"
                            else PvpveQueue.local_id == current.local_id
                        ),
                        PvpveQueue.roster_size == current.roster_size,
                        PvpveQueue.source_type == current.source_type,
                        PvpveQueue.status == "waiting",
                        PvpveQueue.expires_at > now,
                        PvpveQueue.id != current.id,
                    )
                    .order_by(PvpveQueue.created_at, PvpveQueue.id)
                    .with_for_update()
                )
            ).all()
        )
        current_members = list(
            (
                await session.scalars(
                    select(PvpveQueueMember)
                    .where(PvpveQueueMember.queue_id == current.id)
                    .order_by(PvpveQueueMember.ordinal)
                )
            ).all()
        )
        if len(current_members) != current.roster_size:
            return False
        current_accounts = {row.account_id for row in current_members}
        for candidate in candidates:
            if (
                current.group_id is not None
                and candidate.group_id == current.group_id
            ):
                continue
            candidate_members = list(
                (
                    await session.scalars(
                        select(PvpveQueueMember)
                        .where(PvpveQueueMember.queue_id == candidate.id)
                        .order_by(PvpveQueueMember.ordinal)
                    )
                ).all()
            )
            if len(candidate_members) != candidate.roster_size:
                continue
            candidate_accounts = {row.account_id for row in candidate_members}
            if current_accounts.intersection(candidate_accounts):
                continue
            if current.source_type == "manual" and not await self._same_level_group(
                session, current.local_id, current_members, candidate_members
            ):
                continue
            if not await self._pairing_available(
                session, current_accounts, candidate_accounts, now
            ):
                continue
            if not await self._queue_roster_valid(
                session, current, current_members
            ) or not await self._queue_roster_valid(
                session, candidate, candidate_members
            ):
                continue
            await self._create_collision(
                session,
                current,
                current_members,
                candidate,
                candidate_members,
                now=now,
            )
            return True
        return False

    async def _same_level_group(self, session, local_id, members_a, members_b) -> bool:
        """Dentro da faixa da Região só cruza com quem está na faixa; acima dela, com quem
        também passou. Os dois lados nunca veem o motivo (regra oculta)."""
        cap = _region_level_cap(local_id)
        levels = (
            await session.scalars(
                select(Character.level).where(
                    Character.id.in_([row.character_id for row in (*members_a, *members_b)])
                )
            )
        ).all()
        return len({level > cap for level in levels}) == 1

    async def _queue_roster_valid(self, session, queue, members) -> bool:
        char_ids = [row.character_id for row in members]
        characters = list(
            (
                await session.scalars(
                    select(Character).where(Character.id.in_(char_ids))
                )
            ).all()
        )
        by_id = {row.id: row for row in characters}
        activities = list(
            (
                await session.scalars(
                    select(GameActivity).where(
                        GameActivity.id.in_([member.game_activity_id for member in members])
                    )
                )
            ).all()
        )
        activity_by_id = {row.id: row for row in activities}
        if len(characters) != queue.roster_size or len(activities) != queue.roster_size:
            return False
        for member in members:
            character = by_id.get(member.character_id)
            activity = activity_by_id.get(member.game_activity_id)
            world = await session.scalar(
                select(WorldState).where(WorldState.character_id == member.character_id)
            )
            profile = (
                await self.road._pvpve_local_profile(
                    session, character, world, queue.source_type
                )
                if character is not None
                else None
            )
            if (
                character is None
                or activity is None
                or activity.status != "active"
                or activity.content_id != PVPVE_QUEUE_CONTENT_ID
                or character.hp <= 0
                or character.delivery_blocked
                or world is None
                or profile is None
                or (
                    profile.local_id != queue.local_id
                    # O hub sorteia um Local da Região a cada leitura: vale a Região.
                    and not (
                        queue.source_type == "manual"
                        and profile.local_id in _region_local_ids(queue.local_id)
                    )
                )
            ):
                return False
        return True

    async def _pairing_available(self, session, accounts_a, accounts_b, now) -> bool:
        accounts = sorted(accounts_a | accounts_b)
        if accounts:
            await session.execute(
                insert(PvpveAccountCooldown)
                .values([{"account_id": account_id} for account_id in accounts])
                .on_conflict_do_nothing(index_elements=["account_id"])
            )
            cooldowns = list(
                (
                    await session.scalars(
                        select(PvpveAccountCooldown)
                        .where(PvpveAccountCooldown.account_id.in_(accounts))
                        .order_by(PvpveAccountCooldown.account_id)
                        .with_for_update()
                    )
                ).all()
            )
            if any(
                row.pvp_until is not None and row.pvp_until > now
                for row in cooldowns
            ):
                return False
        active_accounts = set(
            (
                await session.scalars(
                    select(PvpveCollisionMember.account_id)
                    .join(
                        PvpveCollision,
                        PvpveCollision.id == PvpveCollisionMember.collision_id,
                    )
                    .where(
                        PvpveCollisionMember.account_id.in_(accounts),
                        PvpveCollision.status.in_(("active", "prey")),
                    )
                )
            ).all()
        )
        if active_accounts:
            return False
        pairs = sorted(
            {
                (min(a, b), max(a, b))
                for a in accounts_a
                for b in accounts_b
                if a != b
            }
        )
        rows = list(
            (
                await session.scalars(
                    select(PvpveAccountPair).where(
                        tuple_(PvpveAccountPair.account_a, PvpveAccountPair.account_b).in_(
                            pairs
                        )
                    )
                )
            ).all()
        )
        return not any(
            row.last_match_at is not None
            and row.last_match_at + REMATCH_COOLDOWN > now
            for row in rows
        )

    async def _create_collision(
        self, session, queue_a, members_a, queue_b, members_b, *, now
    ) -> None:
        collision_id = uuid4()
        member_specs = []
        characters_by_id = {
            row.id: row
            for row in (
                await session.scalars(
                    select(Character)
                    .where(
                        Character.id.in_(
                            [member.character_id for member in (*members_a, *members_b)]
                        )
                    )
                    .order_by(Character.id)
                )
            ).all()
        }
        for side, members in (("a", members_a), ("b", members_b)):
            for index, queued in enumerate(members, start=1):
                character = characters_by_id[queued.character_id]
                equipment = await load_equipment_configuration(
                    session, character, versus_players=True
                )
                arts = await load_active_art_configuration(session, character)
                reconcile_character_hp(character, equipment)
                member_specs.append(
                    (
                        queued,
                        character,
                        side,
                        PlayerCombatantSpec(
                            fighter_key=f"{side}{index}",
                            character_id=character.id.hex,
                            name=await combat_display_name(session, character),
                            character_class=character.character_class,
                            race=character.race,
                            level=character.level,
                            hp=character.hp,
                            equipment_configuration=equipment,
                            active_art_ids=arts.art_ids,
                            active_art_snapshots=tuple(
                                slot.to_data() for slot in arts.slots
                            ),
                        ),
                    )
                )
        left = tuple(row[3] for row in member_specs if row[2] == "a")
        right = tuple(row[3] for row in member_specs if row[2] == "b")
        combat = create_player_versus_player_combat(
            uuid4(),
            left,
            right,
            ruleset_version=RULESET,
            flavor="Um grupo rival cruza a trilha.",
            opening_log="⚔️ O confronto pela trilha começa.",
        )
        collision = PvpveCollision(
            id=collision_id,
            server_id=queue_a.server_id,
            local_id=queue_a.local_id,
            roster_size=queue_a.roster_size,
            queue_a_id=queue_a.id,
            queue_b_id=queue_b.id,
            combat_id=combat.id,
            ruleset_version=RULESET,
            state_version=combat.version,
            combat_snapshot={**encode(combat), _ROUND_KEY: _new_round(now)},
            status="active",
            created_at=now,
        )
        session.add(collision)
        await session.flush()
        queue_a.status = "matched"
        queue_b.status = "matched"
        queue_a.resolved_at = now
        queue_b.resolved_at = now
        for queued, character, side, spec in member_specs:
            activity = await session.get(GameActivity, queued.game_activity_id)
            if activity is None:
                continue
            activity.content_id = PVPVE_CONTENT_ID
            activity.state_version = combat.version
            activity.ruleset_version = RULESET
            activity.last_valid_action_at = now
            session.add(
                PvpveCollisionMember(
                    collision_id=collision.id,
                    character_id=character.id,
                    account_id=character.telegram_id,
                    game_activity_id=activity.id,
                    actor_key=spec.fighter_key,
                    side=side,
                    status="active",
                )
            )
        await session.flush()
        # §36: linked accounts on either side of the same trail clash are flagged.
        await record_linked_cooccurrence(
            session,
            server_id=collision.server_id,
            activity_kind="pvpve_collision",
            activity_reference=f"pvpve:{collision.id.hex}",
            characters=[row[1] for row in member_specs],
            now=now,
        )

    async def _resolve_collision(
        self, session, collision, members, characters, activities, combat, *, now
    ) -> None:
        alive_a = any(
            fighter.hp > 0 and fighter.side == "player" for fighter in combat.fighters.values()
        )
        alive_b = any(
            fighter.hp > 0 and fighter.side == "enemy" for fighter in combat.fighters.values()
        )
        winner = "a" if alive_a and not alive_b else "b" if alive_b and not alive_a else None
        collision.winner_side = winner
        collision.resolved_at = now
        collision.status = "prey" if winner is not None else "failed"
        await self._record_match_history(session, members, now)
        queues = {
            "a": await session.get(PvpveQueue, collision.queue_a_id),
            "b": await session.get(PvpveQueue, collision.queue_b_id),
        }
        sides: dict[str, list[PvpveCollisionMember]] = {"a": [], "b": []}
        for member in members:
            sides[member.side].append(member)
            character = characters[member.character_id]
            activity = activities[member.game_activity_id]
            fighter = combat.fighters.get(member.actor_key)
            if winner == member.side and fighter is not None and fighter.hp > 0:
                member.status = "prey"
                member.domain_eligible = member.contributed
                continue
            member.status = "defeated"
            member.domain_eligible = False
            member.settled_at = now
            world = await session.scalar(
                select(WorldState)
                .where(WorldState.character_id == character.id)
                .with_for_update()
            )
            activity.status = "failed"
            await self.road._recover_normal_pve_defeat(
                session, character, collision.local_id, world
            )
        if winner is None:
            for queue in queues.values():
                if queue is not None:
                    await self._finish_one_group_proposal(session, queue, now, victory=False)
            return
        queue = queues[winner]
        if queue is not None:
            await session.scalar(
                select(PvpveQueue)
                .where(PvpveQueue.id == queue.id)
                .with_for_update()
            )
        survivors = sorted(sides[winner], key=lambda row: row.actor_key)
        if queue is None:
            collision.status = "failed"
            return
        await self._materialize_survivor_prey(
            session,
            collision,
            queue,
            survivors,
            characters,
            activities,
            now=now,
        )
        losing_queue_id = collision.queue_b_id if winner == "a" else collision.queue_a_id
        losing_queue = await session.get(PvpveQueue, losing_queue_id)
        if losing_queue is not None:
            await self._finish_one_group_proposal(
                session, losing_queue, now, victory=False
            )

    async def _materialize_survivor_prey(
        self, session, collision, queue, survivors, characters, activities, *, now
    ) -> None:
        survivors = [
            member
            for member in survivors
            if characters[member.character_id].hp > 0
            and activities[member.game_activity_id].status == "active"
        ]
        if not survivors:
            collision.status = "failed"
            return
        survivor_characters = [characters[member.character_id] for member in survivors]
        reference_level = max(character.level for character in survivor_characters)
        collision.prey_reference_level = reference_level
        prey_seed = sha256(f"pvpve-prey:{collision.id.hex}".encode()).hexdigest()
        if queue.source_type == "group" and len(survivors) >= 2:
            proposal = await session.scalar(
                select(GroupActivityProposal)
                .where(GroupActivityProposal.id == queue.proposal_id)
                .with_for_update()
            )
            if proposal is None:
                for member in survivors:
                    activity = activities[member.game_activity_id]
                    activity.status = "failed"
                    member.status = "defeated"
                    member.domain_eligible = False
                    await self.road._recover_normal_pve_defeat(
                        session, characters[member.character_id], collision.local_id
                    )
                collision.status = "failed"
                return
            encounter_id = await self.road.group_hunts.materialize_queued_pve(
                session,
                proposal,
                survivor_characters,
                [activities[member.game_activity_id] for member in survivors],
                collision_id=collision.id,
                domain_eligible={
                    member.character_id: member.domain_eligible for member in survivors
                },
                reference_level=reference_level,
                seed=prey_seed,
            )
            proposal.activity_reference = encounter_id
        else:
            member = survivors[0]
            character = characters[member.character_id]
            activity = activities[member.game_activity_id]
            world = await session.scalar(
                select(WorldState).where(WorldState.character_id == character.id)
            )
            profile = await self.road._pvpve_local_profile(
                session, character, world, queue.source_type
            )
            if profile is None or (
                profile.local_id != collision.local_id
                and profile.local_id not in _region_local_ids(collision.local_id)
            ):
                activity.status = "failed"
                member.status = "defeated"
                member.domain_eligible = False
                await self.road._recover_normal_pve_defeat(
                    session, character, collision.local_id, world
                )
                collision.status = "failed"
                return
            await self.road._materialize_manual_hunt(
                session,
                character,
                world,
                profile,
                activity=activity,
                collision_id=collision.id,
                domain_eligible=member.domain_eligible,
                reference_level=reference_level,
                seed=prey_seed,
            )
            if queue.proposal_id is not None:
                await self._release_proposal_reservations(session, queue.proposal_id)
        collision.status = "prey"
        for member in survivors:
            member.status = "prey"
            activities[member.game_activity_id].last_valid_action_at = now

    async def _materialize_queue_pve(
        self, session, queue, members, characters, activities, *, now
    ) -> None:
        by_character = {row.id: row for row in characters}
        activity_by_character = {row.character_id: row for row in activities}
        roster = [by_character.get(row.character_id) for row in members]
        if (
            len(roster) != queue.roster_size
            or any(item is None for item in roster)
            or len(activity_by_character) != queue.roster_size
        ):
            await self._cancel_queue(session, queue, members, activities, now)
            return
        roster = [item for item in roster if item is not None]
        if any(
            item.hp <= 0
            or activity_by_character[item.id].status != "active"
            or activity_by_character[item.id].content_id != PVPVE_QUEUE_CONTENT_ID
            for item in roster
        ):
            await self._cancel_queue(session, queue, members, activities, now)
            return
        worlds = list(
            (
                await session.scalars(
                    select(WorldState).where(
                        WorldState.character_id.in_([item.id for item in roster])
                    )
                )
            ).all()
        )
        world_by_character = {row.character_id: row for row in worlds}
        if len(world_by_character) != len(roster):
            await self._cancel_queue(session, queue, members, activities, now)
            return
        first_location = world_by_character[roster[0].id].location
        profiles = [
            await self.road._pvpve_local_profile(
                session, item, world_by_character.get(item.id), queue.source_type
            )
            for item in roster
        ]
        if any(
            profile is None
            or profile.local_id != queue.local_id
            or world_by_character[item.id].location != first_location
            for item, profile in zip(roster, profiles, strict=True)
        ):
            await self._cancel_queue(session, queue, members, activities, now)
            return
        queue.status = "expired"
        queue.resolved_at = now
        proposal = await session.scalar(
            select(GroupActivityProposal)
            .where(GroupActivityProposal.id == queue.proposal_id)
            .with_for_update()
        )
        if proposal is None:
            await self._cancel_queue(session, queue, members, activities, now)
            return
        proposal.activity_reference = await self.road.group_hunts.materialize_queued_pve(
            session,
            proposal,
            roster,
            [activity_by_character[item.id] for item in roster],
        )

    async def _cancel_queue(self, session, queue, members, activities, now) -> None:
        queue.status = "cancelled"
        queue.resolved_at = now
        for activity in activities:
            if activity.status == "active" and activity.content_id == PVPVE_QUEUE_CONTENT_ID:
                activity.status = "completed"
                activity.last_valid_action_at = now
        if queue.proposal_id is not None:
            proposal = await session.get(
                GroupActivityProposal, queue.proposal_id, with_for_update=True
            )
            if proposal is not None and proposal.status == "started":
                proposal.status = "cancelled"
                proposal.cancel_reason = "pvpve_context_changed"
                proposal.finished_at = now
                proposal.revision += 1
                await self._release_proposal_reservations(session, proposal.id)

    async def _record_match_history(self, session, members, now) -> None:
        accounts_by_side = {
            side: {row.account_id for row in members if row.side == side}
            for side in ("a", "b")
        }
        pairs = sorted(
            {
                (min(a, b), max(a, b))
                for a in accounts_by_side["a"]
                for b in accounts_by_side["b"]
                if a != b
            }
        )
        accounts = sorted(accounts_by_side["a"] | accounts_by_side["b"])
        if accounts:
            await session.execute(
                insert(PvpveAccountCooldown)
                .values(
                    [
                        {"account_id": account_id, "pvp_until": now + PVP_COOLDOWN}
                        for account_id in accounts
                    ]
                )
                .on_conflict_do_nothing(index_elements=["account_id"])
            )
            cooldowns = list(
                (
                    await session.scalars(
                        select(PvpveAccountCooldown)
                        .where(PvpveAccountCooldown.account_id.in_(accounts))
                        .order_by(PvpveAccountCooldown.account_id)
                        .with_for_update()
                    )
                ).all()
            )
            for row in cooldowns:
                row.pvp_until = max(row.pvp_until or now, now + PVP_COOLDOWN)
        if pairs:
            await session.execute(
                insert(PvpveAccountPair)
                .values([{"account_a": a, "account_b": b, "last_match_at": now} for a, b in pairs])
                .on_conflict_do_nothing(index_elements=["account_a", "account_b"])
            )
            pair_rows = list(
                (
                    await session.scalars(
                        select(PvpveAccountPair)
                        .where(
                            tuple_(
                                PvpveAccountPair.account_a,
                                PvpveAccountPair.account_b,
                            ).in_(pairs)
                        )
                        .order_by(PvpveAccountPair.account_a, PvpveAccountPair.account_b)
                        .with_for_update()
                    )
                ).all()
            )
            for row in pair_rows:
                row.last_match_at = now

    async def _finish_one_group_proposal(
        self, session, queue, now, *, victory: bool
    ) -> None:
        if queue.proposal_id is None:
            return
        proposal = await session.scalar(
            select(GroupActivityProposal)
            .where(GroupActivityProposal.id == queue.proposal_id)
            .with_for_update()
        )
        if proposal is not None and proposal.status == "started":
            proposal.status = "completed" if victory else "failed"
            proposal.finished_at = now
            proposal.revision += 1
        await self._release_proposal_reservations(session, queue.proposal_id)

    async def _finish_group_proposals(
        self, session, collision, now, *, victory: bool
    ) -> None:
        for queue_id in (collision.queue_a_id, collision.queue_b_id):
            queue = await session.get(PvpveQueue, queue_id)
            if queue is not None and queue.proposal_id is not None:
                await self._finish_one_group_proposal(
                    session, queue, now, victory=victory
                )

    async def _release_proposal_reservations(self, session, proposal_id: UUID) -> None:
        rows = list(
            (
                await session.scalars(
                    select(GroupActivityParticipant)
                    .where(GroupActivityParticipant.proposal_id == proposal_id)
                    .with_for_update()
                )
            ).all()
        )
        for row in rows:
            row.reservation_state = "released"

    async def _lock_queue_roster(self, session, queue_id):
        members = list(
            (
                await session.scalars(
                    select(PvpveQueueMember)
                    .where(PvpveQueueMember.queue_id == queue_id)
                    .order_by(PvpveQueueMember.character_id)
                    .with_for_update()
                )
            ).all()
        )
        characters = await self._lock_characters(
            session, [row.character_id for row in members]
        )
        activities = list(
            (
                await session.scalars(
                    select(GameActivity)
                    .where(GameActivity.id.in_([row.game_activity_id for row in members]))
                    .order_by(GameActivity.id)
                    .with_for_update()
                )
            ).all()
        )
        return members, characters, activities

    async def _lock_characters(self, session, character_ids):
        if not character_ids:
            return []
        return list(
            (
                await session.scalars(
                    select(Character)
                    .where(Character.id.in_(character_ids))
                    .order_by(Character.id)
                    .with_for_update()
                )
            ).all()
        )

    async def _match_lock(self, session, local_id: str, roster_size: int) -> None:
        key = _lock_key(self.server_id, local_id, roster_size)
        await session.execute(select(func.pg_advisory_xact_lock(key)))

    async def _character(self, session, actor: int):
        return await session.scalar(
            select(Character).where(
                Character.telegram_id == actor,
                Character.server_id == self.server_id,
            )
        )

    def _queue_view(self, character, activity, queue, now) -> RoadView:
        """A barra da busca enche sozinha, um bloco por vez."""
        length = (queue.expires_at - queue.created_at) / SEARCH_STEPS
        step = min(SEARCH_STEPS, max(0, int((now - queue.created_at) / length)))
        return RoadView(
            "pvpve_search",
            character.id,
            _location_label(queue.local_id),
            activity_id=activity.id,
            state_version=activity.state_version,
            vigor=character.vigor,
            max_vigor=character.max_vigor,
            name=character.name,
            hp=character.hp,
            max_hp=character.max_hp,
            pvpve_step=step,
            pvpve_queue_id=queue.id,
        )
