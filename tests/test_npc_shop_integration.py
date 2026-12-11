"""Loja NPC de Sila contra PostgreSQL: compra, limite diário, compra de volta."""

from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import select

from asterion.application.npc_shop import NpcShopService, ShopRejected
from asterion.domain.npc_shop import shop_equipment
from asterion.infrastructure.db.models import (
    Account,
    Character,
    ConsumableStack,
    EquipmentItem,
    WorldState,
)

REFUGE = "Refúgio do Ocaso"
NOW = datetime(2026, 12, 10, 15, 0, tzinfo=UTC)


async def _seed(database, actor: int, *, crowns: int, location: str = REFUGE):
    sessions = database[1]
    character_id = uuid4()
    async with sessions.begin() as session:
        session.add(Account(telegram_id=actor))
        session.add(
            Character(
                id=character_id,
                telegram_id=actor,
                server_id="ocaso",
                name="Loja" + "".join(chr(ord("a") + int(d)) for d in str(actor)),
                race="remanescente",
                character_class="Guerreiro",
                stage="menu:ready",
                ruleset_version="gdd-1.7.0-baseline-1.0",
                level=10,
                xp=0,
                hp=Decimal("900"),
                max_hp=Decimal("900"),
                vigor=100,
                max_vigor=100,
                crowns=crowns,
            )
        )
        await session.flush()
        session.add(
            WorldState(character_id=character_id, region="Terras do Ocaso", location=location)
        )
    return character_id


@pytest.mark.asyncio
async def test_potion_daily_limit_and_prices(database):
    sessions = database[1]
    character_id = await _seed(database, 910001, crowns=1000)
    shop = NpcShopService(sessions, "ocaso")

    first = await shop.buy_consumable(910001, "consumable.heal", 5, now=NOW)
    assert first.ok and first.crowns_delta == -35
    over = await shop.buy_consumable(910001, "consumable.heal", 1, now=NOW)
    assert not over.ok and over.reason == ShopRejected.DAILY_LIMIT
    # Antídoto tem limite próprio de 3 por dia.
    antidote = await shop.buy_consumable(910001, "consumable.antidote.tdo.i", 3, now=NOW)
    assert antidote.ok and antidote.crowns_delta == -21
    extra = await shop.buy_consumable(910001, "consumable.antidote.tdo.i", 1, now=NOW)
    assert extra.reason == ShopRejected.DAILY_LIMIT
    # No ciclo seguinte (06:00 do dia 11) o limite zera.
    tomorrow = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)
    assert (await shop.buy_consumable(910001, "consumable.heal", 1, now=tomorrow)).ok
    async with sessions() as session:
        stack = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == "consumable.heal",
            )
        )
        assert stack.quantity == 6
    # Poção de Vigor não é vendida.
    vigor = await shop.buy_consumable(910001, "consumable.vigor.tdo.i", 1, now=NOW)
    assert vigor.reason == ShopRejected.UNKNOWN_ITEM


@pytest.mark.asyncio
async def test_equipment_purchase_and_buyback(database):
    sessions = database[1]
    character_id = await _seed(database, 910002, crowns=200)
    shop = NpcShopService(sessions, "ocaso")
    entry = next(i for i in shop_equipment("tdo") if i.slot == "Mãos")

    bought = await shop.buy_equipment(910002, entry.template_id)
    assert entry.price == 26
    assert bought.ok and bought.crowns_delta == -26
    async with sessions() as session:
        item = await session.scalar(
            select(EquipmentItem).where(EquipmentItem.character_id == character_id)
        )
        assert item.rarity == "Comum" and item.item_level == 10
        assert item.payload["template_id"] == entry.template_id
        item_id = item.id

    sold = await shop.sell_equipment(910002, item_id)
    assert sold.ok and sold.crowns_delta == 7  # ceil(0,25 x 26)
    again = await shop.sell_equipment(910002, item_id)
    assert again.reason == ShopRejected.NOT_OWNED


@pytest.mark.asyncio
async def test_shop_requires_refuge_and_crowns(database):
    sessions = database[1]
    await _seed(database, 910003, crowns=3, location="Estrada das Cinzas")
    shop = NpcShopService(sessions, "ocaso")
    far = await shop.buy_consumable(910003, "consumable.heal", 1, now=NOW)
    assert far.reason == ShopRejected.LOCATION_REQUIRED
    await _seed(database, 910004, crowns=3)
    poor = await shop.buy_consumable(910004, "consumable.heal", 1, now=NOW)
    assert poor.reason == ShopRejected.NOT_ENOUGH_CROWNS
    sold = await shop.sell_consumable(910004, "consumable.heal", 1)
    assert sold.reason == ShopRejected.NOT_OWNED
