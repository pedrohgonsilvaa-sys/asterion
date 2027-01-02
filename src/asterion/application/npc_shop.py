"""Loja NPC de Sila (Refúgio do Ocaso): compra, venda de volta e limites diários.

Regras e preços em ``domain/npc_shop.py`` (decisões de 2026-12-10). Esta camada só
aplica: trava o personagem, confere o local, o limite diário, as Coroas e o espaço no
Inventário, e entrega o item. Sem espaço, a compra é recusada (nada vai para Pendentes).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.equipment import equipment_instance_payload
from asterion.application.inventory_capacity import inventory_capacity, inventory_slots
from asterion.application.item_escrow import (
    EscrowError,
    deliver_to_inventory,
    equipment_block_reason,
    negotiable_entries,
    take_from_inventory,
)
from asterion.domain.chronicle import daily_cycle
from asterion.domain.npc_shop import (
    EQUIPMENT_STOCK_MAXIMUM,
    ShopEquipment,
    buyback_price,
    consumable_buyback_price,
    equipment_reference_price,
    material_buyback_price,
    restocked,
    shop_components,
    shop_consumable,
    shop_consumables,
    shop_elixirs,
    shop_equipment,
    shop_equipment_item,
    shop_item_level,
    shop_materials,
    stack_buyback_price,
    stock_maximum,
)
from asterion.domain.recipe_gate import shop_recipe_price, shop_recipes
from asterion.domain.recipe_items import recipe_item_family, recipe_item_payload
from asterion.domain.region_hubs import hub_of_location
from asterion.domain.road import materialize_regional_equipment
from asterion.infrastructure.db.models import (
    Character,
    CharacterEquipmentSlot,
    ConsumableStack,
    EquipmentItem,
    MaterialStack,
    NpcShopDailyPurchase,
    NpcShopStock,
    RuneStack,
    Unlock,
    WorldState,
)

STACK_LIMIT = 99


class ShopRejected(StrEnum):
    NO_CHARACTER = "no_character"
    LOCATION_REQUIRED = "location_required"
    UNKNOWN_ITEM = "unknown_item"
    INVALID_QUANTITY = "invalid_quantity"
    DAILY_LIMIT = "daily_limit"
    SOLD_OUT = "sold_out"
    INSUFFICIENT_STOCK = "insufficient_stock"
    NOT_ENOUGH_CROWNS = "not_enough_crowns"
    INVENTORY_FULL = "inventory_full"
    NOT_OWNED = "not_owned"
    EQUIPPED = "equipped"
    NOT_BUYABLE = "not_buyable"
    ALREADY_KNOWN = "already_known"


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
    # Tipo para a tela de venda: forma da arma (weapon_type_id) ou slot/armadura (template_id).
    slot: str = ""
    weapon_type_id: str | None = None
    template_id: str | None = None
    # Ficha gravada: dá à tela de venda a mesma descrição do Inventário.
    payload: dict | None = field(default=None, compare=False, hash=False)


@dataclass(frozen=True, slots=True)
class SellableStack:
    """Pilha não vinculada que Sila compra: Material, Runa, Encantamento ou Receita."""

    stack_id: UUID
    kind: str  # "material" ou "rune"
    title: str
    quantity: int
    price: int
    snapshot: dict = field(default_factory=dict, compare=False, hash=False)


STACK_MODELS = {"material": MaterialStack, "rune": RuneStack}


def stack_price(kind: str, snapshot: dict) -> int | None:
    if kind == "material":
        return material_buyback_price(snapshot["material_id"])
    return stack_buyback_price(snapshot["family"], snapshot["rarity"], snapshot["grade"])


def protected_from_sale(item: EquipmentItem, *, equipped: bool) -> bool:
    """Vestido, vinculado, travado, favoritado, aprimorado, com Runa ou Encantamento."""
    if equipment_block_reason(item, equipped=equipped):
        return True
    payload = item.payload or {}
    return bool(
        payload.get("favorite")
        or int(payload.get("enhancement", 0) or 0) > 0
        or payload.get("rune")
        or any((payload.get("runes") or {}).values())
        or payload.get("enchantment")
    )


@dataclass(frozen=True, slots=True)
class ShopView:
    crowns: int
    at_shop: bool
    owned_consumables: dict[str, int]
    sellable_equipment: tuple[SellableEquipment, ...]
    # Estoque atual da loja por consumível à venda (já com a reposição diária aplicada).
    stock: dict[str, int] = field(default_factory=dict)
    # Dia do jogo (ciclo das 06:00) que define os atributos sorteados dos equipamentos.
    equipment_day: date | None = None
    # Inventário do personagem (slots usados e capacidade), mostrado nas telas da loja.
    inventory_used: int = 0
    inventory_capacity: int = 0
    sellable_stacks: tuple[SellableStack, ...] = ()
    # Região cuja loja está aberta: define estoque, preços e NPC.
    region_key: str = "tdo"
    character_level: int = 0
    # Receitas da loja desta Região que o jogador já sabe ou já tem na bolsa.
    owned_recipes: frozenset[str] = frozenset()
    # Materiais comprados hoje, para mostrar o que ainda resta do limite diário.
    materials_bought: dict[str, int] = field(default_factory=dict)


def shop_equipment_payload(
    entry: ShopEquipment, region_key: str, day: date, character_level: int | None = None
) -> dict:
    """Payload do item da loja com semente fixa por modelo e por dia do jogo.

    Os atributos são sorteados de novo no reset diário (ciclo das 06:00) e ficam fixos
    durante o dia. Assim o detalhe mostra os atributos exatos que a compra entrega.
    """
    return materialize_regional_equipment(
        f"npc_shop:{entry.template_id}:{day.isoformat()}",
        "Comum",
        shop_item_level(region_key, character_level),
        entry.template_id,
    )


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
    async def _shop_region(session: AsyncSession, character: Character) -> str | None:
        """Região da loja do refúgio em que o personagem está; ``None`` fora de um refúgio."""
        location = await session.scalar(
            select(WorldState.location).where(WorldState.character_id == character.id)
        )
        hub = hub_of_location(location)
        return hub.key if hub is not None else None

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
        if await self._shop_region(session, character) is None:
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
        """Estado para desenhar a loja: Coroas, local, consumíveis possuídos, itens vendáveis."""
        async with self.sessions() as session:
            character = await session.scalar(
                select(Character).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            if character is None:
                return None
            shop_region = await self._shop_region(session, character)
            region_key = shop_region or "tdo"
            moment = now or datetime.now(UTC)
            stock_rows = {
                row.consumable_id: row
                for row in await session.scalars(
                    select(NpcShopStock).where(NpcShopStock.character_id == character.id)
                )
            }

            def in_stock(item_id: str, maximum: int) -> int:
                row = stock_rows.get(item_id)
                if row is None:
                    return maximum
                return restocked(row.quantity, row.restocked_at, maximum, moment)[0]

            stock: dict[str, int] = {}
            for entry in shop_consumables(region_key):
                maximum = stock_maximum(entry.family)
                stock[entry.consumable_id] = in_stock(entry.consumable_id, maximum)
            # O estoque de equipamento usa a mesma tabela, com o ``template_id`` na chave.
            for piece in shop_equipment(region_key):
                stock[piece.template_id] = in_stock(piece.template_id, EQUIPMENT_STOCK_MAXIMUM)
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
                if protected_from_sale(item, equipped=item.id in equipped_ids):
                    continue
                reference = equipment_reference_price(item.rarity, item.slot, item.item_level)
                if reference is None:
                    continue
                payload = item.payload or {}
                sellable.append(
                    SellableEquipment(
                        item.id,
                        item.item_name,
                        item.rarity,
                        item.item_level,
                        buyback_price(reference),
                        slot=item.slot,
                        weapon_type_id=payload.get("weapon_type_id"),
                        template_id=payload.get("template_id"),
                        payload=payload,
                    )
                )
            stacks: list[SellableStack] = []
            for kind in STACK_MODELS:
                for entry in await negotiable_entries(session, character.id, kind):
                    price = stack_price(kind, entry.snapshot) if entry.eligible else None
                    if price is not None:
                        stacks.append(
                            SellableStack(
                                entry.id, kind, entry.title, entry.quantity, price, entry.snapshot
                            )
                        )
            used = await inventory_slots(session, character.id)
            capacity = await inventory_capacity(session, character.id)
            return ShopView(
                character.crowns,
                shop_region is not None,
                owned,
                tuple(sellable),
                stock,
                daily_cycle(moment),
                inventory_used=used,
                inventory_capacity=capacity,
                sellable_stacks=tuple(stacks),
                character_level=character.level,
                region_key=region_key,
                owned_recipes=await self._owned_recipes(session, character.id, region_key),
                materials_bought={
                    entry.material_id: await self._bought(
                        session, character, entry.material_id, daily_cycle(moment)
                    )
                    for entry in (*shop_materials(region_key), *shop_components(region_key))
                },
            )

    @staticmethod
    async def _owned_recipes(session, character_id, region_key: str) -> frozenset[str]:
        known = set(
            await session.scalars(
                select(Unlock.unlock_id).where(Unlock.character_id == character_id)
            )
        )
        families = set(
            await session.scalars(
                select(RuneStack.family).where(
                    RuneStack.character_id == character_id, RuneStack.quantity > 0
                )
            )
        )
        return frozenset(
            recipe.recipe_id
            for recipe in shop_recipes(region_key)
            if recipe.recipe_id in known or recipe_item_family(recipe.recipe_id) in families
        )

    # ------------------------------------------------------------------ comprar

    async def buy_recipe(self, actor: int, recipe_id: str) -> ShopOutcome:
        """Vende o item "Receita: X"; o jogador usa o item para aprender."""
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            region_key = await self._shop_region(session, character)
            recipe = next(
                (r for r in shop_recipes(region_key) if r.recipe_id == recipe_id), None
            )
            if recipe is None:
                return self._reject(character, ShopRejected.UNKNOWN_ITEM)
            if recipe_id in await self._owned_recipes(session, character.id, region_key):
                return self._reject(character, ShopRejected.ALREADY_KNOWN)
            price = shop_recipe_price(recipe)
            if character.crowns < price:
                return self._reject(character, ShopRejected.NOT_ENOUGH_CROWNS)
            payload = recipe_item_payload(recipe_id)
            if await deliver_to_inventory(
                session, character.id, "rune", payload, 1, new_owner=True
            ):
                return self._reject(character, ShopRejected.INVENTORY_FULL)
            character.crowns -= price
            return ShopOutcome(True, None, character.crowns, -price)

    async def buy_material(
        self, actor: int, material_id: str, quantity: int = 1, *, now: datetime | None = None
    ) -> ShopOutcome:
        cycle = daily_cycle(now or datetime.now(UTC))
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            region_key = await self._shop_region(session, character)
            entry = next(
                (
                    m
                    for m in (*shop_materials(region_key), *shop_components(region_key))
                    if m.material_id == material_id
                ),
                None,
            )
            if entry is None:
                return self._reject(character, ShopRejected.UNKNOWN_ITEM)
            if quantity < 1:
                return self._reject(character, ShopRejected.INVALID_QUANTITY)
            # A tabela de compras do dia serve a consumíveis e Materiais (chave é o id).
            row = await session.get(
                NpcShopDailyPurchase, (character.id, cycle, material_id), with_for_update=True
            )
            if (row.quantity if row is not None else 0) + quantity > entry.daily_limit:
                return self._reject(character, ShopRejected.DAILY_LIMIT)
            total = entry.price * quantity
            if character.crowns < total:
                return self._reject(character, ShopRejected.NOT_ENOUGH_CROWNS)
            delivery = await session.begin_nested()
            payload = {"material_id": material_id, "bound": False}
            if await deliver_to_inventory(
                session, character.id, "material", payload, quantity, new_owner=True
            ):
                await delivery.rollback()
                return self._reject(character, ShopRejected.INVENTORY_FULL)
            if row is None:
                session.add(
                    NpcShopDailyPurchase(
                        character_id=character.id,
                        cycle_date=cycle,
                        consumable_id=material_id,
                        quantity=quantity,
                    )
                )
            else:
                row.quantity += quantity
            character.crowns -= total
            return ShopOutcome(True, None, character.crowns, -total)

    async def buy_elixir(self, actor: int, elixir_id: str, quantity: int) -> ShopOutcome:
        """Elixir da Região da loja: só Coroas e espaço na bolsa."""
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            region = await self._shop_region(session, character)
            entry = next(
                (e for e in shop_elixirs(region) if e.consumable_id == elixir_id), None
            )
            if entry is None:
                return self._reject(character, ShopRejected.UNKNOWN_ITEM)
            if not 1 <= quantity <= STACK_LIMIT:
                return self._reject(character, ShopRejected.INVALID_QUANTITY)
            total = entry.price * quantity
            if character.crowns < total:
                return self._reject(character, ShopRejected.NOT_ENOUGH_CROWNS)
            stack = await session.scalar(
                select(ConsumableStack)
                .where(
                    ConsumableStack.character_id == character.id,
                    ConsumableStack.consumable_id == elixir_id,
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
                        character_id=character.id, consumable_id=elixir_id, quantity=quantity
                    )
                )
            else:
                stack.quantity += quantity
            character.crowns -= total
            return ShopOutcome(True, None, character.crowns, -total)

    async def buy_consumable(
        self, actor: int, consumable_id: str, quantity: int = 1, *, now: datetime | None = None
    ) -> ShopOutcome:
        moment = now or datetime.now(UTC)
        cycle = daily_cycle(moment)
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            found = shop_consumable(consumable_id)
            # Cada loja só vende os itens da própria Região.
            if found is None or found[0] != await self._shop_region(session, character):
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
            maximum = stock_maximum(entry.family)
            stock_row = await session.get(
                NpcShopStock, (character.id, consumable_id), with_for_update=True
            )
            if stock_row is None:
                in_stock, anchor = maximum, moment
            else:
                in_stock, anchor = restocked(
                    stock_row.quantity, stock_row.restocked_at, maximum, moment
                )
            if in_stock <= 0:
                return self._reject(character, ShopRejected.SOLD_OUT)
            if in_stock < quantity:
                return self._reject(character, ShopRejected.INSUFFICIENT_STOCK)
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
            if stock_row is None:
                session.add(
                    NpcShopStock(
                        character_id=character.id,
                        consumable_id=consumable_id,
                        quantity=in_stock - quantity,
                        restocked_at=anchor,
                    )
                )
            else:
                stock_row.quantity = in_stock - quantity
                stock_row.restocked_at = anchor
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

    async def buy_equipment(
        self, actor: int, template_id: str, quantity: int = 1, *, now: datetime | None = None
    ) -> ShopOutcome:
        moment = now or datetime.now(UTC)
        day = daily_cycle(moment)
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            found = shop_equipment_item(template_id, character.level)
            # Cada loja só vende os itens da própria Região.
            if found is None or found[0] != await self._shop_region(session, character):
                return self._reject(character, ShopRejected.UNKNOWN_ITEM)
            region_key, entry = found
            if quantity < 1:
                return self._reject(character, ShopRejected.INVALID_QUANTITY)
            stock_row = await session.get(
                NpcShopStock, (character.id, template_id), with_for_update=True
            )
            if stock_row is None:
                available, anchor = EQUIPMENT_STOCK_MAXIMUM, moment
            else:
                available, anchor = restocked(
                    stock_row.quantity, stock_row.restocked_at, EQUIPMENT_STOCK_MAXIMUM, moment
                )
            if available <= 0:
                return self._reject(character, ShopRejected.SOLD_OUT)
            if available < quantity:
                return self._reject(character, ShopRejected.INSUFFICIENT_STOCK)
            total = entry.price * quantity
            if character.crowns < total:
                return self._reject(character, ShopRejected.NOT_ENOUGH_CROWNS)
            # Cada equipamento ocupa um espaço próprio no Inventário.
            used = await inventory_slots(session, character.id)
            if used + quantity > await inventory_capacity(session, character.id):
                return self._reject(character, ShopRejected.INVENTORY_FULL)
            for _ in range(quantity):
                payload = shop_equipment_payload(entry, region_key, day, character.level)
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
            if stock_row is None:
                session.add(
                    NpcShopStock(
                        character_id=character.id,
                        consumable_id=template_id,
                        quantity=available - quantity,
                        restocked_at=anchor,
                    )
                )
            else:
                stock_row.quantity = available - quantity
                stock_row.restocked_at = anchor
            character.crowns -= total
            return ShopOutcome(True, None, character.crowns, -total)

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
            if protected_from_sale(item, equipped=False):
                return self._reject(character, ShopRejected.NOT_BUYABLE)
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

    async def sell_stack(
        self, actor: int, kind: str, stack_id: UUID, quantity: int
    ) -> ShopOutcome:
        """Material, Runa, Encantamento ou Receita não vinculados."""
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected
            assert character is not None
            model = STACK_MODELS.get(kind)
            row = None
            if model is not None:
                row = await session.get(model, stack_id, with_for_update=True)
            if row is None or row.character_id != character.id or row.quantity <= 0:
                return self._reject(character, ShopRejected.NOT_OWNED)
            # O preço é conferido antes de tirar o item: recusa não mexe no Inventário.
            snapshot = (
                {"material_id": row.material_id}
                if kind == "material"
                else {"family": row.family, "rarity": row.rarity, "grade": row.grade}
            )
            unit = stack_price(kind, snapshot)
            if unit is None or row.bound:
                return self._reject(character, ShopRejected.NOT_BUYABLE)
            if quantity < 1:
                return self._reject(character, ShopRejected.INVALID_QUANTITY)
            try:
                await take_from_inventory(session, character.id, kind, stack_id, quantity)
            except EscrowError:
                return self._reject(character, ShopRejected.INVALID_QUANTITY)
            total = unit * quantity
            character.crowns += total
            return ShopOutcome(True, None, character.crowns, total)

    async def sell_many(
        self, actor: int, selection: set[tuple[str, str]]
    ) -> tuple[ShopOutcome, int]:
        """Venda em lote, numa transação só: todas as unidades de cada item marcado.

        ``selection`` traz ``("c", consumable_id)``, ``("e", hex)`` ou ``("s", hex)``. O que
        deixou de ser vendável é pulado. Devolve o resultado e quantas unidades saíram.
        """
        async with self.sessions.begin() as session:
            character, rejected = await self._gate(session, actor)
            if rejected is not None:
                return rejected, 0
            assert character is not None
            total = sold = 0
            for kind, key in sorted(selection):
                if kind == "c":
                    value = await self._sell_all_consumable(session, character, key)
                elif kind == "e":
                    value = await self._sell_one_equipment(session, character, UUID(hex=key))
                else:
                    value = await self._sell_all_stack(session, character, UUID(hex=key))
                if value is not None:
                    total += value[0]
                    sold += value[1]
            if not sold:
                return self._reject(character, ShopRejected.NOT_OWNED), 0
            character.crowns += total
            return ShopOutcome(True, None, character.crowns, total), sold

    @staticmethod
    async def _sell_all_consumable(
        session, character, consumable_id: str
    ) -> tuple[int, int] | None:
        """Devolve (Coroas, unidades)."""
        unit = consumable_buyback_price(consumable_id)
        stack = await session.scalar(
            select(ConsumableStack)
            .where(
                ConsumableStack.character_id == character.id,
                ConsumableStack.consumable_id == consumable_id,
            )
            .with_for_update()
        )
        if unit is None or stack is None or stack.quantity <= 0:
            return None
        units, stack.quantity = stack.quantity, 0
        return unit * units, units

    @staticmethod
    async def _sell_one_equipment(
        session, character, item_id: UUID
    ) -> tuple[int, int] | None:
        item = await session.get(EquipmentItem, item_id, with_for_update=True)
        if item is None or item.character_id != character.id:
            return None
        equipped = await session.scalar(
            select(CharacterEquipmentSlot.slot).where(
                CharacterEquipmentSlot.equipment_item_id == item.id
            )
        )
        reference = equipment_reference_price(item.rarity, item.slot, item.item_level)
        if reference is None or protected_from_sale(item, equipped=equipped is not None):
            return None
        await session.delete(item)
        return buyback_price(reference), 1

    @staticmethod
    async def _sell_all_stack(
        session, character, stack_id: UUID
    ) -> tuple[int, int] | None:
        for kind, model in STACK_MODELS.items():
            row = await session.get(model, stack_id, with_for_update=True)
            if row is None or row.character_id != character.id:
                continue
            if row.bound or row.quantity <= 0:
                return None
            snapshot = (
                {"material_id": row.material_id}
                if kind == "material"
                else {"family": row.family, "rarity": row.rarity, "grade": row.grade}
            )
            unit = stack_price(kind, snapshot)
            if unit is None:
                return None
            quantity = row.quantity
            await take_from_inventory(session, character.id, kind, stack_id, quantity)
            return unit * quantity, quantity
        return None
