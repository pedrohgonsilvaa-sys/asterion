"""Receita especial como item da bolsa: entregar e aprender (v1.4)."""

from __future__ import annotations

from hashlib import sha256
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.inventory_capacity import pending_capacity
from asterion.application.item_escrow import deliver_to_inventory
from asterion.domain.professions import PROFESSION_IDS
from asterion.domain.recipe_gate import (
    MISSION_RECIPE_TIER,
    drop_pool,
    knowledge_id,
    learnable,
    pick_tier,
    recipe_drop_tier,
)
from asterion.domain.recipe_items import (
    recipe_for_item_family,
    recipe_item_family,
    recipe_item_payload,
    recipe_item_title,
)
from asterion.infrastructure.db.models import (
    Character,
    CharacterProfession,
    PendingItem,
    RuneStack,
    Unlock,
)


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


async def drop_recipe(
    session: AsyncSession,
    character_id: UUID,
    source: str,
    region_key: str,
    draw: int,
    pick: int,
    source_key: str,
) -> str | None:
    """Sorteia uma Receita que o personagem não conhece. ``draw`` em [0, 10.000).

    Devolve o ``unlock_id`` entregue ou ``None``.
    """
    tier = recipe_drop_tier(source, draw)
    if tier is None:
        return None
    known = set(
        await session.scalars(select(Unlock.unlock_id).where(Unlock.character_id == character_id))
    )
    options = [
        recipe.recipe_id
        for recipe in drop_pool(region_key, tier)
        if recipe.recipe_id not in known
    ]
    if not options:
        return None
    found = options[pick % len(options)]
    await grant_recipe_item(session, character_id, found, source_key)
    return found


async def missing_recipes(session: AsyncSession, character_id: UUID, unlock_ids) -> list[str]:
    """Das Receitas dadas, as que o personagem não sabe, não tem na bolsa nem nas Entregas."""
    known = set(
        await session.scalars(select(Unlock.unlock_id).where(Unlock.character_id == character_id))
    )
    families = set(
        await session.scalars(
            select(RuneStack.family).where(RuneStack.character_id == character_id)
        )
    )
    pending = await session.scalars(
        select(PendingItem.payload).where(
            PendingItem.character_id == character_id, PendingItem.kind == "rune"
        )
    )
    families |= {payload.get("family") for payload in pending}
    return [
        unlock_id for unlock_id in unlock_ids
        if unlock_id not in known and recipe_item_family(unlock_id) not in families
    ]


async def unknown_recipes(
    session: AsyncSession, character_id: UUID, region_key: str, professions, levels=None
) -> dict[str, list]:
    """Por raridade, as Receitas reveláveis que o personagem não sabe nem carrega.

    ``levels`` (Ofício: nível) limita às que o nível já permite.
    """
    known = set(
        await session.scalars(select(Unlock.unlock_id).where(Unlock.character_id == character_id))
    )
    families = set(
        await session.scalars(
            select(RuneStack.family).where(RuneStack.character_id == character_id)
        )
    )
    options: dict[str, list] = {}
    for tier in ("Comum", "Raro", "Épico", "Lendário"):
        for recipe in learnable(region_key, tier):
            gate = knowledge_id(recipe)
            if recipe.profession_id not in professions or gate in known:
                continue
            if levels is not None and recipe.required_level > levels[recipe.profession_id]:
                continue
            if recipe_item_family(gate) in families:
                continue
            options.setdefault(tier, []).append(recipe)
    return options


async def grant_mission_recipe(
    session: AsyncSession, character_id: UUID, number: int, region_key: str, source_key: str
) -> str | None:
    """Receita da 3ª secundária: de um Ofício do personagem (sem Ofício, de qualquer um).

    Devolve o título do item entregue ou ``None`` se não sobra Receita.
    """
    professions = set(
        await session.scalars(
            select(CharacterProfession.profession_id).where(
                CharacterProfession.character_id == character_id
            )
        )
    ) or set(PROFESSION_IDS)
    options = await unknown_recipes(session, character_id, region_key, professions)
    tier = pick_tier(options, MISSION_RECIPE_TIER[number])
    if tier is None:
        return None
    pick = int.from_bytes(sha256(source_key.encode()).digest()[:8], "big")
    recipe = options[tier][pick % len(options[tier])]
    gate = knowledge_id(recipe)
    await grant_recipe_item(session, character_id, gate, source_key)
    return recipe_item_title(recipe_item_family(gate))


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
