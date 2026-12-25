"""Receita especial como item da bolsa (v1.4).

Só as Receitas especiais (as que têm ``unlock_id``: Flagelos, masmorras e chefes) viram item.
O item é guardado na mesma pilha das Runas (``rune_stacks``), com uma ``family`` de código
curto derivado do ``unlock_id``. Usar o item aprende a Receita (grava o ``Unlock``) e o
item some. As Receitas comuns continuam liberadas pelo nível do Ofício.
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

    # A primeira Receita de cada conhecimento (a Épica, nos Flagelos) define o item da bolsa.
    by_unlock: dict[str, RecipeDefinition] = {}
    for recipe in RECIPE_BY_ID.values():
        if recipe.unlock_id:
            by_unlock.setdefault(recipe.unlock_id, recipe)
    return by_unlock


@cache
def _by_family() -> dict[str, RecipeDefinition]:
    return {recipe_item_family(unlock_id): recipe for unlock_id, recipe in _by_unlock().items()}


def is_recipe_item_family(family: str) -> bool:
    return family.startswith("rcp:") and family in _by_family()


def is_recipe_item_title(title: str | None) -> bool:
    return bool(title) and title.startswith(TITLE_PREFIX)


def recipe_item_title(family: str) -> str:
    return TITLE_PREFIX + _by_family()[family].name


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
    name = title.removeprefix(TITLE_PREFIX)
    matches = [recipe for recipe in _by_unlock().values() if recipe.name == name]
    return matches[0] if matches else None
