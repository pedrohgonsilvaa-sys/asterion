"""Tela e handlers da loja de Sila (Refúgio do Ocaso)."""

from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram.types import Message
from sqlalchemy import select

from asterion.application.npc_shop import NpcShopService, SellableEquipment, ShopView
from asterion.bot import npc_shop_handlers, npc_shop_ui, refuge_ui
from asterion.bot.npc_shop_handlers import npc_shop_router
from asterion.domain.npc_shop import shop_equipment
from asterion.infrastructure.db.models import ConsumableStack, EquipmentItem
from tests.test_npc_shop_integration import REFUGE, _seed


def _callbacks(screen):
    return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


def _view(**changes):
    values = dict(
        crowns=100,
        at_shop=True,
        bought_today={},
        owned_consumables={},
        sellable_equipment=(),
    )
    values.update(changes)
    return ShopView(**values)


def test_sila_screen_links_to_shop():
    screen = refuge_ui.render_sila()
    assert "shop:root" in _callbacks(screen)
    assert "refuge:local" in _callbacks(screen)


def test_shop_root_and_consumables_show_prices_and_daily_limit():
    root = npc_shop_ui.render_shop_root(_view())
    assert _callbacks(root)[:3] == ["shop:c", "shop:e:0", "shop:s:0"]
    assert "100" in root.text
    screen = npc_shop_ui.render_shop_consumables(
        _view(bought_today={"consumable.heal": 2}, owned_consumables={"consumable.heal": 3})
    )
    assert "7 Coroas" in screen.text
    assert "3/5 restantes" in screen.text
    assert "3/3 restantes" in screen.text
    assert "shop:bc:consumable.heal" in _callbacks(screen)
    assert all(len(c.encode()) <= 64 for c in _callbacks(screen))


def test_equipment_screen_is_paginated_with_short_callbacks():
    first = npc_shop_ui.render_shop_equipment(_view(), 0)
    assert "página 1/" in first.text
    assert "shop:be:0" in _callbacks(first)
    assert "shop:e:1" in _callbacks(first)
    last = npc_shop_ui.render_shop_equipment(_view(), 99)
    assert "shop:e:" in "".join(_callbacks(last))
    assert all(len(c.encode()) <= 64 for c in _callbacks(last))


def test_sell_screen_lists_consumables_and_equipment():
    item = SellableEquipment(uuid4(), "Espada Velha", "Comum", 5, 9)
    screen = npc_shop_ui.render_shop_sell(
        _view(owned_consumables={"consumable.heal": 2}, sellable_equipment=(item,))
    )
    assert "shop:sc:consumable.heal" in _callbacks(screen)
    assert f"shop:se:{item.item_id.hex}" in _callbacks(screen)
    assert "Espada Velha" in screen.text
    empty = npc_shop_ui.render_shop_sell(_view())
    assert "nada que Sila compre" in empty.text


def test_shop_root_outside_refuge_shows_notice():
    screen = npc_shop_ui.render_shop_root(
        _view(at_shop=False), npc_shop_ui.REJECTION_TEXT["location_required"]
    )
    assert "Refúgio do Ocaso" in screen.text


def _query(data: str, actor: int):
    return SimpleNamespace(
        data=data,
        from_user=SimpleNamespace(id=actor),
        message=Message.model_construct(message_id=1),
        answer=AsyncMock(),
    )


def _handler(service):
    router = npc_shop_router(service, {})
    return router.callback_query.handlers[0].callback


@pytest.fixture
def presented(monkeypatch):
    calls = AsyncMock()
    monkeypatch.setattr(npc_shop_handlers, "present", calls)
    return calls


@pytest.mark.asyncio
async def test_handler_buys_and_sells_and_enforces_daily_limit(database, presented):
    sessions = database[1]
    character_id = await _seed(database, 920001, crowns=5000)
    handler = _handler(NpcShopService(sessions, "ocaso"))

    for _ in range(5):
        await handler(_query("shop:bc:consumable.heal", 920001))
    over = _query("shop:bc:consumable.heal", 920001)
    await handler(over)
    assert "Limite diário" in over.answer.await_args.args[0]
    screen = presented.await_args.args[1]
    assert "0/5 restantes" in screen.text

    await handler(_query("shop:sc:consumable.heal", 920001))
    async with sessions() as session:
        stack = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == "consumable.heal",
            )
        )
        assert stack.quantity == 4  # 5 compradas, 1 vendida de volta

    await handler(_query("shop:be:0", 920001))
    async with sessions() as session:
        item = await session.scalar(
            select(EquipmentItem).where(EquipmentItem.character_id == character_id)
        )
        assert item is not None
        assert item.payload["template_id"] == shop_equipment("tdo")[0].template_id
    await handler(_query(f"shop:se:{item.id.hex}", 920001))
    async with sessions() as session:
        assert await session.get(EquipmentItem, item.id) is None


@pytest.mark.asyncio
async def test_handler_refuses_outside_refuge(database, presented):
    sessions = database[1]
    character_id = await _seed(database, 920002, crowns=500, location="Estrada das Cinzas")
    assert REFUGE != "Estrada das Cinzas"
    handler = _handler(NpcShopService(sessions, "ocaso"))
    query = _query("shop:bc:consumable.heal", 920002)
    await handler(query)
    assert "Refúgio do Ocaso" in query.answer.await_args.args[0]
    assert "Refúgio do Ocaso" in presented.await_args.args[1].text
    async with sessions() as session:
        assert (
            await session.scalar(
                select(ConsumableStack).where(ConsumableStack.character_id == character_id)
            )
        ) is None
