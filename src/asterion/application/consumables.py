"""Transactional out-of-combat Consumable actions."""

from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.belt import BeltService, refill_belts
from asterion.application.vigor import add_vigor_state, reconcile_character_vigor, utcnow
from asterion.domain.consumables import (
    UPGRADE_FAMILIES,
    ConsumableDefinition,
    ConsumableFamily,
    definition,
    usable_at,
    vigor_potion_restore,
    vigor_potion_usable,
)
from asterion.infrastructure.db.models import Character, ConsumableStack, GameActivity

DAILY_RESET_ZONE = ZoneInfo("America/Sao_Paulo")
DAILY_RESET_TIME = time(6, 0)


def daily_consumable_cycle(now: datetime) -> date:
    """Return the cycle date whose 06:00 boundary applies to this instant."""
    if now.tzinfo is None:
        now = now.replace(tzinfo=UTC)
    local = now.astimezone(DAILY_RESET_ZONE)
    cycle = local.date()
    if local.timetz().replace(tzinfo=None) < DAILY_RESET_TIME:
        cycle -= timedelta(days=1)
    return cycle


def vigor_used_today(character: Character, now: datetime) -> int:
    """Poções de Vigor já bebidas no dia de jogo (vira às 06:00)."""
    if character.vigor_consumable_cycle != daily_consumable_cycle(now):
        return 0
    return character.vigor_potions_used


def upgrade_problem(character: Character, item: ConsumableDefinition) -> str | None:
    """Por que este Frasco Reforçado ou Odre não pode ser usado agora; ``None`` se pode.

    Os espaços e as Poções por dia abrem em ordem: cada item só serve para o passo seguinte.
    """
    if item.family is ConsumableFamily.BELT_UPGRADE:
        current = character.belt_slots
    elif item.family is ConsumableFamily.VIGOR_UPGRADE:
        current = character.vigor_slots
    else:
        return "unavailable"
    if item.step <= current:
        return "done"
    if item.step != current + 1:
        return "order"
    return None if character.level >= item.required_level else "level"


class ConsumableService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        if not server_id or len(server_id) > 64:
            raise ValueError("A trusted server id is required")
        self.sessions = sessions
        self.server_id = server_id

    async def use_vigor_potion(
        self,
        actor: int,
        item_id: str,
        *,
        now: datetime | None = None,
    ) -> int | None:
        item = definition(item_id)
        if item is None or item.family != ConsumableFamily.VIGOR:
            return None
        now = now or utcnow()
        cycle = daily_consumable_cycle(now)
        async with self.sessions.begin() as session:
            character = await session.scalar(
                select(Character)
                .where(
                    Character.telegram_id == actor,
                    Character.server_id == self.server_id,
                )
                .with_for_update()
            )
            if character is not None:
                await reconcile_character_vigor(session, character, now=now)
            if (
                character is None
                or not usable_at(item_id, character.level)
                or not vigor_potion_usable(character.vigor, character.max_vigor)
                or (used := vigor_used_today(character, now)) >= character.vigor_slots
            ):
                return None
            active = await session.scalar(
                select(GameActivity.id).where(
                    GameActivity.character_id == character.id,
                    GameActivity.status == "active",
                )
            )
            if active is not None:
                return None
            stack = await session.scalar(
                select(ConsumableStack)
                .where(
                    ConsumableStack.character_id == character.id,
                    ConsumableStack.consumable_id == item_id,
                    ConsumableStack.quantity > 0,
                )
                .with_for_update()
            )
            if stack is None:
                return None
            stack.quantity -= 1
            add_vigor_state(character, vigor_potion_restore(character.max_vigor), now=now)
            character.vigor_consumable_cycle = cycle
            character.vigor_potions_used = used + 1
            return character.vigor

    async def use_upgrade(self, actor: int, item_id: str) -> str:
        """Frasco Reforçado ou Odre de Vigor. Devolve ``used`` ou o motivo da recusa."""
        item = definition(item_id)
        if item is None or item.family not in UPGRADE_FAMILIES:
            return "unavailable"
        async with self.sessions.begin() as session:
            character = await session.scalar(
                select(Character)
                .where(Character.telegram_id == actor, Character.server_id == self.server_id)
                .with_for_update()
            )
            if character is None:
                return "unavailable"
            problem = upgrade_problem(character, item)
            if problem is not None:
                return problem
            if await BeltService.locked(session, character.id):
                return "busy"
            stack = await session.scalar(
                select(ConsumableStack)
                .where(
                    ConsumableStack.character_id == character.id,
                    ConsumableStack.consumable_id == item_id,
                    ConsumableStack.quantity > 0,
                )
                .with_for_update()
            )
            if stack is None:
                return "unavailable"
            stack.quantity -= 1
            if item.family is ConsumableFamily.BELT_UPGRADE:
                character.belt_slots = item.step
                await refill_belts(session, (character.id,))
            else:
                character.vigor_slots = item.step
            return "used"
