"""Loja NPC (Sila, Refúgio do Ocaso): preços, catálogo e limites.

Decisões do autor de 2026-12-10 (docs/decisoes/FINAL_ECONOMIA.md, Item 3). Marcadas
"sem fonte" na decisão: preço de Material, nível dos itens, limites diários, compra de
volta de Raro/Épico.

- Material (por unidade): ``P(R) = ceil(0,05 × C(nível máximo da Região))``.
  Fragmento = 2×P, Catalisador = 4×P. Núcleo não tem preço.
- Equipamento: ``ceil(1,5 × (Σ Materiais × P + taxa em Coroas))``, taxa no nível do item.
- Poção de Cura: ``ceil(0,25 × C(nível máximo))``; Antídoto e Purificação, o mesmo preço.
- Compra de volta: 25% do preço de referência do próprio item, com ``ceil``.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from asterion.domain.chronicle import daily_cycle
from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.domain.economy import ceil_crowns, crowns_per_level
from asterion.domain.professions import (
    RARITY_COST_FACTORS,
    RARITY_COSTS_PER_SW,
    SLOT_ECONOMY_SW,
)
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

# Refúgios com loja implementada (Regiões 2 a 6: pendência de conteúdo).
SHOP_REGIONS = ("tdo",)

# Estoque renovável da loja. Estoque máximo = limite diário da família (decisão do autor).
# Reposição: a loja inteira volta ao máximo uma vez por dia, no mesmo corte das 06:00 do
# limite diário (``daily_cycle``).
STOCK_MAXIMUM = {
    ConsumableFamily.HEALING: 5,
    ConsumableFamily.ANTIDOTE: 3,
    ConsumableFamily.PURIFICATION: 3,
}


# Equipamento: 3 unidades de cada peça, repostas no mesmo corte diário (autor, 2026-12-21).
EQUIPMENT_STOCK_MAXIMUM = 3


def region_of_level(level: int) -> str:
    """Região cujo intervalo de nível contém ``level`` (1-10 Ocaso, 11-20 Vales...)."""
    if not 1 <= level <= 60:
        raise ValueError("Item level must be between 1 and 60.")
    return REGION_ORDER[(level - 1) // 10]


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


@dataclass(frozen=True, slots=True)
class ShopEquipment:
    template_id: str
    display_name: str
    slot: str
    price: int
    weapon_type_id: str | None = None
    region_id: str | None = None


def shop_equipment(region_key: str) -> tuple[ShopEquipment, ...]:
    """Os 42 Comuns da Região (20 armas, 16 armaduras, 3 Selos, 3 Relicários)."""
    level = REGION_MAX_LEVEL[region_key]
    items: list[ShopEquipment] = []
    for weapon in regional_weapon_templates(region_key):
        slot = weapon_definition(weapon.weapon_type_id).persisted_item_slot
        items.append(
            ShopEquipment(
                weapon.template_id,
                weapon.display_name,
                slot,
                equipment_reference_price("Comum", slot, level) or 0,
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
                equipment_reference_price("Comum", armor.slot, level) or 0,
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
                equipment_reference_price("Comum", jewel.slot, level) or 0,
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
    """Poção de Cura, Antídoto e Purificação da Região (Poção de Vigor fica de fora)."""
    price = potion_price(region_key)
    found = [
        definition
        for definition in CONSUMABLE_CATALOG.values()
        if definition.family in DAILY_PURCHASE_LIMITS
        and REGION_KEY_BY_DISPLAY.get(definition.region or "") == region_key
    ]
    found.sort(key=lambda d: (list(DAILY_PURCHASE_LIMITS).index(d.family), d.id))
    return tuple(
        ShopConsumable(d.id, d.name, d.family, price, DAILY_PURCHASE_LIMITS[d.family])
        for d in found
    )


def shop_consumable(consumable_id: str) -> tuple[str, ShopConsumable] | None:
    """Localiza um consumível à venda em qualquer Refúgio com loja."""
    for region_key in SHOP_REGIONS:
        for entry in shop_consumables(region_key):
            if entry.consumable_id == consumable_id:
                return region_key, entry
    return None


def shop_equipment_item(template_id: str) -> tuple[str, ShopEquipment] | None:
    for region_key in SHOP_REGIONS:
        for entry in shop_equipment(region_key):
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
    """25% do preço da Poção/Antídoto/Purificação da Região do consumível."""
    definition = CONSUMABLE_CATALOG.get(consumable_id)
    if definition is None or definition.family not in DAILY_PURCHASE_LIMITS:
        return None
    region_key = REGION_KEY_BY_DISPLAY.get(definition.region or "")
    if region_key is None:
        return None
    return buyback_price(potion_price(region_key))
