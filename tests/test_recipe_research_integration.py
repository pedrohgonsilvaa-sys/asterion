import pytest
from sqlalchemy import select

from asterion.application.recipe_research import RecipeResearchService, research_material
from asterion.infrastructure.db.models import Character, RuneStack
from tests.test_professions_crafting_integration import (
    _add_materials,
    _seed_active_professions,
    _seed_character,
    _set_profession_level,
)

pytestmark = pytest.mark.asyncio


async def test_research_charges_once_a_day_and_delivers_a_recipe(database):
    character_id = await _seed_character(database, 7001)
    await _seed_active_professions(database, 7001, "leatherworker", "artificer")
    await _set_profession_level(database, character_id, "leatherworker", 12)
    await _add_materials(database, character_id, {research_material("leatherworker", 1): 25})
    async with database() as session:
        server_id = (await session.get(Character, character_id)).server_id
    service = RecipeResearchService(database, server_id)

    assert await service.grades(7001, "leatherworker")
    first = await service.research(7001, "leatherworker", 1, draw=50)
    assert first.error is None and first.title.startswith("Receita: ")
    assert (await service.research(7001, "leatherworker", 1)).error == "daily"
    option = await service.preview(7001, "leatherworker", 1)
    assert (option.owned, option.owned_crowns) == (15, 5000 - 30)
    async with database() as session:
        bag = await session.scalars(
            select(RuneStack).where(RuneStack.character_id == character_id)
        )
        assert len(bag.all()) == 1
