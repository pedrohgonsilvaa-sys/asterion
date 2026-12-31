from asterion.application.recipe_research import research_material
from asterion.domain.npc_shop import REGION_ORDER, stack_buyback_price
from asterion.domain.professions import PROFESSION_IDS
from asterion.domain.recipe_gate import (
    RESEARCH_CHANCE,
    drop_pool,
    pick_tier,
    research_price,
    research_tier,
)
from asterion.domain.recipe_items import recipe_item_payload


def test_research_odds_and_prices():
    assert sum(RESEARCH_CHANCE.values()) == 100
    assert [research_tier(draw) for draw in (0, 40, 85, 99)] == [
        "Comum",
        "Raro",
        "Épico",
        "Lendário",
    ]
    assert [research_price(key) for key in REGION_ORDER] == [30, 60, 88, 114, 142, 150]


def test_tier_falls_down_then_up_and_never_to_legendary():
    assert pick_tier({"Comum": [1], "Épico": [2]}, "Raro") == "Comum"
    assert pick_tier({"Épico": [2]}, "Comum") == "Épico"
    assert pick_tier({"Lendário": [3]}, "Comum") is None
    assert pick_tier({"Lendário": [3]}, "Lendário") == "Lendário"


def test_every_profession_has_a_material_in_every_grade():
    for profession_id in PROFESSION_IDS:
        for grade in range(1, 7):
            assert research_material(profession_id, grade)


def test_shop_does_not_buy_back_epic_or_better():
    for tier, buys in (("Raro", True), ("Épico", False)):
        recipe = next(r for r in drop_pool("tdo", tier) if r.output_kind == "equipment")
        payload = recipe_item_payload(recipe.recipe_id)
        price = stack_buyback_price(payload["family"], payload["rarity"], payload["grade"])
        assert (price is not None) is buys
