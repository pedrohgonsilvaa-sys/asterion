"""Loja NPC de Sila (Refúgio do Ocaso): compra, venda de volta e limites diários.

Regras e preços em ``domain/npc_shop.py`` (decisões de 2026-12-10). Esta camada só
aplica: trava o personagem, confere o local, o limite diário, as Coroas e o espaço no
Inventário, e entrega o item. Sem espaço, a compra é recusada (nada vai para Pendentes).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.equipment import equipment_instance_payload
from asterion.application.inventory_capacity import inventory_capacity, inventory_slots
from asterion.domain.chronicle import daily_cycle
from asterion.domain.npc_shop import (
    REGION_MAX_LEVEL,
    buyback_price,
    consumable_buyback_price,
    equipment_reference_price,
    shop_consumable,
    shop_equipment_item,
)
from asterion.domain.road import materialize_equipment
from asterion.infrastructure.db.models import (
    Character,
    CharacterEquipmentSlot,
    ConsumableStack,
    EquipmentItem,
    NpcShopDailyPurchase,
    WorldState,
)

SHOP_LOCATION = "Refúgio do Ocaso"
STACK_LIMIT = 99


class ShopRejected(StrEnum):
    NO_CHARACTER = "no_character"
    LOCATION_REQUIRED = "location_required"
    UNKNOWN_ITEM = "unknown_item"
    INVALID_QUANTITY = "invalid_quantity"
    DAILY_LIMIT = "daily_limit"
    NOT_ENOUGH_CROWNS = "not_enough_crowns"
    INVENTORY_FULL = "inventory_full"
    NOT_OWNED = "not_owned"
    EQUIPPED = "equipped"
    NOT_BUYABLE = "not_buyable"


@dataclass(frozen=True, slots=True)
class ShopOutcome:
    ok: bool
    reason: ShopRejected | None = None
    crowns: int = 0
    crowns_delta: int = 0


@dataclass(frozen=True, slots=True)
class SellableEquipment:
    item_id: UUID
    name: str
    rarity: str
    level: int
    price: int


@dataclass(frozen=True, slots=True)
class ShopView:
    crowns: int
    at_shop: bool
    bought_today: dict[str, int]
    owned_consumables: dict[str, int]
    sellable_equipment: tuple[SellableEquipment, ...]


class NpcShopService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        if not server_id or len(server_id) > 64:
            raise ValueError("A trusted server id is required")
        self.sessions = sessions
        self.server_id = server_id

    # ------------------------------------------------------------------ helpers

    async def _character(self, session: AsyncSession, actor: int) -> Character | None:
        return await session.scalar(
            select(Character)
            .where(Character.telegram_id == actor, Character.server_id == self.server_id)
            .with_for_update()
        )

    @staticmethod
    async def _at_shop(session: AsyncSession, character: Character) -> bool:
        location = await session.scalar(
            select(WorldState.location).where(WorldState.character_id == character.id)
        )
        return location == SHOP_LOCATION

    @staticmethod
    async def _has_room(session: AsyncSession, character: Character) -> bool:
        return await inventory_slots(session, character.id) < await inventory_capacity(
            session, character.id
        )

    async def _gate(
        self, session: AsyncSession, actor: int
    ) -> tuple[Character | None, ShopOutcome | None]:
        character = await self._character(session, actor)
        if character is None:
            return None, ShopOutcome(False, ShopRejected.NO_CHARACTER)
        if not await self._at_shop(session, character):
            return character, ShopOutcome(False, ShopRejected.LOCATION_REQUIRED, character.crowns)
        return character, None

    @staticmethod
    def _reject(character: Character, reason: ShopRejected) -> ShopOutcome:
        return ShopOutcome(False, reason, character.crowns)

    async def purchased_today(
        self, actor: int, consumable_id: str, *, now: datetime | None = None
    ) -> int:
        cycle = daily_cycle(now or datetime.now(UTC))
        async with self.sessions() as session:
            character = await session.scalar(
                select(Character).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            if character is None:
                return 0
            return await self._bought(session, character, consumable_id, cycle)

    @staticmethod
    async def _bought(session: AsyncSession, character: Character, consumable_id, cycle) -> int:
        row = await session.get(NpcShopDailyPurchase, (character.id, cycle, consumable_id))
        return row.quantity if row is not None else 0

    async def view(self, actor: int, *, now: datetime | None = None) -> ShopView | None:
        """Estado para desenhar a loja: Coroas, local, limites usados, itens vendáveis."""
        cycle = daily_cycle(now or datetime.now(UTC))
        async with self.sessions() as session:
            character = await session.scalar(
                select(Character).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            if character is None:
                return None
            at_shop = await self._at_shop(session, character)
            bought = {
                row.consumable_id: row.quantity
                for row in await session.scalars(
                    select(NpcShopDailyPurchase).where(
                        NpcShopDailyPurchase.character_id == character.id,
                        NpcShopDailyPurchase.cycle_date == cycle,
                    )
                )
            }
            owned = {
                row.consumable_id: row.quantity
                for row in await session.scalars(
                    select(ConsumableStack).where(
                        ConsumableStack.character_id == character.id,
                        ConsumableStack.quantity > 0,
                    )
                )
            }
            equipped_ids = set(
                await session.scalars(
                    select(CharacterEquipmentSlot.equipment_item_id).where(
                        CharacterEquipmentSlot.character_id == character.id
                    )
                )
            )
            sellable: list[SellableEquipment] = []
            items = await session.scalars(
                select(EquipmentItem)
                .where(EquipmentItem.character_id == character.id)
                .order_by(EquipmentItem.item_name, EquipmentItem.id)
            )
            for item in items:
                if item.id in equipped_ids:
                    continue
                reference = equipment_reference_price(item.rarity, item.slot, item.item_level)
                if reference is None:
                    continue
                sellable.append(
                    SellableEquipment(
                        item.id,
                        item.item_name,
                        item.rarity,
                        item.item_level,
                        buyback_price(reference),
                    )
                )
            return ShopView(
                character.crowns, at_shop, bought, owned, tuple(sellable)
            )

    # ------------------------------------------------------------------ comprar

    async def buy_consumable(
        self, actor: int, consumable_id: str, quantity: int = 1, *, now: datetime | None = None
    ) -> ShopOutcome:
        cycle = daily_cycle(now or datetime.now(UTC))
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            found = shop_consumable(consumable_id)
            if found is None:
                return self._reject(character, ShopRejected.UNKNOWN_ITEM)
            _, entry = found
            if quantity < 1:
                return self._reject(character, ShopRejected.INVALID_QUANTITY)
            row = await session.get(
                NpcShopDailyPurchase, (character.id, cycle, consumable_id), with_for_update=True
            )
            bought = row.quantity if row is not None else 0
            if bought + quantity > entry.daily_limit:
                return self._reject(character, ShopRejected.DAILY_LIMIT)
            total = entry.price * quantity
            if character.crowns < total:
                return self._reject(character, ShopRejected.NOT_ENOUGH_CROWNS)
            stack = await session.scalar(
                select(ConsumableStack)
                .where(
                    ConsumableStack.character_id == character.id,
                    ConsumableStack.consumable_id == consumable_id,
                )
                .with_for_update()
            )
            if stack is not None and stack.quantity + quantity > STACK_LIMIT:
                return self._reject(character, ShopRejected.INVENTORY_FULL)
            if (stack is None or stack.quantity <= 0) and not await self._has_room(
                session, character
            ):
                return self._reject(character, ShopRejected.INVENTORY_FULL)
            if stack is None:
                session.add(
                    ConsumableStack(
                        character_id=character.id, consumable_id=consumable_id, quantity=quantity
                    )
                )
            else:
                stack.quantity += quantity
            if row is None:
                session.add(
                    NpcShopDailyPurchase(
                        character_id=character.id,
                        cycle_date=cycle,
                        consumable_id=consumable_id,
                        quantity=quantity,
                    )
                )
            else:
                row.quantity += quantity
            character.crowns -= total
            return ShopOutcome(True, None, character.crowns, -total)

    async def buy_equipment(self, actor: int, template_id: str) -> ShopOutcome:
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            found = shop_equipment_item(template_id)
            if found is None:
                return self._reject(character, ShopRejected.UNKNOWN_ITEM)
            region_key, entry = found
            if character.crowns < entry.price:
                return self._reject(character, ShopRejected.NOT_ENOUGH_CROWNS)
            if not await self._has_room(session, character):
                return self._reject(character, ShopRejected.INVENTORY_FULL)
            seed = f"npc_shop:{character.id}:{uuid4()}"
            payload = materialize_equipment(
                seed,
                "Comum",
                REGION_MAX_LEVEL[region_key],
                forced_name=None if entry.weapon_type_id else entry.display_name,
                forced_slot=entry.slot,
                weapon_type_id=entry.weapon_type_id,
            )
            payload["item_name"] = entry.display_name
            payload["template_id"] = entry.template_id
            payload["region_id"] = entry.region_id
            item_id, payload = equipment_instance_payload(payload)
            session.add(
                EquipmentItem(
                    id=item_id,
                    character_id=character.id,
                    source_key=f"npc_shop:{item_id}",
                    item_name=payload["item_name"],
                    rarity=payload["rarity"],
                    slot=payload["slot"],
                    item_level=payload["item_level"],
                    bound=False,
                    payload=payload,
                )
            )
            character.crowns -= entry.price
            return ShopOutcome(True, None, character.crowns, -entry.price)

    # ------------------------------------------------------------ compra de volta

    async def sell_equipment(self, actor: int, item_id) -> ShopOutcome:
        """A loja compra equipamento a 25% do preço de referência (sem Núcleo)."""
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            item = await session.get(EquipmentItem, item_id, with_for_update=True)
            if item is None or item.character_id != character.id:
                return self._reject(character, ShopRejected.NOT_OWNED)
            equipped = await session.scalar(
                select(CharacterEquipmentSlot.slot).where(
                    CharacterEquipmentSlot.equipment_item_id == item.id
                )
            )
            if equipped is not None:
                return self._reject(character, ShopRejected.EQUIPPED)
            reference = equipment_reference_price(item.rarity, item.slot, item.item_level)
            if reference is None:
                return self._reject(character, ShopRejected.NOT_BUYABLE)
            price = buyback_price(reference)
            await session.delete(item)
            character.crowns += price
            return ShopOutcome(True, None, character.crowns, price)

    async def sell_consumable(
        self, actor: int, consumable_id: str, quantity: int = 1
    ) -> ShopOutcome:
        """Poção, Antídoto e Purificação voltam a 25% do preço da loja."""
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            unit = consumable_buyback_price(consumable_id)
            if unit is None:
                return self._reject(character, ShopRejected.NOT_BUYABLE)
            if quantity < 1:
                return self._reject(character, ShopRejected.INVALID_QUANTITY)
            stack = await session.scalar(
                select(ConsumableStack)
                .where(
                    ConsumableStack.character_id == character.id,
                    ConsumableStack.consumable_id == consumable_id,
                )
                .with_for_update()
            )
            if stack is None or stack.quantity < quantity:
                return self._reject(character, ShopRejected.NOT_OWNED)
            stack.quantity -= quantity
            total = unit * quantity
            character.crowns += total
            return ShopOutcome(True, None, character.crowns, total)
