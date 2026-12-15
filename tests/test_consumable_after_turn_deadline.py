import pytest

from asterion.domain import turn_clock
from tests.test_combat_consumable_persistence import _combat, _stack_quantity

HEAL = "consumable.heal"


@pytest.mark.asyncio
async def test_heal_after_turn_deadline_is_refused_without_burning_potion(database):
    actor = 9301
    service, view = await _combat(database, actor, {HEAL: 2}, hp=100)
    base = turn_clock.now()
    turn_clock.set_clock(lambda: base + turn_clock.TURN_SECONDS + 5)
    try:
        after = await service.action(
            actor, view.activity_id, view.combat.version, consumable_id=HEAL, target_id="player"
        )
    finally:
        turn_clock.set_clock(None)
    assert after.consumable_notice == "⏳ Consumíveis · Turno Esgotado"
    assert await _stack_quantity(database, actor, HEAL) == 2


@pytest.mark.asyncio
async def test_opening_items_with_old_screen_still_lists_and_explains(database):
    actor = 9302
    service, view = await _combat(database, actor, {HEAL: 1}, hp=100)
    stale = await service.consumable_selection(
        actor, view.activity_id, view.combat.version + 7, screen="items"
    )
    assert stale.consumable_screen == "items"
    old = await service.action(
        actor, view.activity_id, view.combat.version + 7, consumable_id=HEAL, target_id="player"
    )
    assert old.consumable_notice == "⚠️ Consumível · A tela ficou desatualizada."
    assert await _stack_quantity(database, actor, HEAL) == 1


@pytest.mark.asyncio
async def test_items_screen_renders_with_regional_protection_in_inventory(database):
    from asterion.bot.road_ui import render_road

    actor = 9303
    service, view = await _combat(
        database, actor, {HEAL: 1, "consumable.protection.nareth.iii": 1}, hp=100
    )
    items = await service.consumable_selection(
        actor, view.activity_id, view.combat.version, screen="items"
    )
    buttons = [b.text for row in render_road(items).keyboard.inline_keyboard for b in row]
    assert any(label.endswith("Poção de Cura") for label in buttons)
