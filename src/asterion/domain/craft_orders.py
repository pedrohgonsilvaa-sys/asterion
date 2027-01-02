"""Encomendas: pedidos com pagamento guardado (decisões do autor, 2026-12-31 e 2027-01-01).

Dois tipos: Fabricação (o cliente guarda materiais, taxa e pagamento; um artesão com nível
fabrica na hora) e Item (o cliente guarda o pagamento; quem tiver o item entrega). Até 3
abertas por jogador, 7 dias; o que sobra volta para o dono.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

from asterion.domain.consumables import CONSUMABLE_CATALOG
from asterion.domain.equipment_modifications import ENCHANTMENT_FAMILIES
from asterion.domain.item_names import rune_title
from asterion.domain.professions import (
    COMPONENT_NAMES,
    MATERIAL_NAMES,
    RECIPE_DEFINITIONS,
    RecipeDefinition,
    is_mastery,
)

ORDER_SLOTS = 3
ORDER_DURATION = timedelta(days=7)
REGION_KEYS = ("tdo", "vde", "nareth", "varzeas", "altos", "confins")
_ROMAN = ("i", "ii", "iii", "iv", "v", "vi")
MAX_QUANTITY = 999

_OUTPUT_KINDS = ("equipment", "consumable", "rune", "enchantment", "material")


def recipe_orderable(recipe: RecipeDefinition) -> bool:
    """Tudo o que se fabrica por Receita, menos a Mestria; em material, só Componente."""
    return (
        recipe.output_kind in _OUTPUT_KINDS
        and recipe.creation_enabled
        and not is_mastery(recipe)
        and (recipe.output_kind != "material" or recipe.output_id in COMPONENT_NAMES)
    )


@dataclass(frozen=True, slots=True)
class CatalogItem:
    """Um item que pode ser pedido. ``region`` 0 é item sem Região."""

    kind: str  # equipment, material, consumable, rune
    category: str  # e, c, m, r, n
    key: str  # nome do equipamento, id do material ou consumível, família
    rarity: str | None
    grade: int
    title: str
    region: int


def _material_region(material_id: str) -> int:
    parts = material_id.split(".")
    if len(parts) < 3:
        return 0
    prefix, tail = parts[1], parts[-1].rsplit("_", 1)[-1]
    if parts[-1].startswith(("catalisador_elite_", "fragmento_aprimoramento_")) and tail in _ROMAN:
        return _ROMAN.index(tail) + 1
    for part in parts[1:3]:
        if part in REGION_KEYS:
            return REGION_KEYS.index(part) + 1
    return REGION_KEYS.index(prefix) + 1 if prefix in REGION_KEYS else 0


def _build_catalog() -> tuple[CatalogItem, ...]:
    found: dict[tuple, CatalogItem] = {}

    def add(item: CatalogItem) -> None:
        found.setdefault((item.kind, item.key, item.rarity, item.grade), item)

    for recipe in RECIPE_DEFINITIONS:
        if not recipe.creation_enabled:
            continue
        if recipe.output_kind == "equipment" and recipe.output_name and not is_mastery(recipe):
            rarity = recipe.rarity or "Comum"
            add(
                CatalogItem(
                    "equipment", "e", recipe.output_name, rarity, recipe.grade,
                    recipe.output_name, recipe.grade,
                )
            )  # fmt: skip
        elif recipe.output_kind in ("rune", "enchantment"):
            enchanting = recipe.name in ENCHANTMENT_FAMILIES
            family = recipe.name if enchanting else recipe.output_family
            if family and recipe.rarity:
                title = family if enchanting else rune_title(family, recipe.grade)
                add(
                    CatalogItem(
                        "rune", "n" if enchanting else "r", family, recipe.rarity,
                        recipe.grade, title, recipe.grade,
                    )
                )  # fmt: skip
    for definition in CONSUMABLE_CATALOG.values():
        add(
            CatalogItem(
                "consumable", "c", definition.id, None, definition.grade,
                definition.name, definition.grade if definition.region else 0,
            )
        )  # fmt: skip
    for material_id, name in MATERIAL_NAMES.items():
        add(CatalogItem("material", "m", material_id, None, 0, name, _material_region(material_id)))
    order = {"e": 0, "c": 1, "m": 2, "r": 3, "n": 4}
    return tuple(
        sorted(
            found.values(),
            key=lambda i: (order[i.category], i.region, i.title, i.rarity or "", i.grade, i.key),
        )
    )


CATALOG: tuple[CatalogItem, ...] = _build_catalog()


def catalog_filter(category: str, region: int) -> tuple[int, ...]:
    """Posições no catálogo; ``a`` é Todos e região 0 é Todas."""
    return tuple(
        position
        for position, item in enumerate(CATALOG)
        if category in ("a", item.category) and (not region or item.region == region)
    )
