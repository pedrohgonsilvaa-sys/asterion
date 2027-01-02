"""Profession progression and the canonical TDO/VDE recipe catalogs."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from decimal import Decimal
from enum import StrEnum
from hashlib import sha256

from asterion.domain import flagelo_catalog
from asterion.domain.consumables import CONSUMABLE_CATALOG
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.content_sets import DUNGEON_SET_OF_FAMILY
from asterion.domain.economy import ceil_crowns, crowns_per_level
from asterion.domain.equipment_modifications import DOUBLE_RUNE_MARK, rune_family_attribute
from asterion.domain.item_names import rune_names_by_family, rune_title
from asterion.domain.regional_equipment import (
    CONTENT_TEMPLATES,
    MISSION_TEMPLATES,
    REGIONAL_TEMPLATES,
    legacy_armor_template,
    regional_template,
)
from asterion.domain.rounding import ceil_int
from asterion.domain.weapon_metadata import weapon_definition

D = Decimal


class ProfessionSlot(StrEnum):
    PRIMARY = "primary"
    SECONDARY = "secondary"


@dataclass(frozen=True, slots=True)
class ProfessionDefinition:
    profession_id: str
    name: str
    descriptor: str
    emoji: str


PROFESSIONS = (
    ProfessionDefinition("blacksmith", "Ferreiro", "Armas e Armaduras", "⚒️"),
    ProfessionDefinition("artificer", "Artífice", "Runas e Encantamentos", "⚙️"),
    ProfessionDefinition("alchemist", "Alquimista", "Consumíveis", "⚗️"),
    ProfessionDefinition("leatherworker", "Curteiro", "Armaduras", "🧵"),
    ProfessionDefinition("jeweler", "Joalheiro", "Acessórios", "💎"),
)
PROFESSION_BY_ID = {entry.profession_id: entry for entry in PROFESSIONS}
PROFESSION_IDS = tuple(entry.profession_id for entry in PROFESSIONS)
SLOT_CAPS = {ProfessionSlot.PRIMARY: 30, ProfessionSlot.SECONDARY: 15}


@dataclass(frozen=True, slots=True)
class MaterialRequirement:
    material_id: str
    quantity: int
    # Sem efeito desde 2026-12-28: o item fabricado sai sempre livre para venda. Continua aqui
    # porque faz parte da assinatura das ofertas de Serviço já publicadas.
    transmits_bind: bool = True


@dataclass(frozen=True, slots=True)
class RecipeDefinition:
    recipe_id: str
    profession_id: str
    name: str
    output_kind: str
    required_level: int
    grade: int = 1
    rarity: str | None = None
    output_name: str | None = None
    output_slot: str | None = None
    output_id: str | None = None
    output_family: str | None = None
    sw: int = 1
    basic_materials: int = 0
    primary_material_id: str | None = None
    secondary_material_id: str | None = None
    primary_ratio: Decimal = D("0.70")
    fragment_per_sw: int = 0
    catalyst_per_sw: int = 0
    fragment_material_id: str | None = None
    catalyst_material_id: str | None = None
    fixed_materials: tuple[MaterialRequirement, ...] = ()
    fixed_crown_cost: int | None = None
    creation_enabled: bool = True
    unlock_id: str | None = None
    description: str = ""


IRON = "material.tdo.ferro_de_fuligem"
LEATHER = "material.tdo.couro_escoriado"
HERB = "material.tdo.erva_cinzenta"
RESIDUE = "material.tdo.residuo_ocaso"
CATALYST_I = "material.tdo.catalisador_elite_i"
FRAGMENT_I = "material.tdo.fragmento_aprimoramento_i"
CRYPT_CORE = "material.tdo.nucleo_cripta_ocaso"
GALLERIES_CORE = "material.tdo.nucleo_galerias_vigia"
VIGIA_CORE = "material.tdo.nucleo_vigia_partido"
MATRIARCH_CORE = "material.vde.nucleo_matriarca_das_raizes"
FOSSO_CORE = "material.vde.nucleo_fosso_raizes"
SANCTUARY_CORE = "material.vde.nucleo_no_antigo"
VDE_IRON = "material.vde.ferro_enredado"
VDE_LEATHER = "material.vde.couro_musgoso"
VDE_HERB = "material.vde.erva_de_turfa"
VDE_RESIN = "material.vde.resina_enredada"
VDE_CATALYST_II = "material.vde.catalisador_elite_ii"
VDE_FRAGMENT_II = "material.vde.fragmento_aprimoramento_ii"
NARETH_BRONZE = "material.nareth.bronze_de_marco"
NARETH_LEATHER = "material.nareth.couro_de_horizonte"
NARETH_HERB = "material.nareth.erva_de_vento"
NARETH_POWDER = "material.nareth.po_de_eixo"
NARETH_CATALYST_III = "material.nareth.catalisador_elite_iii"
NARETH_FRAGMENT_III = "material.nareth.fragmento_aprimoramento_iii"
NARETH_GALLERIES_CORE = "material.nareth.nucleo_galerias_meridiano"
NARETH_OBSERVATORY_CORE = "material.nareth.nucleo_observatorio_afundado"
NARETH_ARCHON_CORE = "material.nareth.nucleo_arconte_invertido"
VARZEAS_IRON = "material.varzeas.ferro_de_salmoura"
VARZEAS_LEATHER = "material.varzeas.couro_de_varzea"
VARZEAS_REAGENT = "material.varzeas.junco_ferruginoso"
VARZEAS_ESSENCE = "material.varzeas.soro_antigo"
VARZEAS_CATALYST_IV = "material.varzeas.catalisador_elite_iv"
VARZEAS_FRAGMENT_IV = "material.varzeas.fragmento_aprimoramento_iv"
VARZEAS_INFIRMARY_CORE = "material.varzeas.nucleo_enfermaria_afundada"
VARZEAS_CISTERN_CORE = "material.varzeas.nucleo_cisterna_transferencia"
VARZEAS_MATRIX_CORE = "material.varzeas.nucleo_matriz_rubra"
CATALYST_V = "material.tdo.catalisador_elite_v"
FRAGMENT_V = "material.tdo.fragmento_aprimoramento_v"
CATALYST_VI = "material.tdo.catalisador_elite_vi"
FRAGMENT_VI = "material.tdo.fragmento_aprimoramento_vi"
ALTOS_COLOSSUS_CORE = "material.special.altos.core.colosso_cinereo"
ALTOS_PEDREIRA_CORE = "material.special.altos.core.pedreira_contrapeso"
ALTOS_BASTILHA_CORE = "material.special.altos.core.bastilha_profunda"

MATERIAL_NAMES = {
    IRON: "Ferro de Fuligem",
    LEATHER: "Couro Escoriado",
    HERB: "Erva Cinzenta",
    RESIDUE: "Resíduo do Ocaso",
    CATALYST_I: "Catalisador de Elite I",
    FRAGMENT_I: "Pó de Têmpera I",
    CRYPT_CORE: "Brasa Sepulcral",
    GALLERIES_CORE: "Lanterna Morta",
    VIGIA_CORE: "Olho Partido",
    MATRIARCH_CORE: "Semente Mãe",
    FOSSO_CORE: "Raiz Funda",
    SANCTUARY_CORE: "Nó Vivo",
    NARETH_BRONZE: "Bronze de Marco",
    NARETH_LEATHER: "Couro de Horizonte",
    NARETH_HERB: "Erva de Vento",
    NARETH_POWDER: "Pó de Eixo",
    NARETH_CATALYST_III: "Catalisador de Elite III",
    NARETH_FRAGMENT_III: "Pó de Têmpera III",
    NARETH_GALLERIES_CORE: "Agulha Cega",
    NARETH_OBSERVATORY_CORE: "Lente Submersa",
    NARETH_ARCHON_CORE: "Coroa Invertida",
    VARZEAS_IRON: "Ferro de Salmoura",
    VARZEAS_LEATHER: "Couro de Várzea",
    VARZEAS_REAGENT: "Junco Ferruginoso",
    VARZEAS_ESSENCE: "Soro Antigo",
    VARZEAS_CATALYST_IV: "Catalisador de Elite IV",
    VARZEAS_FRAGMENT_IV: "Pó de Têmpera IV",
    VARZEAS_INFIRMARY_CORE: "Febre Afogada",
    VARZEAS_CISTERN_CORE: "Gota Turva",
    VARZEAS_MATRIX_CORE: "Pulso Rubro",
    "material.altos.ferro_contrapeso": "Ferro de Contrapeso",
    "material.altos.couro_escarpa": "Couro de Escarpa",
    "material.altos.liquen_pedreira": "Líquen de Pedreira",
    "material.altos.cinza_basalto": "Cinza de Basalto",
    "material.confins.ferro_baliza": "Ferro de Baliza",
    "material.confins.couro_marcha": "Couro de Marcha",
    "material.confins.musgo_limiar": "Musgo de Limiar",
    "material.confins.po_referencia": "Pó de Referência",
    "material.tdo.catalisador_elite_vi": "Catalisador de Elite VI",
    FRAGMENT_V: "Pó de Têmpera V",
    "material.tdo.fragmento_aprimoramento_vi": "Pó de Têmpera VI",
    "material.special.confins.core.arquivo_retorno": "Folha do Retorno",
    "material.special.confins.core.camara_contradicoes": "Eco Contrário",
    # Núcleo do Regente Fraturado: nome de exibição aprovado pelo autor.
    "material.special.confins.core.regente_fraturado": "Registro Sobreposto",
    CATALYST_V: "Catalisador de Elite V",
    ALTOS_COLOSSUS_CORE: "Peito do Colosso",
    ALTOS_PEDREIRA_CORE: "Pedra-Lastro",
    ALTOS_BASTILHA_CORE: "Chave Funda",
    VDE_IRON: "Ferro Enredado",
    VDE_LEATHER: "Couro Musgoso",
    VDE_HERB: "Erva de Turfa",
    VDE_RESIN: "Resina Enredada",
    VDE_CATALYST_II: "Catalisador de Elite II",
    VDE_FRAGMENT_II: "Pó de Têmpera II",
    # O Despertar dos Flagelos (especificação V1.0.0 §3): material específico de cada Flagelo.
    # Mesmo texto de ``domain/flagelos.py`` (o teste de catálogo confere).
    "material.flagelo.fragmento_cinza_condensada": "Cinza Densa",
    "material.flagelo.fibra_laco_morto": "Laço Morto",
    "material.flagelo.marco_meridiano_partido": "Marco Partido",
    "material.flagelo.coagulo_salmoura_rubra": "Coágulo Rubro",
    "material.flagelo.peso_fraturado": "Peso Fraturado",
    "material.flagelo.fragmento_leitura_incompativel": "Leitura Avessa",
}

SLOT_ECONOMY_SW = {
    "Principal": 2,
    "Secundária": 1,
    "2H": 3,
    "Cabeça": 1,
    "Torso": 2,
    "Mãos": 1,
    "Pés": 1,
    "Acessório": 2,
    "Artefato": 2,
}
RARITY_REQUIREMENTS = {"Comum": 1, "Raro": 5, "Épico": 12}
RARITY_COST_FACTORS = {"Comum": D("0.25"), "Raro": D("0.35"), "Épico": D("0.50")}
# Autor, 2026-12-28 (itens v0.2.0 §4): Épico 12, Lendário 22 e Mítico 28. Taxa do Lendário:
# C(n)×SW×0,75 (GDD §49). Em equipamento, só as Receitas dos Flagelos chegam a estas raridades.
LEGENDARY_REQUIREMENT = 22
MYTHIC_REQUIREMENT = 28
HIGH_REQUIREMENTS = {"Lendário": LEGENDARY_REQUIREMENT, "Mítico": MYTHIC_REQUIREMENT}
LEGENDARY_COST_FACTOR = D("0.75")
MYTHIC_COST_FACTOR = D("1.50")  # autor, 2026-12-25 (o GDD não definia)
# Taxa menor nas receitas de Grau I (1ª Região), 8ª fase. O Épico fica de fora: com taxa menor,
# fabricar e vender na loja daria lucro.
GRADE_ONE_COST_FACTORS = {"Comum": D("0.15"), "Raro": D("0.21")}
HIGH_COST_FACTORS = {"Lendário": LEGENDARY_COST_FACTOR, "Mítico": MYTHIC_COST_FACTOR}
GRADE_REQUIREMENTS = {1: 1, 2: 3, 3: 6, 4: 9, 5: 12, 6: 15}
RARITY_COSTS_PER_SW = {"Comum": 5, "Raro": 8, "Épico": 10}

# --- Vantagens de todo Ofício, do nível 16 ao 30 (itens v0.2.0 §6, autor, 2026-12-28) ---
COMPONENT_LEVEL = 16  # fabrica o componente que outro Ofício compra
SAVING_LEVEL = 18  # chance de não gastar os materiais básicos
SAVING_CHANCE = D("0.10")
FEE_DISCOUNT_LEVEL = 20
FEE_DISCOUNT = 10  # % da taxa em Coroas
SIGNATURE_LEVEL = 25  # o equipamento mostra "Feito por"
MASTERY_LEVEL = 30
# O Secundário para no Nv. 15 e tem vantagens próprias (autor, 2027-01-01).
SECONDARY_SAVING_LEVEL = 8
SECONDARY_SAVING_CHANCE = D("0.05")
SECONDARY_FEE_LEVEL = 12
SECONDARY_FEE_DISCOUNT = 5
SECONDARY_COMPONENT_LEVEL = 15
# Receitas deste nível em diante pedem 1 componente de outro Ofício.
COMPONENT_NEEDED_FROM = 18

IRON_ALLOY = "material.oficio.liga_temperada"
CURED_STRIP = "material.oficio.tira_curtida"
CUT_GLASS = "material.oficio.vidro_lapidado"
RUNIC_SEAL = "material.oficio.selo_runico"
ALCHEMIC_BATH = "material.oficio.banho_alquimico"
COMPONENT_NAMES = {
    IRON_ALLOY: "Liga Temperada",
    CURED_STRIP: "Tira Curtida",
    CUT_GLASS: "Vidro Lapidado",
    RUNIC_SEAL: "Selo Rúnico",
    ALCHEMIC_BATH: "Banho Alquímico",
}
MATERIAL_NAMES.update(COMPONENT_NAMES)
MATERIAL_NAMES["material.dungeon_key"] = "Chave da Masmorra"
COMPONENT_MADE_BY = {
    "blacksmith": IRON_ALLOY,
    "leatherworker": CURED_STRIP,
    "jeweler": CUT_GLASS,
    "artificer": RUNIC_SEAL,
    "alchemist": ALCHEMIC_BATH,
}
COMPONENT_USED_BY = {
    "jeweler": IRON_ALLOY,
    "blacksmith": CURED_STRIP,
    "alchemist": CUT_GLASS,
    "leatherworker": RUNIC_SEAL,
    "artificer": ALCHEMIC_BATH,
}
MASTERY_PREFIX = "recipe.mestria."


def _equipment_recipes() -> list[RecipeDefinition]:
    rarity_ids = {"Comum": "comum", "Raro": "raro", "Épico": "epico"}
    families = (
        (
            "blacksmith",
            "walker_weapon",
            "Arma do Caminhante",
            "Principal",
            IRON,
            RESIDUE,
            D("0.70"),
        ),
        (
            "blacksmith",
            "walker_guard",
            "Adaga do Caminhante",
            "Secundária",
            IRON,
            RESIDUE,
            D("0.70"),
        ),
        (
            "blacksmith",
            "walker_greatweapon",
            "Arma Pesada do Caminhante",
            "2H",
            IRON,
            RESIDUE,
            D("0.70"),
        ),
        ("blacksmith", "fuligem_helm", "Elmo de Fuligem", "Cabeça", IRON, RESIDUE, D("0.70")),
        ("blacksmith", "fuligem_cuirass", "Couraça de Fuligem", "Torso", IRON, RESIDUE, D("0.70")),
        (
            "blacksmith",
            "fuligem_gauntlets",
            "Manoplas de Fuligem",
            "Mãos",
            IRON,
            RESIDUE,
            D("0.70"),
        ),
        ("blacksmith", "fuligem_steps", "Passos de Fuligem", "Pés", IRON, RESIDUE, D("0.70")),
        ("leatherworker", "ash_hood", "Capuz das Cinzas", "Cabeça", LEATHER, HERB, D("0.70")),
        ("leatherworker", "walker_vest", "Veste do Caminhante", "Torso", LEATHER, HERB, D("0.70")),
        ("leatherworker", "fuligem_gloves", "Luvas de Fuligem", "Mãos", LEATHER, HERB, D("0.70")),
        ("leatherworker", "road_boots", "Botas da Estrada", "Pés", LEATHER, HERB, D("0.70")),
        ("jeweler", "blackened_seal", "Selo Enegrecido", "Acessório", IRON, RESIDUE, D("0.60")),
        ("jeweler", "ash_reliquary", "Relicário de Cinzas", "Artefato", IRON, RESIDUE, D("0.60")),
    )
    recipes = []
    for profession_id, family_id, name, slot, primary, secondary, ratio in families:
        sw = SLOT_ECONOMY_SW[slot]
        for rarity in ("Comum", "Raro", "Épico"):
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.tdo.{profession_id}.{family_id}.{rarity_ids[rarity]}",
                    profession_id=profession_id,
                    name=name,
                    output_kind="equipment",
                    required_level=RARITY_REQUIREMENTS[rarity],
                    rarity=rarity,
                    output_name=name,
                    output_slot=slot,
                    output_id=(
                        template.template_id
                        if (template := legacy_armor_template(slot, name)) is not None
                        else None
                    ),
                    sw=sw,
                    basic_materials=RARITY_COSTS_PER_SW[rarity],
                    primary_material_id=primary,
                    secondary_material_id=secondary,
                    primary_ratio=ratio,
                    fragment_per_sw=4 if rarity == "Raro" else 6 if rarity == "Épico" else 0,
                    catalyst_per_sw=2 if rarity == "Épico" else 0,
                    description=f"{rarity} · {slot}",
                )
            )
    return recipes


def _vde_equipment_recipes() -> list[RecipeDefinition]:
    """Normal Grade II equipment published by Vales dos Enforcados v1.0.6."""
    rarity_ids = {"Comum": "comum", "Raro": "raro", "Épico": "epico"}
    families = (
        ("blacksmith", "vale_weapon", "Arma do Vale", "Principal", VDE_IRON, VDE_RESIN, D("0.70")),
        (
            "blacksmith",
            "entwined_guard",
            "Adaga de Raiz Enredada",
            "Secundária",
            VDE_IRON,
            VDE_RESIN,
            D("0.70"),
        ),
        (
            "blacksmith",
            "bonds_greatweapon",
            "Arma Pesada dos Laços",
            "2H",
            VDE_IRON,
            VDE_RESIN,
            D("0.70"),
        ),
        ("blacksmith", "entwined_helm", "Elmo Enlaçado", "Cabeça", VDE_IRON, VDE_RESIN, D("0.70")),
        ("blacksmith", "vale_cuirass", "Couraça do Vale", "Torso", VDE_IRON, VDE_RESIN, D("0.70")),
        (
            "blacksmith",
            "entwined_gauntlets",
            "Manoplas Enredadas",
            "Mãos",
            VDE_IRON,
            VDE_RESIN,
            D("0.70"),
        ),
        ("blacksmith", "peat_greaves", "Grevas de Turfa", "Pés", VDE_IRON, VDE_RESIN, D("0.70")),
        ("leatherworker", "moss_hood", "Capuz Musgoso", "Cabeça", VDE_LEATHER, VDE_HERB, D("0.70")),
        (
            "leatherworker",
            "suspended_forest_vest",
            "Veste da Mata Suspensa",
            "Torso",
            VDE_LEATHER,
            VDE_HERB,
            D("0.70"),
        ),
        (
            "leatherworker",
            "peat_gloves",
            "Luvas de Turfa",
            "Mãos",
            VDE_LEATHER,
            VDE_HERB,
            D("0.70"),
        ),
        (
            "leatherworker",
            "bonds_boots",
            "Botas dos Laços",
            "Pés",
            VDE_LEATHER,
            VDE_HERB,
            D("0.70"),
        ),
        ("jeweler", "bonds_seal", "Selo dos Laços", "Acessório", VDE_IRON, VDE_RESIN, D("0.60")),
        (
            "jeweler",
            "entwined_reliquary",
            "Relicário Enredado",
            "Artefato",
            VDE_IRON,
            VDE_RESIN,
            D("0.60"),
        ),
    )
    recipes = []
    for profession_id, family_id, name, slot, primary, secondary, ratio in families:
        sw = SLOT_ECONOMY_SW[slot]
        for rarity in ("Comum", "Raro", "Épico"):
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.vde.{profession_id}.{family_id}.{rarity_ids[rarity]}",
                    profession_id=profession_id,
                    name=name,
                    output_kind="equipment",
                    required_level=max(3, RARITY_REQUIREMENTS[rarity]),
                    grade=2,
                    rarity=rarity,
                    output_name=name,
                    output_slot=slot,
                    sw=sw,
                    basic_materials=RARITY_COSTS_PER_SW[rarity],
                    primary_material_id=primary,
                    secondary_material_id=secondary,
                    primary_ratio=ratio,
                    fragment_per_sw=4 if rarity == "Raro" else 6 if rarity == "Épico" else 0,
                    catalyst_per_sw=2 if rarity == "Épico" else 0,
                    fragment_material_id=VDE_FRAGMENT_II,
                    catalyst_material_id=VDE_CATALYST_II,
                    description=f"{rarity} · {slot} · Grau II",
                )
            )
    return recipes


def _nareth_equipment_recipes() -> list[RecipeDefinition]:
    """Normal Grade III equipment families published for Nareth."""
    rarity_ids = {"Comum": "comum", "Raro": "raro", "Épico": "epico"}
    families = (
        (
            "blacksmith", "meridian_weapon", "Arma do Meridiano", "Principal",
            NARETH_BRONZE, NARETH_POWDER, D("0.70"),
        ),
        (
            "blacksmith", "marker_guard", "Adaga de Fronteira", "Secundária",
            NARETH_BRONZE, NARETH_POWDER, D("0.70"),
        ),
        (
            "blacksmith", "horizon_greatweapon", "Arma Pesada do Horizonte", "2H",
            NARETH_BRONZE, NARETH_POWDER, D("0.70"),
        ),
        (
            "blacksmith", "plumb_helm", "Elmo do Prumo", "Cabeça",
            NARETH_BRONZE, NARETH_POWDER, D("0.70"),
        ),
        (
            "blacksmith", "nareth_cuirass", "Couraça de Nareth", "Torso",
            NARETH_BRONZE, NARETH_POWDER, D("0.70"),
        ),
        (
            "blacksmith", "line_gauntlets", "Manoplas de Linha", "Mãos",
            NARETH_BRONZE, NARETH_POWDER, D("0.70"),
        ),
        (
            "blacksmith", "channel_greaves", "Grevas de Canal", "Pés",
            NARETH_BRONZE, NARETH_POWDER, D("0.70"),
        ),
        (
            "leatherworker", "horizon_hood", "Capuz de Horizonte", "Cabeça",
            NARETH_LEATHER, NARETH_HERB, D("0.70"),
        ),
        (
            "leatherworker", "inverted_fields_vest", "Veste dos Campos Invertidos", "Torso",
            NARETH_LEATHER, NARETH_HERB, D("0.70"),
        ),
        (
            "leatherworker", "channel_gloves", "Luvas de Canal", "Mãos",
            NARETH_LEATHER, NARETH_HERB, D("0.70"),
        ),
        (
            "leatherworker", "meridian_boots", "Botas do Meridiano", "Pés",
            NARETH_LEATHER, NARETH_HERB, D("0.70"),
        ),
        (
            "jeweler", "axis_seal", "Selo do Eixo", "Acessório",
            NARETH_BRONZE, NARETH_POWDER, D("0.60"),
        ),
        (
            "jeweler", "reference_reliquary", "Relicário de Referência", "Artefato",
            NARETH_BRONZE, NARETH_POWDER, D("0.60"),
        ),
    )
    recipes = []
    for profession_id, family_id, name, slot, primary, secondary, ratio in families:
        sw = SLOT_ECONOMY_SW[slot]
        for rarity in ("Comum", "Raro", "Épico"):
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.nareth.{profession_id}.{family_id}.{rarity_ids[rarity]}",
                    profession_id=profession_id,
                    name=name,
                    output_kind="equipment",
                    required_level=max(6, RARITY_REQUIREMENTS[rarity]),
                    grade=3,
                    rarity=rarity,
                    output_name=name,
                    output_slot=slot,
                    sw=sw,
                    basic_materials=RARITY_COSTS_PER_SW[rarity],
                    primary_material_id=primary,
                    secondary_material_id=secondary,
                    primary_ratio=ratio,
                    fragment_per_sw=4 if rarity == "Raro" else 6 if rarity == "Épico" else 0,
                    catalyst_per_sw=2 if rarity == "Épico" else 0,
                    fragment_material_id=NARETH_FRAGMENT_III,
                    catalyst_material_id=NARETH_CATALYST_III,
                    description=f"{rarity} · {slot} · Grau III",
                )
            )
    return recipes


def _varzeas_equipment_recipes() -> list[RecipeDefinition]:
    rarity_ids = {"Comum": "comum", "Raro": "raro", "Épico": "epico"}
    families = (
        (
            "blacksmith", "dike_weapon", "Arma do Dique", "Principal",
            VARZEAS_IRON, VARZEAS_ESSENCE, D("0.70"),
        ),
        (
            "blacksmith", "brine_guard", "Adaga de Salmoura", "Secundária",
            VARZEAS_IRON, VARZEAS_ESSENCE, D("0.70"),
        ),
        (
            "blacksmith", "transfer_greatweapon", "Arma Pesada de Transferência", "2H",
            VARZEAS_IRON, VARZEAS_ESSENCE, D("0.70"),
        ),
        (
            "blacksmith", "valve_helm", "Elmo das Válvulas", "Cabeça",
            VARZEAS_IRON, VARZEAS_ESSENCE, D("0.70"),
        ),
        (
            "blacksmith", "varzeas_cuirass", "Couraça das Várzeas", "Torso",
            VARZEAS_IRON, VARZEAS_ESSENCE, D("0.70"),
        ),
        (
            "blacksmith", "ferruginous_gauntlets", "Manoplas Ferruginosas", "Mãos",
            VARZEAS_IRON, VARZEAS_ESSENCE, D("0.70"),
        ),
        (
            "blacksmith", "porto_greaves", "Grevas do Porto", "Pés",
            VARZEAS_IRON, VARZEAS_ESSENCE, D("0.70"),
        ),
        (
            "leatherworker", "reed_hood", "Capuz de Junco", "Cabeça",
            VARZEAS_LEATHER, VARZEAS_REAGENT, D("0.70"),
        ),
        (
            "leatherworker", "waxed_vest", "Veste Encerada", "Torso",
            VARZEAS_LEATHER, VARZEAS_REAGENT, D("0.70"),
        ),
        (
            "leatherworker", "marsh_gloves", "Luvas de Várzea", "Mãos",
            VARZEAS_LEATHER, VARZEAS_REAGENT, D("0.70"),
        ),
        (
            "leatherworker", "brine_boots", "Botas da Salmoura", "Pés",
            VARZEAS_LEATHER, VARZEAS_REAGENT, D("0.70"),
        ),
        (
            "jeweler", "transfer_seal", "Selo de Transferência", "Acessório",
            VARZEAS_IRON, VARZEAS_ESSENCE, D("0.60"),
        ),
        (
            "jeweler", "restitution_reliquary", "Relicário de Restituição", "Artefato",
            VARZEAS_IRON, VARZEAS_ESSENCE, D("0.60"),
        ),
    )
    recipes = []
    for profession_id, family_id, name, slot, primary, secondary, ratio in families:
        for rarity in ("Comum", "Raro", "Épico"):
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.varzeas.{profession_id}.{family_id}.{rarity_ids[rarity]}",
                    profession_id=profession_id,
                    name=name,
                    output_kind="equipment",
                    required_level=max(9, RARITY_REQUIREMENTS[rarity]),
                    grade=4,
                    rarity=rarity,
                    output_name=name,
                    output_slot=slot,
                    sw=SLOT_ECONOMY_SW[slot],
                    basic_materials=RARITY_COSTS_PER_SW[rarity],
                    primary_material_id=primary,
                    secondary_material_id=secondary,
                    primary_ratio=ratio,
                    fragment_per_sw=4 if rarity == "Raro" else 6 if rarity == "Épico" else 0,
                    catalyst_per_sw=2 if rarity == "Épico" else 0,
                    fragment_material_id=VARZEAS_FRAGMENT_IV,
                    catalyst_material_id=VARZEAS_CATALYST_IV,
                    description=f"{rarity} · {slot} · Grau IV",
                )
            )
    return recipes


def _alchemy_recipes() -> list[RecipeDefinition]:
    recipes = []
    catalogs = (
        (
            "tdo",
            "Terras do Ocaso",
            (
                "consumable.heal",
                "consumable.purification",
                "consumable.antidote.tdo.i",
                "consumable.vigor.tdo.i",
            ),
            {
                "Ervas Cinzentas": HERB,
                "Erva Cinzenta": HERB,
                "Resíduo do Ocaso": RESIDUE,
                "Resíduos do Ocaso": RESIDUE,
                "Catalisador de Elite I": CATALYST_I,
                "Pó de Têmpera I": FRAGMENT_I,
            },
            frozenset({CATALYST_I, FRAGMENT_I}),
        ),
        (
            "vde",
            "Vales dos Enforcados",
            (
                "consumable.heal.vde.ii",
                "consumable.purification.vde.ii",
                "consumable.antidote.vde.ii",
                "consumable.vigor.vde.ii",
                "consumable.protection.vde.ii",
                "consumable.dispeller.vde.ii",
            ),
            {
                "Ervas de Turfa": VDE_HERB,
                "Erva de Turfa": VDE_HERB,
                "Resina Enredada": VDE_RESIN,
                "Resinas Enredadas": VDE_RESIN,
                "Catalisador de Elite II": VDE_CATALYST_II,
                "Pó de Têmpera II": VDE_FRAGMENT_II,
            },
            frozenset({VDE_CATALYST_II, VDE_FRAGMENT_II}),
        ),
        (
            "nareth",
            "Planícies de Nareth",
            (
                "consumable.heal.nareth.iii",
                "consumable.purification.nareth.iii",
                "consumable.antidote.nareth.iii",
                "consumable.vigor.nareth.iii",
                "consumable.protection.nareth.iii",
                "consumable.dispeller.nareth.iii",
                "consumable.warding.nareth.iii",
            ),
            {
                "Ervas de Vento": NARETH_HERB,
                "Erva de Vento": NARETH_HERB,
                "Pó de Eixo": NARETH_POWDER,
                "Pós de Eixo": NARETH_POWDER,
                "Catalisador de Elite III": NARETH_CATALYST_III,
                "Pó de Têmpera III": NARETH_FRAGMENT_III,
            },
            frozenset({NARETH_CATALYST_III, NARETH_FRAGMENT_III}),
        ),
        (
            "varzeas",
            "Várzeas Carmesins",
            (
                "consumable.heal.varzeas.iv",
                "consumable.purification.varzeas.iv",
                "consumable.antidote.varzeas.iv",
                "consumable.vigor.varzeas.iv",
                "consumable.protection.varzeas.iv",
                "consumable.dispeller.varzeas.iv",
                "consumable.warding.varzeas.iv",
            ),
            {
                "Junco Ferruginoso": VARZEAS_REAGENT,
                "Juncos Ferruginosos": VARZEAS_REAGENT,
                "Soro Antigo": VARZEAS_ESSENCE,
                "Soros Antigos": VARZEAS_ESSENCE,
                "Catalisador de Elite IV": VARZEAS_CATALYST_IV,
                "Pó de Têmpera IV": VARZEAS_FRAGMENT_IV,
            },
            frozenset({VARZEAS_CATALYST_IV, VARZEAS_FRAGMENT_IV}),
        ),
        (
            "altos",
            "Altos Cinéreos",
            (
                "consumable.heal.altos.v",
                "consumable.purification.altos.v",
                "consumable.antidote.altos.v",
                "consumable.vigor.altos.v",
                "consumable.protection.altos.v",
                "consumable.dispeller.altos.v",
                "consumable.warding.altos.v",
            ),
            {
                "Líquen de Pedreira": "material.altos.liquen_pedreira",
                "Líquens de Pedreira": "material.altos.liquen_pedreira",
                "Cinza de Basalto": "material.altos.cinza_basalto",
                "Cinzas de Basalto": "material.altos.cinza_basalto",
                "Catalisador de Elite V": CATALYST_V,
                "Pó de Têmpera V": FRAGMENT_V,
            },
            frozenset({CATALYST_V, FRAGMENT_V}),
        ),
        (
            "confins",
            "Confins do Véu",
            (
                "consumable.heal.confins.vi",
                "consumable.purification.confins.vi",
                "consumable.antidote.confins.vi",
                "consumable.vigor.confins.vi",
                "consumable.protection.confins.vi",
                "consumable.dispeller.confins.vi",
                "consumable.warding.confins.vi",
            ),
            {
                "Musgo de Limiar": "material.confins.musgo_limiar",
                "Musgos de Limiar": "material.confins.musgo_limiar",
                "Pó de Referência": "material.confins.po_referencia",
                "Pós de Referência": "material.confins.po_referencia",
                "Catalisador de Elite VI": CATALYST_VI,
                "Pó de Têmpera VI": FRAGMENT_VI,
            },
            frozenset({CATALYST_VI, FRAGMENT_VI}),
        ),
    )
    for region_code, region_name, item_ids, material_ids, nonbinding in catalogs:
        # Misturas, óleos, arremessáveis, Frasco Reforçado e Odre: tudo o mais da Região.
        others = tuple(
            item.id
            for item in CONSUMABLE_CATALOG.values()
            if item.region == region_name and item.id not in item_ids and not item.parts
        )
        for item_id in (*item_ids, *others):
            item = consumable_definition(item_id)
            if item is None or item.region != region_name:
                raise RuntimeError(
                    f"{region_code.upper()} alchemy recipe {item_id!r} is missing "
                    "from the canonical catalog"
                )
            materials = []
            for ingredient in item.recipe.ingredients:
                material_id = material_ids.get(ingredient.name)
                if material_id is None:
                    raise RuntimeError(
                        f"No canonical {region_code.upper()} material ID for {ingredient.name!r}"
                    )
                materials.append(
                    MaterialRequirement(
                        material_id,
                        ingredient.quantity,
                        material_id not in nonbinding,
                    )
                )
            recipes.append(
                RecipeDefinition(
                    recipe_id=(
                        f"recipe.{region_code}.alchemist."
                        f"{item.id.removeprefix('consumable.')}"
                    ),
                    profession_id="alchemist",
                    name=item.name,
                    output_kind="consumable",
                    required_level=item.recipe.profession_level,
                    grade=item.grade,
                    output_id=item.id,
                    fixed_materials=tuple(materials),
                    fixed_crown_cost=item.recipe.crown_cost,
                    description=f"Consumível · Grau {item.grade}",
                )
            )
    return recipes


def _special_recipes() -> list[RecipeDefinition]:
    return [
        RecipeDefinition(
            recipe_id="recipe.confins.regente.eco_encerramento",
            profession_id="artificer",
            name="Eco do Encerramento",
            output_kind="enchantment",
            required_level=15,
            grade=6,
            rarity="Épico",
            output_id="enchant.confins.eco_encerramento",
            output_family="Eco do Encerramento",
            fixed_materials=(
                MaterialRequirement("material.confins.po_referencia", 5),
                MaterialRequirement("material.confins.ferro_baliza", 2),
                MaterialRequirement("material.tdo.catalisador_elite_vi", 1, False),
                MaterialRequirement("material.special.confins.core.regente_fraturado", 1),
            ),
            fixed_crown_cost=40,
            unlock_id="recipe.confins.regente.eco_encerramento",
            description="Encantamento Épico de PRE · Grau VI",
        ),
        RecipeDefinition(
            recipe_id="recipe.tdo.cripta.relicario_sem_nome",
            profession_id="jeweler",
            name="Relicário dos Sem-Nome",
            output_kind="equipment",
            required_level=5,
            rarity="Raro",
            output_name="Relicário dos Sem-Nome",
            output_slot="Artefato",
            sw=2,
            fixed_materials=(
                MaterialRequirement(IRON, 10),
                MaterialRequirement(RESIDUE, 6),
                MaterialRequirement(FRAGMENT_I, 8, False),
                MaterialRequirement(CRYPT_CORE, 1),
            ),
            unlock_id="recipe.tdo.cripta.relicario_sem_nome",
            description="Artefato · Raro · Grau I · SW2",
        ),
        RecipeDefinition(
            recipe_id="recipe.tdo.galerias.guarda_primeiro_selo",
            profession_id="blacksmith",
            name="Martelo do Primeiro Selo",
            output_kind="equipment",
            required_level=12,
            rarity="Épico",
            output_name="Martelo do Primeiro Selo",
            output_slot="Secundária",
            sw=1,
            fixed_materials=(
                MaterialRequirement(IRON, 7),
                MaterialRequirement(RESIDUE, 3),
                MaterialRequirement(CATALYST_I, 2, False),
                MaterialRequirement(FRAGMENT_I, 6, False),
                MaterialRequirement(GALLERIES_CORE, 1),
            ),
            unlock_id="recipe.tdo.galerias.guarda_primeiro_selo",
            description="Arma Secundária · Épico · Grau I · SW1",
        ),
        RecipeDefinition(
            recipe_id="recipe.tdo.vigia_partido.eco",
            profession_id="artificer",
            name="Eco do Vigia Partido",
            output_kind="enchantment",
            required_level=12,
            rarity="Épico",
            output_id="PER",
            output_family="Eco do Vigia Partido",
            sw=2,
            fixed_materials=(
                MaterialRequirement(RESIDUE, 5),
                MaterialRequirement(IRON, 2),
                MaterialRequirement(CATALYST_I, 1, False),
                MaterialRequirement(VIGIA_CORE, 1),
            ),
            fixed_crown_cost=10,
            unlock_id="recipe.tdo.vigia_partido.eco",
            description="Encantamento Épico de PRE · Grau I",
        ),
        RecipeDefinition(
            recipe_id="recipe.vde.matriarca.seiva",
            profession_id="artificer",
            name="Seiva da Matriarca",
            output_kind="enchantment",
            required_level=12,
            grade=2,
            rarity="Épico",
            output_id="HP",
            output_family="Seiva da Matriarca",
            sw=2,
            fixed_materials=(
                MaterialRequirement(VDE_RESIN, 5),
                MaterialRequirement(VDE_IRON, 2),
                MaterialRequirement(VDE_CATALYST_II, 1, False),
                MaterialRequirement(MATRIARCH_CORE, 1),
            ),
            fixed_crown_cost=16,
            unlock_id="recipe.vde.matriarca.seiva",
            description="Encantamento Épico de HP · Grau II",
        ),
        RecipeDefinition(
            recipe_id="recipe.vde.fosso.relicario_cordas_mortas",
            profession_id="jeweler",
            name="Relicário das Cordas Mortas",
            output_kind="equipment",
            required_level=5,
            grade=2,
            rarity="Raro",
            output_name="Relicário das Cordas Mortas",
            output_slot="Artefato",
            output_id="vde_fosso_relicario_cordas_mortas",
            sw=2,
            fixed_materials=(
                MaterialRequirement(VDE_IRON, 10),
                MaterialRequirement(VDE_RESIN, 6),
                MaterialRequirement(VDE_FRAGMENT_II, 8, False),
                MaterialRequirement(FOSSO_CORE, 1),
            ),
            unlock_id="recipe.vde.fosso.relicario_cordas_mortas",
            description="Artefato · Raro · Grau II · SW2",
        ),
        RecipeDefinition(
            recipe_id="recipe.vde.santuario.guarda_no_antigo",
            profession_id="blacksmith",
            name="Espada do Nó Antigo",
            output_kind="equipment",
            required_level=12,
            grade=2,
            rarity="Épico",
            output_name="Espada do Nó Antigo",
            output_slot="Secundária",
            output_id="vde_santuario_guarda_no_antigo",
            sw=1,
            fixed_materials=(
                MaterialRequirement(VDE_IRON, 7),
                MaterialRequirement(VDE_RESIN, 3),
                MaterialRequirement(VDE_CATALYST_II, 2, False),
                MaterialRequirement(VDE_FRAGMENT_II, 6, False),
                MaterialRequirement(SANCTUARY_CORE, 1),
            ),
            unlock_id="recipe.vde.santuario.guarda_no_antigo",
            description="Arma Secundária · Épico · Grau II · SW1",
        ),
        RecipeDefinition(
            recipe_id="recipe.nareth.galerias.relicario_circuito_retornado",
            profession_id="jeweler",
            name="Relicário do Circuito Retornado",
            output_kind="equipment",
            required_level=5,
            grade=3,
            rarity="Raro",
            output_name="Relicário do Circuito Retornado",
            output_slot="Artefato",
            output_id="nareth_galerias_relicario_circuito_retornado",
            sw=2,
            fixed_materials=(
                MaterialRequirement(NARETH_BRONZE, 10),
                MaterialRequirement(NARETH_POWDER, 6),
                MaterialRequirement(NARETH_FRAGMENT_III, 8, False),
                MaterialRequirement(NARETH_GALLERIES_CORE, 1),
            ),
            unlock_id="recipe.nareth.galerias.relicario_circuito_retornado",
            description="Artefato · Raro · Grau III · SW2",
        ),
        RecipeDefinition(
            recipe_id="recipe.nareth.observatorio.guarda_referencia",
            profession_id="blacksmith",
            name="Martelo da Referência",
            output_kind="equipment",
            required_level=12,
            grade=3,
            rarity="Épico",
            output_name="Martelo da Referência",
            output_slot="Secundária",
            output_id="nareth_observatorio_guarda_referencia",
            sw=1,
            fixed_materials=(
                MaterialRequirement(NARETH_BRONZE, 7),
                MaterialRequirement(NARETH_POWDER, 3),
                MaterialRequirement(NARETH_CATALYST_III, 2, False),
                MaterialRequirement(NARETH_FRAGMENT_III, 6, False),
                MaterialRequirement(NARETH_OBSERVATORY_CORE, 1),
            ),
            unlock_id="recipe.nareth.observatorio.guarda_referencia",
            description="Arma Secundária · Épico · Grau III · SW1",
        ),
        RecipeDefinition(
            recipe_id="recipe.nareth.arconte.calibracao",
            profession_id="artificer",
            name="Calibração do Arconte",
            output_kind="enchantment",
            required_level=12,
            grade=3,
            rarity="Épico",
            output_id="PER",
            output_family="Calibração do Arconte",
            fixed_materials=(
                MaterialRequirement(NARETH_POWDER, 5),
                MaterialRequirement(NARETH_BRONZE, 2),
                MaterialRequirement(NARETH_CATALYST_III, 1, False),
                MaterialRequirement(NARETH_ARCHON_CORE, 1),
            ),
            fixed_crown_cost=22,
            unlock_id="recipe.nareth.calibracao_do_arconte",
            description="Encantamento Épico de PRE · Grau III",
        ),
        RecipeDefinition(
            recipe_id="recipe.varzeas.matriz.regulacao",
            profession_id="artificer",
            name="Regulação da Matriz",
            output_kind="enchantment",
            required_level=12,
            grade=4,
            rarity="Épico",
            output_id="HP",
            output_family="Regulação da Matriz",
            fixed_materials=(
                MaterialRequirement(VARZEAS_ESSENCE, 5),
                MaterialRequirement(VARZEAS_IRON, 2),
                MaterialRequirement(VARZEAS_CATALYST_IV, 1, False),
                MaterialRequirement(VARZEAS_MATRIX_CORE, 1),
            ),
            fixed_crown_cost=28,
            unlock_id="recipe.varzeas.matriz.regulacao",
            description="Encantamento Épico de HP · Grau IV",
        ),
        RecipeDefinition(
            recipe_id="recipe.varzeas.enfermaria.mascara_triagem_silenciosa",
            profession_id="leatherworker",
            name="Máscara da Triagem Silenciosa",
            output_kind="equipment",
            required_level=9,
            grade=4,
            rarity="Raro",
            output_name="Máscara da Triagem Silenciosa",
            output_slot="Cabeça",
            sw=1,
            fixed_materials=(
                MaterialRequirement(VARZEAS_LEATHER, 6),
                MaterialRequirement(VARZEAS_REAGENT, 2),
                MaterialRequirement(VARZEAS_FRAGMENT_IV, 4, False),
                MaterialRequirement(VARZEAS_INFIRMARY_CORE, 1),
            ),
            unlock_id="recipe.varzeas.enfermaria.mascara_triagem_silenciosa",
            description="Cabeça · Raro · Grau IV · SW1",
        ),
        RecipeDefinition(
            recipe_id="recipe.varzeas.cisterna.peitoral_fluxo_contido",
            profession_id="blacksmith",
            name="Peitoral do Fluxo Contido",
            output_kind="equipment",
            required_level=12,
            grade=4,
            rarity="Épico",
            output_name="Peitoral do Fluxo Contido",
            output_slot="Torso",
            sw=2,
            fixed_materials=(
                MaterialRequirement(VARZEAS_IRON, 14),
                MaterialRequirement(VARZEAS_ESSENCE, 6),
                MaterialRequirement(VARZEAS_CATALYST_IV, 4, False),
                MaterialRequirement(VARZEAS_FRAGMENT_IV, 12, False),
                MaterialRequirement(VARZEAS_CISTERN_CORE, 1),
            ),
            unlock_id="recipe.varzeas.cisterna.peitoral_fluxo_contido",
            description="Torso · Épico · Grau IV · SW2",
        ),
        RecipeDefinition(
            recipe_id="recipe.altos.colosso.continuidade",
            profession_id="artificer",
            name="Continuidade do Colosso",
            output_kind="enchantment",
            required_level=12,
            grade=5,
            rarity="Épico",
            output_id="enchant.altos.continuidade_colosso",
            output_family="Continuidade do Colosso",
            fixed_materials=(
                MaterialRequirement("material.altos.cinza_basalto", 5),
                MaterialRequirement("material.altos.ferro_contrapeso", 2),
                MaterialRequirement(CATALYST_V, 1, False),
                MaterialRequirement(ALTOS_COLOSSUS_CORE, 1),
            ),
            fixed_crown_cost=34,
            unlock_id="recipe.altos.colosso.continuidade",
            description="Encantamento Épico de Bloqueio · Grau V",
        ),
        RecipeDefinition(
            recipe_id="recipe.altos.pedreira.relicario_peso_suspenso",
            profession_id="jeweler",
            name="Relicário da Pedra-Lastro",
            output_kind="equipment",
            required_level=12,
            grade=5,
            rarity="Raro",
            output_name="Relicário da Pedra-Lastro",
            output_slot="Artefato",
            output_id="equipment.altos.special.relicario_peso_suspenso",
            sw=2,
            fixed_materials=(
                MaterialRequirement("material.altos.ferro_contrapeso", 10),
                MaterialRequirement("material.altos.cinza_basalto", 6),
                MaterialRequirement(FRAGMENT_V, 8, False),
                MaterialRequirement(ALTOS_PEDREIRA_CORE, 1),
            ),
            unlock_id="recipe.altos.pedreira.relicario_peso_suspenso",
            description="Artefato · Raro · Grau V · SW2",
        ),
        RecipeDefinition(
            recipe_id="recipe.altos.bastilha.guarda_ordem_profunda",
            profession_id="blacksmith",
            name="Espada da Ordem Profunda",
            output_kind="equipment",
            required_level=12,
            grade=5,
            rarity="Épico",
            output_name="Espada da Ordem Profunda",
            output_slot="Secundária",
            output_id="equipment.altos.special.guarda_ordem_profunda",
            sw=1,
            fixed_materials=(
                MaterialRequirement("material.altos.ferro_contrapeso", 7),
                MaterialRequirement("material.altos.cinza_basalto", 3),
                MaterialRequirement(CATALYST_V, 2, False),
                MaterialRequirement(FRAGMENT_V, 6, False),
                MaterialRequirement(ALTOS_BASTILHA_CORE, 1),
            ),
            unlock_id="recipe.altos.bastilha.guarda_ordem_profunda",
            description="Arma Secundária · Épico · Grau V · SW1 · 1H",
        ),
        RecipeDefinition(
            recipe_id="recipe.confins.arquivo.relicario_entrada_duplicada",
            profession_id="jeweler",
            name="Relicário da Entrada Duplicada",
            output_kind="equipment",
            required_level=15,
            grade=6,
            rarity="Raro",
            output_name="Relicário da Entrada Duplicada",
            output_slot="Artefato",
            output_id="equipment.confins.special.relicario_entrada_duplicada",
            sw=2,
            fixed_materials=(
                MaterialRequirement("material.confins.ferro_baliza", 10),
                MaterialRequirement("material.confins.po_referencia", 6),
                MaterialRequirement("material.tdo.fragmento_aprimoramento_vi", 8, False),
                MaterialRequirement("material.special.confins.core.arquivo_retorno", 1),
            ),
            unlock_id="recipe.confins.arquivo.relicario_entrada_duplicada",
            description="Artefato · Raro · Grau VI · SW2",
        ),
        RecipeDefinition(
            recipe_id="recipe.confins.contradicoes.guarda_duas_versoes",
            profession_id="blacksmith",
            name="Espada das Duas Versões",
            output_kind="equipment",
            required_level=15,
            grade=6,
            rarity="Épico",
            output_name="Espada das Duas Versões",
            output_slot="Secundária",
            output_id="equipment.confins.special.guarda_duas_versoes",
            sw=1,
            fixed_materials=(
                MaterialRequirement("material.confins.ferro_baliza", 7),
                MaterialRequirement("material.confins.po_referencia", 3),
                MaterialRequirement("material.tdo.catalisador_elite_vi", 2, False),
                MaterialRequirement("material.tdo.fragmento_aprimoramento_vi", 6, False),
                MaterialRequirement(
                    "material.special.confins.core.camara_contradicoes", 1
                ),
            ),
            unlock_id="recipe.confins.contradicoes.guarda_duas_versoes",
            description="Arma Secundária · Épico · Grau VI · SW1 · Espada 1H",
        ),
    ]


def _enchantment_recipes() -> list[RecipeDefinition]:
    """Known TDO enchantments are applied directly to an equipment instance."""
    families = (
        ("fio_cinereo", "Fio Cinéreo", "ATQ"),
        ("pele_de_pedra", "Pele de Pedra", "DEF"),
        ("passo_de_fuligem", "Passo de Fuligem", "AGI"),
        ("marca_da_fresta", "Marca da Fresta", "PER"),
        ("eco_do_pressagio", "Eco do Presságio", "CRIT"),
        ("sopro_persistente", "Sopro Persistente", "HP"),
        ("veu_de_desvio", "Véu de Desvio", "Esquiva"),
        ("selo_de_guarda", "Selo de Guarda", "Bloqueio"),
    )
    result = []
    for family_id, name, stat in families:
        for rarity, rarity_id, level, residue, iron, catalysts, cost in (
            ("Raro", "raro", 5, 3, 1, 0, 5),
            ("Épico", "epico", 12, 5, 2, 1, 10),
        ):
            result.append(
                RecipeDefinition(
                    recipe_id=f"recipe.tdo.artificer.enchantment.{family_id}.{rarity_id}",
                    profession_id="artificer",
                    name=name,
                    output_kind="enchantment",
                    required_level=level,
                    rarity=rarity,
                    output_id=stat,
                    output_family=name,
                    fixed_materials=(
                        MaterialRequirement(RESIDUE, residue),
                        MaterialRequirement(IRON, iron),
                        *(
                            (MaterialRequirement(CATALYST_I, catalysts, False),)
                            if catalysts
                            else ()
                        ),
                    ),
                    fixed_crown_cost=cost,
                    description=f"Encantamento {rarity} · {stat} · Grau I",
                )
            )
    return result


def _vde_enchantment_recipes() -> list[RecipeDefinition]:
    families = (
        ("fio_enredado", "Fio Enredado", "ATQ"),
        ("pele_de_casca", "Pele de Casca", "DEF"),
        ("passo_das_copas", "Passo das Copas", "AGI"),
        ("marca_do_no", "Marca do Nó", "PER"),
        ("eco_da_cacada", "Eco da Caçada", "CRIT"),
        ("sopro_de_seiva", "Sopro de Seiva", "HP"),
        ("veu_da_mata", "Véu da Mata", "Esquiva"),
        ("selo_das_raizes", "Selo das Raízes", "Bloqueio"),
    )
    result = []
    for family_id, name, stat in families:
        for rarity, rarity_id, level, resin, iron, catalysts, cost in (
            ("Raro", "raro", 5, 3, 1, 0, 8),
            ("Épico", "epico", 12, 5, 2, 1, 16),
        ):
            result.append(
                RecipeDefinition(
                    recipe_id=f"recipe.vde.artificer.enchantment.{family_id}.{rarity_id}",
                    profession_id="artificer",
                    name=name,
                    output_kind="enchantment",
                    required_level=level,
                    grade=2,
                    rarity=rarity,
                    output_id=stat,
                    output_family=name,
                    fixed_materials=(
                        MaterialRequirement(VDE_RESIN, resin),
                        MaterialRequirement(VDE_IRON, iron),
                        *(
                            (MaterialRequirement(VDE_CATALYST_II, catalysts, False),)
                            if catalysts
                            else ()
                        ),
                    ),
                    fixed_crown_cost=cost,
                    description=f"Encantamento {rarity} · {stat} · Grau II",
                )
            )
    return result


def _nareth_enchantment_recipes() -> list[RecipeDefinition]:
    families = (
        ("Fio do Meridiano", "ATQ"),
        ("Pele do Prumo", "DEF"),
        ("Passo do Horizonte", "AGI"),
        ("Marca de Referência", "PER"),
        ("Eco da Distância", "CRIT"),
        ("Sopro do Posto", "HP"),
        ("Véu do Desvio", "Esquiva"),
        ("Selo do Eixo", "Bloqueio"),
    )
    recipes = []
    for name, stat in families:
        family_id = name.casefold().replace(" ", "_").replace("ó", "o").replace("ê", "e")
        for rarity, rarity_id, level, powder, bronze, catalysts, cost in (
            ("Raro", "raro", 5, 3, 1, 0, 11),
            ("Épico", "epico", 12, 5, 2, 1, 22),
        ):
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.nareth.artificer.enchantment.{family_id}.{rarity_id}",
                    profession_id="artificer",
                    name=name,
                    output_kind="enchantment",
                    required_level=level,
                    grade=3,
                    rarity=rarity,
                    output_id=stat,
                    output_family=name,
                    fixed_materials=(
                        MaterialRequirement(NARETH_POWDER, powder),
                        MaterialRequirement(NARETH_BRONZE, bronze),
                        *(
                            (MaterialRequirement(NARETH_CATALYST_III, catalysts, False),)
                            if catalysts
                            else ()
                        ),
                    ),
                    fixed_crown_cost=cost,
                    description=f"Encantamento {rarity} · {stat} · Grau III",
                )
            )
    return recipes


def _varzeas_enchantment_recipes() -> list[RecipeDefinition]:
    families = (
        ("dike_wire", "Fio do Dique", "ATQ"),
        ("containment_skin", "Pele de Contenção", "DEF"),
        ("reed_step", "Passo de Junco", "AGI"),
        ("triage_mark", "Marca de Triagem", "PER"),
        ("emergency_echo", "Eco de Emergência", "CRIT"),
        ("restitution_breath", "Sopro de Restituição", "HP"),
        ("margin_veil", "Véu da Margem", "Esquiva"),
        ("valve_seal", "Selo da Válvula", "Bloqueio"),
    )
    recipes = []
    for family_id, name, stat in families:
        for rarity, rarity_id, level, essence, iron, catalyst, cost in (
            ("Raro", "raro", 5, 3, 1, 0, 14),
            ("Épico", "epico", 12, 5, 2, 1, 28),
        ):
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.varzeas.artificer.enchantment.{family_id}.{rarity_id}",
                    profession_id="artificer",
                    name=name,
                    output_kind="enchantment",
                    required_level=level,
                    grade=4,
                    rarity=rarity,
                    output_id=stat,
                    output_family=name,
                    fixed_materials=(
                        MaterialRequirement(VARZEAS_ESSENCE, essence),
                        MaterialRequirement(VARZEAS_IRON, iron),
                        *(
                            (MaterialRequirement(VARZEAS_CATALYST_IV, catalyst, False),)
                            if catalyst else ()
                        ),
                    ),
                    fixed_crown_cost=cost,
                    description=f"Encantamento {rarity} · {stat} · Grau IV",
                )
            )
    return recipes


def _rune_recipes() -> list[RecipeDefinition]:
    from asterion.domain.road import RUNE_FAMILIES

    recipes = []
    rarity_ids = {"Rara": "rara", "Épica": "epica"}
    rarities = (
        ("Rara", 5, 8, 4, 2, 0, 2),
        ("Épica", 12, 15, 7, 3, 1, 4),
    )
    for family, stat in RUNE_FAMILIES:
        for rarity, required_level, crowns, essences, metal, catalysts, fragments in rarities:
            family_id = family.casefold().replace("á", "a").replace("ê", "e")
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.tdo.artificer.rune.{family_id}.{rarity_ids[rarity]}",
                    profession_id="artificer",
                    name=rune_title(family, 1),
                    output_kind="rune",
                    required_level=required_level,
                    rarity=rarity,
                    output_id=f"rune.tdo.{family_id}",
                    output_family=family,
                    fixed_materials=(
                        MaterialRequirement(RESIDUE, essences),
                        MaterialRequirement(IRON, metal),
                        *(
                            (MaterialRequirement(CATALYST_I, catalysts, False),)
                            if catalysts
                            else ()
                        ),
                        MaterialRequirement(FRAGMENT_I, fragments, False),
                    ),
                    fixed_crown_cost=crowns,
                    description=f"{rarity} · {stat} · Grau I",
                )
            )
    return recipes


def _vde_rune_recipes() -> list[RecipeDefinition]:
    families = (
        ("espinho", "Espinho", "Acúleo", "ATQ"),
        ("casca", "Casca", "Carapaça Velha", "DEF"),
        ("copas", "Copas", "Salto das Copas", "AGI"),
        ("no", "Nó", "Nó Certeiro", "PER"),
        ("cacada", "Caçada", "Presa da Forca", "CRIT"),
        ("seiva", "Seiva", "Seiva Negra", "HP"),
        ("nevoa", "Névoa", "Bruma Funda", "Esquiva"),
        ("raizes", "Raízes", "Raiz Mestra", "Bloqueio"),
    )
    recipes = []
    for family_id, family, name, stat in families:
        for rarity, rarity_id, required_level, crowns, resin, iron, catalysts, fragments in (
            ("Rara", "rara", 5, 12, 4, 2, 0, 2),
            ("Épica", "epica", 12, 24, 7, 3, 1, 4),
        ):
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.vde.artificer.rune.{family_id}.{rarity_id}",
                    profession_id="artificer",
                    name=name,
                    output_kind="rune",
                    required_level=required_level,
                    grade=2,
                    rarity=rarity,
                    output_id=f"rune.vde.{family_id}",
                    output_family=family,
                    fixed_materials=(
                        MaterialRequirement(VDE_RESIN, resin),
                        MaterialRequirement(VDE_IRON, iron),
                        *(
                            (MaterialRequirement(VDE_CATALYST_II, catalysts, False),)
                            if catalysts
                            else ()
                        ),
                        MaterialRequirement(VDE_FRAGMENT_II, fragments, False),
                    ),
                    fixed_crown_cost=crowns,
                    description=f"{rarity} · {stat} · Grau II",
                )
            )
    return recipes


def _nareth_rune_recipes() -> list[RecipeDefinition]:
    families = (
        ("Meridiano", "Lança do Meridiano", "ATQ"),
        ("Prumo", "Prumo Firme", "DEF"),
        ("Horizonte", "Vento Aberto", "AGI"),
        ("Marco", "Marco Zero", "PER"),
        ("Distância", "Estrela Distante", "CRIT"),
        ("Abrigo", "Tenda Antiga", "HP"),
        ("Desvio", "Miragem", "Esquiva"),
        ("Referência", "Muro de Eixo", "Bloqueio"),
    )
    recipes = []
    for family, name, stat in families:
        family_id = family.casefold().replace("â", "a").replace("ê", "e").replace("ç", "c")
        for rarity, rarity_id, level, crowns, powder, bronze, catalysts, fragments in (
            ("Rara", "rara", 5, 17, 4, 2, 0, 2),
            ("Épica", "epica", 12, 33, 7, 3, 1, 4),
        ):
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.nareth.artificer.rune.{family_id}.{rarity_id}",
                    profession_id="artificer",
                    name=name,
                    output_kind="rune",
                    required_level=level,
                    grade=3,
                    rarity=rarity,
                    output_id=f"rune.nareth.{family_id}",
                    output_family=family,
                    fixed_materials=(
                        MaterialRequirement(NARETH_POWDER, powder),
                        MaterialRequirement(NARETH_BRONZE, bronze),
                        *(
                            (MaterialRequirement(NARETH_CATALYST_III, catalysts, False),)
                            if catalysts
                            else ()
                        ),
                        MaterialRequirement(NARETH_FRAGMENT_III, fragments, False),
                    ),
                    fixed_crown_cost=crowns,
                    description=f"{rarity} · {stat} · Grau III",
                )
            )
    return recipes


def _varzeas_rune_recipes() -> list[RecipeDefinition]:
    families = (
        ("dike", "Dique", "Rompe-Dique", "ATQ"),
        ("containment", "Contenção", "Comporta", "DEF"),
        ("reed", "Junco", "Junco Ligeiro", "AGI"),
        ("triage", "Triagem", "Lanceta", "PER"),
        ("emergency", "Emergência", "Sangria", "CRIT"),
        ("restitution", "Restituição", "Sutura", "HP"),
        ("margin", "Margem", "Correnteza", "Esquiva"),
        ("valve", "Válvula", "Eclusa", "Bloqueio"),
    )
    recipes = []
    for family_id, family, name, stat in families:
        for rarity, rarity_id, level, essence, iron, catalyst, fragments, cost in (
            ("Rara", "rara", 5, 4, 2, 0, 2, 21),
            ("Épica", "epica", 12, 7, 3, 1, 4, 42),
        ):
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.varzeas.artificer.rune.{family_id}.{rarity_id}",
                    profession_id="artificer",
                    name=name,
                    output_kind="rune",
                    required_level=level,
                    grade=4,
                    rarity=rarity,
                    output_id=f"rune.varzeas.{family_id}",
                    output_family=family,
                    fixed_materials=(
                        MaterialRequirement(VARZEAS_ESSENCE, essence),
                        MaterialRequirement(VARZEAS_IRON, iron),
                        *(
                            (MaterialRequirement(VARZEAS_CATALYST_IV, catalyst, False),)
                            if catalyst else ()
                        ),
                        MaterialRequirement(VARZEAS_FRAGMENT_IV, fragments, False),
                    ),
                    fixed_crown_cost=cost,
                    description=f"{rarity} · {stat} · Grau IV",
                )
            )
    return recipes


def _flagelo_recipes(*, original: bool, rarities=("Épico",)) -> list[RecipeDefinition]:
    """Espec. final §12: uma Receita especial por equipamento dos Flagelos.

    As 54 originais ficam onde estavam; as novas vão para o fim do catálogo, porque os botões
    guardam a posição da Receita.

    Fórmula global por SW (``flagelo_catalog.recipe_cost_lines``), Grau da Região, requisito
    de Ofício = maior entre o do Grau e o da raridade (como as demais Receitas especiais) e
    taxa global ``C(n)×SW×RarityFactor``. Só aparecem para quem descobriu (``unlock_id``).
    """
    recipes = []
    for template in flagelo_catalog.TEMPLATES:
        if (template.source_name is not None) != original:
            continue
        for rarity in rarities:
            if rarity not in template.craft_rarities:
                continue
            rarity_requirement = HIGH_REQUIREMENTS.get(rarity) or RARITY_REQUIREMENTS[rarity]
            hands = ""
            if template.weapon_slug is not None:
                hands = " · 2H" if template.slot == "2H" else " · 1H"
            recipes.append(
                RecipeDefinition(
                    recipe_id=template.recipe_id_for(rarity),
                    profession_id=template.profession_id,
                    name=template.name,
                    output_kind="equipment",
                    required_level=max(GRADE_REQUIREMENTS[template.grade], rarity_requirement),
                    grade=template.grade,
                    rarity=rarity,
                    output_name=template.name,
                    output_slot=template.slot,
                    output_id=template.template_id,
                    sw=template.sw,
                    fixed_materials=tuple(
                        MaterialRequirement(material_id, quantity, transmits)
                        for material_id, quantity, transmits in flagelo_catalog.recipe_cost_lines(
                            template, rarity
                        )
                    ),
                    unlock_id=template.recipe_id,
                    description=(
                        f"{template.slot} · {rarity} · Grau {_ROMAN[template.grade]}"
                        f" · SW{template.sw}{hands}"
                    ),
                )
            )
    return recipes


_ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI"}
_RARITY_IDS = {"Comum": "comum", "Raro": "raro", "Épico": "epico"}

# Spec Receitas Regionais v1.0.0 §5.2: Grau, (Ferreiro e Joalheiro), (Curteiro), Fragmento e
# Catalisador de cada Região.
_REGIONAL_MATERIALS = {
    "tdo": (1, (IRON, RESIDUE), (LEATHER, HERB), FRAGMENT_I, CATALYST_I),
    "vde": (2, (VDE_IRON, VDE_RESIN), (VDE_LEATHER, VDE_HERB), VDE_FRAGMENT_II, VDE_CATALYST_II),
    "nareth": (
        3,
        (NARETH_BRONZE, NARETH_POWDER),
        (NARETH_LEATHER, NARETH_HERB),
        NARETH_FRAGMENT_III,
        NARETH_CATALYST_III,
    ),
    "varzeas": (
        4,
        (VARZEAS_IRON, VARZEAS_ESSENCE),
        (VARZEAS_LEATHER, VARZEAS_REAGENT),
        VARZEAS_FRAGMENT_IV,
        VARZEAS_CATALYST_IV,
    ),
    "altos": (
        5,
        ("material.altos.ferro_contrapeso", "material.altos.cinza_basalto"),
        ("material.altos.couro_escarpa", "material.altos.liquen_pedreira"),
        FRAGMENT_V,
        CATALYST_V,
    ),
    "confins": (
        6,
        ("material.confins.ferro_baliza", "material.confins.po_referencia"),
        ("material.confins.couro_marcha", "material.confins.musgo_limiar"),
        FRAGMENT_VI,
        CATALYST_VI,
    ),
}


def _template_slot(template) -> str:
    weapon_type_id = getattr(template, "weapon_type_id", None)
    if weapon_type_id is None:
        return template.slot
    return weapon_definition(weapon_type_id).persisted_item_slot


def _regional_profession(template) -> str:
    """§5.1: Curteiro faz Veste e Leve; Joalheiro, Selos e Relicários; Ferreiro, o resto."""
    if getattr(template, "armor_class", None) in {"veste", "leve"}:
        return "leatherworker"
    if _template_slot(template) in {"Acessório", "Artefato"}:
        return "jeweler"
    return "blacksmith"


# P1 da spec: o "Capuz de Horizonte" da receita é o "Capuz do Horizonte" do catálogo.
_FAMILY_NAME_ALIASES = {"Capuz de Horizonte": "Capuz do Horizonte"}


def _without_special_equipment(recipes: list[RecipeDefinition]) -> list[RecipeDefinition]:
    """Autor, 2026-12-25: as 12 peças de receita especial das masmorras saem do jogo até
    existir um conjunto completo. Os IDs continuam; os Encantamentos de Chefe não mudam."""
    return [
        replace(recipe, creation_enabled=False) if recipe.output_kind == "equipment" else recipe
        for recipe in recipes
    ]


def _converted_family_recipes(families: list[RecipeDefinition]) -> list[RecipeDefinition]:
    """§7: a família com item correspondente mantém o ``recipe_id`` e passa a fazer o item do
    catálogo; a sem correspondente deixa de ser fabricada, mas o ID continua existindo."""
    by_source = {
        (t.region_key, _template_slot(t), t.source_name): t for t in REGIONAL_TEMPLATES
    }
    converted = []
    for recipe in families:
        name = _FAMILY_NAME_ALIASES.get(recipe.name, recipe.name)
        region_key = recipe.recipe_id.split(".")[1]
        template = by_source.get((region_key, recipe.output_slot, name))
        converted.append(
            replace(recipe, creation_enabled=False)
            if template is None
            else replace(
                recipe,
                name=template.display_name,
                output_name=template.display_name,
                output_id=template.template_id,
            )
        )
    return converted


def _regional_equipment_recipes(
    existing: list[RecipeDefinition],
) -> list[RecipeDefinition]:
    """As receitas Comum, Rara e Épica dos 252 itens regionais que ainda não tinham receita."""
    covered = {(r.output_id, r.rarity) for r in existing if r.creation_enabled}
    recipes = []
    for template in REGIONAL_TEMPLATES:
        grade, forge, leather, fragment, catalyst = _REGIONAL_MATERIALS[template.region_key]
        slot = _template_slot(template)
        profession_id = _regional_profession(template)
        primary, secondary = leather if profession_id == "leatherworker" else forge
        kind, tail = template.template_id.split(".")[2], template.template_id.split(".")[-1]
        for rarity, rarity_id in _RARITY_IDS.items():
            if (template.template_id, rarity) in covered:
                continue
            recipes.append(
                RecipeDefinition(
                    recipe_id=(
                        f"recipe.{template.region_key}.{profession_id}.{kind}_{tail}.{rarity_id}"
                    ),
                    profession_id=profession_id,
                    name=template.display_name,
                    output_kind="equipment",
                    required_level=max(GRADE_REQUIREMENTS[grade], RARITY_REQUIREMENTS[rarity]),
                    grade=grade,
                    rarity=rarity,
                    output_name=template.display_name,
                    output_slot=slot,
                    output_id=template.template_id,
                    sw=SLOT_ECONOMY_SW[slot],
                    basic_materials=RARITY_COSTS_PER_SW[rarity],
                    primary_material_id=primary,
                    secondary_material_id=secondary,
                    primary_ratio=D("0.60") if profession_id == "jeweler" else D("0.70"),
                    fragment_per_sw={"Raro": 4, "Épico": 6}.get(rarity, 0),
                    catalyst_per_sw=2 if rarity == "Épico" else 0,
                    fragment_material_id=fragment,
                    catalyst_material_id=catalyst,
                    description=f"{rarity} · {slot} · Grau {_ROMAN[grade]}",
                )
            )
    return recipes


# Altos v1.0.1 §18 e Confins v1.0.0 §20: IDs, materiais e requisito de Artífice (12 e 15).
# Taxas da Escala nova v1.0.0 §2.9: ``ceil(Taxa_VI × C(teto do Grau) / C(60))``.
_HIGH_GRADE_COMPONENTS = {
    "altos": (5, 12, (26, 51), (17, 34)),
    "confins": (6, 15, (30, 60), (20, 40)),
}
_HIGH_GRADE_RUNE_IDS = {
    "altos": (
        "contrapeso", "contraforte", "cornija", "leitura", "tensao", "abrigo", "vento", "escora",
    ),
    "confins": (
        "marco", "resguardo", "passagem", "testemunha", "fenda", "permanencia", "desvio",
        "retorno",
    ),
}  # fmt: skip
_HIGH_GRADE_ENCHANTMENTS = {
    "altos": (
        ("impacto_pedreira", "Impacto da Pedreira", "ATQ"),
        ("peso_distribuido", "Peso Distribuído", "DEF"),
        ("passo_escarpa", "Passo de Escarpa", "AGI"),
        ("leitura_ordem", "Leitura de Ordem", "PER"),
        ("tensao_precisa", "Tensão Precisa", "CRIT"),
        ("sustentacao", "Sustentação Antiga", "HP"),
        ("vento_lateral", "Vento Lateral", "Esquiva"),
        ("guarda_contraforte", "Guarda de Contraforte", "Bloqueio"),
    ),
    "confins": (
        ("fio_presente", "Fio Presente", "ATQ"),
        ("pedra_lida", "Pedra Lida", "DEF"),
        ("trilha_segura", "Trilha Segura", "AGI"),
        ("ordem_conferida", "Ordem Conferida", "PER"),
        ("duas_sombras", "Duas Sombras", "CRIT"),
        ("abrigo_ultimo", "Abrigo Último", "HP"),
        ("passo_sem_eco", "Passo sem Eco", "Esquiva"),
        ("ancora_valida", "Âncora Válida", "Bloqueio"),
    ),
}


def _component_materials(
    region_key: str, essences: int, metals: int, catalysts: int, fragments: int
) -> tuple[MaterialRequirement, ...]:
    _grade, (metal, essence), _leather, fragment, catalyst = _REGIONAL_MATERIALS[region_key]
    rows = (
        MaterialRequirement(essence, essences),
        MaterialRequirement(metal, metals),
        MaterialRequirement(catalyst, catalysts, False),
        MaterialRequirement(fragment, fragments, False),
    )
    return tuple(row for row in rows if row.quantity > 0)


def _high_grade_component_recipes() -> list[RecipeDefinition]:
    """Runas e Encantamentos dos Altos Cinéreos (Grau V) e dos Confins do Véu (Grau VI)."""
    recipes = []
    for region_key, (grade, level, rune_fees, enchant_fees) in _HIGH_GRADE_COMPONENTS.items():
        families = rune_names_by_family(grade)
        for family_id, family in zip(_HIGH_GRADE_RUNE_IDS[region_key], families, strict=True):
            stat = rune_family_attribute(family, grade)
            for rarity, rarity_id, fee, counts in (
                ("Rara", "rara", rune_fees[0], (4, 2, 0, 2)),
                ("Épica", "epica", rune_fees[1], (7, 3, 1, 4)),
            ):
                recipes.append(
                    RecipeDefinition(
                        recipe_id=f"recipe.{region_key}.artificer.rune.{family_id}.{rarity_id}",
                        profession_id="artificer",
                        name=rune_title(family, grade),
                        output_kind="rune",
                        required_level=level,
                        grade=grade,
                        rarity=rarity,
                        output_id=f"rune.{region_key}.{family_id}",
                        output_family=family,
                        fixed_materials=_component_materials(region_key, *counts),
                        fixed_crown_cost=fee,
                        description=f"{rarity} · {stat} · Grau {_ROMAN[grade]}",
                    )
                )
        for family_id, name, stat in _HIGH_GRADE_ENCHANTMENTS[region_key]:
            for rarity, rarity_id, fee, counts in (
                ("Raro", "raro", enchant_fees[0], (3, 1, 0, 0)),
                ("Épico", "epico", enchant_fees[1], (5, 2, 1, 0)),
            ):
                recipes.append(
                    RecipeDefinition(
                        recipe_id=(
                            f"recipe.{region_key}.artificer.enchantment.{family_id}.{rarity_id}"
                        ),
                        profession_id="artificer",
                        name=name,
                        output_kind="enchantment",
                        required_level=level,
                        grade=grade,
                        rarity=rarity,
                        output_id=stat,
                        output_family=name,
                        fixed_materials=_component_materials(region_key, *counts),
                        fixed_crown_cost=fee,
                        description=f"Encantamento {rarity} · {stat} · Grau {_ROMAN[grade]}",
                    )
                )
    return recipes


def _regional_fee(fee_grade_six: int, grade: int) -> int:
    """Escala nova v1.0.0 §2.9: ``ceil(taxa do Grau VI × C(teto do Grau) / C(60))``."""
    return ceil_int(D(fee_grade_six) * crowns_per_level(10 * grade) / crowns_per_level(60))


_REGION_BY_GRADE = {row[0]: key for key, row in _REGIONAL_MATERIALS.items()}
# ``raridade, id, nível de Ofício, taxa no Grau VI, (essências, metais, Catalisadores, Pós)``.
# Lendária: GDD §49.11. Comum e Mítica: autor, 2026-12-28.
_MORE_RUNES = (
    ("Comum", "comum", 1, 20, (3, 1, 0, 0)),
    ("Lendária", "lendaria", LEGENDARY_REQUIREMENT, 100, (10, 4, 2, 8)),
    ("Mítica", "mitica", MYTHIC_REQUIREMENT, 200, (14, 6, 4, 14)),
)
_MORE_ENCHANTMENTS = (
    ("Comum", "comum", 1, 14, (2, 1, 0, 0)),
    ("Lendário", "lendario", LEGENDARY_REQUIREMENT, 70, (8, 3, 2, 3)),
    ("Mítico", "mitico", MYTHIC_REQUIREMENT, 140, (12, 4, 4, 5)),
)


def _more_component_rarities(existing: list[RecipeDefinition]) -> list[RecipeDefinition]:
    """Runas e Encantamentos Comuns, Lendários e Míticos: um de cada para cada Raro que existe."""
    recipes = []
    for recipe in existing:
        if recipe.rarity not in {"Rara", "Raro"}:
            continue
        rows = _MORE_RUNES if recipe.output_kind == "rune" else _MORE_ENCHANTMENTS
        for rarity, rarity_id, level, fee, counts in rows:
            recipes.append(
                replace(
                    recipe,
                    recipe_id=f"{recipe.recipe_id.rpartition('.')[0]}.{rarity_id}",
                    required_level=max(GRADE_REQUIREMENTS[recipe.grade], level),
                    rarity=rarity,
                    fixed_materials=_component_materials(_REGION_BY_GRADE[recipe.grade], *counts),
                    fixed_crown_cost=_regional_fee(fee, recipe.grade),
                    description=recipe.description.replace(recipe.rarity, rarity, 1),
                )
            )
    return recipes


# Componente de Ofício: 10 materiais básicos (na proporção do Ofício) e 2 Catalisadores da Região;
# taxa de 50 Coroas no Grau VI (autor, 2026-12-28).
_COMPONENT_FEE = 50
_COMPONENT_CATALYSTS = 2
_COMPONENT_BASICS = {
    "blacksmith": (7, 3),
    "leatherworker": (7, 3),
    "jeweler": (6, 4),
    "artificer": (3, 7),
    "alchemist": (5, 5),
}


def _component_recipes() -> list[RecipeDefinition]:
    """O componente é o mesmo item em toda Região; muda só o material de que ele é feito."""
    recipes = []
    for profession_id, component_id in COMPONENT_MADE_BY.items():
        stem = component_id.rpartition(".")[2]
        for region_key, (grade, forge, leather, _, catalyst) in _REGIONAL_MATERIALS.items():
            if profession_id == "alchemist":
                basics = (leather[1], forge[1])
            else:
                basics = leather if profession_id == "leatherworker" else forge
            first, second = _COMPONENT_BASICS[profession_id]
            recipes.append(
                RecipeDefinition(
                    recipe_id=f"recipe.{region_key}.{profession_id}.componente.{stem}",
                    profession_id=profession_id,
                    name=COMPONENT_NAMES[component_id],
                    output_kind="material",
                    required_level=COMPONENT_LEVEL,
                    grade=grade,
                    output_id=component_id,
                    fixed_materials=(
                        MaterialRequirement(basics[0], first),
                        MaterialRequirement(basics[1], second),
                        MaterialRequirement(catalyst, _COMPONENT_CATALYSTS, False),
                    ),
                    fixed_crown_cost=_regional_fee(_COMPONENT_FEE, grade),
                    description=f"Componente de Ofício · Grau {_ROMAN[grade]}",
                )
            )
    return recipes


def _with_components(recipes: list[RecipeDefinition]) -> list[RecipeDefinition]:
    """Receita de Ofício 18 ou mais pede 1 componente feito por outro Ofício."""
    return [
        replace(
            recipe,
            fixed_materials=(
                *recipe.fixed_materials,
                MaterialRequirement(COMPONENT_USED_BY[recipe.profession_id], 1, False),
            ),
        )
        if recipe.required_level >= COMPONENT_NEEDED_FROM
        else recipe
        for recipe in recipes
    ]


# Mestria: a Receita gasta itens prontos. Eles entram na lista de materiais com estes prefixos:
# ``rune:<família>:<raridade>:<Grau>`` e o próprio código ``consumable.…`` do frasco.
RUNE_INGREDIENT = "rune:"
CONSUMABLE_INGREDIENT = "consumable."


def rune_ingredient(family: str, rarity: str, grade: int) -> str:
    return f"{RUNE_INGREDIENT}{family}:{rarity}:{grade}"


def _mastery_recipes() -> list[RecipeDefinition]:
    """Runa Dupla (Artífice) e Grande Mistura (Alquimista), do Ofício 30."""
    recipes = []
    for region_key, (grade, *_) in _REGIONAL_MATERIALS.items():
        families = tuple(rune_names_by_family(grade))
        for first_index, first in enumerate(families):
            for second_index, second in enumerate(families):
                if first == second:
                    continue
                family = f"{first}{DOUBLE_RUNE_MARK}{second}"
                recipes.append(
                    RecipeDefinition(
                        recipe_id=(
                            f"{MASTERY_PREFIX}artificer.{region_key}.{first_index}_{second_index}"
                        ),
                        profession_id="artificer",
                        name=rune_title(family, grade),
                        output_kind="rune",
                        required_level=MASTERY_LEVEL,
                        grade=grade,
                        rarity="Mítica",
                        output_id=f"rune.{region_key}.dupla.{first_index}_{second_index}",
                        output_family=family,
                        fixed_materials=(
                            MaterialRequirement(rune_ingredient(first, "Mítica", grade), 1),
                            MaterialRequirement(rune_ingredient(second, "Épica", grade), 1),
                            MaterialRequirement(COMPONENT_USED_BY["artificer"], 1, False),
                        ),
                        fixed_crown_cost=_regional_fee(_MORE_RUNES[-1][3], grade),
                        description=f"Runa Dupla · Grau {_ROMAN[grade]}",
                    )
                )
    for item in CONSUMABLE_CATALOG.values():
        if not item.parts:
            continue
        recipes.append(
            RecipeDefinition(
                recipe_id=f"{MASTERY_PREFIX}alchemist.{item.id.removeprefix('consumable.')}",
                profession_id="alchemist",
                name=item.name,
                output_kind="consumable",
                required_level=item.recipe.profession_level,
                grade=item.grade,
                rarity=item.rarity,
                output_id=item.id,
                fixed_materials=(
                    *(MaterialRequirement(part.id, 1) for part in item.parts),
                    MaterialRequirement(COMPONENT_USED_BY["alchemist"], 1, False),
                ),
                fixed_crown_cost=item.recipe.crown_cost,
                description=f"Grande Mistura · Grau {_ROMAN[item.grade]}",
            )
        )
    return recipes


def _regional_legendary_recipes() -> list[RecipeDefinition]:
    """Itens v0.2.0 §4: uma Receita Lendária por item regional, achada na Região dele.

    Custa o mesmo que o Lendário do Flagelo, sem o Fragmento do Flagelo.
    """
    recipes = []
    for template in REGIONAL_TEMPLATES:
        grade, forge, leather, fragment, catalyst = _REGIONAL_MATERIALS[template.region_key]
        slot, profession_id = _template_slot(template), _regional_profession(template)
        primary, secondary = leather if profession_id == "leatherworker" else forge
        ratio = D("0.60") if profession_id == "jeweler" else D("0.70")
        sw = SLOT_ECONOMY_SW[slot]
        first = ceil_int(D(14 * sw) * ratio)
        kind, tail = template.template_id.split(".")[2], template.template_id.split(".")[-1]
        recipe_id = f"recipe.{template.region_key}.{profession_id}.{kind}_{tail}.lendario"
        recipes.append(
            RecipeDefinition(
                recipe_id=recipe_id,
                profession_id=profession_id,
                name=template.display_name,
                output_kind="equipment",
                required_level=LEGENDARY_REQUIREMENT,
                grade=grade,
                rarity="Lendário",
                output_name=template.display_name,
                output_slot=slot,
                output_id=template.template_id,
                sw=sw,
                fixed_materials=(
                    MaterialRequirement(primary, first),
                    MaterialRequirement(secondary, 14 * sw - first),
                    MaterialRequirement(catalyst, 4 * sw, False),
                    MaterialRequirement(fragment, 12 * sw, False),
                    MaterialRequirement(flagelo_catalog.NUCLEUS_IDS[template.region_key], sw),
                ),
                unlock_id=recipe_id,
                description=f"Lendário · {slot} · Grau {_ROMAN[grade]}",
            )
        )
    return recipes


def _dungeon_set_recipes() -> list[RecipeDefinition]:
    """Uma Receita Lendária por peça dos 12 sets de Masmorra (fase 6).

    Custa o mesmo que o Lendário regional, com o Núcleo da própria Masmorra.
    """
    recipes = []
    for family_id, set_key in DUNGEON_SET_OF_FAMILY.items():
        region_key = family_id.split(".")[1]
        grade, forge, leather, fragment, catalyst = _REGIONAL_MATERIALS[region_key]
        for template in CONTENT_TEMPLATES[set_key]:
            slot, profession_id = _template_slot(template), _regional_profession(template)
            primary, secondary = leather if profession_id == "leatherworker" else forge
            ratio = D("0.60") if profession_id == "jeweler" else D("0.70")
            sw = SLOT_ECONOMY_SW[slot]
            first = ceil_int(D(14 * sw) * ratio)
            kind, tail = template.template_id.split(".")[2], template.template_id.split(".")[-1]
            recipe_id = f"recipe.{set_key}.{profession_id}.{kind}_{tail}.lendario"
            recipes.append(
                RecipeDefinition(
                    recipe_id=recipe_id,
                    profession_id=profession_id,
                    name=template.display_name,
                    output_kind="equipment",
                    required_level=LEGENDARY_REQUIREMENT,
                    grade=grade,
                    rarity="Lendário",
                    output_name=template.display_name,
                    output_slot=slot,
                    output_id=template.template_id,
                    sw=sw,
                    fixed_materials=(
                        MaterialRequirement(primary, first),
                        MaterialRequirement(secondary, 14 * sw - first),
                        MaterialRequirement(catalyst, 4 * sw, False),
                        MaterialRequirement(fragment, 12 * sw, False),
                        MaterialRequirement(_DUNGEON_CORE[family_id], sw),
                    ),
                    unlock_id=recipe_id,
                    description=f"Lendário · {slot} · Grau {_ROMAN[grade]}",
                )
            )
    return recipes


_DUNGEON_CORE = {
    "dungeon.tdo.cripta_ocaso": CRYPT_CORE,
    "dungeon.tdo.galerias_vigia": VIGIA_CORE,
    "dungeon.vde.fosso_raizes": FOSSO_CORE,
    "dungeon.vde.santuario_no_antigo": MATRIARCH_CORE,
    "dungeon.nareth.galerias_meridiano": NARETH_GALLERIES_CORE,
    "dungeon.nareth.observatorio_afundado": NARETH_ARCHON_CORE,
    "dungeon.varzeas.enfermaria_afundada": VARZEAS_INFIRMARY_CORE,
    "dungeon.varzeas.cisterna_transferencia": VARZEAS_MATRIX_CORE,
    "dungeon.altos.pedreira_contrapeso": ALTOS_PEDREIRA_CORE,
    "dungeon.altos.bastilha_profunda": ALTOS_COLOSSUS_CORE,
    "dungeon.confins.arquivo_retorno": "material.special.confins.core.arquivo_retorno",
    "dungeon.confins.camara_contradicoes": "material.special.confins.core.regente_fraturado",
}
DUNGEON_SET_RECIPES: dict[str, tuple[str, ...]] = {}


def _veu_recipes(existing: list[RecipeDefinition]) -> list[RecipeDefinition]:
    """Uma Receita Épica do set do Véu por peça e por Grau (autor, 2026-12-31).

    Custa o mesmo que a Épica regional do mesmo Grau, Ofício e espaço.
    """
    epic: dict[tuple, RecipeDefinition] = {}
    for recipe in existing:
        if (
            recipe.creation_enabled and recipe.rarity == "Épico"
            and regional_template(recipe.output_id) is not None
        ):
            epic.setdefault((recipe.grade, recipe.profession_id, recipe.output_slot), recipe)
            epic.setdefault((recipe.grade, None, recipe.output_slot), recipe)
    recipes = []
    for grade in range(1, 7):
        for template in CONTENT_TEMPLATES["veu"]:
            slot, profession_id = _template_slot(template), _regional_profession(template)
            model = epic.get((grade, profession_id, slot)) or epic[(grade, None, slot)]
            kind, tail = template.template_id.split(".")[2], template.template_id.split(".")[-1]
            recipe_id = f"recipe.veu{grade}.{profession_id}.{kind}_{tail}.epico"
            recipes.append(
                replace(
                    model,
                    recipe_id=recipe_id,
                    profession_id=profession_id,
                    name=f"{template.display_name} (Grau {_ROMAN[grade]})",
                    output_name=template.display_name,
                    output_id=template.template_id,
                    unlock_id=recipe_id,
                    description=f"Épico · {slot} · Grau {_ROMAN[grade]}",
                )
            )
    return recipes


def region_core_ids(region_key: str) -> tuple[str, ...]:
    """Os 3 Núcleos de Masmorra da Região, na ordem em que a elevação gasta."""
    first = flagelo_catalog.NUCLEUS_IDS[region_key]
    spare, other = _OTHER_CORES[region_key]
    return (spare, other, first)


_OTHER_CORES = {
    "tdo": (CRYPT_CORE, VIGIA_CORE),
    "vde": (FOSSO_CORE, MATRIARCH_CORE),
    "nareth": (NARETH_GALLERIES_CORE, NARETH_ARCHON_CORE),
    "varzeas": (VARZEAS_INFIRMARY_CORE, VARZEAS_MATRIX_CORE),
    "altos": (ALTOS_PEDREIRA_CORE, ALTOS_COLOSSUS_CORE),
    "confins": (
        "material.special.confins.core.arquivo_retorno",
        "material.special.confins.core.regente_fraturado",
    ),
}


def split_region_cores(
    materials: tuple[MaterialRequirement, ...], owned: Mapping[str, int]
) -> tuple[MaterialRequirement, ...]:
    """Na elevação, o Núcleo pedido aceita qualquer Núcleo de Masmorra da mesma Região.

    Gasta primeiro os que têm menos uso; o que faltar fica na linha do Núcleo original.
    """
    result: list[MaterialRequirement] = []
    for line in materials:
        region = _REGION_BY_CORE.get(line.material_id)
        if region is None:
            result.append(line)
            continue
        missing = line.quantity
        taken: dict[str, int] = {}
        for core in region_core_ids(region):
            if quantity := min(missing, owned.get(core, 0)):
                taken[core] = quantity
                missing -= quantity
        if missing:
            taken[line.material_id] = taken.get(line.material_id, 0) + missing
        result.extend(replace(line, material_id=c, quantity=q) for c, q in taken.items())
    return tuple(result)


_REGION_BY_CORE = {core: region for region, core in flagelo_catalog.NUCLEUS_IDS.items()}


def is_mastery(recipe: RecipeDefinition) -> bool:
    return recipe.recipe_id.startswith(MASTERY_PREFIX)


def ingredient_name(material_id: str) -> str:
    """Nome de um material ou, na Mestria, da Runa ou do frasco que a Receita gasta."""
    if material_id.startswith(RUNE_INGREDIENT):
        family, rarity, grade = material_id.removeprefix(RUNE_INGREDIENT).split(":")
        return f"{rune_title(family, int(grade))} ({rarity})"
    if (item := CONSUMABLE_CATALOG.get(material_id)) is not None:
        return item.name
    return MATERIAL_NAMES.get(material_id, material_id)


BASIC_MATERIALS = frozenset(
    material_id
    for _, forge, leather, *_ in _REGIONAL_MATERIALS.values()
    for material_id in (*forge, *leather)
)


def basics_saved(profession_level: int, seed: str, slot: str = "primary") -> bool:
    """Esta fabricação não gastou os materiais básicos? O sorteio é o do recibo."""
    level, chance = (
        (SECONDARY_SAVING_LEVEL, SECONDARY_SAVING_CHANCE)
        if slot == "secondary"
        else (SAVING_LEVEL, SAVING_CHANCE)
    )
    if profession_level < level:
        return False
    draw = int.from_bytes(sha256(f"{seed}:basics".encode()).digest()[:8], "big")
    return D(draw) < chance * (1 << 64)


def fee_discount(profession_level: int, slot: str = "primary") -> int:
    """Desconto do Ofício na taxa em Coroas, em %."""
    if slot == "secondary":
        return SECONDARY_FEE_DISCOUNT if profession_level >= SECONDARY_FEE_LEVEL else 0
    return FEE_DISCOUNT if profession_level >= FEE_DISCOUNT_LEVEL else 0


def required_profession_level(recipe: RecipeDefinition, slot: str = "primary") -> int:
    """Nível de Ofício que a Receita pede; o Secundário faz o componente no teto dele."""
    if slot == "secondary" and recipe.output_id in COMPONENT_NAMES:
        return SECONDARY_COMPONENT_LEVEL
    return recipe.required_level


def profession_perks(
    profession_id: str, slot: str = "primary"
) -> tuple[tuple[int, str], ...]:
    """``(nível, vantagem)`` do Ofício na posição, para as telas."""
    made = COMPONENT_NAMES[COMPONENT_MADE_BY[profession_id]]
    if slot == "secondary":
        return (
            (SECONDARY_SAVING_LEVEL, "5% de chance de poupar os materiais básicos"),
            (SECONDARY_FEE_LEVEL, f"Taxa em Coroas {SECONDARY_FEE_DISCOUNT}% menor"),
            (SECONDARY_COMPONENT_LEVEL, f"Fabrica {made} para Receitas avançadas"),
        )
    rows = [
        (COMPONENT_LEVEL, f"Fabrica {made} para Receitas avançadas"),
        (SAVING_LEVEL, "10% de chance de poupar os materiais básicos"),
        (FEE_DISCOUNT_LEVEL, f"Taxa em Coroas {FEE_DISCOUNT}% menor"),
        (LEGENDARY_REQUIREMENT, "Capaz de fabricar itens Lendários"),
        (SIGNATURE_LEVEL, "Seus equipamentos mostram “Feito por”"),
        (MYTHIC_REQUIREMENT, "Capaz de fabricar itens Míticos"),
    ]
    mastery = {
        "artificer": "Mestria: cria a Runa Dupla, uma Runa com dois atributos",
        "alchemist": "Mestria: cria a Grande Mistura, duas misturas num só frasco",
        "blacksmith": "Mestria: escolha 1 de 3 passivas ao forjar arma ou armadura "
        "Lendária ou Mítica",
        "leatherworker": "Mestria: escolha 1 de 3 passivas ao costurar armadura Lendária "
        "ou Mítica",
        "jeweler": "Mestria: escolha 1 de 3 passivas ao lapidar Acessório ou Artefato "
        "Épico, Lendário ou Mítico",
    }.get(profession_id)
    if mastery:
        rows.append((MASTERY_LEVEL, mastery))
    if profession_id == "alchemist":
        # A assinatura é só de equipamento: frascos ficam em pilha.
        rows = [row for row in rows if row[0] != SIGNATURE_LEVEL]
        rows.append((SIGNATURE_LEVEL, "10º espaço do Cinto e 10ª Poção de Vigor"))
    elif profession_id == "artificer":
        rows = [row for row in rows if row[0] != SIGNATURE_LEVEL]
    return tuple(sorted(rows))


_FAMILY_RECIPES = _converted_family_recipes(
    _equipment_recipes()
    + _vde_equipment_recipes()
    + _nareth_equipment_recipes()
    + _varzeas_equipment_recipes()
)
_RUNES_AND_ENCHANTMENTS = (
    _rune_recipes()
    + _vde_rune_recipes()
    + _nareth_rune_recipes()
    + _varzeas_rune_recipes()
    + _enchantment_recipes()
    + _vde_enchantment_recipes()
    + _nareth_enchantment_recipes()
    + _varzeas_enchantment_recipes()
)
_HIGH_GRADE_RECIPES = _high_grade_component_recipes()
# As receitas novas entram no fim: os botões já enviados guardam a posição na lista.
RECIPE_DEFINITIONS = tuple(
    _with_components(
        _FAMILY_RECIPES
        + _alchemy_recipes()
        + _RUNES_AND_ENCHANTMENTS
        + _without_special_equipment(_special_recipes())
        + _flagelo_recipes(original=True)
        + _regional_equipment_recipes(_FAMILY_RECIPES)
        + _HIGH_GRADE_RECIPES
        + _flagelo_recipes(original=False)
        # Lendário e Mítico entram no fim: os botões guardam a posição da Receita.
        + _flagelo_recipes(original=True, rarities=("Lendário", "Mítico"))
        + _flagelo_recipes(original=False, rarities=("Lendário", "Mítico"))
        + _more_component_rarities(_RUNES_AND_ENCHANTMENTS + _HIGH_GRADE_RECIPES)
        + _component_recipes()
    )
    + _mastery_recipes()
    + _with_components(_regional_legendary_recipes())
    + _with_components(_dungeon_set_recipes())
    + _with_components(
        _veu_recipes(
            _FAMILY_RECIPES + _regional_equipment_recipes(_FAMILY_RECIPES) + _HIGH_GRADE_RECIPES
        )
    )
)
RECIPE_BY_ID = {recipe.recipe_id: recipe for recipe in RECIPE_DEFINITIONS}
_ENABLED_UNLOCKS = frozenset(
    recipe.unlock_id for recipe in RECIPE_DEFINITIONS if recipe.creation_enabled
)


def special_recipe_enabled(unlock_id: str) -> bool:
    """A Receita especial ainda pode ser descoberta e fabricada?"""
    return unlock_id in _ENABLED_UNLOCKS


LEGENDARY_RECIPES_BY_REGION: dict[str, tuple[str, ...]] = {
    region_key: tuple(
        recipe.unlock_id
        for recipe in RECIPE_DEFINITIONS
        if recipe.unlock_id == recipe.recipe_id
        and recipe.rarity == "Lendário"
        and recipe.recipe_id.split(".")[1] == region_key
    )
    for region_key in _REGIONAL_MATERIALS
}


DUNGEON_SET_RECIPES.update(
    {
        set_key: tuple(
            r.unlock_id for r in RECIPE_DEFINITIONS
            if r.recipe_id.startswith(f"recipe.{set_key}.")
        )
        for set_key in DUNGEON_SET_OF_FAMILY.values()
    }
)


VEU_RECIPES: dict[int, tuple[str, ...]] = {
    grade: tuple(
        r.unlock_id for r in RECIPE_DEFINITIONS if r.recipe_id.startswith(f"recipe.veu{grade}.")
    )
    for grade in range(1, 7)
}


def legendary_recipe_drop(seed: str, region_key: str) -> str:
    """Qual Receita Lendária da Região caiu: as 42 têm a mesma chance."""
    options = LEGENDARY_RECIPES_BY_REGION[region_key]
    draw = sha256(f"{seed}:recipe.legendary".encode()).digest()[:8]
    return options[int.from_bytes(draw, "big") % len(options)]


# Elevar raridade (itens v0.2.0 §4; do Comum desde 2027-01-01, pedido do autor), até o Mítico.
ELEVATION_TARGET = {"Comum": "Raro", "Raro": "Épico", "Épico": "Lendário", "Lendário": "Mítico"}
_EQUIPMENT_RECIPES = tuple(
    recipe
    for recipe in RECIPE_DEFINITIONS
    if recipe.output_kind == "equipment"
    and recipe.creation_enabled
    and recipe.rarity in ELEVATION_TARGET.values()
)


def elevation_recipe(
    item_name: str, template_id: str | None, slot: str, item_level: int, rarity: str
) -> RecipeDefinition | None:
    """A Receita que fabrica a peça na raridade ``rarity``: é dela que sai o custo de elevar.

    Peça sem Receita própria (Troféu, item de missão, item antigo) usa a de uma peça do mesmo
    espaço, Ofício e Grau: o custo depende só disso.
    """
    grade = profession_grade_of_item(item_level)
    options = [recipe for recipe in _EQUIPMENT_RECIPES if recipe.rarity == rarity]
    own = sorted(
        (
            recipe
            for recipe in options
            if (recipe.output_id == template_id if template_id else recipe.output_name == item_name)
        ),
        # A mesma peça pode ter Receita em vários Graus (set do Véu): vale a do nível dela.
        key=lambda recipe: abs(recipe.grade - grade),
    )
    if own:
        return own[0]
    maker = equipment_profession(item_name, template_id)
    same = [recipe for recipe in options if recipe.grade == grade and recipe.output_slot == slot]
    # Receita regional primeiro. Mítico só existe no Flagelo, então vale a dele.
    regional = [
        recipe for recipe in same if not recipe.recipe_id.startswith("recipe.flagelo")
    ] or (same if rarity == "Mítico" else [])
    found = next((recipe for recipe in regional if recipe.profession_id == maker), None) or next(
        iter(regional), None
    )
    if found is None and rarity == "Mítico" and slot == "Torso":
        # Não há Torso Mítico: o custo é o da Cabeça Mítica em dobro (decisão do autor).
        head = elevation_recipe("", None, "Cabeça", item_level, rarity)
        if head is not None:
            return replace(
                head,
                output_slot=slot,
                sw=head.sw * 2,
                profession_id=maker or head.profession_id,
                fixed_materials=tuple(
                    replace(line, quantity=line.quantity * 2)
                    for line in recipe_materials(head, item_level)
                ),
                fixed_crown_cost=recipe_crown_cost(head, item_level) * 2
            )
    return found


def profession_grade_of_item(item_level: int) -> int:
    return min(6, max(1, (item_level + 9) // 10))


def elevation_materials(
    recipe: RecipeDefinition, item_level: int
) -> tuple[MaterialRequirement, ...]:
    """O custo inteiro de fabricar mais 1 Núcleo de Masmorra por SW."""
    nucleus = flagelo_catalog.NUCLEUS_IDS[_REGION_BY_GRADE[recipe.grade]]
    totals: dict[str, MaterialRequirement] = {}
    for line in (
        *recipe_materials(recipe, item_level), MaterialRequirement(nucleus, recipe.sw)
    ):
        known = totals.get(line.material_id)
        totals[line.material_id] = (
            replace(line, quantity=line.quantity + known.quantity) if known else line
        )
    return tuple(totals.values())


RECIPES_BY_PROFESSION = {
    profession_id: tuple(
        recipe for recipe in RECIPE_DEFINITIONS if recipe.profession_id == profession_id
    )
    for profession_id in PROFESSION_IDS
}


_PROFESSION_BY_TEMPLATE = {
    **{t.template_id: t.profession_id for t in flagelo_catalog.TEMPLATES},
    **{
        t.template_id: _regional_profession(t)
        for t in (
            *REGIONAL_TEMPLATES,
            *(t for rows in CONTENT_TEMPLATES.values() for t in rows),
            *(t for rows in MISSION_TEMPLATES.values() for t in rows),
        )
    },
}
_PROFESSION_BY_EQUIPMENT_NAME = {
    **{t.source_name: _regional_profession(t) for t in REGIONAL_TEMPLATES},
    **{
        r.output_name: r.profession_id
        for r in RECIPE_DEFINITIONS
        if r.output_kind == "equipment" and r.output_name
    },
}


def equipment_profession(item_name: str | None, template_id: str | None = None) -> str | None:
    """Ofício que faz a peça: pelo modelo regional ou, em item antigo, pelo nome gravado."""
    return _PROFESSION_BY_TEMPLATE.get(template_id or "") or _PROFESSION_BY_EQUIPMENT_NAME.get(
        item_name or ""
    )


def required_pxp(level: int) -> int:
    """PXP needed for the transition from ``level`` to ``level + 1``."""
    if not 1 <= level < 30:
        raise ValueError("A profession transition level must be between 1 and 29.")
    # Baseline v2.0 §2.11: ceil(10 + 2n + 0,5n²), um ceil só.
    return ceil_int(D(10) + D(2) * level + D("0.5") * level * level)


def profession_grade(level: int) -> int:
    if level < 1:
        return 0
    return max(
        grade
        for grade, minimum in ((1, 1), (2, 3), (3, 6), (4, 9), (5, 12), (6, 15))
        if level >= minimum
    )


PXP_FLOOR = 20
PXP_FLOOR_BELOW = 12


def recipe_pxp_multiplier(current_level: int, recipe_grade: int) -> int:
    distance = profession_grade(current_level) - recipe_grade
    multiplier = 100 if distance <= 0 else 50 if distance == 1 else 20 if distance == 2 else 0
    # Autor, 2026-12-31: até o Ofício 12, toda Receita dá no mínimo 20% (senão o Grau I para no 9).
    if current_level < PXP_FLOOR_BELOW:
        multiplier = max(multiplier, PXP_FLOOR)
    return multiplier


def recipe_pxp(recipe_level: int, current_level: int, recipe_grade: int = 1) -> int:
    # Baseline v2.0 §2.11: ceil((8 + 2L) × mult / 100).
    return ceil_int(
        D(8 + 2 * recipe_level) * recipe_pxp_multiplier(current_level, recipe_grade) / D(100)
    )


def apply_profession_pxp(level: int, pxp: int, gained: int, cap: int) -> tuple[int, int]:
    """Apply exact PXP, crossing levels without storing progress past the slot cap."""
    if not 1 <= level <= cap or pxp < 0 or gained < 0:
        raise ValueError("Invalid profession progression state.")
    if level >= cap:
        return cap, 0
    remaining = pxp + gained
    while level < cap:
        threshold = required_pxp(level)
        if remaining < threshold:
            return level, remaining
        remaining -= threshold
        level += 1
    return cap, 0


def profession_change_cost(character_level: int, *, replacement: bool) -> int:
    factor = D("1.00") if replacement else D("0.50")
    return ceil_crowns(factor, character_level)


def recipe_materials(recipe: RecipeDefinition, item_level: int) -> tuple[MaterialRequirement, ...]:
    if recipe.fixed_materials:
        return recipe.fixed_materials
    if recipe.output_kind != "equipment":
        return ()
    total = recipe.basic_materials * recipe.sw
    if recipe.primary_material_id is None or recipe.secondary_material_id is None:
        raise ValueError("Equipment recipe is missing its material proportion.")
    primary = ceil_int(D(total) * recipe.primary_ratio)
    result = [
        MaterialRequirement(recipe.primary_material_id, primary),
        MaterialRequirement(recipe.secondary_material_id, total - primary),
    ]
    if recipe.catalyst_per_sw:
        result.append(
            MaterialRequirement(
                recipe.catalyst_material_id or CATALYST_I,
                recipe.catalyst_per_sw * recipe.sw,
                False,
            )
        )
    if recipe.fragment_per_sw:
        result.append(
            MaterialRequirement(
                recipe.fragment_material_id or FRAGMENT_I,
                recipe.fragment_per_sw * recipe.sw,
                False,
            )
        )
    return tuple(item for item in result if item.quantity > 0)


def recipe_crown_cost(recipe: RecipeDefinition, item_level: int) -> int:
    if recipe.fixed_crown_cost is not None:
        return recipe.fixed_crown_cost
    if recipe.output_kind != "equipment" or recipe.rarity is None:
        return 0
    factor = HIGH_COST_FACTORS.get(recipe.rarity) or RARITY_COST_FACTORS[recipe.rarity]
    if recipe.grade == 1:
        factor = GRADE_ONE_COST_FACTORS.get(recipe.rarity, factor)
    return ceil_int(crowns_per_level(item_level) * recipe.sw * factor)


def recipe_item_level(character_level: int, recipe_grade: int = 1) -> int:
    floors = (1, 11, 21, 31, 41, 51)
    ceilings = (10, 20, 30, 40, 50, 60)
    if not 1 <= recipe_grade <= 6:
        raise ValueError("Recipe grade must be between I and VI.")
    floor_level, ceiling = floors[recipe_grade - 1], ceilings[recipe_grade - 1]
    if character_level < floor_level:
        raise ValueError("Character does not meet the recipe grade level floor.")
    return min(character_level, ceiling)


def slot_cap(slot: ProfessionSlot | str) -> int:
    return SLOT_CAPS[ProfessionSlot(slot)]


def profession_name(profession_id: str) -> str:
    return PROFESSION_BY_ID[profession_id].name


def recipes_for(profession_id: str) -> tuple[RecipeDefinition, ...]:
    return RECIPES_BY_PROFESSION.get(profession_id, ())


def canonical_recipe(recipe_id: str) -> RecipeDefinition | None:
    return RECIPE_BY_ID.get(recipe_id)


def enchantment_names_by_grade(grade: int) -> tuple[str, ...]:
    """Encantamentos fabricáveis de um Grau: o conjunto que também cai (fase 4b)."""
    from asterion.domain.equipment_modifications import ENCHANTMENT_FAMILIES

    return tuple(
        dict.fromkeys(
            recipe.name
            for recipe in RECIPE_DEFINITIONS
            if recipe.output_kind == "enchantment"
            and recipe.grade == grade
            and recipe.name in ENCHANTMENT_FAMILIES
        )
    )
