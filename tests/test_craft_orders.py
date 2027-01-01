"""Encomendas: o que fica guardado, quem atende e o que volta (decisões de 2026-12-31)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from aiogram import Dispatcher
from sqlalchemy import select

from asterion.application.craft_orders import CraftOrderError, CraftOrderService
from asterion.bot.craft_order_handlers import craft_order_router
from asterion.bot.guilds_ui import pack
from asterion.domain.craft_orders import CATALOG, ORDER_DURATION, catalog_filter
from asterion.domain.professions import canonical_recipe, recipe_materials
from asterion.infrastructure.db.models import (
    Character,
    CharacterProfession,
    EquipmentItem,
    MaterialStack,
)
from tests.test_creation_ui import callback_update
from tests.test_equipment_modification_telegram import _telegram
from tests.test_equipment_modifications_integration import _seed

SWORD = "recipe.tdo.blacksmith.weapon_espada.comum"
IRON = "material.tdo.ferro_de_fuligem"
CLIENT, ARTISAN = 873001, 873002


@pytest.fixture(autouse=True)
def _recipes_already_known(monkeypatch):
    monkeypatch.setattr("asterion.domain.recipe_gate.needs_learning", lambda recipe: False)


async def _people(database):
    client = await _seed(database, CLIENT, crowns=1000)
    artisan = await _seed(database, ARTISAN, crowns=0)
    async with database[1].begin() as session:
        session.add(
            CharacterProfession(
                character_id=artisan, slot="primary", profession_id="blacksmith", level=30
            )
        )
    return client, artisan


async def _give(database, character_id, material_id, quantity):
    async with database[1].begin() as session:
        session.add(
            MaterialStack(
                character_id=character_id,
                material_id=material_id,
                quantity=quantity,
                bound=False,
            )
        )


async def _crowns(database, character_id) -> int:
    async with database[1]() as session:
        return (await session.get(Character, character_id)).crowns


async def _materials(database, character_id) -> dict:
    async with database[1]() as session:
        rows = await session.scalars(
            select(MaterialStack).where(
                MaterialStack.character_id == character_id, MaterialStack.quantity > 0
            )
        )
        return {row.material_id: row.quantity for row in rows.all()}


async def _code(awaitable) -> str:
    with pytest.raises(CraftOrderError) as error:
        await awaitable
    return error.value.code


async def _sword_materials(database, client):
    lines = recipe_materials(canonical_recipe(SWORD), 10)
    for line in lines:
        await _give(database, client, line.material_id, line.quantity)
    return {line.material_id: line.quantity for line in lines}


@pytest.mark.asyncio
async def test_craft_order_holds_everything_and_is_delivered_once(database):
    client, artisan = await _people(database)
    await _sword_materials(database, client)
    service = CraftOrderService(database[1], "ocaso")
    draft = await service.craft_draft(CLIENT, SWORD)
    order_id = uuid4()
    await service.publish_craft(CLIENT, order_id, SWORD, 100)
    await service.publish_craft(CLIENT, order_id, SWORD, 100)  # segundo toque

    assert await _crowns(database, client) == 900 - draft.recipe_fee
    assert await _materials(database, client) == {}
    assert await _code(service.fulfil_craft(CLIENT, order_id)) == "own"
    assert [o.order_id for o in await service.craft_requests(ARTISAN)] == [order_id]

    done = await service.fulfil_craft(ARTISAN, order_id)
    assert await _crowns(database, artisan) == done.net == 100 - done.fee
    async with database[1]() as session:
        made = (
            await session.scalars(
                select(EquipmentItem).where(EquipmentItem.character_id == client)
            )
        ).all()
    assert any(i.item_name == canonical_recipe(SWORD).output_name for i in made)
    assert await _code(service.fulfil_craft(ARTISAN, order_id)) == "unavailable"


@pytest.mark.asyncio
async def test_cancel_and_expiry_give_everything_back_and_limit_is_three(database):
    client, _ = await _people(database)
    held = await _sword_materials(database, client)
    service = CraftOrderService(database[1], "ocaso")
    first = uuid4()
    await service.publish_craft(CLIENT, first, SWORD, 100)
    await service.cancel(CLIENT, first)
    assert await _crowns(database, client) == 1000
    assert await _materials(database, client) == held

    position = next(i for i, item in enumerate(CATALOG) if item.key == IRON)
    for _ in range(3):
        await service.publish_item(CLIENT, uuid4(), position, 2, 10)
    assert await _code(service.publish_item(CLIENT, uuid4(), position, 2, 10)) == "slots"
    later = datetime.now(UTC) + ORDER_DURATION + timedelta(minutes=1)
    expired = await service.run_maintenance(now=later)
    assert len(expired) == 3
    assert await _crowns(database, client) == 1000


@pytest.mark.asyncio
async def test_item_order_moves_the_item_from_whoever_has_it(database):
    client, supplier = await _people(database)
    service = CraftOrderService(database[1], "ocaso")
    position = next(i for i, item in enumerate(CATALOG) if item.key == IRON)
    order_id = uuid4()
    await service.publish_item(CLIENT, order_id, position, 5, 50)
    assert await service.item_requests(ARTISAN) == ()
    await _give(database, supplier, IRON, 7)
    assert [o.order_id for o in await service.item_requests(ARTISAN)] == [order_id]

    (candidate,) = await service.candidates(ARTISAN, order_id)
    done = await service.fulfil_item(ARTISAN, order_id, candidate.source_id)
    assert (await _materials(database, client))[IRON] == 5
    assert (await _materials(database, supplier))[IRON] == 2
    assert await _crowns(database, supplier) == done.net
    assert await _crowns(database, client) == 950


def test_item_filters_split_by_category_and_region():
    assert len(catalog_filter("a", 0)) == len(CATALOG)
    assert all(CATALOG[i].category == "m" for i in catalog_filter("m", 0))
    assert all(CATALOG[i].region == 2 for i in catalog_filter("a", 2))


@pytest.mark.asyncio
async def test_order_screens_by_buttons(database):
    client, _ = await _people(database)
    await _sword_materials(database, client)
    service = CraftOrderService(database[1], "ocaso")
    dispatcher = Dispatcher()
    dispatcher.include_router(craft_order_router(service, {}))
    bot = _telegram()
    count = 0

    async def click(data, actor=CLIENT):
        nonlocal count
        count += 1
        assert len(data.encode("utf-8")) <= 64, data
        bot.session.make_request.reset_mock()
        await dispatcher.feed_raw_update(
            bot, callback_update(data, actor=actor, update_id=count)
        )
        sent = [call.args[1] for call in bot.session.make_request.call_args_list]
        screens = [m for m in sent if getattr(m, "reply_markup", None) is not None]
        assert screens, f"{data}: {[getattr(m, 'text', None) for m in sent]}"
        return screens[-1], sent

    for data in ("ord:root", "ord:c", "ord:cp:0:0:0", "ord:il:a:0:0", "ord:il:m:1:0"):
        screen, _ = await click(data)
        labels = [b.text for row in screen.reply_markup.inline_keyboard for b in row]
        assert "🏠 Menu Principal" in labels
    order_id = uuid4()
    recipe_index = [r.recipe_id for r in _definitions()].index(SWORD)
    await click(f"ord:pub:{pack(order_id)}:{recipe_index}:100")
    await click(f"ord:o:{pack(order_id)}")
    await click("ord:jobs:0", ARTISAN)
    await click(f"ord:j:{pack(order_id)}", ARTISAN)
    _, sent = await click(f"ord:do:{pack(order_id)}", ARTISAN)
    texts = [getattr(m, "text", "") or "" for m in sent]
    assert any("entregou sua encomenda" in t for t in texts)
    assert any(t.startswith("📜 Entregou a encomenda") for t in texts)


def _definitions():
    from asterion.domain.professions import RECIPE_DEFINITIONS

    return RECIPE_DEFINITIONS
