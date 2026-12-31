"""Toda Receita é comprada ou achada; a loja vende só o padrão (revisão de drops, fase 1)."""

from asterion.domain.npc_shop import REGION_ORDER
from asterion.domain.professions import RECIPE_DEFINITIONS, is_mastery
from asterion.domain.recipe_gate import (
    RECIPE_DROP_CHANCE,
    drop_pool,
    knowledge_id,
    recipe_drop_tier,
    shop_recipes,
    sold_in_shop,
)
from asterion.domain.recipe_items import recipe_item_payload, recipe_item_title


def test_every_recipe_but_mastery_requires_knowledge():
    for recipe in RECIPE_DEFINITIONS:
        if recipe.creation_enabled and not is_mastery(recipe):
            assert knowledge_id(recipe), recipe.recipe_id


def test_shop_sells_only_common_equipment_and_basic_potions():
    for region in REGION_ORDER:
        recipes = shop_recipes(region)
        assert recipes
        for recipe in recipes:
            assert recipe.output_kind in ("equipment", "consumable")
            assert recipe.rarity == ("Comum" if recipe.output_kind == "equipment" else None)


def test_every_gated_recipe_can_be_bought_or_dropped():
    reachable = {r.recipe_id for region in REGION_ORDER for r in shop_recipes(region)}
    reachable |= {
        r.recipe_id
        for region in REGION_ORDER
        for tier in RECIPE_DROP_CHANCE["dungeon"]
        for r in drop_pool(region, tier)
    }
    for recipe in RECIPE_DEFINITIONS:
        if knowledge_id(recipe) == recipe.recipe_id and not recipe.unlock_id:
            assert recipe.recipe_id in reachable, recipe.recipe_id


def test_recipe_item_titles_are_unique():
    titles = [
        recipe_item_title(recipe_item_payload(recipe.recipe_id)["family"])
        for recipe in RECIPE_DEFINITIONS
        if knowledge_id(recipe) == recipe.recipe_id and not recipe.unlock_id
    ]
    assert len(titles) == len(set(titles))


def test_drop_roll_is_bounded():
    for source, chances in RECIPE_DROP_CHANCE.items():
        assert recipe_drop_tier(source, sum(chances.values())) is None
        assert recipe_drop_tier(source, 0) == next(iter(chances))
    assert recipe_drop_tier("boss", 0) is None
    assert not any(sold_in_shop(r) for r in drop_pool("tdo", "Comum"))
