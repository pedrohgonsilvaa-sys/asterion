"""Application services for the post-P1 Road hunt and exploration loop."""
# ruff: noqa: E501

import logging
import random
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from html import escape as html_escape
from types import SimpleNamespace
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application import scene_fights
from asterion.application import side_missions as _side_missions  # noqa: F401 (dono de cena)
from asterion.application.active_arts import load_active_art_configuration
from asterion.application.belt import refill_belts
from asterion.application.bestiary import BESTIARY_STAGE_LABELS, BestiaryRecorder
from asterion.application.chronicle_activities import desbravar_offer, settle_desbravar
from asterion.application.combat_configuration_guard import (
    CombatConfigurationLocked,
    lock_for_combat_configuration_mutation,
)
from asterion.application.combat_names import combat_display_name
from asterion.application.contracts import (
    count_defeated,
    rastro_targets,
    record_hunt_victory,
)
from asterion.application.cosmetic_catalog import RARITY_EMOJI
from asterion.application.equipment import equipment_instance_payload
from asterion.application.equipment_configuration import (
    load_equipment_configuration,
    reconcile_character_hp,
)
from asterion.application.fallen_xp import (
    SCOPE_REGION,
    apply_pve_death,
    fallen_from,
    recover_fallen_xp,
)
from asterion.application.first_steps import (
    REST,
    USE_ART,
    complete_first_step,
    done_first_steps,
    used_an_art,
)
from asterion.application.flagelo_contributions import record_contribution
from asterion.application.guild_works import character_work_levels
from asterion.application.inventory_capacity import (
    inventory_capacity,
    inventory_slots,
    pending_capacity,
)
from asterion.application.knowledge_catalog import CREATURE_PRESENTATION
from asterion.application.progression import consolidate_character_level, level_xp
from asterion.application.recipe_items import drop_recipe, grant_recipe_item
from asterion.application.scene_fights import SceneFight
from asterion.application.ttk_telemetry import (
    SOURCE_EXPLORE,
    SOURCE_HUNT_MANUAL,
    record_abandoned_hunt,
    record_hunt,
)
from asterion.application.vigor import reconcile_character_vigor, spend_action_vigor
from asterion.application.vigor_drops import drop_vigor_items
from asterion.domain import dungeon_keys
from asterion.domain.approved_texts import MATERIAL_TEXTS
from asterion.domain.chronicle_content import REGIONS_BY_NAME, is_chronicle_result
from asterion.domain.combat import (
    FLEE_ACTION,
    CombatConsumableOption,
    act,
    active_player_key,
    combat_consumable_options,
    flee,
    turn_expired,
    use_combat_consumable,
)
from asterion.domain.consumables import (
    BOSS_MIXTURE_CHANCE,
    HEALING_POTION_BY_REGION,
    ConsumableFamily,
    boss_mixture_drop,
    elite_flask_drop,
)
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.drop_table import (
    CATALYST_DROP_CHANCE,
    EQUIPMENT_DROP_CHANCE,
    FRAGMENT_DROP_CHANCE,
    HEALING_POTION_DROP_CHANCE,
)
from asterion.domain.economy import ceil_crowns
from asterion.domain.equipment_modifications import equipment_grade
from asterion.domain.equipment_special import (
    boss_special_roll,
    make_special,
    maybe_special_for_source,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.guild_works import with_bonus
from asterion.domain.hub_discovery import (
    REGION_DISCOVERABLE_BRAZIERS,
    REGION_DISCOVERABLE_DUNGEONS,
    brazier_find_percent,
    dungeon_find_percent,
    is_wounded,
    wounded_brazier_percent,
)
from asterion.domain.item_names import (
    consumable_emoji,
    pluralize_item,
    recipe_before_codex,
    recipe_drop_line,
    rune_emoji,
    rune_names_by_family,
    rune_title,
)
from asterion.domain.legacy import legacy_xp_factor
from asterion.domain.npc_shop import REGION_MAX_LEVEL
from asterion.domain.professions import RECIPE_BY_ID, legendary_recipe_drop
from asterion.domain.recipe_gate import (
    ELITE_LEGENDARY_EQUIPMENT_RECIPE_CHANCE,
    ELITE_MIXTURE_CHANCE,
)
from asterion.domain.region_passage import (
    NEXT_REGION,
    PASSAGE_BRAZIER,
    PASSAGE_PERCENT,
    REGION_NAMES,
    REGION_ORDER,
    passage_result_id,
    passage_text,
)
from asterion.domain.road import (
    ALTOS_ABRIGO,
    ALTOS_ABRIGO_ACCESS_UNLOCK,
    ALTOS_ABRIGO_BRAZIER,
    ALTOS_ABRIGO_LOCATION,
    ALTOS_BASIC_MATERIAL_CREATURE_IDS,
    ALTOS_BASTILHA,
    ALTOS_BASTILHA_ACCESS_UNLOCK,
    ALTOS_BASTILHA_BRAZIER,
    ALTOS_BASTILHA_DUNGEON_UNLOCK,
    ALTOS_BASTILHA_EXPLORE_UNLOCK,
    ALTOS_BASTILHA_HUNT_UNLOCK,
    ALTOS_BASTILHA_LOCATION,
    ALTOS_CORACAO,
    ALTOS_CORACAO_ACCESS_UNLOCK,
    ALTOS_CORACAO_LOCATION,
    ALTOS_ESCARPA,
    ALTOS_ESCARPA_ACCESS_UNLOCK,
    ALTOS_ESCARPA_BRAZIER,
    ALTOS_ESCARPA_EXPLORE_UNLOCK,
    ALTOS_ESCARPA_HUNT_UNLOCK,
    ALTOS_ESCARPA_LOCATION,
    ALTOS_PEDREIRA_BRAZIER,
    ALTOS_PEDREIRAS,
    ALTOS_PEDREIRAS_ACCESS_UNLOCK,
    ALTOS_PEDREIRAS_DUNGEON_UNLOCK,
    ALTOS_PEDREIRAS_EXPLORE_UNLOCK,
    ALTOS_PEDREIRAS_HUNT_UNLOCK,
    ALTOS_PEDREIRAS_LOCATION,
    ALTOS_PONTES,
    ALTOS_PONTES_ACCESS_UNLOCK,
    ALTOS_PONTES_BRAZIER,
    ALTOS_PONTES_EXPLORE_UNLOCK,
    ALTOS_PONTES_HUNT_UNLOCK,
    ALTOS_PONTES_LOCATION,
    ALTOS_REGION,
    BOSQUE_BRAZIER,
    BOSQUE_LOCATION,
    CHARNECA_BRAZIER,
    CHARNECA_LOCATION,
    CONFINS_ARQUIVO_RETORNO_DUNGEON_UNLOCK,
    CONFINS_BASIC_MATERIAL_CREATURE_IDS,
    CONFINS_CAMARA_CONTRADICOES_DUNGEON_UNLOCK,
    CONFINS_CAMARA_REGENCIA,
    CONFINS_CAMARA_REGENCIA_ACCESS_UNLOCK,
    CONFINS_CAMARA_REGENCIA_LOCATION,
    CONFINS_COURO_MARCHA,
    CONFINS_ESTRADA_CONFERIDA_BRAZIER,
    CONFINS_ESTRADAS_ACCESS_UNLOCK,
    CONFINS_ESTRADAS_AUSENTES,
    CONFINS_ESTRADAS_AUSENTES_LOCATION,
    CONFINS_ESTRADAS_EXPLORE_UNLOCK,
    CONFINS_ESTRADAS_HUNT_UNLOCK,
    CONFINS_FERRO_BALIZA,
    CONFINS_FRATURAS_ACCESS_UNLOCK,
    CONFINS_FRATURAS_EXPLORE_UNLOCK,
    CONFINS_FRATURAS_HUNT_UNLOCK,
    CONFINS_FRATURAS_LIMIAR,
    CONFINS_FRATURAS_LIMIAR_LOCATION,
    CONFINS_LIMIAR_FIRME_BRAZIER,
    CONFINS_MARCHA,
    CONFINS_MARCHA_ACCESS_UNLOCK,
    CONFINS_MARCHA_EXPLORE_UNLOCK,
    CONFINS_MARCHA_HUNT_UNLOCK,
    CONFINS_MARCHA_LOCATION,
    CONFINS_MARCO_DUPLO_BRAZIER,
    CONFINS_MUSGO_LIMIAR,
    CONFINS_NO_CENTRAL,
    CONFINS_NO_CENTRAL_ACCESS_UNLOCK,
    CONFINS_NO_CENTRAL_EXPLORE_UNLOCK,
    CONFINS_NO_CENTRAL_HUNT_UNLOCK,
    CONFINS_NO_CENTRAL_LOCATION,
    CONFINS_NO_RETORNO_BRAZIER,
    CONFINS_PO_REFERENCIA,
    CONFINS_REGION,
    CONFINS_REGION_UNLOCK,
    CONFINS_TESTEMUNHA_BRAZIER,
    CONFINS_ULTIMO_REFUGIO,
    CONFINS_ULTIMO_REFUGIO_ACCESS_UNLOCK,
    CONFINS_ULTIMO_REFUGIO_LOCATION,
    EARLY_DROP_MAX_LEVEL,
    EXPLORATION_PROFILES,
    FIRST_USEFUL_DROP_KILLS,
    FIRST_USEFUL_DROP_UNLOCK,
    HUNT_PROFILES,
    LOCATION_LEVEL_BANDS,
    MATERIAL_POOLS,
    NARETH_BASIC_MATERIAL_CREATURE_IDS,
    NARETH_BRAZIER_CAMPOS,
    NARETH_BRAZIER_CANAIS,
    NARETH_BRAZIER_HORIZONTE,
    NARETH_BRAZIER_OBSERVATORIO,
    NARETH_BRAZIER_POSTO,
    NARETH_CAMARA,
    NARETH_CAMARA_LOCATION,
    NARETH_CAMPINAS,
    NARETH_CAMPINAS_LOCATION,
    NARETH_CAMPINAS_POSTO_ROUTE,
    NARETH_CAMPOS,
    NARETH_CAMPOS_LOCATION,
    NARETH_CAMPOS_OBSERVATORIO_ROUTE,
    NARETH_CANAIS,
    NARETH_CANAIS_CAMPOS_ROUTE,
    NARETH_CANAIS_LOCATION,
    NARETH_EXPLORE_UNLOCK,
    NARETH_OBSERVATORIO,
    NARETH_OBSERVATORIO_CAMARA_ROUTE,
    NARETH_OBSERVATORIO_LOCATION,
    NARETH_POSTO,
    NARETH_POSTO_CANAIS_ROUTE,
    NARETH_POSTO_LOCATION,
    NARETH_REGION_UNLOCK,
    PLAYABLE_EXPLORATION_PROFILES,
    RARITY_STATS,
    ROAD_EXPLORATION_PROFILE,
    ROAD_LOCATION,
    RUINS_BRAZIER,
    RUINS_LOCATION,
    RUINS_PROFILE,
    RULESET,
    VARZEAS_BASIC_MATERIAL_CREATURE_IDS,
    VARZEAS_BREJOS,
    VARZEAS_BREJOS_BRAZIER,
    VARZEAS_BREJOS_EXPLORE_UNLOCK,
    VARZEAS_BREJOS_HORTOS_ROUTE,
    VARZEAS_BREJOS_HUNT_UNLOCK,
    VARZEAS_BREJOS_LOCATION,
    VARZEAS_CAMARA,
    VARZEAS_CAMARA_ACCESS_UNLOCK,
    VARZEAS_CAMARA_LOCATION,
    VARZEAS_DIQUES,
    VARZEAS_DIQUES_BRAZIER,
    VARZEAS_DIQUES_EXPLORE_UNLOCK,
    VARZEAS_DIQUES_HUNT_UNLOCK,
    VARZEAS_DIQUES_LOCATION,
    VARZEAS_DIQUES_PORTO_ROUTE,
    VARZEAS_GALERIAS,
    VARZEAS_GALERIAS_BRAZIER,
    VARZEAS_GALERIAS_CAMARA_ROUTE,
    VARZEAS_GALERIAS_EXPLORE_UNLOCK,
    VARZEAS_GALERIAS_HUNT_UNLOCK,
    VARZEAS_GALERIAS_LOCATION,
    VARZEAS_HORTOS,
    VARZEAS_HORTOS_BRAZIER,
    VARZEAS_HORTOS_EXPLORE_UNLOCK,
    VARZEAS_HORTOS_GALERIAS_ROUTE,
    VARZEAS_HORTOS_HUNT_UNLOCK,
    VARZEAS_HORTOS_LOCATION,
    VARZEAS_PORTO,
    VARZEAS_PORTO_BRAZIER,
    VARZEAS_PORTO_BREJOS_ROUTE,
    VARZEAS_PORTO_LOCATION,
    VARZEAS_REGION_ENTRY_UNLOCK,
    VDE_BAIXIOS_BRAZIER,
    VDE_BAIXIOS_CLAUSTRO_ROUTE,
    VDE_BAIXIOS_LOCATION,
    VDE_BASIC_MATERIAL_CREATURE_IDS,
    VDE_BERCO_LOCATION,
    VDE_CLAUSTRO_BERCO_ROUTE,
    VDE_CLAUSTRO_BRAZIER,
    VDE_CLAUSTRO_LOCATION,
    VDE_GARGANTA_BRAZIER,
    VDE_GARGANTA_LOCATION,
    VDE_GARGANTA_VIGILIA_ROUTE,
    VDE_MATA_BAIXIOS_ROUTE,
    VDE_MATA_BRAZIER,
    VDE_MATA_EXPLORE_UNLOCK,
    VDE_MATA_LOCATION,
    VDE_SANCTUARY_UNLOCK,
    VDE_VIGILIA_MATA_ROUTE,
    create_road_combat,
    creature_for,
    crowns,
    eligible_creature_weights,
    enemy_xp,
    equipment_rarity,
    equipment_suits_class,
    exploration_entry_level,
    favors_class,
    hunt_enemy_level,
    hunt_profile_for_local_id,
    hunt_profile_for_location,
    material_for,
    materialize_equipment,
    powerlevel_factor,
    rune_potency,
    scale_reward_by_rarity,
    select_creature,
    select_exploration_result,
    select_rarity,
    select_variant,
    weighted_choice,
)
from asterion.domain.road import CONFINS_LOCATION_CATALOG as CONFINS_LOCATION_ENTRIES
from asterion.domain.rounding import ceil_int
from asterion.domain.tdo_explore import CAMARA_LOCATION_ID
from asterion.domain.tdo_hub import (
    CAMARA_LABEL,
    HUB_LOCALS,
    HUB_LOCATION_LABELS,
    hub_destinations,
    is_hub_step,
    location_id_for_label,
)
from asterion.domain.vde_fosso import (
    FOSSO_DISCOVERY_UNLOCK,
)
from asterion.domain.vigor import (
    VIGOR_COST_PER_ACTION,
    VIGOR_XP_PENALTY_FACTOR,
    vigor_keep_drop,
    vigor_scaled,
    vigor_units,
)
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.combat_repository import CombatRepository
from asterion.infrastructure.db.models import (
    Achievement,
    BestiaryEntry,
    BestiaryEvidence,
    BlockedDelivery,
    Brazier,
    Character,
    CodexEntry,
    CodexFragment,
    ConsumableStack,
    DungeonLobby,
    DungeonLobbyMember,
    DungeonMatchQueue,
    DungeonRun,
    DungeonRunMember,
    EquipmentItem,
    ExplorationAttempt,
    GameActivity,
    Guild,
    GuildMember,
    HuntContext,
    LocationDiscovery,
    MaterialStack,
    PendingItem,
    PvpveCollision,
    PvpveCollisionMember,
    RegionPassage,
    RewardComponent,
    RewardEvent,
    RuneStack,
    Unlock,
    WorldState,
)

ROAD = "Estrada das Cinzas"
REFUGE = "Refúgio do Ocaso"
CHARNECA = "Charneca da Fuligem"
BOSQUE = "Bosque Calcinado"
RUINS = "Ruínas do Vigia"
CAMARA = CAMARA_LABEL
CAMARA_LOCATION = CAMARA_LOCATION_ID
VDE_GARGANTA = "Garganta dos Laços"
VDE_VIGILIA = "Vigília do Vale"
VDE_MATA = "Mata Suspensa"
VDE_BAIXIOS = "Baixios Enredados"
VDE_CLAUSTRO = "Claustro das Raízes"
VDE_BERCO = "Berço da Matriarca"
NARETH_CAMPINAS_LABEL = NARETH_CAMPINAS
NARETH_POSTO_LABEL = NARETH_POSTO
NARETH_CAMARA_LABEL = NARETH_CAMARA
REGION = "Terras do Ocaso"
VDE_REGION = "Vales dos Enforcados"
NARETH_REGION = "Planícies de Nareth"
VARZEAS_REGION = "Várzeas Carmesins"
ALTOS_REGION_LABEL = ALTOS_REGION
CONFINS_REGION_LABEL = CONFINS_REGION
ALTOS_ESCARPA_LABEL = ALTOS_ESCARPA
ALTOS_ABRIGO_LABEL = ALTOS_ABRIGO
ALTOS_PONTES_LABEL = ALTOS_PONTES
ALTOS_PEDREIRAS_LABEL = ALTOS_PEDREIRAS
ALTOS_BASTILHA_LABEL = ALTOS_BASTILHA
ALTOS_CORACAO_LABEL = ALTOS_CORACAO
CONFINS_MARCHA_LABEL = CONFINS_MARCHA
CONFINS_ULTIMO_REFUGIO_LABEL = CONFINS_ULTIMO_REFUGIO
CONFINS_ESTRADAS_AUSENTES_LABEL = CONFINS_ESTRADAS_AUSENTES
CONFINS_FRATURAS_LIMIAR_LABEL = CONFINS_FRATURAS_LIMIAR
CONFINS_NO_CENTRAL_LABEL = CONFINS_NO_CENTRAL
CONFINS_CAMARA_REGENCIA_LABEL = CONFINS_CAMARA_REGENCIA
CONFINS_LOCATION_CATALOG = tuple(label for _, label in CONFINS_LOCATION_ENTRIES)
VARZEAS_DIQUES_LABEL = VARZEAS_DIQUES
VARZEAS_PORTO_LABEL = VARZEAS_PORTO
VARZEAS_BREJOS_LABEL = VARZEAS_BREJOS
VARZEAS_HORTOS_LABEL = VARZEAS_HORTOS
VARZEAS_GALERIAS_LABEL = VARZEAS_GALERIAS
VARZEAS_CAMARA_LABEL = VARZEAS_CAMARA
ALTOS_LOCATIONS = frozenset((ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL, ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL))
CONFINS_LOCATIONS = frozenset((CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL, CONFINS_ESTRADAS_AUSENTES_LABEL, CONFINS_FRATURAS_LIMIAR_LABEL, CONFINS_NO_CENTRAL_LABEL))
VDE_LOCATIONS = frozenset((VDE_GARGANTA, VDE_VIGILIA, VDE_MATA, VDE_BAIXIOS, VDE_CLAUSTRO, VDE_BERCO))
NARETH_LOCATIONS = frozenset((NARETH_CAMPINAS_LABEL, NARETH_POSTO_LABEL, NARETH_CANAIS, NARETH_CAMPOS, NARETH_OBSERVATORIO, NARETH_CAMARA_LABEL))
VARZEAS_LOCATIONS = frozenset((VARZEAS_DIQUES_LABEL, VARZEAS_PORTO_LABEL, VARZEAS_BREJOS_LABEL, VARZEAS_HORTOS_LABEL, VARZEAS_GALERIAS_LABEL, VARZEAS_CAMARA_LABEL))
NARETH_REGION_ROUTE_ENDPOINTS = frozenset((VDE_BERCO, NARETH_CAMPINAS_LABEL))
NARETH_VARZEAS_ROUTE_ENDPOINTS = frozenset((NARETH_CAMARA_LABEL, VARZEAS_DIQUES_LABEL))
VARZEAS_DIQUES_PORTO_ROUTE_ENDPOINTS = frozenset((VARZEAS_DIQUES_LABEL, VARZEAS_PORTO_LABEL))
VARZEAS_PORTO_BREJOS_ROUTE_ENDPOINTS = frozenset((VARZEAS_PORTO_LABEL, VARZEAS_BREJOS_LABEL))
VARZEAS_BREJOS_HORTOS_ROUTE_ENDPOINTS = frozenset((VARZEAS_BREJOS_LABEL, VARZEAS_HORTOS_LABEL))
VARZEAS_HORTOS_GALERIAS_ROUTE_ENDPOINTS = frozenset((VARZEAS_HORTOS_LABEL, VARZEAS_GALERIAS_LABEL))
VARZEAS_GALERIAS_CAMARA_ROUTE_ENDPOINTS = frozenset((VARZEAS_GALERIAS_LABEL, VARZEAS_CAMARA_LABEL))
VARZEAS_CAMARA_ALTOS_ROUTE_ENDPOINTS = frozenset((VARZEAS_CAMARA_LABEL, ALTOS_ESCARPA_LABEL))
ALTOS_ESCARPA_ABRIGO_ROUTE_ENDPOINTS = frozenset((ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL))
ALTOS_ABRIGO_PONTES_ROUTE_ENDPOINTS = frozenset((ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL))
ALTOS_PONTES_PEDREIRAS_ROUTE_ENDPOINTS = frozenset((ALTOS_PONTES_LABEL, ALTOS_PEDREIRAS_LABEL))
ALTOS_PEDREIRAS_BASTILHA_ROUTE_ENDPOINTS = frozenset((ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL))
ALTOS_BASTILHA_CORACAO_ROUTE_ENDPOINTS = frozenset((ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL))
ALTOS_CONFINS_ROUTE_ENDPOINTS = frozenset((ALTOS_CORACAO_LABEL, CONFINS_MARCHA_LABEL))
CONFINS_MARCHA_REFUGIO_ROUTE_ENDPOINTS = frozenset((CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL))
CONFINS_REFUGIO_ESTRADAS_ROUTE_ENDPOINTS = frozenset((CONFINS_ULTIMO_REFUGIO_LABEL, CONFINS_ESTRADAS_AUSENTES_LABEL))
CONFINS_ESTRADAS_FRATURAS_ROUTE_ENDPOINTS = frozenset((CONFINS_ESTRADAS_AUSENTES_LABEL, CONFINS_FRATURAS_LIMIAR_LABEL))
CONFINS_FRATURAS_NO_ROUTE_ENDPOINTS = frozenset((CONFINS_FRATURAS_LIMIAR_LABEL, CONFINS_NO_CENTRAL_LABEL))
CONFINS_NO_CAMARA_ROUTE_ENDPOINTS = frozenset((CONFINS_NO_CENTRAL_LABEL, CONFINS_CAMARA_REGENCIA_LABEL))
NARETH_CAMPINAS_POSTO_ROUTE_ENDPOINTS = frozenset((NARETH_CAMPINAS_LABEL, NARETH_POSTO_LABEL))
NARETH_POSTO_CANAIS_ROUTE_ENDPOINTS = frozenset((NARETH_POSTO_LABEL, NARETH_CANAIS))
NARETH_CANAIS_CAMPOS_ROUTE_ENDPOINTS = frozenset((NARETH_CANAIS, NARETH_CAMPOS))
NARETH_CAMPOS_OBSERVATORIO_ROUTE_ENDPOINTS = frozenset((NARETH_CAMPOS, NARETH_OBSERVATORIO))
NARETH_OBSERVATORIO_CAMARA_ROUTE_ENDPOINTS = frozenset((NARETH_OBSERVATORIO, NARETH_CAMARA_LABEL))
P2_QUEST_ID = "P2"
P3_QUEST_ID = "P3"
P4_QUEST_ID = "P4"
S4_QUEST_ID = "S4"
CHARNECA_ROUTE_ENDPOINTS = frozenset((REFUGE, CHARNECA))
BOSQUE_ROUTE_ENDPOINTS = frozenset((CHARNECA, BOSQUE))
BOSQUE_RUINS_ROUTE_ENDPOINTS = frozenset((BOSQUE, RUINS))
VDE_GARGANTA_VIGILIA_ROUTE_ENDPOINTS = frozenset((VDE_GARGANTA, VDE_VIGILIA))
VDE_VIGILIA_MATA_ROUTE_ENDPOINTS = frozenset((VDE_VIGILIA, VDE_MATA))
VDE_MATA_BAIXIOS_ROUTE_ENDPOINTS = frozenset((VDE_MATA, VDE_BAIXIOS))
VDE_BAIXIOS_CLAUSTRO_ROUTE_ENDPOINTS = frozenset((VDE_BAIXIOS, VDE_CLAUSTRO))
VDE_CLAUSTRO_BERCO_ROUTE_ENDPOINTS = frozenset((VDE_CLAUSTRO, VDE_BERCO))
# v1.0.18 (33.1): as rotas antigas Refúgio-Charneca, Charneca-Bosque e Bosque-Ruínas
# deixaram de ser caminhos; a navegação das Terras do Ocaso é o hub do Refúgio.
OVERLAND_ROUTE_PAIRS = (
    VDE_GARGANTA_VIGILIA_ROUTE_ENDPOINTS,
    VDE_VIGILIA_MATA_ROUTE_ENDPOINTS,
    VDE_MATA_BAIXIOS_ROUTE_ENDPOINTS,
    VDE_BAIXIOS_CLAUSTRO_ROUTE_ENDPOINTS,
    VDE_CLAUSTRO_BERCO_ROUTE_ENDPOINTS,
    NARETH_REGION_ROUTE_ENDPOINTS,
    NARETH_CAMPINAS_POSTO_ROUTE_ENDPOINTS,
    NARETH_POSTO_CANAIS_ROUTE_ENDPOINTS,
    NARETH_CANAIS_CAMPOS_ROUTE_ENDPOINTS,
    NARETH_CAMPOS_OBSERVATORIO_ROUTE_ENDPOINTS,
    NARETH_OBSERVATORIO_CAMARA_ROUTE_ENDPOINTS,
    NARETH_VARZEAS_ROUTE_ENDPOINTS,
    VARZEAS_DIQUES_PORTO_ROUTE_ENDPOINTS,
    VARZEAS_PORTO_BREJOS_ROUTE_ENDPOINTS,
    VARZEAS_BREJOS_HORTOS_ROUTE_ENDPOINTS,
    VARZEAS_HORTOS_GALERIAS_ROUTE_ENDPOINTS,
    VARZEAS_GALERIAS_CAMARA_ROUTE_ENDPOINTS,
    VARZEAS_CAMARA_ALTOS_ROUTE_ENDPOINTS,
    ALTOS_ESCARPA_ABRIGO_ROUTE_ENDPOINTS,
    ALTOS_ABRIGO_PONTES_ROUTE_ENDPOINTS,
    ALTOS_PONTES_PEDREIRAS_ROUTE_ENDPOINTS,
    ALTOS_PEDREIRAS_BASTILHA_ROUTE_ENDPOINTS,
    ALTOS_BASTILHA_CORACAO_ROUTE_ENDPOINTS,
    ALTOS_CONFINS_ROUTE_ENDPOINTS,
    CONFINS_MARCHA_REFUGIO_ROUTE_ENDPOINTS,
    CONFINS_REFUGIO_ESTRADAS_ROUTE_ENDPOINTS,
    CONFINS_ESTRADAS_FRATURAS_ROUTE_ENDPOINTS,
    CONFINS_FRATURAS_NO_ROUTE_ENDPOINTS,
    CONFINS_NO_CAMARA_ROUTE_ENDPOINTS,
)
TDO_HUB_PROFILE_IDS = frozenset((ROAD_LOCATION, CHARNECA_LOCATION, BOSQUE_LOCATION, RUINS_LOCATION))
HUB_DESTINATION_LABELS = frozenset((REFUGE, *(label for label, _ in HUB_LOCALS)))
TRAVEL_LOCATIONS = frozenset((CAMARA, ROAD, REFUGE, CHARNECA, BOSQUE, RUINS, VDE_GARGANTA, VDE_VIGILIA, VDE_MATA, VDE_BAIXIOS, VDE_CLAUSTRO, VDE_BERCO, NARETH_CAMPINAS_LABEL, NARETH_POSTO_LABEL, NARETH_CANAIS, NARETH_CAMPOS, NARETH_OBSERVATORIO, NARETH_CAMARA_LABEL, VARZEAS_DIQUES_LABEL, VARZEAS_PORTO_LABEL, VARZEAS_BREJOS_LABEL, VARZEAS_HORTOS_LABEL, VARZEAS_GALERIAS_LABEL, VARZEAS_CAMARA_LABEL, ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL, ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL, CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL, CONFINS_ESTRADAS_AUSENTES_LABEL, CONFINS_FRATURAS_LIMIAR_LABEL, CONFINS_NO_CENTRAL_LABEL, CONFINS_CAMARA_REGENCIA_LABEL))
def _fixed_percent_xp(reference_level: int, percent: str) -> int:
    return ceil_int(Decimal(level_xp(reference_level)) * Decimal(percent))


BRAZIER_FOR_LOCATION = {
    ROAD: "tdo.brazier.estrada",
    REFUGE: "tdo.brazier.refugio_do_ocaso",
    CHARNECA: CHARNECA_BRAZIER,
    BOSQUE: BOSQUE_BRAZIER,
    RUINS: RUINS_BRAZIER,
    VDE_GARGANTA: VDE_GARGANTA_BRAZIER,
    VDE_VIGILIA: "vde.brazier.vigilia_do_vale",
    VDE_MATA: VDE_MATA_BRAZIER,
    VDE_BAIXIOS: VDE_BAIXIOS_BRAZIER,
    VDE_CLAUSTRO: VDE_CLAUSTRO_BRAZIER,
    NARETH_CAMPINAS_LABEL: NARETH_BRAZIER_HORIZONTE,
    NARETH_POSTO_LABEL: NARETH_BRAZIER_POSTO,
    NARETH_CANAIS: NARETH_BRAZIER_CANAIS,
    NARETH_CAMPOS: NARETH_BRAZIER_CAMPOS,
    NARETH_OBSERVATORIO: NARETH_BRAZIER_OBSERVATORIO,
    VARZEAS_DIQUES_LABEL: VARZEAS_DIQUES_BRAZIER,
    VARZEAS_PORTO_LABEL: VARZEAS_PORTO_BRAZIER,
    VARZEAS_BREJOS_LABEL: VARZEAS_BREJOS_BRAZIER,
    VARZEAS_HORTOS_LABEL: VARZEAS_HORTOS_BRAZIER,
    VARZEAS_GALERIAS_LABEL: VARZEAS_GALERIAS_BRAZIER,
    ALTOS_ESCARPA_LABEL: ALTOS_ESCARPA_BRAZIER,
    ALTOS_ABRIGO_LABEL: ALTOS_ABRIGO_BRAZIER,
    ALTOS_PONTES_LABEL: ALTOS_PONTES_BRAZIER,
    ALTOS_PEDREIRAS_LABEL: ALTOS_PEDREIRA_BRAZIER,
    ALTOS_BASTILHA_LABEL: ALTOS_BASTILHA_BRAZIER,
    CONFINS_MARCHA_LABEL: CONFINS_MARCO_DUPLO_BRAZIER,
    CONFINS_ULTIMO_REFUGIO_LABEL: CONFINS_TESTEMUNHA_BRAZIER,
    CONFINS_ESTRADAS_AUSENTES_LABEL: CONFINS_ESTRADA_CONFERIDA_BRAZIER,
    CONFINS_FRATURAS_LIMIAR_LABEL: CONFINS_LIMIAR_FIRME_BRAZIER,
    CONFINS_NO_CENTRAL_LABEL: CONFINS_NO_RETORNO_BRAZIER,
}
BRAZIER_DETAILS = {
    "tdo.brazier.estrada": (ROAD, "Braseiro da Estrada"),
    "tdo.brazier.refugio_do_ocaso": (REFUGE, "Braseiro do Refúgio"),
    CHARNECA_BRAZIER: (CHARNECA, "Braseiro do Vento Morto"),
    BOSQUE_BRAZIER: (BOSQUE, "Braseiro dos Galhos Mortos"),
    RUINS_BRAZIER: (RUINS, "Braseiro do Poente"),
    VDE_GARGANTA_BRAZIER: (VDE_GARGANTA, "Braseiro dos Laços"),
    "vde.brazier.vigilia_do_vale": (VDE_VIGILIA, "Braseiro da Vigília"),
    VDE_MATA_BRAZIER: (VDE_MATA, "Braseiro das Copas Suspensas"),
    VDE_BAIXIOS_BRAZIER: (VDE_BAIXIOS, "Braseiro da Turfa Fria"),
    VDE_CLAUSTRO_BRAZIER: (VDE_CLAUSTRO, "Braseiro das Pedras Enlaçadas"),
    NARETH_BRAZIER_HORIZONTE: (NARETH_CAMPINAS_LABEL, "Braseiro do Horizonte"),
    NARETH_BRAZIER_POSTO: (NARETH_POSTO_LABEL, "Braseiro do Posto"),
    NARETH_BRAZIER_CANAIS: (NARETH_CANAIS, "Braseiro do Canal Alto"),
    NARETH_BRAZIER_CAMPOS: (NARETH_CAMPOS, "Braseiro da Linha Quebrada"),
    NARETH_BRAZIER_OBSERVATORIO: (NARETH_OBSERVATORIO, "Braseiro do Eixo"),
    VARZEAS_DIQUES_BRAZIER: (VARZEAS_DIQUES_LABEL, "Braseiro do Dique Alto"),
    VARZEAS_PORTO_BRAZIER: (VARZEAS_PORTO_LABEL, "Braseiro do Porto"),
    VARZEAS_BREJOS_BRAZIER: (VARZEAS_BREJOS_LABEL, "Braseiro dos Juncos Baixos"),
    VARZEAS_HORTOS_BRAZIER: (VARZEAS_HORTOS_LABEL, "Braseiro do Horto Seco"),
    VARZEAS_GALERIAS_BRAZIER: (VARZEAS_GALERIAS_LABEL, "Braseiro das Válvulas"),
    ALTOS_ESCARPA_BRAZIER: (ALTOS_ESCARPA_LABEL, "Braseiro da Escarpa"),
    ALTOS_ABRIGO_BRAZIER: (ALTOS_ABRIGO_LABEL, "Braseiro do Abrigo"),
    ALTOS_PONTES_BRAZIER: (ALTOS_PONTES_LABEL, "Braseiro da Ponte Alta"),
    ALTOS_PEDREIRA_BRAZIER: (ALTOS_PEDREIRAS_LABEL, "Braseiro da Pedreira Velha"),
    ALTOS_BASTILHA_BRAZIER: (ALTOS_BASTILHA_LABEL, "Braseiro da Bastilha Externa"),
    CONFINS_MARCO_DUPLO_BRAZIER: (CONFINS_MARCHA_LABEL, "Braseiro do Marco Duplo"),
    CONFINS_TESTEMUNHA_BRAZIER: (CONFINS_ULTIMO_REFUGIO_LABEL, "Braseiro da Testemunha"),
    CONFINS_ESTRADA_CONFERIDA_BRAZIER: (CONFINS_ESTRADAS_AUSENTES_LABEL, "Braseiro da Estrada Conferida"),
    CONFINS_LIMIAR_FIRME_BRAZIER: (CONFINS_FRATURAS_LIMIAR_LABEL, "Braseiro do Limiar Firme"),
    CONFINS_NO_RETORNO_BRAZIER: (CONFINS_NO_CENTRAL_LABEL, "Braseiro do Nó de Retorno"),
}
HUNT_CONTENT = "road_manual_hunt"
GROUP_HUNT_CONTENT = "road_group_hunt"
PVPVE_QUEUE_CONTENT = "road_pvpve_queue"
PVPVE_CONTENT = "road_pvpve"
EXPLORE_CONTENT = "road_exploration"
# Linhas do recibo que a tela de Vitória reconhece.
RECOVERED_XP_PREFIX = "🔁 XP Recuperado · "
LEVEL_UP_PREFIX = "⬆️ Nível · "
CHARNECA_DUNGEON_UNLOCK = "dungeon.tdo.cripta_ocaso"
CHARNECA_KNOWN_PATH_UNLOCK = "known_path.tdo.cripta_ocaso"
CHARNECA_MARKS_CODEX_ENTRY = "codex.mystery.marcas_na_fuligem"

VARIANT_LABELS = {
    "furious": "Furioso",
    "agile": "Ágil",
    "resistant": "Resistente",
    "hemorrhagic": "Hemorrágico",
    "venomous": "Venenoso",
}
ROAD_ACTIVITY_GRACE = timedelta(minutes=30)
RASTROS_CONTEXT_TEXT = {
    "dog_cinereo": "Pegadas de quatro patas cortam a fuligem em passadas rápidas. Marcas de garras indicam que a criatura percorre a Estrada com frequência.",
    "corvo_fuligem": "Pequenas marcas interrompem a cinza junto a riscos estreitos no chão. Algo pousa e parte repetidamente deste trecho da Estrada.",
    "peregrino_calcinado": "Passadas irregulares seguem por alguns metros antes de desaparecer entre pedra e fuligem. O mesmo padrão já foi associado aos Peregrinos da região.",
}
CHARNECA_VESTIGIOS_CONTEXT_TEXT = {
    "aranha_cinza": "Fios finos e pegajosos cruzam as pedras, e pequenas covas rasas se repetem sob as raízes secas. Algo de muitas patas faz a Charneca de teia e de toca.",
    "cervo_escoriado": "Cascos fundos rasgam a fuligem e galhos baixos estão partidos na altura de um grande corpo. Uma criatura pesada percorre a Charneca em silêncio, sempre pelas mesmas trilhas.",
    "peregrino_calcinado": "Passos arrastados seguem em linha torta e somem entre a pedra e a cinza. O padrão lembra o dos Peregrinos, que ainda andam pela Charneca sem destino.",
}
CHARNECA_VESTIGIOS_KNOWN_TEXT = (
    "Você já havia lido esses mesmos sinais antes. Reconhece cada marca, e elas não têm mais nada a lhe dizer."
)
# v1.15: achados de Conhecimento que só tinham texto. Agora registram no Códice o habitat de
# uma criatura que o personagem já conhece naquele Local (sem XP: a regra não define um valor).
HABITAT_KNOWLEDGE_RESULTS = frozenset(
    {
        "explore.tdo.estrada.sinais_margem",
        "explore.tdo.ruinas.marcas_patrulha",
        "explore.vde.garganta.pegadas_no_barranco",
        "explore.vde.garganta.cordas_arrastadas",
        "explore.vde.mata.rastros_nas_copas",
        "explore.vde.baixios.rastros_na_turfa",
        "explore.vde.claustro.passos_de_vigia",
        "explore.nareth.campinas.pegadas_alongadas",
        "explore.nareth.campinas.medidas_na_pedra",
        "explore.nareth.canais.marcas_de_vazao",
        "explore.nareth.campos.rastros_no_capim",
        "explore.nareth.observatorio.placas_calibracao",
        "explore.varzeas.diques.marcas_nivel",
        "explore.varzeas.diques.ferrugem_camadas",
        "explore.varzeas.brejos.bolhas_sob_turfa",
        "explore.varzeas.hortos.fibras_suporte",
        "explore.varzeas.galerias.reservatorio_vazio",
        "explore.altos.escarpa.fissuras_antigas",
        "explore.altos.escarpa.marcas_resgate",
        "explore.altos.pontes.marcas_cabos",
        "explore.altos.pedreiras.marcas_peso",
        "explore.altos.bastilha.selos_reemitidos",
    }
)
HABITAT_KNOWN_TEXT = (
    "Você já havia lido esses mesmos sinais antes. Reconhece cada marca, e elas não têm mais nada a lhe dizer."
)
# Nível de referência do XP mínimo dos Conhecimentos de habitat das Terras do Ocaso (o mesmo
# que cada Local já usa nos outros eventos: Estrada 10, Ruínas 9).
TDO_HABITAT_MINIMUM_XP_REFERENCE = {
    "explore.tdo.estrada.sinais_margem": 10,
    "explore.tdo.ruinas.marcas_patrulha": 9,
}
HABITAT_VAGUE_TEXT = (
    "As marcas estão apagadas demais para dizer que criatura as deixou. Você segue adiante sem uma resposta."
)
MATERIAL_LABELS = {
    "material.dungeon_key": "Chave da Masmorra",
    "material.confins.ferro_baliza": "Ferro de Baliza",
    "material.confins.couro_marcha": "Couro de Marcha",
    "material.confins.musgo_limiar": "Musgo de Limiar",
    "material.confins.po_referencia": "Pó de Referência",
    "material.special.confins.core.arquivo_retorno": "Folha do Retorno",
    "material.tdo.catalisador_elite_vi": "Catalisador de Elite VI",
    "material.tdo.fragmento_aprimoramento_vi": "Pó de Têmpera VI",
    "material.tdo.ferro_de_fuligem": "Ferro de Fuligem",
    "material.tdo.couro_escoriado": "Couro Escoriado",
    "material.tdo.erva_cinzenta": "Erva Cinzenta",
    "material.tdo.residuo_ocaso": "Resíduo do Ocaso",
    "material.vde.ferro_enredado": "Ferro Enredado",
    "material.vde.couro_musgoso": "Couro Musgoso",
    "material.vde.erva_de_turfa": "Erva de Turfa",
    "material.vde.resina_enredada": "Resina Enredada",
    "material.vde.catalisador_elite_ii": "Catalisador de Elite II",
    "material.vde.fragmento_aprimoramento_ii": "Pó de Têmpera II",
    "material.nareth.bronze_de_marco": "Bronze de Marco",
    "material.nareth.couro_de_horizonte": "Couro de Horizonte",
    "material.nareth.erva_de_vento": "Erva de Vento",
    "material.nareth.po_de_eixo": "Pó de Eixo",
    "material.nareth.catalisador_elite_iii": "Catalisador de Elite III",
    "material.nareth.fragmento_aprimoramento_iii": "Pó de Têmpera III",
    "material.nareth.nucleo_arconte_invertido": "Coroa Invertida",
    "material.nareth.nucleo_galerias_meridiano": "Agulha Cega",
    "material.nareth.nucleo_observatorio_afundado": "Lente Submersa",
    "material.varzeas.ferro_de_salmoura": "Ferro de Salmoura",
    "material.varzeas.couro_de_varzea": "Couro de Várzea",
    "material.varzeas.junco_ferruginoso": "Junco Ferruginoso",
    "material.varzeas.soro_antigo": "Soro Antigo",
    "material.varzeas.catalisador_elite_iv": "Catalisador de Elite IV",
    "material.varzeas.fragmento_aprimoramento_iv": "Pó de Têmpera IV",
    "material.varzeas.nucleo_enfermaria_afundada": "Febre Afogada",
    "material.varzeas.nucleo_cisterna_transferencia": "Gota Turva",
    "material.varzeas.nucleo_matriz_rubra": "Pulso Rubro",
    "material.altos.ferro_contrapeso": "Ferro de Contrapeso",
    "material.altos.couro_escarpa": "Couro de Escarpa",
    "material.altos.liquen_pedreira": "Líquen de Pedreira",
    "material.altos.cinza_basalto": "Cinza de Basalto",
}
VDE_EXPLORATION_RESOURCE_MATERIALS = {
    "explore.vde.garganta.ferro_enredado": "material.vde.ferro_enredado",
    "explore.vde.garganta.couro_musgoso": "material.vde.couro_musgoso",
    "explore.vde.garganta.erva_de_turfa": "material.vde.erva_de_turfa",
    "explore.vde.garganta.resina_enredada": "material.vde.resina_enredada",
    "explore.vde.mata.couro_musgoso": "material.vde.couro_musgoso",
    "explore.vde.mata.erva_de_turfa": "material.vde.erva_de_turfa",
    "explore.vde.mata.resina_enredada": "material.vde.resina_enredada",
    "explore.vde.mata.ferro_enredado": "material.vde.ferro_enredado",
    "explore.vde.baixios.erva_de_turfa": "material.vde.erva_de_turfa",
    "explore.vde.baixios.resina_enredada": "material.vde.resina_enredada",
    "explore.vde.baixios.couro_musgoso": "material.vde.couro_musgoso",
    "explore.vde.baixios.ferro_enredado": "material.vde.ferro_enredado",
    "explore.vde.claustro.ferro_enredado": "material.vde.ferro_enredado",
    "explore.vde.claustro.resina_enredada": "material.vde.resina_enredada",
    "explore.vde.claustro.erva_de_turfa": "material.vde.erva_de_turfa",
    "explore.vde.claustro.couro_musgoso": "material.vde.couro_musgoso",
}
VARZEAS_EXPLORATION_RESOURCE_MATERIALS = {
    "explore.varzeas.diques.ferro_salmoura": "material.varzeas.ferro_de_salmoura",
    "explore.varzeas.diques.couro_varzea": "material.varzeas.couro_de_varzea",
    "explore.varzeas.diques.junco_ferruginoso": "material.varzeas.junco_ferruginoso",
    "explore.varzeas.diques.soro_antigo": "material.varzeas.soro_antigo",
    "explore.varzeas.brejos.ferro_salmoura": "material.varzeas.ferro_de_salmoura",
    "explore.varzeas.brejos.couro_varzea": "material.varzeas.couro_de_varzea",
    "explore.varzeas.brejos.junco_ferruginoso": "material.varzeas.junco_ferruginoso",
    "explore.varzeas.brejos.soro_antigo": "material.varzeas.soro_antigo",
    "explore.varzeas.hortos.soro_antigo": "material.varzeas.soro_antigo",
    "explore.varzeas.hortos.junco_ferruginoso": "material.varzeas.junco_ferruginoso",
    "explore.varzeas.hortos.couro_varzea": "material.varzeas.couro_de_varzea",
    "explore.varzeas.hortos.ferro_salmoura": "material.varzeas.ferro_de_salmoura",
    "explore.varzeas.galerias.ferro_salmoura": "material.varzeas.ferro_de_salmoura",
    "explore.varzeas.galerias.soro_antigo": "material.varzeas.soro_antigo",
    "explore.varzeas.galerias.junco_ferruginoso": "material.varzeas.junco_ferruginoso",
    "explore.varzeas.galerias.couro_varzea": "material.varzeas.couro_de_varzea",
}
ALTOS_EXPLORATION_RESOURCE_MATERIALS = {
    "explore.altos.escarpa.ferro_contrapeso": "material.altos.ferro_contrapeso",
    "explore.altos.escarpa.couro_escarpa": "material.altos.couro_escarpa",
    "explore.altos.escarpa.liquen_pedreira": "material.altos.liquen_pedreira",
    "explore.altos.escarpa.cinza_basalto": "material.altos.cinza_basalto",
    "explore.altos.pontes.ferro_contrapeso": "material.altos.ferro_contrapeso",
    "explore.altos.pontes.couro_escarpa": "material.altos.couro_escarpa",
    "explore.altos.pontes.liquen_pedreira": "material.altos.liquen_pedreira",
    "explore.altos.pontes.cinza_basalto": "material.altos.cinza_basalto",
    "explore.altos.pedreiras.ferro_contrapeso": "material.altos.ferro_contrapeso",
    "explore.altos.pedreiras.cinza_basalto": "material.altos.cinza_basalto",
    "explore.altos.pedreiras.couro_escarpa": "material.altos.couro_escarpa",
    "explore.altos.pedreiras.liquen_pedreira": "material.altos.liquen_pedreira",
    "explore.altos.bastilha.ferro_contrapeso": "material.altos.ferro_contrapeso",
    "explore.altos.bastilha.cinza_basalto": "material.altos.cinza_basalto",
    "explore.altos.bastilha.liquen_pedreira": "material.altos.liquen_pedreira",
    "explore.altos.bastilha.couro_escarpa": "material.altos.couro_escarpa",
}
ALTOS_EXPLORATION_UNIQUE_XP = {
    "explore.altos.escarpa.mirante_escoras": _fixed_percent_xp(42, "0.08"),
    "explore.altos.escarpa.caderno_resgate_rasgado": _fixed_percent_xp(42, "0.025"),
    "explore.altos.pontes.braseiro_ponte_alta": _fixed_percent_xp(44, "0.08"),
    "explore.altos.pontes.plataforma_contrapeso": _fixed_percent_xp(44, "0.08"),
    "explore.altos.pontes.livro_prioridades": _fixed_percent_xp(44, "0.025"),
    "explore.altos.pedreiras.braseiro_pedreira_velha": _fixed_percent_xp(47, "0.08"),
    "explore.altos.pedreiras.entrada_contrapeso": _fixed_percent_xp(47, "0.08"),
    "explore.altos.pedreiras.mapa_extracao": _fixed_percent_xp(47, "0.025"),
    "explore.altos.bastilha.braseiro_externo": _fixed_percent_xp(49, "0.08"),
    "explore.altos.bastilha.entrada_profunda": _fixed_percent_xp(49, "0.08"),
    "explore.altos.bastilha.tabela_validade": _fixed_percent_xp(49, "0.025"),
}
CONFINS_EXPLORATION_UNIQUE_XP = {
    "explore.confins.marcha.duas_balizas": _fixed_percent_xp(52, "0.08"),
    "explore.confins.marcha.caderno_marcha": _fixed_percent_xp(52, "0.025"),
    "explore.confins.estradas.braseiro_conferida": _fixed_percent_xp(55, "0.08"),
    "explore.confins.estradas.arquivo_retorno": _fixed_percent_xp(55, "0.08"),
    "explore.confins.estradas.memoria_fundacao": _fixed_percent_xp(55, "0.025"),
    "explore.confins.fraturas.braseiro_limiar": _fixed_percent_xp(57, "0.08"),
    "explore.confins.fraturas.corte_referencia": _fixed_percent_xp(57, "0.08"),
    "explore.confins.fraturas.ficha_dupla": _fixed_percent_xp(57, "0.025"),
    "explore.confins.no.braseiro_retorno": _fixed_percent_xp(60, "0.08"),
    "explore.confins.no.camara_contradicoes": _fixed_percent_xp(60, "0.08"),
    "explore.confins.no.rede_incompleta": _fixed_percent_xp(60, "0.025"),
}
CONFINS_EXPLORATION_RESOURCE_POOL = (
    (CONFINS_FERRO_BALIZA, 25),
    (CONFINS_COURO_MARCHA, 25),
    (CONFINS_MUSGO_LIMIAR, 35),
    (CONFINS_PO_REFERENCIA, 15),
)
CONFINS_ESTRADAS_EXPLORATION_RESOURCE_POOL = (
    (CONFINS_FERRO_BALIZA, 25),
    (CONFINS_COURO_MARCHA, 25),
    (CONFINS_MUSGO_LIMIAR, 30),
    (CONFINS_PO_REFERENCIA, 20),
)
CONFINS_FRATURAS_EXPLORATION_RESOURCE_POOL = (
    (CONFINS_FERRO_BALIZA, 20),
    (CONFINS_COURO_MARCHA, 20),
    (CONFINS_MUSGO_LIMIAR, 25),
    (CONFINS_PO_REFERENCIA, 35),
)
CONFINS_NO_EXPLORATION_RESOURCE_POOL = (
    (CONFINS_FERRO_BALIZA, 40),
    (CONFINS_COURO_MARCHA, 10),
    (CONFINS_MUSGO_LIMIAR, 15),
    (CONFINS_PO_REFERENCIA, 35),
)
CONFINS_CARTOGRAPHER_UNIQUE_IDS = (
    "explore.confins.marcha.duas_balizas",
    "explore.confins.marcha.caderno_marcha",
    "explore.confins.estradas.braseiro_conferida",
    "explore.confins.estradas.arquivo_retorno",
    "explore.confins.estradas.memoria_fundacao",
    "explore.confins.fraturas.braseiro_limiar",
    "explore.confins.fraturas.corte_referencia",
    "explore.confins.fraturas.ficha_dupla",
    "explore.confins.no.braseiro_retorno",
    "explore.confins.no.camara_contradicoes",
    "explore.confins.no.rede_incompleta",
)
CONFINS_CARTOGRAPHER_ACHIEVEMENT = "achievement.confins.cartografo_ausencias"
ALTOS_CARTOGRAPHER_ACHIEVEMENT = "achievement.altos.cartografo_peso"
VARZEAS_EXPLORATION_UNIQUE_XP = {
    "explore.varzeas.diques.comporta_primeiro_dique": _fixed_percent_xp(32, "0.08"),
    "explore.varzeas.diques.agua_sobe_sem_chuva": _fixed_percent_xp(32, "0.025"),
    "explore.varzeas.brejos.braseiro_juncos_baixos": _fixed_percent_xp(34, "0.08"),
    "explore.varzeas.brejos.entrada_enfermaria_afundada": _fixed_percent_xp(34, "0.08"),
    "explore.varzeas.brejos.pulso_de_pressao": _fixed_percent_xp(34, "0.025"),
    "explore.varzeas.hortos.braseiro_horto_seco": _fixed_percent_xp(37, "0.08"),
    "explore.varzeas.hortos.estufa_restituicao": _fixed_percent_xp(37, "0.08"),
    "explore.varzeas.hortos.canteiro_dupla_funcao": _fixed_percent_xp(37, "0.025"),
    "explore.varzeas.galerias.braseiro_valvulas": _fixed_percent_xp(39, "0.08"),
    "explore.varzeas.galerias.entrada_cisterna_transferencia": _fixed_percent_xp(39, "0.08"),
    "explore.varzeas.galerias.linha_retorno": _fixed_percent_xp(39, "0.025"),
}
NARETH_EXPLORATION_RESOURCE_MATERIALS = {
    "explore.nareth.campinas.bronze_de_marco": "material.nareth.bronze_de_marco",
    "explore.nareth.campinas.couro_de_horizonte": "material.nareth.couro_de_horizonte",
    "explore.nareth.campinas.erva_de_vento": "material.nareth.erva_de_vento",
    "explore.nareth.campinas.po_de_eixo": "material.nareth.po_de_eixo",
    "explore.nareth.canais.bronze_de_marco": "material.nareth.bronze_de_marco",
    "explore.nareth.canais.erva_de_vento": "material.nareth.erva_de_vento",
    "explore.nareth.canais.po_de_eixo": "material.nareth.po_de_eixo",
    "explore.nareth.canais.couro_de_horizonte": "material.nareth.couro_de_horizonte",
    "explore.nareth.campos.couro_de_horizonte": "material.nareth.couro_de_horizonte",
    "explore.nareth.campos.erva_de_vento": "material.nareth.erva_de_vento",
    "explore.nareth.campos.po_de_eixo": "material.nareth.po_de_eixo",
    "explore.nareth.campos.bronze_de_marco": "material.nareth.bronze_de_marco",
    "explore.nareth.observatorio.bronze_de_marco": "material.nareth.bronze_de_marco",
    "explore.nareth.observatorio.po_de_eixo": "material.nareth.po_de_eixo",
    "explore.nareth.observatorio.erva_de_vento": "material.nareth.erva_de_vento",
    "explore.nareth.observatorio.couro_de_horizonte": "material.nareth.couro_de_horizonte",
}
VDE_EXPLORATION_UNIQUE_XP = {
    "explore.vde.garganta.marco_dos_lacos": _fixed_percent_xp(12, "0.08"),
    "explore.vde.garganta.sinos_sem_maos": _fixed_percent_xp(12, "0.025"),
    "explore.vde.mata.braseiro_das_copas": _fixed_percent_xp(14, "0.08"),
    "explore.vde.mata.entrada_fosso_raizes": _fixed_percent_xp(14, "0.08"),
    "explore.vde.mata.passarela_partida": _fixed_percent_xp(14, "0.025"),
    "explore.vde.baixios.braseiro_turfa_fria": _fixed_percent_xp(17, "0.08"),
    "explore.vde.baixios.galeria_afogada": _fixed_percent_xp(17, "0.08"),
    "explore.vde.baixios.marcas_sob_a_agua": _fixed_percent_xp(17, "0.025"),
    "explore.vde.claustro.braseiro_pedras_enlacadas": _fixed_percent_xp(19, "0.08"),
    "explore.vde.claustro.entrada_santuario_no_antigo": _fixed_percent_xp(19, "0.08"),
    "explore.vde.claustro.tracado_do_no": _fixed_percent_xp(19, "0.025"),
}
NARETH_EXPLORATION_UNIQUE_XP = {
    "explore.nareth.campinas.marco_primeiro_meridiano": _fixed_percent_xp(22, "0.08"),
    "explore.nareth.campinas.duas_medidas_mesma_estrada": _fixed_percent_xp(22, "0.025"),
    "explore.nareth.canais.braseiro_canal_alto": _fixed_percent_xp(24, "0.08"),
    "explore.nareth.canais.entrada_galerias_meridiano": _fixed_percent_xp(24, "0.08"),
    "explore.nareth.canais.comporta_sem_agua": _fixed_percent_xp(24, "0.025"),
    "explore.nareth.canais.pedra_raspada": 0,
    "explore.nareth.campos.braseiro_linha_quebrada": _fixed_percent_xp(27, "0.08"),
    "explore.nareth.campos.linha_que_nao_fecha": _fixed_percent_xp(27, "0.08"),
    "explore.nareth.campos.sombras_que_discordam": _fixed_percent_xp(27, "0.025"),
    "explore.nareth.observatorio.braseiro_do_eixo": _fixed_percent_xp(29, "0.08"),
    "explore.nareth.observatorio.entrada_observatorio_afundado": _fixed_percent_xp(29, "0.08"),
    "explore.nareth.observatorio.prumo_fora_do_centro": _fixed_percent_xp(29, "0.025"),
}


def _thousands(value) -> str:
    return f"{int(value):,}".replace(",", ".")


def _combat_outcome(attempt) -> str | None:
    """Como terminou uma luta do Desbravar que não foi vencida."""
    if attempt is None or attempt.category != "combat":
        return None
    if (attempt.progress or {}).get("fled"):
        return "fled"
    return "defeat" if attempt.status == "failed" else None


@dataclass(frozen=True)
class RoadView:
    kind: str
    character_id: UUID
    location: str
    activity_id: UUID | None = None
    encounter_id: UUID | None = None
    combat_id: UUID | None = None
    combat: object | None = None
    attempt_id: UUID | None = None
    result_id: str | None = None
    result_text: str | None = None
    # Categoria do Desbravar (combat, narrative...): a luta volta ao menu Desbravar.
    exploration_category: str | None = None
    # Luta de uma cena da história: a Vitória ganha o botão Continuar.
    story_fight: bool = False
    # Luta de cena de uma Missão Secundária: o Continuar segue a missão.
    side_fight: bool = False
    # Luta do Desbravar sem vitória: "defeat" ou "fled". None nos demais casos.
    combat_outcome: str | None = None
    state_version: int = 0
    vigor: int = 0
    max_vigor: int = 100
    name: str = ""
    hp: Decimal = Decimal(0)
    max_hp: Decimal = Decimal(0)
    reward_lines: tuple[str, ...] = ()
    familiar: bool = False
    hunt_enabled: bool = True
    explore_enabled: bool = True
    retry_available: bool = True
    explore_available: bool = True
    creature: str | None = None
    variant: str | None = None
    consumable_options: tuple[CombatConsumableOption, ...] = ()
    consumable_screen: str | None = None
    selected_consumable_id: str | None = None
    selected_target_id: str | None = None
    selection_parent: str = "items"
    consumable_notice: str | None = None
    consumable_quantities: tuple[tuple[str, int], ...] = ()
    consumable_page: int = 0
    ready_consumable_option: CombatConsumableOption | None = None
    route_available: bool = False
    route_destinations: tuple[str, ...] = ()
    brazier_id: str | None = None
    brazier_label: str | None = None
    brazier_destinations: tuple[tuple[str, str, str], ...] = ()
    recovery_brazier: str | None = None
    recovery_location: str | None = None
    combat_context: str = "road"
    combat_actor_key: str | None = None
    # Derrota: dano que o jogador causou na luta (Resumo do combate).
    damage_dealt: int = 0
    pvpve_queue_id: UUID | None = None
    # Busca do Desbravar: quantos blocos da barra já encheram.
    pvpve_step: int = 0
    # Lutadores que já escolheram nesta rodada.
    pvpve_ready: tuple[str, ...] = ()
    # Escolha de quem olha, ``(ação, alvo, ...)``, e o Telegram dos adversários.
    pvpve_choice: tuple[str | None, ...] = ()
    pvpve_rival_ids: tuple[int, ...] = ()
    rival_name: str | None = None
    # v1.0.18 (33.3): a tela da Câmara lê a P6 de quem vê (progresso individual).
    camara_p6_completed: bool = False
    # Identidade mostrada nas telas de Braseiro: emoji da Classe, [TAG] e nome.
    character_class: str = ""
    guild_tag: str | None = None
    # Derrota: XP que caiu e a Região onde se recupera (``application/fallen_xp.py``).
    fallen_xp: int = 0
    fallen_xp_place: str | None = None
    # Nível do personagem, para as dicas de começo de jogo (0: a tela não precisa).
    level: int = 0


def _exploration_local_id(profile) -> str:
    # Keep historical Road ExplorationAttempt.local_id rows query-compatible.
    return ROAD if profile.local_id == ROAD_LOCATION else profile.local_id


# Decisão do autor 2026-11-29 (Entrega 2b): metade das lutas do Desbravar abre a
# trilha para um encontro PvPvE na Região.
DESBRAVAR_ENCOUNTER_PERCENT = 50


# Decisão do autor 2026-11-29 (Entrega 3): 5% de cada Desbravar acha a Passagem
# para a Região seguinte. Os testes fixam 0% salvo override.
REGION_PASSAGE_PERCENT = PASSAGE_PERCENT

# Chegada preferida do teleporte do Mapa em cada Região (o abrigo/hub); sem o
# Braseiro dele, o primeiro Braseiro conhecido da Região.
MAP_REGION_HUBS = {
    "tdo": REFUGE,
    "vde": VDE_VIGILIA,
    "nareth": NARETH_POSTO_LABEL,
    "varzeas": VARZEAS_PORTO_LABEL,
    "altos": ALTOS_ABRIGO_LABEL,
    "confins": CONFINS_ULTIMO_REFUGIO_LABEL,
}


# Hub -> (Local cujas listas o Desbravar usa, nível mínimo). Decisão do autor 2026-12-03:
# sem nível mínimo nos hubs; qualquer nível pode desbravar em qualquer Região.
HUB_DESBRAVAR_DELEGATES = {
    REFUGE: (
        (ROAD_LOCATION, 0),
        (CHARNECA_LOCATION, 0),
        (BOSQUE_LOCATION, 0),
        (RUINS_LOCATION, 0),
    ),
    VDE_VIGILIA: (
        (VDE_GARGANTA_LOCATION, 0),
        (VDE_MATA_LOCATION, 0),
        (VDE_BAIXIOS_LOCATION, 0),
        (VDE_CLAUSTRO_LOCATION, 0),
    ),
    NARETH_POSTO_LABEL: (
        (NARETH_CAMPINAS_LOCATION, 0),
        (NARETH_CANAIS_LOCATION, 0),
        (NARETH_CAMPOS_LOCATION, 0),
        (NARETH_OBSERVATORIO_LOCATION, 0),
    ),
    VARZEAS_PORTO_LABEL: (
        (VARZEAS_DIQUES_LOCATION, 0),
        (VARZEAS_BREJOS_LOCATION, 0),
        (VARZEAS_HORTOS_LOCATION, 0),
        (VARZEAS_GALERIAS_LOCATION, 0),
    ),
    ALTOS_ABRIGO_LABEL: (
        (ALTOS_ESCARPA_LOCATION, 0),
        (ALTOS_PONTES_LOCATION, 0),
        (ALTOS_PEDREIRAS_LOCATION, 0),
        (ALTOS_BASTILHA_LOCATION, 0),
    ),
    CONFINS_ULTIMO_REFUGIO_LABEL: (
        (CONFINS_MARCHA_LOCATION, 0),
        (CONFINS_ESTRADAS_AUSENTES_LOCATION, 0),
        (CONFINS_FRATURAS_LIMIAR_LOCATION, 0),
        (CONFINS_NO_CENTRAL_LOCATION, 0),
    ),
}


# Evento do Local que descobre uma Masmorra -> desbloqueio gravado (v2.14).
DUNGEON_DISCOVERY_EVENTS = {
    "explore.tdo.charneca.cripta": "dungeon.tdo.cripta_ocaso",
    "explore.tdo.ruinas.galerias": "dungeon.tdo.galerias_vigia",
    "explore.nareth.canais.entrada_galerias_meridiano": "dungeon.nareth.galerias_meridiano",
    "explore.nareth.observatorio.entrada_observatorio_afundado": (
        "dungeon.nareth.observatorio_afundado"
    ),
}


# Nível de referência do XP de descoberta de cada Masmorra das Terras do Ocaso (mesmos valores
# dos eventos "Entrada da Cripta" e "Galerias do Vigia" da tabela do Local).
HUB_DUNGEON_XP_REFERENCE = {
    "dungeon.tdo.cripta_ocaso": 4,
    "dungeon.tdo.galerias_vigia": 9,
}


# v1.0.18 (33.7): Desbravar não tem recarga de 5 min nem limite de 6 por Local por 60 min.
# Decisão do autor 2026-12-24: vale nas seis Regiões, com o mesmo encontro PvPvE.
_DESBRAVAR_LOCAL_IDS = frozenset(
    ROAD if local_id == ROAD_LOCATION else local_id
    for delegates in HUB_DESBRAVAR_DELEGATES.values()
    for local_id, _level in delegates
)


def _desbravar_unrestricted(attempt_local_id: str) -> bool:
    return attempt_local_id in _DESBRAVAR_LOCAL_IDS


def _location_label(local_id: str | None) -> str:
    profile = hunt_profile_for_local_id(local_id)
    return profile.label


def _ttk_source(activity) -> str:
    """De onde veio a luta solo gravada na telemetria: Desbravar ou a antiga Caçada."""
    return SOURCE_EXPLORE if activity.content_id == EXPLORE_CONTENT else SOURCE_HUNT_MANUAL


def _grade_fragment_for_level(level: int) -> str:
    return _grade_material_for_level(level, "fragmento_aprimoramento")


def _grade_catalyst_for_level(level: int) -> str:
    return _grade_material_for_level(level, "catalisador_elite")


def _grade_material_for_level(level: int, material_kind: str) -> str:
    grade = equipment_grade(level)
    regional_grade = {
        1: ("tdo", "i"),
        2: ("vde", "ii"),
        3: ("nareth", "iii"),
        4: ("varzeas", "iv"),
        5: ("tdo", "v"),
        6: ("tdo", "vi"),
    }.get(grade)
    if regional_grade is not None:
        region, roman_grade = regional_grade
        return f"material.{region}.{material_kind}_{roman_grade}"
    raise ValueError(f"no global {material_kind} configured for level {level}")


def _profile_with_creature(location: str, current, creature_id: str):
    """O Local da Região onde o inimigo fixo de uma cena vive: o sorteado, ou outro do hub."""
    delegates = HUB_DESBRAVAR_DELEGATES.get(location, ())
    profiles = [current] + [
        HUNT_PROFILES[local_id] for local_id, _ in delegates if local_id in HUNT_PROFILES
    ]
    return next(
        (
            profile
            for profile in profiles
            if any(key == creature_id for key, _ in profile.creature_weights)
        ),
        None,
    )


class RoadService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        self.sessions, self.server_id = sessions, server_id
        self.bestiary = BestiaryRecorder()
        from asterion.application.group_hunts import GroupHuntService
        from asterion.application.pvpve import PvpveService

        self.group_hunts = GroupHuntService(sessions, server_id, self)
        self.pvpve = PvpveService(sessions, server_id, self)

    async def resume(self, actor: int) -> RoadView | None:
        # Resolve/expire a waiting PvPvE queue before taking the character lock
        # used to render the Road foreground. Queue refresh locks the whole
        # roster in deterministic order, so doing it first avoids lock inversion
        # during reconnect from a shared Hunt.
        async with self.sessions() as read_session:
            character_id = await read_session.scalar(
                select(Character.id).where(
                    Character.telegram_id == actor,
                    Character.server_id == self.server_id,
                )
            )
            queued_activity_id = None
            if character_id is not None:
                persisted_location = await read_session.scalar(
                    select(WorldState.location).where(WorldState.character_id == character_id)
                )
                if persisted_location in TRAVEL_LOCATIONS:
                    queued_activity_id = await read_session.scalar(
                        select(GameActivity.id).where(
                            GameActivity.character_id == character_id,
                            GameActivity.status == "active",
                            GameActivity.content_id == PVPVE_QUEUE_CONTENT,
                        )
                    )
        if queued_activity_id is not None:
            await self.pvpve.refresh_queue(actor, queued_activity_id)
        async with self.sessions.begin() as s:
            c, world = await self._locked_world(s, actor)
            if c is None or world is None:
                return None
            if world.location not in TRAVEL_LOCATIONS:
                return self._invalid_location_view(c, world)
            blocking = await self._road_blocking_view(s, c)
            if blocking is not None:
                return blocking
            active = await s.scalar(
                select(GameActivity).where(
                    GameActivity.character_id == c.id, GameActivity.status == "active"
                )
            )
            if active is not None:
                return None
            # Decisão do autor 2026-12-02: sem Locais navegáveis. Quem estava num Local
            # antigo volta ao hub da Região (menu principal); nada é apagado do banco.
            hub_location = MAP_REGION_HUBS[self._travel_region(world.location)]
            if world.location != hub_location:
                world.location = hub_location
            # Quem está no refúgio já descobriu o seu Braseiro. O prólogo só grava o da
            # Estrada, então sem isto o Descansar do Refúgio era recusado.
            await self._ensure_hub_brazier(s, c, hub_location)
            if world.location in {CHARNECA, BOSQUE, RUINS}:
                if not await self._tdo_local_open(s, c, world.location):
                    return None
            elif world.location == CAMARA:
                # A Câmara só é alcançada pelo hub (descoberta) ou pela P6; quem já
                # está nela vê a tela do Local (v1.0.18, 33.3).
                pass
            elif world.location in VDE_LOCATIONS:
                if not await self._p7_completed(s, c.id):
                    return None
                if world.location == VDE_MATA and not await self._p8_started_or_completed(s, c.id):
                    return None
                if world.location == VDE_BAIXIOS and not await self._p9_started_or_completed(s, c.id):
                    return None
                if world.location == VDE_CLAUSTRO and not await self._p10_started_or_completed(s, c.id):
                    return None
                if world.location == VDE_BERCO and not (
                    await self._has_location(s, c.id, VDE_BERCO_LOCATION)
                    and await s.scalar(
                        select(Unlock.id).where(
                            Unlock.character_id == c.id,
                            Unlock.unlock_id == VDE_CLAUSTRO_BERCO_ROUTE,
                        )
                    )
                    and True
                ):
                    return None
            elif world.location in NARETH_LOCATIONS:
                # A Passagem leva qualquer nível ao Posto (decisões do autor 2026-11-29 e
                # 2026-12-03): o refúgio nunca fica trancado para quem já está nele.
                if c.level >= 21:
                    await self._ensure(
                        s, Unlock, character_id=c.id, unlock_id=NARETH_REGION_UNLOCK
                    )
                if world.location == NARETH_CANAIS and not await self._nareth_mission_started_or_completed(s, c.id, "P14"):
                    return None
                if world.location == NARETH_CAMPOS and not await self._nareth_mission_started_or_completed(s, c.id, "P15"):
                    return None
                if world.location == NARETH_OBSERVATORIO and not await self._nareth_mission_started_or_completed(s, c.id, "P16"):
                    return None
                if world.location == NARETH_CAMARA_LABEL and not (
                    await self._nareth_mission_started_or_completed(s, c.id, "P17")
                    and await s.scalar(
                        select(Unlock.id).where(
                            Unlock.character_id == c.id,
                            Unlock.unlock_id == "region.nareth.camara_arconte.available",
                        )
                    )
                ):
                    return None
            return await self._view_for_world(s, c, world)

    async def travel(self, actor: int, destination: str) -> RoadView | None:
        """Compatibility entry point; route and brazier travel stay distinct."""
        if destination not in TRAVEL_LOCATIONS:
            return None
        async with self.sessions() as s:
            c = await self._character(s, actor)
            world = (
                await s.scalar(select(WorldState).where(WorldState.character_id == c.id))
                if c is not None
                else None
            )
            current = world.location if world is not None else None
        if current is None:
            return None
        if is_hub_step(current, destination) or any(
            {current, destination} == pair for pair in OVERLAND_ROUTE_PAIRS
        ):
            return await self.travel_route(actor, destination)
        brazier_id = BRAZIER_FOR_LOCATION.get(destination)
        if brazier_id is None:
            return None
        return await self.travel_brazier(actor, brazier_id)

    async def travel_route(self, actor: int, destination: str) -> RoadView | None:
        """Use the free, post-P2 Refuge/Charneca overland connection."""
        if destination not in HUB_DESTINATION_LABELS and not any(
            destination in pair for pair in OVERLAND_ROUTE_PAIRS
        ):
            return None
        return await self._travel(actor, destination, mode="route")

    async def travel_brazier(self, actor: int, brazier_id: str) -> RoadView | None:
        """Travel only between permanent Braziers already discovered by the character."""
        detail = BRAZIER_DETAILS.get(brazier_id)
        if detail is None:
            return None
        return await self._travel(actor, detail[0], mode="brazier", brazier_id=brazier_id)

    async def rest(
        self,
        actor: int,
        *,
        expected_brazier_id: str | None = None,
        acknowledge_defeat: bool = False,
    ) -> RoadView | None:
        """Restore only this character at their currently discovered world Brazier.

        ``acknowledge_defeat`` é o Descansar da tela de Derrota: confirma o resultado
        pendente na mesma transação, para que o personagem saia da tela de Derrota.
        """
        location: str | None = None
        async with self.sessions.begin() as s:
            c = await s.scalar(
                select(Character)
                .where(Character.telegram_id == actor, Character.server_id == self.server_id)
                .with_for_update()
            )
            if c is None or c.stage != "menu:ready":
                return None
            world = await s.scalar(
                select(WorldState).where(WorldState.character_id == c.id).with_for_update()
            )
            if world is None or world.location not in TRAVEL_LOCATIONS:
                return None
            # Decisão do autor 2026-12-02: sem Locais navegáveis, o personagem descansa
            # no Braseiro do hub da Região ou em qualquer Braseiro já descoberto nela.
            region_key = self._travel_region(world.location)
            hub_location = MAP_REGION_HUBS[region_key]
            brazier_id = expected_brazier_id or BRAZIER_FOR_LOCATION.get(hub_location)
            detail = BRAZIER_DETAILS.get(brazier_id) if brazier_id is not None else None
            if (
                brazier_id is None
                or detail is None
                or self._travel_region(detail[0]) != region_key
            ):
                return None

            # The unique active foreground row covers combat, exploration,
            # queues, and other activities. Keep the dungeon checks explicit:
            # a run remains a foreground even if a stale/missing UI activity row
            # is encountered during recovery.
            active_activity = await s.scalar(
                select(GameActivity.id).where(
                    GameActivity.character_id == c.id,
                    GameActivity.status == "active",
                ).with_for_update()
            )
            active_dungeon_member = await s.scalar(
                select(DungeonRunMember.character_id)
                .join(DungeonRun, DungeonRun.id == DungeonRunMember.run_id)
                .where(
                    DungeonRunMember.character_id == c.id,
                    DungeonRun.status == "active",
                    DungeonRunMember.status.in_(("active", "defeated")),
                )
                .with_for_update()
            )
            open_lobby = await s.scalar(
                select(DungeonLobbyMember.character_id)
                .join(DungeonLobby, DungeonLobby.id == DungeonLobbyMember.lobby_id)
                .where(
                    DungeonLobbyMember.character_id == c.id,
                    DungeonLobbyMember.status.in_(
                        ("joined", "queued", "matched", "confirmed")
                    ),
                    DungeonLobby.status.in_(("forming", "confirming")),
                )
                .with_for_update()
            )
            queued_match = await s.scalar(
                select(DungeonMatchQueue.character_id)
                .where(
                    DungeonMatchQueue.character_id == c.id,
                    DungeonMatchQueue.status.in_(("queued", "matched")),
                )
                .with_for_update()
            )
            if (
                active_activity is not None
                or active_dungeon_member is not None
                or open_lobby is not None
                or queued_match is not None
            ):
                return None

            known_brazier = await s.scalar(
                select(Brazier)
                .where(
                    Brazier.character_id == c.id,
                    Brazier.brazier_id == brazier_id,
                )
                .with_for_update()
            )
            if known_brazier is None:
                return None

            # Combat effects live in the encounter snapshot, not on Character.
            # Reaching this point guarantees there is no active encounter whose
            # state could be mutated or resumed after the rest.
            if c.hp < c.max_hp:
                await complete_first_step(s, c, REST)
            c.hp = c.max_hp
            c.wounded_explores = 0
            await refill_belts(s, (c.id,))
            location = hub_location
            if acknowledge_defeat:
                await self._acknowledge_failed_results(s, c)

        view = await self.resume(actor)
        if view is None or view.location != location:
            return None
        return view

    async def _permanent_brazier_rest_gate(self, s, character, world) -> bool:
        location = world.location
        region = self._travel_region(location)
        expected_region = {
            "tdo": REGION,
            "vde": VDE_REGION,
            "nareth": NARETH_REGION,
            "varzeas": VARZEAS_REGION,
            "altos": ALTOS_REGION,
            "confins": CONFINS_REGION,
        }.get(region)
        if expected_region is None or world.region != expected_region:
            return False

        regional_minimum = {
            "tdo": 1,
            "vde": 11,
            "nareth": 21,
            "varzeas": 31,
            "altos": 41,
            "confins": 51,
        }[region]
        if region != "tdo":
            local_band = LOCATION_LEVEL_BANDS.get(location)
            current_level_minimum = local_band[0] if local_band is not None else regional_minimum
            if character.level < max(regional_minimum, current_level_minimum):
                return False

        async def has_unlock(unlock_id: str) -> bool:
            return bool(
                await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == character.id,
                        Unlock.unlock_id == unlock_id,
                    )
                )
            )

        if region == "tdo":
            # FINAL v1.0.18: acesso normal = Local descoberto por Explorar,
            # sem P4 nem Nv.8+ (so a descoberta vale).
            if location in {CHARNECA, BOSQUE, RUINS}:
                location_id = location_id_for_label(location)
                if location_id is None or not await self._has_location(
                    s, character.id, location_id
                ):
                    return False
        elif region == "vde":
            if not await self._p7_completed(s, character.id):
                return False
            if location == VDE_VIGILIA and not await has_unlock(
                VDE_GARGANTA_VIGILIA_ROUTE
            ):
                return False
            if location == VDE_MATA and not await self._p8_started_or_completed(
                s, character.id
            ):
                return False
            if location == VDE_MATA and not await has_unlock(VDE_VIGILIA_MATA_ROUTE):
                return False
            if location == VDE_BAIXIOS and not await self._p9_started_or_completed(
                s, character.id
            ):
                return False
            if location == VDE_BAIXIOS and not await has_unlock(VDE_MATA_BAIXIOS_ROUTE):
                return False
            if location == VDE_CLAUSTRO and not await self._p10_started_or_completed(
                s, character.id
            ):
                return False
            if location == VDE_CLAUSTRO and not await has_unlock(
                VDE_BAIXIOS_CLAUSTRO_ROUTE
            ):
                return False
            if location == VDE_BERCO and not (
                await self._has_location(s, character.id, VDE_BERCO_LOCATION)
                and await has_unlock(VDE_CLAUSTRO_BERCO_ROUTE)
                and await self._nareth_mission_completed(s, character.id, "P11")
            ):
                return False
        elif region == "nareth":
            if not await self._p12_completed(s, character.id):
                return False
            if location == NARETH_POSTO_LABEL and not (
                await self._nareth_p13_started_or_completed(s, character.id)
                and await self._nareth_p13_route_open(s, character.id)
            ):
                return False
            for local, quest_id in (
                (NARETH_CANAIS, "P14"),
                (NARETH_CAMPOS, "P15"),
                (NARETH_OBSERVATORIO, "P16"),
            ):
                if location == local and not await self._nareth_mission_started_or_completed(
                    s, character.id, quest_id
                ):
                    return False
            for local, route_unlock in (
                (NARETH_CANAIS, NARETH_POSTO_CANAIS_ROUTE),
                (NARETH_CAMPOS, NARETH_CANAIS_CAMPOS_ROUTE),
                (NARETH_OBSERVATORIO, NARETH_CAMPOS_OBSERVATORIO_ROUTE),
            ):
                if location == local and not await has_unlock(route_unlock):
                    return False
            if location == NARETH_CAMARA_LABEL and not (
                await self._nareth_mission_started_or_completed(s, character.id, "P17")
                and await has_unlock("region.nareth.camara_arconte.available")
                and await has_unlock(NARETH_OBSERVATORIO_CAMARA_ROUTE)
            ):
                return False
        elif region == "varzeas":
            if not (
                await self._nareth_mission_completed(s, character.id, "P18")
                and await has_unlock(VARZEAS_REGION_ENTRY_UNLOCK)
            ):
                return False
            if location == VARZEAS_PORTO_LABEL and not (
                await self._nareth_mission_started_or_completed(s, character.id, "P19")
                and await has_unlock(VARZEAS_DIQUES_PORTO_ROUTE)
            ):
                return False
            if location == VARZEAS_BREJOS_LABEL and not (
                character.level >= 33
                and await self._nareth_mission_started_or_completed(s, character.id, "P20")
                and await has_unlock(VARZEAS_PORTO_BREJOS_ROUTE)
            ):
                return False
            if location == VARZEAS_HORTOS_LABEL and not (
                character.level >= 35
                and await self._nareth_mission_completed(s, character.id, "P20")
                and await self._nareth_mission_started_or_completed(s, character.id, "P21")
                and await has_unlock(VARZEAS_BREJOS_HORTOS_ROUTE)
            ):
                return False
            if location == VARZEAS_GALERIAS_LABEL and not (
                character.level >= 37
                and await self._nareth_mission_started_or_completed(s, character.id, "P22")
                and await has_unlock(VARZEAS_HORTOS_GALERIAS_ROUTE)
            ):
                return False
        elif region == "altos":
            if not (
                await self._nareth_mission_completed(s, character.id, "P24")
                and await has_unlock(ALTOS_ESCARPA_ACCESS_UNLOCK)
            ):
                return False
            if location == ALTOS_ABRIGO_LABEL and not await has_unlock(
                ALTOS_ABRIGO_ACCESS_UNLOCK
            ):
                return False
            for local, level, preceding_quest, access_unlock in (
                (ALTOS_PONTES_LABEL, 43, "P25", ALTOS_PONTES_ACCESS_UNLOCK),
                (ALTOS_PEDREIRAS_LABEL, 45, "P26", ALTOS_PEDREIRAS_ACCESS_UNLOCK),
                (ALTOS_BASTILHA_LABEL, 47, "P27", ALTOS_BASTILHA_ACCESS_UNLOCK),
            ):
                if location == local and not (
                    character.level >= level
                    and await self._nareth_mission_completed(
                        s, character.id, preceding_quest
                    )
                    and await has_unlock(access_unlock)
                ):
                    return False
            if location == ALTOS_CORACAO_LABEL and not (
                await self._nareth_mission_completed(s, character.id, "P29")
                and await has_unlock(ALTOS_CORACAO_ACCESS_UNLOCK)
            ):
                return False
        elif region == "confins":
            if not (
                await self._nareth_mission_completed(s, character.id, "P30")
                and await has_unlock(CONFINS_REGION_UNLOCK)
            ):
                return False
            if location == CONFINS_ULTIMO_REFUGIO_LABEL and not (
                await self._nareth_mission_started_or_completed(s, character.id, "P31")
                and await has_unlock(CONFINS_ULTIMO_REFUGIO_ACCESS_UNLOCK)
            ):
                return False
            if location == CONFINS_ESTRADAS_AUSENTES_LABEL and not (
                character.level >= 53
                and await self._nareth_mission_completed(s, character.id, "P31")
                and await self._nareth_mission_started_or_completed(s, character.id, "P32")
                and await has_unlock(CONFINS_ESTRADAS_ACCESS_UNLOCK)
            ):
                return False
            if location == CONFINS_FRATURAS_LIMIAR_LABEL and not (
                character.level >= 55
                and await self._nareth_mission_completed(s, character.id, "P32")
                and await self._nareth_mission_started_or_completed(s, character.id, "P33")
                and await has_unlock(CONFINS_FRATURAS_ACCESS_UNLOCK)
            ):
                return False
            if location == CONFINS_NO_CENTRAL_LABEL and not (
                character.level >= 57
                and await self._nareth_mission_completed(s, character.id, "P33")
                and await self._nareth_mission_started_or_completed(s, character.id, "P34")
                and await has_unlock(CONFINS_NO_CENTRAL_ACCESS_UNLOCK)
            ):
                return False
        return True

    async def _travel(
        self,
        actor: int,
        destination: str,
        *,
        mode: str,
        brazier_id: str | None = None,
    ) -> RoadView | None:
        async with self.sessions.begin() as s:
            c, world = await self._locked_world(s, actor)
            if (
                c is None
                or world is None
                or destination not in TRAVEL_LOCATIONS
                or world.location not in TRAVEL_LOCATIONS
                or destination == world.location
            ):
                return None
            if mode == "brazier" and (
                self._travel_region(world.location) != self._travel_region(destination)
                # v1.0.18 (33.4): a Travessia dos Braseiros fica oculta nas Terras do Ocaso.
                or self._travel_region(world.location) == "tdo"
            ):
                return None
            active_p2 = None
            if active_p2 is not None:
                return None
            active_p3 = None
            if active_p3 is not None:
                return None
            active_p4 = None
            opened_routes = set(
                (await s.scalars(select(Unlock.unlock_id).where(Unlock.character_id == c.id))).all()
            )
            if active_p4 is not None and mode in {"brazier", "map"}:
                return None
            hub_route = mode == "route" and is_hub_step(world.location, destination)
            if hub_route:
                # v1.0.18 (33.1): hub do Refúgio; descoberta é o único requisito de acesso.
                if not await self._tdo_hub_gate(s, c, world.location, destination):
                    return None
                grant_route_unlock_on_arrival = False
            elif mode == "route":
                grant_route_unlock_on_arrival = False
                pair = next(
                    (
                        candidate
                        for candidate in OVERLAND_ROUTE_PAIRS
                        if {world.location, destination} == candidate
                    ),
                    None,
                )
                if pair is None:
                    return None
                if pair == VDE_GARGANTA_VIGILIA_ROUTE_ENDPOINTS:
                    gate_ok = await self._p7_completed(s, c.id)
                    route_unlock = VDE_GARGANTA_VIGILIA_ROUTE
                elif pair == VDE_VIGILIA_MATA_ROUTE_ENDPOINTS:
                    gate_ok = (
                        (c.level >= 13 or VDE_VIGILIA_MATA_ROUTE in opened_routes)
                        and await self._p7_completed(s, c.id)
                        and await self._p8_started_or_completed(s, c.id)
                    )
                    route_unlock = VDE_VIGILIA_MATA_ROUTE
                elif pair == VDE_MATA_BAIXIOS_ROUTE_ENDPOINTS:
                    gate_ok = await self._p9_started_or_completed(s, c.id)
                    route_unlock = VDE_MATA_BAIXIOS_ROUTE
                elif pair == VDE_BAIXIOS_CLAUSTRO_ROUTE_ENDPOINTS:
                    gate_ok = await self._p10_started_or_completed(s, c.id)
                    route_unlock = VDE_BAIXIOS_CLAUSTRO_ROUTE
                elif pair == VDE_CLAUSTRO_BERCO_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        await self._has_location(s, c.id, VDE_BERCO_LOCATION)
                        and True
                    )
                    route_unlock = VDE_CLAUSTRO_BERCO_ROUTE
                elif pair == NARETH_REGION_ROUTE_ENDPOINTS:
                    gate_ok = c.level >= 21 and await self._p12_completed(s, c.id)
                    route_unlock = NARETH_REGION_UNLOCK
                    if gate_ok:
                        await self._ensure(s, Unlock, character_id=c.id, unlock_id=route_unlock)
                elif pair == NARETH_CAMPINAS_POSTO_ROUTE_ENDPOINTS:
                    gate_ok = await self._nareth_p13_route_open(s, c.id)
                    route_unlock = NARETH_CAMPINAS_POSTO_ROUTE
                elif pair == NARETH_POSTO_CANAIS_ROUTE_ENDPOINTS:
                    gate_ok = await self._nareth_mission_started_or_completed(s, c.id, "P14")
                    route_unlock = NARETH_POSTO_CANAIS_ROUTE
                elif pair == NARETH_CANAIS_CAMPOS_ROUTE_ENDPOINTS:
                    gate_ok = await self._nareth_mission_started_or_completed(s, c.id, "P15")
                    route_unlock = NARETH_CANAIS_CAMPOS_ROUTE
                elif pair == NARETH_CAMPOS_OBSERVATORIO_ROUTE_ENDPOINTS:
                    gate_ok = await self._nareth_mission_started_or_completed(s, c.id, "P16")
                    route_unlock = NARETH_CAMPOS_OBSERVATORIO_ROUTE
                elif pair == NARETH_OBSERVATORIO_CAMARA_ROUTE_ENDPOINTS:
                    gate_ok = await self._nareth_mission_started_or_completed(s, c.id, "P17")
                    route_unlock = NARETH_OBSERVATORIO_CAMARA_ROUTE
                elif pair == NARETH_VARZEAS_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        c.level >= 31
                        and await self._nareth_mission_completed(s, c.id, "P18")
                        and await s.scalar(
                            select(Unlock.id).where(
                                Unlock.character_id == c.id,
                                Unlock.unlock_id == VARZEAS_REGION_ENTRY_UNLOCK,
                            )
                        )
                    )
                    route_unlock = VARZEAS_REGION_ENTRY_UNLOCK
                elif pair == VARZEAS_DIQUES_PORTO_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        await self._nareth_mission_started_or_completed(s, c.id, "P19")
                    )
                    route_unlock = VARZEAS_DIQUES_PORTO_ROUTE
                elif pair == VARZEAS_PORTO_BREJOS_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        (c.level >= 33 or VARZEAS_PORTO_BREJOS_ROUTE in opened_routes)
                        and await self._nareth_mission_started_or_completed(s, c.id, "P20")
                    )
                    route_unlock = VARZEAS_PORTO_BREJOS_ROUTE
                elif pair == VARZEAS_BREJOS_HORTOS_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        (c.level >= 35 or VARZEAS_BREJOS_HORTOS_ROUTE in opened_routes)
                        and await self._nareth_mission_completed(s, c.id, "P20")
                        and await self._nareth_mission_started_or_completed(s, c.id, "P21")
                    )
                    route_unlock = VARZEAS_BREJOS_HORTOS_ROUTE
                elif pair == VARZEAS_HORTOS_GALERIAS_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        (c.level >= 37 or VARZEAS_HORTOS_GALERIAS_ROUTE in opened_routes)
                        and await self._nareth_mission_started_or_completed(s, c.id, "P22")
                    )
                    route_unlock = VARZEAS_HORTOS_GALERIAS_ROUTE
                elif pair == VARZEAS_GALERIAS_CAMARA_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        (c.level >= 39 or VARZEAS_GALERIAS_CAMARA_ROUTE in opened_routes)
                        and await s.scalar(
                            select(Unlock.id).where(
                                Unlock.character_id == c.id,
                                Unlock.unlock_id == VARZEAS_CAMARA_ACCESS_UNLOCK,
                            )
                        )
                    )
                    route_unlock = VARZEAS_GALERIAS_CAMARA_ROUTE
                elif pair == VARZEAS_CAMARA_ALTOS_ROUTE_ENDPOINTS:
                    if destination == ALTOS_ESCARPA_LABEL:
                        gate_ok = bool(
                            c.level >= 41
                            and await self._nareth_mission_completed(s, c.id, "P24")
                        )
                        route_unlock = ALTOS_ESCARPA_ACCESS_UNLOCK
                        grant_route_unlock_on_arrival = gate_ok
                    else:
                        gate_ok = bool(
                            await s.scalar(
                                select(Unlock.id).where(
                                    Unlock.character_id == c.id,
                                    Unlock.unlock_id == ALTOS_ESCARPA_ACCESS_UNLOCK,
                                )
                            )
                        )
                        route_unlock = VARZEAS_REGION_ENTRY_UNLOCK
                elif pair == ALTOS_ESCARPA_ABRIGO_ROUTE_ENDPOINTS:
                    if destination == ALTOS_ABRIGO_LABEL:
                        active_p25_step = None
                        gate_ok = bool(
                            active_p25_step
                            or await s.scalar(
                                select(Unlock.id).where(
                                    Unlock.character_id == c.id,
                                    Unlock.unlock_id == ALTOS_ABRIGO_ACCESS_UNLOCK,
                                )
                            )
                        )
                        route_unlock = ALTOS_ABRIGO_ACCESS_UNLOCK
                        grant_route_unlock_on_arrival = bool(active_p25_step)
                    else:
                        gate_ok = bool(
                            await s.scalar(
                                select(Unlock.id).where(
                                    Unlock.character_id == c.id,
                                    Unlock.unlock_id == ALTOS_ESCARPA_ACCESS_UNLOCK,
                                )
                            )
                        )
                        route_unlock = ALTOS_ESCARPA_ACCESS_UNLOCK
                elif pair == ALTOS_ABRIGO_PONTES_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        (c.level >= 43 or ALTOS_PONTES_ACCESS_UNLOCK in opened_routes)
                        and await self._nareth_mission_completed(s, c.id, "P25")
                        and await s.scalar(
                            select(Unlock.id).where(
                                Unlock.character_id == c.id,
                                Unlock.unlock_id == ALTOS_PONTES_ACCESS_UNLOCK,
                            )
                        )
                    )
                    route_unlock = ALTOS_PONTES_ACCESS_UNLOCK
                elif pair == ALTOS_PONTES_PEDREIRAS_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        (c.level >= 45 or ALTOS_PEDREIRAS_ACCESS_UNLOCK in opened_routes)
                        and await self._nareth_mission_completed(s, c.id, "P26")
                        and await s.scalar(
                            select(Unlock.id).where(
                                Unlock.character_id == c.id,
                                Unlock.unlock_id == ALTOS_PEDREIRAS_ACCESS_UNLOCK,
                            )
                        )
                    )
                    route_unlock = ALTOS_PEDREIRAS_ACCESS_UNLOCK
                elif pair == ALTOS_PEDREIRAS_BASTILHA_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        (c.level >= 47 or ALTOS_BASTILHA_ACCESS_UNLOCK in opened_routes)
                        and await self._nareth_mission_completed(s, c.id, "P27")
                        and await s.scalar(
                            select(Unlock.id).where(
                                Unlock.character_id == c.id,
                                Unlock.unlock_id == ALTOS_BASTILHA_ACCESS_UNLOCK,
                            )
                        )
                    )
                    route_unlock = ALTOS_BASTILHA_ACCESS_UNLOCK
                elif pair == ALTOS_BASTILHA_CORACAO_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        await self._nareth_mission_completed(s, c.id, "P29")
                        and await s.scalar(
                            select(Unlock.id).where(
                                Unlock.character_id == c.id,
                                Unlock.unlock_id == ALTOS_CORACAO_ACCESS_UNLOCK,
                            )
                        )
                    )
                    route_unlock = ALTOS_CORACAO_ACCESS_UNLOCK
                elif pair == ALTOS_CONFINS_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        c.level >= 51
                        and await self._nareth_mission_completed(s, c.id, "P30")
                    )
                    route_unlock = CONFINS_REGION_UNLOCK
                    if gate_ok:
                        await self._ensure(
                            s, Unlock, character_id=c.id, unlock_id=route_unlock
                        )
                elif pair == CONFINS_MARCHA_REFUGIO_ROUTE_ENDPOINTS:
                    if destination == CONFINS_ULTIMO_REFUGIO_LABEL:
                        p31 = None
                        already_open = await self._has_location(
                            s, c.id, CONFINS_ULTIMO_REFUGIO_LOCATION
                        )
                        gate_ok = bool(
                            world.region == CONFINS_REGION
                            and (c.level >= 51 or CONFINS_ULTIMO_REFUGIO_ACCESS_UNLOCK in opened_routes)
                            and (p31 is not None or already_open)
                        )
                        route_unlock = CONFINS_ULTIMO_REFUGIO_ACCESS_UNLOCK
                        grant_route_unlock_on_arrival = bool(p31 is not None)
                    else:
                        gate_ok = bool(
                            world.region == CONFINS_REGION
                            and (c.level >= 51 or CONFINS_MARCHA_ACCESS_UNLOCK in opened_routes)
                            and await self._has_location(
                                s, c.id, CONFINS_ULTIMO_REFUGIO_LOCATION
                            )
                        )
                        route_unlock = CONFINS_MARCHA_ACCESS_UNLOCK
                elif pair == CONFINS_REFUGIO_ESTRADAS_ROUTE_ENDPOINTS:
                    p32 = True
                    if destination == CONFINS_ESTRADAS_AUSENTES_LABEL:
                        gate_ok = bool(
                            world.region == CONFINS_REGION
                            and (c.level >= 53 or CONFINS_ESTRADAS_ACCESS_UNLOCK in opened_routes)
                            and await self._nareth_mission_completed(s, c.id, "P31")
                            and p32 is not None
                            and await s.scalar(
                                select(Unlock.id).where(
                                    Unlock.character_id == c.id,
                                    Unlock.unlock_id == CONFINS_ESTRADAS_ACCESS_UNLOCK,
                                )
                            )
                        )
                    else:
                        gate_ok = bool(
                            world.region == CONFINS_REGION
                            and await self._has_location(
                                s, c.id, CONFINS_ESTRADAS_AUSENTES_LOCATION
                            )
                            and p32 is not None
                        )
                    route_unlock = CONFINS_ESTRADAS_ACCESS_UNLOCK
                elif pair == CONFINS_ESTRADAS_FRATURAS_ROUTE_ENDPOINTS:
                    p33 = True
                    if destination == CONFINS_FRATURAS_LIMIAR_LABEL:
                        gate_ok = bool(
                            world.region == CONFINS_REGION
                            and (c.level >= 55 or CONFINS_FRATURAS_ACCESS_UNLOCK in opened_routes)
                            and await self._nareth_mission_completed(s, c.id, "P32")
                            and p33 is not None
                            and await s.scalar(
                                select(Unlock.id).where(
                                    Unlock.character_id == c.id,
                                    Unlock.unlock_id == CONFINS_FRATURAS_ACCESS_UNLOCK,
                                )
                            )
                        )
                    else:
                        gate_ok = bool(
                            world.region == CONFINS_REGION
                            and await self._has_location(
                                s, c.id, CONFINS_FRATURAS_LIMIAR_LOCATION
                            )
                            and p33 is not None
                            and await s.scalar(
                                select(Unlock.id).where(
                                    Unlock.character_id == c.id,
                                    Unlock.unlock_id == CONFINS_FRATURAS_ACCESS_UNLOCK,
                                )
                            )
                        )
                    route_unlock = CONFINS_FRATURAS_ACCESS_UNLOCK
                elif pair == CONFINS_FRATURAS_NO_ROUTE_ENDPOINTS:
                    p34 = True
                    gate_ok = bool(
                        world.region == CONFINS_REGION
                        and (c.level >= 57 or CONFINS_NO_CENTRAL_ACCESS_UNLOCK in opened_routes)
                        and await self._nareth_mission_completed(s, c.id, "P33")
                        and p34 is not None
                        and await s.scalar(
                            select(Unlock.id).where(
                                Unlock.character_id == c.id,
                                Unlock.unlock_id == CONFINS_NO_CENTRAL_ACCESS_UNLOCK,
                            )
                        )
                    )
                    route_unlock = CONFINS_NO_CENTRAL_ACCESS_UNLOCK
                elif pair == CONFINS_NO_CAMARA_ROUTE_ENDPOINTS:
                    gate_ok = bool(
                        world.region == CONFINS_REGION
                        and await s.scalar(
                            select(Unlock.id).where(
                                Unlock.character_id == c.id,
                                Unlock.unlock_id == CONFINS_CAMARA_REGENCIA_ACCESS_UNLOCK,
                            )
                        )
                    )
                    route_unlock = CONFINS_CAMARA_REGENCIA_ACCESS_UNLOCK
                else:
                    return None
                if not gate_ok or (
                    not grant_route_unlock_on_arrival
                    and not await s.scalar(
                        select(Unlock).where(
                            Unlock.character_id == c.id,
                            Unlock.unlock_id == route_unlock,
                        )
                    )
                ):
                    return None
            elif mode == "brazier":
                if brazier_id not in BRAZIER_DETAILS:
                    return None
                source_brazier = BRAZIER_FOR_LOCATION.get(world.location)
                if source_brazier is None or source_brazier == brazier_id:
                    return None
                # FINAL v1.0.18: Braseiro de Local TdO exige o Local descoberto
                # (Explorar), sem P2/P3/P4, rota ou Nv.8+.
                for tdo_local in (world.location, destination):
                    if tdo_local in {CHARNECA, BOSQUE, RUINS}:
                        tdo_local_id = location_id_for_label(tdo_local)
                        if tdo_local_id is None or not await self._has_location(
                            s, c.id, tdo_local_id
                        ):
                            return None
                if world.location in {VDE_GARGANTA, VDE_VIGILIA} or destination in {
                    VDE_GARGANTA, VDE_VIGILIA,
                }:
                    if not await self._p7_completed(s, c.id):
                        return None
                if world.location == VDE_MATA or destination == VDE_MATA:
                    if not await self._p8_started_or_completed(s, c.id):
                        return None
                if world.location == VDE_BAIXIOS or destination == VDE_BAIXIOS:
                    if not await self._p9_started_or_completed(s, c.id):
                        return None
                if world.location == VDE_CLAUSTRO or destination == VDE_CLAUSTRO:
                    if not await self._p10_started_or_completed(s, c.id):
                        return None
                source_known = await s.scalar(
                    select(Brazier).where(
                        Brazier.character_id == c.id,
                        Brazier.brazier_id == source_brazier,
                    )
                )
                target_known = await s.scalar(
                    select(Brazier).where(
                        Brazier.character_id == c.id,
                        Brazier.brazier_id == brazier_id,
                    )
                )
                if source_known is None or target_known is None:
                    return None
            elif mode == "map":
                # Decisão do autor 2026-11-29: o Mapa teleporta para qualquer Região
                # liberada (história ou Passagem), inclusive saindo das Terras do Ocaso.
                if (
                    brazier_id not in BRAZIER_DETAILS
                    or BRAZIER_DETAILS[brazier_id][0] != destination
                    or brazier_id
                    not in await self._map_region_braziers(
                        s, c, world, self._travel_region(destination)
                    )
                ):
                    return None
            else:
                return None
            active = await s.scalar(
                select(GameActivity).where(
                    GameActivity.character_id == c.id, GameActivity.status == "active"
                )
            )
            if active is not None:
                if active.content_id not in {
                    HUNT_CONTENT,
                    GROUP_HUNT_CONTENT,
                    PVPVE_QUEUE_CONTENT,
                    PVPVE_CONTENT,
                    EXPLORE_CONTENT,
                }:
                    return None
                if active.content_id == GROUP_HUNT_CONTENT:
                    return await self._road_blocking_view(s, c)
                if active.content_id in {PVPVE_QUEUE_CONTENT, PVPVE_CONTENT}:
                    return await self._road_blocking_view(s, c)
                if self._expired(active):
                    return await self._expire_activity(s, c, active)
                return await self._road_blocking_view(s, c)
            blocking = await self._road_blocking_view(s, c)
            if blocking is not None:
                return blocking
            world.location = destination
            world.region = (
                CONFINS_REGION
                if destination in CONFINS_LOCATIONS or destination == CONFINS_CAMARA_REGENCIA_LABEL
                else ALTOS_REGION
                if destination in ALTOS_LOCATIONS
                else
                VARZEAS_REGION
                if destination in VARZEAS_LOCATIONS
                else
                NARETH_REGION
                if destination in NARETH_LOCATIONS
                else VDE_REGION
                if destination in VDE_LOCATIONS
                else REGION
            )
            if destination == CONFINS_NO_CENTRAL_LABEL:
                await self._ensure(
                    s,
                    LocationDiscovery,
                    character_id=c.id,
                    location_id=CONFINS_NO_CENTRAL_LOCATION,
                )
            elif destination == CONFINS_CAMARA_REGENCIA_LABEL:
                await self._ensure(
                    s,
                    LocationDiscovery,
                    character_id=c.id,
                    location_id=CONFINS_CAMARA_REGENCIA_LOCATION,
                )
            if mode == "route" and grant_route_unlock_on_arrival:
                await self._ensure(
                    s,
                    Unlock,
                    character_id=c.id,
                    unlock_id=route_unlock,
                )
            if destination == VDE_BAIXIOS:
                await self._ensure(
                    s,
                    LocationDiscovery,
                    character_id=c.id,
                    location_id=VDE_BAIXIOS_LOCATION,
                )
            elif destination == NARETH_CAMPINAS_LABEL:
                await self._ensure(
                    s, LocationDiscovery, character_id=c.id, location_id=NARETH_CAMPINAS_LOCATION
                )
            elif destination == NARETH_POSTO_LABEL:
                await self._ensure(
                    s, LocationDiscovery, character_id=c.id, location_id=NARETH_POSTO_LOCATION
                )
            elif destination == NARETH_CANAIS:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=NARETH_CANAIS_LOCATION)
            elif destination == NARETH_CAMPOS:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=NARETH_CAMPOS_LOCATION)
            elif destination == NARETH_OBSERVATORIO:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=NARETH_OBSERVATORIO_LOCATION)
            elif destination == NARETH_CAMARA_LABEL:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=NARETH_CAMARA_LOCATION)
            elif destination == VARZEAS_DIQUES_LABEL:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=VARZEAS_DIQUES_LOCATION)
            elif destination == VARZEAS_PORTO_LABEL:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=VARZEAS_PORTO_LOCATION)
            elif destination == VARZEAS_BREJOS_LABEL:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=VARZEAS_BREJOS_LOCATION)
            elif destination == VARZEAS_HORTOS_LABEL:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=VARZEAS_HORTOS_LOCATION)
            elif destination == VARZEAS_GALERIAS_LABEL:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=VARZEAS_GALERIAS_LOCATION)
            elif destination == VARZEAS_CAMARA_LABEL:
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=VARZEAS_CAMARA_LOCATION)
            elif destination == ALTOS_CORACAO_LABEL:
                await self._ensure(
                    s,
                    LocationDiscovery,
                    character_id=c.id,
                    location_id=ALTOS_CORACAO_LOCATION,
                )
            return await self._view_for_world(s, c, world)

    async def _materialize_manual_hunt(
        self,
        s,
        c,
        world,
        profile,
        *,
        activity: GameActivity | None = None,
        collision_id: UUID | None = None,
        domain_eligible: bool = False,
        reference_level: int | None = None,
        seed: str | None = None,
    ) -> RoadView:
        seed = seed or uuid4().hex
        creature = select_creature(seed, reference_level or c.level, profile=profile)
        level = hunt_enemy_level(
            profile, creature, reference_level or c.level, seed=seed
        )
        variant = select_variant(seed, creature, profile=profile)
        rarity = select_rarity(seed)
        combat_id = uuid4()
        equipment_configuration = await load_equipment_configuration(s, c)
        active_art_configuration = await load_active_art_configuration(s, c)
        reconcile_character_hp(c, equipment_configuration)
        combat = create_road_combat(
            combat_id,
            await combat_display_name(s, c),
            c.character_class,
            c.race,
            c.hp,
            creature,
            level,
            variant,
            player_level=c.level,
            equipment_configuration=equipment_configuration,
            location_label=profile.label,
            active_art_ids=active_art_configuration.art_ids,
            rarity=rarity,
        )
        combat.configuration_snapshot = (combat.configuration_snapshot or {}) | (
            active_art_configuration.to_data()
        )
        if activity is None:
            activity, _encounter, record = await CombatRepository(s).create(
                c, HUNT_CONTENT, combat
            )
        else:
            activity.content_id = HUNT_CONTENT
            activity.status = "active"
            activity.state_version = combat.version
            activity.ruleset_version = RULESET
            activity.last_valid_action_at = datetime.now(UTC)
            from asterion.infrastructure.db.models import CombatRecord, Encounter

            encounter = Encounter(id=uuid4(), game_activity_id=activity.id)
            s.add(encounter)
            await s.flush()
            record = CombatRecord(id=combat.id, encounter_id=encounter.id, snapshot=encode(combat))
            s.add(record)
            await s.flush()
        s.add(
            HuntContext(
                game_activity_id=activity.id,
                character_id=c.id,
                local_id=profile.local_id,
                creature_id=creature.creature_id,
                category=creature.category,
                enemy_level=level,
                variant=variant,
                seed=seed,
                loot_profile="hunt",
                pvpve_collision_id=collision_id,
                pvpve_reference_level=reference_level if collision_id is not None else None,
                pvpve_domain_eligible=domain_eligible,
            )
        )
        await self._bestiary(
            s,
            c.id,
            creature.creature_id,
            variant=variant,
            elite=creature.category == "elite",
            grant_observation_xp=True,
            observation_level=level,
            observation_category=creature.category,
        )
        await self._record_charneca_habitat(s, c.id, creature.creature_id, profile)
        await s.flush()
        if combat.result == "defeat":
            return await self._settle_road_defeat(s, c, activity, combat, world, record=record)
        return await self._combat_view(s, c, activity)

    async def action(
        self,
        actor: int,
        activity_id: UUID,
        version: int,
        action: str | None = None,
        *,
        consumable_id: str | None = None,
        target_id: str | None = None,
        effect_id: str | None = None,
    ) -> RoadView | None:
        handled, pvpve_view = await self.pvpve.handle_action(
            actor,
            activity_id,
            version,
            action,
            consumable_id=consumable_id,
            target_id=target_id,
            effect_id=effect_id,
        )
        if handled:
            return pvpve_view
        handled, group_view = await self.group_hunts.handle_action(
            actor,
            activity_id,
            version,
            action,
            consumable_id=consumable_id,
            target_id=target_id,
            effect_id=effect_id,
        )
        if handled:
            return group_view
        async with self.sessions.begin() as s:
            c, world = await self._locked_world(s, actor)
            if c is None:
                return None
            activity = await s.scalar(
                select(GameActivity)
                .where(
                    GameActivity.id == activity_id,
                    GameActivity.character_id == c.id,
                    GameActivity.content_id.in_((HUNT_CONTENT, EXPLORE_CONTENT)),
                )
                .with_for_update()
            )
            if activity is None:
                return None
            if activity.status != "active":
                return await self._result_view_for_activity(s, c, activity, world)
            if self._expired(activity):
                return await self._expire_activity(s, c, activity)
            if activity.state_version != version:
                current = await self._combat_view(s, c, activity)
                if consumable_id is not None:
                    return replace(
                        current,
                        consumable_notice=self._consumable_rejection_notice(current.combat)
                        or "⚠️ Consumível · A tela ficou desatualizada.",
                    )
                return current
            encounter, record = await CombatRepository(s).combat(activity)
            combat = decode(
                record.snapshot, record.id, activity.ruleset_version, activity.state_version
            )
            if consumable_id is None:
                if action is None:
                    return await self._combat_view(s, c, activity)
                updated = (
                    flee(combat)
                    if action == FLEE_ACTION
                    else act(
                        combat,
                        action,
                        target_id=target_id,
                        effect_id=effect_id,
                    )
                )
            else:
                stack = await s.scalar(
                    select(ConsumableStack)
                    .where(
                        ConsumableStack.character_id == c.id,
                        ConsumableStack.consumable_id == consumable_id,
                        ConsumableStack.belt_quantity > 0,
                    )
                    .with_for_update()
                )
                if stack is None:
                    return replace(
                        await self._combat_view(s, c, activity),
                        consumable_notice="⚠️ Consumível · Não está mais disponível.",
                    )
                before = combat.version
                updated = use_combat_consumable(
                    combat,
                    consumable_id,
                    target_id=target_id,
                    effect_id=effect_id,
                )
                if updated.version == before:
                    current = await self._combat_view(s, c, activity)
                    notice = self._consumable_rejection_notice(current.combat)
                    return replace(
                        current,
                        consumable_notice=notice or "⚠️ Consumível · Não está mais disponível.",
                    )
                stack.belt_quantity -= 1
            if updated.version == combat.version:
                return await self._combat_view(s, c, activity)
            activity.state_version = updated.version
            activity.last_valid_action_at = datetime.now(UTC)
            record.snapshot = encode(updated)
            c.hp = updated.fighters["player"].hp
            context = await s.scalar(
                select(HuntContext).where(HuntContext.game_activity_id == activity.id)
            )
            bestiary_evidence_ids = set()
            if context is not None:
                bestiary_evidence_ids = await self._record_bestiary_combat_events(
                    s, c.id, context, updated
                )
            if updated.result == "victory":
                activity.status = "completed"
                c.road_kills += count_defeated(updated.fighters)
                if activity.content_id == HUNT_CONTENT:
                    await self._record_ttk(s, c, context, updated, source=SOURCE_HUNT_MANUAL)
                    await self._settle_hunt(s, c, activity, encounter.id, bestiary_evidence_ids)
                    if context is not None:
                        # Contratos Regionais §6.1: only a solo manual hunt victory counts.
                        await record_hunt_victory(
                            s,
                            c,
                            local_id=context.local_id,
                            creature_id=context.creature_id,
                            action_started_at=context.started_at,
                            kills=count_defeated(updated.fighters),
                        )
                    return await self._hunt_victory_view(s, c, activity)
                else:
                    attempt = await s.scalar(
                        select(ExplorationAttempt)
                        .where(ExplorationAttempt.activity_id == activity.id)
                        .with_for_update()
                    )
                    await self._record_ttk(s, c, context, updated, source=SOURCE_EXPLORE)
                    if attempt is not None:
                        attempt.status = "completed"
                        attempt.state_version += 1
                        await self._settle_exploration(s, c, attempt, combat=combat)
                        if is_wounded(c.hp, c.max_hp):
                            # A Vitória oferece Descansar no Braseiro da cidade, como a Derrota.
                            region_key = self._travel_region(world.location)
                            await self._ensure_hub_brazier(s, c, MAP_REGION_HUBS[region_key])
                        if context is not None:
                            # Decisão do autor 2026-11-29: a Caçada saiu do jogo e a luta
                            # solo do Desbravar passa a contar para os Contratos de Caça.
                            contract_lines = await record_hunt_victory(
                                s,
                                c,
                                local_id=context.local_id,
                                creature_id=context.creature_id,
                                action_started_at=context.started_at,
                                kills=count_defeated(updated.fighters),
                            )
                            if used_an_art(updated):
                                step_line = await complete_first_step(s, c, USE_ART)
                                if step_line:
                                    contract_lines = [*contract_lines, step_line]
                            if contract_lines:
                                progress = dict(attempt.progress or {})
                                receipt = progress.get("receipt_text") or progress.get(
                                    "result_text", ""
                                )
                                progress["receipt_text"] = "\n".join([receipt, *contract_lines])
                                attempt.progress = progress
                    return (
                        await self._attempt_view(s, c, attempt)
                        if attempt is not None
                        else await self._combat_view(s, c, activity)
                    )
            elif updated.result == "defeat":
                return await self._settle_road_defeat(
                    s, c, activity, updated, world, context=context, record=record
                )
            elif updated.result == "fled":
                return await self._settle_road_flee(s, c, activity, updated, context=context)
            return await self._combat_view(s, c, activity)

    async def _settle_road_flee(self, s, c, activity, combat, *, context=None):
        """Fugir de combate solo do Desbravar/Caçada (spec Penalidade de Morte §6.1).

        Sem XP, Coroas, drops nem Bestiário; sem perda nem recuperação de XP caído. Vigor e
        consumíveis gastos continuam gastos. O personagem fica com o HP que tinha e volta à
        tela de origem, sem passar pelo Braseiro.
        """
        activity.status = "completed"
        activity.last_valid_action_at = datetime.now(UTC)
        if activity.content_id == HUNT_CONTENT:
            # Mesma regra da derrota: a Caçada debita o Vigor do encontro.
            await reconcile_character_vigor(s, c)
            spend_action_vigor(c)
        if context is not None:
            context.result_acknowledged = True
        if activity.content_id == EXPLORE_CONTENT:
            attempt = await s.scalar(
                select(ExplorationAttempt)
                .where(ExplorationAttempt.activity_id == activity.id)
                .with_for_update()
            )
            if attempt is not None:
                attempt.status = "completed"
                attempt.completed_at = datetime.now(UTC)
                attempt.result_acknowledged = True
                attempt.progress = {
                    **(attempt.progress or {}),
                    "receipt_text": "Você fugiu do combate.",
                    "fled": True,
                    "settled": True,
                }
        return RoadView(
            "hunt_fled",
            c.id,
            _location_label(context.local_id if context is not None else None),
            activity_id=activity.id,
            vigor=c.vigor,
            max_vigor=c.max_vigor,
            name=c.name,
            hp=c.hp,
            max_hp=c.max_hp,
            creature=creature_for(context.creature_id).name if context is not None else None,
        )

    async def consumable_selection(
        self,
        actor: int,
        activity_id: UUID,
        version: int,
        *,
        screen: str = "items",
        item_id: str | None = None,
        target_id: str | None = None,
        parent: str = "items",
    ) -> RoadView | None:
        """Rebuild a read-only Consumable choice screen from current combat state."""
        pvpve_view = await self.pvpve.consumable_selection(
            actor,
            activity_id,
            version,
            screen=screen,
            item_id=item_id,
            target_id=target_id,
            parent=parent,
        )
        if pvpve_view is not None:
            return pvpve_view
        group_view = await self.group_hunts.consumable_selection(
            actor,
            activity_id,
            version,
            screen=screen,
            item_id=item_id,
            target_id=target_id,
            parent=parent,
        )
        if group_view is not None:
            return group_view
        async with self.sessions.begin() as s:
            c, world = await self._locked_world(s, actor)
            if c is None:
                return None
            activity = await s.scalar(
                select(GameActivity)
                .where(
                    GameActivity.id == activity_id,
                    GameActivity.character_id == c.id,
                    GameActivity.content_id.in_((HUNT_CONTENT, EXPLORE_CONTENT)),
                )
                .with_for_update()
            )
            if activity is None:
                return None
            if activity.status != "active":
                return await self._result_view_for_activity(s, c, activity, world)
            if self._expired(activity):
                return await self._expire_activity(s, c, activity)

            current = await self._combat_view(s, c, activity)
            # Abrir a lista é só leitura: reconstrói a partir do estado atual, então uma
            # tela velha não pode "voltar" em silêncio. Só a ação (action) exige a versão.
            if screen == "combat":
                return current
            if screen == "items":
                if current.consumable_options:
                    return replace(current, consumable_screen="items")
                return replace(
                    current,
                    consumable_notice=self._consumable_rejection_notice(current.combat)
                    or "⚠️ Consumível · Nenhum disponível agora.",
                )
            if activity.state_version != version:
                return replace(
                    current,
                    consumable_notice=self._consumable_rejection_notice(current.combat)
                    or "⚠️ Consumível · A tela ficou desatualizada.",
                )

            item = consumable_definition(item_id or "")
            item_options = tuple(
                option for option in current.consumable_options if option.item_id == item_id
            )
            if item is None or not item_options:
                if current.consumable_options:
                    return replace(
                        current,
                        consumable_screen="items",
                        consumable_notice="⚠️ Consumível · Não está mais disponível.",
                    )
                return current

            if screen == "choose_item":
                if item.targets_enemy:
                    target_ids = tuple(dict.fromkeys(option.target_id for option in item_options))
                    if len(target_ids) > 1:
                        return replace(
                            current,
                            consumable_screen="targets",
                            selected_consumable_id=item.id,
                            selection_parent="items",
                        )
                    target_id = target_ids[0] if target_ids else None
                    parent = "items"
                else:
                    target_id = "player"
                    parent = "items"
                selected = tuple(option for option in item_options if option.target_id == target_id)
                return self._selection_after_target(
                    current, item, target_id, selected, parent=parent
                )

            if screen == "choose_target" and item.targets_enemy:
                selected = tuple(option for option in item_options if option.target_id == target_id)
                if not selected:
                    return replace(
                        current,
                        consumable_screen="items" if current.consumable_options else None,
                        consumable_notice="⚠️ Dissipador · Sem Alvo Válido",
                    )
                return self._selection_after_target(
                    current, item, target_id, selected, parent="targets"
                )

            if screen == "targets" and item.targets_enemy:
                target_ids = tuple(dict.fromkeys(option.target_id for option in item_options))
                if len(target_ids) > 1:
                    return replace(
                        current,
                        consumable_screen="targets",
                        selected_consumable_id=item.id,
                        selection_parent="items",
                    )
                return replace(
                    current,
                    consumable_screen="items",
                    consumable_notice=(
                        "⚠️ Dissipador · Sem Alvo Válido" if not target_ids else None
                    ),
                )

            if screen == "effects" and target_id is not None:
                selected = tuple(
                    option
                    for option in item_options
                    if option.target_id == target_id and option.effect_id is not None
                )
                if len(selected) > 1:
                    return replace(
                        current,
                        consumable_screen="effects",
                        selected_consumable_id=item.id,
                        selected_target_id=target_id,
                        selection_parent=parent,
                    )
                return replace(
                    current,
                    consumable_screen="items",
                    consumable_notice=(
                        "⚠️ Dissipador · Sem Efeito Removível"
                        if item.family == ConsumableFamily.DISPELLER and not selected
                        else "⚠️ Consumível · Não está mais disponível."
                        if not selected
                        else None
                    ),
                )

            return replace(
                current,
                consumable_screen="items",
                consumable_notice="⚠️ Consumível · Não está mais disponível.",
            )

    @staticmethod
    def _selection_after_target(current, item, target_id, selected, *, parent):
        if not selected:
            return replace(
                current,
                consumable_screen="items" if current.consumable_options else None,
                consumable_notice="⚠️ Consumível · Não está mais disponível.",
            )
        if len(selected) == 1:
            return replace(current, ready_consumable_option=selected[0])
        return replace(
            current,
            consumable_screen="effects",
            selected_consumable_id=item.id,
            selected_target_id=target_id,
            selection_parent=parent,
        )

    @staticmethod
    def _consumable_rejection_notice(combat):
        key = active_player_key(combat) or "player"
        player = combat.fighters.get(key) or combat.fighters.get("player")
        if player is None:
            return None
        if turn_expired(combat):
            return "⏳ Consumíveis · Turno Esgotado"
        if player.cooldowns.get("consumable", 0) > player.opportunity:
            return "⏳ Consumíveis · Em Recarga"
        return None

    async def retry_blocked_deliveries(self, actor: int) -> bool:
        """Retry durable delivery holds without rerolling or duplicating loot."""
        async with self.sessions.begin() as s:
            character_id = await s.scalar(
                select(Character.id).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            if character_id is None:
                return False
            try:
                c = await lock_for_combat_configuration_mutation(s, character_id)
            except CombatConfigurationLocked:
                return False
            if c is None:
                return False
            await self._retry_blocked_deliveries(s, c)
            return not c.delivery_blocked

    async def acknowledge_defeat(self, actor: int) -> RoadView | None:
        async with self.sessions.begin() as s:
            c, world = await self._locked_world(s, actor)
            if c is None:
                return None
            if await self.pvpve.acknowledge_defeat(s, c):
                return await self._view_for_world(s, c, world) if world else None
            context = await s.scalar(
                select(HuntContext)
                .join(GameActivity, HuntContext.game_activity_id == GameActivity.id)
                .where(
                    HuntContext.character_id == c.id,
                    GameActivity.content_id.in_((HUNT_CONTENT, GROUP_HUNT_CONTENT)),
                    GameActivity.status == "failed",
                    HuntContext.result_acknowledged.is_(False),
                )
                .order_by(GameActivity.last_valid_action_at.desc(), GameActivity.id.desc())
                .limit(1)
                .with_for_update()
            )
            if context is not None:
                context.result_acknowledged = True
            return await self._view_for_world(s, c, world) if world else None

    async def _acknowledge_failed_results(self, s, c) -> None:
        """Confirma as Derrotas pendentes (Desbravar, Caçada e PvPvE) de um personagem."""
        await self.pvpve.acknowledge_defeat(s, c)
        attempts = await s.scalars(
            select(ExplorationAttempt)
            .where(
                ExplorationAttempt.character_id == c.id,
                ExplorationAttempt.status == "failed",
                ExplorationAttempt.result_acknowledged.is_(False),
            )
            .with_for_update()
        )
        for attempt in attempts:
            attempt.result_acknowledged = True
        contexts = await s.scalars(
            select(HuntContext)
            .join(GameActivity, HuntContext.game_activity_id == GameActivity.id)
            .where(
                HuntContext.character_id == c.id,
                GameActivity.content_id.in_((HUNT_CONTENT, GROUP_HUNT_CONTENT)),
                GameActivity.status == "failed",
                HuntContext.result_acknowledged.is_(False),
            )
            .with_for_update()
        )
        for context in contexts:
            context.result_acknowledged = True

    async def acknowledge_result(
        self, actor: int, attempt_id: UUID | None = None
    ) -> RoadView | None:
        async with self.sessions.begin() as s:
            c, _world = await self._locked_world(s, actor)
            if c is None:
                return None
            if attempt_id is not None:
                attempt = await s.scalar(
                    select(ExplorationAttempt)
                    .where(
                        ExplorationAttempt.character_id == c.id,
                        ExplorationAttempt.id == attempt_id,
                        ExplorationAttempt.status.in_(("completed", "failed")),
                        ExplorationAttempt.result_acknowledged.is_(False),
                    )
                    .with_for_update()
                )
                if attempt is not None:
                    attempt.result_acknowledged = True
                blocking = await self._road_blocking_view(s, c)
                if blocking is not None:
                    return blocking
                world = await s.scalar(select(WorldState).where(WorldState.character_id == c.id))
                return await self._view_for_world(s, c, world) if world else None
            attempt = await s.scalar(
                select(ExplorationAttempt)
                .where(
                    ExplorationAttempt.character_id == c.id,
                    ExplorationAttempt.status.in_(("completed", "failed")),
                    ExplorationAttempt.result_acknowledged.is_(False),
                )
                .order_by(ExplorationAttempt.completed_at.desc(), ExplorationAttempt.id.desc())
                .limit(1)
                .with_for_update()
            )
            if attempt is not None:
                attempt.result_acknowledged = True
                world = await s.scalar(select(WorldState).where(WorldState.character_id == c.id))
                return await self._view_for_world(s, c, world) if world else None
            context = await s.scalar(
                select(HuntContext)
                .join(GameActivity, HuntContext.game_activity_id == GameActivity.id)
                .where(
                    HuntContext.character_id == c.id,
                    GameActivity.content_id.in_((HUNT_CONTENT, GROUP_HUNT_CONTENT)),
                    GameActivity.status.in_(("completed", "failed")),
                    HuntContext.result_acknowledged.is_(False),
                )
                .order_by(GameActivity.last_valid_action_at.desc(), GameActivity.id.desc())
                .limit(1)
                .with_for_update()
            )
            if context is not None:
                context.result_acknowledged = True
            world = await s.scalar(select(WorldState).where(WorldState.character_id == c.id))
            return await self._view_for_world(s, c, world) if world else None

    async def explore(
        self,
        actor: int,
        *,
        story_screen: str | None = None,
        story_act: int = 1,
        scene: SceneFight | None = None,
    ) -> RoadView | None:
        """Um Desbravar. ``scene`` força uma luta normal da Região, a de uma cena
        (``scene_fights``); ``story_screen`` e ``story_act`` são o atalho da história."""
        if story_screen is not None:
            scene = SceneFight("story", story_screen, act=story_act)
        async with self.sessions.begin() as s:
            return await self.explore_in(s, actor, scene=scene)

    async def explore_in(
        self,
        s,
        actor: int,
        *,
        after_search=None,
        scene: SceneFight | None = None,
    ) -> RoadView | None:
        """Desbravar dentro de uma transação aberta.

        ``after_search``: a fila PvPvE que terminou sem rival. O id dela é a semente deste
        Desbravar, então o resultado é o mesmo que já estava sorteado antes da busca.
        """
        c, world = await self._locked_world(s, actor)
        if c is None or world is None:
            return None
        if world.location not in TRAVEL_LOCATIONS:
            return self._invalid_location_view(c, world)
        blocking = await self._road_blocking_view(s, c)
        if blocking is not None:
            return blocking
        if world.location == CAMARA:
            # Decisão do autor 2026-11-29 (Entrega 2): a Câmara do Poente desbrava
            # com os monstros e eventos das Ruínas do Vigia.
            hunt_profile = RUINS_PROFILE
        else:
            hunt_profile = await self._available_local_profile(s, c, world, "explore")
        if hunt_profile is None:
            return None
        if after_search is not None:
            hunt_profile = HUNT_PROFILES[after_search.local_id]
        explore_profile = PLAYABLE_EXPLORATION_PROFILES[hunt_profile.local_id]
        attempt_local_id = _exploration_local_id(hunt_profile)
        await self._retry_blocked_deliveries(s, c)
        if c.delivery_blocked:
            return await self._view_for_world(s, c, world)
        active = await s.scalar(
            select(GameActivity).where(
                GameActivity.character_id == c.id, GameActivity.status == "active"
            )
        )
        if active is not None:
            if active.content_id == HUNT_CONTENT:
                if self._expired(active):
                    return await self._expire_activity(s, c, active)
                return await self._combat_view(s, c, active)
            if active.content_id != EXPLORE_CONTENT:
                return None
            if self._expired(active):
                return await self._expire_activity(s, c, active)
            attempt = await s.scalar(
                select(ExplorationAttempt).where(ExplorationAttempt.activity_id == active.id)
            )
            return (
                await self._combat_view(s, c, active)
                if attempt and attempt.status == "active"
                else await self._attempt_view(s, c, attempt)
            )
        if scene is not None and not await scene_fights.pending(s, c.id, scene):
            return None  # clique antigo: a missão já passou desta luta
        now = datetime.now(UTC)
        # v2.14 (decisão do Pedro 2026-12-15): sem travas de recarga, limite por hora
        # nem anti-spam. A trava de linha do personagem já serializa cliques concorrentes.
        seed = after_search.id.hex if after_search is not None else uuid4().hex
        # Decisão do autor 2026-11-29 (Entrega 3): rolagem própria, antes do
        # resultado normal. Achada a Passagem, ela é o resultado deste Desbravar.
        # Decisão do autor 2026-12-02: no hub, sorteios separados de Braseiro e
        # Masmorra. Tudo que cair é gravado; a tela mostra Passagem, Braseiro, Masmorra.
        # A luta de uma cena é só a luta: nada de descoberta no lugar dela.
        hub_found = (
            await self._roll_hub_discoveries(s, c, world, seed) if scene is None else []
        )
        if (
            scene is None
            and _draw_int(seed, "region-passage", 100) < REGION_PASSAGE_PERCENT
        ):
            passage_region = await self._region_passage_candidate(s, c, world)
            if passage_region is not None:
                return await self._grant_region_passage(
                    s,
                    c,
                    attempt_local_id,
                    seed,
                    passage_region,
                    hunt_profile.label,
                    extra_lines=[line for _kind, _key, line in hub_found],
                )
        if hub_found:
            return await self._grant_hub_discovery(
                s, c, attempt_local_id, seed, hub_found, hunt_profile.label
            )
        recent_rows = (
            await s.scalars(
                select(ExplorationAttempt.result_id)
                .where(
                    ExplorationAttempt.character_id == c.id,
                    ExplorationAttempt.local_id == attempt_local_id,
                )
                .order_by(ExplorationAttempt.created_at.desc())
                .limit(3)
            )
        ).all()
        unique_result_ids = tuple(
            item.result_id for item in explore_profile.results if item.unique
        )
        resolved_unique = tuple(
            (
                await s.scalars(
                    select(ExplorationAttempt.result_id).where(
                        ExplorationAttempt.character_id == c.id,
                        ExplorationAttempt.local_id == attempt_local_id,
                        ExplorationAttempt.status == "completed",
                        ExplorationAttempt.result_id.in_(unique_result_ids),
                    )
                )
            ).all()
        )
        if hunt_profile.local_id == VDE_CLAUSTRO_LOCATION and await s.scalar(
            select(Unlock.id).where(
                Unlock.character_id == c.id,
                Unlock.unlock_id == VDE_SANCTUARY_UNLOCK,
            )
        ):
            # P10 and Desbravar claim the same canonical entrance. Once
            # either path records it, the unique exploration result is
            # exhausted and cannot grant its discovery XP again.
            resolved_unique = (*resolved_unique, "explore.vde.claustro.entrada_santuario_no_antigo")
        if hunt_profile.local_id == VARZEAS_GALERIAS_LOCATION and await s.scalar(
            select(Brazier.id).where(
                Brazier.character_id == c.id,
                Brazier.brazier_id == VARZEAS_GALERIAS_BRAZIER,
            )
        ):
            resolved_unique = (
                *resolved_unique,
                "explore.varzeas.galerias.braseiro_valvulas",
            )
        if hunt_profile.local_id == CONFINS_NO_CENTRAL_LOCATION:
            if await s.scalar(
                select(Brazier.id).where(
                    Brazier.character_id == c.id,
                    Brazier.brazier_id == CONFINS_NO_RETORNO_BRAZIER,
                )
            ):
                resolved_unique = (*resolved_unique, "explore.confins.no.braseiro_retorno")
            if await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == CONFINS_CAMARA_CONTRADICOES_DUNGEON_UNLOCK,
                )
            ):
                resolved_unique = (*resolved_unique, "explore.confins.no.camara_contradicoes")
        # v2.14 (decisão do Pedro, 2026-12-15): o XP de uma descoberta só vale na primeira
        # vez. Se a Masmorra já foi achada (pelo sorteio especial ou por outro evento), o
        # evento do Local que a descobre não sai de novo.
        known_dungeon_unlocks = set(
            (
                await s.scalars(
                    select(Unlock.unlock_id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id.in_(tuple(DUNGEON_DISCOVERY_EVENTS.values())),
                    )
                )
            ).all()
        )
        resolved_unique = (
            *resolved_unique,
            *(
                result_id
                for result_id, unlock_id in DUNGEON_DISCOVERY_EVENTS.items()
                if unlock_id in known_dungeon_unlocks
            ),
        )
        offer = await desbravar_offer(
            s, c, explore_profile, attempt_local_id, self.latest_explorable_local, now
        )
        if scene is not None:
            offer = replace(offer, forced=None, objective_id=None)
            fight = next(
                item
                for item in EXPLORATION_PROFILES[hunt_profile.local_id].results
                if item.category == "combat"
            )
            result = (fight.category, fight.result_id, fight.text)
        elif offer.forced is not None:
            result = (offer.forced.category, offer.forced.result_id, offer.forced.text)
        else:
            recent_keys = tuple(str(item).rsplit(".", 1)[-1] for item in recent_rows)
            resolved = tuple(str(item) for item in resolved_unique)
            draw_level = max(c.level, exploration_entry_level(hunt_profile.local_id))
            try:
                result = _explore_result(
                    seed, draw_level, recent_keys, resolved, offer.profile
                )
            except ValueError:
                # v2.14: sem Atmosfera, um personagem abaixo do nível das criaturas do Local
                # pode ficar sem evento elegível; nesse caso usa a tabela completa da Fonte.
                full = tuple(
                    item
                    for item in EXPLORATION_PROFILES[hunt_profile.local_id].results
                    if item not in offer.profile.results
                )
                result = _explore_result(
                    seed,
                    draw_level,
                    recent_keys,
                    resolved,
                    replace(offer.profile, results=(*offer.profile.results, *full)),
                )
        category, result_id, result_text = result
        if (
            category == "combat"
            and scene is None
            and offer.forced is None
            and after_search is None
            and _desbravar_unrestricted(attempt_local_id)
            and _draw_int(seed, "pvpve-encounter", 100) < DESBRAVAR_ENCOUNTER_PERCENT
        ):
            # A luta do Desbravar pode cruzar caminhos com outro jogador da mesma Região
            # (PvPvE). Decisão do autor 2026-12-22: busca curta e narrada; sem rival, o
            # mesmo sorteio continua daqui.
            search = await self.pvpve.open_search(s, c, world, hunt_profile, seed)
            if search is not None:
                return search
        selected_creature_id = None
        fixed = scene.creature_id if scene is not None else None
        home = _profile_with_creature(world.location, hunt_profile, fixed) if fixed else None
        if home is None:
            fixed = None  # o inimigo não vive nos Locais daqui: vale o sorteio normal
        if fixed is not None:
            hunt_profile = home
            explore_profile = PLAYABLE_EXPLORATION_PROFILES[hunt_profile.local_id]
            attempt_local_id = _exploration_local_id(hunt_profile)
            result_id = next(
                item.result_id for item in explore_profile.results if item.category == "combat"
            )
            selected_creature_id = fixed
            result_text = f"Combate · {creature_for(fixed).name}"
        elif category == "combat" and offer.forced is None:
            # Decisão do autor 2026-11-29 (Entrega 2): sem Ronda e Caçada, a luta do
            # Desbravar sorteia na tabela completa de criaturas do Local, com alfas e
            # elites, nos mesmos pesos e filtros de nível da Caçada.
            tracked = await self._contract_track(
                s, c, world, hunt_profile, result_id, seed, now, in_scene=scene is not None
            )
            if tracked is not None:
                selected_creature_id, tracked_profile = tracked
                if tracked_profile is not hunt_profile:
                    # Na vila, a criatura do contrato pode viver em outro Local da Região:
                    # a luta inteira (Local, nível, recompensa) passa para esse Local.
                    hunt_profile = tracked_profile
                    explore_profile = PLAYABLE_EXPLORATION_PROFILES[hunt_profile.local_id]
                    attempt_local_id = _exploration_local_id(hunt_profile)
                    result_id = next(
                        item.result_id
                        for item in explore_profile.results
                        if item.category == "combat"
                    )
            candidates = eligible_creature_weights(hunt_profile, c.level)
            if selected_creature_id is None and candidates:
                selected_creature_id = weighted_choice(f"{seed}:creature", candidates)
            if selected_creature_id is not None:
                result_text = f"Combate · {creature_for(selected_creature_id).name}"
        attempt = ExplorationAttempt(
            character_id=c.id,
            local_id=attempt_local_id,
            ruleset_version=RULESET,
            seed=seed,
            category=category,
            result_id=result_id,
            status="active" if category == "combat" else "completed",
            state_version=0 if category == "combat" else 1,
            progress={
                "result_text": result_text,
                **(scene_fights.to_progress(scene) if scene is not None else {}),
                **({"creature_id": selected_creature_id} if selected_creature_id else {}),
                **(
                    {"chronicle_objective": offer.objective_id}
                    if offer.objective_id and is_chronicle_result(result_id)
                    else {}
                ),
            },
        )
        s.add(attempt)
        await s.flush()
        if category == "combat":
            result_definition = next(
                (item for item in explore_profile.results if item.result_id == result_id),
                None,
            )
            creature_id = selected_creature_id or (
                result_definition.creature_id if result_definition is not None else None
            )
            if creature_id is None:
                raise RuntimeError(f"combat exploration result {result_id!r} has no creature")
            creature = creature_for(creature_id)
            level = hunt_enemy_level(hunt_profile, creature, c.level, seed=seed)
            # Inimigo fixo de cena é sempre o normal: sem variante nem raridade.
            variant = None if fixed else select_variant(seed, creature, profile=hunt_profile)
            rarity = None if fixed else select_rarity(seed)
            equipment_configuration = await load_equipment_configuration(s, c)
            active_art_configuration = await load_active_art_configuration(s, c)
            reconcile_character_hp(c, equipment_configuration)
            combat = create_road_combat(
                uuid4(),
                await combat_display_name(s, c),
                c.character_class,
                c.race,
                c.hp,
                creature,
                level,
                variant,
                player_level=c.level,
                equipment_configuration=equipment_configuration,
                location_label=hunt_profile.label,
                active_art_ids=active_art_configuration.art_ids,
                rarity=rarity,
            )
            combat.configuration_snapshot = (combat.configuration_snapshot or {}) | (
                active_art_configuration.to_data()
            )
            activity, encounter, record = await CombatRepository(s).create(
                c, EXPLORE_CONTENT, combat
            )
            attempt.activity_id = activity.id
            attempt.encounter_id = encounter.id
            s.add(
                HuntContext(
                    game_activity_id=activity.id,
                    character_id=c.id,
                    local_id=hunt_profile.local_id,
                    creature_id=creature.creature_id,
                    category=creature.category,
                    enemy_level=level,
                    variant=variant,
                    seed=seed,
                    loot_profile="exploration_combat",
                )
            )
            await self._bestiary(
                s,
                c.id,
                creature.creature_id,
                variant=variant,
                elite=creature.category == "elite",
                grant_observation_xp=True,
                observation_level=level,
                observation_category=creature.category,
            )
            await self._record_charneca_habitat(s, c.id, creature_id, hunt_profile)
            await s.flush()
            if combat.result == "defeat":
                return await self._settle_road_defeat(
                    s, c, activity, combat, world, record=record
                )
            return await self._combat_view(s, c, activity)
        await self._settle_exploration(s, c, attempt)
        return await self._attempt_view(s, c, attempt)

    async def _contract_track(
        self, s, c, world, hunt_profile, result_id, seed, now, *, in_scene=False
    ):
        """Rastro do Contrato (2026-12-23): (criatura, Local) da luta, ou None no sorteio normal.

        Só muda qual criatura aparece; nível, variante, raridade e recompensa seguem iguais.
        """
        if is_chronicle_result(result_id):
            return None
        # O Rastro nunca leva uma Elite para dentro de uma cena (``scene_fight``).
        targets = await rastro_targets(
            s, c, hunt_profile.local_id, seed, scene_fight=in_scene, now=now
        )
        if not targets:
            return None
        delegates = HUB_DESBRAVAR_DELEGATES.get(world.location, ())
        profiles = [hunt_profile] + [
            HUNT_PROFILES[local_id]
            for local_id, _ in delegates
            if local_id in HUNT_PROFILES and local_id != hunt_profile.local_id
        ]
        options = []
        for creature_id in targets:
            homes = [
                profile
                for profile in profiles
                if any(key == creature_id for key, _ in eligible_creature_weights(profile, c.level))
            ]
            if homes:
                home = (
                    hunt_profile
                    if hunt_profile in homes
                    else homes[_draw_int(seed, "contract-home", len(homes))]
                )
                options.append((creature_id, home))
        return options[_draw_int(seed, "contract-target", len(options))] if options else None

    async def explore_diagnosis(self, actor: int) -> str:
        """Diagnóstico somente leitura: por que o Desbravar não gerou evento agora.

        Não altera nada no banco. Serve para mostrar ao jogador/autor o motivo
        quando ``explore()`` devolve ``None`` (que hoje aparece só como tela do Local).
        """
        async with self.sessions.begin() as s:
            c = await s.scalar(
                select(Character).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            if c is None:
                return "Desbravar: personagem não encontrado."
            world = await s.scalar(select(WorldState).where(WorldState.character_id == c.id))
            if world is None:
                return "Desbravar: estado do mundo ausente."
            if world.location not in TRAVEL_LOCATIONS:
                return f"Desbravar: local atual não é de viagem ({world.location})."
            active = await s.scalar(
                select(GameActivity).where(
                    GameActivity.character_id == c.id, GameActivity.status == "active"
                )
            )
            if active is not None and active.content_id not in {HUNT_CONTENT, EXPLORE_CONTENT}:
                return f"Desbravar travado por atividade ativa: {active.content_id}."
            if active is not None and active.content_id == HUNT_CONTENT:
                return "Desbravar travado: luta de Caçada em andamento."
            profile = await self._available_local_profile(s, c, world, "explore")
            if profile is None:
                return f"Desbravar bloqueado neste Local ({world.location}) pelas regras de progresso."
            return f"Desbravar sem motivo identificado (Local {profile.local_id})."

    async def prepare_explore(self, actor: int) -> RoadView | None:
        async with self.sessions.begin() as s:
            c, world = await self._locked_world(s, actor)
            if c is None or world is None:
                return None
            hunt_profile = await self._available_local_profile(s, c, world, "explore")
            if hunt_profile is None:
                return None
            blocking = await self._road_blocking_view(s, c)
            if blocking is not None:
                return blocking
            if c.delivery_blocked:
                return await self._view_for_world(s, c, world)
            active = await s.scalar(
                select(GameActivity).where(
                    GameActivity.character_id == c.id, GameActivity.status == "active"
                )
            )
            if active is not None:
                if active.content_id in {HUNT_CONTENT, EXPLORE_CONTENT}:
                    if self._expired(active):
                        return await self._expire_activity(s, c, active)
                    if active.content_id == HUNT_CONTENT:
                        return await self._combat_view(s, c, active)
                    attempt = await s.scalar(
                        select(ExplorationAttempt).where(
                            ExplorationAttempt.activity_id == active.id
                        )
                    )
                    return (
                        await self._combat_view(s, c, active)
                        if attempt and attempt.status == "active"
                        else await self._attempt_view(s, c, attempt)
                    )
                return None
            return RoadView(
                "explore_prepare",
                c.id,
                hunt_profile.label,
                vigor=c.vigor,
                max_vigor=c.max_vigor,
                name=c.name,
                hp=c.hp,
                max_hp=c.max_hp,
            )

    async def _activity_rarity(self, s, activity_id) -> str | None:
        """Raridade gravada na "foto" do combate (None: Comum ou combate antigo)."""
        from asterion.infrastructure.db.models import CombatRecord, Encounter

        snapshot = await s.scalar(
            select(CombatRecord.snapshot)
            .join(Encounter, Encounter.id == CombatRecord.encounter_id)
            .where(Encounter.game_activity_id == activity_id)
        )
        rarity = (snapshot or {}).get("rarity")
        return rarity if rarity in RARITY_STATS else None

    async def _settle_hunt(
        self,
        s,
        c,
        activity,
        encounter_id,
        bestiary_evidence_ids=frozenset(),
        *,
        equipment_configuration: EquipmentConfigurationSnapshot | None = None,
        now: datetime | None = None,
        level_gap: int = 0,
    ):
        """``level_gap``: nível do maior membro do Grupo menos o nível próprio (GDD 3795)."""
        await reconcile_character_vigor(s, c, now=now)
        context = await s.scalar(
            select(HuntContext).where(HuntContext.game_activity_id == activity.id).with_for_update()
        )
        if context is None:
            return 0
        if context.category not in {"common", "uncommon", "elite"}:
            raise ValueError(f"Hunt settlement is not configured for {context.category!r}")
        event = await s.scalar(
            select(RewardEvent)
            .where(
                RewardEvent.character_id == c.id, RewardEvent.source_id == f"activity:{activity.id}"
            )
            .with_for_update()
        )
        if event is not None:
            return 0
        event = RewardEvent(character_id=c.id, source_id=f"activity:{activity.id}")
        s.add(event)
        await s.flush()
        # O Despertar dos Flagelos §4.2: Caçada +1; em Grupo, +1 por participante (cada
        # membro liquida a própria atividade). Uma vez por atividade, na Região atual.
        await record_contribution(
            s,
            c,
            "group_hunt" if activity.content_id == GROUP_HUNT_CONTENT else "hunt",
            f"activity:{activity.id}",
        )
        enough = c.vigor >= VIGOR_COST_PER_ACTION
        penalized = not enough
        factor = Decimal(1) if enough else VIGOR_XP_PENALTY_FACTOR
        xp = enemy_xp(
            context.enemy_level,
            context.category,
            factor,
            player_level=c.level,
            powerlevel_factor=powerlevel_factor(level_gap),
            legacy_factor=legacy_xp_factor(c.legacy_level),
        )
        creature_rarity = await self._activity_rarity(s, context.game_activity_id)
        xp = scale_reward_by_rarity(xp, creature_rarity)
        c.xp += xp
        crowns_award = vigor_scaled(
            with_bonus(
                crowns(context.enemy_level, context.category),
                # Posto dos Caçadores of the current Guilda (domain/guild_works.py).
                (await character_work_levels(s, c.id)).hunt_crown_bonus,
            ),
            penalized,
        )
        crowns_award = scale_reward_by_rarity(crowns_award, creature_rarity)
        c.crowns += crowns_award
        components = [("xp", None, xp, {})]
        if crowns_award:
            components.append(("crowns", None, crowns_award, {}))
        if enough:
            c.vigor -= VIGOR_COST_PER_ACTION
        material_count = (
            0
            if context.category == "common"
            and _draw_int(context.seed, "material-roll", 100) >= 80
            else 1
            if context.category == "common"
            else 1 + _draw_int(context.seed, "uncommon-materials", 2)
            if context.category == "uncommon"
            else 3 + _draw_int(context.seed, "elite-materials", 2)
        )
        for ordinal in range(vigor_units(material_count, context.seed, penalized)):
            # Regional source tables select each already-awarded basic
            # material unit with its own persisted-seed ordinal.
            if (
                context.creature_id in VDE_BASIC_MATERIAL_CREATURE_IDS
                or context.creature_id in NARETH_BASIC_MATERIAL_CREATURE_IDS
                or context.creature_id in VARZEAS_BASIC_MATERIAL_CREATURE_IDS
                or context.creature_id in ALTOS_BASIC_MATERIAL_CREATURE_IDS
                or context.creature_id in CONFINS_BASIC_MATERIAL_CREATURE_IDS
            ):
                material_seed = f"{context.seed}:material.basic.{ordinal}"
            elif context.category == "common" and ordinal == 0:
                material_seed = context.seed
            else:
                material_seed = f"{context.seed}:material:{ordinal}"
            material = material_for(context.creature_id, material_seed)
            components.append(
                ("material", material, 1, {"material_id": material, "bound": False})
            )
            await self._deliver_material(
                s, c, material, 1, f"activity:{activity.id}:material:{ordinal}"
            )
        components.extend(_enhancement_material_loot(context, penalized))
        await self._materialize_optional_loot(s, c, context, components, penalized)
        if await self._drop_dungeon_key(s, c, context.seed, penalized):
            components.append(("dungeon_key", None, 1, {}))
        for kind, item_id, quantity, *_ in components:
            if kind in {"catalyst", "fragment"}:
                await self._deliver_material(
                    s, c, item_id, quantity, f"activity:{activity.id}:{kind}"
                )
        bestiary_update = await self._bestiary(s, c.id, context.creature_id, victory=True)
        if bestiary_update is None and bestiary_evidence_ids:
            entry = await s.scalar(
                select(BestiaryEntry).where(
                    BestiaryEntry.character_id == c.id,
                    BestiaryEntry.creature_id == context.creature_id,
                )
            )
            if entry is not None:
                bestiary_update = {
                    "creature_id": context.creature_id,
                    "creature_name": creature_for(context.creature_id).name,
                    "stage": entry.stage,
                    "stage_label": BESTIARY_STAGE_LABELS[entry.stage],
                }
        if bestiary_update is not None:
            components.append(("bestiary", context.creature_id, 1, bestiary_update))
        if context.pvpve_collision_id is not None:
            await self.pvpve.settle_domain(
                s,
                c,
                activity,
                context,
                event,
                components,
                paid=enough,
            )
        for component in components:
            kind, item_id, quantity = component[:3]
            payload = component[3] if len(component) > 3 else {}
            s.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind=kind,
                    item_id=item_id,
                    quantity=quantity,
                    payload=payload,
                )
            )
        profile = hunt_profile_for_local_id(context.local_id)
        round_gate_quest = {
            ALTOS_ESCARPA_LOCATION: "P25",
            ALTOS_PONTES_LOCATION: "P26",
            ALTOS_PEDREIRAS_LOCATION: "P27",
            ALTOS_BASTILHA_LOCATION: "P28",
            CONFINS_MARCHA_LOCATION: "P31",
            CONFINS_ESTRADAS_AUSENTES_LOCATION: "P32",
            CONFINS_FRATURAS_LIMIAR_LOCATION: "P33",
            CONFINS_NO_CENTRAL_LOCATION: "P34",
        }.get(context.local_id)
        if round_gate_quest is None or await self._nareth_mission_completed(
            s, c.id, round_gate_quest
        ):
            await self._ensure(
                s,
                Unlock,
                character_id=c.id,
                unlock_id=profile.round_familiarity,
            )
        await consolidate_character_level(s, c, equipment_configuration)
        if context.pvpve_collision_id is not None:
            await self.pvpve.finish_prey_member(
                s, context.pvpve_collision_id, c.id, victory=True
            )
        return xp

    async def _materialize_optional_loot(self, s, c, context, components, penalized=False):
        equipment_chance = EQUIPMENT_DROP_CHANCE[context.category]
        rune_chance = {"common": 5, "uncommon": 15, "elite": 50}.get(context.category, 0)
        boss_special = False
        if context.category == "boss":
            boss_special, c.boss_special_pity = boss_special_roll(
                _draw_int(context.seed, "equipment.special", 100), c.boss_special_pity
            )
            boss_special = boss_special and vigor_keep_drop(
                context.seed, "equipment.special", penalized
            )
        first_drop_open = c.level <= EARLY_DROP_MAX_LEVEL and not await s.scalar(
            select(Unlock.id).where(
                Unlock.character_id == c.id, Unlock.unlock_id == FIRST_USEFUL_DROP_UNLOCK
            )
        )
        # O 5º inimigo derrotado sem nenhum item útil entrega um.
        first_due = first_drop_open and c.road_kills >= FIRST_USEFUL_DROP_KILLS
        if boss_special or first_due or (
            _draw_int(context.seed, "equipment", 100) < equipment_chance
            and vigor_keep_drop(context.seed, "equipment", penalized)
        ):
            rarity = (
                "Lendário"
                if boss_special
                else equipment_rarity(
                    context.seed,
                    context.category,
                    c.elite_equipment_pity if context.category == "elite" else 0,
                    c.elite_legendary_pity if context.category == "elite" else 0,
                )
            )
            if context.category == "elite":
                c.elite_equipment_pity += 1
                if rarity in {"Épico", "Lendário", "Mítico"}:
                    c.elite_equipment_pity = 0
                c.elite_legendary_pity += 1
                if rarity in {"Lendário", "Mítico"}:
                    c.elite_legendary_pity = 0
            item = materialize_equipment(
                context.seed,
                rarity,
                context.enemy_level,
                region_key=self._travel_region(_location_label(context.local_id)),
                usable_by=(
                    c.character_class
                    if first_due or favors_class(context.seed, c.level)
                    else None
                ),
            )
            if first_drop_open and equipment_suits_class(item, c.character_class):
                await self._ensure(
                    s, Unlock, character_id=c.id, unlock_id=FIRST_USEFUL_DROP_UNLOCK
                )
            if boss_special:
                item = make_special(item)
            elif context.category == "boss":
                item = maybe_special_for_source("boss", rarity, item)
            item_instance_id, item = equipment_instance_payload(item)
            if await self._inventory_slots(s, c.id) < await inventory_capacity(s, c.id):
                s.add(
                    EquipmentItem(
                        id=item_instance_id,
                        character_id=c.id,
                        source_key=f"activity:{context.game_activity_id}:equipment",
                        item_name=item["item_name"],
                        rarity=item["rarity"],
                        slot=item["slot"],
                        item_level=context.enemy_level,
                        bound=False,
                        payload=item,
                    )
                )
            else:
                await self._pending(
                    s, c.id, f"activity:{context.game_activity_id}:equipment", "equipment", item
                )
            components.append(("equipment", item["item_name"], 1, dict(item)))
        if (
            context.category == "boss"
            and _draw_int(context.seed, "recipe.legendary.chance", 100)
            < BOSS_LEGENDARY_RECIPE_CHANCE
            and vigor_keep_drop(context.seed, "recipe", penalized)
        ):
            unlock_id = legendary_recipe_drop(
                context.seed, self._travel_region(_location_label(context.local_id))
            )
            await grant_recipe_item(
                s, c.id, unlock_id, f"activity:{context.game_activity_id}:recipe"
            )
            components.append(("unlock", unlock_id, 1, {"revealed": True}))
        await self._drop_recipes(s, c, context, components, penalized)
        await self._drop_region_flask(s, c, context, components, penalized)
        if _draw_int(
            context.seed, "rune", 1000
        ) < rune_chance and vigor_keep_drop(context.seed, "rune", penalized):
            rarity = _rarity(context.seed, context.category, "rune")
            # A Runa é a da Região do encontro: as 8 famílias e o Grau dela.
            region_key = self._travel_region(_location_label(context.local_id))
            grade = REGION_ORDER.index(region_key) + 1
            families = tuple(rune_names_by_family(grade))
            family = families[_draw_int(context.seed, "rune.family", len(families))]
            stack = await s.scalar(
                select(RuneStack)
                .where(
                    RuneStack.character_id == c.id,
                    RuneStack.family == family,
                    RuneStack.rarity == rarity,
                    RuneStack.grade == grade,
                    RuneStack.bound.is_(False),
                )
                .with_for_update()
            )
            if stack is None:
                rune_payload = {
                    "family": family,
                    "rarity": rarity,
                    "grade": grade,
                    "potency": rune_potency(family, rarity, grade),
                    "bound": False,
                }
                if await self._inventory_slots(s, c.id) < await inventory_capacity(s, c.id):
                    s.add(
                        RuneStack(
                            character_id=c.id,
                            family=family,
                            rarity=rarity,
                            grade=grade,
                            potency=rune_payload["potency"],
                            quantity=1,
                            bound=False,
                        )
                    )
                else:
                    await self._pending(
                        s,
                        c.id,
                        f"activity:{context.game_activity_id}:rune",
                        "rune",
                        rune_payload,
                    )
            else:
                rune_payload = {
                    "family": family,
                    "rarity": rarity,
                    "grade": stack.grade,
                    "potency": stack.potency,
                    "bound": stack.bound,
                }
                if stack.quantity > 0 or await self._inventory_slots(s, c.id) < (
                    await inventory_capacity(s, c.id)
                ):
                    stack.quantity += 1
                else:
                    await self._pending(
                        s,
                        c.id,
                        f"activity:{context.game_activity_id}:rune",
                        "rune",
                        rune_payload,
                    )
            components.append(("rune", family, 1, rune_payload))
        await self._drop_healing_potion(s, c, context, components, penalized)
        for kind, item_id in await drop_vigor_items(
            s,
            c,
            context.category,
            REGION_ORDER.index(self._travel_region(_location_label(context.local_id))) + 1,
            context.seed,
            penalized,
            f"activity:{context.game_activity_id}",
        ):
            payload = {"consumable_id": item_id} if kind == "consumable" else {"revealed": True}
            components.append((kind, item_id, 1, payload))

    async def _exploration_combat_loot(
        self, s, c, attempt, context, components, lines, penalized, *, basics=False
    ) -> None:
        """Saque do combate do Desbravar (decisão do autor, 2026-12-22): tudo o que cai na
        Região, com as mesmas chances da Caçada (equipamento, Runa, Poção de Cura, Pó de
        Têmpera e Catalisador).

        ``basics``: material básico da criatura, para as Regiões que ainda não o davam aqui;
        é a mesma regra das Terras do Ocaso (1 unidade e 20% de chance de mais uma).
        """
        start = len(components)
        if basics and context.creature_id in MATERIAL_POOLS:
            units = 1 + int(_draw_int(attempt.seed, "exploration-material-extra", 100) < 20)
            for ordinal in range(vigor_units(units, attempt.seed, penalized)):
                material = material_for(
                    context.creature_id, f"{attempt.seed}:exploration-material:{ordinal}"
                )
                components.append(("material", material, 1, {"material_id": material}))
                await self._deliver_material(
                    s, c, material, 1, f"explore:{attempt.id}:material:{ordinal}"
                )
        components.extend(_enhancement_material_loot(context, penalized))
        await self._materialize_optional_loot(s, c, context, components, penalized)
        for kind, item_id, quantity, payload in components[start:]:
            if kind in {"catalyst", "fragment"}:
                await self._deliver_material(
                    s, c, item_id, quantity, f"explore:{attempt.id}:{kind}"
                )
            lines.append(_loot_line(kind, item_id, quantity, payload))

    async def _drop_recipes(self, s, c, context, components, penalized) -> None:
        """Receitas por raridade; no Elite, também a Lendária de peça da Região."""
        region_key = self._travel_region(_location_label(context.local_id))
        source_key = f"activity:{context.game_activity_id}"
        if vigor_keep_drop(context.seed, "recipe.tier", penalized):
            found = await drop_recipe(
                s,
                c.id,
                context.category,
                region_key,
                _draw_int(context.seed, "recipe.tier", 10_000),
                _draw_int(context.seed, "recipe.pick", 10_000),
                f"{source_key}:recipe.tier",
            )
            if found:
                components.append(("unlock", found, 1, {"revealed": True}))
        if (
            context.category == "elite"
            and _draw_int(context.seed, "recipe.legendary.elite", 10_000)
            < ELITE_LEGENDARY_EQUIPMENT_RECIPE_CHANCE
            and vigor_keep_drop(context.seed, "recipe.legendary.elite", penalized)
        ):
            unlock_id = legendary_recipe_drop(context.seed, region_key)
            await grant_recipe_item(s, c.id, unlock_id, f"{source_key}:recipe.elite")
            components.append(("unlock", unlock_id, 1, {"revealed": True}))

    async def _drop_region_flask(self, s, c, context, components, penalized) -> None:
        """Elite: óleo ou arremessável e, mais raro, mistura. Chefe: mistura."""
        if context.category == "elite":
            await self._drop_flask(
                s, c, context, components, penalized, elite_flask_drop, "flask"
            )
            chance = _draw_int(context.seed, "mixture.chance", 100)
            if chance < ELITE_MIXTURE_CHANCE:
                # Mesma proporção de Épica da mistura de Chefe (que usa a escala de 20%).
                await self._drop_flask(
                    s,
                    c,
                    context,
                    components,
                    penalized,
                    boss_mixture_drop,
                    "mixture",
                    chance * BOSS_MIXTURE_CHANCE // ELITE_MIXTURE_CHANCE,
                )
        elif context.category == "boss":
            await self._drop_flask(
                s, c, context, components, penalized, boss_mixture_drop, "flask"
            )

    async def _drop_flask(
        self, s, c, context, components, penalized, roll, key, chance=None
    ) -> None:
        if not vigor_keep_drop(context.seed, key, penalized):
            return
        region_key = self._travel_region(_location_label(context.local_id))
        potion_id = HEALING_POTION_BY_REGION[REGION_NAMES[region_key]]
        flask_id = roll(
            consumable_definition(potion_id).grade,
            _draw_int(context.seed, f"{key}.chance", 100) if chance is None else chance,
            _draw_int(context.seed, f"{key}.pick", 1000),
        )
        if flask_id is None:
            return
        payload = {"consumable_id": flask_id}
        if await self._deliver_consumable_to_inventory(s, c, flask_id, 1):
            await self._pending(
                s,
                c.id,
                f"activity:{context.game_activity_id}:{key}",
                "consumable",
                payload,
            )
        components.append(("consumable", flask_id, 1, payload))

    async def _drop_dungeon_key(self, s, c, seed: str, penalized: bool) -> bool:
        """3% por luta vencida no Desbravar; sem Vigor a chance cai pela metade."""
        if _draw_int(seed, "dungeon-key", 100) >= dungeon_keys.DUNGEON_KEY_DROP_PERCENT:
            return False
        if not vigor_keep_drop(seed, "dungeon-key", penalized):
            return False
        await self._deliver_material(
            s, c, dungeon_keys.DUNGEON_KEY_ITEM_ID, 1, f"dungeon-key:{seed}"
        )
        return True

    async def _drop_healing_potion(self, s, c, context, components, penalized) -> None:
        """1 Poção de Cura da Região (Escala nova v1.0.0 §2.10)."""
        if _draw_int(
            context.seed, "healing-potion", 100
        ) >= HEALING_POTION_DROP_CHANCE.get(context.category, 0) or not vigor_keep_drop(
            context.seed, "healing-potion", penalized
        ):
            return
        region_key = self._travel_region(_location_label(context.local_id))
        potion_id = HEALING_POTION_BY_REGION[REGION_NAMES[region_key]]
        payload = {"consumable_id": potion_id}
        if await self._deliver_consumable_to_inventory(s, c, potion_id, 1):
            await self._pending(
                s,
                c.id,
                f"activity:{context.game_activity_id}:healing-potion",
                "consumable",
                payload,
            )
        components.append(("consumable", potion_id, 1, payload))

    async def _settle_exploration(self, s, c, attempt, combat=None):
        already_settled = bool((attempt.progress or {}).get("settled"))
        scene = scene_fights.from_progress(attempt.progress or {})
        level_before = c.level
        await self._settle_exploration_core(s, c, attempt, combat)
        if scene is not None and combat is not None and not already_settled:
            if lines := await scene_fights.won(s, c, scene, attempt.created_at):
                progress = dict(attempt.progress or {})
                receipt = progress.get("receipt_text") or progress.get("result_text", "")
                progress["receipt_text"] = "\n".join([receipt, *lines])
                attempt.progress = progress
        if (
            not already_settled
            and attempt.category == "knowledge"
            and attempt.result_id in HABITAT_KNOWLEDGE_RESULTS
        ):
            await self._knowledge_habitat(s, c, attempt)
        if already_settled:
            return
        lines = []
        if combat is not None and (
            recovered := recover_fallen_xp(
                c, SCOPE_REGION, self._region_name_of_local(attempt.local_id)
            )
        ):
            lines.append(f"{RECOVERED_XP_PREFIX}{recovered}")
            await consolidate_character_level(s, c)
        if c.level > level_before:
            lines.append(f"{LEVEL_UP_PREFIX}{c.level}")
        if lines:
            progress = dict(attempt.progress or {})
            receipt = progress.get("receipt_text") or progress.get("result_text", "")
            progress["receipt_text"] = "\n".join([receipt, *lines])
            attempt.progress = progress

    @staticmethod
    def _vestigios_minimum_xp(c, components) -> str:
        """Vestígios na Fuligem: todo achado dá XP (2,5% do XP do nível 4)."""
        xp = _fixed_percent_xp(4, "0.025")
        c.xp += xp
        components.append(("xp", None, xp, {"reference_level": 4, "fixed_percent": "0.025"}))
        return f"✨ XP · {xp}"

    @staticmethod
    def _habitat_minimum_xp(c, attempt, extra: list[str]) -> list[str]:
        """v1.21 (pedido do Pedro): todo Conhecimento de habitat das Terras do Ocaso dá XP
        (2,5% do XP do nível de referência do Local), com ou sem Códice novo."""
        reference = TDO_HABITAT_MINIMUM_XP_REFERENCE.get(attempt.result_id)
        if reference is None:
            return extra
        xp = _fixed_percent_xp(reference, "0.025")
        c.xp += xp
        codex = [line for line in extra if line.startswith("📖 ")]
        rest = [line for line in extra if not line.startswith("📖 ")]
        return [*rest, f"✨ XP · {xp}", *codex]

    async def _knowledge_habitat(self, s, c, attempt) -> None:
        """Achado de Conhecimento: registra o habitat de uma criatura já conhecida no Códice."""
        local_id = attempt.local_id
        identifiable: list[str] = []
        without_habitat: list[str] = []
        habitat_id = f"habitat:{local_id}"
        if local_id in {ROAD, ROAD_LOCATION}:
            # A Estrada guarda o habitat com a chave curta do Códice ("habitat:estrada").
            local_id, habitat_id = "tdo.location.estrada_das_cinzas", "habitat:estrada"
        for creature_id, presentation in CREATURE_PRESENTATION.items():
            if local_id not in presentation.habitats:
                continue
            try:
                profile = creature_for(creature_id)
            except (StopIteration, KeyError):
                continue
            entry = await s.scalar(
                select(BestiaryEntry).where(
                    BestiaryEntry.character_id == c.id,
                    BestiaryEntry.creature_id == creature_id,
                )
            )
            if entry is None or c.level < profile.unlock_level:
                continue
            identifiable.append(creature_id)
            habitat = await s.scalar(
                select(BestiaryEvidence).where(
                    BestiaryEvidence.character_id == c.id,
                    BestiaryEvidence.creature_id == creature_id,
                    BestiaryEvidence.evidence_id == habitat_id,
                )
            )
            if habitat is None:
                without_habitat.append(creature_id)
        progress = dict(attempt.progress or {})
        receipt = str(progress.get("receipt_text") or progress.get("result_text") or "")
        eligible = without_habitat or identifiable
        if not eligible:
            extra = self._habitat_minimum_xp(c, attempt, [HABITAT_VAGUE_TEXT])
        else:
            chosen = eligible[_draw_int(attempt.seed, "habitat", len(eligible))]
            name = creature_for(chosen).name
            added = False
            if chosen in without_habitat:
                entry = await s.scalar(
                    select(BestiaryEntry)
                    .where(
                        BestiaryEntry.character_id == c.id,
                        BestiaryEntry.creature_id == chosen,
                    )
                    .with_for_update()
                )
                if entry is not None:
                    added = await self._add_bestiary_evidence(
                        s, entry, c.id, chosen, habitat_id, "habitat", 3
                    )
            context = f"Os sinais combinam com {name}, que costuma frequentar este lugar."
            extra = (
                [context, "📖 <code>Códice Atualizado</code>"]
                if added
                else [f"{context} {HABITAT_KNOWN_TEXT}"]
            )
            extra = self._habitat_minimum_xp(c, attempt, extra)
            if added:
                event = await s.scalar(
                    select(RewardEvent).where(
                        RewardEvent.character_id == c.id,
                        RewardEvent.source_id == f"explore:{attempt.id}",
                    )
                )
                if event is not None:
                    s.add(
                        RewardComponent(
                            reward_event_id=event.id,
                            kind="bestiary_habitat",
                            item_id=chosen,
                            quantity=3,
                            payload={},
                        )
                    )
        progress["receipt_text"] = "\n\n".join([receipt, *extra] if receipt else extra)
        attempt.progress = progress
        await consolidate_character_level(s, c)

    async def _settle_exploration_core(self, s, c, attempt, combat=None):
        if (attempt.progress or {}).get("settled"):
            return
        # O Despertar dos Flagelos §4.2: Desbravar concluído +1, uma vez por tentativa.
        await record_contribution(s, c, "desbravar", f"desbravar:{attempt.id}")
        await reconcile_character_vigor(s, c)
        if is_chronicle_result(attempt.result_id):
            await settle_desbravar(s, c, attempt, datetime.now(UTC))
            return
        base_text = (attempt.progress or {}).get("result_text", "")
        if combat is not None:
            # v1.26: a linha de dano causado não aparece mais no resultado.
            pass
        if attempt.local_id in {
            ALTOS_ESCARPA_LOCATION,
            ALTOS_PONTES_LOCATION,
            ALTOS_PEDREIRAS_LOCATION,
            ALTOS_BASTILHA_LOCATION,
        }:
            await self._settle_altos_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id == CONFINS_MARCHA_LOCATION:
            await self._settle_confins_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id == CONFINS_ESTRADAS_AUSENTES_LOCATION:
            await self._settle_confins_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id == CONFINS_FRATURAS_LIMIAR_LOCATION:
            await self._settle_confins_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id == CONFINS_NO_CENTRAL_LOCATION:
            await self._settle_confins_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id == CHARNECA_LOCATION:
            await self._settle_charneca_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id == BOSQUE_LOCATION:
            await self._settle_bosque_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id == RUINS_LOCATION:
            await self._settle_ruins_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id in {
            NARETH_CAMPINAS_LOCATION,
            NARETH_CANAIS_LOCATION,
            NARETH_CAMPOS_LOCATION,
            NARETH_OBSERVATORIO_LOCATION,
        }:
            await self._settle_nareth_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id in {VARZEAS_DIQUES_LOCATION, VARZEAS_BREJOS_LOCATION, VARZEAS_HORTOS_LOCATION, VARZEAS_GALERIAS_LOCATION}:
            await self._settle_varzeas_exploration(s, c, attempt, base_text)
            return
        if attempt.local_id in {
            VDE_GARGANTA_LOCATION,
            VDE_MATA_LOCATION,
            VDE_BAIXIOS_LOCATION,
            VDE_CLAUSTRO_LOCATION,
        }:
            await self._settle_vde_exploration(s, c, attempt, base_text)
            return
        if attempt.category == "combat" and attempt.activity_id is not None:
            context = await s.scalar(
                select(HuntContext).where(HuntContext.game_activity_id == attempt.activity_id)
            )
            if context is not None:
                source_id = f"explore:{attempt.id}"
                event = await s.scalar(
                    select(RewardEvent)
                    .where(
                        RewardEvent.character_id == c.id,
                        RewardEvent.source_id == source_id,
                    )
                    .with_for_update()
                )
                if event is not None:
                    return
                event = RewardEvent(character_id=c.id, source_id=source_id)
                s.add(event)
                await s.flush()
                factor = Decimal(1) if c.vigor >= VIGOR_COST_PER_ACTION else VIGOR_XP_PENALTY_FACTOR
                xp = enemy_xp(
                    context.enemy_level,
                    context.category,
                    factor,
                    player_level=c.level,
                    legacy_factor=legacy_xp_factor(c.legacy_level),
                )
                creature_rarity = await self._activity_rarity(s, context.game_activity_id)
                xp = scale_reward_by_rarity(xp, creature_rarity)
                c.xp += xp
                components = [("xp", None, xp, {})]
                receipt_lines = [base_text, f"✨ XP · {xp}"]
                penalized = not spend_action_vigor(c)
                # Exploration combat pays the normal repeatable currency
                # coefficient, independently of the full Hunt reward.
                crowns_award = ceil_crowns(EXPLORATION_COMBAT_CROWNS, context.enemy_level)
                crowns_award = vigor_scaled(crowns_award, penalized)
                crowns_award = scale_reward_by_rarity(crowns_award, creature_rarity)
                c.crowns += crowns_award
                components.append(("crowns", None, crowns_award, {}))
                receipt_lines.append(f"🪙 Coroas · {crowns_award}")
                pool = (
                    ("material.tdo.ferro_de_fuligem", 30),
                    ("material.tdo.couro_escoriado", 30),
                    ("material.tdo.erva_cinzenta", 20),
                    ("material.tdo.residuo_ocaso", 20),
                )
                units = 1 + (
                    1 if _draw_int(attempt.seed, "exploration-material-extra", 100) < 20 else 0
                )
                for ordinal in range(vigor_units(units, attempt.seed, penalized)):
                    material = weighted_choice(
                        f"{attempt.seed}:exploration-material:{ordinal}", pool
                    )
                    components.append(("material", material, 1, {"material_id": material}))
                    receipt_lines.append(f"📦 {MATERIAL_LABELS.get(material, material)} · 1")
                    await self._deliver_material(
                        s, c, material, 1, f"explore:{attempt.id}:material:{ordinal}"
                    )
                await self._exploration_combat_loot(
                    s, c, attempt, context, components, receipt_lines, penalized
                )
                if await self._drop_dungeon_key(s, c, attempt.seed, penalized):
                    components.append(("dungeon_key", None, 1, {}))
                    receipt_lines.append("🗝 Chave da Masmorra · 1")
                bestiary_update = await self._bestiary(s, c.id, context.creature_id, victory=True)
                if bestiary_update is not None:
                    components.append(("bestiary", context.creature_id, 1, bestiary_update))
                    receipt_lines.append(
                        "📖 <code>Códice Atualizado</code>"
                    )
                for kind, item_id, quantity, payload in components:
                    s.add(
                        RewardComponent(
                            reward_event_id=event.id,
                            kind=kind,
                            item_id=item_id,
                            quantity=quantity,
                            payload=payload,
                        )
                    )
                attempt.progress = {
                    **(attempt.progress or {}),
                    "receipt_text": "\n\n".join(receipt_lines),
                    "settled": True,
                }
                attempt.completed_at = attempt.completed_at or datetime.now(UTC)
                await consolidate_character_level(s, c)
            return
        if attempt.category == "resource":
            receipt_lines = [base_text]
            penalized = not spend_action_vigor(c)
            crowns_award = ceil_crowns(Decimal("0.10"), c.level)
            crowns_award = vigor_scaled(crowns_award, penalized)
            c.crowns += crowns_award
            receipt_lines.append(f"🪙 Coroas · {crowns_award}")
            material_ids = {
                "ferro": "material.tdo.ferro_de_fuligem",
                "couro": "material.tdo.couro_escoriado",
                "erva": "material.tdo.erva_cinzenta",
                "residuo": "material.tdo.residuo_ocaso",
            }
            material = material_ids.get(attempt.result_id.rsplit(".", 1)[-1])
            if material:
                receipt_lines.append(f"📦 {MATERIAL_LABELS.get(material, material)} · 1")
                if vigor_keep_drop(attempt.seed, "resource", penalized):
                    await self._deliver_material(
                        s, c, material, 1, f"explore:{attempt.id}:resource"
                    )
                else:
                    _drop_material_entries([], receipt_lines)
            attempt.progress = {
                **(attempt.progress or {}),
                "receipt_text": "\n\n".join(receipt_lines),
                "settled": True,
            }
            attempt.completed_at = attempt.completed_at or datetime.now(UTC)
            await consolidate_character_level(s, c)
            return
        receipt_lines = [base_text]
        if attempt.result_id == "explore.tdo.estrada.marco_viajantes":
            c.xp += MARCO_VIAJANTES_XP
            entry_new = await self._ensure(
                s, CodexEntry, character_id=c.id, entry_id="codex.location.estrada_das_cinzas"
            )
            fragment_new = await self._ensure(
                s,
                CodexFragment,
                character_id=c.id,
                entry_id="codex.location.estrada_das_cinzas",
                fragment_id="codex.fragment.estrada.memoria_viajantes",
            )
            receipt_lines.append(f"✨ XP · {MARCO_VIAJANTES_XP}")
            if entry_new or fragment_new:
                receipt_lines.append("📖 Códice/Trecho novo")
        elif attempt.result_id == "explore.tdo.estrada.luzes":
            c.xp += LUZES_NA_ESTRADA_XP
            entry_new = await self._ensure(
                s, CodexEntry, character_id=c.id, entry_id="codex.location.estrada_das_cinzas"
            )
            fragment_new = await self._ensure(
                s,
                CodexFragment,
                character_id=c.id,
                entry_id="codex.location.estrada_das_cinzas",
                fragment_id="codex.fragment.estrada.luzes_na_estrada",
            )
            receipt_lines.append(f"✨ XP · {LUZES_NA_ESTRADA_XP}")
            if entry_new or fragment_new:
                receipt_lines.append("📖 Códice/Trecho novo")
        elif attempt.result_id == "explore.tdo.estrada.rastros_cinereos":
            identifiable = []
            without_habitat = []
            for creature in ("dog_cinereo", "corvo_fuligem", "peregrino_calcinado"):
                profile = creature_for(creature)
                entry = await s.scalar(
                    select(BestiaryEntry).where(
                        BestiaryEntry.character_id == c.id, BestiaryEntry.creature_id == creature
                    )
                )
                habitat = await s.scalar(
                    select(BestiaryEvidence).where(
                        BestiaryEvidence.character_id == c.id,
                        BestiaryEvidence.creature_id == creature,
                        BestiaryEvidence.evidence_id == "habitat:estrada",
                    )
                )
                if c.level >= profile.unlock_level and entry is not None:
                    identifiable.append(creature)
                    if habitat is None:
                        without_habitat.append(creature)
            eligible = without_habitat or identifiable
            added_habitat = False
            if eligible:
                chosen = eligible[_draw_int(attempt.seed, "habitat", len(eligible))]
                entry = await s.scalar(
                    select(BestiaryEntry)
                    .where(BestiaryEntry.character_id == c.id, BestiaryEntry.creature_id == chosen)
                    .with_for_update()
                )
                if entry is not None:
                    if chosen in without_habitat:
                        added_habitat = await self._add_bestiary_evidence(
                            s, entry, c.id, chosen, "habitat:estrada", "habitat", 3
                        )
                    context_text = RASTROS_CONTEXT_TEXT[chosen]
                    attempt.progress = {
                        **(attempt.progress or {}),
                        "context_creature_id": chosen,
                        "context_materialized": True,
                        "result_text": f"{base_text}\n\n{context_text}",
                    }
                    receipt_lines[0] = attempt.progress["result_text"]
            # v1.21 (pedido do Pedro, 2026-12-16): todo Conhecimento dá XP (2,5%, o mesmo
            # percentual das descobertas menores), achando algo novo ou não.
            xp = _fixed_percent_xp(10, "0.025")
            c.xp += xp
            receipt_lines.append(f"✨ XP · {xp}")
            if added_habitat:
                receipt_lines.append("📖 <code>Códice Atualizado</code>")
        attempt.progress = {
            **(attempt.progress or {}),
            "receipt_text": "\n\n".join(receipt_lines),
            "settled": True,
        }
        attempt.completed_at = attempt.completed_at or datetime.now(UTC)
        await consolidate_character_level(s, c)

    async def _settle_vde_exploration(self, s, c, attempt, base_text: str) -> None:
        """Settle VDE Desbravar without requiring Hunt/Round creature drops.

        Regional resource outcomes name their own material. Exploration combat
        retains its normal XP, crown, and Bestiary effects, but does not invent
        a creature-to-material mapping absent from the regional source.
        """
        source_id = f"explore:{attempt.id}"
        existing = await s.scalar(
            select(RewardEvent)
            .where(
                RewardEvent.character_id == c.id,
                RewardEvent.source_id == source_id,
            )
            .with_for_update()
        )
        if existing is not None:
            return
        event = RewardEvent(character_id=c.id, source_id=source_id)
        s.add(event)
        await s.flush()
        components: list[tuple[str, str | None, int, dict]] = []
        lines = [base_text]
        should_consolidate = False

        if attempt.category == "combat" and attempt.activity_id is not None:
            context = await s.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == attempt.activity_id)
                .with_for_update()
            )
            if context is None:
                raise RuntimeError("Vales exploration combat is missing HuntContext")
            enough = c.vigor >= VIGOR_COST_PER_ACTION
            xp = enemy_xp(
                context.enemy_level,
                context.category,
                Decimal(1) if enough else VIGOR_XP_PENALTY_FACTOR,
                player_level=c.level,
                legacy_factor=legacy_xp_factor(c.legacy_level),
            )
            creature_rarity = await self._activity_rarity(s, context.game_activity_id)
            xp = scale_reward_by_rarity(xp, creature_rarity)
            c.xp += xp
            components.append(("xp", None, xp, {}))
            lines.append(f"✨ XP · {xp}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(EXPLORATION_COMBAT_CROWNS, context.enemy_level)
            award = vigor_scaled(award, penalized)
            award = scale_reward_by_rarity(award, creature_rarity)
            c.crowns += award
            components.append(("crowns", None, award, {}))
            lines.append(f"🪙 Coroas · {award}")
            await self._exploration_combat_loot(
                s, c, attempt, context, components, lines, penalized, basics=True
            )
            bestiary = await self._bestiary(
                s,
                c.id,
                context.creature_id,
                victory=True,
                elite=context.category == "elite",
                observation_category=context.category,
            )
            if bestiary is not None:
                components.append(("bestiary", context.creature_id, 1, bestiary))
                lines.append(
                    "📖 <code>Códice Atualizado</code>"
                )
            should_consolidate = True

        elif attempt.category == "resource":
            material_id = VDE_EXPLORATION_RESOURCE_MATERIALS.get(attempt.result_id)
            if material_id is None:
                raise RuntimeError(
                    f"unknown Vales exploration resource result {attempt.result_id!r}"
                )
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(Decimal("0.10"), c.level)
            award = vigor_scaled(award, penalized)
            c.crowns += award
            components.extend(
                (
                    ("crowns", None, award, {}),
                    ("material", material_id, 1, {"material_id": material_id}),
                )
            )
            lines.extend(
                (f"🪙 Coroas · {award}", f"📦 {MATERIAL_LABELS[material_id]} · 1")
            )
            if vigor_keep_drop(attempt.seed, "resource", penalized):
                await self._deliver_material(
                    s, c, material_id, 1, f"explore:{attempt.id}:resource"
                )
            else:
                _drop_material_entries(components, lines)

        else:
            xp = VDE_EXPLORATION_UNIQUE_XP.get(attempt.result_id, 0)
            if xp:
                c.xp += xp
                components.append(("xp", None, xp, {}))
                lines.append(f"✨ XP · {xp}")
                should_consolidate = True
            if attempt.result_id == "explore.vde.mata.braseiro_das_copas":
                xp = await self._first_brazier_xp(s, c, VDE_MATA_BRAZIER)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(s, Brazier, character_id=c.id, brazier_id=VDE_MATA_BRAZIER)
                await self._ensure(
                    s, LocationDiscovery, character_id=c.id, location_id=VDE_MATA_LOCATION
                )
                components.append(("brazier", VDE_MATA_BRAZIER, 1, {}))
            elif attempt.result_id == "explore.vde.baixios.braseiro_turfa_fria":
                xp = await self._first_brazier_xp(s, c, VDE_BAIXIOS_BRAZIER)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(s, Brazier, character_id=c.id, brazier_id=VDE_BAIXIOS_BRAZIER)
                await self._ensure(
                    s, LocationDiscovery, character_id=c.id, location_id=VDE_BAIXIOS_LOCATION
                )
                components.append(("brazier", VDE_BAIXIOS_BRAZIER, 1, {}))
            elif attempt.result_id == "explore.vde.claustro.braseiro_pedras_enlacadas":
                xp = await self._first_brazier_xp(s, c, VDE_CLAUSTRO_BRAZIER)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(s, Brazier, character_id=c.id, brazier_id=VDE_CLAUSTRO_BRAZIER)
                await self._ensure(
                    s, LocationDiscovery, character_id=c.id, location_id=VDE_CLAUSTRO_LOCATION
                )
                components.append(("brazier", VDE_CLAUSTRO_BRAZIER, 1, {}))
            elif attempt.result_id == "explore.vde.claustro.entrada_santuario_no_antigo":
                await self._ensure(s, Unlock, character_id=c.id, unlock_id=VDE_SANCTUARY_UNLOCK)
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.mystery.o_no_antigo")
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id="codex.mystery.o_no_antigo",
                    fragment_id="codex.fragment.no_antigo.entrada_santuario_descoberta",
                )
                from asterion.application.vde_feats import reconcile_vde_feats

                await reconcile_vde_feats(s, c)
            elif attempt.result_id == "explore.vde.mata.entrada_fosso_raizes":
                if await self._ensure(
                    s, Unlock, character_id=c.id, unlock_id=FOSSO_DISCOVERY_UNLOCK
                ):
                    components.append(("unlock", FOSSO_DISCOVERY_UNLOCK, 1, {}))
                await self._ensure(
                    s,
                    CodexEntry,
                    character_id=c.id,
                    entry_id="codex.location.fosso_das_raizes",
                )
                from asterion.application.vde_feats import reconcile_vde_feats

                await reconcile_vde_feats(s, c)

        for kind, item_id, quantity, payload in components:
            s.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind=kind,
                    item_id=item_id,
                    quantity=quantity,
                    payload=payload,
                )
            )
        attempt.progress = {
            **(attempt.progress or {}),
            "receipt_text": "\n\n".join(lines),
            "settled": True,
        }
        attempt.completed_at = attempt.completed_at or datetime.now(UTC)
        if should_consolidate:
            await consolidate_character_level(s, c)

    async def _settle_nareth_exploration(self, s, c, attempt, base_text: str) -> None:
        """Settle the authored Campinas outcomes without inventing creature drops."""
        source_id = f"explore:{attempt.id}"
        existing = await s.scalar(
            select(RewardEvent)
            .where(RewardEvent.character_id == c.id, RewardEvent.source_id == source_id)
            .with_for_update()
        )
        if existing is not None:
            return
        event = RewardEvent(character_id=c.id, source_id=source_id)
        s.add(event)
        await s.flush()
        components: list[tuple[str, str | None, int, dict]] = []
        lines = [base_text]
        should_consolidate = False

        if attempt.category == "combat" and attempt.activity_id is not None:
            context = await s.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == attempt.activity_id)
                .with_for_update()
            )
            if context is None:
                raise RuntimeError("Nareth exploration combat is missing HuntContext")
            enough = c.vigor >= VIGOR_COST_PER_ACTION
            xp = enemy_xp(
                context.enemy_level,
                context.category,
                Decimal(1) if enough else VIGOR_XP_PENALTY_FACTOR,
                player_level=c.level,
                legacy_factor=legacy_xp_factor(c.legacy_level),
            )
            creature_rarity = await self._activity_rarity(s, context.game_activity_id)
            xp = scale_reward_by_rarity(xp, creature_rarity)
            c.xp += xp
            components.append(("xp", None, xp, {}))
            lines.append(f"✨ XP · {xp}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(EXPLORATION_COMBAT_CROWNS, context.enemy_level)
            award = vigor_scaled(award, penalized)
            award = scale_reward_by_rarity(award, creature_rarity)
            c.crowns += award
            components.append(("crowns", None, award, {}))
            lines.append(f"🪙 Coroas · {award}")
            await self._exploration_combat_loot(
                s, c, attempt, context, components, lines, penalized, basics=True
            )
            bestiary = await self._bestiary(
                s,
                c.id,
                context.creature_id,
                victory=True,
                elite=context.category == "elite",
                observation_category=context.category,
            )
            if bestiary is not None:
                components.append(("bestiary", context.creature_id, 1, bestiary))
                lines.append("📖 <code>Códice Atualizado</code>")
            should_consolidate = True
        elif attempt.category == "resource":
            material_id = NARETH_EXPLORATION_RESOURCE_MATERIALS.get(attempt.result_id)
            if material_id is None:
                raise RuntimeError(f"unknown Nareth exploration resource {attempt.result_id!r}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(Decimal("0.10"), c.level)
            award = vigor_scaled(award, penalized)
            c.crowns += award
            components.extend(
                (
                    ("crowns", None, award, {}),
                    ("material", material_id, 1, {"material_id": material_id}),
                )
            )
            lines.extend((f"🪙 Coroas · {award}", f"📦 {MATERIAL_LABELS[material_id]} · 1"))
            if vigor_keep_drop(attempt.seed, "resource", penalized):
                await self._deliver_material(s, c, material_id, 1, f"explore:{attempt.id}:resource")
            else:
                _drop_material_entries(components, lines)
        else:
            xp = NARETH_EXPLORATION_UNIQUE_XP.get(attempt.result_id, 0)
            if xp:
                c.xp += xp
                components.append(("xp", None, xp, {}))
                lines.append(f"✨ XP · {xp}")
                should_consolidate = True
            if attempt.result_id == "explore.nareth.campinas.marco_primeiro_meridiano":
                await self._ensure(
                    s,
                    CodexEntry,
                    character_id=c.id,
                    entry_id="codex.location.campinas_do_meridiano",
                )
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id="codex.location.campinas_do_meridiano",
                    fragment_id="codex.fragment.nareth.campinas.meridian_marker",
                )
            elif attempt.result_id == "explore.nareth.campinas.duas_medidas_mesma_estrada":
                await self._ensure(
                    s, CodexEntry, character_id=c.id, entry_id="codex.route.rotas_de_nareth"
                )
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id="codex.route.rotas_de_nareth",
                    fragment_id="codex.fragment.nareth.campinas.divergent_measures",
                )
            elif attempt.result_id == "explore.nareth.canais.braseiro_canal_alto":
                xp = await self._first_brazier_xp(s, c, NARETH_BRAZIER_CANAIS)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(s, Brazier, character_id=c.id, brazier_id=NARETH_BRAZIER_CANAIS)
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=NARETH_CANAIS_LOCATION)
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.location.canais_secos")
                await self._ensure(s, CodexFragment, character_id=c.id, entry_id="codex.location.canais_secos", fragment_id="codex.fragment.nareth.canais.brazier")
                components.append(("brazier", NARETH_BRAZIER_CANAIS, 1, {}))
            elif attempt.result_id == "explore.nareth.canais.entrada_galerias_meridiano":
                await self._ensure(s, Unlock, character_id=c.id, unlock_id="dungeon.nareth.galerias_meridiano")
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.location.galerias_do_meridiano")
                await self._ensure(s, CodexFragment, character_id=c.id, entry_id="codex.location.galerias_do_meridiano", fragment_id="codex.fragment.nareth.galerias.entry")
            elif attempt.result_id == "explore.nareth.canais.comporta_sem_agua":
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.history.rede_de_medicao")
                await self._ensure(s, CodexFragment, character_id=c.id, entry_id="codex.history.rede_de_medicao", fragment_id="codex.fragment.nareth.canais.measurement_gate")
            elif attempt.result_id == "explore.nareth.campos.braseiro_linha_quebrada":
                xp = await self._first_brazier_xp(s, c, NARETH_BRAZIER_CAMPOS)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(s, Brazier, character_id=c.id, brazier_id=NARETH_BRAZIER_CAMPOS)
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=NARETH_CAMPOS_LOCATION)
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.location.campos_invertidos")
                await self._ensure(s, CodexFragment, character_id=c.id, entry_id="codex.location.campos_invertidos", fragment_id="codex.fragment.nareth.campos.brazier")
                components.append(("brazier", NARETH_BRAZIER_CAMPOS, 1, {}))
            elif attempt.result_id == "explore.nareth.campos.linha_que_nao_fecha":
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.mystery.linha_que_nao_fecha")
                await self._ensure(s, CodexFragment, character_id=c.id, entry_id="codex.mystery.linha_que_nao_fecha", fragment_id="codex.fragment.nareth.campos.line_does_not_close")
            elif attempt.result_id == "explore.nareth.observatorio.braseiro_do_eixo":
                xp = await self._first_brazier_xp(s, c, NARETH_BRAZIER_OBSERVATORIO)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(s, Brazier, character_id=c.id, brazier_id=NARETH_BRAZIER_OBSERVATORIO)
                await self._ensure(s, LocationDiscovery, character_id=c.id, location_id=NARETH_OBSERVATORIO_LOCATION)
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.location.observatorio_do_eixo")
                await self._ensure(s, CodexFragment, character_id=c.id, entry_id="codex.location.observatorio_do_eixo", fragment_id="codex.fragment.nareth.observatory.brazier")
                components.append(("brazier", NARETH_BRAZIER_OBSERVATORIO, 1, {}))
            elif attempt.result_id == "explore.nareth.observatorio.entrada_observatorio_afundado":
                await self._ensure(s, Unlock, character_id=c.id, unlock_id="dungeon.nareth.observatorio_afundado")
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.location.observatorio_afundado")
                await self._ensure(s, CodexFragment, character_id=c.id, entry_id="codex.location.observatorio_afundado", fragment_id="codex.fragment.nareth.observatory.submerged_entry")
            elif attempt.result_id == "explore.nareth.observatorio.prumo_fora_do_centro":
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.mystery.o_eixo")
                await self._ensure(s, CodexFragment, character_id=c.id, entry_id="codex.mystery.o_eixo", fragment_id="codex.fragment.nareth.observatory.off_center_plumb")

        for kind, item_id, quantity, payload in components:
            s.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind=kind,
                    item_id=item_id,
                    quantity=quantity,
                    payload=payload,
                )
            )
        attempt.progress = {**(attempt.progress or {}), "receipt_text": "\n\n".join(lines), "settled": True}
        attempt.completed_at = attempt.completed_at or datetime.now(UTC)
        if should_consolidate:
            await consolidate_character_level(s, c)

    async def _settle_varzeas_exploration(self, s, c, attempt, base_text: str) -> None:
        """Settle published Várzeas exploration outcomes with the shared road economy."""
        source_id = f"explore:{attempt.id}"
        existing = await s.scalar(
            select(RewardEvent)
            .where(RewardEvent.character_id == c.id, RewardEvent.source_id == source_id)
            .with_for_update()
        )
        if existing is not None:
            return
        event = RewardEvent(character_id=c.id, source_id=source_id)
        s.add(event)
        await s.flush()
        components: list[tuple[str, str | None, int, dict]] = []
        lines = [base_text]
        should_consolidate = False

        if attempt.category == "combat" and attempt.activity_id is not None:
            context = await s.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == attempt.activity_id)
                .with_for_update()
            )
            if context is None:
                raise RuntimeError("Varzeas exploration combat is missing HuntContext")
            enough = c.vigor >= VIGOR_COST_PER_ACTION
            xp = enemy_xp(
                context.enemy_level,
                context.category,
                Decimal(1) if enough else VIGOR_XP_PENALTY_FACTOR,
                player_level=c.level,
                legacy_factor=legacy_xp_factor(c.legacy_level),
            )
            creature_rarity = await self._activity_rarity(s, context.game_activity_id)
            xp = scale_reward_by_rarity(xp, creature_rarity)
            c.xp += xp
            components.append(("xp", None, xp, {}))
            lines.append(f"✨ XP · {xp}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(EXPLORATION_COMBAT_CROWNS, context.enemy_level)
            award = vigor_scaled(award, penalized)
            award = scale_reward_by_rarity(award, creature_rarity)
            c.crowns += award
            components.append(("crowns", None, award, {}))
            lines.append(f"🪙 Coroas · {award}")
            await self._exploration_combat_loot(
                s, c, attempt, context, components, lines, penalized, basics=True
            )
            bestiary = await self._bestiary(
                s,
                c.id,
                context.creature_id,
                victory=True,
                elite=context.category == "elite",
                observation_category=context.category,
            )
            if bestiary is not None:
                components.append(("bestiary", context.creature_id, 1, bestiary))
                lines.append("📖 <code>Códice Atualizado</code>")
            should_consolidate = True
        elif attempt.category == "resource":
            material_id = VARZEAS_EXPLORATION_RESOURCE_MATERIALS.get(attempt.result_id)
            if material_id is None:
                raise RuntimeError(f"unknown Varzeas exploration resource {attempt.result_id!r}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(Decimal("0.10"), c.level)
            award = vigor_scaled(award, penalized)
            c.crowns += award
            components.extend(
                (("crowns", None, award, {}), ("material", material_id, 1, {"material_id": material_id}))
            )
            lines.extend((f"🪙 Coroas · {award}", f"📦 {MATERIAL_LABELS[material_id]} · 1"))
            if vigor_keep_drop(attempt.seed, "resource", penalized):
                await self._deliver_material(s, c, material_id, 1, f"explore:{attempt.id}:resource")
            else:
                _drop_material_entries(components, lines)
        else:
            xp = VARZEAS_EXPLORATION_UNIQUE_XP.get(attempt.result_id, 0)
            if (
                attempt.result_id == "explore.varzeas.galerias.braseiro_valvulas"
                and await s.scalar(
                    select(Brazier.id).where(
                        Brazier.character_id == c.id,
                        Brazier.brazier_id == VARZEAS_GALERIAS_BRAZIER,
                    )
                )
            ):
                # P22 and Desbravar share this one canonical discovery reward.
                xp = 0
            if xp:
                c.xp += xp
                components.append(("xp", None, xp, {}))
                lines.append(f"✨ XP · {xp}")
                should_consolidate = True
            if attempt.result_id == "explore.varzeas.diques.comporta_primeiro_dique":
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id="codex.location.diques_rubros")
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id="codex.location.diques_rubros",
                    fragment_id="codex.fragment.varzeas.diques.comporta_primeiro_dique",
                )
            elif attempt.local_id == VARZEAS_BREJOS_LOCATION:
                await self._ensure(
                    s,
                    CodexEntry,
                    character_id=c.id,
                    entry_id="codex.location.brejos_do_pulso",
                )
                if attempt.result_id == "explore.varzeas.brejos.braseiro_juncos_baixos":
                    xp = await self._first_brazier_xp(s, c, VARZEAS_BREJOS_BRAZIER)
                    if xp:
                        components.append(("xp", None, xp, {"first_brazier": True}))
                        lines.append(f"✨ XP · {xp}")
                        should_consolidate = True
                    await self._ensure(s, Brazier, character_id=c.id, brazier_id=VARZEAS_BREJOS_BRAZIER)
                    await self._ensure(
                        s,
                        CodexFragment,
                        character_id=c.id,
                        entry_id="codex.location.brejos_do_pulso",
                        fragment_id="codex.fragment.varzeas.brejos.braseiro_juncos_baixos",
                    )
                elif attempt.result_id == "explore.varzeas.brejos.entrada_enfermaria_afundada":
                    await self._ensure(
                        s,
                        Unlock,
                        character_id=c.id,
                        unlock_id="dungeon.varzeas.enfermaria_afundada.discovered",
                    )
                    await self._ensure(
                        s,
                        CodexFragment,
                        character_id=c.id,
                        entry_id="codex.location.brejos_do_pulso",
                        fragment_id="codex.fragment.varzeas.brejos.entrada_enfermaria_afundada",
                    )
                elif attempt.result_id == "explore.varzeas.brejos.pulso_de_pressao":
                    await self._ensure(
                        s,
                        CodexEntry,
                        character_id=c.id,
                        entry_id="codex.mystery.pulso_sob_a_lama",
                    )
                    await self._ensure(
                        s,
                        CodexFragment,
                        character_id=c.id,
                        entry_id="codex.mystery.pulso_sob_a_lama",
                        fragment_id="codex.fragment.varzeas.brejos.pulso_de_pressao",
                    )
            elif attempt.local_id == VARZEAS_HORTOS_LOCATION:
                entry_id = "codex.location.hortos_hemaris"
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                fragment_id = {
                    "explore.varzeas.hortos.braseiro_horto_seco": "codex.fragment.varzeas.hortos.braseiro_horto_seco",
                    "explore.varzeas.hortos.estufa_restituicao": (
                        "codex.fragment.varzeas.hortos.estufa_therapeutic"
                        if await s.scalar(
                            select(CodexEntry.id).where(
                                CodexEntry.character_id == c.id,
                                CodexEntry.entry_id
                                == "codex.history.projeto_hemaris_registro_inicial",
                            )
                        )
                        else "codex.fragment.varzeas.hortos.estufa_technical"
                    ),
                    "explore.varzeas.hortos.canteiro_dupla_funcao": "codex.fragment.varzeas.hortos.canteiro_dupla_funcao",
                }.get(attempt.result_id)
                if attempt.result_id == "explore.varzeas.hortos.braseiro_horto_seco":
                    xp = await self._first_brazier_xp(s, c, VARZEAS_HORTOS_BRAZIER)
                    if xp:
                        components.append(("xp", None, xp, {"first_brazier": True}))
                        lines.append(f"✨ XP · {xp}")
                        should_consolidate = True
                    await self._ensure(s, Brazier, character_id=c.id, brazier_id=VARZEAS_HORTOS_BRAZIER)
                if fragment_id is not None:
                    await self._ensure(
                        s,
                        CodexFragment,
                        character_id=c.id,
                        entry_id=entry_id,
                        fragment_id=fragment_id,
                    )
            elif attempt.local_id == VARZEAS_GALERIAS_LOCATION:
                entry_id = "codex.location.galerias_transferencia"
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                if attempt.result_id == "explore.varzeas.galerias.braseiro_valvulas":
                    xp = await self._first_brazier_xp(s, c, VARZEAS_GALERIAS_BRAZIER)
                    if xp:
                        components.append(("xp", None, xp, {"first_brazier": True}))
                        lines.append(f"✨ XP · {xp}")
                        should_consolidate = True
                    await self._ensure(s, Brazier, character_id=c.id, brazier_id=VARZEAS_GALERIAS_BRAZIER)
                    fragment_id = "codex.fragment.varzeas.galerias.braseiro_valvulas"
                elif attempt.result_id == "explore.varzeas.galerias.entrada_cisterna_transferencia":
                    await self._ensure(
                        s,
                        Unlock,
                        character_id=c.id,
                        unlock_id="dungeon.varzeas.cisterna_transferencia.discovered",
                    )
                    await self._ensure(
                        s,
                        CodexEntry,
                        character_id=c.id,
                        entry_id="codex.location.cisterna_transferencia",
                    )
                    fragment_id = "codex.fragment.varzeas.galerias.entrada_cisterna"
                elif attempt.result_id == "explore.varzeas.galerias.linha_retorno":
                    fragment_id = "codex.fragment.varzeas.galerias.linha_retorno"
                else:
                    fragment_id = None
                if fragment_id is not None:
                    await self._ensure(
                        s,
                        CodexFragment,
                        character_id=c.id,
                        entry_id=(
                            "codex.location.cisterna_transferencia"
                            if attempt.result_id == "explore.varzeas.galerias.entrada_cisterna_transferencia"
                            else entry_id
                        ),
                        fragment_id=fragment_id,
                    )

        for kind, item_id, quantity, payload in components:
            s.add(RewardComponent(reward_event_id=event.id, kind=kind, item_id=item_id, quantity=quantity, payload=payload))
        attempt.progress = {**(attempt.progress or {}), "receipt_text": "\n\n".join(lines), "settled": True}
        attempt.completed_at = attempt.completed_at or datetime.now(UTC)
        if should_consolidate:
            await consolidate_character_level(s, c)
        from asterion.application.varzeas_feats import reconcile_varzeas_feats

        await reconcile_varzeas_feats(s, c)

    async def _settle_altos_exploration(self, s, c, attempt, base_text: str) -> None:
        """Settle Escarpa exploration with the global economy and published outcomes."""
        source_id = f"explore:{attempt.id}"
        existing = await s.scalar(
            select(RewardEvent)
            .where(
                RewardEvent.character_id == c.id,
                RewardEvent.source_id == source_id,
            )
            .with_for_update()
        )
        if existing is not None:
            return
        event = RewardEvent(character_id=c.id, source_id=source_id)
        s.add(event)
        await s.flush()
        components: list[tuple[str, str | None, int, dict]] = []
        lines = [base_text]
        should_consolidate = False

        if attempt.category == "combat" and attempt.activity_id is not None:
            context = await s.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == attempt.activity_id)
                .with_for_update()
            )
            if context is None:
                raise RuntimeError("Altos exploration combat is missing HuntContext")
            enough = c.vigor >= VIGOR_COST_PER_ACTION
            xp = enemy_xp(
                context.enemy_level,
                context.category,
                Decimal(1) if enough else VIGOR_XP_PENALTY_FACTOR,
                player_level=c.level,
                legacy_factor=legacy_xp_factor(c.legacy_level),
            )
            creature_rarity = await self._activity_rarity(s, context.game_activity_id)
            xp = scale_reward_by_rarity(xp, creature_rarity)
            c.xp += xp
            components.append(("xp", None, xp, {}))
            lines.append(f"✨ XP · {xp}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(EXPLORATION_COMBAT_CROWNS, context.enemy_level)
            award = vigor_scaled(award, penalized)
            award = scale_reward_by_rarity(award, creature_rarity)
            c.crowns += award
            components.append(("crowns", None, award, {}))
            lines.append(f"🪙 Coroas · {award}")
            await self._exploration_combat_loot(
                s, c, attempt, context, components, lines, penalized, basics=True
            )
            bestiary = await self._bestiary(
                s,
                c.id,
                context.creature_id,
                victory=True,
                elite=context.category == "elite",
                observation_category=context.category,
            )
            if bestiary is not None:
                components.append(("bestiary", context.creature_id, 1, bestiary))
                lines.append(
                    "📖 <code>Códice Atualizado</code>"
                )
            should_consolidate = True
        elif attempt.category == "resource":
            material_id = ALTOS_EXPLORATION_RESOURCE_MATERIALS.get(attempt.result_id)
            if material_id is None:
                raise RuntimeError(f"unknown Altos exploration resource {attempt.result_id!r}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(Decimal("0.10"), c.level)
            award = vigor_scaled(award, penalized)
            c.crowns += award
            components.extend(
                (
                    ("crowns", None, award, {}),
                    ("material", material_id, 1, {"material_id": material_id}),
                )
            )
            lines.extend(
                (f"🪙 Coroas · {award}", f"📦 {MATERIAL_LABELS[material_id]} · 1")
            )
            if vigor_keep_drop(attempt.seed, "resource", penalized):
                await self._deliver_material(
                    s, c, material_id, 1, f"explore:{attempt.id}:resource"
                )
            else:
                _drop_material_entries(components, lines)
        else:
            xp = ALTOS_EXPLORATION_UNIQUE_XP.get(attempt.result_id, 0)
            if xp:
                c.xp += xp
                components.append(("xp", None, xp, {}))
                lines.append(f"✨ XP · {xp}")
                should_consolidate = True
            if attempt.result_id == "explore.altos.escarpa.caderno_resgate_rasgado":
                entry_id = "codex.altos.infraestrutura_sustentacao"
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id=entry_id,
                    fragment_id=attempt.result_id,
                )
                components.append(
                    ("codex", entry_id, 1, {"fragment_id": attempt.result_id})
                )
                lines.append("📖 Códice · Caderno de Resgate Rasgado")
            elif attempt.result_id == "explore.altos.pontes.braseiro_ponte_alta":
                xp = await self._first_brazier_xp(s, c, ALTOS_PONTES_BRAZIER)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(
                    s,
                    Brazier,
                    character_id=c.id,
                    brazier_id=ALTOS_PONTES_BRAZIER,
                )
                components.append(("brazier", ALTOS_PONTES_BRAZIER, 1, {}))
                lines.append("🔥 Braseiro da Ponte Alta descoberto")
            elif attempt.result_id == "explore.altos.pontes.livro_prioridades":
                entry_id = "codex.altos.prioridades_carga"
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id=entry_id,
                    fragment_id=attempt.result_id,
                )
                components.append(
                    ("codex", entry_id, 1, {"fragment_id": attempt.result_id})
                )
                lines.append("📖 Códice · Livro de Prioridades de Travessia")
            elif attempt.result_id == "explore.altos.pedreiras.braseiro_pedreira_velha":
                xp = await self._first_brazier_xp(s, c, ALTOS_PEDREIRA_BRAZIER)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(
                    s,
                    Brazier,
                    character_id=c.id,
                    brazier_id=ALTOS_PEDREIRA_BRAZIER,
                )
                components.append(("brazier", ALTOS_PEDREIRA_BRAZIER, 1, {}))
                lines.append("🔥 Braseiro da Pedreira Velha descoberto")
            elif attempt.result_id == "explore.altos.pedreiras.entrada_contrapeso":
                await self._ensure(
                    s,
                    Unlock,
                    character_id=c.id,
                    unlock_id=ALTOS_PEDREIRAS_DUNGEON_UNLOCK,
                )
                await self._ensure(
                    s,
                    CodexEntry,
                    character_id=c.id,
                    entry_id="codex.altos.dungeon.pedreira_contrapeso",
                )
                components.append(
                    ("unlock", ALTOS_PEDREIRAS_DUNGEON_UNLOCK, 1, {})
                )
                lines.append("🗺️ Entrada da Pedreira do Contrapeso registrada")
            elif attempt.result_id == "explore.altos.pedreiras.mapa_extracao":
                entry_id = "codex.altos.prioridades_carga"
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id=entry_id,
                    fragment_id=attempt.result_id,
                )
                components.append(
                    ("codex", entry_id, 1, {"fragment_id": attempt.result_id})
                )
                lines.append("📖 Códice · Mapa de Extração Recortado")
            elif attempt.result_id == "explore.altos.bastilha.braseiro_externo":
                xp = await self._first_brazier_xp(s, c, ALTOS_BASTILHA_BRAZIER)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(
                    s,
                    Brazier,
                    character_id=c.id,
                    brazier_id=ALTOS_BASTILHA_BRAZIER,
                )
                components.append(("brazier", ALTOS_BASTILHA_BRAZIER, 1, {}))
                lines.append("🔥 Braseiro da Bastilha Externa descoberto")
            elif attempt.result_id == "explore.altos.bastilha.entrada_profunda":
                await self._ensure(
                    s,
                    Unlock,
                    character_id=c.id,
                    unlock_id=ALTOS_BASTILHA_DUNGEON_UNLOCK,
                )
                components.append(
                    ("unlock", ALTOS_BASTILHA_DUNGEON_UNLOCK, 1, {})
                )
                lines.append("🗺️ Entrada da Bastilha Profunda registrada")

        for kind, item_id, quantity, payload in components:
            s.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind=kind,
                    item_id=item_id,
                    quantity=quantity,
                    payload=payload,
                )
            )
        attempt.progress = {
            **(attempt.progress or {}),
            "receipt_text": "\\n\\n".join(lines),
            "settled": True,
        }
        attempt.completed_at = attempt.completed_at or datetime.now(UTC)
        if should_consolidate:
            await consolidate_character_level(s, c)
        if attempt.result_id in ALTOS_EXPLORATION_UNIQUE_XP:
            await s.flush()
            completed_unique = await s.scalar(
                select(func.count(func.distinct(ExplorationAttempt.result_id))).where(
                    ExplorationAttempt.character_id == c.id,
                    ExplorationAttempt.status == "completed",
                    ExplorationAttempt.result_id.in_(ALTOS_EXPLORATION_UNIQUE_XP),
                )
            )
            if completed_unique == len(ALTOS_EXPLORATION_UNIQUE_XP):
                await self._ensure(
                    s,
                    Achievement,
                    character_id=c.id,
                    achievement_id=ALTOS_CARTOGRAPHER_ACHIEVEMENT,
                )

    async def _settle_confins_exploration(self, s, c, attempt, base_text: str) -> None:
        """Settle Marcha results with global Desbravar rules and Confins identities."""
        if (attempt.progress or {}).get("settled"):
            return
        source_id = f"explore:{attempt.id}"
        existing = await s.scalar(
            select(RewardEvent)
            .where(
                RewardEvent.character_id == c.id,
                RewardEvent.source_id == source_id,
            )
            .with_for_update()
        )
        if existing is not None:
            return
        event = RewardEvent(character_id=c.id, source_id=source_id)
        s.add(event)
        await s.flush()
        components: list[tuple[str, str | None, int, dict]] = []
        lines = [base_text]
        should_consolidate = False

        if attempt.category == "combat" and attempt.activity_id is not None:
            context = await s.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == attempt.activity_id)
                .with_for_update()
            )
            if context is None:
                raise RuntimeError("Confins exploration combat is missing HuntContext")
            enough = c.vigor >= VIGOR_COST_PER_ACTION
            xp = enemy_xp(
                context.enemy_level,
                context.category,
                Decimal(1) if enough else VIGOR_XP_PENALTY_FACTOR,
                player_level=c.level,
                legacy_factor=legacy_xp_factor(c.legacy_level),
            )
            creature_rarity = await self._activity_rarity(s, context.game_activity_id)
            xp = scale_reward_by_rarity(xp, creature_rarity)
            c.xp += xp
            components.append(("xp", None, xp, {}))
            lines.append(f"✨ XP · {xp}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(EXPLORATION_COMBAT_CROWNS, context.enemy_level)
            award = vigor_scaled(award, penalized)
            award = scale_reward_by_rarity(award, creature_rarity)
            c.crowns += award
            components.append(("crowns", None, award, {}))
            lines.append(f"🪙 Coroas · {award}")
            units = 1 + (
                1
                if _draw_int(
                    attempt.seed, "exploration-material-extra", 100
                ) < 20
                else 0
            )
            for ordinal in range(vigor_units(units, attempt.seed, penalized)):
                material = material_for(
                    context.creature_id,
                    f"{attempt.seed}:exploration-material:{ordinal}",
                )
                components.append(
                    ("material", material, 1, {"material_id": material})
                )
                lines.append(f"📦 {MATERIAL_LABELS.get(material, material)} · 1")
                await self._deliver_material(
                    s, c, material, 1, f"explore:{attempt.id}:material:{ordinal}"
                )
            await self._exploration_combat_loot(
                s, c, attempt, context, components, lines, penalized
            )
            bestiary = await self._bestiary(
                s, c.id, context.creature_id, victory=True, observation_category=context.category
            )
            if bestiary is not None:
                components.append(("bestiary", context.creature_id, 1, bestiary))
                lines.append(
                    "📖 <code>Códice Atualizado</code>"
                )
            should_consolidate = True
        elif attempt.category == "resource":
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(Decimal("0.10"), c.level)
            resource_pool = (
                CONFINS_NO_EXPLORATION_RESOURCE_POOL
                if attempt.local_id == CONFINS_NO_CENTRAL_LOCATION
                else CONFINS_FRATURAS_EXPLORATION_RESOURCE_POOL
                if attempt.local_id == CONFINS_FRATURAS_LIMIAR_LOCATION
                else CONFINS_ESTRADAS_EXPLORATION_RESOURCE_POOL
                if attempt.local_id == CONFINS_ESTRADAS_AUSENTES_LOCATION
                else CONFINS_EXPLORATION_RESOURCE_POOL
            )
            material = weighted_choice(
                f"{attempt.seed}:exploration-resource:0", resource_pool
            )
            award = vigor_scaled(award, penalized)
            c.crowns += award
            components.extend(
                (
                    ("crowns", None, award, {}),
                    ("material", material, 1, {"material_id": material}),
                )
            )
            lines.extend(
                (f"🪙 Coroas · {award}", f"📦 {MATERIAL_LABELS[material]} · 1")
            )
            if vigor_keep_drop(attempt.seed, "resource", penalized):
                await self._deliver_material(
                    s, c, material, 1, f"explore:{attempt.id}:resource"
                )
            else:
                _drop_material_entries(components, lines)
        else:
            xp = CONFINS_EXPLORATION_UNIQUE_XP.get(attempt.result_id, 0)
            if xp:
                c.xp += xp
                components.append(("xp", None, xp, {}))
                lines.append(f"✨ XP · {xp}")
                should_consolidate = True
            if attempt.result_id == "explore.confins.marcha.duas_balizas":
                entry_id = "codex.confins.marcos_incompativeis"
                fragment_id = attempt.result_id
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id=entry_id,
                    fragment_id=fragment_id,
                )
                components.append(("codex", entry_id, 1, {"fragment_id": fragment_id}))
                lines.append("📖 Códice · Marcos Incompatíveis")
            elif attempt.result_id == "explore.confins.marcha.caderno_marcha":
                entry_id = "codex.confins.duas_leituras_rota"
                fragment_id = attempt.result_id
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id=entry_id,
                    fragment_id=fragment_id,
                )
                components.append(("codex", entry_id, 1, {"fragment_id": fragment_id}))
                lines.append("📖 Códice · Caderno de Ida e Volta")
            elif attempt.result_id == "explore.confins.estradas.braseiro_conferida":
                xp = await self._first_brazier_xp(s, c, CONFINS_ESTRADA_CONFERIDA_BRAZIER)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(
                    s,
                    Brazier,
                    character_id=c.id,
                    brazier_id=CONFINS_ESTRADA_CONFERIDA_BRAZIER,
                )
                components.append(
                    ("brazier", CONFINS_ESTRADA_CONFERIDA_BRAZIER, 1, {})
                )
                lines.append("🔥 Braseiro da Estrada Conferida · Descoberto")
            elif attempt.result_id == "explore.confins.estradas.arquivo_retorno":
                await self._ensure(
                    s,
                    Unlock,
                    character_id=c.id,
                    unlock_id=CONFINS_ARQUIVO_RETORNO_DUNGEON_UNLOCK,
                )
                components.append(
                    ("unlock", CONFINS_ARQUIVO_RETORNO_DUNGEON_UNLOCK, 1, {})
                )
                lines.append("🧭 Entrada do Arquivo do Retorno · Descoberta")
            elif attempt.result_id == "explore.confins.estradas.memoria_fundacao":
                entry_id = "codex.confins.casa_presente_ausente"
                fragment_id = attempt.result_id
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id=entry_id,
                    fragment_id=fragment_id,
                )
                components.append(("codex", entry_id, 1, {"fragment_id": fragment_id}))
                lines.append("📖 Códice · Memória de Fundação")
            elif attempt.result_id == "explore.confins.fraturas.braseiro_limiar":
                xp = await self._first_brazier_xp(s, c, CONFINS_LIMIAR_FIRME_BRAZIER)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(
                    s,
                    Brazier,
                    character_id=c.id,
                    brazier_id=CONFINS_LIMIAR_FIRME_BRAZIER,
                )
                components.append(("brazier", CONFINS_LIMIAR_FIRME_BRAZIER, 1, {}))
                lines.append("🔥 Braseiro do Limiar Firme · Descoberto")
            elif attempt.result_id == "explore.confins.fraturas.corte_referencia":
                entry_id = "codex.confins.fratura_definicao"
                fragment_id = attempt.result_id
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id=entry_id,
                    fragment_id=fragment_id,
                )
                components.append(("codex", entry_id, 1, {"fragment_id": fragment_id}))
                lines.append("📖 Códice · Evidência observada da Fratura")
            elif attempt.result_id == "explore.confins.fraturas.ficha_dupla":
                entry_id = "codex.confins.avesso_estados"
                fragment_id = attempt.result_id
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id=entry_id,
                    fragment_id=fragment_id,
                )
                components.append(("codex", entry_id, 1, {"fragment_id": fragment_id}))
                lines.append("📖 Códice · Ficha de Duas Posições")
            elif attempt.result_id == "explore.confins.no.braseiro_retorno":
                xp = await self._first_brazier_xp(s, c, CONFINS_NO_RETORNO_BRAZIER)
                if xp:
                    components.append(("xp", None, xp, {"first_brazier": True}))
                    lines.append(f"✨ XP · {xp}")
                    should_consolidate = True
                await self._ensure(
                    s,
                    Brazier,
                    character_id=c.id,
                    brazier_id=CONFINS_NO_RETORNO_BRAZIER,
                )
                components.append(("brazier", CONFINS_NO_RETORNO_BRAZIER, 1, {}))
                lines.append("🔥 Braseiro do Nó de Retorno · Descoberto")
            elif attempt.result_id == "explore.confins.no.camara_contradicoes":
                await self._ensure(
                    s,
                    Unlock,
                    character_id=c.id,
                    unlock_id=CONFINS_CAMARA_CONTRADICOES_DUNGEON_UNLOCK,
                )
                components.append(
                    ("unlock", CONFINS_CAMARA_CONTRADICOES_DUNGEON_UNLOCK, 1, {})
                )
                lines.append("🧭 Entrada da Câmara das Contradições · Descoberta")
            elif attempt.result_id == "explore.confins.no.rede_incompleta":
                entry_id = "codex.confins.ancora_central_coordenacao"
                fragment_id = attempt.result_id
                await self._ensure(s, CodexEntry, character_id=c.id, entry_id=entry_id)
                await self._ensure(
                    s,
                    CodexFragment,
                    character_id=c.id,
                    entry_id=entry_id,
                    fragment_id=fragment_id,
                )
                components.append(("codex", entry_id, 1, {"fragment_id": fragment_id}))
                lines.append("📖 Códice · Diagrama da Rede Incompleta")

        for kind, item_id, quantity, payload in components:
            s.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind=kind,
                    item_id=item_id,
                    quantity=quantity,
                    payload=payload,
                )
            )
        attempt.progress = {
            **(attempt.progress or {}),
            "receipt_text": "\n\n".join(lines),
            "settled": True,
        }
        attempt.completed_at = attempt.completed_at or datetime.now(UTC)
        if should_consolidate:
            await consolidate_character_level(s, c)
        if attempt.result_id in CONFINS_CARTOGRAPHER_UNIQUE_IDS:
            await s.flush()
            completed_unique = await s.scalar(
                select(func.count(func.distinct(ExplorationAttempt.result_id))).where(
                    ExplorationAttempt.character_id == c.id,
                    ExplorationAttempt.status == "completed",
                    ExplorationAttempt.result_id.in_(CONFINS_CARTOGRAPHER_UNIQUE_IDS),
                )
            )
            if completed_unique == len(CONFINS_CARTOGRAPHER_UNIQUE_IDS):
                await self._ensure(
                    s,
                    Achievement,
                    character_id=c.id,
                    achievement_id=CONFINS_CARTOGRAPHER_ACHIEVEMENT,
                )

    async def _settle_charneca_exploration(self, s, c, attempt, base_text: str):
        source_id = f"explore:{attempt.id}"
        existing = await s.scalar(
            select(RewardEvent)
            .where(
                RewardEvent.character_id == c.id,
                RewardEvent.source_id == source_id,
            )
            .with_for_update()
        )
        if existing is not None:
            return
        event = RewardEvent(character_id=c.id, source_id=source_id)
        s.add(event)
        await s.flush()
        components: list[tuple[str, str | None, int, dict]] = []
        receipt_lines = [base_text]
        should_consolidate = False

        if attempt.category == "combat" and attempt.activity_id is not None:
            context = await s.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == attempt.activity_id)
                .with_for_update()
            )
            if context is None:
                raise RuntimeError("Charneca exploration combat is missing HuntContext")
            enough = c.vigor >= VIGOR_COST_PER_ACTION
            xp = enemy_xp(
                context.enemy_level,
                context.category,
                Decimal(1) if enough else VIGOR_XP_PENALTY_FACTOR,
                player_level=c.level,
                legacy_factor=legacy_xp_factor(c.legacy_level),
            )
            creature_rarity = await self._activity_rarity(s, context.game_activity_id)
            xp = scale_reward_by_rarity(xp, creature_rarity)
            c.xp += xp
            components.append(("xp", None, xp, {}))
            receipt_lines.append(f"✨ XP · {xp}")
            penalized = not spend_action_vigor(c)
            crowns_award = ceil_crowns(EXPLORATION_COMBAT_CROWNS, context.enemy_level)
            crowns_award = vigor_scaled(crowns_award, penalized)
            crowns_award = scale_reward_by_rarity(crowns_award, creature_rarity)
            c.crowns += crowns_award
            components.append(("crowns", None, crowns_award, {}))
            receipt_lines.append(f"🪙 Coroas · {crowns_award}")
            units = 1 + int(_draw_int(attempt.seed, "exploration-material-extra", 100) < 20)
            for ordinal in range(vigor_units(units, attempt.seed, penalized)):
                material = material_for(
                    context.creature_id,
                    f"{attempt.seed}:exploration-material:{ordinal}",
                )
                components.append(("material", material, 1, {"material_id": material}))
                receipt_lines.append(f"📦 {MATERIAL_LABELS.get(material, material)} · 1")
                await self._deliver_material(
                    s,
                    c,
                    material,
                    1,
                    f"explore:{attempt.id}:material:{ordinal}",
                )
            await self._exploration_combat_loot(
                s, c, attempt, context, components, receipt_lines, penalized
            )
            bestiary_update = await self._bestiary(s, c.id, context.creature_id, victory=True)
            if bestiary_update is not None:
                components.append(("bestiary", context.creature_id, 1, bestiary_update))
                receipt_lines.append(
                    "📖 <code>Códice Atualizado</code>"
                )
            should_consolidate = True

        elif attempt.category == "resource":
            penalized = not spend_action_vigor(c)
            crowns_award = ceil_crowns(Decimal("0.10"), c.level)
            crowns_award = vigor_scaled(crowns_award, penalized)
            c.crowns += crowns_award
            components.append(("crowns", None, crowns_award, {}))
            receipt_lines.append(f"🪙 Coroas · {crowns_award}")
            material_id = {
                "explore.tdo.charneca.erva": "material.tdo.erva_cinzenta",
                "explore.tdo.charneca.residuo": "material.tdo.residuo_ocaso",
                "explore.tdo.charneca.couro": "material.tdo.couro_escoriado",
            }.get(attempt.result_id)
            if material_id is None:
                raise RuntimeError(f"unknown Charneca resource result {attempt.result_id!r}")
            components.append(("material", material_id, 1, {"material_id": material_id}))
            receipt_lines.append(f"📦 {MATERIAL_LABELS.get(material_id, material_id)} · 1")
            if vigor_keep_drop(attempt.seed, "resource", penalized):
                await self._deliver_material(s, c, material_id, 1, f"explore:{attempt.id}:resource")
            else:
                _drop_material_entries(components, receipt_lines)

        elif attempt.result_id == "explore.tdo.charneca.braseiro":
            is_new = await self._brazier_is_new(s, c, CHARNECA_BRAZIER)
            xp = _fixed_percent_xp(4, "0.08") if is_new else 0
            c.xp += xp
            await self._ensure(s, Brazier, character_id=c.id, brazier_id=CHARNECA_BRAZIER)
            components.append(("brazier", CHARNECA_BRAZIER, 1, {}))
            if xp:
                components.append(("xp", None, xp, {"reference_level": 4, "fixed_percent": "0.08"}))
                receipt_lines.append(f"✨ XP · {xp}")
            should_consolidate = True

        elif attempt.result_id == "explore.tdo.charneca.cripta":
            xp = _fixed_percent_xp(4, "0.08")
            c.xp += xp
            for unlock_id in (CHARNECA_DUNGEON_UNLOCK, CHARNECA_KNOWN_PATH_UNLOCK):
                await self._ensure(s, Unlock, character_id=c.id, unlock_id=unlock_id)
                components.append(("unlock", unlock_id, 1, {}))
            components.append(("xp", None, xp, {"reference_level": 4, "fixed_percent": "0.08"}))
            receipt_lines.append(f"✨ XP · {xp}")
            should_consolidate = True

        elif attempt.result_id == "explore.tdo.charneca.pedra_marcada":
            xp = _fixed_percent_xp(4, "0.025")
            c.xp += xp
            await self._ensure(
                s,
                CodexEntry,
                character_id=c.id,
                entry_id=CHARNECA_MARKS_CODEX_ENTRY,
            )
            components.append(("xp", None, xp, {"reference_level": 4, "fixed_percent": "0.025"}))
            components.append(("codex", CHARNECA_MARKS_CODEX_ENTRY, 1, {}))
            receipt_lines.append(f"✨ XP · {xp}")
            should_consolidate = True

        elif attempt.result_id == "explore.tdo.charneca.vestigios_fuligem":
            creatures = ("aranha_cinza", "cervo_escoriado", "peregrino_calcinado")
            identifiable = []
            without_habitat = []
            habitat_id = f"habitat:{CHARNECA_LOCATION}"
            for creature_id in creatures:
                profile = creature_for(creature_id)
                entry = await s.scalar(
                    select(BestiaryEntry).where(
                        BestiaryEntry.character_id == c.id,
                        BestiaryEntry.creature_id == creature_id,
                    )
                )
                if entry is None or c.level < profile.unlock_level:
                    continue
                identifiable.append(creature_id)
                habitat = await s.scalar(
                    select(BestiaryEvidence).where(
                        BestiaryEvidence.character_id == c.id,
                        BestiaryEvidence.creature_id == creature_id,
                        BestiaryEvidence.evidence_id == habitat_id,
                    )
                )
                if habitat is None:
                    without_habitat.append(creature_id)
            eligible = without_habitat or identifiable
            if eligible:
                creature_id = eligible[_draw_int(attempt.seed, "habitat", len(eligible))]
                entry = await s.scalar(
                    select(BestiaryEntry)
                    .where(
                        BestiaryEntry.character_id == c.id,
                        BestiaryEntry.creature_id == creature_id,
                    )
                    .with_for_update()
                )
                added = False
                if entry is not None and creature_id in without_habitat:
                    added = await self._add_bestiary_evidence(
                        s,
                        entry,
                        c.id,
                        creature_id,
                        habitat_id,
                        "habitat",
                        3,
                    )
                    if added:
                        components.append(("bestiary_habitat", creature_id, 3, {}))
                context_text = CHARNECA_VESTIGIOS_CONTEXT_TEXT.get(creature_id)
                if context_text:
                    attempt.progress = {
                        **(attempt.progress or {}),
                        "context_creature_id": creature_id,
                        "context_materialized": True,
                        "result_text": f"{base_text}\n\n{context_text}",
                    }
                    receipt_lines[0] = attempt.progress["result_text"]
                if not added:
                    receipt_lines[0] = f"{receipt_lines[0]} {CHARNECA_VESTIGIOS_KNOWN_TEXT}"
                receipt_lines.append(self._vestigios_minimum_xp(c, components))
                should_consolidate = True
                if added:
                    receipt_lines.append("📖 <code>Códice Atualizado</code>")
            else:
                receipt_lines.append(HABITAT_VAGUE_TEXT)
                receipt_lines.append(self._vestigios_minimum_xp(c, components))
                should_consolidate = True

        for kind, item_id, quantity, payload in components:
            s.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind=kind,
                    item_id=item_id,
                    quantity=quantity,
                    payload=payload,
                )
            )
        attempt.progress = {
            **(attempt.progress or {}),
            "receipt_text": "\n\n".join(receipt_lines),
            "settled": True,
        }
        attempt.completed_at = attempt.completed_at or datetime.now(UTC)
        if should_consolidate:
            await consolidate_character_level(s, c)

    async def _settle_bosque_exploration(self, s, c, attempt, base_text: str):
        source_id = f"explore:{attempt.id}"
        existing = await s.scalar(
            select(RewardEvent)
            .where(
                RewardEvent.character_id == c.id,
                RewardEvent.source_id == source_id,
            )
            .with_for_update()
        )
        if existing is not None:
            return
        event = RewardEvent(character_id=c.id, source_id=source_id)
        s.add(event)
        await s.flush()
        components: list[tuple[str, str | None, int, dict]] = []
        receipt_lines = [base_text]
        should_consolidate = False

        if attempt.category == "combat" and attempt.activity_id is not None:
            context = await s.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == attempt.activity_id)
                .with_for_update()
            )
            if context is None:
                raise RuntimeError("Bosque exploration combat is missing HuntContext")
            enough = c.vigor >= VIGOR_COST_PER_ACTION
            xp = enemy_xp(
                context.enemy_level,
                context.category,
                Decimal(1) if enough else VIGOR_XP_PENALTY_FACTOR,
                player_level=c.level,
                legacy_factor=legacy_xp_factor(c.legacy_level),
            )
            creature_rarity = await self._activity_rarity(s, context.game_activity_id)
            xp = scale_reward_by_rarity(xp, creature_rarity)
            c.xp += xp
            components.append(("xp", None, xp, {}))
            receipt_lines.append(f"✨ XP · {xp}")
            penalized = not spend_action_vigor(c)
            crowns_award = ceil_crowns(EXPLORATION_COMBAT_CROWNS, context.enemy_level)
            crowns_award = vigor_scaled(crowns_award, penalized)
            crowns_award = scale_reward_by_rarity(crowns_award, creature_rarity)
            c.crowns += crowns_award
            components.append(("crowns", None, crowns_award, {}))
            receipt_lines.append(f"🪙 Coroas · {crowns_award}")
            units = 1 + int(_draw_int(attempt.seed, "exploration-material-extra", 100) < 20)
            for ordinal in range(vigor_units(units, attempt.seed, penalized)):
                material = material_for(
                    context.creature_id,
                    f"{attempt.seed}:exploration-material:{ordinal}",
                )
                components.append(("material", material, 1, {"material_id": material}))
                receipt_lines.append(f"📦 {MATERIAL_LABELS.get(material, material)} · 1")
                await self._deliver_material(
                    s, c, material, 1, f"explore:{attempt.id}:material:{ordinal}"
                )
            await self._exploration_combat_loot(
                s, c, attempt, context, components, receipt_lines, penalized
            )
            bestiary_update = await self._bestiary(
                s,
                c.id,
                context.creature_id,
                victory=True,
                elite=context.category == "elite",
                observation_category=context.category,
            )
            if bestiary_update is not None:
                components.append(("bestiary", context.creature_id, 1, bestiary_update))
                receipt_lines.append(
                    "📖 <code>Códice Atualizado</code>"
                )
            should_consolidate = True

        elif attempt.category == "resource":
            penalized = not spend_action_vigor(c)
            crowns_award = ceil_crowns(Decimal("0.10"), c.level)
            crowns_award = vigor_scaled(crowns_award, penalized)
            c.crowns += crowns_award
            components.append(("crowns", None, crowns_award, {}))
            receipt_lines.append(f"🪙 Coroas · {crowns_award}")
            resource_materials = {
                "explore.tdo.bosque.couro": "material.tdo.couro_escoriado",
                "explore.tdo.bosque.erva": "material.tdo.erva_cinzenta",
                "explore.tdo.bosque.residuo": "material.tdo.residuo_ocaso",
            }
            material_id = resource_materials.get(attempt.result_id)
            if material_id is None:
                raise RuntimeError(f"unknown Bosque resource result {attempt.result_id!r}")
            components.append(("material", material_id, 1, {"material_id": material_id}))
            receipt_lines.append(f"📦 {MATERIAL_LABELS.get(material_id, material_id)} · 1")
            if vigor_keep_drop(attempt.seed, "resource", penalized):
                await self._deliver_material(s, c, material_id, 1, f"explore:{attempt.id}:resource")
            else:
                _drop_material_entries(components, receipt_lines)

        elif attempt.result_id == "explore.tdo.bosque.braseiro":
            is_new = await self._brazier_is_new(s, c, BOSQUE_BRAZIER)
            xp = _fixed_percent_xp(6, "0.08") if is_new else 0
            c.xp += xp
            await self._ensure(s, Brazier, character_id=c.id, brazier_id=BOSQUE_BRAZIER)
            components.append(("brazier", BOSQUE_BRAZIER, 1, {}))
            if xp:
                components.append(("xp", None, xp, {"reference_level": 6, "fixed_percent": "0.08"}))
                receipt_lines.append(f"✨ XP · {xp}")
            should_consolidate = True

        elif attempt.result_id == "explore.tdo.bosque.estrutura_enterrada":
            xp = _fixed_percent_xp(6, "0.08")
            c.xp += xp
            codex_id = "codex.history.antigos_asterianos"
            await self._ensure(s, CodexEntry, character_id=c.id, entry_id=codex_id)
            await self._ensure(
                s,
                CodexFragment,
                character_id=c.id,
                entry_id=codex_id,
                fragment_id="codex.fragment.bosque.estrutura_enterrada",
            )
            components.extend(
                (
                    ("xp", None, xp, {"reference_level": 6, "fixed_percent": "0.08"}),
                    ("codex", codex_id, 1, {}),
                )
            )
            receipt_lines.append(f"✨ XP · {xp}")
            should_consolidate = True

        elif attempt.result_id == "explore.tdo.bosque.caminho_ocidental":
            xp = _fixed_percent_xp(6, "0.025")
            c.xp += xp
            unlock_id = "known_path.tdo.caminho_ocidental"
            await self._ensure(s, Unlock, character_id=c.id, unlock_id=unlock_id)
            codex_id = "codex.history.antigos_asterianos"
            await self._ensure(s, CodexEntry, character_id=c.id, entry_id=codex_id)
            await self._ensure(
                s,
                CodexFragment,
                character_id=c.id,
                entry_id=codex_id,
                fragment_id="codex.fragment.bosque.caminho_ocidental",
            )
            components.extend(
                (
                    ("xp", None, xp, {"reference_level": 6, "fixed_percent": "0.025"}),
                    ("unlock", unlock_id, 1, {}),
                    ("codex", codex_id, 1, {}),
                )
            )
            receipt_lines.append(f"✨ XP · {xp}")
            should_consolidate = True

        elif attempt.result_id == "explore.tdo.bosque.rastros_galhos":
            creatures = (
                "cervo_escoriado",
                "carnical_fuligem",
                "aranha_cinza",
                "mariposa_brasa",
            )
            identifiable = []
            without_habitat = []
            habitat_id = f"habitat:{BOSQUE_LOCATION}"
            for creature_id in creatures:
                creature = creature_for(creature_id)
                entry = await s.scalar(
                    select(BestiaryEntry).where(
                        BestiaryEntry.character_id == c.id,
                        BestiaryEntry.creature_id == creature_id,
                    )
                )
                if entry is None or c.level < creature.unlock_level:
                    continue
                identifiable.append(creature_id)
                habitat = await s.scalar(
                    select(BestiaryEvidence).where(
                        BestiaryEvidence.character_id == c.id,
                        BestiaryEvidence.creature_id == creature_id,
                        BestiaryEvidence.evidence_id == habitat_id,
                    )
                )
                if habitat is None:
                    without_habitat.append(creature_id)
            # Evento único: o XP mínimo (a mesma fração dos outros achados de conhecimento)
            # vem na única vez em que ele aparece.
            xp = _fixed_percent_xp(4, "0.025")
            c.xp += xp
            components.append(("xp", None, xp, {"reference_level": 4, "fixed_percent": "0.025"}))
            receipt_lines.insert(1, f"✨ XP · {xp}")
            should_consolidate = True
            eligible = without_habitat or identifiable
            if eligible:
                chosen = eligible[_draw_int(attempt.seed, "habitat", len(eligible))]
                entry = await s.scalar(
                    select(BestiaryEntry)
                    .where(
                        BestiaryEntry.character_id == c.id,
                        BestiaryEntry.creature_id == chosen,
                    )
                    .with_for_update()
                )
                if entry is not None and chosen in without_habitat:
                    if await self._add_bestiary_evidence(
                        s, entry, c.id, chosen, habitat_id, "habitat", 3
                    ):
                        components.append(("bestiary_habitat", chosen, 3, {}))
                        receipt_lines.append("📖 <code>Códice Atualizado</code>")

        for kind, item_id, quantity, payload in components:
            s.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind=kind,
                    item_id=item_id,
                    quantity=quantity,
                    payload=payload,
                )
            )
        attempt.progress = {
            **(attempt.progress or {}),
            "receipt_text": "\n\n".join(receipt_lines),
            "settled": True,
        }
        attempt.completed_at = attempt.completed_at or datetime.now(UTC)
        if should_consolidate:
            await consolidate_character_level(s, c)

    async def _settle_ruins_exploration(self, s, c, attempt, base_text: str) -> None:
        if (attempt.progress or {}).get("settled"):
            return
        source_id = f"explore:{attempt.id}"
        event = await s.scalar(
            select(RewardEvent)
            .where(
                RewardEvent.character_id == c.id,
                RewardEvent.source_id == source_id,
            )
            .with_for_update()
        )
        if event is not None:
            return
        event = RewardEvent(character_id=c.id, source_id=source_id)
        s.add(event)
        await s.flush()
        components: list[tuple[str, str | None, int, dict]] = []
        lines = [base_text]
        consolidate = False
        result_id = attempt.result_id

        if attempt.category == "combat" and attempt.activity_id is not None:
            context = await s.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == attempt.activity_id)
                .with_for_update()
            )
            if context is None:
                raise RuntimeError("Ruins exploration combat is missing HuntContext")
            enough = c.vigor >= VIGOR_COST_PER_ACTION
            xp = enemy_xp(
                context.enemy_level,
                context.category,
                Decimal(1) if enough else VIGOR_XP_PENALTY_FACTOR,
                player_level=c.level,
                legacy_factor=legacy_xp_factor(c.legacy_level),
            )
            creature_rarity = await self._activity_rarity(s, context.game_activity_id)
            xp = scale_reward_by_rarity(xp, creature_rarity)
            c.xp += xp
            components.append(("xp", None, xp, {}))
            lines.append(f"✨ XP · {xp}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(EXPLORATION_COMBAT_CROWNS, context.enemy_level)
            award = vigor_scaled(award, penalized)
            award = scale_reward_by_rarity(award, creature_rarity)
            c.crowns += award
            components.append(("crowns", None, award, {}))
            lines.append(f"🪙 Coroas · {award}")
            units = 1 + int(_draw_int(attempt.seed, "exploration-material-extra", 100) < 20)
            for ordinal in range(vigor_units(units, attempt.seed, penalized)):
                material_id = material_for(
                    context.creature_id,
                    f"{attempt.seed}:exploration-material:{ordinal}",
                )
                components.append(("material", material_id, 1, {"material_id": material_id}))
                lines.append(f"📦 {MATERIAL_LABELS.get(material_id, material_id)} · 1")
                await self._deliver_material(
                    s, c, material_id, 1, f"explore:{attempt.id}:material:{ordinal}"
                )
            await self._exploration_combat_loot(
                s, c, attempt, context, components, lines, penalized
            )
            bestiary = await self._bestiary(
                s,
                c.id,
                context.creature_id,
                victory=True,
                elite=context.category == "elite",
                observation_category=context.category,
            )
            if bestiary is not None:
                components.append(("bestiary", context.creature_id, 1, bestiary))
                lines.append(
                    "📖 <code>Códice Atualizado</code>"
                )
            consolidate = True
        elif attempt.category == "resource":
            materials = {
                "explore.tdo.ruinas.ferro": "material.tdo.ferro_de_fuligem",
                "explore.tdo.ruinas.residuo": "material.tdo.residuo_ocaso",
                "explore.tdo.ruinas.erva": "material.tdo.erva_cinzenta",
                "explore.tdo.ruinas.couro": "material.tdo.couro_escoriado",
            }
            material_id = materials.get(result_id)
            if material_id is None:
                raise RuntimeError(f"unknown Ruins resource result {result_id!r}")
            penalized = not spend_action_vigor(c)
            award = ceil_crowns(Decimal("0.10"), c.level)
            award = vigor_scaled(award, penalized)
            c.crowns += award
            components.extend(
                (
                    ("crowns", None, award, {}),
                    ("material", material_id, 1, {"material_id": material_id}),
                )
            )
            lines.extend((f"🪙 Coroas · {award}", f"📦 {MATERIAL_LABELS[material_id]} · 1"))
            if vigor_keep_drop(attempt.seed, "resource", penalized):
                await self._deliver_material(s, c, material_id, 1, f"explore:{attempt.id}:resource")
            else:
                _drop_material_entries(components, lines)
        elif result_id in {"explore.tdo.ruinas.braseiro", "explore.tdo.ruinas.galerias"}:
            if result_id == "explore.tdo.ruinas.braseiro":
                is_new = await self._brazier_is_new(s, c, RUINS_BRAZIER)
                xp = _fixed_percent_xp(9, "0.08") if is_new else 0
                await self._ensure(s, Brazier, character_id=c.id, brazier_id=RUINS_BRAZIER)
                components.append(("brazier", RUINS_BRAZIER, 1, {}))
                if xp:
                    components.append(
                        ("xp", None, xp, {"reference_level": 9, "fixed_percent": "0.08"})
                    )
            else:
                xp = _fixed_percent_xp(9, "0.08")
                components.append(("xp", None, xp, {"reference_level": 9, "fixed_percent": "0.08"}))
                for unlock_id in ("dungeon.tdo.galerias_vigia", "known_path.tdo.galerias_vigia"):
                    await self._ensure(s, Unlock, character_id=c.id, unlock_id=unlock_id)
                    components.append(("unlock", unlock_id, 1, {}))
            c.xp += xp
            if xp:
                lines.append(f"✨ XP · {xp}")
            consolidate = True
        elif result_id in {
            "explore.tdo.ruinas.estruturas_guarda",
            "explore.tdo.ruinas.ocupacao_posterior",
        }:
            xp = _fixed_percent_xp(9, "0.025")
            c.xp += xp
            codex_id = "codex.history.antigos_asterianos"
            fragment_id = (
                "codex.fragment.ruinas.estruturas_guarda"
                if result_id.endswith("estruturas_guarda")
                else "codex.fragment.ruinas.ocupacao_posterior"
            )
            await self._ensure(s, CodexEntry, character_id=c.id, entry_id=codex_id)
            await self._ensure(
                s, CodexFragment, character_id=c.id, entry_id=codex_id, fragment_id=fragment_id
            )
            components.extend(
                (
                    ("xp", None, xp, {"reference_level": 9, "fixed_percent": "0.025"}),
                    ("codex", codex_id, 1, {}),
                )
            )
            lines.append(f"✨ XP · {xp}")
            lines.append("📖 <code>Códice Atualizado</code>")
            consolidate = True

        for kind, item_id, quantity, payload in components:
            s.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind=kind,
                    item_id=item_id,
                    quantity=quantity,
                    payload=payload,
                )
            )
        attempt.progress = {
            **(attempt.progress or {}),
            "receipt_text": "\n\n".join(lines),
            "settled": True,
        }
        attempt.completed_at = attempt.completed_at or datetime.now(UTC)
        if consolidate:
            await consolidate_character_level(s, c)

    async def _bestiary(
        self,
        s,
        character_id,
        creature_id,
        *,
        victory=False,
        evidence_id=None,
        evidence_category=None,
        evidence_points=0,
        variant=None,
        elite=False,
        grant_observation_xp=False,
        observation_level=None,
        observation_category="common",
    ):
        return await self.bestiary.record(
            s,
            character_id,
            creature_id,
            victory=victory,
            evidence_id=evidence_id,
            evidence_category=evidence_category,
            evidence_points=evidence_points,
            variant=variant,
            elite=elite,
            grant_observation_xp=grant_observation_xp,
            observation_level=observation_level,
            observation_category=observation_category,
        )

    async def _record_bestiary_combat_events(self, s, character_id, context, combat):
        return await self.bestiary.record_combat_events(
            s, character_id, context.creature_id, context.variant, combat
        )

    async def _add_bestiary_evidence(
        self, s, entry, character_id, creature_id, evidence_id, category, points=0
    ):
        return await self.bestiary.add_evidence(
            s, entry, character_id, creature_id, evidence_id, category, points
        )

    async def _p2_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p3_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p4_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p7_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p8_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p8_started_or_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p9_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p9_started_or_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p10_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p10_started_or_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _p12_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _nareth_region_open(self, s, character_id) -> bool:
        return bool(
            await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == character_id,
                    Unlock.unlock_id == NARETH_REGION_UNLOCK,
                )
            )
        )

    async def _nareth_p13_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _nareth_p13_started_or_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _nareth_p13_route_open(self, s, character_id) -> bool:
        return bool(
            await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == character_id,
                    Unlock.unlock_id == NARETH_CAMPINAS_POSTO_ROUTE,
                )
            )
        )

    async def _nareth_mission_completed(self, s, character_id, quest_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _nareth_mission_started_or_completed(self, s, character_id, quest_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def travel_map_region(self, actor: int, region_key: str) -> RoadView | None:
        """Teleporte do Mapa para outra Região liberada (decisão do autor 2026-11-29).

        Destino: o Braseiro do hub da Região, se conhecido; senão o primeiro Braseiro
        conhecido dela. Viagem por Braseiro dentro da Região segue a regra própria.
        """
        async with self.sessions() as s:
            c = await s.scalar(
                select(Character).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            world = (
                await s.scalar(select(WorldState).where(WorldState.character_id == c.id))
                if c is not None
                else None
            )
            if c is None or world is None:
                return None
            candidates = await self._map_region_braziers(s, c, world, region_key)
        if not candidates:
            return None
        brazier_id = candidates[0]
        return await self._travel(
            actor, BRAZIER_DETAILS[brazier_id][0], mode="map", brazier_id=brazier_id
        )

    async def map_open_regions(self, actor: int) -> frozenset[str]:
        """Regiões sem cadeado no Mapa: a atual, o Ocaso e as que o teleporte já alcança.

        O caminho vem da história (Missões) ou da Passagem achada no Desbravar.
        """
        async with self.sessions() as s:
            c = await self._character(s, actor)
            world = (
                await s.scalar(select(WorldState).where(WorldState.character_id == c.id))
                if c is not None
                else None
            )
            if c is None or world is None:
                return frozenset({"tdo"})
            opened = {"tdo", self._travel_region(world.location)}
            for region_key in REGION_NAMES:
                if region_key not in opened and await self._map_region_braziers(
                    s, c, world, region_key
                ):
                    opened.add(region_key)
            return frozenset(opened)

    async def passage_known_locations(self, actor: int) -> set[str]:
        """Locais de chegada das Passagens achadas: entram no Mapa como conhecidos."""
        async with self.sessions() as s:
            c = await s.scalar(
                select(Character).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            if c is None:
                return set()
            regions = (
                await s.scalars(
                    select(RegionPassage.region_key).where(RegionPassage.character_id == c.id)
                )
            ).all()
            return {
                BRAZIER_DETAILS[PASSAGE_BRAZIER[key]][0]
                for key in regions
                if key in PASSAGE_BRAZIER
            }

    async def _region_passage_found(self, s, character_id, region_key: str) -> bool:
        return bool(
            await s.scalar(
                select(RegionPassage.id).where(
                    RegionPassage.character_id == character_id,
                    RegionPassage.region_key == region_key,
                )
            )
        )

    async def _region_story_open(self, s, c, region_key: str) -> bool:
        """Região liberada pela história (Missões/Prólogo), como o Mapa já mostra."""
        if region_key == "tdo":
            return True
        if region_key == "vde":
            # Missões removidas (2026-12-02): a história não libera mais os Vales.
            return False
        if region_key == "nareth":
            return await self._nareth_region_open(s, c.id)
        if region_key == "varzeas":
            return bool(
                await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_REGION_ENTRY_UNLOCK,
                    )
                )
            )
        location_ids = {
            "altos": (
                ALTOS_ESCARPA_LOCATION,
                ALTOS_ABRIGO_LOCATION,
                ALTOS_PONTES_LOCATION,
                ALTOS_PEDREIRAS_LOCATION,
                ALTOS_BASTILHA_LOCATION,
                ALTOS_CORACAO_LOCATION,
            ),
            "confins": (
                CONFINS_MARCHA_LOCATION,
                CONFINS_ULTIMO_REFUGIO_LOCATION,
                CONFINS_ESTRADAS_AUSENTES_LOCATION,
                CONFINS_FRATURAS_LIMIAR_LOCATION,
                CONFINS_NO_CENTRAL_LOCATION,
                CONFINS_CAMARA_REGENCIA_LOCATION,
            ),
        }.get(region_key)
        if location_ids is None:
            return False
        return bool(
            await s.scalar(
                select(LocationDiscovery.id)
                .where(
                    LocationDiscovery.character_id == c.id,
                    LocationDiscovery.location_id.in_(location_ids),
                )
                .limit(1)
            )
        )

    async def _region_passage_candidate(self, s, c, world) -> str | None:
        """Região seguinte, se a Passagem ainda pode ser achada (Confins não tem)."""
        following = NEXT_REGION.get(self._travel_region(world.location))
        if following is None:
            return None
        if await self._region_passage_found(s, c.id, following):
            return None
        if await self._region_story_open(s, c, following):
            return None
        return following

    async def _roll_hub_discoveries(self, s, c, world, seed: str) -> list[tuple[str, str, str]]:
        """Sorteios separados de Braseiro e Masmorra do Desbravar no hub.

        Devolve (tipo, id, linha de recibo) do que foi achado e já gravado. A chance
        sobe conforme o que a Região já tem (domain/hub_discovery.py).
        """
        from asterion.application.dungeons import DUNGEON_FAMILIES

        region_key = self._travel_region(world.location)
        found: list[tuple[str, str, str]] = []

        braziers = REGION_DISCOVERABLE_BRAZIERS.get(region_key, ())
        known_braziers = set(
            (
                await s.scalars(
                    select(Brazier.brazier_id).where(
                        Brazier.character_id == c.id, Brazier.brazier_id.in_(braziers)
                    )
                )
            ).all()
        )
        missing = [b for b in braziers if b not in known_braziers]
        if not is_wounded(c.hp, c.max_hp):
            c.wounded_explores = 0
        elif _draw_int(seed, "wounded-brazier", 100) < wounded_brazier_percent(c.wounded_explores):
            # Ferido, ele volta a um Braseiro que já conhece; sem nenhum, ao da cidade.
            c.wounded_explores = 0
            hub_brazier = BRAZIER_FOR_LOCATION[MAP_REGION_HUBS[region_key]]
            options = [
                known
                for known in sorted(known_braziers)
                if await self._brazier_local_open(s, c.id, BRAZIER_DETAILS[known][0])
            ] or [hub_brazier]
            brazier_id = options[_draw_int(seed, "wounded-brazier-pick", len(options))]
            await self._ensure(s, Brazier, character_id=c.id, brazier_id=brazier_id)
            return [("brazier", brazier_id, f"🔥 {BRAZIER_DETAILS[brazier_id][1]} reencontrado.")]
        else:
            c.wounded_explores += 1
        if missing and _draw_int(seed, "hub-brazier", 100) < brazier_find_percent(
            len(known_braziers)
        ):
            brazier_id = missing[_draw_int(seed, "hub-brazier-pick", len(missing))]
            xp = await self._first_brazier_xp(s, c, brazier_id)
            await self._ensure(s, Brazier, character_id=c.id, brazier_id=brazier_id)
            name = BRAZIER_DETAILS[brazier_id][1]
            line = f"🔥 {name} descoberto."
            if xp:
                line = f"✨ XP · {xp}\n{line}"
                await consolidate_character_level(s, c)
            found.append(("brazier", brazier_id, line))

        families = REGION_DISCOVERABLE_DUNGEONS.get(region_key, ())
        unlock_of = {f: DUNGEON_FAMILIES[f].discovery_unlock for f in families}
        known_unlocks = set(
            (
                await s.scalars(
                    select(Unlock.unlock_id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id.in_(tuple(unlock_of.values())),
                    )
                )
            ).all()
        )
        known_count = sum(1 for f in families if unlock_of[f] in known_unlocks)
        missing_dungeons = [f for f in families if unlock_of[f] not in known_unlocks]
        if missing_dungeons and _draw_int(seed, "hub-dungeon", 100) < dungeon_find_percent(
            known_count
        ):
            family_id = missing_dungeons[_draw_int(seed, "hub-dungeon-pick", len(missing_dungeons))]
            await self._ensure(s, Unlock, character_id=c.id, unlock_id=unlock_of[family_id])
            line = f"🗝️ Masmorra descoberta: {DUNGEON_FAMILIES[family_id].name}."
            # v1.14 (pedido do Pedro, 2026-12-16): a Masmorra achada no sorteio dá o mesmo XP
            # do evento do Local (8% do nível de referência), uma vez, na primeira descoberta.
            reference = HUB_DUNGEON_XP_REFERENCE.get(family_id)
            if reference is not None:
                xp = _fixed_percent_xp(reference, "0.08")
                c.xp += xp
                line = f"✨ XP · {xp}\n{line}"
                await consolidate_character_level(s, c)
            found.append(("dungeon", family_id, line))
        return found

    async def _grant_hub_discovery(
        self, s, c, attempt_local_id: str, seed: str, found, location: str
    ):
        """Resultado do Desbravar quando só Braseiro e/ou Masmorra foram achados."""
        kind, key, _line = found[0]
        text = "\n".join(line for _k, _i, line in found)
        attempt = ExplorationAttempt(
            character_id=c.id,
            local_id=attempt_local_id,
            ruleset_version=RULESET,
            seed=seed,
            category="great_discovery",
            result_id=f"explore.hub.{kind}.{key}",
            status="completed",
            state_version=1,
            completed_at=datetime.now(UTC),
            progress={
                "result_text": text,
                "hub_discoveries": [[k, i] for k, i, _l in found],
                "settled": True,
            },
        )
        s.add(attempt)
        await s.flush()
        await record_contribution(s, c, "desbravar", f"desbravar:{attempt.id}")
        return await self._attempt_view(s, c, attempt, location=location)

    async def _grant_region_passage(
        self,
        s,
        c,
        attempt_local_id: str,
        seed: str,
        region_key: str,
        location: str,
        extra_lines: list[str] | None = None,
    ):
        """Registra a Passagem e concede o Braseiro do 1º Local, sem trava de nível."""
        s.add(RegionPassage(character_id=c.id, region_key=region_key))
        await self._ensure(s, Brazier, character_id=c.id, brazier_id=PASSAGE_BRAZIER[region_key])
        # 8% do XP do nível de referência da Região onde a Passagem foi achada (10, 20...),
        # decisão do autor 2026-12-26.
        origin = REGION_ORDER[REGION_ORDER.index(region_key) - 1]
        xp = _fixed_percent_xp(REGION_MAX_LEVEL[origin], "0.08")
        c.xp += xp
        await consolidate_character_level(s, c)
        text = "\n".join([passage_text(region_key), f"✨ XP · {xp}", *(extra_lines or [])])
        attempt = ExplorationAttempt(
            character_id=c.id,
            local_id=attempt_local_id,
            ruleset_version=RULESET,
            seed=seed,
            category="great_discovery",
            result_id=passage_result_id(region_key),
            status="completed",
            state_version=1,
            completed_at=datetime.now(UTC),
            progress={"result_text": text, "region_passage": region_key, "settled": True},
        )
        s.add(attempt)
        await s.flush()
        # O Despertar dos Flagelos §4.2: Desbravar concluído +1, uma vez por tentativa.
        await record_contribution(s, c, "desbravar", f"desbravar:{attempt.id}")
        return await self._attempt_view(s, c, attempt, location=location)

    async def _map_brazier_gate(self, s, c, location: str) -> bool:
        """Travas de Missão do Braseiro de destino, as mesmas da Travessia."""
        if location in {CHARNECA, BOSQUE, RUINS}:
            location_id = location_id_for_label(location)
            return location_id is not None and await self._has_location(s, c.id, location_id)
        if location in {VDE_GARGANTA, VDE_VIGILIA, VDE_MATA, VDE_BAIXIOS}:
            if not await self._p7_completed(s, c.id):
                return False
        if location == VDE_MATA:
            return await self._p8_started_or_completed(s, c.id)
        if location == VDE_BAIXIOS:
            return await self._p9_started_or_completed(s, c.id)
        if location == VDE_CLAUSTRO:
            return await self._p10_started_or_completed(s, c.id)
        nareth_mission = {
            NARETH_CANAIS: "P14",
            NARETH_CAMPOS: "P15",
            NARETH_OBSERVATORIO: "P16",
        }.get(location)
        if nareth_mission is not None:
            return await self._nareth_mission_started_or_completed(s, c.id, nareth_mission)
        if location == ALTOS_ESCARPA_LABEL:
            return bool(
                c.level >= 41 and await self._nareth_mission_completed(s, c.id, "P24")
            )
        discovered = {
            ALTOS_ABRIGO_LABEL: ALTOS_ABRIGO_LOCATION,
            ALTOS_PONTES_LABEL: ALTOS_PONTES_LOCATION,
            ALTOS_PEDREIRAS_LABEL: ALTOS_PEDREIRAS_LOCATION,
            ALTOS_BASTILHA_LABEL: ALTOS_BASTILHA_LOCATION,
            CONFINS_MARCHA_LABEL: CONFINS_MARCHA_LOCATION,
            CONFINS_ULTIMO_REFUGIO_LABEL: CONFINS_ULTIMO_REFUGIO_LOCATION,
            CONFINS_ESTRADAS_AUSENTES_LABEL: CONFINS_ESTRADAS_AUSENTES_LOCATION,
            CONFINS_FRATURAS_LIMIAR_LABEL: CONFINS_FRATURAS_LIMIAR_LOCATION,
            CONFINS_NO_CENTRAL_LABEL: CONFINS_NO_CENTRAL_LOCATION,
        }.get(location)
        if discovered is not None:
            return await self._has_location(s, c.id, discovered)
        return True

    async def _map_region_braziers(self, s, c, world, region_key: str) -> list[str]:
        """Braseiros de chegada do teleporte do Mapa, o do hub primeiro.

        Só Regiões liberadas pela história ou pela Passagem, e nunca a Região atual.
        O Braseiro concedido pela Passagem dispensa as travas de Missão do Local.
        """
        if (
            region_key not in REGION_NAMES
            or world.location not in TRAVEL_LOCATIONS
            or world.location in {VDE_BERCO, NARETH_CAMARA_LABEL}
            or self._travel_region(world.location) == region_key
        ):
            return []
        passage = await self._region_passage_found(s, c.id, region_key)
        if not passage and not await self._region_story_open(s, c, region_key):
            return []
        known = set(
            (
                await s.scalars(select(Brazier.brazier_id).where(Brazier.character_id == c.id))
            ).all()
        )
        candidates: list[str] = []
        for brazier_id, (location, _label) in BRAZIER_DETAILS.items():
            if brazier_id not in known or self._travel_region(location) != region_key:
                continue
            if passage and brazier_id == PASSAGE_BRAZIER.get(region_key):
                candidates.append(brazier_id)
            elif await self._map_brazier_gate(s, c, location):
                candidates.append(brazier_id)
        hub = MAP_REGION_HUBS.get(region_key)
        candidates.sort(key=lambda item: BRAZIER_DETAILS[item][0] != hub)
        return candidates

    @staticmethod
    def _travel_region(location: str) -> str:
        if location in CONFINS_LOCATIONS or location == CONFINS_CAMARA_REGENCIA_LABEL:
            return "confins"
        if location in ALTOS_LOCATIONS:
            return "altos"
        if location in VARZEAS_LOCATIONS:
            return "varzeas"
        if location in VDE_LOCATIONS:
            return "vde"
        if location in NARETH_LOCATIONS:
            return "nareth"
        return "tdo"

    async def _tdo_local_open(self, s, c, location: str) -> bool:
        """Charneca/Bosque/Ruínas abertas: legado por Missão concluída ou descoberta.

        Descoberto por Explorar abre o Local, salvo enquanto a Missão que o usa
        (P2/P3/P4) está em andamento: ela tem a própria tela (bloco D reescreve).
        """
        legacy_ok = {
            CHARNECA: lambda: self._p2_completed(s, c.id),
            BOSQUE: lambda: self._p3_completed(s, c.id),
        }.get(location)
        if legacy_ok is not None and await legacy_ok():
            return True
        if location == RUINS and (
            await self._p4_completed(s, c.id) and await self._has_location(s, c.id, RUINS_LOCATION)
        ):
            return True
        location_id = location_id_for_label(location)
        if location_id is None or not await self._has_location(s, c.id, location_id):
            return False
        active_mission = None
        return active_mission is None

    async def _tdo_discovered_ids(self, s, character_id) -> set[str]:
        return set(
            (
                await s.scalars(
                    select(LocationDiscovery.location_id).where(
                        LocationDiscovery.character_id == character_id
                    )
                )
            ).all()
        )

    async def tdo_known_locations(self, actor: int) -> tuple[str, ...]:
        """Rótulos dos Locais das Terras do Ocaso que o personagem já descobriu."""
        async with self.sessions() as s:
            c = await self._character(s, actor)
            if c is None:
                return ()
            ids = await self._tdo_discovered_ids(s, c.id)
            return tuple(
                label for label, location_id in HUB_LOCALS
                if label == ROAD or location_id in ids
            )

    async def _tdo_hub_gate(self, s, c, origin: str, destination: str) -> bool:
        """Aresta Refúgio/Local; P1 step 1 can route from the starting hub to Road.

        Voltar ao Refúgio vale de qualquer Local. Custo zero e sem combate (o
        chamador já recusa atividade em primeiro plano).
        """
        if destination == REFUGE:
            return origin in HUB_DESTINATION_LABELS and origin != REFUGE
        ids = await self._tdo_discovered_ids(s, c.id)
        return destination in hub_destinations(origin, ids)

    async def _p6_completed(self, s, character_id) -> bool:
        # Missões removidas (decisão do autor 2026-12-02): sem trava de missão.
        return True

    async def _has_location(self, s, character_id, location_id) -> bool:
        return bool(
            await s.scalar(
                select(LocationDiscovery.id).where(
                    LocationDiscovery.character_id == character_id,
                    LocationDiscovery.location_id == location_id,
                )
            )
        )

    async def latest_explorable_local(self, s, c, region: str) -> str | None:
        """The most advanced Local of ``region`` where Desbravar is released (Crônica)."""
        for local_id in reversed(REGIONS_BY_NAME[region].locals):
            world = SimpleNamespace(
                region=region, location=hunt_profile_for_local_id(local_id).label
            )
            if await self._available_local_profile(s, c, world, "explore") is not None:
                return local_id
        return None

    async def _pvpve_local_profile(self, s, c, world, source_type: str):
        """Perfil do Local de quem está numa fila PvPvE.

        A fila ``manual`` agora só nasce do Desbravar (Entrega 2b): vale o portão do
        Desbravar, e a Câmara do Poente usa as Ruínas do Vigia.
        """
        if source_type == "manual":
            if world is not None and world.location == CAMARA:
                return RUINS_PROFILE
            return await self._available_local_profile(s, c, world, "explore")
        return await self._available_local_profile(s, c, world, "hunt")

    async def _hub_desbravar_profile(self, s, c, world):
        """Desbravar no Refúgio e nas vilas (decisão do autor 2026-12-02).

        O hub usa as listas de criaturas e eventos dos Locais da própria Região.
        Sem nível mínimo (decisão do autor 2026-12-03); nenhum número novo.
        """
        delegates = HUB_DESBRAVAR_DELEGATES.get(world.location)
        if not delegates:
            return None
        eligible = [
            HUNT_PROFILES[local_id]
            for local_id, min_level in delegates
            if c.level >= min_level and local_id in HUNT_PROFILES
        ]
        if not eligible and await self._region_passage_found(
            s, c.id, self._travel_region(world.location)
        ):
            # A Passagem libera o Desbravar na vila de chegada, sem trava de nível.
            eligible = [HUNT_PROFILES[delegates[0][0]]]
        return random.choice(eligible) if eligible else None

    async def _available_local_profile(self, s, c, world, activity_kind: str):
        profile = hunt_profile_for_location(world.location) if world is not None else None
        if (
            world is not None
            and activity_kind == "explore"
            and world.location in HUB_DESBRAVAR_DELEGATES
        ):
            return await self._hub_desbravar_profile(s, c, world)
        if profile is None:
            return None
        if profile.local_id in {CHARNECA_LOCATION, BOSQUE_LOCATION, RUINS_LOCATION}:
            # v1.0.18 (33.16 crit. 5): Local descoberto tem Caçada e Desbravar sem Missão
            # nem nível mínimo; o portão é só a descoberta.
            if not await self._has_location(s, c.id, profile.local_id):
                return None
        elif profile.local_id == VDE_GARGANTA_LOCATION:
            if not await self._p7_completed(s, c.id):
                return None
        elif profile.local_id == VDE_MATA_LOCATION:
            if c.level < 13:
                return None
            if activity_kind == "hunt" and not await self._p8_completed(s, c.id):
                return None
            if activity_kind == "explore" and not await self._p8_started_or_completed(s, c.id):
                return None
        elif profile.local_id == VDE_BAIXIOS_LOCATION:
            if c.level < 15 or not await self._p9_started_or_completed(s, c.id):
                return None
            if activity_kind == "hunt" and not await self._p9_completed(s, c.id):
                return None
        elif profile.local_id == VDE_CLAUSTRO_LOCATION:
            if c.level < 18 or not await self._p10_started_or_completed(s, c.id):
                return None
            if activity_kind == "hunt" and not await self._p10_completed(s, c.id):
                return None
        elif profile.local_id == NARETH_CAMPINAS_LOCATION:
            if (
                c.level < 21
                or world.region != NARETH_REGION
                or not await self._p12_completed(s, c.id)
                or not await self._nareth_region_open(s, c.id)
            ):
                return None
            if activity_kind == "hunt" and not await self._nareth_p13_completed(s, c.id):
                return None
        elif profile.local_id == NARETH_POSTO_LOCATION:
            return None
        elif profile.local_id == NARETH_CANAIS_LOCATION:
            if world.region != NARETH_REGION or not await self._nareth_mission_started_or_completed(s, c.id, "P14"):
                return None
            if activity_kind == "hunt" and not await self._nareth_mission_completed(s, c.id, "P14"):
                return None
        elif profile.local_id == NARETH_CAMPOS_LOCATION:
            if world.region != NARETH_REGION or not await self._nareth_mission_started_or_completed(s, c.id, "P15"):
                return None
            if activity_kind == "hunt" and not await self._nareth_mission_completed(s, c.id, "P15"):
                return None
        elif profile.local_id == NARETH_OBSERVATORIO_LOCATION:
            if world.region != NARETH_REGION or not await self._nareth_mission_started_or_completed(s, c.id, "P16"):
                return None
            if activity_kind == "hunt" and not await self._nareth_mission_completed(s, c.id, "P16"):
                return None
        elif profile.local_id == VARZEAS_DIQUES_LOCATION:
            if (
                world.region != VARZEAS_REGION
                or c.level < 31
                or not await self._nareth_mission_completed(s, c.id, "P19")
            ):
                return None
        elif profile.local_id == VARZEAS_BREJOS_LOCATION:
            if (
                world.region != VARZEAS_REGION
                or c.level < 33
                or not await self._nareth_mission_completed(s, c.id, "P20")
            ):
                return None
        elif profile.local_id == VARZEAS_HORTOS_LOCATION:
            if (
                world.region != VARZEAS_REGION
                or c.level < 35
                or not await self._nareth_mission_started_or_completed(s, c.id, "P21")
            ):
                return None
        elif profile.local_id == VARZEAS_GALERIAS_LOCATION:
            if (
                world.region != VARZEAS_REGION
                or c.level < 37
                or not await self._nareth_mission_started_or_completed(s, c.id, "P22")
            ):
                return None
            if activity_kind == "hunt" and not await self._nareth_mission_completed(s, c.id, "P22"):
                return None
        elif profile.local_id == ALTOS_ESCARPA_LOCATION:
            if (
                world.region != ALTOS_REGION
                or c.level < 41
                or not await self._nareth_mission_completed(s, c.id, "P25")
                or not await self._has_location(s, c.id, ALTOS_ESCARPA_LOCATION)
            ):
                return None
        elif profile.local_id == ALTOS_PONTES_LOCATION:
            if (
                world.region != ALTOS_REGION
                or c.level < 43
                or not await self._nareth_mission_completed(s, c.id, "P25")
                or not await self._nareth_mission_completed(s, c.id, "P26")
                or not await self._has_location(s, c.id, ALTOS_PONTES_LOCATION)
            ):
                return None
        elif profile.local_id == ALTOS_PEDREIRAS_LOCATION:
            if (
                world.region != ALTOS_REGION
                or c.level < 45
                or not await self._nareth_mission_completed(s, c.id, "P26")
                or not await self._nareth_mission_completed(s, c.id, "P27")
                or not await self._has_location(s, c.id, ALTOS_PEDREIRAS_LOCATION)
            ):
                return None
        elif profile.local_id == ALTOS_BASTILHA_LOCATION:
            if (
                world.region != ALTOS_REGION
                or c.level < 47
                or not await self._nareth_mission_completed(s, c.id, "P27")
                or not await self._nareth_mission_completed(s, c.id, "P28")
                or not await self._has_location(s, c.id, ALTOS_BASTILHA_LOCATION)
            ):
                return None
        elif profile.local_id == CONFINS_MARCHA_LOCATION:
            if (
                world.region != CONFINS_REGION
                or c.level < 51
                or not await self._nareth_mission_completed(s, c.id, "P30")
                or not await self._nareth_mission_completed(s, c.id, "P31")
                or not await self._has_location(s, c.id, CONFINS_MARCHA_LOCATION)
            ):
                return None
        elif profile.local_id == CONFINS_ESTRADAS_AUSENTES_LOCATION:
            if (
                world.region != CONFINS_REGION
                or c.level < 53
                or not await self._nareth_mission_completed(s, c.id, "P31")
                or not await self._nareth_mission_completed(s, c.id, "P32")
                or not await self._has_location(s, c.id, CONFINS_ESTRADAS_AUSENTES_LOCATION)
            ):
                return None
        elif profile.local_id == CONFINS_FRATURAS_LIMIAR_LOCATION:
            if (
                world.region != CONFINS_REGION
                or c.level < 55
                or not await self._nareth_mission_completed(s, c.id, "P32")
                or not await self._nareth_mission_completed(s, c.id, "P33")
                or not await self._has_location(s, c.id, CONFINS_FRATURAS_LIMIAR_LOCATION)
            ):
                return None
        elif profile.local_id == CONFINS_NO_CENTRAL_LOCATION:
            if (
                world.region != CONFINS_REGION
                or c.level < 57
                or not await self._nareth_mission_completed(s, c.id, "P33")
                or not await self._nareth_mission_completed(s, c.id, "P34")
                or not await self._has_location(s, c.id, CONFINS_NO_CENTRAL_LOCATION)
            ):
                return None
        if profile.local_id in TDO_HUB_PROFILE_IDS:
            return profile
        unlock_id = profile.hunt_unlock if activity_kind == "hunt" else profile.explore_unlock
        if not await s.scalar(
            select(Unlock).where(
                Unlock.character_id == c.id,
                Unlock.unlock_id == unlock_id,
            )
        ):
            return None
        if activity_kind == "hunt" and profile.local_id in {
            VDE_GARGANTA_LOCATION,
            VDE_MATA_LOCATION,
            VDE_BAIXIOS_LOCATION,
            VDE_CLAUSTRO_LOCATION,
            NARETH_CAMPINAS_LOCATION,
            NARETH_CANAIS_LOCATION,
            NARETH_CAMPOS_LOCATION,
            NARETH_OBSERVATORIO_LOCATION,
            VARZEAS_DIQUES_LOCATION,
            VARZEAS_BREJOS_LOCATION,
            VARZEAS_HORTOS_LOCATION,
            VARZEAS_GALERIAS_LOCATION,
            ALTOS_ESCARPA_LOCATION,
            ALTOS_PONTES_LOCATION,
            ALTOS_PEDREIRAS_LOCATION,
            ALTOS_BASTILHA_LOCATION,
            CONFINS_MARCHA_LOCATION,
            CONFINS_ESTRADAS_AUSENTES_LOCATION,
            CONFINS_FRATURAS_LIMIAR_LOCATION,
            CONFINS_NO_CENTRAL_LOCATION,
        } and any(
            creature_id not in MATERIAL_POOLS for creature_id, _ in profile.creature_weights
        ):
            # Fail closed if any regional Hunt/Round creature lacks its
            # authoritative basic-material pool.
            return None
        return profile

    def _region_name_of_local(self, local_id) -> str:
        return REGION_NAMES[self._travel_region(_location_label(local_id))]

    def _drop_road_xp(self, c, activity, context) -> None:
        """Derrota (ou abandono por inatividade) numa luta de Região: parte do XP cai."""
        if context is not None:
            apply_pve_death(
                c, SCOPE_REGION, self._region_name_of_local(context.local_id), f"road:{activity.id}"
            )

    async def recover_normal_pve_defeat(self, s, c, local_id, world=None):
        """Apply the shared regional recovery rule to a normal PvE defeat."""
        return await self._recover_normal_pve_defeat(s, c, local_id, world)

    async def _recover_normal_pve_defeat(self, s, c, local_id, world=None):
        """Apply the regional destination rule for normal open-world PvE defeats."""
        # Derrota não restaura o HP: o personagem tomba com 0 (pedido do Pedro, v1.93) e
        # só recupera em Braseiro ou Poção.
        c.hp = 0
        if local_id == CAMARA_LOCATION:
            # 33.4: a Câmara não tem Braseiro; a recuperação é no Refúgio do Ocaso.
            if world is None:
                world = await s.scalar(
                    select(WorldState).where(WorldState.character_id == c.id).with_for_update()
                )
            if world is not None:
                world.region = REGION
                world.location = REFUGE
            await self._ensure_refuge_brazier(s, c)
            return BRAZIER_DETAILS[BRAZIER_FOR_LOCATION[REFUGE]][1], REFUGE
        # Decisão do autor 2026-12-28: a queda leva ao Braseiro descoberto mais próximo na
        # Região (o do próprio Local, ou o de um Local anterior); sem nenhum, ao da cidade.
        location = _location_label(local_id)
        region_key = self._travel_region(location)
        hub_location = MAP_REGION_HUBS[region_key]
        if world is None:
            world = await s.scalar(
                select(WorldState).where(WorldState.character_id == c.id).with_for_update()
            )
        region_locations = [
            place for place in BRAZIER_FOR_LOCATION if self._travel_region(place) == region_key
        ]
        nearest_first = (
            region_locations[region_locations.index(location) :: -1]
            if location in region_locations
            else []
        )
        discovered = set(
            await s.scalars(select(Brazier.brazier_id).where(Brazier.character_id == c.id))
        )
        # Decisão do Pedro 2027-01-01: a queda só leva a Local já descoberto. O Desbravar do
        # Refúgio acha Braseiro de Local não descoberto, e lá o botão não respondia.
        recovery_location = hub_location
        for place in nearest_first:
            if place == hub_location:
                break
            if BRAZIER_FOR_LOCATION[place] not in discovered:
                continue
            if not await self._brazier_local_open(s, c.id, place):
                continue
            recovery_location = place
            break
        if world is not None:
            world.region = REGION_NAMES[region_key]
            world.location = recovery_location
        if recovery_location == hub_location:
            await self._ensure_hub_brazier(s, c, hub_location)
        return BRAZIER_DETAILS[BRAZIER_FOR_LOCATION[recovery_location]][1], recovery_location

    async def first_steps(self, actor: int) -> frozenset[str] | None:
        """Primeiros Passos já feitos; None quando não há personagem."""
        async with self.sessions() as s:
            character_id = await s.scalar(
                select(Character.id).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            return None if character_id is None else await done_first_steps(s, character_id)

    async def _brazier_local_open(self, s, character_id, place: str) -> bool:
        """O Local deste Braseiro já foi descoberto (só Charneca, Bosque e Ruínas têm trava)."""
        gated = {CHARNECA: CHARNECA_LOCATION, BOSQUE: BOSQUE_LOCATION, RUINS: RUINS_LOCATION}
        return place not in gated or await self._has_location(s, character_id, gated[place])

    async def _ensure_refuge_brazier(self, s, c) -> None:
        """Registra o Braseiro do Refúgio quando a derrota recua o personagem para lá.

        O prólogo só grava o Braseiro da Estrada; sem esta linha o Descansar da tela
        de Derrota era recusado ("descanso não está disponível neste Braseiro").
        """
        await self._ensure_hub_brazier(s, c, REFUGE)

    async def _ensure_hub_brazier(self, s, c, hub_location: str) -> None:
        """Registra o Braseiro do refúgio da Região em que o personagem está."""
        await self._ensure(
            s, Brazier, character_id=c.id, brazier_id=BRAZIER_FOR_LOCATION[hub_location]
        )

    async def _record_ttk(
        self, s, c, context, combat, *, source, abandoned_activity=None
    ) -> None:
        """Beta TTK telemetry (docs/TTK_DESENHO.md): observation only, never raises.

        PvPvE prey hunts are out of scope, so a context bound to a collision is skipped.
        """
        if context is None or context.pvpve_collision_id is not None:
            return
        try:
            region_id = self._travel_region(_location_label(context.local_id))
            if abandoned_activity is not None:
                await record_abandoned_hunt(
                    s, c, abandoned_activity, context, region_id=region_id, source=source
                )
                return
            await record_hunt(
                s,
                c,
                context,
                combat,
                source=source,
                region_id=region_id,
                started_at=context.started_at,
            )
        except Exception:
            logging.getLogger(__name__).warning("TTK telemetry skipped", exc_info=True)

    async def _settle_road_defeat(
        self, s, c, activity, combat, world, *, context=None, record=None
    ):
        """Settle a terminal manual-Hunt or combat-Exploration defeat once.

        Road combat can already be terminal when it is created: the shared combat
        engine resolves opening enemy actions before returning the initial state.
        Route that case through the same failure receipt and regional recovery used
        after a player action so it cannot remain an active foreground forever.
        """
        if activity.status != "active":
            return await self._result_view_for_activity(s, c, activity, world)
        if record is not None:
            record.snapshot = encode(combat)
        activity.status = "failed"
        activity.state_version = combat.version
        if activity.content_id == HUNT_CONTENT:
            # Caçada debita 1 Vigor sempre, inclusive na derrota (decisão de 2026-11-30).
            await reconcile_character_vigor(s, c)
            spend_action_vigor(c)
        activity.last_valid_action_at = datetime.now(UTC)
        c.hp = combat.fighters["player"].hp
        if context is None:
            context = await s.scalar(
                select(HuntContext)
                .where(HuntContext.game_activity_id == activity.id)
                .with_for_update()
            )
        if context is not None:
            await self._record_bestiary_combat_events(s, c.id, context, combat)
            await self._record_ttk(s, c, context, combat, source=_ttk_source(activity))
        self._drop_road_xp(c, activity, context)
        recovery_brazier, recovery_location = await self._recover_normal_pve_defeat(
            s,
            c,
            context.local_id if context is not None else None,
            world,
        )
        if context is not None and context.pvpve_collision_id is not None:
            await self.pvpve.finish_prey_member(
                s, context.pvpve_collision_id, c.id, victory=False
            )
        if activity.content_id == EXPLORE_CONTENT:
            attempt = await s.scalar(
                select(ExplorationAttempt)
                .where(ExplorationAttempt.activity_id == activity.id)
                .with_for_update()
            )
            if attempt is not None:
                attempt.status = "failed"
                attempt.completed_at = datetime.now(UTC)
                attempt.progress = {
                    **(attempt.progress or {}),
                    "receipt_text": "A exploração foi interrompida.",
                    **(
                        {
                            "recovery_brazier": recovery_brazier,
                            "recovery_location": recovery_location,
                        }
                        if recovery_brazier is not None
                        else {}
                    ),
                    "settled": True,
                }
                await consolidate_character_level(s, c)
                return await self._attempt_view(s, c, attempt)
        await consolidate_character_level(s, c)
        return await self._hunt_defeat_view(s, c, activity, context)

    async def _record_charneca_habitat(self, s, character_id, creature_id, profile):
        if profile.local_id not in {CHARNECA_LOCATION, BOSQUE_LOCATION, RUINS_LOCATION}:
            return False
        entry = await s.scalar(
            select(BestiaryEntry)
            .where(
                BestiaryEntry.character_id == character_id,
                BestiaryEntry.creature_id == creature_id,
            )
            .with_for_update()
        )
        if entry is None:
            return False
        return await self._add_bestiary_evidence(
            s,
            entry,
            character_id,
            creature_id,
            f"habitat:{profile.local_id}",
            "habitat",
            3,
        )

    async def _road_blocking_view(self, s, c):
        """Return the authoritative Road foreground/result before new callbacks run."""
        active = await s.scalar(
            select(GameActivity)
            .where(GameActivity.character_id == c.id, GameActivity.status == "active")
            .with_for_update()
        )
        if active is not None:
            if active.content_id not in {
                HUNT_CONTENT,
                GROUP_HUNT_CONTENT,
                PVPVE_QUEUE_CONTENT,
                PVPVE_CONTENT,
                EXPLORE_CONTENT,
            }:
                return None
            if active.content_id == GROUP_HUNT_CONTENT:
                return await self.group_hunts.view_for_activity(s, c, active)
            if active.content_id in {PVPVE_QUEUE_CONTENT, PVPVE_CONTENT}:
                return await self.pvpve.view_for_activity(s, c, active)
            if self._expired(active):
                return await self._expire_activity(s, c, active)
            if active.content_id == HUNT_CONTENT:
                return await self.pvpve.victory_view(s, c, active) or await self._combat_view(
                    s, c, active
                )
            attempt = await s.scalar(
                select(ExplorationAttempt).where(ExplorationAttempt.activity_id == active.id)
            )
            if attempt is None or attempt.status == "active":
                return await self._combat_view(s, c, active)
            return await self._attempt_view(s, c, attempt)

        attempt = await s.scalar(
            select(ExplorationAttempt)
            .where(
                ExplorationAttempt.character_id == c.id,
                ExplorationAttempt.status.in_(("completed", "failed")),
                ExplorationAttempt.result_acknowledged.is_(False),
            )
            .order_by(ExplorationAttempt.completed_at.desc(), ExplorationAttempt.id.desc())
            .limit(1)
            .with_for_update()
        )
        if attempt is not None:
            return await self._attempt_view(s, c, attempt)

        pvpve_member = await s.scalar(
            select(PvpveCollisionMember)
            .join(PvpveCollision, PvpveCollision.id == PvpveCollisionMember.collision_id)
            .where(
                PvpveCollisionMember.character_id == c.id,
                PvpveCollisionMember.status == "defeated",
                PvpveCollisionMember.result_acknowledged.is_(False),
            )
            .order_by(PvpveCollision.created_at.desc(), PvpveCollision.id.desc())
            .limit(1)
            .with_for_update()
        )
        if pvpve_member is not None:
            activity = await s.get(GameActivity, pvpve_member.game_activity_id)
            if activity is not None:
                return await self.pvpve.view_for_activity(s, c, activity)

        context = await s.scalar(
            select(HuntContext)
            .join(GameActivity, HuntContext.game_activity_id == GameActivity.id)
            .where(
                HuntContext.character_id == c.id,
                GameActivity.content_id.in_((HUNT_CONTENT, GROUP_HUNT_CONTENT)),
                GameActivity.status.in_(("completed", "failed")),
                HuntContext.result_acknowledged.is_(False),
            )
            .order_by(GameActivity.last_valid_action_at.desc(), GameActivity.id.desc())
            .limit(1)
            .with_for_update()
        )
        if context is None:
            return None
        activity = await s.scalar(
            select(GameActivity).where(GameActivity.id == context.game_activity_id)
        )
        if activity is None:
            return None
        if activity.content_id == GROUP_HUNT_CONTENT:
            return await self.group_hunts.view_for_activity(s, c, activity)
        if activity.status == "completed":
            return await self._hunt_victory_view(s, c, activity)
        return await self._hunt_defeat_view(s, c, activity, context)

    async def _damage_dealt(self, s, activity_id) -> int:
        """Dano que o jogador causou na luta da atividade (lido do snapshot do combate)."""
        from asterion.infrastructure.db.models import CombatRecord, Encounter, GameActivity

        record = await s.scalar(
            select(CombatRecord)
            .join(Encounter, CombatRecord.encounter_id == Encounter.id)
            .where(Encounter.game_activity_id == activity_id)
        )
        if record is None:
            return 0
        activity = await s.get(GameActivity, activity_id)
        fight = decode(
            record.snapshot, record.id, activity.ruleset_version, activity.state_version
        )
        return sum(event.damage for event in fight.events if event.actor == "player")

    async def _hunt_defeat_view(self, s, c, activity, context=None):
        if context is None:
            context = await s.scalar(
                select(HuntContext).where(HuntContext.game_activity_id == activity.id)
            )
        recovery_brazier = recovery_location = None
        if context is not None and context.local_id in {
            CHARNECA_LOCATION,
            BOSQUE_LOCATION,
            RUINS_LOCATION,
        }:
            world = await s.scalar(select(WorldState).where(WorldState.character_id == c.id))
            if world is not None and world.location in {REFUGE, CHARNECA, BOSQUE, RUINS}:
                recovery_location = world.location
                brazier_id = BRAZIER_FOR_LOCATION[world.location]
                recovery_brazier = BRAZIER_DETAILS[brazier_id][1]
        elif context is not None:
            region_key = self._travel_region(_location_label(context.local_id))
            if region_key != "tdo":
                recovery_location = MAP_REGION_HUBS[region_key]
                recovery_brazier = BRAZIER_DETAILS[BRAZIER_FOR_LOCATION[recovery_location]][1]
        return RoadView(
            "hunt_defeat",
            c.id,
            _location_label(context.local_id if context is not None else None),
            activity_id=activity.id,
            damage_dealt=await self._damage_dealt(s, activity.id),
            vigor=c.vigor,
            max_vigor=c.max_vigor,
            recovery_brazier=recovery_brazier,
            recovery_location=recovery_location,
            fallen_xp=fallen_from(c, f"road:{activity.id}"),
            fallen_xp_place=c.fallen_xp_scope_id,
            route_available=(
                context is not None
                and (
                    (context.local_id == CHARNECA_LOCATION and recovery_location == REFUGE)
                    or (context.local_id == BOSQUE_LOCATION and recovery_location == CHARNECA)
                    or (
                        context.local_id == RUINS_LOCATION
                        and recovery_location in {BOSQUE, CHARNECA, REFUGE}
                    )
                )
            ),
        )

    @staticmethod
    def _expired(activity) -> bool:
        return bool(
            activity.last_valid_action_at
            and datetime.now(UTC) - activity.last_valid_action_at > ROAD_ACTIVITY_GRACE
        )

    async def _expire_activity(self, s, c, activity):
        """Resolve an abandoned Road foreground exactly once."""
        if activity.content_id == GROUP_HUNT_CONTENT:
            return await self.group_hunts.expire_from_road(s, c, activity)
        if activity.status != "active":
            world = await s.scalar(select(WorldState).where(WorldState.character_id == c.id))
            return await self._result_view_for_activity(s, c, activity, world)
        activity.status = "failed"
        activity.last_valid_action_at = datetime.now(UTC)
        if activity.content_id == HUNT_CONTENT:
            await reconcile_character_vigor(s, c)
            spend_action_vigor(c)
        context = await s.scalar(
            select(HuntContext).where(HuntContext.game_activity_id == activity.id)
        )
        await self._record_ttk(
            s, c, context, None, source=_ttk_source(activity), abandoned_activity=activity
        )
        if context is not None and context.pvpve_collision_id is not None:
            await self.pvpve.finish_prey_member(
                s, context.pvpve_collision_id, c.id, victory=False
            )
        self._drop_road_xp(c, activity, context)
        recovery_brazier, recovery_location = await self._recover_normal_pve_defeat(
            s,
            c,
            context.local_id if context is not None else None,
        )
        if activity.content_id == EXPLORE_CONTENT:
            attempt = await s.scalar(
                select(ExplorationAttempt)
                .where(ExplorationAttempt.activity_id == activity.id)
                .with_for_update()
            )
            if attempt is not None:
                attempt.status = "failed"
                attempt.completed_at = datetime.now(UTC)
                attempt.progress = {
                    **(attempt.progress or {}),
                    "receipt_text": "A exploração expirou por inatividade.",
                    **(
                        {
                            "recovery_brazier": recovery_brazier,
                            "recovery_location": recovery_location,
                        }
                        if recovery_brazier is not None
                        else {}
                    ),
                    "settled": True,
                }
                await consolidate_character_level(s, c)
                return await self._attempt_view(s, c, attempt)
        await consolidate_character_level(s, c)
        return await self._hunt_defeat_view(s, c, activity, context)

    async def _result_view_for_activity(self, s, c, activity, world):
        if activity.content_id == GROUP_HUNT_CONTENT:
            return await self.group_hunts.view_for_activity(s, c, activity)
        if activity.content_id == PVPVE_CONTENT:
            return await self.pvpve.view_for_activity(s, c, activity)
        if activity.content_id == HUNT_CONTENT:
            if activity.status == "completed":
                context = await s.scalar(
                    select(HuntContext).where(HuntContext.game_activity_id == activity.id)
                )
                if context is not None and not context.result_acknowledged:
                    return await self._hunt_victory_view(s, c, activity)
            else:
                context = await s.scalar(
                    select(HuntContext)
                    .where(HuntContext.game_activity_id == activity.id)
                    .with_for_update()
                )
                if context is not None and not context.result_acknowledged:
                    return await self._hunt_defeat_view(s, c, activity, context)
        elif activity.content_id == EXPLORE_CONTENT:
            attempt = await s.scalar(
                select(ExplorationAttempt).where(ExplorationAttempt.activity_id == activity.id)
            )
            if attempt is not None and not attempt.result_acknowledged:
                return await self._attempt_view(s, c, attempt)
        return await self._view_for_world(s, c, world) if world is not None else None

    async def _combat_view(self, s, c, activity):
        if activity.content_id == GROUP_HUNT_CONTENT:
            return await self.group_hunts.view_for_activity(s, c, activity)
        encounter, record = await CombatRepository(s).combat(activity)
        combat = decode(
            record.snapshot, record.id, activity.ruleset_version, activity.state_version
        )
        context = await s.scalar(
            select(HuntContext).where(HuntContext.game_activity_id == activity.id)
        )
        stock = (
            await s.scalars(
                select(ConsumableStack)
                .where(
                    ConsumableStack.character_id == c.id,
                    ConsumableStack.belt_quantity > 0,
                )
                .order_by(ConsumableStack.consumable_id)
            )
        ).all()
        stock_ids = tuple(row.consumable_id for row in stock)
        consumable_options = combat_consumable_options(combat, stock_ids)
        return RoadView(
            "combat",
            c.id,
            _location_label(context.local_id if context is not None else None),
            activity.id,
            encounter.id,
            record.id,
            combat,
            vigor=c.vigor,
            max_vigor=c.max_vigor,
            name=c.name,
            hp=c.hp,
            max_hp=c.max_hp,
            consumable_options=consumable_options,
            consumable_quantities=tuple((row.consumable_id, row.belt_quantity) for row in stock),
        )

    @staticmethod
    def _invalid_location_view(c, world) -> RoadView:
        """Render an unknown persisted location without inventing recovery state."""
        return RoadView(
            "invalid_location",
            c.id,
            world.location,
            vigor=c.vigor,
            max_vigor=c.max_vigor,
            name=c.name,
            hp=c.hp,
            max_hp=c.max_hp,
            hunt_enabled=False,
            explore_enabled=False,
            retry_available=False,
            explore_available=False,
            route_available=False,
            route_destinations=(),
            brazier_id=None,
            brazier_label=None,
            brazier_destinations=(),
        )

    async def _view_for_world(self, s, c, world):
        if world.location not in TRAVEL_LOCATIONS:
            return self._invalid_location_view(c, world)
        hunt_profile = hunt_profile_for_location(world.location)
        familiar = bool(
            hunt_profile
            and await s.scalar(
                select(Unlock).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == hunt_profile.round_familiarity,
                )
            )
        )
        explore_available = True
        known_brazier_ids = set(
            (await s.scalars(select(Brazier.brazier_id).where(Brazier.character_id == c.id))).all()
        )
        p7_complete = await self._p7_completed(s, c.id)
        p8_complete = await self._p8_completed(s, c.id)
        p8_started_or_complete = await self._p8_started_or_completed(s, c.id)
        p9_complete = await self._p9_completed(s, c.id)
        p9_started_or_complete = await self._p9_started_or_completed(s, c.id)
        p10_complete = await self._p10_completed(s, c.id)
        p10_started_or_complete = await self._p10_started_or_completed(s, c.id)
        berco_access = bool(
            await self._has_location(s, c.id, VDE_BERCO_LOCATION)
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == VDE_CLAUSTRO_BERCO_ROUTE,
                )
            )
            and True
        )
        p12_complete = await self._p12_completed(s, c.id)
        nareth_access = c.level >= 21 and p12_complete
        nareth_p13_complete = await self._nareth_p13_completed(s, c.id)
        nareth_p14_open = await self._nareth_mission_started_or_completed(s, c.id, "P14")
        nareth_p14_complete = await self._nareth_mission_completed(s, c.id, "P14")
        nareth_p15_open = await self._nareth_mission_started_or_completed(s, c.id, "P15")
        nareth_p15_complete = await self._nareth_mission_completed(s, c.id, "P15")
        nareth_p16_open = await self._nareth_mission_started_or_completed(s, c.id, "P16")
        nareth_p16_complete = await self._nareth_mission_completed(s, c.id, "P16")
        nareth_p17_open = await self._nareth_mission_started_or_completed(s, c.id, "P17")
        nareth_p18_complete = await self._nareth_mission_completed(s, c.id, "P18")
        varzeas_entry_open = bool(
            c.level >= 31
            and nareth_p18_complete
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == VARZEAS_REGION_ENTRY_UNLOCK,
                )
            )
        )
        varzeas_p19_open = await self._nareth_mission_started_or_completed(s, c.id, "P19")
        varzeas_p19_complete = await self._nareth_mission_completed(s, c.id, "P19")
        varzeas_p20_open = await self._nareth_mission_started_or_completed(s, c.id, "P20")
        varzeas_p20_complete = await self._nareth_mission_completed(s, c.id, "P20")
        varzeas_p21_open = await self._nareth_mission_started_or_completed(s, c.id, "P21")
        varzeas_p22_open = await self._nareth_mission_started_or_completed(s, c.id, "P22")
        varzeas_p22_complete = await self._nareth_mission_completed(s, c.id, "P22")
        varzeas_matrix_access = bool(
            c.level >= 39
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == VARZEAS_CAMARA_ACCESS_UNLOCK,
                )
            )
        )
        altos_entry_open = bool(
            c.level >= 41
            and await self._nareth_mission_completed(s, c.id, "P24")
        )
        altos_p25_complete = await self._nareth_mission_completed(s, c.id, "P25")
        altos_p26_complete = await self._nareth_mission_completed(s, c.id, "P26")
        altos_p27_complete = await self._nareth_mission_completed(s, c.id, "P27")
        altos_p28_complete = await self._nareth_mission_completed(s, c.id, "P28")
        altos_p29_complete = await self._nareth_mission_completed(s, c.id, "P29")
        confins_entry_open = bool(
            c.level >= 51
            and await self._nareth_mission_completed(s, c.id, "P30")
        )
        confins_p31_complete = await self._nareth_mission_completed(s, c.id, "P31")
        confins_p32_complete = await self._nareth_mission_completed(s, c.id, "P32")
        confins_p32_open = await self._nareth_mission_started_or_completed(s, c.id, "P32")
        confins_p33_complete = await self._nareth_mission_completed(s, c.id, "P33")
        confins_p33_open = await self._nareth_mission_started_or_completed(s, c.id, "P33")
        confins_p34_complete = await self._nareth_mission_completed(s, c.id, "P34")
        confins_p34_open = await self._nareth_mission_started_or_completed(s, c.id, "P34")
        confins_marcha_discovered = await self._has_location(
            s, c.id, CONFINS_MARCHA_LOCATION
        )
        confins_refuge_discovered = await self._has_location(
            s, c.id, CONFINS_ULTIMO_REFUGIO_LOCATION
        )
        confins_estradas_discovered = await self._has_location(
            s, c.id, CONFINS_ESTRADAS_AUSENTES_LOCATION
        )
        confins_fraturas_discovered = await self._has_location(
            s, c.id, CONFINS_FRATURAS_LIMIAR_LOCATION
        )
        confins_no_discovered = await self._has_location(
            s, c.id, CONFINS_NO_CENTRAL_LOCATION
        )
        confins_camara_access_open = bool(
            await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == CONFINS_CAMARA_REGENCIA_ACCESS_UNLOCK,
                )
            )
        )
        confins_camara_discovered = await self._has_location(
            s, c.id, CONFINS_CAMARA_REGENCIA_LOCATION
        )
        confins_estradas_access_open = bool(
            c.level >= 53
            and confins_p31_complete
            and confins_p32_open
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == CONFINS_ESTRADAS_ACCESS_UNLOCK,
                )
            )
        )
        confins_fraturas_access_open = bool(
            c.level >= 55
            and confins_p32_complete
            and confins_p33_open
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == CONFINS_FRATURAS_ACCESS_UNLOCK,
                )
            )
        )
        confins_no_access_open = bool(
            c.level >= 57
            and confins_p33_complete
            and confins_p34_open
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == CONFINS_NO_CENTRAL_ACCESS_UNLOCK,
                )
            )
        )
        altos_escarpa_discovered = await self._has_location(s, c.id, ALTOS_ESCARPA_LOCATION)
        altos_abrigo_discovered = await self._has_location(s, c.id, ALTOS_ABRIGO_LOCATION)
        altos_pontes_discovered = await self._has_location(s, c.id, ALTOS_PONTES_LOCATION)
        altos_pedreiras_discovered = await self._has_location(s, c.id, ALTOS_PEDREIRAS_LOCATION)
        altos_bastilha_discovered = await self._has_location(s, c.id, ALTOS_BASTILHA_LOCATION)
        altos_pontes_access_open = bool(
            c.level >= 43
            and altos_p25_complete
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == ALTOS_PONTES_ACCESS_UNLOCK,
                )
            )
        )
        altos_pedreiras_access_open = bool(
            c.level >= 45
            and altos_p26_complete
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == ALTOS_PEDREIRAS_ACCESS_UNLOCK,
                )
            )
        )
        altos_bastilha_access_open = bool(
            c.level >= 47
            and altos_p27_complete
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == ALTOS_BASTILHA_ACCESS_UNLOCK,
                )
            )
        )
        altos_coracao_access_open = bool(
            altos_p29_complete
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == ALTOS_CORACAO_ACCESS_UNLOCK,
                )
            )
        )
        varzeas_inner_route_open = bool(
            varzeas_p19_open
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == VARZEAS_DIQUES_PORTO_ROUTE,
                )
            )
        )
        varzeas_brejos_route_open = bool(
            varzeas_p20_open
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == VARZEAS_PORTO_BREJOS_ROUTE,
                )
            )
        )
        varzeas_hortos_route_open = bool(
            c.level >= 35
            and varzeas_p20_complete
            and varzeas_p21_open
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == VARZEAS_BREJOS_HORTOS_ROUTE,
                )
            )
        )
        varzeas_galerias_route_open = bool(
            c.level >= 37
            and varzeas_p22_open
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == VARZEAS_HORTOS_GALERIAS_ROUTE,
                )
            )
        )
        nareth_chamber_open = bool(
            nareth_p17_open
            and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == "region.nareth.camara_arconte.available",
                )
            )
        )
        if nareth_access:
            await self._ensure(s, Unlock, character_id=c.id, unlock_id=NARETH_REGION_UNLOCK)
        nareth_route_open = await self._nareth_p13_route_open(s, c.id)
        current_brazier = BRAZIER_FOR_LOCATION.get(world.location)
        brazier_id = current_brazier if current_brazier in known_brazier_ids else None
        brazier_label = BRAZIER_DETAILS[brazier_id][1] if brazier_id is not None else None
        brazier_destinations = tuple(
            (candidate_id, label, location)
            for candidate_id, (location, label) in BRAZIER_DETAILS.items()
            if candidate_id in known_brazier_ids and location != world.location
            and self._travel_region(location) == self._travel_region(world.location)
            and (location not in {VDE_GARGANTA, VDE_VIGILIA, VDE_MATA, VDE_BAIXIOS} or p7_complete)
            and (location != VDE_MATA or p8_started_or_complete)
            and (location != VDE_BAIXIOS or p9_started_or_complete)
            and (location != VDE_CLAUSTRO or p10_started_or_complete)
            and (location != NARETH_CANAIS or nareth_p14_open)
            and (location != NARETH_CAMPOS or nareth_p15_open)
            and (location != NARETH_OBSERVATORIO or nareth_p16_open)
            and (location != ALTOS_ESCARPA_LABEL or altos_entry_open)
            and (location != ALTOS_ABRIGO_LABEL or altos_abrigo_discovered)
            and (location != ALTOS_PONTES_LABEL or altos_pontes_discovered)
            and (location != ALTOS_PEDREIRAS_LABEL or altos_pedreiras_discovered)
            and (location != ALTOS_BASTILHA_LABEL or altos_bastilha_discovered)
            and (location != CONFINS_MARCHA_LABEL or confins_marcha_discovered)
            and (location != CONFINS_ULTIMO_REFUGIO_LABEL or confins_refuge_discovered)
            and (location != CONFINS_ESTRADAS_AUSENTES_LABEL or confins_estradas_discovered)
            and (location != CONFINS_FRATURAS_LIMIAR_LABEL or confins_fraturas_discovered)
            and (location != CONFINS_NO_CENTRAL_LABEL or confins_no_discovered)
        ) if world.location not in {VDE_BERCO, NARETH_CAMARA_LABEL} else ()
        active_p3 = None
        active_p4 = None
        if active_p3 or active_p4:
            brazier_id = None
            brazier_label = None
            brazier_destinations = ()
        route_destinations: list[str] = []
        if not active_p3:
            if world.location == VDE_GARGANTA and p7_complete:
                route_destinations.append(VDE_VIGILIA)
            elif world.location == VDE_VIGILIA and p7_complete:
                route_destinations.append(VDE_GARGANTA)
                if (
                    c.level >= 13
                    and p8_started_or_complete
                    and await s.scalar(
                        select(Unlock.id).where(
                            Unlock.character_id == c.id,
                            Unlock.unlock_id == VDE_VIGILIA_MATA_ROUTE,
                        )
                    )
                ):
                    route_destinations.append(VDE_MATA)
            elif world.location == VDE_MATA and p7_complete:
                route_destinations.append(VDE_VIGILIA)
                if p9_started_or_complete and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VDE_MATA_BAIXIOS_ROUTE,
                    )
                ):
                    route_destinations.append(VDE_BAIXIOS)
            elif world.location == VDE_BAIXIOS and p9_started_or_complete:
                route_destinations.append(VDE_MATA)
                if p10_started_or_complete and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VDE_BAIXIOS_CLAUSTRO_ROUTE,
                    )
                ):
                    route_destinations.append(VDE_CLAUSTRO)
            elif world.location == VDE_CLAUSTRO and p10_started_or_complete and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == VDE_BAIXIOS_CLAUSTRO_ROUTE,
                )
            ):
                route_destinations.append(VDE_BAIXIOS)
                if berco_access:
                    route_destinations.append(VDE_BERCO)
            elif world.location == VDE_BERCO and berco_access:
                route_destinations.append(VDE_CLAUSTRO)
                if nareth_access:
                    route_destinations.append(NARETH_CAMPINAS_LABEL)
            elif world.location == NARETH_CAMPINAS_LABEL and nareth_access:
                route_destinations.append(VDE_BERCO)
                if nareth_route_open:
                    route_destinations.append(NARETH_POSTO_LABEL)
            elif world.location == NARETH_POSTO_LABEL and nareth_access and nareth_route_open:
                route_destinations.append(NARETH_CAMPINAS_LABEL)
                if nareth_p14_open:
                    route_destinations.append(NARETH_CANAIS)
            elif world.location == NARETH_CANAIS and nareth_access and nareth_p14_open:
                route_destinations.append(NARETH_POSTO_LABEL)
                if nareth_p15_open:
                    route_destinations.append(NARETH_CAMPOS)
            elif world.location == NARETH_CAMPOS and nareth_access and nareth_p15_open:
                route_destinations.append(NARETH_CANAIS)
                if nareth_p16_open:
                    route_destinations.append(NARETH_OBSERVATORIO)
            elif world.location == NARETH_OBSERVATORIO and nareth_access and nareth_p16_open:
                route_destinations.append(NARETH_CAMPOS)
                if nareth_chamber_open and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == NARETH_OBSERVATORIO_CAMARA_ROUTE,
                    )
                ):
                    route_destinations.append(NARETH_CAMARA_LABEL)
            elif world.location == NARETH_CAMARA_LABEL and nareth_access and nareth_chamber_open and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == NARETH_OBSERVATORIO_CAMARA_ROUTE,
                )
            ):
                route_destinations.append(NARETH_OBSERVATORIO)
                if varzeas_entry_open:
                    route_destinations.append(VARZEAS_DIQUES_LABEL)
            elif world.location == VARZEAS_DIQUES_LABEL and varzeas_entry_open:
                route_destinations.append(NARETH_CAMARA_LABEL)
                if varzeas_inner_route_open:
                    route_destinations.append(VARZEAS_PORTO_LABEL)
            elif world.location == VARZEAS_PORTO_LABEL and varzeas_entry_open and varzeas_inner_route_open:
                route_destinations.append(VARZEAS_DIQUES_LABEL)
                if varzeas_brejos_route_open:
                    route_destinations.append(VARZEAS_BREJOS_LABEL)
            elif world.location == VARZEAS_BREJOS_LABEL and varzeas_entry_open and varzeas_brejos_route_open:
                route_destinations.append(VARZEAS_PORTO_LABEL)
                if varzeas_hortos_route_open:
                    route_destinations.append(VARZEAS_HORTOS_LABEL)
            elif world.location == VARZEAS_HORTOS_LABEL and varzeas_hortos_route_open:
                route_destinations.append(VARZEAS_BREJOS_LABEL)
                if varzeas_galerias_route_open:
                    route_destinations.append(VARZEAS_GALERIAS_LABEL)
            elif world.location == VARZEAS_GALERIAS_LABEL and varzeas_galerias_route_open:
                route_destinations.append(VARZEAS_HORTOS_LABEL)
                if varzeas_matrix_access and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_GALERIAS_CAMARA_ROUTE,
                    )
                ):
                    route_destinations.append(VARZEAS_CAMARA_LABEL)
            elif world.location == VARZEAS_CAMARA_LABEL and varzeas_matrix_access and await s.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == c.id,
                    Unlock.unlock_id == VARZEAS_GALERIAS_CAMARA_ROUTE,
                )
            ):
                route_destinations.append(VARZEAS_GALERIAS_LABEL)
                if altos_entry_open:
                    route_destinations.append(ALTOS_ESCARPA_LABEL)
            elif world.location == ALTOS_ESCARPA_LABEL and altos_escarpa_discovered:
                if altos_entry_open:
                    route_destinations.append(VARZEAS_CAMARA_LABEL)
                if altos_abrigo_discovered:
                    route_destinations.append(ALTOS_ABRIGO_LABEL)
            elif world.location == ALTOS_ABRIGO_LABEL and altos_abrigo_discovered:
                if altos_escarpa_discovered:
                    route_destinations.append(ALTOS_ESCARPA_LABEL)
                if altos_pontes_access_open:
                    route_destinations.append(ALTOS_PONTES_LABEL)
            elif world.location == ALTOS_PONTES_LABEL and altos_pontes_access_open:
                route_destinations.append(ALTOS_ABRIGO_LABEL)
                if altos_pedreiras_access_open:
                    route_destinations.append(ALTOS_PEDREIRAS_LABEL)
            elif world.location == ALTOS_PEDREIRAS_LABEL and altos_pedreiras_access_open:
                route_destinations.append(ALTOS_PONTES_LABEL)
                if altos_bastilha_access_open:
                    route_destinations.append(ALTOS_BASTILHA_LABEL)
            elif world.location == ALTOS_BASTILHA_LABEL and altos_bastilha_access_open:
                route_destinations.append(ALTOS_PEDREIRAS_LABEL)
                if altos_coracao_access_open:
                    route_destinations.append(ALTOS_CORACAO_LABEL)
            elif world.location == ALTOS_CORACAO_LABEL and altos_coracao_access_open:
                if altos_bastilha_discovered:
                    route_destinations.append(ALTOS_BASTILHA_LABEL)
                if confins_entry_open:
                    route_destinations.append(CONFINS_MARCHA_LABEL)
            elif world.location == CONFINS_MARCHA_LABEL and confins_marcha_discovered:
                if confins_entry_open:
                    route_destinations.append(ALTOS_CORACAO_LABEL)
                if confins_refuge_discovered:
                    route_destinations.append(CONFINS_ULTIMO_REFUGIO_LABEL)
            elif world.location == CONFINS_ULTIMO_REFUGIO_LABEL and confins_refuge_discovered:
                if confins_marcha_discovered:
                    route_destinations.append(CONFINS_MARCHA_LABEL)
                if confins_estradas_access_open:
                    route_destinations.append(CONFINS_ESTRADAS_AUSENTES_LABEL)
            elif world.location == CONFINS_ESTRADAS_AUSENTES_LABEL and confins_estradas_discovered:
                if confins_refuge_discovered:
                    route_destinations.append(CONFINS_ULTIMO_REFUGIO_LABEL)
                if confins_fraturas_access_open:
                    route_destinations.append(CONFINS_FRATURAS_LIMIAR_LABEL)
            elif world.location == CONFINS_FRATURAS_LIMIAR_LABEL and confins_fraturas_discovered:
                if confins_estradas_discovered and confins_fraturas_access_open:
                    route_destinations.append(CONFINS_ESTRADAS_AUSENTES_LABEL)
                if confins_no_access_open:
                    route_destinations.append(CONFINS_NO_CENTRAL_LABEL)
            elif world.location == CONFINS_NO_CENTRAL_LABEL and confins_no_discovered:
                if confins_fraturas_discovered and confins_no_access_open:
                    route_destinations.append(CONFINS_FRATURAS_LIMIAR_LABEL)
                if confins_camara_access_open:
                    route_destinations.append(CONFINS_CAMARA_REGENCIA_LABEL)
            elif (
                world.location == CONFINS_CAMARA_REGENCIA_LABEL
                and confins_camara_access_open
                and confins_camara_discovered
            ):
                route_destinations.append(CONFINS_NO_CENTRAL_LABEL)
        if world.location in HUB_DESTINATION_LABELS:
            # v1.0.18 (33.1/33.4): hub do Refúgio; sem Travessia dos Braseiros.
            brazier_destinations = ()
            route_destinations = []
            if not active_p3:
                route_destinations = list(
                    hub_destinations(
                        world.location, await self._tdo_discovered_ids(s, c.id)
                    )
                )
        route_available = bool(route_destinations)
        material_table_ready = bool(
            hunt_profile
            and all(
                creature_id in MATERIAL_POOLS
                for creature_id, _ in hunt_profile.creature_weights
            )
        )
        if world.location == VDE_GARGANTA:
            hunt_enabled = p7_complete and material_table_ready and bool(
                await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == hunt_profile.hunt_unlock,
                    )
                )
            )
            explore_enabled = p7_complete and bool(
                await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == hunt_profile.explore_unlock,
                    )
                )
            )
        elif world.location == VDE_MATA:
            hunt_enabled = p8_complete and material_table_ready and c.level >= 13 and bool(
                hunt_profile
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == hunt_profile.hunt_unlock,
                    )
                )
            )
            explore_enabled = (
                p8_started_or_complete
                and c.level >= 13
                and bool(
                    await s.scalar(
                        select(Unlock.id).where(
                            Unlock.character_id == c.id,
                            Unlock.unlock_id == VDE_MATA_EXPLORE_UNLOCK,
                        )
                    )
                )
            )
        elif world.location == VDE_BAIXIOS:
            hunt_enabled = p9_complete and material_table_ready and c.level >= 15 and bool(
                hunt_profile
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == hunt_profile.hunt_unlock,
                    )
                )
            )
            explore_enabled = p9_started_or_complete and c.level >= 15 and bool(
                await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == hunt_profile.explore_unlock,
                    )
                )
            )
        elif world.location == VDE_CLAUSTRO:
            hunt_enabled = c.level >= 18 and p10_complete and material_table_ready and bool(
                hunt_profile
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == hunt_profile.hunt_unlock,
                    )
                )
            )
            explore_enabled = c.level >= 18 and p10_started_or_complete and bool(
                hunt_profile
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == hunt_profile.explore_unlock,
                    )
                )
            )
        elif world.location == VDE_VIGILIA:
            # Vigília do Vale is a safe hub, never a generic hunt/explore local.
            hunt_enabled = False
            explore_enabled = False
        elif world.location == VDE_BERCO:
            # The Berço is a campaign climax location with no generic activity profile.
            hunt_enabled = False
            explore_enabled = False
        elif world.location in {ROAD, REFUGE, CHARNECA, BOSQUE, RUINS}:
            hunt_enabled = True
            explore_enabled = True
        elif world.location == CAMARA:
            # 33.3: sem Caçada, Desbravar, Ronda, pool próprio nem Braseiro.
            hunt_enabled = False
            explore_enabled = False
        elif world.location == NARETH_CAMPINAS_LABEL:
            hunt_enabled = bool(
                nareth_access
                and nareth_p13_complete
                and material_table_ready
                and hunt_profile
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == hunt_profile.hunt_unlock,
                    )
                )
            )
            explore_enabled = bool(
                nareth_access
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == NARETH_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == NARETH_POSTO_LABEL:
            # Posto de Nareth is a safe hub without generic activities.
            hunt_enabled = False
            explore_enabled = False
        elif world.location == NARETH_CANAIS:
            hunt_enabled = bool(
                nareth_access and nareth_p14_complete and material_table_ready and hunt_profile
                and await s.scalar(select(Unlock.id).where(
                    Unlock.character_id == c.id, Unlock.unlock_id == hunt_profile.hunt_unlock
                ))
            )
            explore_enabled = bool(
                nareth_access and nareth_p14_open and hunt_profile
                and await s.scalar(select(Unlock.id).where(
                    Unlock.character_id == c.id, Unlock.unlock_id == hunt_profile.explore_unlock
                ))
            )
        elif world.location == NARETH_CAMPOS:
            hunt_enabled = bool(
                nareth_access and nareth_p15_complete and material_table_ready and hunt_profile
                and await s.scalar(select(Unlock.id).where(
                    Unlock.character_id == c.id, Unlock.unlock_id == hunt_profile.hunt_unlock
                ))
            )
            explore_enabled = bool(
                nareth_access and nareth_p15_open and hunt_profile
                and await s.scalar(select(Unlock.id).where(
                    Unlock.character_id == c.id, Unlock.unlock_id == hunt_profile.explore_unlock
                ))
            )
        elif world.location == NARETH_OBSERVATORIO:
            hunt_enabled = bool(
                nareth_access and nareth_p16_complete and material_table_ready and hunt_profile
                and await s.scalar(select(Unlock.id).where(
                    Unlock.character_id == c.id, Unlock.unlock_id == hunt_profile.hunt_unlock
                ))
            )
            explore_enabled = bool(
                nareth_access and nareth_p16_open and hunt_profile
                and await s.scalar(select(Unlock.id).where(
                    Unlock.character_id == c.id, Unlock.unlock_id == hunt_profile.explore_unlock
                ))
            )
        elif world.location == NARETH_CAMARA_LABEL:
            hunt_enabled = False
            explore_enabled = False
        elif world.location == VARZEAS_DIQUES_LABEL:
            hunt_enabled = bool(
                varzeas_p19_complete
                and c.level >= 31
                and material_table_ready
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_DIQUES_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                varzeas_p19_complete
                and c.level >= 31
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_DIQUES_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == VARZEAS_PORTO_LABEL:
            hunt_enabled = False
            explore_enabled = False
        elif world.location == VARZEAS_BREJOS_LABEL:
            hunt_enabled = bool(
                varzeas_p20_complete
                and c.level >= 33
                and material_table_ready
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_BREJOS_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                varzeas_p20_complete
                and c.level >= 33
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_BREJOS_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == VARZEAS_HORTOS_LABEL:
            hunt_enabled = bool(
                varzeas_p21_open
                and c.level >= 35
                and material_table_ready
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_HORTOS_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                varzeas_p21_open
                and c.level >= 35
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_HORTOS_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == VARZEAS_GALERIAS_LABEL:
            hunt_enabled = bool(
                varzeas_p22_complete
                and c.level >= 37
                and material_table_ready
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_GALERIAS_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                varzeas_p22_open
                and c.level >= 37
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == VARZEAS_GALERIAS_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == VARZEAS_CAMARA_LABEL:
            hunt_enabled = False
            explore_enabled = False
        elif world.location == ALTOS_ESCARPA_LABEL:
            hunt_enabled = bool(
                altos_entry_open
                and altos_p25_complete
                and altos_escarpa_discovered
                and material_table_ready
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == ALTOS_ESCARPA_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                altos_entry_open
                and altos_p25_complete
                and altos_escarpa_discovered
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == ALTOS_ESCARPA_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == ALTOS_ABRIGO_LABEL:
            # Abrigo do Peso is a campaign hub without Hunt or Desbravar.
            hunt_enabled = False
            explore_enabled = False
        elif world.location == ALTOS_PONTES_LABEL:
            hunt_enabled = bool(
                altos_pontes_access_open
                and altos_p26_complete
                and altos_pontes_discovered
                and material_table_ready
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == ALTOS_PONTES_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                altos_pontes_access_open
                and altos_p26_complete
                and altos_pontes_discovered
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == ALTOS_PONTES_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == ALTOS_PEDREIRAS_LABEL:
            hunt_enabled = bool(
                altos_pedreiras_access_open
                and altos_p27_complete
                and altos_pedreiras_discovered
                and material_table_ready
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == ALTOS_PEDREIRAS_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                altos_pedreiras_access_open
                and altos_p27_complete
                and altos_pedreiras_discovered
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == ALTOS_PEDREIRAS_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == ALTOS_BASTILHA_LABEL:
            hunt_enabled = bool(
                altos_bastilha_access_open
                and altos_p28_complete
                and altos_bastilha_discovered
                and material_table_ready
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == ALTOS_BASTILHA_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                altos_bastilha_access_open
                and altos_p28_complete
                and altos_bastilha_discovered
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == ALTOS_BASTILHA_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == ALTOS_CORACAO_LABEL:
            hunt_enabled = False
            explore_enabled = False
        elif world.location == CONFINS_MARCHA_LABEL:
            hunt_enabled = bool(
                confins_entry_open
                and confins_p31_complete
                and confins_marcha_discovered
                and material_table_ready
                and hunt_profile
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == CONFINS_MARCHA_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                confins_entry_open
                and confins_p31_complete
                and confins_marcha_discovered
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == CONFINS_MARCHA_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == CONFINS_ULTIMO_REFUGIO_LABEL:
            hunt_enabled = False
            explore_enabled = False
        elif world.location == CONFINS_ESTRADAS_AUSENTES_LABEL:
            hunt_enabled = bool(
                confins_entry_open
                and confins_p32_complete
                and confins_estradas_discovered
                and material_table_ready
                and hunt_profile
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == CONFINS_ESTRADAS_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                confins_entry_open
                and confins_p32_complete
                and confins_estradas_discovered
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == CONFINS_ESTRADAS_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == CONFINS_FRATURAS_LIMIAR_LABEL:
            hunt_enabled = bool(
                confins_entry_open
                and confins_p33_complete
                and confins_fraturas_discovered
                and material_table_ready
                and hunt_profile
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == CONFINS_FRATURAS_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                confins_entry_open
                and confins_p33_complete
                and confins_fraturas_discovered
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == CONFINS_FRATURAS_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == CONFINS_NO_CENTRAL_LABEL:
            hunt_enabled = bool(
                confins_entry_open
                and confins_p34_complete
                and confins_no_discovered
                and material_table_ready
                and hunt_profile
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == CONFINS_NO_CENTRAL_HUNT_UNLOCK,
                    )
                )
            )
            explore_enabled = bool(
                confins_entry_open
                and confins_p34_complete
                and confins_no_discovered
                and await s.scalar(
                    select(Unlock.id).where(
                        Unlock.character_id == c.id,
                        Unlock.unlock_id == CONFINS_NO_CENTRAL_EXPLORE_UNLOCK,
                    )
                )
            )
        elif world.location == CONFINS_CAMARA_REGENCIA_LABEL:
            hunt_enabled = False
            explore_enabled = False
        else:
            # Every other known travel location must be handled explicitly above.
            return self._invalid_location_view(c, world)
        if world.location in HUB_DESBRAVAR_DELEGATES:
            # Decisão do autor 2026-12-02: o Desbravar do hub vale pelas listas dos Locais
            # da Região, sem as travas de Missão que os Locais tinham.
            explore_enabled = await self._hub_desbravar_profile(s, c, world) is not None
        kind_by_location = {
            ROAD: "road",
            REFUGE: "refuge",
            CHARNECA: "charneca",
            BOSQUE: "bosque",
            RUINS: "ruinas",
            CAMARA: "camara",
            VDE_GARGANTA: "vde_garganta",
            VDE_VIGILIA: "vde_vigilia",
            VDE_MATA: "vde_mata",
            VDE_BAIXIOS: "vde_baixios",
            VDE_CLAUSTRO: "vde_claustro",
            VDE_BERCO: "vde_berco",
            NARETH_CAMPINAS_LABEL: "nareth_campinas",
            NARETH_POSTO_LABEL: "nareth_posto",
            NARETH_CANAIS: "nareth_canais",
            NARETH_CAMPOS: "nareth_campos",
            NARETH_OBSERVATORIO: "nareth_observatorio",
            NARETH_CAMARA_LABEL: "nareth_camara",
            VARZEAS_DIQUES_LABEL: "varzeas_diques",
            VARZEAS_PORTO_LABEL: "varzeas_porto",
            VARZEAS_BREJOS_LABEL: "varzeas_brejos",
            VARZEAS_HORTOS_LABEL: "varzeas_hortos",
            VARZEAS_GALERIAS_LABEL: "varzeas_galerias",
            VARZEAS_CAMARA_LABEL: "varzeas_camara",
            ALTOS_ESCARPA_LABEL: "altos_escarpa",
            ALTOS_ABRIGO_LABEL: "altos_abrigo",
            ALTOS_PONTES_LABEL: "altos_pontes",
            ALTOS_PEDREIRAS_LABEL: "altos_pedreiras",
            ALTOS_BASTILHA_LABEL: "altos_bastilha",
            ALTOS_CORACAO_LABEL: "altos_coracao",
            CONFINS_MARCHA_LABEL: "confins_marcha",
            CONFINS_ULTIMO_REFUGIO_LABEL: "confins_ultimo_refugio",
            CONFINS_ESTRADAS_AUSENTES_LABEL: "confins_estradas_ausentes",
            CONFINS_FRATURAS_LIMIAR_LABEL: "confins_fraturas_limiar",
            CONFINS_NO_CENTRAL_LABEL: "confins_no_central",
            CONFINS_CAMARA_REGENCIA_LABEL: "confins_camara_regencia",
        }
        # Sem Locais navegaveis: nenhuma rota nem travessia de Braseiro entre Locais.
        del route_destinations
        brazier_destinations = ()
        return RoadView(
            kind_by_location[world.location],
            c.id,
            world.location,
            vigor=c.vigor,
            max_vigor=c.max_vigor,
            name=c.name,
            hp=c.hp,
            max_hp=c.max_hp,
            character_class=c.character_class,
            guild_tag=await self._guild_tag(s, c.id),
            familiar=familiar,
            hunt_enabled=hunt_enabled,
            explore_enabled=explore_enabled,
            explore_available=explore_available,
            route_available=route_available,
            route_destinations=(),
            brazier_id=brazier_id,
            brazier_label=brazier_label,
            brazier_destinations=brazier_destinations,
            camara_p6_completed=(
                await self._p6_completed(s, c.id) if world.location == CAMARA else False
            ),
        )

    async def _locked_world(self, s, actor):
        c = await s.scalar(
            select(Character)
            .where(Character.telegram_id == actor, Character.server_id == self.server_id)
            .with_for_update()
        )
        if c is None:
            return None, None
        await reconcile_character_vigor(s, c)
        world = await s.scalar(
            select(WorldState).where(WorldState.character_id == c.id).with_for_update()
        )
        return c, world

    async def _character(self, s, actor):
        return await s.scalar(
            select(Character).where(
                Character.telegram_id == actor, Character.server_id == self.server_id
            )
        )

    async def _first_brazier_xp(self, s, c, brazier_id: str) -> int:
        """XP mínimo só na primeira vez que o Braseiro é achado (molde da 1ª Região: 8%).

        O nível de referência é o do meio da faixa do Local, como nos Braseiros do Ocaso
        (Charneca 4, Bosque 6, Ruínas 9).
        """
        if not await self._brazier_is_new(s, c, brazier_id):
            return 0
        detail = BRAZIER_DETAILS.get(brazier_id)
        band = LOCATION_LEVEL_BANDS.get(detail[0]) if detail else None
        if band is None and detail:
            region = self._travel_region(detail[0])
            bands = [
                b
                for loc, b in LOCATION_LEVEL_BANDS.items()
                if self._travel_region(loc) == region
            ]
            if bands:
                band = (min(b[0] for b in bands), max(b[1] for b in bands))
        if band is None:
            return 0
        xp = _fixed_percent_xp(band[0] + (band[1] - band[0]) // 2, "0.08")
        c.xp += xp
        return xp

    async def _brazier_is_new(self, s, c, brazier_id: str) -> bool:
        """True se o personagem ainda não registrou este Braseiro (só a primeira vez dá XP)."""
        found = await s.scalar(
            select(Brazier.brazier_id).filter_by(character_id=c.id, brazier_id=brazier_id)
        )
        return found is None

    async def _ensure(self, s, model, **values):
        found = await s.scalar(select(model).filter_by(**values).with_for_update())
        if found is None:
            s.add(model(**values))
            character_id = values.get("character_id")
            should_reconcile = model in {LocationDiscovery, Brazier}
            if model is Unlock and values.get("unlock_id") in {
                "dungeon.tdo.cripta_ocaso",
                "dungeon.tdo.galerias_vigia",
            }:
                should_reconcile = True
            if character_id is not None and should_reconcile:
                from asterion.application.tdo_feats import reconcile_tdo_feats_for_character

                await reconcile_tdo_feats_for_character(s, character_id)
                from asterion.application.nareth_feats import (
                    NARETH_BRAZIERS,
                    NARETH_LOCATIONS,
                    reconcile_nareth_feats_for_character,
                )

                nareth_source = (
                    values.get("location_id") in NARETH_LOCATIONS
                    if model is LocationDiscovery
                    else values.get("brazier_id") in NARETH_BRAZIERS
                )
                if nareth_source:
                    await reconcile_nareth_feats_for_character(s, character_id)
            return True
        return False

    async def deliver_material(
        self,
        s,
        c,
        material_id: str,
        quantity: int,
        source_key: str,
        *,
        bound: bool = False,
    ) -> None:
        """Share the existing Inventory/Pending/Blocked material policy."""
        await self._deliver_material(s, c, material_id, quantity, source_key, bound=bound)

    async def _deliver_material(
        self,
        s,
        c,
        material_id: str,
        quantity: int,
        source_key: str,
        *,
        bound: bool = False,
    ) -> None:
        existing_delivery = await s.scalar(
            select(BlockedDelivery)
            .where(
                BlockedDelivery.character_id == c.id,
                BlockedDelivery.source_key == source_key,
            )
            .with_for_update()
        )
        if existing_delivery is not None:
            if existing_delivery.status == "pending":
                c.delivery_blocked = True
            return
        if (
            await s.scalar(
                select(PendingItem)
                .where(
                    PendingItem.character_id == c.id,
                    PendingItem.source_key == source_key,
                )
                .with_for_update()
            )
            is not None
        ):
            return
        remaining = await self._deliver_material_to_inventory(s, c, material_id, quantity, bound)
        if remaining:
            await self._pending(
                s,
                c.id,
                source_key,
                "material",
                {"material_id": material_id, "bound": bound},
                remaining,
            )

    async def _deliver_material_to_inventory(self, s, c, material_id, quantity, bound):
        stacks = (
            await s.scalars(
                select(MaterialStack)
                .where(
                    MaterialStack.character_id == c.id,
                    MaterialStack.material_id == material_id,
                    MaterialStack.bound.is_(bound),
                    MaterialStack.quantity > 0,
                )
                .order_by(MaterialStack.id)
                .with_for_update()
            )
        ).all()
        remaining = quantity
        for stack in stacks:
            if remaining <= 0:
                break
            available = max(0, 999 - stack.quantity)
            added = min(remaining, available)
            stack.quantity += added
            remaining -= added
        while remaining > 0 and await self._inventory_slots(s, c.id) < (
            await inventory_capacity(s, c.id)
        ):
            added = min(remaining, 999)
            empty_stack = await s.scalar(
                select(MaterialStack)
                .where(
                    MaterialStack.character_id == c.id,
                    MaterialStack.material_id == material_id,
                    MaterialStack.bound.is_(bound),
                    MaterialStack.quantity == 0,
                )
                .order_by(MaterialStack.id)
                .with_for_update()
            )
            if empty_stack is not None:
                empty_stack.quantity = added
            else:
                s.add(
                    MaterialStack(
                        character_id=c.id,
                        material_id=material_id,
                        quantity=added,
                        bound=bound,
                    )
                )
            remaining -= added
        return remaining

    async def _deliver_consumable_to_inventory(self, s, c, consumable_id, quantity):
        stack = await s.scalar(
            select(ConsumableStack)
            .where(
                ConsumableStack.character_id == c.id,
                ConsumableStack.consumable_id == consumable_id,
            )
            .with_for_update()
        )
        if stack is not None:
            room = max(0, 99 - stack.quantity)
            if stack.quantity > 0 or await self._inventory_slots(s, c.id) < (
                await inventory_capacity(s, c.id)
            ):
                added = min(quantity, room)
                if added:
                    stack.quantity += added
                    quantity -= added
            return quantity
        if quantity > 0 and await self._inventory_slots(s, c.id) < (
            await inventory_capacity(s, c.id)
        ):
            added = min(quantity, 99)
            s.add(
                ConsumableStack(
                    character_id=c.id,
                    consumable_id=consumable_id,
                    quantity=added,
                )
            )
            quantity -= added
        return quantity

    async def _inventory_slots(self, s, character_id):
        return await inventory_slots(s, character_id)

    async def _pending(self, s, character_id, source_key, kind, payload, quantity=1):
        if kind == "equipment":
            _, payload = equipment_instance_payload(payload)
        hold = await s.scalar(
            select(BlockedDelivery)
            .where(
                BlockedDelivery.character_id == character_id,
                BlockedDelivery.source_key == source_key,
            )
            .with_for_update()
        )
        if hold is not None:
            character = await s.scalar(
                select(Character).where(Character.id == character_id).with_for_update()
            )
            if character is not None and hold.status == "pending":
                character.delivery_blocked = True
            return
        existing = await s.scalar(
            select(PendingItem)
            .where(PendingItem.character_id == character_id, PendingItem.source_key == source_key)
            .with_for_update()
        )
        if existing is not None:
            return
        count = (
            await s.scalar(
                select(func.count(PendingItem.id)).where(PendingItem.character_id == character_id)
            )
            or 0
        )
        if count < await pending_capacity(s, character_id):
            s.add(
                PendingItem(
                    character_id=character_id,
                    source_key=source_key,
                    kind=kind,
                    payload=payload,
                    quantity=quantity,
                )
            )
        else:
            character = await s.scalar(
                select(Character).where(Character.id == character_id).with_for_update()
            )
            if character is not None:
                character.delivery_blocked = True
                s.add(
                    BlockedDelivery(
                        character_id=character_id,
                        source_key=source_key,
                        kind=kind,
                        payload=payload,
                        quantity=quantity,
                        status="pending",
                    )
                )

    async def _retry_blocked_deliveries(self, s, c) -> None:
        holds = (
            await s.scalars(
                select(BlockedDelivery)
                .where(
                    BlockedDelivery.character_id == c.id,
                    BlockedDelivery.status == "pending",
                )
                .order_by(BlockedDelivery.created_at, BlockedDelivery.id)
                .with_for_update()
            )
        ).all()
        for hold in holds:
            payload = dict(hold.payload or {})
            if hold.kind == "material":
                remaining = await self._deliver_material_to_inventory(
                    s,
                    c,
                    payload["material_id"],
                    hold.quantity,
                    bool(payload.get("bound", False)),
                )
                if remaining and await self._pending_slots(s, c.id) > 0:
                    s.add(
                        PendingItem(
                            character_id=c.id,
                            source_key=hold.source_key,
                            kind=hold.kind,
                            payload=payload,
                            quantity=remaining,
                        )
                    )
                    remaining = 0
                hold.quantity = remaining or hold.quantity
                if remaining == 0:
                    self._resolve_delivery(hold)
            elif hold.kind == "equipment":
                item_instance_id, payload = equipment_instance_payload(payload)
                if await self._inventory_slots(s, c.id) < await inventory_capacity(s, c.id):
                    s.add(
                        EquipmentItem(
                            id=item_instance_id,
                            character_id=c.id,
                            source_key=hold.source_key,
                            item_name=payload["item_name"],
                            rarity=payload["rarity"],
                            slot=payload["slot"],
                            item_level=payload["item_level"],
                            bound=bool(payload.get("bound", False)),
                            payload=payload,
                        )
                    )
                    self._resolve_delivery(hold)
                elif await self._pending_slots(s, c.id) > 0:
                    s.add(
                        PendingItem(
                            character_id=c.id,
                            source_key=hold.source_key,
                            kind=hold.kind,
                            payload=payload,
                            quantity=hold.quantity,
                        )
                    )
                    self._resolve_delivery(hold)
            elif hold.kind == "rune":
                stack = await s.scalar(
                    select(RuneStack)
                    .where(
                        RuneStack.character_id == c.id,
                        RuneStack.family == payload["family"],
                        RuneStack.rarity == payload["rarity"],
                        RuneStack.grade == payload.get("grade", 1),
                        RuneStack.bound.is_(bool(payload.get("bound", False))),
                    )
                    .with_for_update()
                )
                if stack is not None and (
                    stack.quantity > 0
                    or await self._inventory_slots(s, c.id) < await inventory_capacity(s, c.id)
                ):
                    stack.quantity += hold.quantity
                    self._resolve_delivery(hold)
                elif await self._inventory_slots(s, c.id) < await inventory_capacity(s, c.id):
                    s.add(
                        RuneStack(
                            character_id=c.id,
                            family=payload["family"],
                            rarity=payload["rarity"],
                            grade=payload.get("grade", 1),
                            potency=payload["potency"],
                            quantity=hold.quantity,
                            bound=bool(payload.get("bound", False)),
                        )
                    )
                    self._resolve_delivery(hold)
                elif await self._pending_slots(s, c.id) > 0:
                    s.add(
                        PendingItem(
                            character_id=c.id,
                            source_key=hold.source_key,
                            kind=hold.kind,
                            payload=payload,
                            quantity=hold.quantity,
                        )
                    )
                    self._resolve_delivery(hold)
            elif hold.kind == "consumable":
                remaining = await self._deliver_consumable_to_inventory(
                    s, c, payload["consumable_id"], hold.quantity
                )
                if remaining and await self._pending_slots(s, c.id) > 0:
                    s.add(
                        PendingItem(
                            character_id=c.id,
                            source_key=hold.source_key,
                            kind=hold.kind,
                            payload=payload,
                            quantity=remaining,
                        )
                    )
                    remaining = 0
                if remaining == 0:
                    self._resolve_delivery(hold)
        c.delivery_blocked = bool(
            await s.scalar(
                select(func.count(BlockedDelivery.id)).where(
                    BlockedDelivery.character_id == c.id,
                    BlockedDelivery.status == "pending",
                )
            )
        )

    async def _pending_slots(self, s, character_id):
        count = (
            await s.scalar(
                select(func.count(PendingItem.id)).where(PendingItem.character_id == character_id)
            )
            or 0
        )
        return await pending_capacity(s, character_id) - int(count)

    @staticmethod
    def _resolve_delivery(hold):
        hold.status = "resolved"
        hold.resolved_at = datetime.now(UTC)

    async def _hunt_victory_view(self, s, c, activity):
        context = await s.scalar(
            select(HuntContext).where(HuntContext.game_activity_id == activity.id)
        )
        if context is None:
            return None
        rows = (
            await s.scalars(
                select(RewardComponent)
                .join(RewardEvent)
                .where(
                    RewardEvent.character_id == c.id,
                    RewardEvent.source_id == f"activity:{activity.id}",
                )
                .order_by(RewardComponent.id)
            )
        ).all()
        labels = {
            "material.tdo.ferro_de_fuligem": "Ferro de Fuligem",
            "material.tdo.couro_escoriado": "Couro Escoriado",
            "material.tdo.erva_cinzenta": "Erva Cinzenta",
            "material.tdo.residuo_ocaso": "Resíduo do Ocaso",
            "material.tdo.catalisador_elite_i": "Catalisador de Elite I",
            "material.tdo.fragmento_aprimoramento_i": "Pó de Têmpera I",
            "material.nareth.catalisador_elite_iii": "Catalisador de Elite III",
            "material.nareth.fragmento_aprimoramento_iii": "Pó de Têmpera III",
            "material.varzeas.ferro_de_salmoura": "Ferro de Salmoura",
            "material.varzeas.couro_de_varzea": "Couro de Várzea",
            "material.varzeas.junco_ferruginoso": "Junco Ferruginoso",
            "material.varzeas.soro_antigo": "Soro Antigo",
            "material.varzeas.catalisador_elite_iv": "Catalisador de Elite IV",
            "material.varzeas.fragmento_aprimoramento_iv": "Pó de Têmpera IV",
        }
        reward_lines = []
        merged: dict[str, int] = {}
        for row in rows:
            if row.kind == "material" and row.item_id:
                # Materiais iguais ficam empilhados numa linha só.
                merged[row.item_id] = merged.get(row.item_id, 0) + row.quantity
        seen_materials: set[str] = set()
        for row in rows:
            payload = row.payload or {}
            if row.kind == "material" and row.item_id:
                if row.item_id in seen_materials:
                    continue
                seen_materials.add(row.item_id)
                row = SimpleNamespace(
                    kind=row.kind,
                    item_id=row.item_id,
                    payload=payload,
                    quantity=merged[row.item_id],
                )
            # Bloco UI 1 §3/§4: valor em monoespaçado, quantidade em linguagem natural.
            if row.kind == "xp":
                reward_lines.append(f"✨ <code>{_thousands(row.quantity)} XP</code>")
            elif row.kind == "fallen_xp":
                reward_lines.append(f"🔁 <code>Recuperou {_thousands(row.quantity)} XP</code>")
            elif row.kind == "crowns":
                reward_lines.append(f"🪙 <code>{_thousands(row.quantity)} Coroas</code>")
            elif row.kind == "equipment":
                reward_lines.append(
                    f"{RARITY_EMOJI.get(payload.get('rarity'), '⚪️')} "
                    f"{payload.get('item_name', row.item_id or 'Equipamento')} · "
                    f"+{payload.get('enhancement', 0)} · "
                    f"{payload.get('slot', 'Slot desconhecido')} · "
                    f"Nível do Item {payload.get('item_level', '?')} · "
                    f"{'Vinculado' if payload.get('bound', False) else 'Negociável'}"
                )
            elif row.kind == "rune":
                rune_name = rune_title(
                    str(payload.get("family") or row.item_id or "desconhecida"),
                    payload.get("grade"),
                )
                reward_lines.append(
                    f"{rune_emoji(rune_name, '🔮')} {rune_name} · "
                    f"{payload.get('rarity', 'Raridade desconhecida')} · "
                    f"Grau {payload.get('grade', 1)} · "
                    f"{'Vinculada' if payload.get('bound', False) else 'Negociável'}"
                )
            elif row.kind == "consumable":
                consumable_name = consumable_definition(row.item_id).name
                reward_lines.append(
                    f"{consumable_emoji(consumable_name)} <code>{_thousands(row.quantity)} "
                    f"{html_escape(pluralize_item(consumable_name, int(row.quantity)))}</code>"
                )
            elif row.kind == "unlock" and payload.get("revealed") and row.item_id in RECIPE_BY_ID:
                recipe = RECIPE_BY_ID[row.item_id]
                reward_lines.append(recipe_drop_line(recipe.name, recipe.rarity))
            elif row.kind == "dungeon_key":
                reward_lines.append(f"🗝 <code>{row.quantity} Chave da Masmorra</code>")
            elif row.kind == "bestiary":
                reward_lines.append("📖 <code>Códice Atualizado</code>")
            else:
                # v2.12: nome e emoji do Material iguais aos do Inventário (approved_texts).
                known = MATERIAL_TEXTS.get(row.item_id or "")
                raw_label = labels.get(row.item_id) or (
                    known[0] if known else (row.item_id or row.kind)
                )
                label = html_escape(str(raw_label))
                emoji = known[1] if known else "📦"
                reward_lines.append(
                    f"{emoji} <code>{_thousands(row.quantity)} "
                    f"{pluralize_item(label, int(row.quantity))}</code>"
                )
        return RoadView(
            "hunt_victory",
            c.id,
            _location_label(context.local_id),
            activity_id=activity.id,
            vigor=c.vigor,
            max_vigor=c.max_vigor,
            name=c.name,
            hp=c.hp,
            max_hp=c.max_hp,
            reward_lines=tuple(recipe_before_codex(reward_lines)),
            creature=creature_for(context.creature_id).name,
            variant=VARIANT_LABELS.get(context.variant, context.variant),
        )

    async def _explore_retry_available(self, s, c, attempt) -> bool:
        if attempt is None or attempt.status == "active":
            return False
        local_id = attempt.local_id
        if _desbravar_unrestricted(local_id):
            return True
        now = datetime.now(UTC)
        recent = (
            await s.scalar(
                select(func.count(ExplorationAttempt.id)).where(
                    ExplorationAttempt.character_id == c.id,
                    ExplorationAttempt.local_id == local_id,
                    ExplorationAttempt.created_at >= now - timedelta(minutes=60),
                )
            )
            or 0
        )
        if recent >= 6:
            return False
        last = await s.scalar(
            select(ExplorationAttempt)
            .where(
                ExplorationAttempt.character_id == c.id,
                ExplorationAttempt.local_id == local_id,
            )
            .order_by(ExplorationAttempt.created_at.desc(), ExplorationAttempt.id.desc())
            .limit(1)
        )
        return not (
            last is not None and last.created_at and last.created_at > now - timedelta(minutes=5)
        )

    async def _guild_tag(self, s, character_id) -> str | None:
        """Tag da Guilda ativa do personagem, para o nome nas telas."""
        return await s.scalar(
            select(Guild.tag)
            .join(GuildMember, GuildMember.guild_id == Guild.id)
            .where(GuildMember.character_id == character_id, Guild.status == "active")
        )

    async def _attempt_view(self, s, c, attempt, location=None, text=None):
        location = location or _location_label(attempt.local_id if attempt else ROAD)
        persisted = (attempt.progress or {}).get("receipt_text") or (attempt.progress or {}).get(
            "result_text"
        )
        return RoadView(
            "exploration",
            c.id,
            location,
            attempt_id=attempt.id if attempt else None,
            damage_dealt=(
                await self._damage_dealt(s, attempt.activity_id)
                if attempt is not None and attempt.activity_id is not None
                else 0
            ),
            result_id=attempt.result_id if attempt else None,
            result_text=text or persisted,
            exploration_category=attempt.category if attempt else None,
            combat_outcome=_combat_outcome(attempt),
            story_fight=bool((attempt.progress or {}).get("story_screen")) if attempt else False,
            side_fight=(
                ((attempt.progress or {}).get("scene") or {}).get("owner") == "side"
                if attempt
                else False
            ),
            state_version=attempt.state_version if attempt else 0,
            vigor=c.vigor,
            max_vigor=c.max_vigor,
            name=c.name,
            hp=c.hp,
            max_hp=c.max_hp,
            character_class=c.character_class,
            guild_tag=await self._guild_tag(s, c.id),
            retry_available=await self._explore_retry_available(s, c, attempt),
            recovery_brazier=(attempt.progress or {}).get("recovery_brazier"),
            recovery_location=(attempt.progress or {}).get("recovery_location"),
            fallen_xp=fallen_from(c, f"road:{attempt.activity_id}") if attempt else 0,
            fallen_xp_place=c.fallen_xp_scope_id,
            level=c.level,
            route_available=(
                attempt.local_id == CHARNECA_LOCATION
                and (attempt.progress or {}).get("recovery_location") == REFUGE
                or attempt.local_id == BOSQUE_LOCATION
                and (attempt.progress or {}).get("recovery_location") == CHARNECA
                or attempt.local_id == RUINS_LOCATION
                and (attempt.progress or {}).get("recovery_location") in {BOSQUE, CHARNECA, REFUGE}
            ),
        )


def _explore_result(
    seed: str,
    player_level: int = 1,
    recent: tuple[str, ...] = (),
    excluded: tuple[str, ...] = (),
    profile=ROAD_EXPLORATION_PROFILE,
) -> tuple[str, str, str]:
    key = select_exploration_result(seed, player_level, recent, excluded, profile=profile)
    result = profile.result(key)
    return result.category, result.result_id, result.text


# Coroas de um combate do Desbravar: 0,10 x C(nível) desde que ele também solta itens.
EXPLORATION_COMBAT_CROWNS = Decimal("0.10")


# Itens v0.2.0 §7: Receita Lendária da Região nos Chefes de Região, em %.
BOSS_LEGENDARY_RECIPE_CHANCE = 2


def _enhancement_material_loot(context, penalized: bool) -> list[tuple]:
    """Catalisador e Pó de Têmpera na Caçada e no Desbravar (chances em ``drop_table``)."""
    loot: list[tuple] = []
    chance = CATALYST_DROP_CHANCE.get(context.category, 0)
    if _draw_int(context.seed, "catalyst-roll", 100) < chance:
        if vigor_keep_drop(context.seed, "catalyst", penalized):
            loot.append(("catalyst", _grade_catalyst_for_level(context.enemy_level), 1, {}))
    chance = FRAGMENT_DROP_CHANCE.get(context.category, 0)
    if _draw_int(context.seed, "fragment", 100) < chance and vigor_keep_drop(
        context.seed, "fragment", penalized
    ):
        loot.append(("fragment", _grade_fragment_for_level(context.enemy_level), 1, {}))
    return loot


def _loot_line(kind: str, item_id: str | None, quantity: int, payload: dict) -> str:
    """Linha do Saque no resultado do Desbravar: nome exibido do item, nunca o código."""
    if kind == "equipment":
        name = html_escape(str(payload['item_name']))
        return f"{RARITY_EMOJI.get(payload['rarity'], '⚪️')} {name}"
    if kind == "unlock" and payload.get("revealed"):
        recipe = RECIPE_BY_ID[item_id]
        return recipe_drop_line(recipe.name, recipe.rarity)
    if kind == "rune":
        name = rune_title(payload["family"], payload.get("grade"))
        return f"{rune_emoji(name)} {html_escape(name)} · {payload['rarity']}"
    if kind == "consumable":
        item = consumable_definition(item_id)
        name = item.name
        # Poção e Odre de Vigor: quantidade antes do nome (autor, 2027-01-02).
        if item.family.value in ("vigor", "vigor_upgrade"):
            return f"{consumable_emoji(name)} {quantity} {html_escape(name.split(' (')[0])}"
        return f"{consumable_emoji(name)} {html_escape(name)} · {quantity}"
    known = MATERIAL_TEXTS.get(item_id or "")
    name = known[0] if known else MATERIAL_LABELS.get(item_id, item_id)
    return f"📦 {html_escape(str(name))} · {quantity}"


def _draw_int(seed: str, purpose: str, modulo: int) -> int:
    return int.from_bytes(sha256(f"{seed}:{purpose}".encode()).digest(), "big") % modulo


def _drop_material_entries(components: list, lines: list) -> None:
    """Remove do recibo e dos componentes o material que a penalidade de Vigor descartou."""
    components[:] = [entry for entry in components if entry[0] != "material"]
    lines[:] = [line for line in lines if not line.startswith("📦")]


# Escala v1.0.0 (seção F.3, Opção A, padrão dos Feitos com referência Nv.10): Marco = 30%
# (Grande) e Luzes = 15% (Médio) do XP(10).
MARCO_VIAJANTES_XP = _fixed_percent_xp(10, "0.30")
LUZES_NA_ESTRADA_XP = _fixed_percent_xp(10, "0.15")


def _repeat_bkp(wins: int, elite: bool) -> int:
    if elite:
        return 3 if wins == 2 else 2 if wins == 3 else 1 if 4 <= wins <= 5 else 0
    if 2 <= wins <= 5:
        return 2
    if 6 <= wins <= 10:
        return 1
    if wins in {15, 25, 40}:
        return 3
    return 0


def _remaining(available_at, now) -> str:
    seconds = max(0, int((available_at - now).total_seconds() + 0.999999))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def _rarity(seed: str, category: str, purpose: str) -> str:
    if category not in {"common", "uncommon", "elite"}:
        raise ValueError(f"Hunt loot rarity is not configured for {category!r}")
    roll = _draw_int(seed, purpose + ":rarity", 10000) / 100
    if purpose == "equipment":
        bands = (
            (
                (78, "Comum"),
                (97, "Raro"),
                (99.8, "Épico"),
                (100, "Lendário"),
            )
            if category == "common"
            else ((65, "Comum"), (94, "Raro"), (99.5, "Épico"), (100, "Lendário"))
            if category == "uncommon"
            else (
                (45, "Comum"),
                (87, "Raro"),
                (98, "Épico"),
                (99.9, "Lendário"),
                (100, "Mítico"),
            )
        )
    else:
        bands = (
            ((60, "Comum"), (92, "Rara"), (99.5, "Épica"), (100, "Lendária"))
            if category in {"common", "uncommon"}
            else ((30, "Comum"), (78, "Rara"), (96, "Épica"), (99.9, "Lendária"), (100, "Mítica"))
        )
    for limit, rarity in bands:
        if roll < limit:
            return rarity
    return bands[-1][1]


def is_region_place(location: str | None) -> bool:
    """Local (ou refúgio) de alguma das seis Regiões, onde o Desbravar acontece."""
    return location in HUB_LOCATION_LABELS or RoadService._travel_region(location or "") != "tdo"


def region_key_of(location: str) -> str:
    """Chave da Região (``tdo``, ``vde``, ``nareth``, ``varzeas``, ``altos``, ``confins``)."""
    return RoadService._travel_region(location)
