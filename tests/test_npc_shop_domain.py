"""Loja NPC de Sila e tabela oficial de drops (decisões de 2026-12-10, Item 3)."""

from __future__ import annotations

from collections import Counter
from datetime import UTC, date, datetime, timedelta

import pytest

from asterion.application.npc_shop import shop_equipment_payload
from asterion.domain.consumables import ConsumableFamily
from asterion.domain.drop_table import (
    EQUIPMENT_DROP_CHANCE,
    EQUIPMENT_RARITY_BANDS,
    is_special_eligible,
)
from asterion.domain.equipment_modifications import dismantle_quantities
from asterion.domain.npc_shop import (
    buyback_price,
    consumable_buyback_price,
    equipment_reference_price,
    material_buyback_price,
    material_price,
    potion_price,
    region_of_level,
    restocked,
    shop_consumable,
    shop_consumables,
    shop_equipment,
    shop_item_level,
    stock_maximum,
)
from asterion.domain.professions import (
    RECIPE_BY_ID,
    RECIPE_DEFINITIONS,
    recipe_crown_cost,
    recipe_materials,
)
from asterion.domain.road import equipment_rarity


def test_material_price_per_region():
    keys = ("tdo", "vde", "nareth", "varzeas", "altos", "confins")
    assert [material_price(k) for k in keys] == [2, 2, 3, 4, 5, 5]


def test_potion_price_and_buyback_per_region():
    keys = ("tdo", "vde", "nareth", "varzeas", "altos", "confins")
    assert [potion_price(k) for k in keys] == [7, 10, 14, 18, 22, 25]
    assert [buyback_price(potion_price(k)) for k in keys[:4]] == [2, 3, 4, 5]


def test_equipment_price_matches_decision_example():
    # R1, SW1 Comum Nv.10: materiais 5x2=10, taxa 7, ceil(1,5 x 17) = 26.
    assert equipment_reference_price("Comum", "Mãos", 10) == 26
    assert buyback_price(26) == 7


def test_first_region_shop_is_cheaper_and_buyback_is_unchanged():
    # 8ª fase: a loja do Ocaso vende a 55% da referência; as outras Regiões não mudam.
    prices = {item.slot: item.price for item in shop_equipment("tdo")}
    assert (prices["Mãos"], prices["Torso"], prices["2H"]) == (15, 28, 41)
    assert {item.slot: item.price for item in shop_equipment("vde")}["Mãos"] == 30
    for region in ("tdo", "vde", "nareth", "varzeas", "altos", "confins"):
        for item in shop_equipment(region):
            level = 10 * (1 + ("tdo", "vde", "nareth", "varzeas", "altos", "confins").index(region))
            reference = equipment_reference_price("Comum", item.slot, level)
            dismantled = dismantle_quantities(item.slot, "Comum").basics
            assert buyback_price(reference) < item.price
            assert dismantled * buyback_price(material_price(region)) < item.price


def test_crafting_and_selling_to_the_shop_never_profits():
    for recipe in RECIPE_BY_ID.values():
        if recipe.output_kind != "equipment":
            continue
        for level in range(10 * recipe.grade - 9, 10 * recipe.grade + 1):
            reference = equipment_reference_price(recipe.rarity, recipe.output_slot, level)
            if reference is None:  # Lendário e Mítico: a loja não compra.
                continue
            cost = recipe_crown_cost(recipe, level) + sum(
                item.quantity * (material_buyback_price(item.material_id) or 0)
                for item in recipe_materials(recipe, level)
            )
            assert buyback_price(reference) <= cost, (recipe.recipe_id, level)


def test_equipment_price_uses_recipe_fee_and_epic_extras():
    recipe = next(
        r
        for r in RECIPE_DEFINITIONS
        if r.output_kind == "equipment"
        and r.rarity == "Épico"
        and r.basic_materials
        and r.fixed_crown_cost is None
        and r.output_slot is not None
    )
    fee = recipe_crown_cost(recipe, 30)
    unit = material_price("nareth")
    materials = (10 + 6 * 2 + 2 * 4) * recipe.sw * unit
    expected = -(-(3 * (materials + fee)) // 2)  # ceil(1,5 x total) em inteiros

    assert equipment_reference_price("Épico", recipe.output_slot, 30) == expected


def test_legendary_and_mythic_have_no_reference_price():
    assert equipment_reference_price("Lendário", "Torso", 10) is None
    assert equipment_reference_price("Mítico", "Torso", 10) is None


def test_ocaso_sells_42_common_items_with_expected_composition():
    items = shop_equipment("tdo")
    assert len(items) == 42
    assert len({i.template_id for i in items}) == 42
    counts = Counter(i.slot for i in items)
    assert counts["Acessório"] == 3 and counts["Artefato"] == 3
    assert sum(counts[s] for s in ("Cabeça", "Torso", "Mãos", "Pés")) == 16
    assert all(i.price > 0 for i in items)


def test_stock_maximum_matches_daily_limit_proposal():
    entries = {e.consumable_id: e for e in shop_consumables("tdo")}
    assert stock_maximum(entries["consumable.heal"].family) == 5
    assert stock_maximum(entries["consumable.purification"].family) == 3


def test_restocked_same_day_changes_nothing():
    # Dia do jogo começa às 06:00 de Brasília (= 09:00 UTC). Mesmo dia: nada é reposto.
    anchor = datetime(2026, 12, 12, 13, 0, tzinfo=UTC)  # 10:00 de Brasília
    assert restocked(2, anchor, 5, anchor + timedelta(hours=5)) == (2, anchor)
    assert restocked(2, anchor, 5, anchor + timedelta(hours=10)) == (2, anchor)


def test_restocked_new_day_restores_full_stock_at_reset():
    # Compra às 10:00 de Brasília do dia 12; o reset das 06:00 do dia 13 repõe tudo.
    anchor = datetime(2026, 12, 12, 13, 0, tzinfo=UTC)
    before_reset = datetime(2026, 12, 13, 8, 59, tzinfo=UTC)  # 05:59 de Brasília
    at_reset = datetime(2026, 12, 13, 9, 0, tzinfo=UTC)  # 06:00 de Brasília
    assert restocked(0, anchor, 5, before_reset) == (0, anchor)
    assert restocked(0, anchor, 5, at_reset) == (5, at_reset)
    # Dias depois, continua no máximo (não acumula além do máximo).
    assert restocked(3, anchor, 5, at_reset + timedelta(days=3)) == (
        5,
        at_reset + timedelta(days=3),
    )


def test_ocaso_consumables_and_daily_limits():
    entries = {e.consumable_id: e for e in shop_consumables("tdo")}
    assert set(entries) == {
        "consumable.heal",
        "consumable.purification",
        "consumable.antidote.tdo.i",
        "consumable.belt.4",
    }
    belt = entries.pop("consumable.belt.4")
    assert (belt.price, belt.daily_limit) == (50, 1)
    vales = {e.consumable_id: e.price for e in shop_consumables("vde")}
    assert vales["consumable.belt.5"] == 80
    assert not any("belt" in e.consumable_id for e in shop_consumables("nareth"))
    assert all(e.price == 7 for e in entries.values())
    assert entries["consumable.heal"].daily_limit == 5
    assert entries["consumable.purification"].daily_limit == 3
    assert entries["consumable.antidote.tdo.i"].daily_limit == 3
    assert not any(e.family == ConsumableFamily.VIGOR for e in entries.values())
    assert shop_consumable("consumable.vigor.tdo.i") is None


def test_consumable_buyback_and_region_of_level():
    assert consumable_buyback_price("consumable.heal") == 2
    assert consumable_buyback_price("consumable.vigor.tdo.i") == 16
    assert [region_of_level(n) for n in (1, 10, 11, 60)] == ["tdo", "tdo", "vde", "confins"]


def test_drop_table_is_official_and_matches_equipment_rarity():
    assert dict(EQUIPMENT_DROP_CHANCE) == {"common": 10, "uncommon": 18, "elite": 40, "boss": 70}
    for category, bands in EQUIPMENT_RARITY_BANDS.items():
        assert bands[-1][0] == 100
        seen = {equipment_rarity(f"seed-{n}", category) for n in range(3000)}
        assert seen <= {rarity for _, rarity in bands}
    with pytest.raises(ValueError):
        equipment_rarity("x", "unknown")


def test_special_only_from_boss_or_dungeon():
    assert is_special_eligible("boss") and is_special_eligible("dungeon")
    assert not any(is_special_eligible(c) for c in ("common", "uncommon", "elite"))


def test_shop_piece_level_follows_character_inside_region():
    assert [shop_item_level("vde", n) for n in (1, 11, 14, 60)] == [11, 11, 14, 20]
    assert shop_item_level("vde") == 20
    low = {i.slot: i.price for i in shop_equipment("vde", 11)}
    high = {i.slot: i.price for i in shop_equipment("vde")}
    assert low["Mãos"] < high["Mãos"]
    entry = shop_equipment("vde", 11)[0]
    assert shop_equipment_payload(entry, "vde", date(2026, 12, 31), 11)["item_level"] == 11
