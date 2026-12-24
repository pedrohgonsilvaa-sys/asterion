from decimal import Decimal

import pytest

from asterion.domain.equipment_modifications import RARITY_MULT, SLOT_WEIGHTS
from asterion.domain.equipment_special import (
    BOSS_SPECIAL_PITY_THRESHOLD,
    boss_special_roll,
    is_special,
    make_special,
    maybe_special_for_source,
    special_effect_value,
    special_label,
)
from asterion.domain.road import equipment_rarity, materialize_equipment


def _payload(seed: str, rarity: str = "Lendário") -> dict:
    return materialize_equipment(seed, rarity, 10, region_key=None)


@pytest.mark.parametrize("category", ["common", "uncommon", "elite"])
def test_common_uncommon_elite_never_special(category):
    for n in range(400):
        seed = f"seed-{category}-{n}"
        rarity = equipment_rarity(seed, category)
        item = maybe_special_for_source(category, rarity, _payload(seed, rarity))
        assert not is_special(item)
        assert special_label(item) is None


def test_boss_and_dungeon_legendary_become_special_but_not_other_rarities():
    for source in ("boss", "dungeon"):
        assert is_special(maybe_special_for_source(source, "Lendário", _payload("a")))
        assert not is_special(maybe_special_for_source(source, "Épico", _payload("a", "Épico")))


def test_plain_legendary_has_no_marker():
    assert special_label(_payload("x")) is None


def test_effect_value_derived_from_scale():
    for slot, weight in SLOT_WEIGHTS.items():
        assert special_effect_value(slot) == Decimal(weight) * RARITY_MULT["Lendário"]
    item = make_special(_payload("y"))
    assert item["rarity"] == "Lendário"
    assert item["special_effect_id"]
    assert special_label(item) == "Troféu de Chefe"  # Lendário sem efeito: não é "Especial"


def test_boss_pity_guarantees_special():
    pity = 0
    hits = 0
    for _ in range(BOSS_SPECIAL_PITY_THRESHOLD):
        hit, pity = boss_special_roll(99, pity)  # sorteio nunca acerta
        hits += hit
    assert hits == 1 and pity == 0
    assert boss_special_roll(0, 0) == (True, 0)
    assert boss_special_roll(50, 3) == (False, 4)
