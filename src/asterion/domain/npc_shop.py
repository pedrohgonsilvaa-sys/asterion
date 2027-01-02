"""Loja NPC do refúgio de cada Região (Sila no Ocaso): preços, catálogo e limites.

Decisões do autor de 2026-12-10 (docs/decisoes/FINAL_ECONOMIA.md, Item 3). Marcadas
"sem fonte" na decisão: preço de Material, nível dos itens, limites diários, compra de
volta de Raro/Épico.

- Material (por unidade): ``P(R) = ceil(0,05 × C(nível máximo da Região))``.
  Fragmento = 2×P, Catalisador = 4×P. Núcleo não tem preço.
- Equipamento: ``ceil(1,5 × (Σ Materiais × P + taxa em Coroas))``, taxa no nível do item.
- Poção de Cura: ``ceil(0,25 × C(nível máximo))``; Antídoto e Purificação, o mesmo preço.
- Compra de volta: 25% do preço de referência do próprio item, com ``ceil``.
- 1ª Região (8ª fase do balanceamento): a loja vende equipamento a 55% do preço de
  referência. A compra de volta não muda, para não mexer no que o jogador ganha.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from asterion.domain.chronicle import daily_cycle
from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.domain.economy import ceil_crowns, crowns_per_level
from asterion.domain.elixirs import ELIXIRS
from asterion.domain.guild_works import discounted
from asterion.domain.professions import (
    _REGIONAL_MATERIALS,
    COMPONENT_NAMES,
    MATERIAL_NAMES,
    RARITY_COST_FACTORS,
    RARITY_COSTS_PER_SW,
    RECIPE_BY_ID,
    SLOT_ECONOMY_SW,
    RecipeDefinition,
    recipe_crown_cost,
    recipe_materials,
)
from asterion.domain.recipe_items import recipe_for_item_family
from asterion.domain.regional_equipment import (
    REGION_KEY_BY_DISPLAY,
    regional_armor_templates,
    regional_jewel_templates,
    regional_weapon_templates,
)
from asterion.domain.rounding import ceil_int
from asterion.domain.weapon_metadata import weapon_definition

D = Decimal

# Região -> nível máximo (Ocaso 1-10 ... Confins 51-60).
REGION_ORDER = ("tdo", "vde", "nareth", "varzeas", "altos", "confins")
REGION_MAX_LEVEL = {key: 10 * (index + 1) for index, key in enumerate(REGION_ORDER)}

MATERIAL_PRICE_FACTOR = D("0.05")
POTION_PRICE_FACTOR = D("0.25")
EQUIPMENT_MARKUP = D("1.5")
# Fator do preço de venda do equipamento na loja. Medir com ``scripts/sim_coroas.py``.
SHOP_EQUIPMENT_FACTOR = {"tdo": D("0.55")}
BUYBACK_FRACTION = D("0.25")
FRAGMENT_PRICE_MULTIPLIER = 2
CATALYST_PRICE_MULTIPLIER = 4
FRAGMENTS_PER_SW = {"Raro": 4, "Épico": 6}
CATALYSTS_PER_SW = {"Épico": 2}

# Limite diário de compra (ciclo das 06:00) por família de consumível.
DAILY_PURCHASE_LIMITS = {
    ConsumableFamily.HEALING: 5,
    ConsumableFamily.ANTIDOTE: 3,
    ConsumableFamily.PURIFICATION: 3,
}

# Decisão do autor 2026-12-24: loja igual à da Sila no refúgio de todas as Regiões.
SHOP_REGIONS = REGION_ORDER

# Estoque renovável da loja. Estoque máximo = limite diário da família (decisão do autor).
# Reposição: a loja inteira volta ao máximo uma vez por dia, no mesmo corte das 06:00 do
# limite diário (``daily_cycle``).
STOCK_MAXIMUM = {
    ConsumableFamily.HEALING: 5,
    ConsumableFamily.ANTIDOTE: 3,
    ConsumableFamily.PURIFICATION: 3,
    ConsumableFamily.BELT_UPGRADE: 1,
}

# Os dois primeiros Frascos Reforçados também saem na loja (decisão do autor, 2026-12-28); os
# outros vêm só do Alquimista. ``Região -> (item, Coroas)``.
SHOP_BELT_UPGRADES = {"tdo": ("consumable.belt.4", 50), "vde": ("consumable.belt.5", 80)}


# Equipamento: 3 unidades de cada peça, repostas no mesmo corte diário (autor, 2026-12-21).
EQUIPMENT_STOCK_MAXIMUM = 3


# Materiais na loja (autor, 2026-12-31): caros de propósito. ``Região -> Coroas por unidade``
# de Material básico; o Pó de Têmpera custa 4 vezes isso. Limites diários por Material.
SHOP_BASIC_MATERIAL_PRICE = {
    "tdo": 10, "vde": 10, "nareth": 15, "varzeas": 20, "altos": 25, "confins": 25,
}
SHOP_FRAGMENT_PRICE_MULTIPLIER = 4
SHOP_BASIC_MATERIAL_LIMIT = 20
SHOP_FRAGMENT_LIMIT = 3


@dataclass(frozen=True, slots=True)
class ShopMaterial:
    material_id: str
    name: str
    price: int
    daily_limit: int


def shop_materials(region_key: str) -> tuple[ShopMaterial, ...]:
    """Básicos e Pó de Têmpera da Região. Catalisador, Núcleo e Flagelo não se vendem."""
    _, forge, leather, fragment, _ = _REGIONAL_MATERIALS[region_key]
    price = SHOP_BASIC_MATERIAL_PRICE[region_key]
    basics = tuple(
        ShopMaterial(m, MATERIAL_NAMES[m], price, SHOP_BASIC_MATERIAL_LIMIT)
        for m in (*forge, *leather)
    )
    powder = ShopMaterial(
        fragment,
        MATERIAL_NAMES[fragment],
        price * SHOP_FRAGMENT_PRICE_MULTIPLIER,
        SHOP_FRAGMENT_LIMIT,
    )
    return (*basics, powder)


# Componentes de Ofício nas lojas das Regiões (autor, 2027-01-01): 1 de cada por dia, caro de
# propósito. Preço = 40 vezes o Material básico da Região.
SHOP_COMPONENT_PRICE_MULTIPLIER = 40
SHOP_COMPONENT_LIMIT = 1


def shop_components(region_key: str) -> tuple[ShopMaterial, ...]:
    price = SHOP_BASIC_MATERIAL_PRICE[region_key] * SHOP_COMPONENT_PRICE_MULTIPLIER
    return tuple(
        ShopMaterial(component_id, name, price, SHOP_COMPONENT_LIMIT)
        for component_id, name in COMPONENT_NAMES.items()
    )


def region_of_level(level: int) -> str:
    """Região cujo intervalo de nível contém ``level`` (1-10 Ocaso, 11-20 Vales...)."""
    if not 1 <= level <= 60:
        raise ValueError("Item level must be between 1 and 60.")
    return REGION_ORDER[(level - 1) // 10]


def region_name_of_level(level: int) -> str:
    """Nome de tela da Região de ``region_of_level``."""
    key = region_of_level(level)
    return next(name for name, value in REGION_KEY_BY_DISPLAY.items() if value == key)


def material_price(region_key: str) -> int:
    """Preço de uma unidade de Material básico da Região."""
    return ceil_crowns(MATERIAL_PRICE_FACTOR, REGION_MAX_LEVEL[region_key])


def potion_price(region_key: str) -> int:
    """Poção de Cura da Região; Antídoto e Purificação usam o mesmo preço."""
    return ceil_crowns(POTION_PRICE_FACTOR, REGION_MAX_LEVEL[region_key])


def equipment_reference_price(rarity: str, slot: str, item_level: int) -> int | None:
    """Preço de referência ``ceil(1,5 × (materiais + taxa))`` sem Núcleo.

    ``None`` para Lendário e Mítico (sem receita, sem loja, sem referência).
    """
    if rarity not in RARITY_COSTS_PER_SW:
        return None
    sw = SLOT_ECONOMY_SW[slot]
    unit = material_price(region_of_level(item_level))
    materials = RARITY_COSTS_PER_SW[rarity] * sw * unit
    materials += FRAGMENTS_PER_SW.get(rarity, 0) * sw * FRAGMENT_PRICE_MULTIPLIER * unit
    materials += CATALYSTS_PER_SW.get(rarity, 0) * sw * CATALYST_PRICE_MULTIPLIER * unit
    fee = crowns_per_level(item_level) * sw * RARITY_COST_FACTORS[rarity]
    # A taxa da receita já usa ceil; o preço soma a taxa inteira.
    return ceil_int(EQUIPMENT_MARKUP * (D(materials) + D(ceil_int(fee))))


def buyback_price(reference_price: int) -> int:
    """A loja compra a 25% do preço de referência, com ceil."""
    return ceil_int(D(reference_price) * BUYBACK_FRACTION)


def shop_item_level(region_key: str, character_level: int | None = None) -> int:
    """Nível da peça da loja: o do personagem, dentro da faixa da Região (autor, 2026-12-31).

    Sem personagem, vale o nível máximo da Região.
    """
    highest = REGION_MAX_LEVEL[region_key]
    if character_level is None:
        return highest
    return min(max(character_level, highest - 9), highest)


def shop_equipment_price(region_key: str, slot: str, character_level: int | None = None) -> int:
    """Preço do Comum da loja, no nível da peça (``shop_item_level``)."""
    level = shop_item_level(region_key, character_level)
    reference = equipment_reference_price("Comum", slot, level) or 0
    return ceil_int(D(reference) * SHOP_EQUIPMENT_FACTOR.get(region_key, D(1)))


@dataclass(frozen=True, slots=True)
class ShopEquipment:
    template_id: str
    display_name: str
    slot: str
    price: int
    weapon_type_id: str | None = None
    region_id: str | None = None


def shop_equipment(
    region_key: str, character_level: int | None = None
) -> tuple[ShopEquipment, ...]:
    """Os 42 Comuns da Região (20 armas, 16 armaduras, 3 Selos, 3 Relicários)."""
    items: list[ShopEquipment] = []
    for weapon in regional_weapon_templates(region_key):
        slot = weapon_definition(weapon.weapon_type_id).persisted_item_slot
        items.append(
            ShopEquipment(
                weapon.template_id,
                weapon.display_name,
                slot,
                shop_equipment_price(region_key, slot, character_level),
                weapon.weapon_type_id,
                weapon.region_id,
            )
        )
    for armor in regional_armor_templates(region_key):
        items.append(
            ShopEquipment(
                armor.template_id,
                armor.display_name,
                armor.slot,
                shop_equipment_price(region_key, armor.slot, character_level),
                None,
                armor.region_id,
            )
        )
    for jewel in regional_jewel_templates(region_key):
        items.append(
            ShopEquipment(
                jewel.template_id,
                jewel.display_name,
                jewel.slot,
                shop_equipment_price(region_key, jewel.slot, character_level),
                None,
                jewel.region_id,
            )
        )
    return tuple(items)


@dataclass(frozen=True, slots=True)
class ShopConsumable:
    consumable_id: str
    name: str
    family: ConsumableFamily
    price: int
    daily_limit: int


def shop_consumables(region_key: str) -> tuple[ShopConsumable, ...]:
    """Cura, Antídoto e Purificação da Região e, nas duas primeiras, o Frasco Reforçado."""
    price = potion_price(region_key)
    found = [
        definition
        for definition in CONSUMABLE_CATALOG.values()
        if definition.family in DAILY_PURCHASE_LIMITS
        and REGION_KEY_BY_DISPLAY.get(definition.region or "") == region_key
    ]
    found.sort(key=lambda d: (list(DAILY_PURCHASE_LIMITS).index(d.family), d.id))
    entries = [
        ShopConsumable(d.id, d.name, d.family, price, DAILY_PURCHASE_LIMITS[d.family])
        for d in found
    ]
    if region_key in SHOP_BELT_UPGRADES:
        item_id, crowns = SHOP_BELT_UPGRADES[region_key]
        upgrade = CONSUMABLE_CATALOG[item_id]
        # No balcão, sem o número do espaço (autor, 2027-01-01).
        name = upgrade.name.split(" (")[0]
        entries.append(ShopConsumable(upgrade.id, name, upgrade.family, crowns, 1))
    return tuple(entries)


def shop_elixirs(region_key: str) -> tuple[ShopConsumable, ...]:
    """Os Elixires do Grau da Região, sem estoque nem limite diário (autor, 2027-01-01)."""
    grade = REGION_ORDER.index(region_key) + 1
    return tuple(
        ShopConsumable(item.id, item.name, ConsumableFamily.ELIXIR, item.price, 99)
        for item in ELIXIRS.values()
        if item.grade == grade
    )


def shop_consumable(consumable_id: str) -> tuple[str, ShopConsumable] | None:
    """Localiza um consumível à venda em qualquer Refúgio com loja."""
    for region_key in SHOP_REGIONS:
        for entry in shop_consumables(region_key):
            if entry.consumable_id == consumable_id:
                return region_key, entry
    return None


def shop_equipment_item(
    template_id: str, character_level: int | None = None
) -> tuple[str, ShopEquipment] | None:
    for region_key in SHOP_REGIONS:
        for entry in shop_equipment(region_key, character_level):
            if entry.template_id == template_id:
                return region_key, entry
    return None


def stock_maximum(family: ConsumableFamily) -> int:
    return STOCK_MAXIMUM[family]


def restocked(
    quantity: int, restocked_at: datetime, maximum: int, now: datetime
) -> tuple[int, datetime]:
    """Estoque depois da reposição diária.

    Se ``now`` está em outro dia do jogo (ciclo das 06:00) que ``restocked_at``, o estoque
    volta ao máximo e a âncora passa a ser ``now``. No mesmo dia, nada muda. Devolve também
    a âncora: o instante da última reposição ou da última compra no dia.
    """
    if daily_cycle(restocked_at) != daily_cycle(now):
        return maximum, now
    return min(quantity, maximum), restocked_at


def consumable_buyback_price(consumable_id: str) -> int | None:
    """Quanto Sila paga por unidade.

    Poção, Antídoto e Purificação: 25% do preço da loja. Os demais (Vigor, Proteção,
    Dissipador, Resguardo): 25% do valor calculado pela receita.
    """
    definition = CONSUMABLE_CATALOG.get(consumable_id)
    if definition is None:
        return None
    if definition.family in DAILY_PURCHASE_LIMITS:
        region_key = REGION_KEY_BY_DISPLAY.get(definition.region or "")
        return buyback_price(potion_price(region_key)) if region_key else None
    for recipe in RECIPE_BY_ID.values():
        if recipe.output_kind == "consumable" and recipe.output_id == consumable_id:
            return _crafted_buyback_price(recipe)
    return None


# Tabela aprovada pelo autor em 2026-12-22: 25% de ``ceil(1,5 × (materiais × P + taxa))``.
_ROMAN = ("i", "ii", "iii", "iv", "v", "vi")
_RARITY_KEY = {"Comum": "Comum", "Rara": "Raro", "Raro": "Raro", "Épica": "Épico", "Épico": "Épico"}


def material_buyback_price(material_id: str) -> int | None:
    """25% do preço do Material. Núcleos, Materiais especiais e de Flagelo não têm preço."""
    parts = material_id.split(".")
    if len(parts) != 3 or parts[0] != "material":
        return None
    region_key, stem = parts[1], parts[2]
    if region_key not in REGION_MAX_LEVEL or stem.startswith("nucleo"):
        return None
    multiplier = 1
    for prefix, factor in (
        ("fragmento_aprimoramento_", FRAGMENT_PRICE_MULTIPLIER),
        ("catalisador_elite_", CATALYST_PRICE_MULTIPLIER),
    ):
        if stem.startswith(prefix):
            tail = stem.removeprefix(prefix)
            if tail not in _ROMAN:
                return None
            # Fragmentos e Catalisadores usam o prefixo ``tdo``: a Região vem do numeral.
            region_key, multiplier = REGION_ORDER[_ROMAN.index(tail)], factor
    return buyback_price(multiplier * material_price(region_key))


def _crafted_buyback_price(recipe) -> int | None:
    """Valor do que se fabrica com Materiais fixos e taxa fixa (runa, encantamento, poção)."""
    if recipe.fixed_crown_cost is None:
        return None
    total = recipe.fixed_crown_cost
    for requirement in recipe.fixed_materials:
        parts = requirement.material_id.split(".")
        # 25% arredonda para cima; aqui entra o preço cheio P do Material.
        if material_buyback_price(requirement.material_id) is None:
            return None
        stem = parts[2]
        if stem.startswith(("fragmento_aprimoramento_", "catalisador_elite_")):
            region_key = REGION_ORDER[_ROMAN.index(stem.rsplit("_", 1)[1])]
            factor = (
                FRAGMENT_PRICE_MULTIPLIER
                if stem.startswith("fragmento")
                else CATALYST_PRICE_MULTIPLIER
            )
        else:
            region_key, factor = parts[1], 1
        total += requirement.quantity * factor * material_price(region_key)
    return buyback_price(ceil_int(EQUIPMENT_MARKUP * D(total)))


def recipe_fee(recipe: RecipeDefinition, item_level: int, discount: int = 0) -> int:
    """Taxa em Coroas da Receita com o desconto do Arquivo do Véu (``discount`` em %).

    O desconto para no valor em que fabricar e vender na loja daria lucro: a taxa nunca fica
    abaixo do que a loja paga pelo item menos o que ela pagaria pelos Materiais usados.
    """
    full = recipe_crown_cost(recipe, item_level)
    reduced = discounted(full, discount)
    if reduced == full:
        return full
    sale = recipe_sale_price(recipe, item_level)
    if sale is None:
        return reduced
    materials = sum(
        item.quantity * (material_buyback_price(item.material_id) or 0)
        for item in recipe_materials(recipe, item_level)
    )
    return min(full, max(reduced, sale - materials))


def recipe_sale_price(recipe: RecipeDefinition, item_level: int) -> int | None:
    """Quanto a loja paga pelo que a Receita fabrica; ``None`` se ela não compra."""
    if recipe.output_kind == "equipment":
        if recipe.rarity is None or recipe.output_slot is None:
            return None
        reference = equipment_reference_price(recipe.rarity, recipe.output_slot, item_level)
        return None if reference is None else buyback_price(reference)
    if recipe.output_kind == "consumable":
        return consumable_buyback_price(recipe.output_id)
    if recipe.output_kind == "material":
        return None  # componente de Ofício: só entre jogadores
    return _crafted_buyback_price(recipe)


def stack_buyback_price(family: str, rarity: str, grade: int) -> int | None:
    """Runa, Encantamento ou Receita guardados como pilha. Sem receita, Sila não compra."""
    wanted = _RARITY_KEY.get(rarity)
    learned = recipe_for_item_family(family)
    if learned is not None:
        # Importado aqui: ``recipe_gate`` usa os preços deste módulo.
        from asterion.domain.recipe_gate import NO_BUYBACK_TIERS, rarity_tier

        if rarity_tier(learned) in NO_BUYBACK_TIERS:
            return None
        if learned.output_kind == "equipment":
            if learned.rarity is None or learned.output_slot is None:
                return None
            reference = equipment_reference_price(
                learned.rarity, learned.output_slot, 10 * learned.grade
            )
            return None if reference is None else buyback_price(reference)
        if learned.output_kind == "consumable":
            return consumable_buyback_price(learned.output_id)
        return _crafted_buyback_price(learned)
    for recipe in RECIPE_BY_ID.values():
        if (
            recipe.output_kind in ("rune", "enchantment")
            and recipe.output_family == family
            and recipe.grade == grade
            and _RARITY_KEY.get(recipe.rarity) == wanted
        ):
            return _crafted_buyback_price(recipe)
    return None
