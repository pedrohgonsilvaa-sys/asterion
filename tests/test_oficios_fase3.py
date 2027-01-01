from asterion.domain.npc_shop import shop_components, shop_materials
from asterion.domain.professions import (
    MaterialRequirement,
    recipe_pxp_multiplier,
    region_core_ids,
    split_region_cores,
)


def test_pxp_floor_until_profession_twelve():
    assert recipe_pxp_multiplier(9, 1) == 20
    assert recipe_pxp_multiplier(11, 1) == 20
    assert recipe_pxp_multiplier(12, 1) == 0
    assert recipe_pxp_multiplier(3, 1) == 50


def test_elevation_accepts_any_region_core():
    spare, other, main = region_core_ids("tdo")
    line = (MaterialRequirement(main, 3),)
    split = split_region_cores(line, {spare: 1, other: 1, main: 5})
    assert [(m.material_id, m.quantity) for m in split] == [(spare, 1), (other, 1), (main, 1)]
    assert [(m.material_id, m.quantity) for m in split_region_cores(line, {})] == [(main, 3)]
    short = split_region_cores(line, {spare: 1})
    assert [(m.material_id, m.quantity) for m in short] == [(spare, 1), (main, 2)]


def test_components_sold_once_a_day_and_apart_from_materials():
    prices = {"tdo": 400, "vde": 400, "nareth": 600, "varzeas": 800, "altos": 1000,
              "confins": 1000}
    for region, price in prices.items():
        entries = shop_components(region)
        assert len(entries) == 5
        assert {(e.price, e.daily_limit) for e in entries} == {(price, 1)}
        assert not {e.material_id for e in entries} & {
            m.material_id for m in shop_materials(region)
        }
