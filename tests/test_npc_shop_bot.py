"""Tela e handlers da loja de Sila (Refúgio do Ocaso)."""

from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram.types import Chat, Message
from sqlalchemy import select

from asterion.application.npc_shop import (
    NpcShopService,
    SellableEquipment,
    SellableStack,
    ShopView,
)
from asterion.bot import npc_shop_handlers, npc_shop_ui, refuge_ui
from asterion.bot.creation_handlers import _caption_too_long
from asterion.bot.npc_shop_handlers import npc_shop_router
from asterion.bot.text_prompt import PROMPTS
from asterion.domain.npc_shop import (
    consumable_buyback_price,
    material_buyback_price,
    shop_equipment,
    stack_buyback_price,
)
from asterion.infrastructure.db.models import (
    ConsumableStack,
    EquipmentItem,
    MaterialStack,
    RuneStack,
)
from tests.test_npc_shop_integration import REFUGE, _seed


def _callbacks(screen):
    return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


def _view(**changes):
    values = dict(
        crowns=100,
        at_shop=True,
        owned_consumables={},
        sellable_equipment=(),
    )
    values.update(changes)
    return ShopView(**values)


def test_sila_screen_links_to_shop():
    screen = refuge_ui.render_sila()
    assert "shop:root" in _callbacks(screen)
    assert "refuge:local" in _callbacks(screen)


def test_shop_root_and_consumables_show_prices_without_daily_limit():
    root = npc_shop_ui.render_shop_root(_view())
    assert _callbacks(root)[:3] == ["shop:c", "shop:e:0:0", "shop:s:0"]
    assert "Coroas" not in root.text  # as Coroas do jogador não aparecem no balcão
    screen = npc_shop_ui.render_shop_consumables(
        _view(owned_consumables={"consumable.heal": 3}, stock={"consumable.heal": 4})
    )
    assert "7 Coroas" in screen.text
    # "N" na lista é o estoque da loja, não a quantidade possuída.
    assert "<b>Poção de Cura</b>" in screen.text
    assert "📦 <b>Quantidade</b> · <code>4</code>" in screen.text
    assert "×" not in screen.text
    assert "restantes" not in screen.text
    assert "Hoje" not in screen.text
    assert "shop:bc:consumable.heal" in _callbacks(screen)
    assert all(len(c.encode()) <= 64 for c in _callbacks(screen))


def test_consumable_buy_screen_has_description_stock_and_no_button():
    view = _view(stock={"consumable.heal": 4})
    screen = npc_shop_ui.render_shop_buy_quantity(view, "consumable.heal")
    assert "📦 <b>Quantidade</b> · <code>4</code>" in screen.text
    assert "<b>recupera 22% do seu HP Máximo</b>" in screen.text
    assert "Envie no chat" in screen.text
    assert "✅ Comprar" not in str(screen.keyboard)
    assert _callbacks(screen) == ["shop:c", "menu:back"]


def test_equipment_screen_is_paginated_with_short_callbacks():
    first = npc_shop_ui.render_shop_equipment(_view(), 0)
    assert "Página</b> · <code>1/" in first.text
    assert "shop:be:0:0" in _callbacks(first)
    assert "shop:e:1:0" in _callbacks(first)
    last = npc_shop_ui.render_shop_equipment(_view(), 99)
    assert "shop:e:" in "".join(_callbacks(last))
    assert all(len(c.encode()) <= 64 for c in _callbacks(last))


def test_sell_screen_lists_consumables_and_equipment():
    item = SellableEquipment(uuid4(), "Espada Velha", "Comum", 5, 9)
    screen = npc_shop_ui.render_shop_sell(
        _view(owned_consumables={"consumable.heal": 2}, sellable_equipment=(item,))
    )
    assert "shop:sc:consumable.heal" in _callbacks(screen)
    assert f"shop:si:{item.item_id.hex}:0" in _callbacks(screen)
    assert "Espada Velha" in screen.text
    empty = npc_shop_ui.render_shop_sell(_view())
    assert "nada que Sila compre" in empty.text


def test_sell_screen_shows_filter_type_and_confirms_single_equipment():
    item = SellableEquipment(
        uuid4(),
        "Adaga Velha",
        "Comum",
        5,
        9,
        slot="Principal",
        weapon_type_id=shop_equipment("tdo")[0].weapon_type_id,
    )
    view = _view(owned_consumables={"consumable.heal": 2}, sellable_equipment=(item,))
    screen = npc_shop_ui.render_shop_sell(view)
    assert screen.text.startswith("🧾 <b>Vender</b>")
    assert "🔎 <b>Filtro</b> · <code>Todos</code>" in screen.text
    assert "🏷️ <b>Tipo</b> · <code>Consumível</code>" in screen.text
    assert "shop:s:0:1" in _callbacks(screen)

    weapons = npc_shop_ui.render_shop_sell(view, filter_index=1)
    assert "Adaga Velha" in weapons.text and "Poção" not in weapons.text
    potions = npc_shop_ui.render_shop_sell(view, filter_index=2)
    assert "Adaga Velha" not in potions.text and "Poção" in potions.text
    armor = npc_shop_ui.render_shop_sell(view, filter_index=3)
    assert "Nada desse tipo" in armor.text

    confirm = npc_shop_ui.render_shop_sell_equipment(view, item.item_id.hex, 1)
    assert "📦 <b>Quantidade</b> · <code>1</code>" in confirm.text
    assert "✅ Vender" not in str(confirm.keyboard)
    assert "<i>Envie no chat a quantidade que deseja vender." in confirm.text
    assert "shop:s:0:1" in _callbacks(confirm)


def _sword_index() -> int:
    entries = shop_equipment("tdo")
    return next(i for i, entry in enumerate(entries) if entry.display_name == "Espada do Ocaso")


def test_equipment_detail_matches_molde_lines():
    # Molde §6: atributos com "⚔️ ATQ" (nunca ATK), Tipo com o nome da arma, Grau e Raridade.
    index = _sword_index()
    screen = npc_shop_ui.render_shop_equipment_detail(
        _view(equipment_day=date(2026, 12, 12)), index
    )
    text = screen.text
    assert text.splitlines()[0] == "⚪️ <b>Espada do Ocaso</b>"
    assert "<b>ATQ</b> · <code>+" in text
    assert "ATK" not in text
    assert "🏷️ <b>Tipo</b> · <code>Espada</code>" in text
    assert "✨ <b>Grau</b> · <code>I</code>" in text
    assert "⚪️ <b>Raridade</b> · Comum" in text
    assert "🪙 <b>Preço</b> · <code>50 Coroas</code>" in text
    assert "Possui" not in text
    assert "<i>Aço reto, com o peso bem dividido" in text
    assert "Envie no chat" in text
    assert "✅ Comprar" not in str(screen.keyboard)


def test_speech_lines_are_italic_on_quantity_screens_as_in_molde():
    buy = npc_shop_ui.render_shop_buy_quantity(_view(), "consumable.heal")
    assert "— Uma fecha um corte." in buy.text
    assert "<i>— Uma" not in buy.text
    sell = npc_shop_ui.render_shop_sell_quantity(
        _view(owned_consumables={"consumable.heal": 2}), "consumable.heal"
    )
    assert "quantas vai deixar comigo?" in sell.text
    assert "📦 <b>Quantidade</b> · <code>2</code>" in sell.text
    assert sell.text.rstrip().endswith("a venda é feita.</i>")
    assert _callbacks(sell) == ["shop:s:0", "menu:back"]


def test_antidote_and_purification_use_the_inventory_description():
    antidote = npc_shop_ui.render_shop_buy_quantity(_view(), "consumable.antidote.tdo.i")
    assert "<i>Um preparo amargo" in antidote.text
    purification = npc_shop_ui.render_shop_buy_quantity(_view(), "consumable.purification")
    assert "<i>Uma essência clara" in purification.text


def test_equipment_payload_is_fixed_within_the_day():
    from asterion.application.npc_shop import shop_equipment_payload

    # Semente = modelo + dia do jogo: nunca muda dentro do mesmo dia (não sorteia a cada tela).
    day = date(2026, 12, 12)
    for entry in shop_equipment("tdo"):
        assert shop_equipment_payload(entry, "tdo", day) == shop_equipment_payload(
            entry, "tdo", day
        )


def test_shop_root_outside_refuge_shows_notice():
    screen = npc_shop_ui.render_shop_root(
        _view(at_shop=False), npc_shop_ui.REJECTION_TEXT["location_required"]
    )
    assert "refúgio da Região" in screen.text


def _query(data: str, actor: int):
    return SimpleNamespace(
        data=data,
        from_user=SimpleNamespace(id=actor),
        message=Message.model_construct(
            message_id=1, chat=Chat.model_construct(id=actor, type="private")
        ),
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
        await handler(_query("shop:bb:consumable.heal:1", 920001))
    over = _query("shop:bb:consumable.heal:1", 920001)
    await handler(over)
    assert "Limite diário" in over.answer.await_args.args[0]
    screen = presented.await_args.args[1]
    assert "restantes" not in screen.text

    # Com mais de 1 unidade, vender abre a quantidade (molde §8) em vez de vender.
    await handler(_query("shop:sc:consumable.heal", 920001))
    async with sessions() as session:
        stack = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == "consumable.heal",
            )
        )
        assert stack.quantity == 5
    assert "quantas vai deixar comigo" in presented.await_args.args[1].text
    await handler(_query("shop:sv:consumable.heal:1", 920001))
    async with sessions() as session:
        stack = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == "consumable.heal",
            )
        )
        assert stack.quantity == 4  # 5 compradas, 1 vendida de volta

    # Equipamento: a lista abre o detalhe; só Comprar entrega o item.
    await handler(_query("shop:be:0", 920001))
    assert "Envie no chat" in presented.await_args.args[1].text
    await handler(_query("shop:bx:0", 920001))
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
async def test_insufficient_crowns_shows_only_popup(database, presented):
    await _seed(database, 920003, crowns=0)
    handler = _handler(NpcShopService(database[1], "ocaso"))
    query = _query("shop:bb:consumable.heal:1", 920003)
    await handler(query)
    assert query.answer.await_args.args[0] == (
        "Compra recusada. Você não tem Coroas suficientes para comprar Poção de Cura."
    )
    assert query.answer.await_args.kwargs.get("show_alert") is True
    presented.assert_not_awaited()


@pytest.mark.asyncio
async def test_handler_refuses_outside_refuge(database, presented):
    sessions = database[1]
    character_id = await _seed(database, 920002, crowns=500, location="Estrada das Cinzas")
    assert REFUGE != "Estrada das Cinzas"
    handler = _handler(NpcShopService(sessions, "ocaso"))
    query = _query("shop:bb:consumable.heal:1", 920002)
    await handler(query)
    assert "refúgio da Região" in query.answer.await_args.args[0]
    assert "refúgio da Região" in presented.await_args.args[1].text
    async with sessions() as session:
        assert (
            await session.scalar(
                select(ConsumableStack).where(ConsumableStack.character_id == character_id)
            )
        ) is None


@pytest.mark.asyncio
async def test_chat_quantity_buys_at_once_and_shows_notice_on_top(database, monkeypatch):
    """Quantidade digitada no chat compra na hora e mostra "Compra realizada" no topo."""
    sessions = database[1]
    await _seed(database, 920002, crowns=5000)
    service = NpcShopService(sessions, "ocaso")
    shown = AsyncMock()
    monkeypatch.setattr(npc_shop_handlers, "show_on_prompt", shown)
    monkeypatch.setattr(npc_shop_handlers, "present", AsyncMock())
    await _handler(service)(_query("shop:bc:consumable.heal", 920002))
    prompt = PROMPTS.get(920002, "shop:bqty")
    assert prompt is not None

    chat_message = SimpleNamespace(
        text="2", from_user=SimpleNamespace(id=920002), delete=AsyncMock()
    )
    text_handler = npc_shop_router(service, {}).message.handlers[0].callback
    await text_handler(chat_message, prompt)

    screen = shown.await_args.args[2]
    assert "Confirmar Compra" in screen.text  # nada é comprado antes do toque
    confirm = screen.keyboard.inline_keyboard[0][0].callback_data
    query = _query(confirm, 920002)
    await _handler(service)(query)
    query.answer.assert_awaited_once_with(
        "Compra concluída: 2× Poção de Cura.", show_alert=True
    )
    async with sessions() as session:
        stack = await session.scalar(
            select(ConsumableStack).where(ConsumableStack.consumable_id == "consumable.heal")
        )
        assert stack.quantity == 2
    assert PROMPTS.get(920002, "shop:bqty") is None


@pytest.mark.asyncio
async def test_chat_quantity_sells_at_once_and_shows_notice_on_top(database, monkeypatch):
    """Sem botão Vender: o número digitado no chat vende na hora."""
    sessions = database[1]
    await _seed(database, 920003, crowns=5000)
    service = NpcShopService(sessions, "ocaso")
    shown = AsyncMock()
    monkeypatch.setattr(npc_shop_handlers, "show_on_prompt", shown)
    monkeypatch.setattr(npc_shop_handlers, "present", AsyncMock())
    handler = _handler(service)
    await handler(_query("shop:bb:consumable.heal:3", 920003))
    await handler(_query("shop:sc:consumable.heal", 920003))
    prompt = PROMPTS.get(920003, "shop:sqty")
    assert prompt is not None

    chat_message = SimpleNamespace(
        text="2", from_user=SimpleNamespace(id=920003), delete=AsyncMock()
    )
    text_handler = npc_shop_router(service, {}).message.handlers[1].callback
    await text_handler(chat_message, prompt)

    assert shown.await_args.args[2].text.startswith("✅ Item vendido com sucesso.")
    view = await service.view(920003)
    assert view.owned_consumables["consumable.heal"] == 1
    assert PROMPTS.get(920003, "shop:sqty") is None


@pytest.mark.asyncio
async def test_chat_quantity_buys_equipment_up_to_the_stock_of_three(database, monkeypatch):
    sessions = database[1]
    character_id = await _seed(database, 920004, crowns=5000)
    service = NpcShopService(sessions, "ocaso")
    shown = AsyncMock()
    monkeypatch.setattr(npc_shop_handlers, "show_on_prompt", shown)
    monkeypatch.setattr(npc_shop_handlers, "present", AsyncMock())
    template = shop_equipment("tdo")[0].template_id
    text_handler = npc_shop_router(service, {}).message.handlers[0].callback

    async def typed(text):
        await _handler(service)(_query("shop:be:0:0", 920004))
        PROMPTS.get(920004, "shop:bqty")
        message = SimpleNamespace(
            text=text, from_user=SimpleNamespace(id=920004), delete=AsyncMock()
        )
        await text_handler(message, PROMPTS.get(920004, "shop:bqty"))
        confirm = shown.await_args.args[2].keyboard.inline_keyboard[0][0].callback_data
        query = _query(confirm, 920004)
        await _handler(service)(query)
        return query.answer.await_args.args[0]

    assert "Estoque insuficiente" in await typed("4")
    assert (await typed("3")).startswith("Compra concluída: 3×")
    assert "esgotado" in await typed("1")
    view = await service.view(920004)
    assert view.stock[template] == 0
    async with sessions() as session:
        items = (
            await session.scalars(
                select(EquipmentItem).where(EquipmentItem.character_id == character_id)
            )
        ).all()
    assert len(items) == 3
    PROMPTS.close(920004)


@pytest.mark.asyncio
async def test_single_equipment_is_sold_by_typing_one(database, monkeypatch):
    sessions = database[1]
    await _seed(database, 920005, crowns=5000)
    service = NpcShopService(sessions, "ocaso")
    shown = AsyncMock()
    monkeypatch.setattr(npc_shop_handlers, "show_on_prompt", shown)
    monkeypatch.setattr(npc_shop_handlers, "present", AsyncMock())
    assert (await service.buy_equipment(920005, shop_equipment("tdo")[0].template_id)).ok
    item = (await service.view(920005)).sellable_equipment[0]
    text_handler = npc_shop_router(service, {}).message.handlers[1].callback

    async def typed(text):
        await _handler(service)(_query(f"shop:si:{item.item_id.hex}:0", 920005))
        message = SimpleNamespace(
            text=text, from_user=SimpleNamespace(id=920005), delete=AsyncMock()
        )
        await text_handler(message, PROMPTS.get(920005, "shop:sqty"))
        return shown.await_args.args[2].text

    assert "Quantidade inválida" in await typed("2")
    assert (await typed("1")).startswith("✅ Item vendido com sucesso.")
    assert (await service.view(920005)).sellable_equipment == ()
    PROMPTS.close(920005)


def test_sell_screen_pages_by_eight_and_fits_the_photo_caption():
    items = tuple(
        SellableEquipment(uuid4(), entry.display_name, "Comum", 5, 87, slot=entry.slot)
        for entry in shop_equipment("tdo")[:8]
    )
    view = _view(owned_consumables={"consumable.heal": 2}, sellable_equipment=items)
    first = npc_shop_ui.render_shop_sell(view)
    second = npc_shop_ui.render_shop_sell(view, 1)
    # A Poção ocupa uma das 8 vagas da primeira página.
    assert first.text.count("<b>Tipo</b>") == 8
    assert second.text.count("<b>Tipo</b>") == 1
    assert "shop:s:1:0" in _callbacks(first)
    assert not _caption_too_long(first)
    assert "— " not in first.text  # a lista tem só a descrição, sem fala


def test_sale_prices_follow_the_approved_table():
    assert consumable_buyback_price("consumable.heal") == 2
    assert stack_buyback_price("Brasa", "Rara", 1) == 11
    assert stack_buyback_price("Fio Cinéreo", "Raro", 1) == 5
    assert material_buyback_price("material.tdo.ferro_de_fuligem") == 1
    assert material_buyback_price("material.tdo.nucleo_vigia_partido") is None


@pytest.mark.asyncio
async def test_unbound_stacks_sell_by_chat_and_bound_ones_stay_out(database, monkeypatch):
    sessions = database[1]
    character_id = await _seed(database, 920006, crowns=0)
    async with sessions.begin() as session:
        for material, bound in (
            ("material.tdo.ferro_de_fuligem", False),
            ("material.tdo.couro_escoriado", True),
        ):
            session.add(
                MaterialStack(
                    character_id=character_id, material_id=material, quantity=5, bound=bound
                )
            )
        session.add(
            RuneStack(
                character_id=character_id, family="Brasa", rarity="Rara", grade=1,
                potency="2.00 p.p.", quantity=2, bound=False,
            )
        )  # fmt: skip
    service = NpcShopService(sessions, "ocaso")
    view = await service.view(920006)
    assert sorted(stack.price for stack in view.sellable_stacks) == [1, 11]
    screen = npc_shop_ui.render_shop_sell(view, filter_index=3)
    assert screen.text.count("<b>Tipo</b>") == 1
    assert "shop:s:0:6" in _callbacks(screen)
    assert not _caption_too_long(screen)

    shown = AsyncMock()
    monkeypatch.setattr(npc_shop_handlers, "show_on_prompt", shown)
    monkeypatch.setattr(npc_shop_handlers, "present", AsyncMock())
    ore = next(stack for stack in view.sellable_stacks if stack.kind == "material")
    text_handler = npc_shop_router(service, {}).message.handlers[1].callback

    async def typed(text):
        await _handler(service)(_query(f"shop:sk:{ore.stack_id.hex}:0", 920006))
        message = SimpleNamespace(
            text=text, from_user=SimpleNamespace(id=920006), delete=AsyncMock()
        )
        await text_handler(message, PROMPTS.get(920006, "shop:sqty"))
        return shown.await_args.args[2].text

    assert "Quantidade inválida" in await typed("6")
    assert (await typed("5")).startswith("✅ Item vendido com sucesso.")
    view = await service.view(920006)
    assert view.crowns == 5
    assert [stack.kind for stack in view.sellable_stacks] == ["rune"]
    PROMPTS.close(920006)


def test_sell_list_hides_recipe_prefix_and_offers_selection():
    stack = SellableStack(
        uuid4(), "rune", "Receita: Guarda da Raiz Tensa", 1, 18,
        {"family": "rcp:x", "rarity": "Raro", "grade": 1},
    )  # fmt: skip
    view = _view(sellable_stacks=(stack,))
    normal = npc_shop_ui.render_shop_sell(view)
    assert "Receita:" not in normal.text and "Guarda da Raiz Tensa" in normal.text
    assert "shop:sn:0:0" in _callbacks(normal)
    assert "shop:sx:0:0" not in _callbacks(normal)

    selecting = npc_shop_ui.render_shop_sell(view, selected={("s", stack.stack_id.hex)})
    assert "✅🔷 <b>Guarda da Raiz Tensa</b>" in selecting.text
    assert "Sila não faz reembolso" in selecting.text
    assert {"shop:s:0:0", "shop:sx:0:0", "shop:sm:0:1"} <= set(_callbacks(selecting))
    empty = npc_shop_ui.render_shop_sell(view, selected=set())
    assert "⬜🔷" in empty.text
    assert all(len(c.encode()) <= 64 for c in _callbacks(selecting))


@pytest.mark.asyncio
async def test_batch_sale_sells_every_unit_and_skips_protected_items(database, presented):
    sessions = database[1]
    character_id = await _seed(database, 920007, crowns=5000)
    service = NpcShopService(sessions, "ocaso")
    swords = shop_equipment("tdo")[0].template_id
    assert (await service.buy_equipment(920007, swords, 3)).ok
    async with sessions.begin() as session:
        items = (
            await session.scalars(
                select(EquipmentItem).where(EquipmentItem.character_id == character_id)
            )
        ).all()
        items[0].payload = {**items[0].payload, "favorite": True}
        items[1].payload = {**items[1].payload, "enhancement": 1}
        session.add(
            MaterialStack(
                character_id=character_id, material_id="material.tdo.ferro_de_fuligem",
                quantity=40, bound=False,
            )
        )  # fmt: skip
    view = await service.view(920007)
    assert len(view.sellable_equipment) == 1
    before = view.crowns
    plain = view.sellable_equipment[0]
    ore = view.sellable_stacks[0]

    handler = _handler(service)
    await handler(_query("shop:sn:0:0", 920007))
    await handler(_query(f"shop:t:e:{plain.item_id.hex}:0:0", 920007))
    await handler(_query(f"shop:t:s:{ore.stack_id.hex}:0:3", 920007))
    # Favoritado não vende, mesmo que alguém force o botão.
    await handler(_query(f"shop:t:e:{items[0].id.hex}:0:0", 920007))
    confirm = _query("shop:sx:0:0", 920007)
    await handler(confirm)
    # 1 equipamento + 40 unidades de Material: o aviso conta unidades, não cliques.
    assert confirm.answer.await_args.args[0].startswith("Venda Concluída. 41 itens vendidos por ")
    view = await service.view(920007)
    assert view.crowns == before + plain.price + 40
    assert view.sellable_stacks == () and view.sellable_equipment == ()
    async with sessions() as session:
        left = await session.scalars(
            select(EquipmentItem).where(EquipmentItem.character_id == character_id)
        )
        assert len(left.all()) == 2

    # Depois de vender, o mesmo Confirmar (mensagem velha) não vende nada.
    again = _query("shop:sx:0:0", 920007)
    await handler(again)
    assert "seleção recomeçou" in again.answer.await_args.args[0]
