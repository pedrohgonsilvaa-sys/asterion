"""Pure rules for public Crafting Services offered through a Personal Shop.

Sources: GDD Estrutural v1.6.0 §27.3, §28.16, §49.10 and §49.11.

Author decisions (2026-11-11, delegated) for points the GDD leaves open:
- the Tesouraria Obra of the artisan's Guilda lowers the Service fee too, fixed
  on the offer when it is created, as it does for item listings;
- the client pays the Recipe's Crafting fee on top of the Service price; the
  Arquivo do Véu discount comes from the artisan's Guilda;
- the artisan earns PXP exactly as in a normal Craft;
- the client must stand at a safe crafting location, outside any foreground
  activity; the artisan may be offline, fighting or anywhere else.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from hashlib import sha256

from asterion.domain.professions import (
    COMPONENT_NAMES,
    RECIPE_DEFINITIONS,
    RecipeDefinition,
    is_mastery,
)
from asterion.domain.road import RARITY_SECONDARIES

SERVICE_SLOTS = 3
SERVICE_DURATION = timedelta(days=7)
# Same window as an item purchase preview (domain/market.py); not a game value.
SERVICE_PREVIEW_TTL = timedelta(minutes=5)

# Outputs a Service can deliver. Enchantments apply to an existing equipment and
# are out of scope until that flow exists for a third party.
SERVICE_OUTPUT_KINDS = frozenset(("equipment", "consumable", "rune", "material"))


@dataclass(frozen=True, slots=True)
class Work:
    """Trabalho na peça do cliente vendido como Serviço (decisões de 2026-12-31)."""

    work_id: str
    title: str
    emoji: str
    type_label: str


RUNE_INSTALL = Work("work.rune_install", "Instalar Runa", "🔮", "Runa · Instalação")
RUNE_REMOVE = Work("work.rune_remove", "Remover Runa", "🔮", "Runa · Remoção")
ENCHANT = Work("work.enchant", "Encantar", "✨", "Encantamento")
WORKS = {work.work_id: work for work in (RUNE_INSTALL, RUNE_REMOVE, ENCHANT)}
WORK_PROFESSION = "artificer"


def work_signature(work: Work) -> str:
    return sha256(f"work:v1:{work.work_id}".encode()).hexdigest()


# Rara/Raro, Épica/Épico: o gênero muda entre Runa e Encantamento; os 3 primeiros bastam.
_LEVEL_BY_ITEM: dict[tuple[str, str, int], int] = {}
_LEVEL_BY_TIER: dict[tuple[str, int], int] = {}
for _recipe in RECIPE_DEFINITIONS:
    if _recipe.output_kind not in ("rune", "enchantment"):
        continue
    _rarity = (_recipe.rarity or "Comum")[:3]
    for _name in (_recipe.name, _recipe.output_family):
        if _name:
            _key = (_name, _rarity, _recipe.grade)
            _LEVEL_BY_ITEM[_key] = min(_recipe.required_level, _LEVEL_BY_ITEM.get(_key, 99))
    _tier = (_rarity, _recipe.grade)
    _LEVEL_BY_TIER[_tier] = max(_recipe.required_level, _LEVEL_BY_TIER.get(_tier, 0))


def work_level(family: str, rarity: str, grade: int) -> int:
    """Nível de Artífice para trabalhar com esta Runa ou Encantamento: o da Receita dela.

    Peça que só cai (sem Receita) pede o nível das Receitas de mesma raridade e Grau.
    """
    own = _LEVEL_BY_ITEM.get((family, rarity[:3], grade))
    if own is not None:
        return own
    return _LEVEL_BY_TIER.get((rarity[:3], grade), max(_LEVEL_BY_TIER.values()))


def recipe_offerable(recipe: RecipeDefinition) -> bool:
    """A Mestria fica fora: são centenas de combinações, e o item pronto já se vende no Mercado."""
    return (
        recipe.output_kind in SERVICE_OUTPUT_KINDS
        and (recipe.output_kind != "material" or recipe.output_id in COMPONENT_NAMES)
        and recipe.creation_enabled
        and not is_mastery(recipe)
    )


def recipe_signature(recipe: RecipeDefinition) -> str:
    """Changes when a patch changes the Recipe materially (§27.3 suspension)."""
    return sha256(repr(recipe).encode()).hexdigest()


def service_title(recipe: RecipeDefinition) -> str:
    return recipe.output_name or recipe.name


def guaranteed_secondaries(recipe: RecipeDefinition) -> int | None:
    """§27.2/§27.3 preview: how many secondaries are rolled at commit, if any."""
    if recipe.output_kind != "equipment":
        return None
    return RARITY_SECONDARIES.get(recipe.rarity or "Comum", 0)
