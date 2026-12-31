"""Onde conseguir cada Material, em uma linha, para a tela de Receita."""

from __future__ import annotations

from asterion.application.dungeons import DUNGEON_FAMILIES, LAIR_FAMILIES
from asterion.domain.flagelos import REGIONS as FLAGELO_REGIONS
from asterion.domain.professions import BASIC_MATERIALS, COMPONENT_NAMES


def material_hint(material_id: str) -> str | None:
    if material_id in COMPONENT_NAMES:
        return "Fabricado por um Ofício ou comprado no Mercado"
    for region in FLAGELO_REGIONS:
        if material_id == region.flagelo.fragment_material_id:
            return f"Flagelo {region.flagelo.name}"
    for family in DUNGEON_FAMILIES.values():
        if material_id == family.core_id:
            return f"Masmorra {family.name}, {family.region_display}"
    for family in LAIR_FAMILIES.values():
        if material_id == family.core_id:
            return f"Chefe da História: {family.name}"
    if "catalisador_elite" in material_id:
        return "Criaturas incomuns e Elite, Masmorra e desmontar Épico ou melhor"
    if "fragmento_aprimoramento" in material_id:
        return "Criaturas, Masmorra, loja da Região e desmontar Raro ou melhor"
    if material_id in BASIC_MATERIALS:
        return "Criaturas e loja da Região, Masmorra e desmontar"
    return None
