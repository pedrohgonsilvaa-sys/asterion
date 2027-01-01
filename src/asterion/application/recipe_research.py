"""Pesquisa de Receitas nos Ofícios: uma tentativa por dia, gasta Coroas e material."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from secrets import randbelow
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.belt import emptied
from asterion.application.crafting import CraftingService
from asterion.application.recipe_items import grant_recipe_item, revealable_recipes
from asterion.domain.chronicle import daily_cycle
from asterion.domain.npc_shop import REGION_ORDER
from asterion.domain.professions import PROFESSION_IDS, RECIPE_DEFINITIONS
from asterion.domain.recipe_gate import (
    RESEARCH_MATERIALS,
    knowledge_id,
    pick_tier,
    research_price,
    research_tier,
)
from asterion.domain.recipe_items import recipe_item_family, recipe_item_title
from asterion.infrastructure.db.models import (
    Character,
    CharacterProfession,
    RewardComponent,
    RewardEvent,
)


@dataclass(frozen=True, slots=True)
class ResearchOption:
    profession_id: str
    grade: int
    crowns: int
    material_id: str
    materials: int
    owned: int
    owned_crowns: int
    grades: tuple[int, ...] = ()


@dataclass(frozen=True, slots=True)
class ResearchResult:
    """``error``: ``daily``, ``nothing``, ``crowns``, ``materials`` ou ``None``."""

    error: str | None = None
    title: str | None = None
    profession_id: str = ""
    name: str = ""
    rarity: str = ""
    grade: int = 0
    recipe_id: str = ""


def research_material(profession_id: str, grade: int) -> str:
    """Material principal mais usado pelas Receitas do Ofício naquele Grau."""
    recipes = [
        recipe
        for recipe in RECIPE_DEFINITIONS
        if recipe.profession_id == profession_id and recipe.grade == grade
    ]
    used = Counter(r.primary_material_id for r in recipes if r.primary_material_id)
    if not used:  # Artífice só tem materiais fixos; Runas como ingrediente não contam.
        used = Counter(
            need.material_id
            for recipe in recipes
            for need in recipe.fixed_materials
            # Só material da Região: componente de Ofício, fragmento e catalisador não.
            if need.material_id.startswith("material.")
            and not need.material_id.startswith("material.oficio.")
            and "fragmento" not in need.material_id
            and "catalisador" not in need.material_id
        )
    return used.most_common(1)[0][0]


class RecipeResearchService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        self.sessions = sessions
        self.server_id = server_id

    async def _character(self, session, actor: int, *, lock: bool = False):
        statement = select(Character).where(
            Character.telegram_id == actor, Character.server_id == self.server_id
        )
        if lock:
            statement = statement.with_for_update()
        return await session.scalar(statement)

    @staticmethod
    async def _level(session, character_id: UUID, profession_id: str) -> int | None:
        return await session.scalar(
            select(CharacterProfession.level).where(
                CharacterProfession.character_id == character_id,
                CharacterProfession.profession_id == profession_id,
            )
        )

    @staticmethod
    def _options(profession_id, grade, level) -> dict:
        return revealable_recipes(
            REGION_ORDER[grade - 1],
            {profession_id},
            {profession_id: level},
        )

    async def levels(self, actor: int, profession_id: str) -> tuple[int, int] | None:
        """(nível do Ofício, nível da primeira Receita pesquisável)."""
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            level = await self._level(session, character.id, profession_id)
        if level is None:
            return None
        needed = next(
            value
            for value in range(1, 31)
            if any(
                pick_tier(self._options(profession_id, grade, value), "Comum")
                for grade in range(1, len(REGION_ORDER) + 1)
            )
        )
        return level, needed

    async def grades(self, actor: int, profession_id: str) -> tuple[int, ...] | None:
        """Graus com alguma Receita a descobrir; ``None`` sem o Ofício."""
        if profession_id not in PROFESSION_IDS:
            return None
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            level = await self._level(session, character.id, profession_id)
            if level is None:
                return None
            found = []
            for grade in range(1, len(REGION_ORDER) + 1):
                options = self._options(profession_id, grade, level)
                if pick_tier(options, "Comum"):
                    found.append(grade)
            return tuple(found)

    async def preview(self, actor: int, profession_id: str, grade: int) -> ResearchOption | None:
        if profession_id not in PROFESSION_IDS or not 1 <= grade <= len(REGION_ORDER):
            return None
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            level = await self._level(session, character.id, profession_id)
            if level is None:
                return None
            material_id = research_material(profession_id, grade)
            rows = await CraftingService._material_rows(session, character.id)
            return ResearchOption(
                profession_id,
                grade,
                research_price(REGION_ORDER[grade - 1]),
                material_id,
                RESEARCH_MATERIALS,
                sum(row.quantity for row in rows if row.material_id == material_id),
                int(character.crowns),
                tuple(
                    item
                    for item in range(1, len(REGION_ORDER) + 1)
                    if pick_tier(self._options(profession_id, item, level), "Comum")
                ),
            )

    async def research(
        self,
        actor: int,
        profession_id: str,
        grade: int,
        *,
        now: datetime | None = None,
        draw: int | None = None,
    ) -> ResearchResult | None:
        if profession_id not in PROFESSION_IDS or not 1 <= grade <= len(REGION_ORDER):
            return None
        cycle = daily_cycle(now or datetime.now(UTC))
        source_id = f"research:{cycle.isoformat()}"
        async with self.sessions.begin() as session:
            character = await self._character(session, actor, lock=True)
            if character is None:
                return None
            level = await self._level(session, character.id, profession_id)
            if level is None:
                return None
            if await session.scalar(
                select(RewardEvent.id).where(
                    RewardEvent.character_id == character.id, RewardEvent.source_id == source_id
                )
            ):
                return ResearchResult("daily")
            options = self._options(profession_id, grade, level)
            tier = pick_tier(options, research_tier(randbelow(100) if draw is None else draw))
            # Só Lendária por descobrir também não cobra: ela sai apenas no sorteio dela.
            if not pick_tier(options, "Comum"):
                return ResearchResult("nothing")
            price = research_price(REGION_ORDER[grade - 1])
            if character.crowns < price:
                return ResearchResult("crowns")
            material_id = research_material(profession_id, grade)
            rows = [
                row
                for row in await CraftingService._material_rows(session, character.id, lock=True)
                if row.material_id == material_id
            ]
            if sum(row.quantity for row in rows) < RESEARCH_MATERIALS:
                return ResearchResult("materials")
            remaining = RESEARCH_MATERIALS
            # Vinculado primeiro: o que pode ser negociado fica para o jogador.
            for source in sorted(rows, key=lambda row: not row.bound):
                taken = min(remaining, source.row.quantity)
                source.row.quantity -= taken
                remaining -= taken
                if source.row.quantity == 0 and emptied(source.row):
                    await session.delete(source.row)
                if not remaining:
                    break
            character.crowns -= price
            event = RewardEvent(character_id=character.id, source_id=source_id)
            session.add(event)
            await session.flush()
            recipe = options[tier][randbelow(len(options[tier]))]
            gate = knowledge_id(recipe)
            await grant_recipe_item(session, character.id, gate, f"{source_id}:recipe")
            title = recipe_item_title(recipe_item_family(gate))
            session.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind="recipe",
                    quantity=1,
                    payload={"title": title},
                )
            )
            return ResearchResult(
                title=title,
                profession_id=profession_id,
                name=recipe.name,
                rarity=recipe.rarity or "Raro",
                grade=recipe.grade,
                recipe_id=recipe.recipe_id,
            )
