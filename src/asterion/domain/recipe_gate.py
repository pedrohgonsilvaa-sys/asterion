"""Toda Receita precisa ser aprendida: comprada na loja ou achada (revisão de drops, fase 1).

Antes, o nível do Ofício liberava Comuns, Raras, Épicas etc. de graça. Agora o conhecimento é
um ``Unlock``: o ``unlock_id`` da Receita especial ou, nas outras, o próprio ``recipe_id``.
As Receitas de Mestria ficam de fora: são centenas de combinações, presas aos ingredientes.
Chances aprovadas pelo autor em 31/12/2026 (baixas, para o item não desvalorizar).
"""

from __future__ import annotations

from functools import cache

from asterion.domain.consumables import CONSUMABLE_CATALOG
from asterion.domain.npc_shop import (
    DAILY_PURCHASE_LIMITS,
    REGION_ORDER,
    potion_price,
    shop_equipment_price,
)
from asterion.domain.professions import (
    LEGENDARY_RECIPES_BY_REGION,
    RECIPE_DEFINITIONS,
    RecipeDefinition,
    is_mastery,
)
from asterion.domain.rounding import ceil_int

SHOP_RECIPE_MULTIPLIER = 3

# Pesquisa nos Ofícios e receitas de missão (aprovado pelo autor em 31/12/2026).
RESEARCH_CHANCE = {"Comum": 40, "Raro": 45, "Épico": 14, "Lendário": 1}  # em %
RESEARCH_MATERIALS = 10
RESEARCH_PRICE_MULTIPLIER = 2
# Receita da 3ª missão secundária de cada Região (a chave é o número da Região).
MISSION_RECIPE_TIER = {1: "Raro", 2: "Raro", 3: "Épico", 4: "Épico", 5: "Épico", 6: "Lendário"}
# Receitas que Sila não recompra.
NO_BUYBACK_TIERS = ("Épico", "Lendário", "Mítico")

_TIER = {"Rara": "Raro", "Épica": "Épico", "Lendária": "Lendário", "Mítica": "Mítico"}

# Chance por vitória, em 10.000, por fonte e raridade. Um sorteio só: cai no máximo uma.
RECIPE_DROP_CHANCE = {
    # Estrada: a Receita cai mais que o item pronto (autor, 2026-12-31): 9%, 15% e 30%.
    "common": {"Épico": 29, "Raro": 290, "Comum": 581},
    "uncommon": {"Épico": 118, "Raro": 592, "Comum": 790},
    "elite": {"Lendário": 36, "Épico": 359, "Raro": 1078, "Comum": 1437},
    "dungeon": {"Mítico": 20, "Lendário": 100, "Épico": 400, "Raro": 1000, "Comum": 1500},
    # Eventos: só Lendária e Mítica (Ruptura do Véu e Flagelo, por participação premiada).
    "flagelo": {"Mítico": 30, "Lendário": 200},
    "ruptura": {"Mítico": 10, "Lendário": 50},
}
# Antiga receita de Chefe de estrada (Lendária regional), que agora cai de Elite.
ELITE_LEGENDARY_EQUIPMENT_RECIPE_CHANCE = 90  # em 10.000
# Mistura de Chefe no Elite de estrada, em %.
ELITE_MIXTURE_CHANCE = 5


def needs_learning(recipe: RecipeDefinition) -> bool:
    """Receita que antes era liberada só pelo nível."""
    return recipe.unlock_id is None and recipe.creation_enabled and not is_mastery(recipe)


def knowledge_id(recipe: RecipeDefinition) -> str | None:
    """``Unlock`` que a Receita exige; ``None`` se basta o nível."""
    if recipe.unlock_id:
        return recipe.unlock_id
    return recipe.recipe_id if needs_learning(recipe) else None


def rarity_tier(recipe: RecipeDefinition) -> str:
    """Raridade no masculino; Receita sem raridade (poção, componente) conta como Comum."""
    return _TIER.get(recipe.rarity or "Comum", recipe.rarity or "Comum")


def _region_of(recipe: RecipeDefinition) -> str:
    return REGION_ORDER[recipe.grade - 1]


def _is_potion(recipe: RecipeDefinition) -> bool:
    item = CONSUMABLE_CATALOG.get(recipe.output_id or "")
    return item is not None and item.family in DAILY_PURCHASE_LIMITS


def sold_in_shop(recipe: RecipeDefinition) -> bool:
    """Só o padrão: equipamento Comum da Região e poções de Cura, Antídoto e Purificação."""
    if not needs_learning(recipe):
        return False
    if recipe.output_kind == "equipment":
        return recipe.rarity == "Comum"
    return recipe.output_kind == "consumable" and recipe.rarity is None and _is_potion(recipe)


def shop_recipe_price(recipe: RecipeDefinition) -> int:
    """3 vezes o preço da loja para o item que a Receita fabrica."""
    region_key = _region_of(recipe)
    if recipe.output_kind == "equipment":
        value = shop_equipment_price(region_key, recipe.output_slot)
    else:
        value = potion_price(region_key)
    return ceil_int(SHOP_RECIPE_MULTIPLIER * value)


@cache
def shop_recipes(region_key: str) -> tuple[RecipeDefinition, ...]:
    return tuple(
        recipe
        for recipe in RECIPE_DEFINITIONS
        if sold_in_shop(recipe) and _region_of(recipe) == region_key
    )


@cache
def drop_pool(region_key: str, tier: str) -> tuple[RecipeDefinition, ...]:
    """Receitas que caem na Região, na raridade pedida (as da loja não caem)."""
    return tuple(
        recipe
        for recipe in RECIPE_DEFINITIONS
        if needs_learning(recipe)
        and not sold_in_shop(recipe)
        and rarity_tier(recipe) == tier
        and _region_of(recipe) == region_key
    )


def recipe_drop_tier(source: str, draw: int) -> str | None:
    """``draw`` em [0, 10.000). Devolve a raridade que caiu ou ``None``."""
    limit = 0
    for tier, chance in RECIPE_DROP_CHANCE.get(source, {}).items():
        limit += chance
        if draw < limit:
            return tier
    return None


@cache
def learnable(region_key: str, tier: str) -> tuple[RecipeDefinition, ...]:
    """Receitas que a Pesquisa e as missões podem revelar: as de ``drop_pool`` e as
    Lendárias regionais de peça (antigas de Chefe). Receita de Flagelo fica de fora."""
    legendary = set(LEGENDARY_RECIPES_BY_REGION.get(region_key, ()))
    special = tuple(
        recipe
        for recipe in RECIPE_DEFINITIONS
        if recipe.unlock_id in legendary and rarity_tier(recipe) == tier
    )
    return drop_pool(region_key, tier) + special


def pick_tier(options: dict[str, list], rolled: str) -> str | None:
    """Raridade sem opção passa para a de baixo; se não houver, sobe até a Épica.
    Lendária só sai quando é a sorteada."""
    order = ("Comum", "Raro", "Épico", "Lendário")
    index = order.index(rolled)
    for tier in order[index::-1] + order[index + 1 : 3]:
        if options.get(tier):
            return tier
    return None


def research_tier(draw: int) -> str:
    """``draw`` em [0, 100)."""
    limit = 0
    for tier, chance in RESEARCH_CHANCE.items():
        limit += chance
        if draw < limit:
            return tier
    raise ValueError(draw)


def research_price(region_key: str) -> int:
    return RESEARCH_PRICE_MULTIPLIER * shop_equipment_price(region_key, "Cabeça")
