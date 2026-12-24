"""Desmontagem por Região, prêmio do Véu por nível e Coroas do Desbravar."""

from types import SimpleNamespace
from uuid import UUID

import pytest

from asterion.application import road
from asterion.application.equipment_modifications import EquipmentModificationService
from asterion.domain import world_event_veu as veu
from asterion.domain.economy import ceil_crowns
from asterion.domain.engagement import REGION_SUPPLY
from asterion.domain.leveling import level_xp
from asterion.domain.npc_shop import REGION_ORDER, region_name_of_level
from asterion.domain.professions import RECIPE_DEFINITIONS, recipe_materials
from asterion.domain.regional_equipment import CONTENT_TEMPLATES, REGIONAL_TEMPLATES

SERVICE = EquipmentModificationService(None, "ocaso")


def _materials(template, level, rarity="Épico", slot="2H"):
    item = SimpleNamespace(
        id=UUID(int=7), item_name=template.display_name, slot=slot, rarity=rarity,
        item_level=level, payload={"template_id": template.template_id},
    )  # fmt: skip
    return dict(SERVICE._dismantle_materials(item))


@pytest.mark.parametrize("index", range(6))
def test_dismantling_returns_the_region_of_the_item_with_usable_ids(index):
    region, level = REGION_ORDER[index], 10 * index + 5
    supply = REGION_SUPPLY[region_name_of_level(level)]
    used = {
        material.material_id
        for recipe in RECIPE_DEFINITIONS
        if recipe.output_kind == "equipment" and recipe.grade == index + 1
        for material in recipe_materials(recipe, level)
    }
    for template in REGIONAL_TEMPLATES:
        if template.region_key != region:
            continue
        materials = _materials(template, level)
        assert sum(materials.values()) == 3 * 3 + 2 + 6
        assert materials[supply.fragment] == 6
        assert set(materials) <= used, template.template_id


def test_region_comes_from_the_item_and_grade_from_its_level():
    template = next(t for t in REGIONAL_TEMPLATES if t.region_key == "vde")
    materials = _materials(template, 25)
    assert set(materials) & set(REGION_SUPPLY["Vales dos Enforcados"].basics)
    assert "material.nareth.fragmento_aprimoramento_iii" in materials


def test_shop_and_veu_pieces_use_the_region_of_their_level():
    for key in ("veu", "vigilia", "estandarte"):
        materials = _materials(CONTENT_TEMPLATES[key][0], 45)
        assert set(materials) & set(REGION_SUPPLY["Altos Cinéreos"].basics)


@pytest.mark.parametrize(("level", "crowns", "xp"), [(5, 7, 15), (30, 22, 44), (60, 40, 80)])
def test_veu_pays_by_the_level_of_the_fighter(level, crowns, xp):
    assert veu.reward_bundle(level).crowns == crowns
    assert veu.reward_xp(level_xp(level)) == xp


@pytest.mark.parametrize(("level", "crowns"), [(30, 6), (60, 10)])
def test_exploration_combat_crowns(level, crowns):
    assert ceil_crowns(road.EXPLORATION_COMBAT_CROWNS, level) == crowns
