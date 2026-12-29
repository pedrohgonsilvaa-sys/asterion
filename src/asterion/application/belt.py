"""Cinto de frascos: montagem, reposição automática e gasto em luta.

Decisões do autor (2026-12-28, §1 da spec ``ASTERION_ITENS_CINTO_E_OFICIOS_v0.2.0``): a luta só
usa o que está no cinto; ele é reposto com a bolsa quando a luta termina e quando o personagem
descansa, nunca durante a luta. Na Masmorra, também entre uma luta e outra; no Flagelo e na
Ruptura, depois de uma derrota.

Cada linha de ``consumable_stacks`` guarda as três contas do mesmo frasco: ``quantity`` (bolsa),
``belt_quantity`` (no cinto) e ``belt_target`` (montagem). Quem nunca montou o cinto usa a montagem
automática: as Poções de Cura mais fortes que o nível permite.

O fim de luta é percebido num lugar só: quando uma ``GameActivity`` deixa de estar ativa, o cinto
do personagem é reposto antes do commit, já com os itens que a luta deu.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import event, select
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import Session

from asterion.application.combat_configuration_guard import find_combat_configuration_blocker
from asterion.application.foreground import has_foreground
from asterion.domain.combat import (
    CONSUMABLE_ACTION,
    Combat,
    CombatConsumableOption,
    combat_consumable_options,
)
from asterion.domain.consumables import (
    CONSUMABLE_CATALOG,
    GRAND_BELT_LIMIT,
    ConsumableFamily,
    definition,
    usable_at,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.gear_threat import raise_enemies
from asterion.domain.world_event_veu import EventState
from asterion.infrastructure.db.models import (
    Character,
    ConsumableStack,
    GameActivity,
    VeuEventOccurrence,
    VeuEventParticipant,
)

STACK_LIMIT = 99
_REFILL_KEY = "belt_refill"
_FIRST_KEY = "belt_first_fill"
_KEEP_KEY = "belt_keep"


class BeltError(RuntimeError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class BeltEntry:
    item_id: str
    name: str
    grade: int
    required_level: int
    on_belt: int
    target: int
    in_bag: int

    @property
    def missing(self) -> int:
        return max(0, self.target - self.on_belt)


@dataclass(frozen=True, slots=True)
class BeltView:
    slots: int
    level: int
    configured: bool
    locked: bool
    entries: tuple[BeltEntry, ...]

    @property
    def used(self) -> int:
        """Espaços ocupados pela montagem."""
        return sum(row.target for row in self.entries)

    @property
    def loaded(self) -> int:
        return sum(row.on_belt for row in self.entries)

    def entry(self, item_id: str) -> BeltEntry | None:
        return next((row for row in self.entries if row.item_id == item_id), None)


# ------------------------------------------------------------------ em luta


def on_belt(character_id: UUID):
    """Consulta das linhas com frasco no cinto, na ordem estável das telas de luta."""
    return (
        select(ConsumableStack)
        .where(ConsumableStack.character_id == character_id, ConsumableStack.belt_quantity > 0)
        .order_by(ConsumableStack.consumable_id)
    )


async def belt_stock(session: AsyncSession, character_id: UUID) -> tuple[tuple[str, int], ...]:
    """``((item, quantidade no cinto), ...)``: o que a tela de luta oferece."""
    rows = (await session.scalars(on_belt(character_id))).all()
    return tuple((row.consumable_id, row.belt_quantity) for row in rows)


async def raise_for_gear(
    session: AsyncSession,
    combat,
    content: str,
    members: Iterable[tuple[UUID, EquipmentConfigurationSnapshot]],
) -> None:
    """O Chefe cresce com o equipamento e o cinto do grupo (``domain/gear_threat``)."""
    loaded = [
        (equipment, dict(await belt_stock(session, character_id)))
        for character_id, equipment in members
    ]
    raise_enemies(combat, content, loaded)


async def spend_used(
    session: AsyncSession, character_id: UUID, actor_key: str, events
) -> None:
    """Turnos simultâneos: gasta do cinto os frascos que ``actor_key`` usou em ``events``."""
    for event_ in events:
        if event_.actor != actor_key or not event_.action.startswith(CONSUMABLE_ACTION):
            continue
        row = await session.scalar(
            on_belt(character_id)
            .where(
                ConsumableStack.consumable_id == event_.action.removeprefix(CONSUMABLE_ACTION)
            )
            .with_for_update()
        )
        if row is not None:
            row.belt_quantity -= 1


# Botões das lutas entre jogadores: este índice de ação abre a lista de frascos (``s``) e
# ``c0``, ``c1``... escolhem uma opção dela.
FLASK_ACTION = 90


async def flask_options(
    session: AsyncSession, character_id: UUID, preview: Combat, actor_key: str
) -> tuple[tuple[CombatConsumableOption, ...], tuple[tuple[str, int], ...]]:
    """Frascos do cinto que valem agora na luta entre jogadores, e quantos há de cada."""
    stock = await belt_stock(session, character_id)
    options = combat_consumable_options(
        preview, tuple(item for item, _ in stock), actor_key=actor_key
    )
    return options, stock


async def flask_choice(
    session: AsyncSession, character_id: UUID, preview: Combat, actor_key: str, target_code: str
) -> tuple[str, str | None, str | None] | None:
    """A escolha ``("consumable:<item>", alvo, efeito)`` do botão ``c<n>``, ou ``None``."""
    code = target_code.removeprefix("c")
    if code == target_code or not code.isdecimal():
        return None
    options, _ = await flask_options(session, character_id, preview, actor_key)
    if int(code) >= len(options):
        return None
    option = options[int(code)]
    return f"{CONSUMABLE_ACTION}{option.item_id}", option.target_id, option.effect_id


async def give_back(session: AsyncSession, character_id: UUID, item_id: str) -> None:
    """Frasco reservado e não usado (saída antes de a rodada fechar) volta para o cinto."""
    row = await session.scalar(
        select(ConsumableStack)
        .where(
            ConsumableStack.character_id == character_id,
            ConsumableStack.consumable_id == item_id,
        )
        .with_for_update()
    )
    if row is None:
        session.add(
            ConsumableStack(
                character_id=character_id, consumable_id=item_id, quantity=0, belt_quantity=1
            )
        )
    else:
        row.belt_quantity += 1


def emptied(row) -> bool:
    """A linha da bolsa pode ser apagada? Não, se o cinto ainda usa ou pede esse frasco."""
    return not (getattr(row, "belt_quantity", 0) or getattr(row, "belt_target", 0))


# ---------------------------------------------------------------- reposição


def _automatic_targets(rows, slots: int) -> dict[str, int]:
    """Montagem de quem nunca escolheu: Poções de Cura, da mais forte para a mais fraca."""
    left = max(0, slots - sum(row.belt_quantity for row in rows))
    targets = {row.consumable_id: row.belt_quantity for row in rows}
    healing = [
        (item.grade, row)
        for row in rows
        if (item := definition(row.consumable_id)) is not None
        and item.family is ConsumableFamily.HEALING
    ]
    for _, row in sorted(healing, key=lambda pair: -pair[0]):
        take = min(left, row.quantity)
        targets[row.consumable_id] += take
        left -= take
    return targets


def _fill(session: Session, character_ids: Iterable[UUID], *, first: bool = False) -> None:
    """Passa frascos da bolsa para o cinto. ``first``: só para quem ainda não tem montagem."""
    for character_id in sorted(set(character_ids), key=str):
        character = session.get(Character, character_id)
        if character is None or (first and character.belt_configured):
            continue
        rows = [
            row
            for row in session.scalars(
                select(ConsumableStack)
                .where(ConsumableStack.character_id == character_id)
                .order_by(ConsumableStack.consumable_id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
            if usable_at(row.consumable_id, character.level)
        ]
        if first and any(row.belt_quantity or row.belt_target for row in rows):
            continue  # sair e entrar de novo na mesma luta não repõe nada
        targets = (
            {row.consumable_id: row.belt_target for row in rows}
            if character.belt_configured
            else _automatic_targets(rows, character.belt_slots)
        )
        for row in rows:
            take = min(row.quantity, targets[row.consumable_id] - row.belt_quantity)
            if take > 0:
                row.quantity -= take
                row.belt_quantity += take
            if not character.belt_configured:
                row.belt_target = row.belt_quantity


async def refill_belts(session: AsyncSession, character_ids: Iterable[UUID]) -> None:
    """Repõe agora, com o que há na bolsa. Só chame fora de luta."""
    await session.flush()
    ids = tuple(character_ids)
    await session.run_sync(lambda sync: _fill(sync, ids))


async def ready_belt(session: AsyncSession, character_id: UUID) -> None:
    """Entrada na Ruptura, que não abre ``GameActivity``: primeira montagem automática."""
    await session.run_sync(lambda sync: _fill(sync, (character_id,), first=True))


def keep_belt(session: AsyncSession, character_id: UUID) -> None:
    """A atividade deste personagem vai trocar de linha no meio da luta: não repor."""
    session.info.setdefault(_KEEP_KEY, set()).add(character_id)


def _ended_now(row: GameActivity) -> bool:
    history = sa_inspect(row).attrs.status.history
    return "active" in (history.deleted or ()) and row.status != "active"


@event.listens_for(Session, "before_flush")
def _notice_fights(session: Session, _context, _instances) -> None:
    for row in session.dirty:
        if isinstance(row, GameActivity) and _ended_now(row):
            session.info.setdefault(_REFILL_KEY, set()).add(row.character_id)
    for row in session.new:
        if isinstance(row, GameActivity) and row.status == "active":
            session.info.setdefault(_FIRST_KEY, set()).add(row.character_id)


@event.listens_for(Session, "after_flush_postexec")
def _first_fill(session: Session, _context) -> None:
    """Quem nunca montou o cinto não entra na luta de mãos vazias."""
    starting = session.info.pop(_FIRST_KEY, None)
    if starting:
        _fill(session, starting, first=True)


@event.listens_for(Session, "before_commit")
def _refill_after_fights(session: Session) -> None:
    if session.in_nested_transaction():
        return  # um ponto de restauração não é o fim da transação
    session.flush()
    ended = session.info.pop(_REFILL_KEY, set()) - session.info.pop(_KEEP_KEY, set())
    if ended:
        _fill(session, ended)


@event.listens_for(Session, "after_soft_rollback")
def _forget(session: Session, previous) -> None:
    if previous.nested:
        return
    for key in (_REFILL_KEY, _FIRST_KEY, _KEEP_KEY):
        session.info.pop(key, None)


# ------------------------------------------------------------------ telas


class BeltService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        self.sessions = sessions
        self.server_id = server_id

    async def view(self, actor: int) -> BeltView | None:
        async with self.sessions() as session:
            character = await self._character(session, actor)
            return await self._view(session, character) if character is not None else None

    async def change(self, actor: int, item_id: str, target: int) -> BeltView:
        """Define quantos espaços este frasco ocupa e já arruma o cinto."""
        async with self.sessions.begin() as session:
            character, rows = await self._open(session, actor)
            item = definition(item_id)
            row = next((row for row in rows if row.consumable_id == item_id), None)
            if item is None or not item.belt_item or row is None or target < 0:
                raise BeltError("unavailable")
            if not character.belt_configured:
                character.belt_configured = True
            if target > row.belt_target:
                if character.level < item.required_level:
                    raise BeltError("level")
                if item.family is ConsumableFamily.GRAND:
                    grand = target + sum(
                        r.belt_target
                        for r in rows
                        if r is not row
                        and (other := definition(r.consumable_id)) is not None
                        and other.family is ConsumableFamily.GRAND
                    )
                    if grand > GRAND_BELT_LIMIT:
                        raise BeltError("grand")
                others = sum(r.belt_target for r in rows if r is not row)
                if others + target > character.belt_slots:
                    raise BeltError("full")
            row.belt_target = target
            surplus = max(0, row.belt_quantity - target)
            if row.quantity + surplus > STACK_LIMIT:
                raise BeltError("bag_full")
            row.belt_quantity -= surplus
            row.quantity += surplus
            await refill_belts(session, (character.id,))
            return await self._view(session, character)

    async def refill(self, actor: int) -> BeltView:
        async with self.sessions.begin() as session:
            character, _ = await self._open(session, actor)
            await refill_belts(session, (character.id,))
            return await self._view(session, character)

    async def flasks(self, actor: int, preview: Combat, actor_key: str):
        """Lista de frascos da luta entre jogadores (ver ``flask_options``)."""
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return (), ()
            return await flask_options(session, character.id, preview, actor_key)

    async def _open(self, session, actor: int):
        character = await self._character(session, actor, lock=True)
        if character is None:
            raise BeltError("unavailable")
        if await self.locked(session, character.id):
            raise BeltError("locked")
        rows = (
            await session.scalars(
                select(ConsumableStack)
                .where(ConsumableStack.character_id == character.id)
                .order_by(ConsumableStack.consumable_id)
                .with_for_update()
            )
        ).all()
        return character, rows

    async def _character(self, session, actor: int, *, lock: bool = False):
        query = select(Character).where(
            Character.telegram_id == actor, Character.server_id == self.server_id
        )
        return await session.scalar(query.with_for_update() if lock else query)

    @staticmethod
    async def locked(session, character_id: UUID) -> bool:
        """Em luta (ou entre as lutas de uma mesma atividade) o cinto não muda à mão."""
        if await has_foreground(session, character_id):
            return True
        if await find_combat_configuration_blocker(session, character_id) is not None:
            return True
        # Entre dois Núcleos a Ruptura continua: sair e encher à mão furaria o limite do cinto.
        rupture = await session.scalar(
            select(VeuEventParticipant.occurrence_id)
            .join(
                VeuEventOccurrence,
                VeuEventOccurrence.id == VeuEventParticipant.occurrence_id,
            )
            .where(
                VeuEventParticipant.character_id == character_id,
                VeuEventParticipant.voluntary_exit.is_(False),
                VeuEventOccurrence.state == EventState.EM_ANDAMENTO.value,
            )
            .limit(1)
        )
        return rupture is not None

    async def _view(self, session, character) -> BeltView:
        rows = {
            row.consumable_id: row
            for row in await session.scalars(
                select(ConsumableStack).where(ConsumableStack.character_id == character.id)
            )
        }
        entries = tuple(
            BeltEntry(
                item.id,
                item.name,
                item.grade,
                item.required_level,
                row.belt_quantity,
                row.belt_target,
                row.quantity,
            )
            for item in CONSUMABLE_CATALOG.values()
            if item.belt_item
            and (row := rows.get(item.id)) is not None
            and (row.quantity or row.belt_quantity or row.belt_target)
        )
        return BeltView(
            character.belt_slots,
            character.level,
            character.belt_configured,
            await self.locked(session, character.id),
            entries,
        )
