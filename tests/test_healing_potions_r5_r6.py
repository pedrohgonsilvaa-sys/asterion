import pytest

from asterion.domain.consumables import ConsumableFamily
from asterion.domain.consumables import definition as consumable
from asterion.domain.professions import RECIPE_BY_ID, MaterialRequirement

CASES = (
    (
        "consumable.heal.altos.v",
        "Poção de Cura da Cinza",
        5,
        12,
        9,
        (
            MaterialRequirement("material.altos.liquen_pedreira", 3),
            MaterialRequirement("material.altos.cinza_basalto", 1),
        ),
    ),
    (
        "consumable.heal.confins.vi",
        "Poção de Cura do Limiar",
        6,
        15,
        10,
        (
            MaterialRequirement("material.confins.musgo_limiar", 3),
            MaterialRequirement("material.confins.po_referencia", 1),
        ),
    ),
)


@pytest.mark.parametrize(("item_id", "name", "grade", "level", "crowns", "materials"), CASES)
def test_r5_r6_healing_potion_recipe_resolves(item_id, name, grade, level, crowns, materials):
    item = consumable(item_id)
    assert item is not None
    assert item.family == ConsumableFamily.HEALING
    assert item.name == name and item.grade == grade
    assert item.recipe.profession_level == level
    assert item.recipe.crown_cost == crowns

    region = item_id.split(".")[2]
    recipe = RECIPE_BY_ID[f"recipe.{region}.alchemist.{item_id.removeprefix('consumable.')}"]
    assert recipe.output_id == item_id
    assert recipe.required_level == level
    assert recipe.fixed_crown_cost == crowns
    assert recipe.fixed_materials == materials
