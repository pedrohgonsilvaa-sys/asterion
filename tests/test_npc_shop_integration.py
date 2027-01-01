"""Loja NPC de Sila contra PostgreSQL: compra, limite diário, compra de volta."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import select

from asterion.application.npc_shop import NpcShopService, ShopRejected
from asterion.domain.npc_shop import shop_components, shop_equipment, shop_materials
from asterion.infrastructure.db.models import (
    Account,
    Character,
    ConsumableStack,
    EquipmentItem,
    NpcShopStock,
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
                character_class="sentinela",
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
async def test_stock_starts_full_and_purchase_reduces_it(database):
    sessions = database[1]
    await _seed(database, 910010, crowns=1000)
    shop = NpcShopService(sessions, "ocaso")
    assert (await shop.view(910010, now=NOW)).stock["consumable.heal"] == 5
    assert (await shop.buy_consumable(910010, "consumable.heal", 2, now=NOW)).ok
    view = await shop.view(910010, now=NOW)
    assert view.stock["consumable.heal"] == 3
    assert view.stock["consumable.antidote.tdo.i"] == 3


@pytest.mark.asyncio
async def test_stock_restores_fully_once_per_day_at_reset(database):
    sessions = database[1]
    await _seed(database, 910011, crowns=1000)
    shop = NpcShopService(sessions, "ocaso")
    # Horários em UTC; o reset diário é 06:00 de Brasília (= 09:00 UTC).
    morning = datetime(2026, 12, 11, 11, 0, tzinfo=UTC)  # 08:00 de Brasília
    assert (await shop.buy_consumable(910011, "consumable.heal", 5, now=morning)).ok
    # Mesmo dia do jogo (antes do reset das 06:00 do dia seguinte): nada volta.
    late = datetime(2026, 12, 12, 8, 59, tzinfo=UTC)  # 05:59 de Brasília
    assert (await shop.view(910011, now=morning)).stock["consumable.heal"] == 0
    assert (await shop.view(910011, now=late)).stock["consumable.heal"] == 0
    # No reset das 06:00 a loja inteira volta ao máximo, de uma vez.
    reset = datetime(2026, 12, 12, 9, 0, tzinfo=UTC)
    assert (await shop.view(910011, now=reset)).stock["consumable.heal"] == 5


@pytest.mark.asyncio
async def test_insufficient_and_sold_out_refuse_without_charging(database):
    sessions = database[1]
    character_id = await _seed(database, 910012, crowns=1000)
    shop = NpcShopService(sessions, "ocaso")
    morning = datetime(2026, 12, 11, 6, 0, tzinfo=UTC)
    assert (await shop.buy_consumable(910012, "consumable.heal", 5, now=morning)).ok
    # Dia seguinte (após o reset das 06:00): estoque volta ao máximo e o limite diário zera.
    next_morning = morning + timedelta(hours=24)
    assert (await shop.buy_consumable(910012, "consumable.heal", 4, now=next_morning)).ok
    crowns_after = (await shop.view(910012, now=next_morning)).crowns
    # Estoque zerado de propósito (estado gravado), com limite diário ainda livre.
    async with sessions.begin() as session:
        row = await session.get(NpcShopStock, (character_id, "consumable.heal"))
        row.quantity = 0
        row.restocked_at = next_morning
    sold_out = await shop.buy_consumable(
        910012, "consumable.heal", 1, now=next_morning + timedelta(hours=1)
    )
    assert sold_out.reason == ShopRejected.SOLD_OUT
    assert sold_out.ok is False and sold_out.crowns == crowns_after
    async with sessions() as session:
        stack = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == "consumable.heal",
            )
        )
        assert stack.quantity == 9  # 5 + 4; as recusas não entregaram nada


@pytest.mark.asyncio
async def test_equipment_purchase_and_buyback(database):
    sessions = database[1]
    character_id = await _seed(database, 910002, crowns=200)
    shop = NpcShopService(sessions, "ocaso")
    entry = next(i for i in shop_equipment("tdo") if i.slot == "Mãos")

    bought = await shop.buy_equipment(910002, entry.template_id)
    assert entry.price == 15
    assert bought.ok and bought.crowns_delta == -15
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


async def test_recipe_is_bought_once_and_learned_from_the_bag(database):
    from asterion.application.recipe_items import learn_recipe
    from asterion.domain.recipe_gate import shop_recipe_price, shop_recipes
    from asterion.infrastructure.db.models import RuneStack

    await _seed(database, 910090, crowns=5000)
    service = NpcShopService(database[1], "ocaso")
    recipe = shop_recipes("tdo")[0]
    outcome = await service.buy_recipe(910090, recipe.recipe_id)
    assert outcome.ok and outcome.crowns_delta == -shop_recipe_price(recipe)
    again = await service.buy_recipe(910090, recipe.recipe_id)
    assert again.reason is ShopRejected.ALREADY_KNOWN
    async with database[1]() as session:
        stack_id = await session.scalar(select(RuneStack.id))
    assert await learn_recipe(database[1], "ocaso", 910090, stack_id) == recipe.name
    assert recipe.recipe_id in (await service.view(910090)).owned_recipes


@pytest.mark.asyncio
async def test_material_purchase_respects_daily_limit_and_crowns(database):
    await _seed(database, 910090, crowns=300)
    shop = NpcShopService(database[1], "ocaso")
    powder = "material.tdo.fragmento_aprimoramento_i"
    bought = await shop.buy_material(910090, powder, 3, now=NOW)
    assert bought.ok and bought.crowns_delta == -120
    assert (await shop.buy_material(910090, powder, 1, now=NOW)).reason == ShopRejected.DAILY_LIMIT
    assert (await shop.view(910090, now=NOW)).materials_bought[powder] == 3
    iron = shop_materials("tdo")[0].material_id
    poor = await shop.buy_material(910090, iron, 20, now=NOW)
    assert poor.reason == ShopRejected.NOT_ENOUGH_CROWNS
    other = await shop.buy_material(910090, "material.nareth.bronze_de_marco", 1, now=NOW)
    assert other.reason == ShopRejected.UNKNOWN_ITEM


async def test_component_is_sold_once_a_day(database):
    await _seed(database, 910091, crowns=1000)
    shop = NpcShopService(database[1], "ocaso")
    alloy = shop_components("tdo")[0].material_id
    bought = await shop.buy_material(910091, alloy, 1, now=NOW)
    assert bought.ok and bought.crowns_delta == -400
    assert (await shop.buy_material(910091, alloy, 1, now=NOW)).reason == ShopRejected.DAILY_LIMIT
    assert (await shop.view(910091, now=NOW)).materials_bought[alloy] == 1
