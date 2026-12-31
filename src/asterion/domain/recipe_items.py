"""Receita especial como item da bolsa (v1.4).

Toda Receita que precisa ser aprendida (``recipe_gate.knowledge_id``) vira item.
O item é guardado na mesma pilha das Runas (``rune_stacks``), com uma ``family`` de código
curto derivado do ``unlock_id``. Usar o item aprende a Receita (grava o ``Unlock``) e o
item some.
"""

from __future__ import annotations

from functools import cache
from hashlib import sha1
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from asterion.domain.professions import RecipeDefinition

TITLE_PREFIX = "Receita: "


def recipe_item_family(unlock_id: str) -> str:
    return "rcp:" + sha1(unlock_id.encode()).hexdigest()[:12]


@cache
def _by_unlock() -> dict[str, RecipeDefinition]:
    from asterion.domain.professions import RECIPE_BY_ID
    from asterion.domain.recipe_gate import knowledge_id

    # A primeira Receita de cada conhecimento (a Épica, nos Flagelos) define o item da bolsa.
    by_unlock: dict[str, RecipeDefinition] = {}
    for recipe in RECIPE_BY_ID.values():
        if gate := knowledge_id(recipe):
            by_unlock.setdefault(gate, recipe)
    return by_unlock


@cache
def _by_family() -> dict[str, RecipeDefinition]:
    return {recipe_item_family(unlock_id): recipe for unlock_id, recipe in _by_unlock().items()}


def is_recipe_item_family(family: str) -> bool:
    return family.startswith("rcp:") and family in _by_family()


def is_recipe_item_title(title: str | None) -> bool:
    return bool(title) and title.startswith(TITLE_PREFIX)


def _title(recipe: RecipeDefinition) -> str:
    # A mesma peça tem uma Receita por raridade: o título diz qual é.
    if recipe.unlock_id:
        return TITLE_PREFIX + recipe.name
    detail = f"{recipe.rarity}, " if recipe.rarity else ""
    return f"{TITLE_PREFIX}{recipe.name} ({detail}Grau {recipe.grade})"


def recipe_item_title(family: str) -> str:
    return _title(_by_family()[family])


def recipe_for_item_family(family: str) -> RecipeDefinition | None:
    return _by_family().get(family)


def recipe_item_payload(unlock_id: str) -> dict:
    recipe = _by_unlock()[unlock_id]
    return {
        "family": recipe_item_family(unlock_id),
        "rarity": recipe.rarity or "Raro",
        "grade": recipe.grade,
        "potency": "-",
        "bound": False,
    }


def recipe_for_item_title(title: str) -> RecipeDefinition | None:
    matches = [recipe for recipe in _by_unlock().values() if _title(recipe) == title]
    return matches[0] if matches else None
