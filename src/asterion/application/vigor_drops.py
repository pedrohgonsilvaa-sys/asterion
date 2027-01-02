"""Drop da Poção e do Odre de Vigor, e das duas Receitas nos eventos (autor, 2027-01-02)."""

from hashlib import sha256

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from asterion.application.item_escrow import return_to_owner
from asterion.application.recipe_items import grant_recipe_item
from asterion.domain.consumables import (
    VIGOR_DAILY_MAX,
    VIGOR_DROP_PERMILLE,
    VIGOR_EVENT_RECIPE_PERCENT,
    definition,
    vigor_potion_id,
)
from asterion.domain.professions import RECIPE_DEFINITIONS
from asterion.domain.recipe_items import recipe_item_payload, recipe_item_title
from asterion.domain.vigor import vigor_keep_drop
from asterion.infrastructure.db.models import Character, ConsumableStack

_EVENT_SOURCES = ("flagelo", "ruptura")


def _draw(seed: str, purpose: str, modulo: int) -> int:
    return int.from_bytes(sha256(f"{seed}:{purpose}".encode()).digest(), "big") % modulo


def _recipe_id(output_id: str) -> str | None:
    return next((r.recipe_id for r in RECIPE_DEFINITIONS if r.output_id == output_id), None)


async def drop_vigor_items(
    session: AsyncSession,
    character: Character,
    source: str,
    grade: int,
    seed: str,
    penalized: bool,
    source_key: str,
) -> list[tuple[str, str]]:
    """Sorteia e entrega. Devolve ``("consumable", id)`` e ``("unlock", receita)``.

    O Odre que cai é o do próximo passo do personagem; quem já tem um guardado não recebe outro.
    """
    potion_chance, odre_chance = VIGOR_DROP_PERMILLE.get(source, (0, 0))
    potion_id = vigor_potion_id(grade)
    step = character.vigor_slots + 1
    odre_id = f"consumable.odre.{step}" if step <= VIGOR_DAILY_MAX else None
    found: list[tuple[str, str]] = []

    def rolls(purpose: str, chance: int, modulo: int) -> bool:
        return _draw(seed, purpose, modulo) < chance and vigor_keep_drop(seed, purpose, penalized)

    items = [potion_id] if rolls("vigor.potion", potion_chance, 1000) else []
    if odre_id and rolls("vigor.odre", odre_chance, 1000):
        held = await session.scalar(
            select(ConsumableStack.quantity).where(
                ConsumableStack.character_id == character.id,
                ConsumableStack.consumable_id == odre_id,
            )
        )
        if not held:
            items.append(odre_id)
    for item_id in items:
        await return_to_owner(
            session,
            character,
            "consumable",
            {"consumable_id": item_id},
            1,
            f"{source_key}:{item_id}",
        )
        found.append(("consumable", item_id))
    if source in _EVENT_SOURCES:
        for purpose, output_id in (("vigor.recipe", potion_id), ("odre.recipe", odre_id)):
            recipe_id = _recipe_id(output_id) if output_id else None
            if recipe_id and rolls(purpose, VIGOR_EVENT_RECIPE_PERCENT, 100):
                await grant_recipe_item(session, character.id, recipe_id, f"{source_key}:{purpose}")
                found.append(("unlock", recipe_id))
    return found


def vigor_drop_name(item_id: str) -> str:
    """Nome exibido no saque: o Odre sem o número da Poção."""
    return definition(item_id).name.split(" (")[0]


def vigor_drop_title(kind: str, item_id: str) -> str:
    """O nome nas telas de prêmio dos eventos, para o item ou a Receita."""
    if kind == "consumable":
        return vigor_drop_name(item_id)
    return recipe_item_title(recipe_item_payload(item_id)["family"])
