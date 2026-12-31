"""Fase 7: fabricar uma peça de set de Masmorra e uma do Véu, com a Receita aprendida."""

import pytest

from asterion.domain.item_passives import set_of
from asterion.domain.professions import (
    DUNGEON_SET_RECIPES,
    RECIPE_BY_ID,
    VEU_RECIPES,
    recipe_materials,
)
from asterion.infrastructure.db.models import EquipmentItem, Unlock
from tests.test_oficios_etapa3 import _artisan, _craft, _rows
from tests.test_professions_crafting_integration import _add_materials


@pytest.mark.parametrize(
    ("actor", "recipe_id", "set_key"),
    [
        (997001, DUNGEON_SET_RECIPES["cripta"][0], "cripta"),
        (997002, VEU_RECIPES[1][0], "veu"),
    ],
)
@pytest.mark.asyncio
async def test_set_and_veil_pieces_can_be_crafted(database, actor, recipe_id, set_key):
    recipe = RECIPE_BY_ID[recipe_id]
    second = "jeweler" if recipe.profession_id != "jeweler" else "blacksmith"
    service, character_id = await _artisan(
        database, actor, recipe.profession_id, 30, second=second
    )
    await _add_materials(
        database, character_id, {m.material_id: 500 for m in recipe_materials(recipe, 60)}
    )
    locked = await service.recipe(actor, recipe_id)
    assert locked is None or not locked.available
    async with database[1].begin() as session:
        session.add(Unlock(character_id=character_id, unlock_id=recipe.unlock_id))
    result = await _craft(service, actor, recipe_id)
    assert result is not None
    (item,) = await _rows(database, EquipmentItem, character_id)
    assert set_of(item.payload["template_id"]) == set_key, item.payload


def test_every_set_piece_has_its_screens():
    """Toda peça de set abre a descrição e a linha de origem, em todas as Receitas."""
    from asterion.bot.professions_ui import _own_description
    from asterion.domain.item_descriptions import equipment_description
    from asterion.domain.regional_equipment import CONTENT_TEMPLATES

    for pieces in CONTENT_TEMPLATES.values():
        for piece in pieces:
            assert equipment_description(piece.display_name, piece.template_id), piece
    for ids in (*DUNGEON_SET_RECIPES.values(), *VEU_RECIPES.values()):
        for recipe_id in ids:
            _own_description(RECIPE_BY_ID[recipe_id])
