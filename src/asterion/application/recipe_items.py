"""Receita especial como item da bolsa: entregar e aprender (v1.4)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.inventory_capacity import pending_capacity
from asterion.application.item_escrow import deliver_to_inventory
from asterion.domain.recipe_gate import knowledge_id
from asterion.domain.recipe_items import recipe_for_item_family, recipe_item_payload
from asterion.infrastructure.db.models import Character, PendingItem, RuneStack, Unlock


async def grant_recipe_item(
    session: AsyncSession, character_id: UUID, unlock_id: str, source_key: str
) -> str:
    """Entrega o item "Receita: X" na bolsa; sem espaço, vai para as Entregas Pendentes.

    Se nem as Entregas couberem, a Receita é aprendida na hora, para ninguém perdê-la.
    Devolve ``inventory``, ``pending`` ou ``learned``.
    """
    payload = recipe_item_payload(unlock_id)
    if await deliver_to_inventory(session, character_id, "rune", payload, 1, new_owner=True) == 0:
        return "inventory"
    existing = await session.scalar(
        select(PendingItem.id).where(
            PendingItem.character_id == character_id, PendingItem.source_key == source_key
        )
    )
    if existing is not None:
        return "pending"
    count = int(
        await session.scalar(
            select(func.count(PendingItem.id)).where(PendingItem.character_id == character_id)
        )
        or 0
    )
    if count < await pending_capacity(session, character_id):
        session.add(
            PendingItem(
                character_id=character_id,
                source_key=source_key,
                kind="rune",
                payload=payload,
                quantity=1,
            )
        )
        return "pending"
    known = await session.scalar(
        select(Unlock.id).where(Unlock.character_id == character_id, Unlock.unlock_id == unlock_id)
    )
    if known is None:
        session.add(Unlock(character_id=character_id, unlock_id=unlock_id))
    return "learned"


class RecipeLearnError(ValueError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


async def learn_recipe(
    sessions: async_sessionmaker[AsyncSession], server_id: str, actor: int, stack_id: UUID
) -> str:
    """Usa o item "Receita: X": aprende a Receita e consome 1 unidade. Devolve o nome."""
    async with sessions.begin() as session:
        character = await session.scalar(
            select(Character)
            .where(Character.telegram_id == actor, Character.server_id == server_id)
            .with_for_update()
        )
        if character is None:
            raise RecipeLearnError("character_missing")
        stack = await session.scalar(
            select(RuneStack)
            .where(RuneStack.id == stack_id, RuneStack.character_id == character.id)
            .with_for_update()
        )
        recipe = recipe_for_item_family(stack.family) if stack is not None else None
        gate = knowledge_id(recipe) if recipe is not None else None
        if stack is None or stack.quantity <= 0 or gate is None:
            raise RecipeLearnError("item_missing")
        known = await session.scalar(
            select(Unlock.id).where(
                Unlock.character_id == character.id, Unlock.unlock_id == gate
            )
        )
        if known is not None:
            raise RecipeLearnError("already_known")
        session.add(Unlock(character_id=character.id, unlock_id=gate))
        stack.quantity -= 1
        if stack.quantity == 0:
            await session.delete(stack)
        return recipe.name
