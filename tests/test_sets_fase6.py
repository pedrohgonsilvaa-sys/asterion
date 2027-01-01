from decimal import Decimal

from asterion.domain import item_passives as passives
from asterion.domain.content_sets import DUNGEON_SET_OF_FAMILY, FLAGELO_SET_OF_REGION, SETS
from asterion.domain.flagelo_catalog import TEMPLATES as FLAGELO_TEMPLATES
from asterion.domain.professions import DUNGEON_SET_RECIPES, RECIPE_BY_ID, VEU_RECIPES
from asterion.domain.recipe_items import recipe_item_payload, recipe_item_title
from asterion.domain.regional_equipment import CONTENT_TEMPLATES


def test_every_flagelo_and_dungeon_has_a_set():
    assert len(FLAGELO_SET_OF_REGION) == 6 and len(DUNGEON_SET_OF_FAMILY) == 12
    assert set(SETS) == {*FLAGELO_SET_OF_REGION.values(), *DUNGEON_SET_OF_FAMILY.values()}
    for template in FLAGELO_TEMPLATES:
        assert passives.set_of(template.template_id) == FLAGELO_SET_OF_REGION[template.region]


def test_dungeon_pieces_have_set_and_recipe():
    for key in DUNGEON_SET_OF_FAMILY.values():
        pieces = CONTENT_TEMPLATES[key]
        assert all(passives.set_of(piece.template_id) == key for piece in pieces)
        recipes = [RECIPE_BY_ID[recipe_id] for recipe_id in DUNGEON_SET_RECIPES[key]]
        assert {r.output_id for r in recipes} == {piece.template_id for piece in pieces}


def test_two_and_four_pieces_turn_the_bonus_on():
    class Piece:
        set_key, passive, rarity = "camara", None, "Lendário"

    assert passives.active_passives([Piece()]) == {}
    assert passives.active_passives([Piece()] * 2) == {"conjunto_camara_2": Decimal("0.04")}
    assert passives.active_passives([Piece()] * 4) == {
        "conjunto_camara_2": Decimal("0.04"),
        "conjunto_camara_4": Decimal("0.08"),
    }


def test_veu_has_one_recipe_per_piece_in_each_grade():
    for grade, ids in VEU_RECIPES.items():
        recipes = [RECIPE_BY_ID[recipe_id] for recipe_id in ids]
        assert len(recipes) == 42 and {r.grade for r in recipes} == {grade}
        assert {r.output_id for r in recipes} == {p.template_id for p in CONTENT_TEMPLATES["veu"]}
        assert len({recipe_item_title(recipe_item_payload(i)["family"]) for i in ids}) == 42
