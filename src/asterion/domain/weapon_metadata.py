"""Canonical weapon metadata catalog from the approved global contract."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Any

from asterion.domain.flagelo_catalog import RECIPE_TO_WEAPON_TYPE as _FLAGELO_RECIPE_WEAPONS
from asterion.domain.flagelo_catalog import WEAPON_ROWS as _FLAGELO_WEAPON_ROWS

WEAPON_FORM_LABELS = {
    "weapon.form.sword": "Espada",
    "weapon.form.dagger": "Adaga",
    "weapon.form.throwing_dagger": "Adaga de Arremesso",
    "weapon.form.axe": "Machado",
    "weapon.form.hammer": "Martelo",
    "weapon.form.spear": "Lança",
    "weapon.form.bow": "Arco",
    "weapon.form.crossbow": "Besta",
    "weapon.form.staff": "Cajado",
    # v1.0.0 Proficiências catalog: identities the previous forms could not describe.
    # "weapon.form.rod" (Bastão) was consolidated into Cajado; no template used it.
    "weapon.form.chakram": "Chakram",
    "weapon.form.double_blade": "Lâmina Dupla",
    "weapon.form.halberd": "Alabarda",
    "weapon.form.javelin": "Azagaia",
    "weapon.form.scepter": "Cetro",
    "weapon.form.orb": "Orbe",
    "weapon.form.shield": "Escudo",
}
HANDEDNESS_LABELS = {
    "weapon.hands.one": "1 mão",
    "weapon.hands.two": "2 mãos",
}
SLOT_ELIGIBILITY_TO_ITEM_SLOT = {
    "weapon.slot.main_only": "Principal",
    "weapon.slot.secondary_only": "Secundária",
    "weapon.slot.main_two_handed": "2H",
}
SLOT_ELIGIBILITY_LABELS = {
    "weapon.slot.main_only": "Principal ou Secundária",
    "weapon.slot.secondary_only": "Principal ou Secundária",
    "weapon.slot.main_two_handed": "Duas Mãos",
}
COMPATIBILITY_LABELS = {
    "weapon.compat.melee": "Corpo a corpo",
    "weapon.compat.bow": "Arco",
    "weapon.compat.crossbow": "Besta",
    "weapon.compat.ranged": "À distância",
    "weapon.compat.magic": "Mágica",
}
# Contrato v1.2.0 §5: os 3 grupos de arma (decisão do autor, 2026-12-07). Todo
# arma tem exatamente 1 tag de grupo; Escudo fica fora dos 3 grupos (lista vazia).
# Arco e Besta mantêm a tag de subtipo (bow/crossbow) além de ``ranged``.
GROUP_MELEE = "weapon.compat.melee"
GROUP_RANGED = "weapon.compat.ranged"
GROUP_MAGIC = "weapon.compat.magic"
WEAPON_GROUP_TAGS = (GROUP_MELEE, GROUP_RANGED, GROUP_MAGIC)
WEAPON_GROUP_LABELS = {
    GROUP_MELEE: "Corpo a corpo",
    GROUP_RANGED: "À distância",
    GROUP_MAGIC: "Mágica",
}
# Tags de Arte (``weapon_requirement``): só as que as Artes publicadas consultam.
ART_COMPATIBILITY_TAGS = ("weapon.compat.melee", "weapon.compat.bow", "weapon.compat.crossbow")
_VALID_FORMS = frozenset(WEAPON_FORM_LABELS)
_VALID_HANDS = frozenset(HANDEDNESS_LABELS)
_VALID_SLOTS = frozenset(SLOT_ELIGIBILITY_TO_ITEM_SLOT)
_VALID_TAGS = frozenset(COMPATIBILITY_LABELS)
VALID_COMPATIBILITY_TAGS = _VALID_TAGS


@dataclass(frozen=True, slots=True)
class WeaponDefinition:
    weapon_type_id: str
    item_name: str
    weapon_form: str
    handedness: str
    slot_eligibility: str
    compatibility_tags: frozenset[str]

    def __post_init__(self) -> None:
        if not self.weapon_type_id or self.weapon_type_id not in _CANONICAL_WEAPON_IDS:
            raise ValueError("Unknown canonical weapon type ID.")
        if not self.item_name or self.weapon_form not in _VALID_FORMS:
            raise ValueError("Canonical weapons require a known form and item name.")
        if self.handedness not in _VALID_HANDS or self.slot_eligibility not in _VALID_SLOTS:
            raise ValueError("Canonical weapons require explicit hands and slot eligibility.")
        # An empty set is an explicit declaration: the item satisfies no Art
        # weapon requirement (Focos Arcanos and Escudo in the v1.0.0 catalog).
        if not isinstance(self.compatibility_tags, frozenset) or not (
            self.compatibility_tags <= _VALID_TAGS
        ):
            raise ValueError("Canonical weapons require explicit compatibility tags.")
        groups = self.compatibility_tags & set(WEAPON_GROUP_TAGS)
        if self.weapon_form == "weapon.form.shield":
            if self.compatibility_tags:
                raise ValueError("Shield is outside the three weapon groups.")
        elif len(groups) != 1:
            raise ValueError("Canonical weapons require exactly one weapon group tag.")
        if self.compatibility_tags & {"weapon.compat.bow", "weapon.compat.crossbow"} and (
            GROUP_RANGED not in self.compatibility_tags
        ):
            raise ValueError("Bow and crossbow are ranged subtypes.")
        expected_item_slot = SLOT_ELIGIBILITY_TO_ITEM_SLOT[self.slot_eligibility]
        if self.handedness == "weapon.hands.two" and expected_item_slot != "2H":
            raise ValueError("Two-handed weapons must declare the two-handed main slot.")
        if self.handedness == "weapon.hands.one" and expected_item_slot == "2H":
            raise ValueError("One-handed weapons cannot declare the two-handed main slot.")

    @property
    def form_label(self) -> str:
        return WEAPON_FORM_LABELS[self.weapon_form]

    @property
    def handedness_label(self) -> str:
        return HANDEDNESS_LABELS[self.handedness]

    @property
    def slot_label(self) -> str:
        if self.weapon_form == "weapon.form.shield":
            return "Secundária"
        return SLOT_ELIGIBILITY_LABELS[self.slot_eligibility]

    @property
    def persisted_item_slot(self) -> str:
        return SLOT_ELIGIBILITY_TO_ITEM_SLOT[self.slot_eligibility]

    @property
    def compatibility_label(self) -> str:
        """Compatibilidade de Artes: só as tags que Artes consultam (sem o grupo)."""
        return ", ".join(
            COMPATIBILITY_LABELS[tag]
            for tag in ART_COMPATIBILITY_TAGS
            if tag in self.compatibility_tags
        )

    @property
    def weapon_group(self) -> str | None:
        """Tag do grupo (corpo a corpo, à distância, mágica); ``None`` para o Escudo."""
        for tag in WEAPON_GROUP_TAGS:
            if tag in self.compatibility_tags:
                return tag
        return None


_CANONICAL_WEAPON_ROWS = (
    (
        "weapon.type.tdo.arma_caminhante",
        "Arma do Caminhante",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.tdo.guarda_caminhante",
        "Adaga do Caminhante",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.tdo.arma_pesada_caminhante",
        "Arma Pesada do Caminhante",
        "weapon.form.bow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.bow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.tdo.guarda_primeiro_selo",
        "Martelo do Primeiro Selo",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.vde.arma_vale",
        "Arma do Vale",
        "weapon.form.axe",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.vde.guarda_enredada",
        "Adaga de Raiz Enredada",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.vde.arma_pesada_lacos",
        "Arma Pesada dos Laços",
        "weapon.form.crossbow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.crossbow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.vde.guarda_no_antigo",
        "Espada do Nó Antigo",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.nareth.arma_meridiano",
        "Arma do Meridiano",
        "weapon.form.spear",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.nareth.guarda_marco",
        "Adaga de Fronteira",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.nareth.arma_pesada_horizonte",
        "Arma Pesada do Horizonte",
        "weapon.form.bow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.bow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.nareth.guarda_camara_invertida",
        "Espada da Câmara Invertida",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.nareth.guarda_referencia",
        "Martelo da Referência",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.varzeas.arma_dique",
        "Arma do Dique",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.varzeas.guarda_salmoura",
        "Adaga de Salmoura",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.varzeas.arma_pesada_transferencia",
        "Arma Pesada de Transferência",
        "weapon.form.crossbow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.crossbow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.varzeas.guarda_transferencia",
        "Espada de Transferência",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.altos.arma_contrapeso",
        "Arma do Contrapeso",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.altos.guarda_escora",
        "Machado da Viga",
        "weapon.form.axe",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.altos.arma_pesada_pedreira",
        "Arma Pesada da Pedreira",
        "weapon.form.crossbow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.crossbow", "weapon.compat.ranged"),
    ),
    (
        "equipment.altos.campaign.p30.guarda_contraforte_final",
        "Martelo do Contraforte Final",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "equipment.altos.special.guarda_ordem_profunda",
        "Espada da Ordem Profunda",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "equipment.confins.campaign.p36.guarda_ultimo_protocolo",
        "Martelo das Regras Finais",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "equipment.confins.special.guarda_duas_versoes",
        "Espada das Duas Versões",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    # Confins do Véu §19.2 blacksmith weapons (contract v1.1.0 §9.7); no recipe yet.
    (
        "craft.confins.ferreiro.principal.lamina_baliza",
        "Lâmina de Baliza",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "craft.confins.ferreiro.secundaria.guarda_marcha",
        "Adaga da Longa Marcha",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        ("weapon.compat.melee",),
    ),
    (
        "craft.confins.ferreiro.2h.arco_retorno",
        "Arco do Retorno",
        "weapon.form.bow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.bow", "weapon.compat.ranged"),
    ),
)
# v1.0.0 base catalog (Proficiências): one template per concrete identity. Starting
# equipment uses six of them; none is in a drop pool. Focos Arcanos and Escudo
# declare no Art compatibility tag.
_BASE_WEAPON_ROWS = (
    (
        "weapon.type.base.espada",
        "Espada",
        "weapon.form.sword",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.espada_de_guerra",
        "Espada de Guerra",
        "weapon.form.sword",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.adaga",
        "Adaga",
        "weapon.form.dagger",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.adaga_de_arremesso",
        "Adaga de Arremesso",
        "weapon.form.throwing_dagger",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.ranged",),
    ),
    (
        "weapon.type.base.chakram",
        "Chakram",
        "weapon.form.chakram",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.ranged",),
    ),
    (
        "weapon.type.base.lamina_dupla",
        "Lâmina Dupla",
        "weapon.form.double_blade",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.maca",
        "Martelo",
        "weapon.form.hammer",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.martelo_de_guerra",
        "Martelo de Guerra",
        "weapon.form.hammer",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.machado",
        "Machado",
        "weapon.form.axe",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.machado_de_guerra",
        "Machado de Guerra",
        "weapon.form.axe",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.lanca",
        "Lança",
        "weapon.form.spear",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.alabarda",
        "Alabarda",
        "weapon.form.halberd",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.melee",),
    ),
    (
        "weapon.type.base.azagaia",
        "Azagaia",
        "weapon.form.javelin",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.ranged",),
    ),
    (
        "weapon.type.base.arco",
        "Arco",
        "weapon.form.bow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.bow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.base.besta_de_mao",
        "Besta de Mão",
        "weapon.form.crossbow",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.crossbow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.base.besta_pesada",
        "Besta Pesada",
        "weapon.form.crossbow",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.crossbow", "weapon.compat.ranged"),
    ),
    (
        "weapon.type.base.cetro",
        "Cetro",
        "weapon.form.scepter",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.magic",),
    ),
    (
        "weapon.type.base.orbe",
        "Orbe",
        "weapon.form.orb",
        "weapon.hands.one",
        "weapon.slot.main_only",
        ("weapon.compat.magic",),
    ),
    (
        "weapon.type.base.cajado",
        "Cajado",
        "weapon.form.staff",
        "weapon.hands.two",
        "weapon.slot.main_two_handed",
        ("weapon.compat.magic",),
    ),
    (
        "weapon.type.base.escudo",
        "Escudo",
        "weapon.form.shield",
        "weapon.hands.one",
        "weapon.slot.secondary_only",
        (),
    ),
)
# O Despertar dos Flagelos: as 20 armas de cada conjunto copiam a arma base do mesmo tipo.
_BASE_ROW_BY_ID = {row[0]: row for row in _BASE_WEAPON_ROWS}
_ALL_WEAPON_ROWS = (
    *_CANONICAL_WEAPON_ROWS,
    *_BASE_WEAPON_ROWS,
    *(
        (weapon_id, name, *_BASE_ROW_BY_ID[base_id][2:])
        for weapon_id, name, base_id in _FLAGELO_WEAPON_ROWS
    ),
)
_CANONICAL_WEAPON_IDS = frozenset(row[0] for row in _ALL_WEAPON_ROWS)
WEAPON_DEFINITIONS = MappingProxyType(
    {
        weapon_id: WeaponDefinition(
            weapon_id,
            item_name,
            weapon_form,
            handedness,
            slot_eligibility,
            frozenset(compatibility_tags),
        )
        for (
            weapon_id,
            item_name,
            weapon_form,
            handedness,
            slot_eligibility,
            compatibility_tags,
        ) in _ALL_WEAPON_ROWS
    }
)


class WeaponMetadataStatus(StrEnum):
    CANONICAL = "canonical"
    UNMAPPED = "unmapped"


@dataclass(frozen=True, slots=True)
class WeaponMetadataResolution:
    status: WeaponMetadataStatus
    definition: WeaponDefinition | None = None


def weapon_definition(weapon_type_id: str | None) -> WeaponDefinition | None:
    if not isinstance(weapon_type_id, str):
        return None
    return WEAPON_DEFINITIONS.get(weapon_type_id)


def resolve_weapon_metadata(payload: Mapping[str, Any] | None) -> WeaponMetadataResolution:
    """Resolve only by stable canonical identity; never infer from display data."""
    raw_id = payload.get("weapon_type_id") if isinstance(payload, Mapping) else None
    definition = weapon_definition(raw_id)
    if definition is None:
        return WeaponMetadataResolution(WeaponMetadataStatus.UNMAPPED)
    return WeaponMetadataResolution(WeaponMetadataStatus.CANONICAL, definition)


_RECIPE_PREFIX_TO_WEAPON_ID = {
    "recipe.tdo.blacksmith.walker_weapon": "weapon.type.tdo.arma_caminhante",
    "recipe.tdo.blacksmith.walker_guard": "weapon.type.tdo.guarda_caminhante",
    "recipe.tdo.blacksmith.walker_greatweapon": "weapon.type.tdo.arma_pesada_caminhante",
    "recipe.vde.blacksmith.vale_weapon": "weapon.type.vde.arma_vale",
    "recipe.vde.blacksmith.entwined_guard": "weapon.type.vde.guarda_enredada",
    "recipe.vde.blacksmith.bonds_greatweapon": "weapon.type.vde.arma_pesada_lacos",
    "recipe.nareth.blacksmith.meridian_weapon": "weapon.type.nareth.arma_meridiano",
    "recipe.nareth.blacksmith.marker_guard": "weapon.type.nareth.guarda_marco",
    "recipe.nareth.blacksmith.horizon_greatweapon": (
        "weapon.type.nareth.arma_pesada_horizonte"
    ),
    "recipe.varzeas.blacksmith.dike_weapon": "weapon.type.varzeas.arma_dique",
    "recipe.varzeas.blacksmith.brine_guard": "weapon.type.varzeas.guarda_salmoura",
    "recipe.varzeas.blacksmith.transfer_greatweapon": (
        "weapon.type.varzeas.arma_pesada_transferencia"
    ),
}
_EXACT_RECIPE_TO_WEAPON_ID = {
    "recipe.tdo.galerias.guarda_primeiro_selo": "weapon.type.tdo.guarda_primeiro_selo",
    "recipe.vde.santuario.guarda_no_antigo": "weapon.type.vde.guarda_no_antigo",
    "recipe.nareth.observatorio.guarda_referencia": "weapon.type.nareth.guarda_referencia",
    "recipe.altos.bastilha.guarda_ordem_profunda": (
        "equipment.altos.special.guarda_ordem_profunda"
    ),
    "recipe.confins.contradicoes.guarda_duas_versoes": (
        "equipment.confins.special.guarda_duas_versoes"
    ),
    **_FLAGELO_RECIPE_WEAPONS,
}


# Receitas do catálogo regional: ``recipe.<região>.blacksmith.weapon_<tipo>.<raridade>``.
_REGIONAL_WEAPON_RECIPE = re.compile(
    r"recipe\.[a-z]+\.blacksmith\.weapon_([a-z_]+)\.(?:comum|raro|epico)"
)


def weapon_type_id_for_recipe(recipe_id: str | None) -> str | None:
    """Bind explicit current recipe IDs to canonical weapon identities."""
    if not isinstance(recipe_id, str):
        return None
    exact = _EXACT_RECIPE_TO_WEAPON_ID.get(recipe_id)
    if exact is not None:
        return exact
    regional = _REGIONAL_WEAPON_RECIPE.fullmatch(recipe_id)
    if regional is not None:
        weapon_id = f"weapon.type.base.{regional.group(1)}"
        return weapon_id if weapon_id in WEAPON_DEFINITIONS else None
    for suffix in ("comum", "raro", "epico"):
        prefix = recipe_id.removesuffix(f".{suffix}")
        weapon_id = _RECIPE_PREFIX_TO_WEAPON_ID.get(prefix)
        if weapon_id is not None:
            return weapon_id
    return None


_REWARD_SOURCE_TO_WEAPON_ID = {
    "p18.o_arconte_invertido:equipment:1": "weapon.type.nareth.guarda_camara_invertida",
    "p24.a_matriz_rubra:equipment:guard": "weapon.type.varzeas.guarda_transferencia",
}


def weapon_type_id_for_reward_source(source_key: str | None) -> str | None:
    if not isinstance(source_key, str):
        return None
    return _REWARD_SOURCE_TO_WEAPON_ID.get(source_key)
