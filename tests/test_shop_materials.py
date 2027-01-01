"""Fase 2 da revisão de drops: Materiais na loja, chances de Pó e Catalisador e dicas."""

from types import SimpleNamespace

import pytest

from asterion.application.road import _enhancement_material_loot
from asterion.bot.material_hints import material_hint
from asterion.domain.npc_shop import REGION_ORDER, material_buyback_price, shop_materials
from asterion.domain.professions import RECIPE_DEFINITIONS, recipe_materials


@pytest.mark.parametrize("region", REGION_ORDER)
def test_shop_sells_four_basics_and_the_powder(region):
    entries = shop_materials(region)
    assert [e.daily_limit for e in entries] == [20, 20, 20, 20, 3]
    assert entries[-1].price == 4 * entries[0].price
    assert "fragmento_aprimoramento" in entries[-1].material_id
    for entry in entries:
        assert not {"catalisador", "nucleo"} & set(entry.material_id.split("_"))
        # Revender nunca dá lucro.
        assert material_buyback_price(entry.material_id) < entry.price


def test_every_recipe_material_has_a_hint():
    missing = {
        requirement.material_id
        for recipe in RECIPE_DEFINITIONS
        for requirement in recipe_materials(recipe, recipe.grade * 10)
        if requirement.material_id.startswith("material.")
        and material_hint(requirement.material_id) is None
    }
    assert not missing


@pytest.mark.parametrize(
    ("category", "fragment", "catalyst"),
    [("common", 5, 0), ("uncommon", 15, 5), ("elite", 70, 100)],
)
def test_enhancement_loot_frequency(category, fragment, catalyst):
    total = 4000
    loot = [
        kind
        for n in range(total)
        for kind, *_ in _enhancement_material_loot(
            SimpleNamespace(category=category, seed=f"s{n}", enemy_level=25), False
        )
    ]
    assert loot.count("fragment") / total * 100 == pytest.approx(fragment, abs=2.5)
    assert loot.count("catalyst") / total * 100 == pytest.approx(catalyst, abs=2.5)
