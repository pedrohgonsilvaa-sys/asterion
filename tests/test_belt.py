"""Cinto de frascos: montagem, reposição, gasto e regras entre jogadores (spec v0.2.0 §1)."""

from decimal import Decimal
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application.belt import (
    FLASK_ACTION,
    BeltEntry,
    BeltError,
    BeltService,
    BeltView,
    flask_choice,
    ready_belt,
    refill_belts,
    spend_used,
)
from asterion.application.inventory import InventoryService
from asterion.application.world import WorldService
from asterion.bot.belt_handlers import belt_router
from asterion.bot.belt_ui import PAGE_SIZE, render_belt
from asterion.bot.item_lines import level_line, level_suffix
from asterion.bot.world_handlers import world_router
from asterion.domain.combat import (
    CONSUMABLE_ACTION,
    choice_state,
    combat_consumable_options,
    consumables_used,
    resolve_simultaneous_round,
)
from asterion.domain.consumables import CONSUMABLE_CATALOG, definition, usable_at
from asterion.domain.item_descriptions import consumable_text
from asterion.infrastructure.db.models import Character, ConsumableStack, GameActivity
from tests.test_creation_ui import callback_update
from tests.test_road_integration import _seed_road

HEAL = "consumable.heal"
HEAL_II = "consumable.heal.vde.ii"
PURE = "consumable.purification"
ACTOR = 991001


async def _setup(database, items, *, level=1, slots=3):
    await _seed_road(database, actor=ACTOR)
    _, sessions = database
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == ACTOR))
        character.level, character.belt_slots = level, slots
        for row in await session.scalars(
            select(ConsumableStack).where(ConsumableStack.character_id == character.id)
        ):
            await session.delete(row)
        await session.flush()
        for item_id, quantity in items.items():
            session.add(
                ConsumableStack(
                    character_id=character.id, consumable_id=item_id, quantity=quantity
                )
            )
        return BeltService(sessions, character.server_id), character.id


async def _stock(database, character_id):
    async with database[1]() as session:
        rows = await session.scalars(
            select(ConsumableStack).where(ConsumableStack.character_id == character_id)
        )
        return {row.consumable_id: (row.belt_quantity, row.quantity) for row in rows}


def _activity(character_id, status="active"):
    return GameActivity(
        id=uuid4(),
        character_id=character_id,
        content_id="teste",
        status=status,
        ruleset_version="teste",
    )


async def test_ten_heals_come_back_from_the_bag_after_the_fight(database):
    """O exemplo da spec: cinto 10 + bolsa 20; usa 10; depois da luta, cinto 10 e bolsa 10."""
    belt, character_id = await _setup(database, {HEAL: 30}, slots=10)
    view = await belt.change(ACTOR, HEAL, 10)
    assert (view.used, view.slots, view.loaded) == (10, 10, 10)
    assert await _stock(database, character_id) == {HEAL: (10, 20)}
    _, sessions = database
    async with sessions.begin() as session:
        activity = _activity(character_id)
        session.add(activity)
    async with sessions.begin() as session:
        row = await session.scalar(select(ConsumableStack))
        row.belt_quantity = 0
    assert await _stock(database, character_id) == {HEAL: (0, 20)}, "nada volta no meio da luta"
    async with sessions.begin() as session:
        (await session.get(GameActivity, activity.id)).status = "completed"
    assert await _stock(database, character_id) == {HEAL: (10, 10)}


async def test_missing_flasks_leave_the_slot_empty_and_warn(database):
    belt, character_id = await _setup(database, {HEAL: 1, PURE: 5})
    view = await belt.change(ACTOR, HEAL, 3)
    assert await _stock(database, character_id) == {HEAL: (1, 0), PURE: (0, 5)}
    assert "⚠️ Faltam 2 deste item." in render_belt(view).text


async def test_belt_respects_slots_level_and_fights(database):
    belt, character_id = await _setup(database, {HEAL: 5, HEAL_II: 5})
    await belt.change(ACTOR, HEAL, 3)
    with pytest.raises(BeltError) as full:
        await belt.change(ACTOR, HEAL, 4)
    assert full.value.code == "full"
    await belt.change(ACTOR, HEAL, 1)
    assert await _stock(database, character_id) == {HEAL: (1, 4), HEAL_II: (0, 5)}
    with pytest.raises(BeltError) as level:
        await belt.change(ACTOR, HEAL_II, 1)
    assert level.value.code == "level"
    async with database[1].begin() as session:
        session.add(_activity(character_id))
    with pytest.raises(BeltError) as locked:
        await belt.change(ACTOR, HEAL, 2)
    assert locked.value.code == "locked"


async def test_who_never_set_the_belt_starts_with_the_best_heals(database):
    belt, character_id = await _setup(database, {HEAL: 5, HEAL_II: 2}, level=11)
    _, sessions = database
    async with sessions.begin() as session:
        session.add(_activity(character_id))
    assert await _stock(database, character_id) == {HEAL: (1, 4), HEAL_II: (2, 0)}
    assert not (await belt.view(ACTOR)).configured
    # Sair e entrar de novo na mesma luta não enche o cinto outra vez.
    async with sessions.begin() as session:
        for row in await session.scalars(select(ConsumableStack)):
            row.belt_quantity = 0
        await session.flush()
        await ready_belt(session, character_id)
    assert (await _stock(database, character_id))[HEAL] == (0, 4)


async def test_rollback_does_not_refill(database):
    belt, character_id = await _setup(database, {HEAL: 9})
    await belt.change(ACTOR, HEAL, 3)
    _, sessions = database
    activity = _activity(character_id)
    async with sessions.begin() as session:
        session.add(activity)
        row = await session.scalar(select(ConsumableStack))
        row.belt_quantity = 1
    async with sessions() as session:
        (await session.get(GameActivity, activity.id)).status = "completed"
        await session.flush()
        await session.rollback()
        await session.commit()
    assert await _stock(database, character_id) == {HEAL: (1, 6)}
    async with sessions.begin() as session:
        await refill_belts(session, (character_id,))
    assert await _stock(database, character_id) == {HEAL: (3, 4)}


# ------------------------------------------------------------ entre jogadores


def _duel():
    from tests.test_combat_1x1_hud import _pvp

    return _pvp()


def _hurt(combat, key):
    combat.fighters[key].hp = combat.fighters[key].stats.hp / 4
    return combat


def test_pvp_heal_is_worth_half_and_more_than_one_is_allowed():
    combat = _duel()
    keys = list(combat.fighters)
    for key in keys:
        _hurt(combat, key)
    me, other = keys
    before = combat.fighters[me].hp
    options = combat_consumable_options(choice_state(combat, me), (HEAL,), actor_key=me)
    assert [row.item_id for row in options] == [HEAL]
    after = resolve_simultaneous_round(
        combat, {me: (f"{CONSUMABLE_ACTION}{HEAL}", me, None), other: ("defend", None)}
    )
    healed = next(e.healed for e in after.events if e.action == f"{CONSUMABLE_ACTION}{HEAL}")
    hp = combat.fighters[me].stats.hp
    assert after.fighters[me].hp > before
    assert abs(healed - hp * Decimal("0.11")) <= 2
    assert consumables_used(after, me) == 1
    # Só o limite de 3 frascos: depois da recarga, outra cura vale.
    later = resolve_simultaneous_round(after, {me: ("defend", None), other: ("defend", None)})
    later = resolve_simultaneous_round(later, {me: ("defend", None), other: ("defend", None)})
    _hurt(later, me)
    assert combat_consumable_options(choice_state(later, me), (HEAL,), actor_key=me)


async def test_pvp_flask_is_spent_only_when_used(database):
    belt, character_id = await _setup(database, {HEAL: 4})
    await belt.change(ACTOR, HEAL, 3)
    combat = _duel()
    me, other = list(combat.fighters)
    _, sessions = database
    async with sessions.begin() as session:
        preview = choice_state(_hurt(combat, me), me)
        choice = await flask_choice(session, character_id, preview, me, "c0")
        assert choice == (f"{CONSUMABLE_ACTION}{HEAL}", me, None)
        assert await flask_choice(session, character_id, preview, me, "c9") is None
        after = resolve_simultaneous_round(combat, {me: choice, other: ("defend", None)})
        await spend_used(session, character_id, me, after.events[len(combat.events) :])
        await spend_used(session, character_id, other, after.events[len(combat.events) :])
    assert await _stock(database, character_id) == {HEAL: (2, 1)}
    assert FLASK_ACTION > 20, "não pode colidir com o índice de uma Arte"


# ------------------------------------------------------------ nível e textos


def test_flask_strength_and_level_follow_the_region():
    assert [
        (definition(item).heal_fraction, definition(item).required_level)
        for item in (HEAL, HEAL_II, "consumable.heal.confins.vi")
    ] == [(Decimal("0.22"), 1), (Decimal("0.24"), 11), (Decimal("0.32"), 51)]
    assert not usable_at(HEAL_II, 10) and usable_at(HEAL_II, 11)
    assert "recupera 24% do seu HP Máximo" in consumable_text(HEAL_II)


def test_level_line_warns_who_is_below():
    assert level_line(21, 30) == level_line(21) == "📈 <b>Nível</b> · <code>21</code>"
    assert level_line(21, 20) == "📈 <b>Nível</b> · <code>21</code>"
    assert level_line(None, 20) is None
    assert level_suffix(definition(HEAL_II).name) == " · Nv.11"
    assert level_suffix("Ferro de Fuligem") == ""


def test_belt_screen_pages_and_fits_telegram():
    entries = tuple(
        BeltEntry(item.id, item.name, item.grade, item.required_level, 1, 2, 5)
        for item in CONSUMABLE_CATALOG.values()
        if item.belt_item
    )
    view = BeltView(10, 1, True, False, entries)
    first = render_belt(view)
    pages = -(-len(entries) // PAGE_SIZE)
    assert f"📄 <b>Página</b> · <code>1/{pages}</code>" in first.text
    for page in range(pages):
        screen = render_belt(view, page)
        assert len(screen.text) <= 4096
        for row in screen.keyboard.inline_keyboard:
            assert all(len(button.callback_data.encode()) <= 64 for button in row)
    shown = "".join(render_belt(view, n).text for n in range(pages))
    assert "📈 <b>Nível</b> · <code>11</code>" in shown


def test_belt_row_and_the_counts_of_each_flask():
    entries = (
        BeltEntry(HEAL, "Poção de Cura", 1, 1, 2, 2, 5),
        BeltEntry(PURE, definition(PURE).name, 1, 1, 0, 1, 0),
    )
    screen = render_belt(BeltView(3, 1, True, False, entries))
    assert "👝 <b>Cinto de Frascos</b>" in screen.text and "🧪 <b>Cinto" not in screen.text
    assert "🗳️ <b>Espaços</b> · <code>3/3</code>" in screen.text
    assert "🎒 <b>Cinto</b> · <code>2/2</code>" in screen.text
    assert "📦 <b>Inventário</b> · <code>5</code>" in screen.text
    assert "⚠️ Falta 1 deste item." in screen.text
    assert "olsa" not in screen.text and "➕" not in screen.text
    first = screen.keyboard.inline_keyboard[0]
    assert [button.text for button in first] == ["#1 ❤️\u200d🩹", "➕", "➖"]
    index = list(CONSUMABLE_CATALOG).index(HEAL)
    assert first[0].callback_data == f"belt:item:{index}:0"


async def test_flask_opened_from_the_belt_returns_to_the_belt(database):
    belt, _ = await _setup(database, {HEAL: 5})
    inventory = InventoryService(database[1], belt.server_id)
    dispatcher, telegram = Dispatcher(disable_fsm=True), Bot("1:test")
    telegram.session.make_request = AsyncMock(return_value=True)
    dispatcher.include_router(belt_router(belt, {}))
    dispatcher.include_router(
        world_router(WorldService(database[1], belt.server_id), {}, inventory=inventory)
    )
    index = list(CONSUMABLE_CATALOG).index(HEAL)
    await dispatcher.feed_raw_update(
        telegram, callback_update(f"belt:item:{index}:1", update_id=1, actor=ACTOR)
    )
    detail = telegram.session.make_request.call_args.args[1]
    assert "Poção de Cura" in detail.text
    rows = detail.reply_markup.inline_keyboard
    assert [b.callback_data for row in rows for b in row] == ["belt:root:1", "menu:back"]


async def test_belt_buttons_change_the_belt(database):
    belt, character_id = await _setup(database, {HEAL: 5})
    dispatcher, telegram = Dispatcher(disable_fsm=True), Bot("1:test")
    telegram.session.make_request = AsyncMock(return_value=True)
    dispatcher.include_router(belt_router(belt, {}))
    index = list(CONSUMABLE_CATALOG).index(HEAL)
    for number, data in enumerate(("belt:root", f"belt:set:{index}:2:0", "belt:fill"), 1):
        await dispatcher.feed_raw_update(
            telegram, callback_update(data, update_id=number, actor=ACTOR)
        )
    assert await _stock(database, character_id) == {HEAL: (2, 3)}
