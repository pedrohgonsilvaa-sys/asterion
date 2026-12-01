from uuid import uuid4

from asterion.bot.combat_ui import (
    _CONSUMABLE_CALLBACK_KEYS,
    CombatConsumableCallback,
    CombatConsumableFlowCallback,
)
from asterion.domain.combat import CombatConsumableOption
from asterion.domain.consumables import CONSUMABLE_CATALOG, UseContext

COMBAT_ITEMS = [i for i, d in CONSUMABLE_CATALOG.items() if d.use_context is UseContext.COMBAT_PVE]


def test_every_combat_consumable_has_a_unique_callback_key():
    assert [i for i in COMBAT_ITEMS if i not in _CONSUMABLE_CALLBACK_KEYS] == []
    keys = list(_CONSUMABLE_CALLBACK_KEYS.values())
    assert len(keys) == len(set(keys))


def test_every_combat_consumable_callback_fits_telegram_and_round_trips():
    for item_id in COMBAT_ITEMS:
        flow = CombatConsumableFlowCallback.for_step(
            uuid4(), 123456, "e", item_id=item_id, target_id="member_1", effect_id="e1",
            parent="items",
        ).pack()
        use = CombatConsumableCallback.for_option(
            uuid4(), 123456, CombatConsumableOption(item_id, "member_1", "e1", "x")
        ).pack()
        assert len(flow.encode()) <= 64 and len(use.encode()) <= 64
        assert CombatConsumableFlowCallback.unpack(flow).item_id == item_id
        assert CombatConsumableCallback.unpack(use).item_id == item_id
