"""v1.4: Receita especial como item da bolsa (entregar, aprender, vender)."""

import pytest
from sqlalchemy import select

from asterion.application.inventory import InventoryService
from asterion.application.recipe_items import RecipeLearnError, grant_recipe_item, learn_recipe
from asterion.bot.inventory_ui import render_rune_detail
from asterion.domain.recipe_items import recipe_item_family
from asterion.infrastructure.db.models import Character, RuneStack, Unlock
from tests.test_road_integration import _seed_road

UNLOCK = "recipe.tdo.cripta.relicario_sem_nome"


@pytest.mark.asyncio
async def test_special_recipe_is_delivered_as_an_item_and_learned_on_use(database):
    actor, _ = await _seed_road(database, 773101)
    sessions = database[1]
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        assert await grant_recipe_item(session, character.id, UNLOCK, "teste:1") == "inventory"
        character_id = character.id
    async with sessions() as session:
        stack = await session.scalar(
            select(RuneStack).where(RuneStack.character_id == character_id)
        )
        assert stack.family == recipe_item_family(UNLOCK)
        assert await session.scalar(select(Unlock.id).where(Unlock.unlock_id == UNLOCK)) is None
        stack_id = stack.id

    inventory = InventoryService(sessions, "ocaso")
    view = await inventory.category(actor, "recipes")
    entry = view.entries[0]
    assert entry.title == "Receita: Relicário dos Sem-Nome"
    screen = render_rune_detail(entry)
    assert "🏷️ <b>Tipo</b> · <code>Receita</code>" in screen.text
    assert any(
        button.callback_data.startswith("inventory:learn:")
        for row in screen.keyboard.inline_keyboard
        for button in row
    )

    assert await learn_recipe(sessions, "ocaso", actor, stack_id) == "Relicário dos Sem-Nome"
    async with sessions() as session:
        assert await session.get(RuneStack, stack_id) is None
        assert await session.scalar(
            select(Unlock.id).where(
                Unlock.character_id == character_id, Unlock.unlock_id == UNLOCK
            )
        )
    with pytest.raises(RecipeLearnError, match="item_missing"):
        await learn_recipe(sessions, "ocaso", actor, stack_id)


@pytest.mark.asyncio
async def test_learning_a_known_recipe_keeps_the_item(database):
    actor, _ = await _seed_road(database, 773102)
    sessions = database[1]
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        session.add(Unlock(character_id=character.id, unlock_id=UNLOCK))
        await grant_recipe_item(session, character.id, UNLOCK, "teste:2")
    async with sessions() as session:
        stack_id = await session.scalar(select(RuneStack.id))
    with pytest.raises(RecipeLearnError, match="already_known"):
        await learn_recipe(sessions, "ocaso", actor, stack_id)
    async with sessions() as session:
        assert (await session.get(RuneStack, stack_id)).quantity == 1
