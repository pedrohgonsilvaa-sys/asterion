"""Progressão mais lenta: XP por nível, Vigor no XP e Chave da Masmorra (2026-12-31)."""

from types import SimpleNamespace

import pytest
from sqlalchemy import select

from asterion.application.dungeons import DungeonService
from asterion.application.inventory import InventoryService
from asterion.application.progression import consolidate_level
from asterion.application.vigor import sync_max_vigor
from asterion.bot.inventory_ui import render_material_detail
from asterion.domain.dungeon_keys import DUNGEON_KEY_ITEM_ID, dungeon_key_price
from asterion.domain.leveling import level_requirement, level_xp
from asterion.domain.vigor import vigor_scaled, vigor_xp
from asterion.infrastructure.db.models import Character, MaterialStack
from tests.test_dungeon_multiplayer import _form_matchmade_party, _seed_party

CRYPT = "dungeon.tdo.cripta_ocaso"


def test_level_requirement_is_two_and_a_half_times_the_reference():
    # 1x até o Nv.5, subindo até 2,5x no Nv.10 (v1.171).
    assert (level_requirement(1), level_requirement(59)) == (120, 2480)
    assert level_requirement(5) == level_xp(5)
    assert level_requirement(10) == 630  # 2,5x de 250, arredondado à dezena
    assert level_xp(1) == 120


def test_short_vigor_cuts_xp_to_15_percent_and_crowns_to_half():
    assert (vigor_xp(100, True), vigor_scaled(100, True)) == (15, 50)
    assert vigor_xp(100, False) == 100


def test_level_up_does_not_refill_vigor():
    character = SimpleNamespace(
        level=1, xp=level_requirement(1), hp=1, max_hp=1, vigor=2, max_vigor=1,
        vigor_regen_at=None, character_class="sentinela", race="remanescente",
    )
    sync_max_vigor(character)
    character.vigor = 2
    assert consolidate_level(character) == 1
    assert (character.level, character.xp, character.vigor) == (2, 0, 2)
    assert character.hp == character.max_hp


@pytest.mark.parametrize(("level", "price"), ((1, 10), (10, 10), (11, 18), (51, 52), (60, 52)))
def test_key_price_follows_the_character_level(level, price):
    assert dungeon_key_price(level) == price


async def _give_keys(sessions, character_id, quantity):
    async with sessions.begin() as session:
        session.add(
            MaterialStack(
                character_id=character_id,
                material_id=DUNGEON_KEY_ITEM_ID,
                quantity=quantity,
                bound=False,
            )
        )


async def _set(sessions, character_id, **values):
    async with sessions.begin() as session:
        character = await session.get(Character, character_id)
        for name, value in values.items():
            setattr(character, name, value)


@pytest.mark.key_cost
@pytest.mark.asyncio
async def test_solo_entry_needs_and_spends_one_key(database):
    sessions, (character_id,) = await _seed_party(database, (782001,))
    service = DungeonService(sessions, "ocaso")
    blocked = await service.start_solo(782001, CRYPT)
    assert (blocked.reason, blocked.run_id, blocked.vigor) == ("key", None, 100)
    await _give_keys(sessions, character_id, 1)
    entered = await service.start_solo(782001, CRYPT)
    assert entered.run_id is not None and entered.keys == 0


@pytest.mark.key_cost
@pytest.mark.asyncio
async def test_each_group_member_spends_their_own_key(database):
    actors = (782010, 782011)
    sessions, ids = await _seed_party(database, actors)
    for character_id in ids:
        await _give_keys(sessions, character_id, 2)
    await _form_matchmade_party(DungeonService(sessions, "ocaso"), actors, CRYPT)
    async with sessions() as session:
        keys = (await session.scalars(select(MaterialStack.quantity))).all()
    assert keys == [1, 1]


@pytest.mark.key_cost
@pytest.mark.asyncio
async def test_key_shop_sells_five_per_day_doubling_after_the_second(database):
    sessions, (character_id,) = await _seed_party(database, (782020,))
    service = DungeonService(sessions, "ocaso")
    assert (await service.buy_key(782020, CRYPT)).reason == "key_crowns"
    await _set(sessions, character_id, crowns=200)
    for expected in (*("key_bought",) * 5, "key_limit"):
        view = await service.buy_key(782020, CRYPT)
        assert view.reason == expected
    assert (view.keys, view.keys_bought) == (5, 5)
    async with sessions() as session:
        assert (await session.get(Character, character_id)).crowns == 200 - (10 + 10 + 20 + 40 + 80)


@pytest.mark.asyncio
async def test_key_is_a_tradeable_material_that_takes_a_slot(database):
    actor = 781990
    sessions, (character_id,) = await _seed_party(database, (actor,))
    inventory = InventoryService(sessions, "ocaso")
    before = (await inventory.category(actor, "materials")).used_slots
    await _give_keys(sessions, character_id, 2)
    view = await inventory.category(actor, "materials")
    assert view.used_slots == before + 1
    entry = next(e for e in view.entries if e.key == DUNGEON_KEY_ITEM_ID)
    assert (entry.title, entry.quantity, entry.bound) == ("Chave da Masmorra", 2, False)
    screen = render_material_detail(entry)
    buttons = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert "📥 Guardar" in buttons
