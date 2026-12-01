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
