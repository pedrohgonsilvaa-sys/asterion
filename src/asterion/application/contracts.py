"""Contratos Regionais: Caça diária (2026-12-23) e os tipos novos (2026-12-27).

Regras de jogo: só Solo; conta o que foi feito no Desbravar da região;
recompensa só XP e Coroas, paga quando o jogador toca em Concluir; no máximo
DAILY_ACCEPT_LIMIT aceites por dia de jogo (corte 06h, America/Sao_Paulo).
Todo número vem de `domain/contracts_config.py`.
O estado persistido é a única autoridade: cada ação revalida personagem, dono,
estado, versão, elegibilidade e validade antes de mudar qualquer coisa (§27).
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from random import Random
from uuid import UUID, uuid4

from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application import scene_fights
from asterion.application.first_steps import CONTRACT, complete_first_step
from asterion.application.flagelo_contributions import record_contribution
from asterion.application.item_escrow import require_trading_character
from asterion.application.progression import consolidate_character_level
from asterion.application.vigor import (
    reconcile_character_vigor,
    spend_action_vigor,
    vigor_short,
)
from asterion.domain import contracts_config as cfg
from asterion.domain import flagelos
from asterion.domain.chronicle_content import REGIONS_BY_NAME
from asterion.domain.contracts_catalog import (
    BY_ID,
    ContractDefinition,
    definitions_for,
    new_definitions_for,
)
from asterion.domain.road import HUNT_PROFILES, creature_for, eligible_creature_weights
from asterion.domain.vigor import vigor_scaled, vigor_xp
from asterion.infrastructure.db.models import (
    Character,
    ContractInstance,
    GameActivity,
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

# §8: únicas transições permitidas. A recompensa é paga no botão Concluir (COMPLETED -> CLAIMED).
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

_state = {"enabled": False, "types": False}


def set_enabled(value: bool) -> None:
    _state["enabled"] = bool(value)


def is_enabled() -> bool:
    return _state["enabled"]


def set_types_enabled(value: bool) -> None:
    """Chave ASTERION_CONTRACT_TYPES_ENABLED: desligada, só a Caça é oferecida e progride."""
    _state["types"] = bool(value)


def types_enabled() -> bool:
    return _state["types"]


def _type_on(contract_type: str) -> bool:
    return contract_type == cfg.CACA or types_enabled()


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
    counts: tuple[tuple[str, int, int], ...] = ()  # Caça mista: (espécie, feitas, cota)
    node: str = ""  # Narrativo: "" (procurando), "scene" ou "answer"
    choice: int | None = None


@dataclass(frozen=True, slots=True)
class ContractSighting:
    """O que o Desbravar achou de um contrato: cena, resposta pendente ou achado."""

    kind: str  # "scene", "answer" ou "find"
    view: ContractView
    order: tuple[int, ...] = ()  # ordem embaralhada das escolhas


@dataclass(frozen=True, slots=True)
class BoardView:
    region: str
    region_name: str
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


def count_defeated(
    fighters: Mapping[str, object], players: Collection[str] = ("player",)
) -> int:
    """Criaturas derrotadas numa luta: todo lutador que não é jogador e está com HP zerado."""
    return sum(
        1
        for key, fighter in fighters.items()
        if key not in players and fighter.hp <= 0  # type: ignore[attr-defined]
    )


def reachable_definitions(region: str, level: int) -> tuple[ContractDefinition, ...]:
    """Contratos que o Quadro pode oferecer: toda criatura pedida sai neste nível."""
    reachable = {
        creature_id
        for profile in _PROFILES_BY_REGION[region]
        for creature_id, _ in eligible_creature_weights(profile, level)
    }
    pool = definitions_for(region)
    if types_enabled():
        pool += new_definitions_for(region)
    return tuple(item for item in pool if reachable.issuperset(item.required_creatures))


def draw_board(
    pool: tuple[ContractDefinition, ...], previous: Collection[str], seed: str
) -> tuple[ContractDefinition, ...]:
    """Sorteio do dia: fora os do Quadro anterior; só repete se faltar opção.

    Com pelo menos uma opção nova o conjunto já é diferente do anterior; sem nenhuma,
    o anterior contém todas as opções e não há outra combinação.
    """
    rng = Random(seed)
    fresh = [item for item in pool if item.definition_id not in previous]
    picked = rng.sample(fresh, min(len(fresh), cfg.BOARD_OFFERS))
    repeated = [item for item in pool if item.definition_id in previous]
    picked += rng.sample(repeated, min(len(repeated), cfg.BOARD_OFFERS - len(picked)))
    return tuple(picked)


def hunting_grounds(definition: ContractDefinition) -> tuple[str, ...]:
    """Locais da região onde a criatura do contrato aparece."""
    return tuple(
        profile.label
        for profile in _PROFILES_BY_REGION[definition.region]
        if any(key == definition.creature_id for key, _ in profile.creature_weights)
    )


def _reward(row: ContractInstance) -> cfg.Reward:
    """Recompensa fixada no aceite: o que a tela mostrou é o que se paga."""
    snapshot = row.eligibility_snapshot or {}
    if "xp" in snapshot:
        return cfg.Reward(int(snapshot["xp"]), int(snapshot["crowns"]))
    # Aceitos antes da gravação do valor: recalcula pelo nível do aceite.
    level = snapshot.get("level") or cfg.LEVEL_BAND[row.region_id][0]
    return cfg.contract_reward(row.region_id, int(level), row.contract_type)


def _note(row: ContractInstance, **values: object) -> None:
    # Dicionário inteiro novo: é assim que o banco percebe a mudança no JSON.
    row.eligibility_snapshot = {**(row.eligibility_snapshot or {}), **values}


def _data(row: ContractInstance, key: str, default):
    return (row.eligibility_snapshot or {}).get(key, default)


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


def _progress_line(row: ContractInstance, label: str, done: int, target: int) -> str:
    if row.state == COMPLETED:
        return "📜 Contrato Concluído"
    return f"📜 {done}/{target} {label}"


def _make_view(row: ContractInstance, reward: cfg.Reward) -> ContractView:
    definition = BY_ID[row.contract_definition_id]
    counts = _data(row, "counts", {})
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
        counts=tuple(
            (creature_for(key).name, int(counts.get(key, 0)), cfg.PAIR_TARGET_EACH)
            for key in definition.creatures
        ),
        node=_data(row, "node", ""),
        choice=_data(row, "choice", None),
    )


async def _pay(session: AsyncSession, character: Character, row: ContractInstance, now: datetime):
    """§35: pagamento único, no botão Concluir. Só XP e Coroas (sem Material na caça diária)."""
    reward = _reward(row)
    source_id = f"contract:{row.contract_instance_id.hex}"
    event = RewardEvent(character_id=character.id, source_id=source_id)
    session.add(event)
    await session.flush()
    await reconcile_character_vigor(session, character)
    short = vigor_short(character)
    paid_xp, paid_crowns = vigor_xp(reward.xp, short), vigor_scaled(reward.crowns, short)
    character.xp += paid_xp
    character.crowns += paid_crowns
    session.add_all(
        [
            RewardComponent(reward_event_id=event.id, kind="xp", quantity=paid_xp),
            RewardComponent(reward_event_id=event.id, kind="crowns", quantity=paid_crowns),
        ]
    )
    await consolidate_character_level(session, character)
    transition(row, CLAIMED, now)
    row.claimed = True
    row.claimed_at = now
    await complete_first_step(session, character, CONTRACT)
    # O Despertar dos Flagelos §4.2: Contrato Regional concluído +2 na Região dele.
    target = flagelos.REGIONS_BY_CONTRACT.get(row.region_id)
    if target is not None:
        await record_contribution(
            session, character, "contract", source_id, region_id=target.region_id
        )
    return paid_xp, paid_crowns


async def _active(session: AsyncSession, character: Character, region: str):
    statement = (
        select(ContractInstance)
        .where(
            ContractInstance.character_id == character.id,
            ContractInstance.state.in_(ACTIVE_STATES),
            ContractInstance.region_id == region,
            ContractInstance.contract_definition_id.in_(BY_ID),
        )
        .order_by(ContractInstance.accepted_at, ContractInstance.contract_instance_id)
        .with_for_update()
    )
    rows = (await session.scalars(statement)).all()
    return [row for row in rows if _type_on(row.contract_type)]


async def _live(session, character: Character, local_id: str, now: datetime):
    """Contratos ativos e dentro da validade na região do Local."""
    region = _REGION_BY_LOCAL.get(local_id)
    if not is_enabled() or region is None:
        return []
    return [row for row in await _active(session, character, region) if row.expires_at > now]


def _targets(rows) -> tuple[str, ...]:
    """Criaturas do Rastro sem a Elite; na Caça mista, só as espécies que ainda faltam."""
    found: list[str] = []
    for row in rows:
        definition = BY_ID[row.contract_definition_id]
        if row.contract_type == cfg.CACA:
            found.append(definition.creature_id)
        elif row.contract_type == cfg.PAIR:
            counts = _data(row, "counts", {})
            found.extend(
                key for key in definition.creatures if counts.get(key, 0) < cfg.PAIR_TARGET_EACH
            )
    return tuple(dict.fromkeys(found))


async def tracked_creatures(
    session: AsyncSession,
    character: Character,
    local_id: str,
    now: datetime | None = None,
) -> tuple[str, ...]:
    """Rastro comum: criaturas de Caça na região do Local (nunca Elite)."""
    return _targets(await _live(session, character, local_id, _utcnow(now)))


def _roll(seed: str, tag: str) -> int:
    return Random(f"{seed}:{tag}").randrange(100)


async def rastro_targets(
    session: AsyncSession,
    character: Character,
    local_id: str,
    seed: str,
    *,
    scene_fight: bool,
    now: datetime | None = None,
) -> tuple[str, ...]:
    """Sorteio completo do Rastro de uma luta: primeiro a Elite, depois o comum.

    Vazio quer dizer sorteio normal de criatura. Em luta de cena a Elite nunca vem.
    """
    rows = await _live(session, character, local_id, _utcnow(now))
    if not scene_fight:
        for row in rows:
            if row.contract_type != cfg.ELITE:
                continue
            guaranteed = _data(row, "explored", 0) > cfg.ELITE_GUARANTEE_AFTER
            if guaranteed or _roll(seed, "contract-elite") < cfg.ELITE_TRACK_PERCENT:
                return (BY_ID[row.contract_definition_id].creature_id,)
    if _roll(seed, "contract-track") >= cfg.TRACK_PERCENT:
        return ()
    return _targets(rows)


def _sighting(kind: str, character: Character, row: ContractInstance) -> ContractSighting:
    definition = BY_ID[row.contract_definition_id]
    order = list(range(len(definition.answers)))
    Random(f"{character.id}:{definition.definition_id}").shuffle(order)
    return ContractSighting(kind, _make_view(row, _reward(row)), tuple(order))


async def reopen_scene(
    session: AsyncSession,
    character: Character,
    local_id: str,
    now: datetime | None = None,
) -> ContractSighting | None:
    """Passo 3 do Desbravar: cena narrativa já aberta, sem sortear e sem gastar Vigor."""
    for row in await _live(session, character, local_id, _utcnow(now)):
        node = _data(row, "node", "")
        if row.contract_type == cfg.STORY and node:
            return _sighting(node, character, row)
    return None


async def search_desbravar(
    session: AsyncSession,
    character: Character,
    local_id: str,
    seed: str,
    now: datetime | None = None,
) -> ContractSighting | None:
    """Passos 5 e 6 do Desbravar solo: cena narrativa e depois achado de Busca.

    Se achar, o Desbravar acaba aqui (quem chama cobra o Vigor). Se devolver ``None``,
    o Desbravar segue para o normal e conta para a garantia da Elite.
    """
    now = _utcnow(now)
    rows = await _live(session, character, local_id, now)
    searches = (
        (cfg.STORY, "scene", cfg.STORY_PERCENT, cfg.STORY_GUARANTEE),
        (cfg.SEARCH, "find", cfg.SEARCH_PERCENT, cfg.SEARCH_GUARANTEE),
    )
    for contract_type, kind, percent, guarantee in searches:
        # Um só procura por vez: o aceito há mais tempo.
        row = next(
            (
                item
                for item in rows
                if item.contract_type == contract_type and not _data(item, "node", "")
            ),
            None,
        )
        if row is None:
            continue
        tries = _data(row, "misses", 0) + 1
        if tries < guarantee and _roll(seed, f"contract-{kind}") >= percent:
            _note(row, misses=tries)
            continue
        if kind == "find":
            _apply_progress(row, 1, now)
        else:
            _note(row, node="scene")
            if row.state == ACCEPTED:
                transition(row, IN_PROGRESS, now)
                row.started_at = now
            else:
                row.version += 1
        return _sighting(kind, character, row)
    for row in rows:
        if row.contract_type == cfg.ELITE:
            _note(row, explored=_data(row, "explored", 0) + 1)
    return None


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
    """Gancho de vitória solo do Desbravar: avança os contratos de caça atendidos.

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
    for row in await _active(session, character, region):
        definition = BY_ID[row.contract_definition_id]
        counts = dict(_data(row, "counts", {}))
        if row.contract_type in (cfg.CACA, cfg.ELITE):
            if definition.creature_id != creature_id:
                continue
        elif row.contract_type == cfg.PAIR:
            if creature_id not in definition.creatures:
                continue
            if counts.get(creature_id, 0) >= cfg.PAIR_TARGET_EACH:
                continue
        elif row.contract_type != cfg.FREE:
            continue
        if action_started_at >= row.expires_at:
            expire_if_due(row, now)
            continue
        if row.contract_type == cfg.PAIR:
            done = min(cfg.PAIR_TARGET_EACH, counts.get(creature_id, 0) + kills)
            amount = done - counts.get(creature_id, 0)
            _note(row, counts={**counts, creature_id: done})
            _apply_progress(row, amount, now)
            label = creature_for(creature_id).name
            lines.append(_progress_line(row, label, done, cfg.PAIR_TARGET_EACH))
        else:
            _apply_progress(row, kills, now)
            lines.append(_progress_line(row, definition.creature_name, row.progress, row.target))
    return tuple(lines)


async def record_scene_victory(
    session: AsyncSession,
    character: Character,
    instance_id: UUID,
    *,
    action_started_at: datetime,
    now: datetime | None = None,
) -> tuple[str, ...]:
    """Vitória na luta de uma cena narrativa: conclui aquele contrato, uma única vez."""
    now = _utcnow(now)
    row = await session.scalar(
        select(ContractInstance)
        .where(
            ContractInstance.contract_instance_id == instance_id,
            ContractInstance.character_id == character.id,
        )
        .with_for_update()
    )
    if (
        not is_enabled()
        or not types_enabled()
        or row is None
        or row.contract_type != cfg.STORY
        or row.state not in ACTIVE_STATES
        or _data(row, "node", "") != "answer"
    ):
        return ()
    if action_started_at >= row.expires_at:
        expire_if_due(row, now)
        return ()
    _apply_progress(row, 1, now)
    return ("📜 Contrato Concluído",)


async def _scene_pending(session, character_id, fight) -> bool:
    row = await session.get(ContractInstance, UUID(fight.ref))
    return (
        is_enabled()
        and types_enabled()
        and row is not None
        and row.character_id == character_id
        and row.state in ACTIVE_STATES
        and row.expires_at > datetime.now(UTC)
        and _data(row, "node", "") == "answer"
    )


async def _scene_won(session, character, fight, started_at) -> tuple[str, ...]:
    return await record_scene_victory(
        session, character, UUID(fight.ref), action_started_at=started_at
    )


scene_fights.register("contract", pending=_scene_pending, won=_scene_won)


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
        # No quadro, vale o nível de agora; depois do aceite, o valor fixado no aceite.
        reward = (
            cfg.contract_reward(row.region_id, character.level, row.contract_type)
            if row.state == AVAILABLE
            else _reward(row)
        )
        return _make_view(row, reward)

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
        last = await session.scalar(
            select(func.max(ContractInstance.source_refresh_id)).where(
                ContractInstance.character_id == character.id,
                ContractInstance.region_id == region,
                ContractInstance.source_refresh_id < refresh_id,
                ContractInstance.contract_definition_id.in_(BY_ID),
            )
        )
        previous: set[str] = set()
        if last is not None:
            previous = set(
                (
                    await session.scalars(
                        select(ContractInstance.contract_definition_id).where(
                            ContractInstance.character_id == character.id,
                            ContractInstance.source_refresh_id == last,
                        )
                    )
                ).all()
            )
        picked = draw_board(
            reachable_definitions(region, character.level),
            previous,
            f"{character.id}:{refresh_id}",
        )
        if not picked:
            return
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

    async def _accepted_today(
        self, session, character: Character, now: datetime, contract_type: str | None = None
    ) -> int:
        start, _ = cfg.day_bounds(now)
        query = select(func.count(ContractInstance.contract_instance_id)).where(
            ContractInstance.character_id == character.id,
            ContractInstance.state.in_(TAKEN_STATES),
            ContractInstance.accepted_at >= start,
        )
        if contract_type is not None:
            query = query.where(ContractInstance.contract_type == contract_type)
        return int(await session.scalar(query) or 0)

    # ------------------------------------------------------------------- reads

    async def board(self, actor: int, *, now: datetime | None = None) -> BoardView:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            region = await self._current_region(session, character)
            await self._sweep(session, character, now)
            accepted = await self._accepted_today(session, character, now)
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
            offers = tuple(
                [
                    await self._view(session, character, row)
                    for row in rows
                    if _type_on(row.contract_type)
                ]
            )
            return BoardView(
                region,
                cfg.REGION_NAMES[region],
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
                        # Concluído sem resgate não some na virada do dia.
                        or_(
                            ContractInstance.accepted_at >= start,
                            ContractInstance.state == COMPLETED,
                        ),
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

    # ---------------------------------------------------------------- desbravar

    async def reopen(self, actor: int, *, now: datetime | None = None):
        """Desbravar: cena ou resposta parada nesta Região, sem sortear nem gastar Vigor."""
        return await self._desbravar(actor, None, _utcnow(now))

    async def search(self, actor: int, *, now: datetime | None = None):
        """Desbravar: tenta a cena narrativa e o achado de Busca. Achou, gasta o Vigor."""
        return await self._desbravar(actor, uuid4().hex, _utcnow(now))

    async def _desbravar(
        self, actor: int, seed: str | None, now: datetime
    ) -> ContractSighting | None:
        if not is_enabled() or not types_enabled():
            return None
        from asterion.application.road import region_key_of  # road importa este módulo

        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            if await session.scalar(
                select(GameActivity.id).where(
                    GameActivity.character_id == character.id, GameActivity.status == "active"
                )
            ):
                return None
            world = await session.get(WorldState, character.id)
            if world is None or region_key_of(world.location) is None:
                return None
            region = _REGION_BY_NAME.get(world.region)
            if region is None:
                return None
            local_id = _PROFILES_BY_REGION[region][0].local_id
            if seed is None:
                return await reopen_scene(session, character, local_id, now)
            found = await search_desbravar(session, character, local_id, seed, now)
            if found is not None:
                await reconcile_character_vigor(session, character)
                spend_action_vigor(character)
            return found

    # --------------------------------------------------------------- mutations

    async def accept(
        self, actor: int, instance_id: UUID, version: int, *, now: datetime | None = None
    ) -> ContractView:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            row = await self._lock_instance(session, character, instance_id, now)
            self._check(row, AVAILABLE, version)
            if not _type_on(row.contract_type):
                raise ContractError("disabled")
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
            cap = cfg.DAILY_TYPE_LIMIT.get(row.contract_type)
            if cap is not None:
                # A linha do personagem está travada: dois cliques não passam juntos.
                taken = await self._accepted_today(session, character, now, row.contract_type)
                if taken >= cap:
                    raise ContractError(f"limit_{row.contract_type.lower()}")
            reward = cfg.contract_reward(row.region_id, character.level, row.contract_type)
            transition(row, ACCEPTED, now)
            row.accepted_at = now
            _note(row, level=character.level, xp=reward.xp, crowns=reward.crowns)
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

    async def claim(
        self, actor: int, instance_id: UUID, version: int, *, now: datetime | None = None
    ) -> ContractView:
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            row = await self._lock_instance(session, character, instance_id, now)
            self._check(row, COMPLETED, version)
            xp, crowns = await _pay(session, character, row, now)
            view = await self._view(session, character, row)
            return replace(view, xp=xp, crowns=crowns)

    async def _scene(self, session, actor: int, instance_id: UUID, version: int, now):
        character = await self._character(session, actor, lock=True)
        row = await self._lock_instance(session, character, instance_id, now)
        if row.state == EXPIRED:
            raise ContractError("expired")
        if row.state not in ACTIVE_STATES or row.contract_type != cfg.STORY:
            raise ContractError("state_changed")
        if row.version != version:
            raise ContractError("stale")
        if not _type_on(row.contract_type):
            raise ContractError("disabled")
        if await self._current_region(session, character) != row.region_id:
            raise ContractError(f"far_away:{row.region_id}")
        return character, row

    async def choose(
        self,
        actor: int,
        instance_id: UUID,
        version: int,
        option: int,
        *,
        now: datetime | None = None,
    ) -> ContractView:
        """Grava a escolha da cena uma única vez. Sem luta, o contrato conclui aqui."""
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character, row = await self._scene(session, actor, instance_id, version, now)
            answers = BY_ID[row.contract_definition_id].answers
            if _data(row, "node", "") != "scene":
                raise ContractError("state_changed")
            if not 0 <= option < len(answers):
                raise ContractError("stale")
            _note(row, node="answer", choice=option)
            if answers[option].fight:
                row.version += 1
            else:
                _apply_progress(row, 1, now)
            return await self._view(session, character, row)

    async def scene_fight(
        self, actor: int, instance_id: UUID, version: int, *, now: datetime | None = None
    ) -> ContractView:
        """Confere que a resposta escolhida ainda pede luta, antes de abrir o combate."""
        now = _utcnow(now)
        async with self.sessions.begin() as session:
            character, row = await self._scene(session, actor, instance_id, version, now)
            if _data(row, "node", "") != "answer":
                raise ContractError("state_changed")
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
