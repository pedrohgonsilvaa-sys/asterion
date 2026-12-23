"""Contratos Regionais: caça diária de uma criatura da região (aprovado em 2026-12-23).

Regras de jogo: só Solo; conta cada criatura pedida derrotada no Desbravar da região;
recompensa só XP e Coroas, paga na conclusão; no máximo
DAILY_ACCEPT_LIMIT aceites por dia de jogo (corte 06h, America/Sao_Paulo).
Todo número vem de `domain/contracts_config.py`.
O estado persistido é a única autoridade: cada ação revalida personagem, dono,
estado, versão, elegibilidade e validade antes de mudar qualquer coisa (§27).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from random import Random
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.flagelo_contributions import record_contribution
from asterion.application.item_escrow import require_trading_character
from asterion.application.progression import consolidate_character_level
from asterion.domain import contracts_config as cfg
from asterion.domain import flagelos
from asterion.domain.chronicle_content import REGIONS_BY_NAME
from asterion.domain.contracts_catalog import BY_ID, ContractDefinition, definitions_for
from asterion.domain.road import HUNT_PROFILES, eligible_creature_weights
from asterion.infrastructure.db.models import (
    Character,
    ContractInstance,
    RewardComponent,
    RewardEvent,
    WorldState,
)

AVAILABLE = "DISPONIVEL"
ACCEPTED = "ACEITO"
IN_PROGRESS = "EM_ANDAMENTO"
COMPLETED = "CONCLUIDO"
CLAIMED = "RESGATADO"
EXPIRED = "EXPIRADO"
ABANDONED = "ABANDONADO"

LIVE_STATES = (AVAILABLE, ACCEPTED, IN_PROGRESS)
ACTIVE_STATES = (ACCEPTED, IN_PROGRESS)
# Aceitos no dia: contam para o limite diário, inclusive os já pagos.
TAKEN_STATES = (ACCEPTED, IN_PROGRESS, COMPLETED, CLAIMED)

# §8: únicas transições permitidas. A recompensa é paga na conclusão (COMPLETED -> CLAIMED).
TRANSITIONS = {
    AVAILABLE: {ACCEPTED, EXPIRED},
    ACCEPTED: {IN_PROGRESS, COMPLETED, EXPIRED, ABANDONED},
    IN_PROGRESS: {COMPLETED, EXPIRED, ABANDONED},
    COMPLETED: {CLAIMED},
    CLAIMED: set(),
    EXPIRED: set(),
    ABANDONED: set(),
}

_REGION_BY_NAME = {name: code for code, name in cfg.REGION_NAMES.items()}
_REGION_BY_LOCAL = {
    local: _REGION_BY_NAME[region.name]
    for region in REGIONS_BY_NAME.values()
    for local in region.locals
    if region.name in _REGION_BY_NAME
}
_PROFILES_BY_REGION = {
    code: tuple(
        profile for local, profile in HUNT_PROFILES.items() if _REGION_BY_LOCAL.get(local) == code
    )
    for code in cfg.REGION_CODES
}

_state = {"enabled": False}


def set_enabled(value: bool) -> None:
    _state["enabled"] = bool(value)


def is_enabled() -> bool:
    return _state["enabled"]


class ContractError(ValueError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class ContractView:
    instance_id: UUID
    version: int
    definition: ContractDefinition
    state: str
    progress: int
    target: int
    expires_at: datetime
    xp: int
    crowns: int
    eligible: bool
    requirement: str


@dataclass(frozen=True, slots=True)
class BoardView:
    region: str
    region_name: str
    eligible: bool
    reason: str | None
    offers: tuple[ContractView, ...]
    accepted_today: int
    daily_limit: int


def _utcnow(now: datetime | None) -> datetime:
    return now or datetime.now(UTC)


def transition(instance: ContractInstance, state: str, now: datetime) -> None:
    if state not in TRANSITIONS[instance.state]:
        raise ContractError("state_changed")
    instance.state = state
    instance.version += 1
    instance.last_validated_at = now


def expire_if_due(instance: ContractInstance, now: datetime) -> bool:
    """§12/§32: normaliza um contrato vivo vencido para EXPIRADO (nunca após a conclusão)."""
    if instance.state in LIVE_STATES and instance.expires_at <= now:
        transition(instance, EXPIRED, now)
        return True
    return False


def count_defeated(fighters: Mapping[str, object]) -> int:
    """Criaturas derrotadas numa luta: todo lutador que não é o jogador e está com HP zerado."""
    return sum(
        1
        for key, fighter in fighters.items()
        if key != "player" and fighter.hp <= 0  # type: ignore[attr-defined]
    )


def reachable_definitions(region: str, level: int) -> tuple[ContractDefinition, ...]:
    """Contratos cuja criatura o Desbravar da região já sorteia neste nível."""
    reachable = {
        creature_id
        for profile in _PROFILES_BY_REGION[region]
        for creature_id, _ in eligible_creature_weights(profile, level)
    }
    return tuple(item for item in definitions_for(region) if item.creature_id in reachable)


def hunting_grounds(definition: ContractDefinition) -> tuple[str, ...]:
    """Locais da região onde a criatura do contrato aparece."""
    return tuple(
        profile.label
        for profile in _PROFILES_BY_REGION[definition.region]
        if any(key == definition.creature_id for key, _ in profile.creature_weights)
    )


def _reward(row: ContractInstance) -> cfg.Reward:
    """Recompensa fixada no nível do aceite: o que a tela mostrou é o que se paga."""
    level = (row.eligibility_snapshot or {}).get("level") or cfg.LEVEL_BAND[row.region_id][0]
    return cfg.contract_reward(row.region_id, int(level))


async def _eligibility(session: AsyncSession, character: Character, region: str) -> str | None:
    """None quando elegível; senão, a dimensão que falhou (só nível da região)."""
    minimum, _ = cfg.LEVEL_BAND[region]
    if character.level < minimum:
        return "level_low"
    return None


def _apply_progress(instance: ContractInstance, amount: int, now: datetime) -> None:
    if instance.state == ACCEPTED:
        transition(instance, IN_PROGRESS, now)
        instance.started_at = now
    instance.progress = min(instance.target, instance.progress + amount)
    if instance.progress >= instance.target:
        transition(instance, COMPLETED, now)
        instance.completed_at = now
    else:
        instance.version += 1


async def _pay(session: AsyncSession, character: Character, row: ContractInstance, now: datetime):
    """§35: pagamento único, na conclusão. Só XP e Coroas (sem Material na caça diária)."""
    reward = _reward(row)
    source_id = f"contract:{row.contract_instance_id.hex}"
    event = RewardEvent(character_id=character.id, source_id=source_id)
    session.add(event)
    await session.flush()
    character.xp += reward.xp
    character.crowns += reward.crowns
    session.add_all(
        [
            RewardComponent(reward_event_id=event.id, kind="xp", quantity=reward.xp),
            RewardComponent(reward_event_id=event.id, kind="crowns", quantity=reward.crowns),
        ]
    )
    await consolidate_character_level(session, character)
    transition(row, CLAIMED, now)
    row.claimed = True
    row.claimed_at = now
    # O Despertar dos Flagelos §4.2: Contrato Regional concluído +2 na Região dele.
    target = flagelos.REGIONS_BY_CONTRACT.get(row.region_id)
    if target is not None:
        await record_contribution(
            session, character, "contract", source_id, region_id=target.region_id
        )


async def _active(session: AsyncSession, character: Character, region: str):
    statement = (
        select(ContractInstance)
        .where(
            ContractInstance.character_id == character.id,
            ContractInstance.state.in_(ACTIVE_STATES),
            ContractInstance.contract_type == "CACA",
            ContractInstance.region_id == region,
            ContractInstance.contract_definition_id.in_(BY_ID),
        )
        .order_by(ContractInstance.accepted_at, ContractInstance.contract_instance_id)
        .with_for_update()
    )
    return list((await session.scalars(statement)).all())


async def tracked_creatures(
    session: AsyncSession,
    character: Character,
    local_id: str,
    now: datetime | None = None,
) -> tuple[str, ...]:
    """Rastro: criaturas dos contratos ativos na região do Local (vazio se não houver)."""
    region = _REGION_BY_LOCAL.get(local_id)
    if not is_enabled() or region is None:
        return ()
    now = _utcnow(now)
    return tuple(
        BY_ID[row.contract_definition_id].creature_id
        for row in await _active(session, character, region)
        if row.expires_at > now
    )


async def record_hunt_victory(
    session: AsyncSession,
    character: Character,
    *,
    local_id: str,
    creature_id: str,
    action_started_at: datetime,
    kills: int,
    now: datetime | None = None,
) -> tuple[str, ...]:
    """Gancho de vitória solo do Desbravar: conta a criatura pedida pelo contrato.

    Devolve as linhas de recibo (vazio se nada avançou). §30/§31: quem começou
    a ação antes da validade pode concluí-la depois; quem começou depois não conta.
    """
    if not is_enabled() or kills <= 0:
        return ()
    now = _utcnow(now)
    region = _REGION_BY_LOCAL.get(local_id)
    if region is None:
        return ()
    lines: list[str] = []
    for instance in await _active(session, character, region):
        definition = BY_ID[instance.contract_definition_id]
        if definition.creature_id != creature_id:
            continue
        if action_started_at >= instance.expires_at:
            expire_if_due(instance, now)
            continue
        if await _eligibility(session, character, instance.region_id) is not None:
            continue  # §33: o estado persistido fica; a trava de nível não é contornada
        _apply_progress(instance, kills, now)
        if instance.state == COMPLETED:
            await _pay(session, character, instance, now)
            reward = _reward(instance)
            lines.append(
                f"📜 Contrato concluído · {definition.name} · "
                f"+{reward.xp} XP · +{reward.crowns} Coroas"
            )
        else:
            lines.append(
                f"📜 Contrato · {definition.creature_name} {instance.progress}/{instance.target}"
            )
    return tuple(lines)


class ContractService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str, road):
        if not server_id or len(server_id) > 64:
            raise ValueError("server_id must contain 1..64 characters")
        self.sessions = sessions
        self.server_id = server_id
        self.road = road

    # ------------------------------------------------------------------ helpers

    def _guard(self) -> None:
        if not is_enabled():
            raise ContractError("disabled")

    async def _character(self, session, actor: int, *, lock: bool = False) -> Character:
        self._guard()
        return await require_trading_character(
            session, actor, self.server_id, error=ContractError, lock=lock
        )

    async def _sweep(self, session, character: Character, now: datetime) -> None:
        rows = await session.scalars(
            select(ContractInstance)
            .where(
                ContractInstance.character_id == character.id,
                ContractInstance.state.in_(LIVE_STATES),
                ContractInstance.expires_at <= now,
            )
            .with_for_update()
        )
        for row in rows:
            expire_if_due(row, now)

    async def _lock_instance(self, session, character: Character, instance_id: UUID, now):
        row = await session.scalar(
            select(ContractInstance)
            .where(
                ContractInstance.contract_instance_id == instance_id,
                ContractInstance.character_id == character.id,
            )
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        if row is None or row.contract_definition_id not in BY_ID:
            raise ContractError("not_found")
        expire_if_due(row, now)
        return row

    async def _view(self, session, character: Character, row: ContractInstance) -> ContractView:
        definition = BY_ID[row.contract_definition_id]
        # No quadro, vale o nível de agora; depois do aceite, o nível em que foi aceito.
        reward = (
            cfg.contract_reward(row.region_id, character.level)
            if row.state == AVAILABLE
            else _reward(row)
        )
        reason = await _eligibility(session, character, row.region_id)
        minimum, _ = cfg.LEVEL_BAND[row.region_id]
        return ContractView(
            instance_id=row.contract_instance_id,
            version=row.version,
            definition=definition,
            state=row.state,
            progress=row.progress,
            target=row.target,
            expires_at=row.expires_at,
            xp=reward.xp,
            crowns=reward.crowns,
            eligible=reason is None,
            requirement=f"Nível {minimum}+",
        )

    async def _current_region(self, session, character: Character) -> str:
        world = await session.get(WorldState, character.id)
        region = _REGION_BY_NAME.get(world.region) if world is not None else None
        if region is None:
            raise ContractError("no_region")
        return region

    async def _ensure_board(self, session, character: Character, region: str, now) -> None:
        """Sorteia o quadro da região para o dia de jogo atual (uma vez por dia)."""
        start, end = cfg.day_bounds(now)
        day = start.astimezone(cfg.DAY_ZONE).date().isoformat()
        refresh_id = f"{day}:{region}"
        if await session.scalar(
            select(ContractInstance.contract_instance_id)
            .where(
                ContractInstance.character_id == character.id,
                ContractInstance.source_refresh_id == refresh_id,
                ContractInstance.contract_definition_id.in_(BY_ID),
            )
            .limit(1)
        ):
            return
        pool = reachable_definitions(region, character.level)
        picked = Random(f"{character.id}:{refresh_id}").sample(
            pool, min(len(pool), cfg.BOARD_OFFERS)
        )
        rows = [
            {
                "contract_instance_id": uuid4(),
                "character_id": character.id,
                "contract_definition_id": item.definition_id,
                "region_id": region,
                "contract_type": item.contract_type,
                "state": AVAILABLE,
                "expires_at": end,
                "progress": 0,
                "target": item.target,
                "version": 0,
                "claimed": False,
                "reward_profile": item.reward_profile,
                "source_refresh_id": refresh_id,
                "eligibility_snapshot": {
                    "level_min": cfg.LEVEL_BAND[region][0],
                    "level": character.level,
                },
                "last_validated_at": now,
            }
            for item in picked
        ]
        await session.execute(
            pg_insert(ContractInstance)
            .values(rows)
            .on_conflict_do_nothing(constraint="uq_contract_instance_offer")
        )

    async def _accepted_today(self, session, character: Character, now: datetime) -> int:
        start, _ = cfg.day_bounds(now)
        count = await session.scalar(
            select(func.count(ContractInstance.contract_instance_id)).where(
                ContractInstance.character_id == character.id,
                ContractInstance.state.in_(TAKEN_STATES),
                ContractInstance.accepted_at >= start,
            )
        )
        return int(count or 0)

    # ------------------------------------------------------------------- reads

    async def board(self, actor: int, *, now: datetime | None = None) -> BoardView:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            region = await self._current_region(session, character)
            await self._sweep(session, character, now)
            reason = await _eligibility(session, character, region)
            accepted = await self._accepted_today(session, character, now)
            offers: tuple[ContractView, ...] = ()
            if reason is None:
                await self._ensure_board(session, character, region, now)
                await session.flush()
                rows = (
                    await session.scalars(
                        select(ContractInstance)
                        .where(
                            ContractInstance.character_id == character.id,
                            ContractInstance.region_id == region,
                            ContractInstance.state == AVAILABLE,
                            ContractInstance.contract_definition_id.in_(BY_ID),
                            ContractInstance.expires_at > now,
                        )
                        .order_by(ContractInstance.contract_definition_id)
                    )
                ).all()
                offers = tuple([await self._view(session, character, row) for row in rows])
            return BoardView(
                region,
                cfg.REGION_NAMES[region],
                reason is None,
                reason,
                offers,
                accepted,
                cfg.DAILY_ACCEPT_LIMIT,
            )

    async def mine(self, actor: int, *, now: datetime | None = None) -> tuple[ContractView, ...]:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            await self._sweep(session, character, now)
            start, _ = cfg.day_bounds(now)
            rows = (
                await session.scalars(
                    select(ContractInstance)
                    .where(
                        ContractInstance.character_id == character.id,
                        ContractInstance.state.in_(TAKEN_STATES),
                        ContractInstance.contract_definition_id.in_(BY_ID),
                        ContractInstance.accepted_at >= start,
                    )
                    .order_by(ContractInstance.accepted_at, ContractInstance.contract_instance_id)
                )
            ).all()
            return tuple([await self._view(session, character, row) for row in rows])

    async def get(
        self, actor: int, instance_id: UUID, *, now: datetime | None = None
    ) -> ContractView:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            row = await self._lock_instance(session, character, instance_id, now)
            return await self._view(session, character, row)

    # --------------------------------------------------------------- mutations

    async def accept(
        self, actor: int, instance_id: UUID, version: int, *, now: datetime | None = None
    ) -> ContractView:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            row = await self._lock_instance(session, character, instance_id, now)
            self._check(row, AVAILABLE, version)
            if await _eligibility(session, character, row.region_id) is not None:
                raise ContractError("not_eligible")
            if await self._accepted_today(session, character, now) >= cfg.DAILY_ACCEPT_LIMIT:
                raise ContractError("limit")
            start, _ = cfg.day_bounds(now)
            duplicate = await session.scalar(
                select(ContractInstance.contract_instance_id).where(
                    ContractInstance.character_id == character.id,
                    ContractInstance.contract_definition_id == row.contract_definition_id,
                    ContractInstance.state.in_(TAKEN_STATES),
                    ContractInstance.accepted_at >= start,
                )
            )
            if duplicate is not None:
                raise ContractError("already_held")
            transition(row, ACCEPTED, now)
            row.accepted_at = now
            row.eligibility_snapshot = {
                **(row.eligibility_snapshot or {}),
                "level": character.level,
            }
            return await self._view(session, character, row)

    async def abandon(
        self, actor: int, instance_id: UUID, version: int, *, now: datetime | None = None
    ) -> ContractView:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            row = await self._lock_instance(session, character, instance_id, now)
            if row.state == EXPIRED:
                raise ContractError("expired")
            if row.state not in ACTIVE_STATES:
                raise ContractError("state_changed")
            if row.version != version:
                raise ContractError("stale")
            transition(row, ABANDONED, now)
            row.abandoned_at = now
            return await self._view(session, character, row)

    @staticmethod
    def _check(row: ContractInstance, state: str, version: int) -> None:
        if row.state == EXPIRED:
            raise ContractError("expired")
        if row.state != state:
            raise ContractError("state_changed")
        if row.version != version:
            raise ContractError("stale")

    async def run_maintenance(self, *, now: datetime | None = None, limit: int = 500) -> int:
        """Normaliza contratos vencidos de forma proativa; a validação preguiçosa manda."""
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            rows = (
                await session.scalars(
                    select(ContractInstance)
                    .where(
                        ContractInstance.state.in_(LIVE_STATES),
                        ContractInstance.expires_at <= now,
                    )
                    .order_by(ContractInstance.expires_at)
                    .limit(limit)
                    .with_for_update(skip_locked=True)
                )
            ).all()
            for row in rows:
                expire_if_due(row, now)
            return len(rows)
