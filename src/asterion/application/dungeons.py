"""Persistent dungeon-run lifecycle and solo Cripta do Ocaso execution."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from importlib import import_module
from importlib.util import find_spec
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.account_risk import record_linked_cooccurrence
from asterion.application.active_arts import load_active_art_configuration
from asterion.application.belt import keep_belt, raise_for_gear, refill_belts
from asterion.application.bestiary import BestiaryRecorder
from asterion.application.chronicle import record_repeatable
from asterion.application.chronicle_activities import record_dungeon_run
from asterion.application.combat_names import combat_display_name, guild_tags_of
from asterion.application.consumables import daily_consumable_cycle
from asterion.application.equipment import equipment_instance_payload
from asterion.application.equipment_configuration import (
    load_equipment_configuration,
    reconcile_character_hp,
)
from asterion.application.fallen_xp import (
    SCOPE_DUNGEON,
    apply_pve_death,
    fallen_from,
    recover_fallen_xp,
)
from asterion.application.flagelo_contributions import record_contribution
from asterion.application.guild_honor import grant_to_members, member_honor
from asterion.application.inventory_capacity import inventory_capacity, inventory_slots
from asterion.application.progression import consolidate_character_level, level_xp
from asterion.application.recipe_items import (
    drop_recipe,
    grant_recipe_item,
)
from asterion.application.road import (
    ALTOS_ABRIGO,
    CHARNECA,
    CONFINS_ULTIMO_REFUGIO,
    NARETH_POSTO,
    RUINS,
    VARZEAS_PORTO,
    VDE_VIGILIA,
    RoadService,
)
from asterion.application.social_graph import record_recent_contacts
from asterion.application.story import advance_after_lair, lair_open
from asterion.application.vigor import reconcile_character_vigor
from asterion.application.vigor_drops import drop_vigor_items, vigor_drop_name
from asterion.domain import dungeon_keys, story
from asterion.domain.altos_bastilha_dungeon import (
    ALTOS_BASTILHA_BOSS_CODEX_ENTRY,
    ALTOS_BASTILHA_BRAZIER_LABEL,
    ALTOS_BASTILHA_CODEX_ENTRY,
    ALTOS_BASTILHA_CONTENT_VERSION,
    ALTOS_BASTILHA_CORE_ID,
    ALTOS_BASTILHA_CORE_NAME,
    ALTOS_BASTILHA_DISCOVERY_UNLOCK,
    ALTOS_BASTILHA_ENVIRONMENTS,
    ALTOS_BASTILHA_FAMILY_ID,
    ALTOS_BASTILHA_FIRST_CLEAR_PREFIX,
    ALTOS_BASTILHA_GUARDIAN,
    ALTOS_BASTILHA_KNOWN_PATH_UNLOCK,
    ALTOS_BASTILHA_PHASE_II,
    ALTOS_BASTILHA_PHASE_III,
    ALTOS_BASTILHA_PROTOCOLS_CODEX_ENTRY,
    ALTOS_BASTILHA_RECIPE_NAME,
    ALTOS_BASTILHA_RECIPE_UNLOCK,
    ALTOS_BASTILHA_REWARD_PREFIX,
    ALTOS_BASTILHA_RULESET_VERSION,
    altos_bastilha_encounter_specs,
    altos_bastilha_enemy_rewards,
    create_altos_bastilha_combat,
)
from asterion.domain.altos_pedreira_dungeon import (
    ALTOS_PEDREIRA_BOSS_CODEX_ENTRY,
    ALTOS_PEDREIRA_BRAZIER_LABEL,
    ALTOS_PEDREIRA_CODEX_ENTRY,
    ALTOS_PEDREIRA_CONTENT_VERSION,
    ALTOS_PEDREIRA_CORE_ID,
    ALTOS_PEDREIRA_CORE_NAME,
    ALTOS_PEDREIRA_CYCLE_CODEX_ENTRY,
    ALTOS_PEDREIRA_DISCOVERY_UNLOCK,
    ALTOS_PEDREIRA_ENVIRONMENTS,
    ALTOS_PEDREIRA_FAMILY_ID,
    ALTOS_PEDREIRA_FIRST_CLEAR_PREFIX,
    ALTOS_PEDREIRA_KNOWN_PATH_UNLOCK,
    ALTOS_PEDREIRA_RECIPE_NAME,
    ALTOS_PEDREIRA_RECIPE_UNLOCK,
    ALTOS_PEDREIRA_REWARD_PREFIX,
    ALTOS_PEDREIRA_RULESET_VERSION,
    altos_pedreira_encounter_specs,
    altos_pedreira_enemy_rewards,
    create_altos_pedreira_combat,
)
from asterion.domain.combat import (
    CombatConsumableOption,
    act,
    active_player_key,
    combat_consumable_options,
    use_combat_consumable,
    withdraw_fighter,
)
from asterion.domain.confins_arquivo_dungeon import (
    CONFINS_ARQUIVO_BASIC_MATERIAL_WEIGHTS,
    CONFINS_ARQUIVO_BOSS,
    CONFINS_ARQUIVO_BOSS_CODEX_ENTRY,
    CONFINS_ARQUIVO_BRAZIER_LABEL,
    CONFINS_ARQUIVO_CODEX_ENTRY,
    CONFINS_ARQUIVO_CONTENT_VERSION,
    CONFINS_ARQUIVO_CORE_ID,
    CONFINS_ARQUIVO_CORE_NAME,
    CONFINS_ARQUIVO_DISCOVERY_UNLOCK,
    CONFINS_ARQUIVO_ENVIRONMENTS,
    CONFINS_ARQUIVO_FAMILY_ID,
    CONFINS_ARQUIVO_FIRST_CLEAR_PREFIX,
    CONFINS_ARQUIVO_KNOWN_PATH_UNLOCK,
    CONFINS_ARQUIVO_PHASE_II,
    CONFINS_ARQUIVO_PHASE_III,
    CONFINS_ARQUIVO_RECIPE_NAME,
    CONFINS_ARQUIVO_RECIPE_UNLOCK,
    CONFINS_ARQUIVO_RECORD_CODEX_ENTRY,
    CONFINS_ARQUIVO_REWARD_PREFIX,
    CONFINS_ARQUIVO_RULESET_VERSION,
    confins_arquivo_encounter_specs,
    confins_arquivo_enemy_rewards,
    create_confins_arquivo_combat,
)
from asterion.domain.confins_contradictions_dungeon import (
    CONFINS_CONTRADICOES_BASIC_MATERIAL_WEIGHTS,
    CONFINS_CONTRADICOES_BOSS,
    CONFINS_CONTRADICOES_BOSS_CODEX_ENTRY,
    CONFINS_CONTRADICOES_BRAZIER_LABEL,
    CONFINS_CONTRADICOES_CODEX_ENTRY,
    CONFINS_CONTRADICOES_CONTENT_VERSION,
    CONFINS_CONTRADICOES_CORE_ID,
    CONFINS_CONTRADICOES_CORE_NAME,
    CONFINS_CONTRADICOES_DISCOVERY_UNLOCK,
    CONFINS_CONTRADICOES_ENVIRONMENTS,
    CONFINS_CONTRADICOES_FAMILY_ID,
    CONFINS_CONTRADICOES_FIRST_CLEAR_PREFIX,
    CONFINS_CONTRADICOES_KNOWN_PATH_UNLOCK,
    CONFINS_CONTRADICOES_PHASE_II,
    CONFINS_CONTRADICOES_PHASE_III,
    CONFINS_CONTRADICOES_RECIPE_NAME,
    CONFINS_CONTRADICOES_RECIPE_UNLOCK,
    CONFINS_CONTRADICOES_RECORD_CODEX_ENTRY,
    CONFINS_CONTRADICOES_REWARD_PREFIX,
    CONFINS_CONTRADICOES_RULESET_VERSION,
    confins_contradicoes_encounter_specs,
    confins_contradicoes_enemy_rewards,
    create_confins_contradicoes_combat,
)
from asterion.domain.confins_regent import REGENT_ID, REGENT_LAIR_PHASE_II
from asterion.domain.consumables import HEALING_POTION_BY_REGION, boss_mixture_drop
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.content_sets import (
    DUNGEON_SET_OF_FAMILY,
    SET_PIECE_CHANCE,
    SET_RECIPE_CHANCE,
)
from asterion.domain.dungeons import (
    BASIC_MATERIALS,
    CRYPT_FAMILY_ID,
    CRYPT_RULESET_VERSION,
    DUNGEON_DIFFICULTY_COLUMN,
    DUNGEON_RULES,
    FIRST_CLEAR_SUFFIX,
    catalyst_material_id,
    dungeon_completion_xp,
    dungeon_crowns,
    fragment_material_id,
    material_for_ordinal,
    rarity_with_pity,
    roll_brazier,
    roll_weighted,
    stable_draw,
    weighted_material_for_ordinal,
)
from asterion.domain.equipment_stats import (
    equipment_configuration_from_data,
)
from asterion.domain.guild_honor import (
    DUNGEON_HONOR,
    MEMBER_WEEKLY_CAP,
    HonorSource,
    dungeon_counts,
    dungeon_crown_percent,
    dungeon_xp_percent,
)
from asterion.domain.guild_works import with_bonus
from asterion.domain.item_names import consumable_emoji
from asterion.domain.legacy import legacy_xp_factor
from asterion.domain.leveling import boss_milestone_xp
from asterion.domain.nareth_dungeons import (
    NARETH_DUNGEON_BASIC_MATERIALS,
    NARETH_DUNGEON_CATALYST,
    NARETH_DUNGEON_FRAGMENT,
    NARETH_GALLERIES_BRAZIER_LABEL,
    NARETH_GALLERIES_CONTENT_VERSION,
    NARETH_GALLERIES_CORE_ID,
    NARETH_GALLERIES_CORE_NAME,
    NARETH_GALLERIES_DISCOVERY_UNLOCK,
    NARETH_GALLERIES_ENVIRONMENTS,
    NARETH_GALLERIES_FAMILY_ID,
    NARETH_GALLERIES_FIRST_CLEAR_PREFIX,
    NARETH_GALLERIES_KNOWN_PATH_UNLOCK,
    NARETH_GALLERIES_PHASE_II,
    NARETH_GALLERIES_PHASE_III,
    NARETH_GALLERIES_RECIPE_UNLOCK,
    NARETH_GALLERIES_RETURN_RESOLVED,
    NARETH_GALLERIES_REWARD_PREFIX,
    NARETH_GALLERIES_RULESET_VERSION,
    NARETH_OBSERVATORY_BRAZIER_LABEL,
    NARETH_OBSERVATORY_CONTENT_VERSION,
    NARETH_OBSERVATORY_CORE_ID,
    NARETH_OBSERVATORY_CORE_NAME,
    NARETH_OBSERVATORY_DISCOVERY_UNLOCK,
    NARETH_OBSERVATORY_ENVIRONMENTS,
    NARETH_OBSERVATORY_FAMILY_ID,
    NARETH_OBSERVATORY_FIRST_CLEAR_PREFIX,
    NARETH_OBSERVATORY_KNOWN_PATH_UNLOCK,
    NARETH_OBSERVATORY_PHASE_II,
    NARETH_OBSERVATORY_PHASE_III,
    NARETH_OBSERVATORY_RECIPE_UNLOCK,
    NARETH_OBSERVATORY_REWARD_PREFIX,
    NARETH_OBSERVATORY_RULESET_VERSION,
    create_nareth_dungeon_combat,
    nareth_dungeon_encounter_specs,
    nareth_dungeon_enemy_rewards,
)
from asterion.domain.npc_shop import REGION_ORDER
from asterion.domain.professions import (
    DUNGEON_SET_RECIPES,
    RECIPE_BY_ID,
    legendary_recipe_drop,
)
from asterion.domain.region_passage import REGION_NAMES
from asterion.domain.regional_equipment import (
    CONTENT_TEMPLATES,
    REGION_KEY_BY_DISPLAY,
)
from asterion.domain.road import (
    CONFINS_ESTRADAS_AUSENTES,
    RULESET,
    PlayerCombatantSpec,
    enemy_xp,
    materialize_equipment,
    materialize_regional_equipment,
    powerlevel_factor,
)
from asterion.domain.rounding import ceil_int
from asterion.domain.rune_drops import component_drop
from asterion.domain.story_lair import (
    ARCONTE_LAIR_ID,
    BERCO_LAIR_ID,
    CAMARA_LAIR_ID,
    COLOSSO_LAIR_ID,
    LAIR_ACT,
    MATRIZ_LAIR_ID,
    REGENCIA_LAIR_ID,
    create_lair_combat,
    is_lair,
    lair_encounter_specs,
)
from asterion.domain.tdo_crypt import (
    CRYPT_ENCOUNTERS,
    create_crypt_combat,
    encounter_specs,
    enemy_rewards,
)
from asterion.domain.tdo_galleries import (
    GALLERIES_BRAZIER_LABEL,
    GALLERIES_CONTENT_VERSION,
    GALLERIES_CORE_ID,
    GALLERIES_DISCOVERY_UNLOCK,
    GALLERIES_FAMILY_ID,
    GALLERIES_FIRST_CLEAR_PREFIX,
    GALLERIES_KNOWN_PATH_UNLOCK,
    GALLERIES_RECIPE_UNLOCK,
    GALLERIES_REWARD_PREFIX,
    GALLERIES_RULESET_VERSION,
    create_galleries_combat,
    gallery_encounter_specs,
    gallery_enemy_rewards,
)
from asterion.domain.varzeas_dungeons import (
    VARZEAS_CISTERN_BRAZIER_LABEL,
    VARZEAS_CISTERN_CODEX_ENTRY,
    VARZEAS_CISTERN_CONTENT_VERSION,
    VARZEAS_CISTERN_CORE_ID,
    VARZEAS_CISTERN_CORE_NAME,
    VARZEAS_CISTERN_DISCOVERY_UNLOCK,
    VARZEAS_CISTERN_ENTRY_LOCATION,
    VARZEAS_CISTERN_ENVIRONMENTS,
    VARZEAS_CISTERN_FAMILY_ID,
    VARZEAS_CISTERN_FIRST_CLEAR_PREFIX,
    VARZEAS_CISTERN_KNOWN_PATH_UNLOCK,
    VARZEAS_CISTERN_RECIPE_NAME,
    VARZEAS_CISTERN_RECIPE_UNLOCK,
    VARZEAS_CISTERN_REWARD_PREFIX,
    VARZEAS_CISTERN_RULESET_VERSION,
    VARZEAS_DUNGEON_BASIC_MATERIALS,
    VARZEAS_DUNGEON_CATALYST,
    VARZEAS_DUNGEON_FRAGMENT,
    VARZEAS_HEART_PHASE_II,
    VARZEAS_HEART_PHASE_III,
    VARZEAS_INFIRMARY_BRAZIER_LABEL,
    VARZEAS_INFIRMARY_CODEX_ENTRY,
    VARZEAS_INFIRMARY_CONTENT_VERSION,
    VARZEAS_INFIRMARY_CORE_ID,
    VARZEAS_INFIRMARY_CORE_NAME,
    VARZEAS_INFIRMARY_DISCOVERY_UNLOCK,
    VARZEAS_INFIRMARY_ENTRY_LOCATION,
    VARZEAS_INFIRMARY_ENVIRONMENTS,
    VARZEAS_INFIRMARY_FAMILY_ID,
    VARZEAS_INFIRMARY_FIRST_CLEAR_PREFIX,
    VARZEAS_INFIRMARY_KNOWN_PATH_UNLOCK,
    VARZEAS_INFIRMARY_RECIPE_NAME,
    VARZEAS_INFIRMARY_RECIPE_UNLOCK,
    VARZEAS_INFIRMARY_REWARD_PREFIX,
    VARZEAS_INFIRMARY_RULESET_VERSION,
    VARZEAS_PERSISTENT_PHASE_II,
    VARZEAS_PERSISTENT_PHASE_III,
    create_varzeas_dungeon_combat,
    varzeas_dungeon_encounter_specs,
    varzeas_dungeon_enemy_rewards,
)
from asterion.domain.vde_fosso import (
    FOSSO_BASIC_MATERIALS,
    FOSSO_BRAZIER_LABEL,
    FOSSO_CATALYST,
    FOSSO_CODEX_ENTRY,
    FOSSO_CONTENT_VERSION,
    FOSSO_CORE_ID,
    FOSSO_CORE_NAME,
    FOSSO_DISCOVERY_UNLOCK,
    FOSSO_ENTRY_LOCATION,
    FOSSO_ENVIRONMENTS,
    FOSSO_FAMILY_ID,
    FOSSO_FIRST_CLEAR_PREFIX,
    FOSSO_FRAGMENT,
    FOSSO_KNOWN_PATH_UNLOCK,
    FOSSO_LOCATION,
    FOSSO_RECIPE_UNLOCK,
    FOSSO_REWARD_PREFIX,
    FOSSO_RULESET_VERSION,
    create_fosso_combat,
    fosso_encounter_specs,
    fosso_enemy_rewards,
)
from asterion.domain.vde_santuario import (
    SANCTUARY_BASIC_MATERIALS,
    SANCTUARY_BRAZIER_LABEL,
    SANCTUARY_CATALYST,
    SANCTUARY_CODEX_ENTRY,
    SANCTUARY_CONTENT_VERSION,
    SANCTUARY_CORE_ID,
    SANCTUARY_CORE_NAME,
    SANCTUARY_DISCOVERY_UNLOCK,
    SANCTUARY_ENTRY_LOCATION,
    SANCTUARY_ENVIRONMENTS,
    SANCTUARY_FAMILY_ID,
    SANCTUARY_FIRST_CLEAR_PREFIX,
    SANCTUARY_FRAGMENT,
    SANCTUARY_KNOWN_PATH_UNLOCK,
    SANCTUARY_LOCATION,
    SANCTUARY_RECIPE_UNLOCK,
    SANCTUARY_REWARD_PREFIX,
    SANCTUARY_RULESET_VERSION,
    create_sanctuary_combat,
    sanctuary_encounter_specs,
    sanctuary_enemy_rewards,
)
from asterion.domain.vigor import vigor_keep_drop, vigor_scaled, vigor_units, vigor_xp
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.combat_repository import CombatRepository
from asterion.infrastructure.db.models import (
    Achievement,
    BestiaryEntry,
    BestiaryEvidence,
    Character,
    CodexEntry,
    CodexFragment,
    ConsumableStack,
    DungeonInvite,
    DungeonLobby,
    DungeonLobbyMember,
    DungeonPityState,
    DungeonRun,
    DungeonRunEncounter,
    DungeonRunMember,
    EquipmentItem,
    GameActivity,
    Guild,
    GuildMember,
    MaterialStack,
    RewardComponent,
    RewardEvent,
    RuneStack,
    SocialGroup,
    SocialGroupMember,
    Unlock,
    WorldState,
)

D = Decimal
# Party de 1 a 4 em todas as masmorras (decisão 2026-12-10; mesmo teto de
# ``application.groups.MAX_GROUP_SIZE``). Sem tamanho fixo por masmorra.
PARTY_MIN_SIZE = 1
PARTY_MAX_SIZE = 4
REFUGE = "Refúgio do Ocaso"
CRYPT_LOCATION = "Cripta do Ocaso"
CRYPT_DISCOVERY_UNLOCK = "dungeon.tdo.cripta_ocaso"
CRYPT_KNOWN_PATH_UNLOCK = "known_path.tdo.cripta_ocaso"
CRYPT_FIRST_CLEAR_PREFIX = "dungeon.tdo.cripta_ocaso.first_clear."
CRYPT_REWARD_PREFIX = "dungeon.tdo.cripta_ocaso.run."
CRYPT_CODEX_ENTRY = "codex.location.cripta_do_ocaso"
CRYPT_CONTENT = "dungeon_crypt_encounter"
DUNGEON_ACTIVITY_PREFIX = "dungeon_run_"
DUNGEON_IDLE_LIMIT = timedelta(hours=4)
DUNGEON_ABSOLUTE_LIMIT = timedelta(hours=24)
LOBBY_IDLE_LIMIT = timedelta(minutes=30)
# Masmorras v1.0 §4: sem Pareamento nem "Confirmar Grupo"; cada membro confirma no lobby.
OPEN_LOBBY_MEMBER_STATUSES = ("joined", "confirmed")
LEGACY_LOBBY_MEMBER_STATUSES = ("queued", "matched")
LEGACY_LOBBY_STATUSES = ("confirming",)
INVITE_LIMIT = timedelta(minutes=10)


@dataclass(frozen=True, slots=True)
class DungeonFamily:
    family_id: str
    name: str
    range_label: str
    entry_location: str
    entry_display: str
    discovery_unlock: str
    known_path_unlock: str
    first_clear_prefix: str
    reward_prefix: str
    content_id: str
    content_version: str
    ruleset_version: str
    reference_level: int
    codex_entry: str
    core_id: str
    core_name: str
    recipe_unlock: str
    brazier_label: str
    region_display: str = "Terras do Ocaso"
    encounter_count: int = 5
    basic_material_pool: tuple[str, ...] | None = None
    catalyst_material: str | None = None
    fragment_material: str | None = None
    recipe_name: str | None = None
    completion_xp: int | None = None
    first_clear_xp: int | None = None
    crowns: int | None = None
    basic_material_weights: tuple[tuple[str, int], ...] = ()


DUNGEON_FAMILIES = {
    CRYPT_FAMILY_ID: DungeonFamily(
        CRYPT_FAMILY_ID,
        "Cripta do Ocaso",
        "Nv.4–7",
        CHARNECA,
        "Charneca da Fuligem",
        CRYPT_DISCOVERY_UNLOCK,
        CRYPT_KNOWN_PATH_UNLOCK,
        CRYPT_FIRST_CLEAR_PREFIX,
        CRYPT_REWARD_PREFIX,
        CRYPT_CONTENT,
        "tdo-1.0.11",
        CRYPT_RULESET_VERSION,
        6,
        CRYPT_CODEX_ENTRY,
        "material.tdo.nucleo_cripta_ocaso",
        "Brasa Sepulcral",
        "recipe.tdo.cripta.relicario_sem_nome",
        "Braseiro do Silêncio",
    ),
    GALLERIES_FAMILY_ID: DungeonFamily(
        GALLERIES_FAMILY_ID,
        "Galerias do Vigia",
        "Nv.8–10",
        RUINS,
        "Ruínas do Vigia",
        GALLERIES_DISCOVERY_UNLOCK,
        GALLERIES_KNOWN_PATH_UNLOCK,
        GALLERIES_FIRST_CLEAR_PREFIX,
        GALLERIES_REWARD_PREFIX,
        "dungeon_galleries_encounter",
        GALLERIES_CONTENT_VERSION,
        GALLERIES_RULESET_VERSION,
        9,
        "codex.location.galerias_do_vigia",
        GALLERIES_CORE_ID,
        "Lanterna Morta",
        GALLERIES_RECIPE_UNLOCK,
        GALLERIES_BRAZIER_LABEL,
    ),
    FOSSO_FAMILY_ID: DungeonFamily(
        FOSSO_FAMILY_ID,
        FOSSO_LOCATION,
        "Nv.14–17",
        FOSSO_ENTRY_LOCATION,
        FOSSO_ENTRY_LOCATION,
        FOSSO_DISCOVERY_UNLOCK,
        FOSSO_KNOWN_PATH_UNLOCK,
        FOSSO_FIRST_CLEAR_PREFIX,
        FOSSO_REWARD_PREFIX,
        "dungeon_fosso_encounter",
        FOSSO_CONTENT_VERSION,
        FOSSO_RULESET_VERSION,
        16,
        FOSSO_CODEX_ENTRY,
        FOSSO_CORE_ID,
        FOSSO_CORE_NAME,
        FOSSO_RECIPE_UNLOCK,
        FOSSO_BRAZIER_LABEL,
        region_display="Vales dos Enforcados",
        encounter_count=5,
        basic_material_pool=FOSSO_BASIC_MATERIALS,
        catalyst_material=FOSSO_CATALYST,
        fragment_material=FOSSO_FRAGMENT,
        recipe_name="Relicário das Cordas Mortas",
    ),
    SANCTUARY_FAMILY_ID: DungeonFamily(
        SANCTUARY_FAMILY_ID,
        SANCTUARY_LOCATION,
        "Nv.18–20",
        SANCTUARY_ENTRY_LOCATION,
        SANCTUARY_ENTRY_LOCATION,
        SANCTUARY_DISCOVERY_UNLOCK,
        SANCTUARY_KNOWN_PATH_UNLOCK,
        SANCTUARY_FIRST_CLEAR_PREFIX,
        SANCTUARY_REWARD_PREFIX,
        "dungeon_sanctuary_encounter",
        SANCTUARY_CONTENT_VERSION,
        SANCTUARY_RULESET_VERSION,
        19,
        SANCTUARY_CODEX_ENTRY,
        SANCTUARY_CORE_ID,
        SANCTUARY_CORE_NAME,
        SANCTUARY_RECIPE_UNLOCK,
        SANCTUARY_BRAZIER_LABEL,
        region_display="Vales dos Enforcados",
        encounter_count=5,
        basic_material_pool=SANCTUARY_BASIC_MATERIALS,
        catalyst_material=SANCTUARY_CATALYST,
        fragment_material=SANCTUARY_FRAGMENT,
        recipe_name="Espada do Nó Antigo",
    ),
    NARETH_GALLERIES_FAMILY_ID: DungeonFamily(
        NARETH_GALLERIES_FAMILY_ID,
        "Galerias do Meridiano",
        "Nv.24–27",
        "Canais Secos",
        "Canais Secos",
        NARETH_GALLERIES_DISCOVERY_UNLOCK,
        NARETH_GALLERIES_KNOWN_PATH_UNLOCK,
        NARETH_GALLERIES_FIRST_CLEAR_PREFIX,
        NARETH_GALLERIES_REWARD_PREFIX,
        "dungeon_nareth_galleries_encounter",
        NARETH_GALLERIES_CONTENT_VERSION,
        NARETH_GALLERIES_RULESET_VERSION,
        26,
        "codex.location.galerias_do_meridiano",
        NARETH_GALLERIES_CORE_ID,
        NARETH_GALLERIES_CORE_NAME,
        NARETH_GALLERIES_RECIPE_UNLOCK,
        NARETH_GALLERIES_BRAZIER_LABEL,
        region_display="Planícies de Nareth",
        encounter_count=5,
        basic_material_pool=NARETH_DUNGEON_BASIC_MATERIALS,
        catalyst_material=NARETH_DUNGEON_CATALYST,
        fragment_material=NARETH_DUNGEON_FRAGMENT,
        recipe_name="Relicário do Circuito Retornado",
    ),
    NARETH_OBSERVATORY_FAMILY_ID: DungeonFamily(
        NARETH_OBSERVATORY_FAMILY_ID,
        "Observatório Afundado",
        "Nv.28–30",
        "Observatório do Eixo",
        "Observatório do Eixo",
        NARETH_OBSERVATORY_DISCOVERY_UNLOCK,
        NARETH_OBSERVATORY_KNOWN_PATH_UNLOCK,
        NARETH_OBSERVATORY_FIRST_CLEAR_PREFIX,
        NARETH_OBSERVATORY_REWARD_PREFIX,
        "dungeon_nareth_observatory_encounter",
        NARETH_OBSERVATORY_CONTENT_VERSION,
        NARETH_OBSERVATORY_RULESET_VERSION,
        29,
        "codex.location.observatorio_afundado",
        NARETH_OBSERVATORY_CORE_ID,
        NARETH_OBSERVATORY_CORE_NAME,
        NARETH_OBSERVATORY_RECIPE_UNLOCK,
        NARETH_OBSERVATORY_BRAZIER_LABEL,
        region_display="Planícies de Nareth",
        encounter_count=5,
        basic_material_pool=NARETH_DUNGEON_BASIC_MATERIALS,
        catalyst_material=NARETH_DUNGEON_CATALYST,
        fragment_material=NARETH_DUNGEON_FRAGMENT,
        recipe_name="Martelo da Referência",
    ),
    VARZEAS_INFIRMARY_FAMILY_ID: DungeonFamily(
        VARZEAS_INFIRMARY_FAMILY_ID,
        "Enfermaria Afundada",
        "Nv.34–37",
        VARZEAS_INFIRMARY_ENTRY_LOCATION,
        VARZEAS_INFIRMARY_ENTRY_LOCATION,
        VARZEAS_INFIRMARY_DISCOVERY_UNLOCK,
        VARZEAS_INFIRMARY_KNOWN_PATH_UNLOCK,
        VARZEAS_INFIRMARY_FIRST_CLEAR_PREFIX,
        VARZEAS_INFIRMARY_REWARD_PREFIX,
        "dungeon_varzeas_infirmary_encounter",
        VARZEAS_INFIRMARY_CONTENT_VERSION,
        VARZEAS_INFIRMARY_RULESET_VERSION,
        37,
        VARZEAS_INFIRMARY_CODEX_ENTRY,
        VARZEAS_INFIRMARY_CORE_ID,
        VARZEAS_INFIRMARY_CORE_NAME,
        VARZEAS_INFIRMARY_RECIPE_UNLOCK,
        VARZEAS_INFIRMARY_BRAZIER_LABEL,
        region_display="Várzeas Carmesins",
        encounter_count=5,
        basic_material_pool=VARZEAS_DUNGEON_BASIC_MATERIALS,
        catalyst_material=VARZEAS_DUNGEON_CATALYST,
        fragment_material=VARZEAS_DUNGEON_FRAGMENT,
        recipe_name=VARZEAS_INFIRMARY_RECIPE_NAME,
    ),
    VARZEAS_CISTERN_FAMILY_ID: DungeonFamily(
        VARZEAS_CISTERN_FAMILY_ID,
        "Cisterna de Transferência",
        "Nv.38–40",
        VARZEAS_CISTERN_ENTRY_LOCATION,
        VARZEAS_CISTERN_ENTRY_LOCATION,
        VARZEAS_CISTERN_DISCOVERY_UNLOCK,
        VARZEAS_CISTERN_KNOWN_PATH_UNLOCK,
        VARZEAS_CISTERN_FIRST_CLEAR_PREFIX,
        VARZEAS_CISTERN_REWARD_PREFIX,
        "dungeon_varzeas_cistern_encounter",
        VARZEAS_CISTERN_CONTENT_VERSION,
        VARZEAS_CISTERN_RULESET_VERSION,
        40,
        VARZEAS_CISTERN_CODEX_ENTRY,
        VARZEAS_CISTERN_CORE_ID,
        VARZEAS_CISTERN_CORE_NAME,
        VARZEAS_CISTERN_RECIPE_UNLOCK,
        VARZEAS_CISTERN_BRAZIER_LABEL,
        region_display="Várzeas Carmesins",
        encounter_count=5,
        basic_material_pool=VARZEAS_DUNGEON_BASIC_MATERIALS,
        catalyst_material=VARZEAS_DUNGEON_CATALYST,
        fragment_material=VARZEAS_DUNGEON_FRAGMENT,
        recipe_name=VARZEAS_CISTERN_RECIPE_NAME,
    ),
    ALTOS_PEDREIRA_FAMILY_ID: DungeonFamily(
        ALTOS_PEDREIRA_FAMILY_ID,
        "Pedreira do Contrapeso",
        "Nv.44–47",
        "Pedreiras Suspensas",
        "Pedreiras Suspensas",
        ALTOS_PEDREIRA_DISCOVERY_UNLOCK,
        ALTOS_PEDREIRA_KNOWN_PATH_UNLOCK,
        ALTOS_PEDREIRA_FIRST_CLEAR_PREFIX,
        ALTOS_PEDREIRA_REWARD_PREFIX,
        "dungeon_altos_pedreira_encounter",
        ALTOS_PEDREIRA_CONTENT_VERSION,
        ALTOS_PEDREIRA_RULESET_VERSION,
        47,
        "codex.altos.dungeon.pedreira_contrapeso",
        ALTOS_PEDREIRA_CORE_ID,
        ALTOS_PEDREIRA_CORE_NAME,
        ALTOS_PEDREIRA_RECIPE_UNLOCK,
        ALTOS_PEDREIRA_BRAZIER_LABEL,
        region_display="Altos Cinéreos",
        encounter_count=5,
        recipe_name=ALTOS_PEDREIRA_RECIPE_NAME,
        completion_xp=76,
        first_clear_xp=122,
        crowns=65,
        basic_material_weights=(
            ("material.altos.ferro_contrapeso", 4_500),
            ("material.altos.cinza_basalto", 3_500),
            ("material.altos.couro_escarpa", 1_000),
            ("material.altos.liquen_pedreira", 1_000),
        ),
    ),
    ALTOS_BASTILHA_FAMILY_ID: DungeonFamily(
        ALTOS_BASTILHA_FAMILY_ID,
        "Bastilha Profunda",
        "Nv.48–50",
        "Bastilha de Carga",
        "Bastilha de Carga",
        ALTOS_BASTILHA_DISCOVERY_UNLOCK,
        ALTOS_BASTILHA_KNOWN_PATH_UNLOCK,
        ALTOS_BASTILHA_FIRST_CLEAR_PREFIX,
        ALTOS_BASTILHA_REWARD_PREFIX,
        "dungeon_altos_bastilha_encounter",
        ALTOS_BASTILHA_CONTENT_VERSION,
        ALTOS_BASTILHA_RULESET_VERSION,
        50,
        ALTOS_BASTILHA_CODEX_ENTRY,
        ALTOS_BASTILHA_CORE_ID,
        ALTOS_BASTILHA_CORE_NAME,
        ALTOS_BASTILHA_RECIPE_UNLOCK,
        ALTOS_BASTILHA_BRAZIER_LABEL,
        region_display="Altos Cinéreos",
        encounter_count=5,
        recipe_name=ALTOS_BASTILHA_RECIPE_NAME,
        completion_xp=76,
        first_clear_xp=122,
        crowns=68,
        basic_material_weights=(
            ("material.altos.ferro_contrapeso", 5_000),
            ("material.altos.cinza_basalto", 3_500),
            ("material.altos.liquen_pedreira", 1_000),
            ("material.altos.couro_escarpa", 500),
        ),
    ),
    CONFINS_ARQUIVO_FAMILY_ID: DungeonFamily(
        CONFINS_ARQUIVO_FAMILY_ID,
        "Arquivo do Retorno",
        "Nv.54–57",
        CONFINS_ESTRADAS_AUSENTES,
        CONFINS_ESTRADAS_AUSENTES,
        CONFINS_ARQUIVO_DISCOVERY_UNLOCK,
        CONFINS_ARQUIVO_KNOWN_PATH_UNLOCK,
        CONFINS_ARQUIVO_FIRST_CLEAR_PREFIX,
        CONFINS_ARQUIVO_REWARD_PREFIX,
        "dungeon_confins_arquivo_encounter",
        CONFINS_ARQUIVO_CONTENT_VERSION,
        CONFINS_ARQUIVO_RULESET_VERSION,
        57,
        CONFINS_ARQUIVO_CODEX_ENTRY,
        CONFINS_ARQUIVO_CORE_ID,
        CONFINS_ARQUIVO_CORE_NAME,
        CONFINS_ARQUIVO_RECIPE_UNLOCK,
        CONFINS_ARQUIVO_BRAZIER_LABEL,
        region_display="Confins do Véu",
        encounter_count=5,
        recipe_name=CONFINS_ARQUIVO_RECIPE_NAME,
        completion_xp=77,
        first_clear_xp=123,
        crowns=77,
        basic_material_weights=CONFINS_ARQUIVO_BASIC_MATERIAL_WEIGHTS,
    ),
    CONFINS_CONTRADICOES_FAMILY_ID: DungeonFamily(
        CONFINS_CONTRADICOES_FAMILY_ID,
        "Câmara das Contradições",
        "Nv.58–60",
        "Nó Central",
        "Nó Central",
        CONFINS_CONTRADICOES_DISCOVERY_UNLOCK,
        CONFINS_CONTRADICOES_KNOWN_PATH_UNLOCK,
        CONFINS_CONTRADICOES_FIRST_CLEAR_PREFIX,
        CONFINS_CONTRADICOES_REWARD_PREFIX,
        "dungeon_confins_contradicoes_encounter",
        CONFINS_CONTRADICOES_CONTENT_VERSION,
        CONFINS_CONTRADICOES_RULESET_VERSION,
        60,
        CONFINS_CONTRADICOES_CODEX_ENTRY,
        CONFINS_CONTRADICOES_CORE_ID,
        CONFINS_CONTRADICOES_CORE_NAME,
        CONFINS_CONTRADICOES_RECIPE_UNLOCK,
        CONFINS_CONTRADICOES_BRAZIER_LABEL,
        region_display="Confins do Véu",
        encounter_count=5,
        recipe_name=CONFINS_CONTRADICOES_RECIPE_NAME,
        completion_xp=77,
        first_clear_xp=123,
        crowns=80,
        basic_material_weights=CONFINS_CONTRADICOES_BASIC_MATERIAL_WEIGHTS,
    ),
}


# Covis da história: mesma máquina das Masmorras (Solo, Grupo, retomada), com uma luta só.
# Ficam fora de DUNGEON_FAMILIES: não aparecem em Masmorras, Crônica nem no sorteio do Desbravar.
LAIR_FAMILIES = {
    CAMARA_LAIR_ID: DungeonFamily(
        CAMARA_LAIR_ID,
        "Câmara do Poente",
        "",
        REFUGE,
        "Refúgio do Ocaso",
        "",
        "",
        "",
        "story:lair:",
        "dungeon_story_lair_encounter",
        "story-1.0",
        GALLERIES_RULESET_VERSION,
        10,
        "codex.location.camara_do_poente",
        "material.tdo.nucleo_vigia_partido",
        "Olho Partido",
        "recipe.tdo.vigia_partido.eco",
        "",
        encounter_count=1,
    ),
    BERCO_LAIR_ID: DungeonFamily(
        BERCO_LAIR_ID,
        "Berço da Matriarca",
        "",
        VDE_VIGILIA,
        "Vigília do Vale",
        "",
        "",
        "",
        "story:lair:",
        "dungeon_story_lair_encounter",
        "story-1.0",
        GALLERIES_RULESET_VERSION,
        20,
        "codex.location.berco_da_matriarca",
        "material.vde.nucleo_matriarca_das_raizes",
        "Semente Mãe",
        "recipe.vde.matriarca.seiva",
        "",
        region_display="Vales dos Enforcados",
        encounter_count=1,
    ),
    ARCONTE_LAIR_ID: DungeonFamily(
        ARCONTE_LAIR_ID,
        "Câmara do Arconte",
        "",
        NARETH_POSTO,
        "Posto de Nareth",
        "",
        "",
        "",
        "story:lair:",
        "dungeon_story_lair_encounter",
        "story-1.0",
        GALLERIES_RULESET_VERSION,
        30,
        "codex.location.camara_do_arconte",
        "material.nareth.nucleo_arconte_invertido",
        "Coroa Invertida",
        "recipe.nareth.calibracao_do_arconte",
        "",
        region_display="Planícies de Nareth",
        encounter_count=1,
    ),
    MATRIZ_LAIR_ID: DungeonFamily(
        MATRIZ_LAIR_ID,
        "Câmara da Matriz",
        "",
        VARZEAS_PORTO,
        "Porto da Salmoura",
        "",
        "",
        "",
        "story:lair:",
        "dungeon_story_lair_encounter",
        "story-1.0",
        GALLERIES_RULESET_VERSION,
        40,
        "codex.location.camara_da_matriz",
        "material.varzeas.nucleo_matriz_rubra",
        "Pulso Rubro",
        "recipe.varzeas.matriz.regulacao",
        "",
        region_display="Várzeas Carmesins",
        encounter_count=1,
    ),
    COLOSSO_LAIR_ID: DungeonFamily(
        COLOSSO_LAIR_ID,
        "Coração do Colosso",
        "",
        ALTOS_ABRIGO,
        "Abrigo do Peso",
        "",
        "",
        "",
        "story:lair:",
        "dungeon_story_lair_encounter",
        "story-1.0",
        GALLERIES_RULESET_VERSION,
        50,
        "codex.location.coracao_do_colosso",
        "material.special.altos.core.colosso_cinereo",
        "Peito do Colosso",
        "recipe.altos.colosso.continuidade",
        "",
        region_display="Altos Cinéreos",
        encounter_count=1,
    ),
    REGENCIA_LAIR_ID: DungeonFamily(
        REGENCIA_LAIR_ID,
        "Câmara da Regência",
        "",
        CONFINS_ULTIMO_REFUGIO,
        "Último Refúgio",
        "",
        "",
        "",
        "story:lair:",
        "dungeon_story_lair_encounter",
        "story-1.0",
        GALLERIES_RULESET_VERSION,
        60,
        "codex.location.camara_da_regencia",
        "material.special.confins.core.regente_fraturado",
        "Registro Sobreposto",
        "recipe.confins.regente.eco_encerramento",
        "",
        region_display="Confins do Véu",
        encounter_count=1,
    ),
}
# Prêmio do chefe de cada ato: criatura do marco de XP e nome da receita na tela.
_LAIR_PRIZES = {
    1: ("vigia_partido", "Eco do Vigia Partido"),
    2: ("matriarca_raizes", "Seiva da Matriarca"),
    3: ("arconte_invertido", "Calibração do Arconte"),
    4: ("matriz_rubra", "Regulação da Matriz"),
    5: ("boss.altos.colosso_cinereo", "Continuidade do Colosso"),
    6: ("boss.confins.regente_fraturado", "Eco do Encerramento"),
}
ALL_FAMILIES = DUNGEON_FAMILIES | LAIR_FAMILIES


def _reference_percent_xp(reference_level: int) -> int:
    """Escala v1.0.0 (seção F.1): primeira vitória de Chefe = ceil(0,06 × XP(n_ref))."""
    return ceil_int(Decimal(level_xp(reference_level)) * Decimal("0.06"))


def _family(family_id: str | None) -> DungeonFamily:
    selected_id = family_id or CRYPT_FAMILY_ID
    try:
        return ALL_FAMILIES[selected_id]
    except KeyError as exc:
        raise ValueError(f"Unknown dungeon family: {selected_id}") from exc


async def stable_released(session: AsyncSession, character, family_id: str) -> bool:
    """Whether the Dungeon is released, by the same gates as the detail screen."""
    family = DUNGEON_FAMILIES[family_id]
    discovered = await session.scalar(
        select(Unlock.id).where(
            Unlock.character_id == character.id, Unlock.unlock_id == family.discovery_unlock
        )
    )
    if discovered is None:
        return False
    return True


def _encounter_count(family_id: str) -> int:
    family = ALL_FAMILIES.get(family_id)
    if family is None:
        raise ValueError(f"Unknown dungeon family: {family_id}")
    return family.encounter_count


def _encounter_environment(family_id: str, ordinal: int) -> str:
    if is_lair(family_id):
        return LAIR_FAMILIES[family_id].name
    if family_id == CRYPT_FAMILY_ID:
        return CRYPT_ENCOUNTERS[ordinal].environment
    if family_id == FOSSO_FAMILY_ID:
        return FOSSO_ENVIRONMENTS[ordinal]
    if family_id == SANCTUARY_FAMILY_ID:
        return SANCTUARY_ENVIRONMENTS[ordinal]
    if family_id == GALLERIES_FAMILY_ID:
        return {
            1: "Corredor de Guarda",
            2: "Junção dos Vigias",
            3: "Vigia Íntegro",
            4: "Câmara dos Condutores",
            5: "Custódio do Primeiro Selo",
        }[ordinal]
    if family_id == NARETH_GALLERIES_FAMILY_ID:
        return NARETH_GALLERIES_ENVIRONMENTS[ordinal]
    if family_id == NARETH_OBSERVATORY_FAMILY_ID:
        return NARETH_OBSERVATORY_ENVIRONMENTS[ordinal]
    if family_id == VARZEAS_INFIRMARY_FAMILY_ID:
        return VARZEAS_INFIRMARY_ENVIRONMENTS[ordinal]
    if family_id == VARZEAS_CISTERN_FAMILY_ID:
        return VARZEAS_CISTERN_ENVIRONMENTS[ordinal]
    if family_id == ALTOS_PEDREIRA_FAMILY_ID:
        return ALTOS_PEDREIRA_ENVIRONMENTS[ordinal]
    if family_id == ALTOS_BASTILHA_FAMILY_ID:
        return ALTOS_BASTILHA_ENVIRONMENTS[ordinal]
    if family_id == CONFINS_ARQUIVO_FAMILY_ID:
        return CONFINS_ARQUIVO_ENVIRONMENTS[ordinal]
    if family_id == CONFINS_CONTRADICOES_FAMILY_ID:
        return CONFINS_CONTRADICOES_ENVIRONMENTS[ordinal]
    raise ValueError(f"Unknown dungeon family: {family_id}")


def _encounter_specs(run, ordinal: int):
    family_id = getattr(run, "dungeon_family_id", CRYPT_FAMILY_ID)
    if is_lair(family_id):
        return lair_encounter_specs(family_id, run.initial_group_size)
    if family_id == CRYPT_FAMILY_ID:
        return encounter_specs(ordinal)
    if family_id == FOSSO_FAMILY_ID:
        return fosso_encounter_specs(
            ordinal, run.initial_group_size, run.reference_level
        )
    if family_id == SANCTUARY_FAMILY_ID:
        return sanctuary_encounter_specs(
            ordinal, run.initial_group_size, run.reference_level
        )
    if family_id == GALLERIES_FAMILY_ID:
        return gallery_encounter_specs(
            ordinal, run.initial_group_size, run.reference_level
        )
    if family_id in {NARETH_GALLERIES_FAMILY_ID, NARETH_OBSERVATORY_FAMILY_ID}:
        return nareth_dungeon_encounter_specs(
            family_id, ordinal, run.initial_group_size, run.reference_level
        )
    if family_id in {VARZEAS_INFIRMARY_FAMILY_ID, VARZEAS_CISTERN_FAMILY_ID}:
        return varzeas_dungeon_encounter_specs(
            family_id,
            ordinal,
            run.initial_group_size,
            DUNGEON_FAMILIES[family_id].reference_level,
        )
    if family_id == ALTOS_PEDREIRA_FAMILY_ID:
        return altos_pedreira_encounter_specs(
            ordinal, run.initial_group_size
        )
    if family_id == ALTOS_BASTILHA_FAMILY_ID:
        return altos_bastilha_encounter_specs(
            ordinal, run.initial_group_size
        )
    if family_id == CONFINS_ARQUIVO_FAMILY_ID:
        return confins_arquivo_encounter_specs(
            ordinal, run.initial_group_size
        )
    if family_id == CONFINS_CONTRADICOES_FAMILY_ID:
        return confins_contradicoes_encounter_specs(
            ordinal, run.initial_group_size
        )
    raise ValueError(f"Unknown dungeon family: {family_id}")


def _enemy_rewards_for(run, ordinal: int):
    if is_lair(run.dungeon_family_id):
        return ()  # campaign_boss_enemy_xp = 0 (Terras do Ocaso v1.0.19 §14.3)
    if run.dungeon_family_id == CRYPT_FAMILY_ID:
        return enemy_rewards(ordinal)
    if run.dungeon_family_id == FOSSO_FAMILY_ID:
        return fosso_enemy_rewards(ordinal)
    if run.dungeon_family_id == SANCTUARY_FAMILY_ID:
        return sanctuary_enemy_rewards(ordinal)
    if run.dungeon_family_id == GALLERIES_FAMILY_ID:
        return gallery_enemy_rewards(ordinal)
    if run.dungeon_family_id in {
        NARETH_GALLERIES_FAMILY_ID,
        NARETH_OBSERVATORY_FAMILY_ID,
    }:
        return nareth_dungeon_enemy_rewards(run.dungeon_family_id, ordinal)
    if run.dungeon_family_id in {VARZEAS_INFIRMARY_FAMILY_ID, VARZEAS_CISTERN_FAMILY_ID}:
        return varzeas_dungeon_enemy_rewards(
            run.dungeon_family_id,
            ordinal,
            DUNGEON_FAMILIES[run.dungeon_family_id].reference_level,
        )
    if run.dungeon_family_id == ALTOS_PEDREIRA_FAMILY_ID:
        return altos_pedreira_enemy_rewards(ordinal)
    if run.dungeon_family_id == ALTOS_BASTILHA_FAMILY_ID:
        return altos_bastilha_enemy_rewards(ordinal)
    if run.dungeon_family_id == CONFINS_ARQUIVO_FAMILY_ID:
        return confins_arquivo_enemy_rewards(ordinal)
    if run.dungeon_family_id == CONFINS_CONTRADICOES_FAMILY_ID:
        return confins_contradicoes_enemy_rewards(ordinal)
    raise ValueError(f"Unknown dungeon family: {run.dungeon_family_id}")


def _encounter_definition(family_id: str, ordinal: int) -> str:
    if family_id == CRYPT_FAMILY_ID:
        return CRYPT_ENCOUNTERS[ordinal].definition_id
    if family_id not in ALL_FAMILIES:
        raise ValueError(f"Unknown dungeon family: {family_id}")
    return f"{family_id}.encounter.{ordinal}"


@dataclass(frozen=True, slots=True)
class DungeonView:
    kind: str
    character_id: UUID
    character_name: str
    level: int
    location: str
    hp: Decimal
    max_hp: Decimal
    vigor: int
    max_vigor: int
    run_id: UUID | None = None
    state_version: int = 0
    ordinal: int = 0
    environment: str = ""
    has_brazier: bool | None = None
    brazier_activated: bool = False
    consumable_uses: int = 0
    activity_id: UUID | None = None
    encounter_id: UUID | None = None
    combat: object | None = None
    context: str = "dungeon"
    stage: str = "dungeon"
    xp: int = 0
    consumable_options: tuple[CombatConsumableOption, ...] = ()
    consumable_quantities: tuple[tuple[str, int], ...] = ()
    consumable_screen: str | None = None
    selected_consumable_id: str | None = None
    selected_target_id: str | None = None
    selection_parent: str = "items"
    consumable_notice: str | None = None
    consumable_page: int = 0
    ready_consumable_option: CombatConsumableOption | None = None
    trial_stage_caption: str | None = None
    reward_lines: tuple[str, ...] = ()
    first_clear: bool = False
    reason: str | None = None
    keys: int = 0
    key_price: int = 0
    keys_bought: int = 0
    family_id: str = CRYPT_FAMILY_ID
    dungeon_name: str = "Cripta do Ocaso"
    range_label: str = "Nv.4–7"
    entry_display: str = "Charneca da Fuligem"
    region_display: str = "Terras do Ocaso"
    brazier_label: str = "Braseiro do Silêncio"
    known_dungeons: tuple[tuple[str, str, str, str, str], ...] = ()
    lobby_id: UUID | None = None
    lobby_mode: str | None = None
    party_members: tuple[tuple[str, int, Decimal, Decimal, int, str], ...] = ()
    combat_actor_key: str | None = None
    lobby_version: int = 0
    invite_id: UUID | None = None
    lobby_leader: bool = False
    lobby_member_status: str | None = None
    member_status: str | None = None
    run_leader: bool = False
    # (classe, tag de guilda) de cada linha de party_members, na mesma ordem.
    party_identity: tuple[tuple[str, str | None], ...] = ()
    # Solo = 1 membro na entrada; escolhe a variante dos textos (Solo/Grupo).
    group_size: int = 1
    # Derrotas com Braseiro da run (escolhe a variante 1-2-3 do texto de Derrota).
    brazier_defeats: int = 0
    # Masmorra fracassada: XP que caiu e volta com uma vitória nela.
    fallen_xp: int = 0
    # Lobby vindo da party: (nome, nível, motivo de bloqueio ou None, é líder) na ordem da
    # party; ``roster_mask`` marca quem o líder escolheu (bit i = i-ésimo integrante).
    roster: tuple[tuple[str, int, str | None, bool], ...] = ()
    roster_mask: int = 0
    roster_revision: int = 0
    # Bloqueio nominal: (nome, motivo) de cada escolhido que não pode entrar.
    blocked: tuple[tuple[str, str], ...] = ()
    # Convites recém-criados pela party: (nome, telegram_id, invite_id).
    invited: tuple[tuple[str, int, UUID], ...] = ()


class DungeonService:
    """Global durable run semantics. D1 exposes only solo run creation."""

    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        if not server_id or len(server_id) > 64:
            raise ValueError("A trusted server id is required")
        self.sessions = sessions
        self.server_id = server_id
        self.bestiary = BestiaryRecorder()
        self.road = RoadService(sessions, server_id)

    async def known(self, actor: int) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            # Decisão do autor 2026-12-24: a lista mostra as Masmorras da Região atual.
            region = await session.scalar(
                select(WorldState.region).where(WorldState.character_id == character.id)
            )
            known = []
            for family in DUNGEON_FAMILIES.values():
                if region is not None and family.region_display != region:
                    continue
                if (
                    await self._has_unlock(session, character.id, family.discovery_unlock)
                    and await self._has_required_quests(session, character.id, family)
                ):
                    known.append(
                        (
                            family.family_id,
                            family.name,
                            family.range_label,
                            family.entry_display,
                            family.region_display,
                        )
                    )
            return self._view(
                character,
                kind="known" if known else "empty",
                known_dungeons=tuple(known),
            )

    async def detail(self, actor: int, family_id: str = CRYPT_FAMILY_ID) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            family = ALL_FAMILIES.get(family_id)
            if family is None or not await self._entry_open(
                session, character.id, family
            ) or not await self._has_required_quests(session, character.id, family):
                return self._view(character, kind="hidden", family_id=family_id)
            return await self._detail(session, character, reason=None,
                family_id=family.family_id,
            )

    async def prepare_group(self, actor: int, family_id: str) -> DungeonView | None:
        """Open a durable invitation lobby without reserving Vigor."""
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            family = ALL_FAMILIES.get(family_id)
            reason = await self._eligibility_reason(session, character, family)
            if is_lair(family_id) and not await self._entry_open(session, character.id, family):
                reason = "gate"
            if reason:
                return await self._detail(session, character, reason=reason, family_id=family_id)
            lobby = DungeonLobby(
                id=uuid4(),
                dungeon_family_id=family_id,
                difficulty=DUNGEON_DIFFICULTY_COLUMN,
                mode="invite",
                status="forming",
                leader_character_id=character.id,
                state_version=0,
                expires_at=datetime.now(UTC) + LOBBY_IDLE_LIMIT,
            )
            session.add(lobby)
            member = DungeonLobbyMember(
                lobby_id=lobby.id,
                character_id=character.id,
                position=1,
                status="joined",
            )
            session.add(member)
            await session.flush()
            member.foreground_activity_id = await self._new_lobby_foreground(
                session, character, family, lobby.id, lobby.state_version
            )
            return await self._lobby_view(session, character, lobby, member)

    async def _party_rows(self, session, character):
        """Party ativa do personagem e seus integrantes (mesma ordem de ``GroupService``)."""
        membership = await session.get(SocialGroupMember, character.id)
        if membership is None:
            return None
        group = await session.get(SocialGroup, membership.group_id)
        if group is None or group.status != "active" or group.server_id != self.server_id:
            return None
        rows = (
            await session.execute(
                select(SocialGroupMember, Character)
                .join(Character, Character.id == SocialGroupMember.character_id)
                .where(SocialGroupMember.group_id == group.id)
                .order_by(SocialGroupMember.joined_at, Character.id)
            )
        ).all()
        return group, [member_character for _member, member_character in rows]

    async def _party_roster_view(
        self, session, character, family, group, members, mask, *, reason=None, blocked=()
    ):
        full = (1 << len(members)) - 1
        mask = full if mask is None else mask & full
        roster = []
        for member in members:
            blocker = await self._eligibility_reason(session, member, family)
            roster.append(
                (
                    await combat_display_name(session, member),
                    member.level,
                    blocker,
                    member.id == group.leader_character_id,
                )
            )
        view = self._view(
            character, kind="party_roster", family_id=family.family_id, reason=reason
        )
        return replace(
            view,
            roster=tuple(roster),
            party_identity=tuple((member.character_class, None) for member in members),
            # O convite enviado aos outros integrantes mostra o líder com o clã dele.
            character_name=await combat_display_name(session, character),
            roster_mask=mask,
            roster_revision=group.revision,
            lobby_leader=group.leader_character_id == character.id,
            blocked=tuple(blocked),
        )

    async def party_roster(
        self, actor: int, family_id: str, mask: int | None = None
    ) -> DungeonView | None:
        """Tela do lobby: integrantes da party, com o motivo de quem não pode entrar."""
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            family = ALL_FAMILIES.get(family_id)
            if family is None:
                return self._view(character, kind="stale")
            context = await self._party_rows(session, character)
            if context is None:
                return await self._detail(session, character, reason="no_party", family_id=family_id
                )
            group, members = context
            return await self._party_roster_view(
                session, character, family, group, members, mask
            )

    async def open_party_lobby(
        self, actor: int, family_id: str, mask: int, revision: int
    ) -> DungeonView | None:
        """O líder da party escolhe quem entra (1 a 4); bloqueio cita nome e motivo.

        Um escolhido (só o líder) entra Solo. Com dois ou mais, abre o lobby com convite
        pendente para cada um; ninguém entra sem aceitar nem é deixado de fora em silêncio.
        A party não é alterada: continua depois da masmorra.
        """
        async with self.sessions.begin() as session:
            leader = await self._locked_character(session, actor)
            if leader is None:
                return None
            family = ALL_FAMILIES.get(family_id)
            if family is None:
                return self._view(leader, kind="stale")
            context = await self._party_rows(session, leader)
            if context is None:
                return await self._detail(session, leader, reason="no_party", family_id=family_id)
            group, members = context
            if group.leader_character_id != leader.id:
                return await self._party_roster_view(
                    session, leader, family, group, members, mask, reason="party_leader"
                )
            if group.revision != revision:
                return await self._party_roster_view(
                    session, leader, family, group, members, None, reason="stale"
                )
            selected = [row for index, row in enumerate(members) if mask & (1 << index)]
            if is_lair(family_id) and not await self._entry_open(session, leader.id, family):
                return await self._detail(session, leader, reason="gate", family_id=family_id)
            if (
                leader.id not in {row.id for row in selected}
                or not PARTY_MIN_SIZE <= len(selected) <= PARTY_MAX_SIZE
            ):
                return await self._party_roster_view(
                    session, leader, family, group, members, mask, reason="selection"
                )
            blocked = []
            for row in selected:
                blocker = await self._eligibility_reason(session, row, family)
                if blocker:
                    blocked.append((row.name, blocker))
            if blocked:
                return await self._party_roster_view(
                    session,
                    leader,
                    family,
                    group,
                    members,
                    mask,
                    reason="blocked",
                    blocked=blocked,
                )
            if len(selected) == 1:
                solo = True
            else:
                solo = False
                lobby = DungeonLobby(
                    id=uuid4(),
                    dungeon_family_id=family_id,
                    difficulty=DUNGEON_DIFFICULTY_COLUMN,
                    mode="invite",
                    status="forming",
                    leader_character_id=leader.id,
                    state_version=0,
                    expires_at=datetime.now(UTC) + LOBBY_IDLE_LIMIT,
                )
                session.add(lobby)
                leader_member = DungeonLobbyMember(
                    lobby_id=lobby.id,
                    character_id=leader.id,
                    position=1,
                    status="joined",
                )
                session.add(leader_member)
                # O lobby precisa existir no banco antes dos convites (chave estrangeira lobby_id).
                await session.flush()
                invites = []
                for row in selected:
                    if row.id == leader.id:
                        continue
                    invite = DungeonInvite(
                        id=uuid4(),
                        lobby_id=lobby.id,
                        inviter_character_id=leader.id,
                        invitee_character_id=row.id,
                        status="pending",
                        state_version=0,
                        expires_at=datetime.now(UTC) + INVITE_LIMIT,
                    )
                    session.add(invite)
                    invites.append((row.name, row.telegram_id, invite.id))
                await session.flush()
                leader_member.foreground_activity_id = await self._new_lobby_foreground(
                    session, leader, family, lobby.id, lobby.state_version
                )
                view = await self._lobby_view(session, leader, lobby, leader_member)
                return replace(view, invited=tuple(invites))
        if solo:
            return await self.start_solo(actor, family_id)
        return None

    async def invite_by_name(
        self, actor: int, lobby_id: UUID, version: int, character_name: str
    ) -> DungeonView | None:
        """Invite one eligible character using only their exact public character name."""
        async with self.sessions.begin() as session:
            leader = await self._locked_character(session, actor)
            if leader is None:
                return None
            lobby = await session.scalar(
                select(DungeonLobby).where(DungeonLobby.id == lobby_id).with_for_update()
            )
            if lobby is None or lobby.state_version != version or lobby.status != "forming":
                return await self._view_for_lobby(session, leader, lobby_id, kind="stale")
            if lobby.leader_character_id != leader.id:
                return await self._lobby_view(session, leader, lobby, None, reason="leader")
            target_name = character_name.strip()
            target = await session.scalar(
                select(Character)
                .where(
                    Character.server_id == self.server_id,
                    Character.name == target_name,
                )
                .with_for_update()
            )
            if target is None or target.id == leader.id:
                return await self._lobby_view(session, leader, lobby, None, reason="not_found")
            reason = await self._eligibility_reason(
                session,
                target,
                ALL_FAMILIES.get(lobby.dungeon_family_id),
            )
            if reason:
                return await self._lobby_view(session, leader, lobby, None, reason=reason)
            members = (
                await session.scalars(
                    select(DungeonLobbyMember).where(
                        DungeonLobbyMember.lobby_id == lobby.id,
                        DungeonLobbyMember.status.in_(OPEN_LOBBY_MEMBER_STATUSES),
                    )
                )
            ).all()
            existing_invite = await session.scalar(
                select(DungeonInvite).where(
                    DungeonInvite.lobby_id == lobby.id,
                    DungeonInvite.invitee_character_id == target.id,
                    DungeonInvite.status == "pending",
                )
            )
            if len(members) >= 4 or existing_invite is not None:
                return await self._lobby_view(session, leader, lobby, None, reason="full")
            invite = DungeonInvite(
                id=uuid4(),
                lobby_id=lobby.id,
                inviter_character_id=leader.id,
                invitee_character_id=target.id,
                status="pending",
                state_version=0,
                expires_at=datetime.now(UTC) + INVITE_LIMIT,
            )
            session.add(invite)
            lobby.expires_at = datetime.now(UTC) + LOBBY_IDLE_LIMIT
            lobby.state_version += 1
            await session.flush()
            return await self._lobby_view(
                session, leader, lobby, None, reason=f"invited:{target.name}"
            )

    async def invite_active_lobby_by_name(
        self, actor: int, character_name: str
    ) -> DungeonView | None:
        """Invite a character by exact name from the caller's forming group."""
        async with self.sessions.begin() as session:
            leader = await self._character(session, actor)
            if leader is None:
                return None
            lobby = await session.scalar(
                select(DungeonLobby)
                .join(DungeonLobbyMember, DungeonLobbyMember.lobby_id == DungeonLobby.id)
                .where(
                    DungeonLobbyMember.character_id == leader.id,
                    DungeonLobby.leader_character_id == leader.id,
                    DungeonLobby.status == "forming",
                )
                .order_by(DungeonLobby.created_at.desc())
            )
            if lobby is None:
                return self._view(leader, kind="stale")
            lobby_id, version = lobby.id, lobby.state_version
        return await self.invite_by_name(actor, lobby_id, version, character_name)

    async def pending_invite(self, actor: int) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            invite = await session.scalar(
                select(DungeonInvite)
                .where(
                    DungeonInvite.invitee_character_id == character.id,
                    DungeonInvite.status == "pending",
                    DungeonInvite.expires_at > datetime.now(UTC),
                )
                .order_by(DungeonInvite.created_at)
            )
            if invite is None:
                return None
            lobby = await session.get(DungeonLobby, invite.lobby_id)
            if lobby is None or lobby.status != "forming":
                return None
            return await self._lobby_view(
                session, character, lobby, None, kind="invite", invite_id=invite.id
            )

    async def respond_invite(
        self, actor: int, invite_id: UUID, *, accept: bool
    ) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            invite = await session.scalar(
                select(DungeonInvite).where(DungeonInvite.id == invite_id).with_for_update()
            )
            if (
                invite is None
                or invite.invitee_character_id != character.id
                or invite.status != "pending"
                or invite.expires_at <= datetime.now(UTC)
            ):
                return self._view(character, kind="stale")
            lobby = await session.scalar(
                select(DungeonLobby).where(DungeonLobby.id == invite.lobby_id).with_for_update()
            )
            if lobby is None or lobby.status != "forming":
                invite.status = "expired"
                return self._view(character, kind="stale")
            if not accept:
                invite.status = "declined"
                invite.state_version += 1
                return await self._lobby_view(
                    session, character, lobby, None, kind="invite_declined"
                )
            family = ALL_FAMILIES.get(lobby.dungeon_family_id)
            reason = await self._eligibility_reason(session, character, family)
            if reason:
                invite.status = "expired"
                return await self._lobby_view(
                    session, character, lobby, None, kind="invite", reason=reason
                )
            members = (
                await session.scalars(
                    select(DungeonLobbyMember)
                    .where(
                        DungeonLobbyMember.lobby_id == lobby.id,
                        DungeonLobbyMember.status.in_(OPEN_LOBBY_MEMBER_STATUSES),
                    )
                    .order_by(DungeonLobbyMember.position)
                    .with_for_update()
                )
            ).all()
            if len(members) >= 4:
                invite.status = "expired"
                return await self._lobby_view(
                    session, character, lobby, None, kind="invite", reason="full"
                )
            member = DungeonLobbyMember(
                lobby_id=lobby.id,
                character_id=character.id,
                position=next(
                    position
                    for position in range(1, 5)
                    if position not in {row.position for row in members}
                ),
                status="joined",
            )
            session.add(member)
            self._reset_lobby_confirmations(members)
            invite.status = "accepted"
            invite.state_version += 1
            lobby.state_version += 1
            lobby.expires_at = datetime.now(UTC) + LOBBY_IDLE_LIMIT
            await session.flush()
            member.foreground_activity_id = await self._new_lobby_foreground(
                session, character, family, lobby.id, lobby.state_version
            )
            return await self._lobby_view(session, character, lobby, member)

    async def confirm_entry(self, actor: int, lobby_id: UUID, version: int) -> DungeonView | None:
        """Mark one member ready; the last confirmation (minimum two) enters directly."""
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            lobby = await session.scalar(
                select(DungeonLobby).where(DungeonLobby.id == lobby_id).with_for_update()
            )
            if lobby is None or lobby.state_version != version or lobby.status != "forming":
                return await self._view_for_lobby(session, character, lobby_id, kind="stale")
            now = datetime.now(UTC)
            if lobby.expires_at <= now:
                await self._cancel_lobby(session, lobby, expired=True)
                return await self._lobby_view(session, character, lobby, None, kind="expired")
            members = await self._open_lobby_members(session, lobby.id, lock=True)
            member = next((row for row in members if row.character_id == character.id), None)
            if member is None:
                return await self._lobby_view(
                    session, character, lobby, None, reason="membership"
                )
            if member.status != "confirmed":
                member.status = "confirmed"
                member.confirmed_at = now
            lobby.state_version += 1
            lobby.expires_at = now + LOBBY_IDLE_LIMIT
            if len(members) < 2 or any(row.status != "confirmed" for row in members):
                return await self._lobby_view(session, character, lobby, member)
            pending_invite = await session.scalar(
                select(DungeonInvite.id)
                .where(
                    DungeonInvite.lobby_id == lobby.id,
                    DungeonInvite.status == "pending",
                    DungeonInvite.expires_at > now,
                )
                .limit(1)
            )
            if pending_invite is not None:
                # Ninguém da party fica de fora em silêncio: espera a resposta ou o prazo.
                return await self._lobby_view(
                    session, character, lobby, member, reason="pending_invites"
                )
            family = ALL_FAMILIES.get(lobby.dungeon_family_id)
            for row in members:
                candidate = await session.scalar(
                    select(Character).where(Character.id == row.character_id).with_for_update()
                )
                reason = (
                    "eligibility"
                    if candidate is None
                    else await self._eligibility_reason(
                        session,
                        candidate,
                        family,
                        allowed_activity_id=row.foreground_activity_id,
                        allowed_lobby_id=lobby.id,
                    )
                )
                if reason:
                    self._reset_lobby_confirmations(members)
                    return await self._lobby_view(
                        session, character, lobby, member, reason=reason
                    )
            run = await self._materialize_lobby_run(session, lobby, members)
            if run is None:
                self._reset_lobby_confirmations(members)
                return await self._lobby_view(
                    session, character, lobby, member, reason="eligibility"
                )
            lobby.status = "started"
            lobby.run_id = run.id
            for row in members:
                row.status = "left"  # daqui em diante quem vale é o DungeonRunMember
            lobby.state_version += 1
            run_member = await session.scalar(
                select(DungeonRunMember).where(
                    DungeonRunMember.run_id == run.id,
                    DungeonRunMember.character_id == character.id,
                )
            )
            return await self._start_current_encounter(session, character, run, run_member)

    async def close_pending_invites(self, actor: int, lobby_id: UUID) -> bool:
        """Líder começa sem quem não respondeu: os convites abertos do lobby são cancelados."""
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            lobby = await session.scalar(
                select(DungeonLobby).where(DungeonLobby.id == lobby_id).with_for_update()
            )
            if (
                character is None
                or lobby is None
                or lobby.status != "forming"
                or lobby.leader_character_id != character.id
            ):
                return False
            invites = (
                await session.scalars(
                    select(DungeonInvite)
                    .where(
                        DungeonInvite.lobby_id == lobby.id, DungeonInvite.status == "pending"
                    )
                    .with_for_update()
                )
            ).all()
            for invite in invites:
                invite.status = "cancelled"
                invite.state_version += 1
            return True

    async def leave_lobby(self, actor: int, lobby_id: UUID, version: int) -> DungeonView | None:
        """Leader closes the lobby; any other member leaves alone and confirmations reset."""
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            lobby = await session.scalar(
                select(DungeonLobby).where(DungeonLobby.id == lobby_id).with_for_update()
            )
            if lobby is None or lobby.state_version != version or lobby.status != "forming":
                return await self._view_for_lobby(session, character, lobby_id, kind="stale")
            members = await self._open_lobby_members(session, lobby.id, lock=True)
            participant = next(
                (row for row in members if row.character_id == character.id), None
            )
            if participant is None:
                return self._view(character, kind="stale")
            if lobby.leader_character_id == character.id:
                await self._cancel_lobby(session, lobby)
                return await self._lobby_view(
                    session, character, lobby, participant, kind="cancelled"
                )
            participant.status = "left"
            await self._finish_lobby_foreground(session, participant)
            await session.delete(participant)
            self._reset_lobby_confirmations(
                [row for row in members if row.character_id != character.id]
            )
            lobby.state_version += 1
            lobby.expires_at = datetime.now(UTC) + LOBBY_IDLE_LIMIT
            return await self._lobby_view(session, character, lobby, participant, kind="cancelled")

    async def _open_lobby_members(self, session, lobby_id, *, lock=False):
        query = (
            select(DungeonLobbyMember)
            .where(
                DungeonLobbyMember.lobby_id == lobby_id,
                DungeonLobbyMember.status.in_(OPEN_LOBBY_MEMBER_STATUSES),
            )
            .order_by(DungeonLobbyMember.position)
        )
        if lock:
            query = query.with_for_update()
        return list((await session.scalars(query)).all())

    @staticmethod
    def _reset_lobby_confirmations(members) -> None:
        """Masmorras v1.0 §4: any entry or exit clears every confirmation."""
        for row in members:
            if row.status == "confirmed":
                row.status = "joined"
                row.confirmed_at = None

    async def start_solo(
        self,
        actor: int,
        family_id: str = CRYPT_FAMILY_ID,
    ) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            family = ALL_FAMILIES.get(family_id)
            if family is None:
                return self._view(character, kind="stale")
            run, member = await self._active_run(session, character.id, lock=True)
            if run is not None:
                if self._expired(run):
                    await self._expire(session, character, run, member)
                    return await self._run_view(session, character, run, member, kind="expired")
                return await self._run_view(session, character, run, member)
            world = await session.scalar(
                select(WorldState).where(WorldState.character_id == character.id).with_for_update()
            )
            if (
                world is None
                or not await self._entry_open(session, character.id, family)
                or not await self._has_required_quests(session, character.id, family)
            ):
                return await self._detail(session, character, reason="gate", family_id=family_id)
            active_activity = await session.scalar(
                select(GameActivity.id)
                .where(GameActivity.character_id == character.id, GameActivity.status == "active")
                .with_for_update()
            )
            if active_activity is not None:
                return await self._detail(session, character, reason="foreground")
            if not await self._spend_key(session, character, family):
                return await self._detail(session, character, reason="key", family_id=family_id)
            vigor_short = await self._consume_entry_vigor(session, character, DUNGEON_RULES.vigor)
            equipment = await load_equipment_configuration(session, character)
            reconcile_character_hp(character, equipment)
            arts = await load_active_art_configuration(session, character)
            snapshot = equipment.to_data(RULESET) | arts.to_data()
            run_id = uuid4()
            seed = uuid4().hex
            now = datetime.now(UTC)
            run = DungeonRun(
                id=run_id,
                dungeon_family_id=family.family_id,
                difficulty=DUNGEON_DIFFICULTY_COLUMN,
                status="active",
                ruleset_version=family.ruleset_version,
                content_version=family.content_version,
                reference_level=family.reference_level,
                initial_group_size=1,
                current_encounter_ordinal=1,
                state_version=0,
                seed=seed,
                has_brazier=(
                not is_lair(family.family_id) and roll_brazier(seed)
            ),
                brazier_activated=False,
                brazier_after_encounter=3,
                active_checkpoint_encounter=None,
                progress={
                    "internal_xp": 0,
                    "retry_available": False,
                    "family_id": family.family_id,
                },
                created_at=now,
                last_activity_at=now,
            )
            member = DungeonRunMember(
                run_id=run_id,
                character_id=character.id,
                position=1,
                status="active",
                vigor_short=vigor_short,
                consumable_uses=0,
                combat_configuration=snapshot,
                hp=character.hp,
                max_hp=character.max_hp,
                run_state={},
                contribution={},
            )
            session.add_all([run, member])
            session.add_all(
                DungeonRunEncounter(
                    run_id=run_id,
                    encounter_ordinal=ordinal,
                    definition_id=_encounter_definition(family.family_id, ordinal),
                    status="pending",
                    activity_id=None,
                    attempt_count=0,
                    progress={},
                    reward_settled=False,
                )
                for ordinal in range(1, _encounter_count(family.family_id) + 1)
            )
            await session.flush()
            await self._create_lobby_activity(session, character, run)
            await self._ensure_codex_entry(session, character.id, family.codex_entry)
            world.region = family.region_display
            world.location = family.name
            return await self._start_current_encounter(session, character, run, member)

    async def resume(self, actor: int) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            run, member = await self._active_run(session, character.id, lock=True)
            if run is None:
                now = datetime.now(UTC)
                invite = await session.scalar(
                    select(DungeonInvite)
                    .where(
                        DungeonInvite.invitee_character_id == character.id,
                        DungeonInvite.status == "pending",
                    )
                    .order_by(DungeonInvite.created_at)
                    .with_for_update()
                )
                if invite is not None:
                    if invite.expires_at <= now:
                        invite.status = "expired"
                    else:
                        lobby = await session.scalar(
                            select(DungeonLobby).where(DungeonLobby.id == invite.lobby_id)
                        )
                        if lobby is not None and lobby.status == "forming":
                            return await self._lobby_view(
                                session,
                                character,
                                lobby,
                                None,
                                kind="invite",
                                invite_id=invite.id,
                            )
                lobby_member = await session.scalar(
                    select(DungeonLobbyMember)
                    .join(DungeonLobby, DungeonLobby.id == DungeonLobbyMember.lobby_id)
                    .where(
                        DungeonLobbyMember.character_id == character.id,
                        DungeonLobbyMember.status.in_(
                            (*OPEN_LOBBY_MEMBER_STATUSES, *LEGACY_LOBBY_MEMBER_STATUSES)
                        ),
                        DungeonLobby.status.in_(("forming", *LEGACY_LOBBY_STATUSES)),
                    )
                    .order_by(DungeonLobby.created_at.desc())
                    .with_for_update(of=DungeonLobbyMember)
                )
                if lobby_member is not None:
                    lobby = await session.scalar(
                        select(DungeonLobby)
                        .where(DungeonLobby.id == lobby_member.lobby_id)
                        .with_for_update()
                    )
                    # Lobbies de Pareamento/"Confirmar Grupo" anteriores à v1.0 expiram.
                    legacy = (
                        lobby.status in LEGACY_LOBBY_STATUSES
                        or lobby.mode == "matchmaking"
                        or lobby_member.status in LEGACY_LOBBY_MEMBER_STATUSES
                    )
                    if legacy or lobby.expires_at <= now:
                        await self._cancel_lobby(session, lobby, expired=True)
                        return await self._lobby_view(
                            session, character, lobby, lobby_member, kind="expired"
                        )
                    return await self._lobby_view(session, character, lobby, lobby_member)
                return None
            now = datetime.now(UTC)
            if (
                now - run.last_activity_at >= DUNGEON_IDLE_LIMIT
                or now - run.created_at >= DUNGEON_ABSOLUTE_LIMIT
            ):
                await self._expire(session, character, run, member)
                return await self._run_view(session, character, run, member, kind="expired")
            activity = await self._active_activity(session, character.id)
            return await self._run_view(session, character, run, member, activity=activity)

    async def begin_encounter(
        self, actor: int, run_id: UUID, state_version: int
    ) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            run, member = await self._active_run(session, character.id, run_id=run_id, lock=True)
            if run is None:
                return self._view(character, kind="stale")
            if self._expired(run):
                await self._expire(session, character, run, member)
                return await self._run_view(session, character, run, member, kind="expired")
            if run.state_version != state_version or (run.progress or {}).get("awaiting_brazier"):
                activity = await self._active_activity(session, character.id)
                return await self._run_view(session, character, run, member, activity=activity)
            if member.status != "active" or not await self._is_run_leader(
                session, run, character.id
            ):
                return await self._run_view(session, character, run, member)
            return await self._start_current_encounter(session, character, run, member)

    async def _chain_next_encounter(self, session, character, run, member):
        """Masmorras v1.0: o próximo combate começa sozinho; só Braseiro/retry/fim interrompem."""
        progress = run.progress or {}
        if (
            run.status != "active"
            or progress.get("awaiting_brazier")
            or progress.get("retry_available")
            or member is None
            or member.status != "active"
        ):
            return await self._run_view(session, character, run, member)
        return await self._start_current_encounter(session, character, run, member)

    async def _start_current_encounter(self, session, character, run, member):
        """Cria o combate do encontro atual (idempotente: reusa combate ativo)."""
        encounter = await session.scalar(
            select(DungeonRunEncounter)
            .where(
                DungeonRunEncounter.run_id == run.id,
                DungeonRunEncounter.encounter_ordinal == run.current_encounter_ordinal,
            )
            .with_for_update()
        )
        if encounter is None or encounter.status == "completed":
            return await self._run_view(session, character, run, member, kind="stale")
        if encounter.status == "active" and encounter.activity_id is not None:
            canonical_activity = await session.get(GameActivity, encounter.activity_id)
            if canonical_activity is not None and canonical_activity.status == "active":
                return await self._run_view(
                    session,
                    character,
                    run,
                    member,
                    activity=canonical_activity,
                    encounter=encounter,
                )
        current = await self._active_activity(session, character.id)
        if current is not None:
            linked = await session.scalar(
                select(DungeonRunEncounter).where(DungeonRunEncounter.activity_id == current.id)
            )
            if linked is not None:
                if linked.status == "active":
                    return await self._run_view(
                        session, character, run, member, activity=current
                    )
            current.status = "completed"
            await session.flush()
        family = _family(run.dungeon_family_id)
        run_members = (
            await session.scalars(
                select(DungeonRunMember)
                .where(DungeonRunMember.run_id == run.id)
                .order_by(DungeonRunMember.position)
                .with_for_update()
            )
        ).all()
        member_characters = list(
            (
                await session.scalars(
                    select(Character)
                    .where(Character.id.in_(row.character_id for row in run_members))
                    .order_by(Character.id)
                    .with_for_update()
                )
            ).all()
        )
        character_by_id = {row.id: row for row in member_characters}
        active_members = [row for row in run_members if row.status == "active"]
        if not active_members:
            return await self._run_view(session, character, run, member, kind="failed")
        party_specs = []
        for run_member in run_members:
            member_character = character_by_id[run_member.character_id]
            config = equipment_configuration_from_data(run_member.combat_configuration)
            art_ids = tuple(
                str(entry["art_id"])
                for entry in run_member.combat_configuration.get("active_arts", ())
                if isinstance(entry, dict) and entry.get("art_id")
            )
            party_specs.append(
                PlayerCombatantSpec(
                    f"member_{run_member.position}",
                    str(member_character.id),
                    member_character.name,
                    member_character.character_class,
                    member_character.race,
                    member_character.level,
                    run_member.hp if run_member.status == "active" else D(0),
                    config,
                    art_ids,
                    active=run_member.status == "active",
                )
            )
        primary_member = active_members[0]
        primary_character = character_by_id[primary_member.character_id]
        equipment = equipment_configuration_from_data(primary_member.combat_configuration)
        active_arts = party_specs[primary_member.position - 1].active_art_ids
        group = tuple(party_specs) if run.initial_group_size > 1 else None
        if is_lair(run.dungeon_family_id):
            combat = create_lair_combat(
                uuid4(),
                family_id=run.dungeon_family_id,
                environment=family.name,
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                equipment=equipment,
                active_art_ids=active_arts,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id == CRYPT_FAMILY_ID:
            combat = create_crypt_combat(
                uuid4(),
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id == FOSSO_FAMILY_ID:
            combat = create_fosso_combat(
                uuid4(),
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                reference_level=run.reference_level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id == SANCTUARY_FAMILY_ID:
            combat = create_sanctuary_combat(
                uuid4(),
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                reference_level=run.reference_level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id == GALLERIES_FAMILY_ID:
            combat = create_galleries_combat(
                uuid4(),
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                reference_level=run.reference_level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id in {
            NARETH_GALLERIES_FAMILY_ID,
            NARETH_OBSERVATORY_FAMILY_ID,
        }:
            combat = create_nareth_dungeon_combat(
                uuid4(),
                family_id=run.dungeon_family_id,
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                reference_level=run.reference_level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id in {
            VARZEAS_INFIRMARY_FAMILY_ID,
            VARZEAS_CISTERN_FAMILY_ID,
        }:
            combat = create_varzeas_dungeon_combat(
                uuid4(),
                family_id=run.dungeon_family_id,
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                reference_level=family.reference_level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id == ALTOS_PEDREIRA_FAMILY_ID:
            combat = create_altos_pedreira_combat(
                uuid4(),
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id == ALTOS_BASTILHA_FAMILY_ID:
            combat = create_altos_bastilha_combat(
                uuid4(),
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id == CONFINS_ARQUIVO_FAMILY_ID:
            combat = create_confins_arquivo_combat(
                uuid4(),
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        elif run.dungeon_family_id == CONFINS_CONTRADICOES_FAMILY_ID:
            combat = create_confins_contradicoes_combat(
                uuid4(),
                name=primary_character.name,
                character_class=primary_character.character_class,
                race=primary_character.race,
                hp=primary_member.hp,
                level=primary_character.level,
                equipment=equipment,
                active_art_ids=active_arts,
                ordinal=run.current_encounter_ordinal,
                run_seed=run.seed,
                initial_group_size=run.initial_group_size,
                party=group,
            )
        else:
            raise ValueError(f"Unknown dungeon family: {run.dungeon_family_id}")
        await raise_for_gear(
            session,
            combat,
            "covil" if is_lair(run.dungeon_family_id) else "masmorra",
            [
                (UUID(spec.character_id), spec.equipment_configuration)
                for spec in party_specs
            ],
        )
        combat.configuration_snapshot = (combat.configuration_snapshot or {}) | {
            "members": [
                {
                    "fighter_key": f"member_{row.position}",
                    "character_id": str(row.character_id),
                    "configuration": row.combat_configuration,
                }
                for row in run_members
            ],
        }
        for run_member in run_members:
            old_shell = await session.get(GameActivity, run_member.foreground_activity_id)
            if old_shell is not None and old_shell.status == "active":
                old_shell.status = "completed"
        activity, _, record = await CombatRepository(session).create(
            primary_character, family.content_id, combat
        )
        primary_member.foreground_activity_id = activity.id
        for run_member in run_members:
            shell = await session.get(GameActivity, run_member.foreground_activity_id)
            if run_member.character_id == primary_character.id:
                continue
            if shell is None or shell.status != "active":
                shell = GameActivity(
                    id=uuid4(),
                    character_id=run_member.character_id,
                    content_id=f"{DUNGEON_ACTIVITY_PREFIX}{run.id.hex}",
                    status="active",
                    state_version=combat.version,
                    ruleset_version=family.ruleset_version,
                    last_valid_action_at=datetime.now(UTC),
                )
                session.add(shell)
                await session.flush()
                run_member.foreground_activity_id = shell.id
            else:
                shell.state_version = combat.version
        encounter.activity_id = activity.id
        encounter.status = "active"
        encounter.attempt_count += 1
        encounter.progress = {"event_cursor": 0}
        run.state_version += 1
        run.last_activity_at = datetime.now(UTC)
        for participant in run_members:
            participant_character = character_by_id[participant.character_id]
            await self._record_encounter_observations(
                session,
                participant_character,
                run.current_encounter_ordinal,
                family_id=run.dungeon_family_id,
            )
            await self._ensure_codex_for_encounter(
                session,
                participant_character.id,
                run.current_encounter_ordinal,
                family_id=run.dungeon_family_id,
            )
        return await self._run_view(
            session,
            character,
            run,
            member,
            activity=activity,
            combat=combat,
            record=record,
            encounter=encounter,
        )

    async def action(
        self,
        actor: int,
        run_id: UUID,
        activity_id: UUID,
        version: int,
        action_id: str,
        target_id: str | None = None,
        *,
        consumable_id: str | None = None,
        effect_id: str | None = None,
    ) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._lock_run_party(session, actor, run_id)
            if character is None:
                return None
            run, member = await self._active_run(session, character.id, run_id=run_id, lock=True)
            if run is None:
                return self._view(character, kind="stale")
            if self._expired(run):
                await self._expire(session, character, run, member)
                return await self._run_view(session, character, run, member, kind="expired")
            members = (
                await session.scalars(
                    select(DungeonRunMember)
                    .where(DungeonRunMember.run_id == run.id)
                    .order_by(DungeonRunMember.position)
                    .with_for_update()
                )
            ).all()
            characters = (
                await session.scalars(
                    select(Character)
                    .where(Character.id.in_([row.character_id for row in members]))
                    .order_by(Character.id)
                    .with_for_update()
                )
            ).all()
            character_by_id = {row.id: row for row in characters}
            character = character_by_id.get(character.id)
            if character is None or member is None or member.status != "active":
                return self._view(character, kind="stale") if character is not None else None
            activity = await session.get(GameActivity, member.foreground_activity_id)
            encounter = await session.scalar(
                select(DungeonRunEncounter)
                .where(
                    DungeonRunEncounter.run_id == run.id,
                    DungeonRunEncounter.encounter_ordinal == run.current_encounter_ordinal,
                )
                .with_for_update()
            )
            canonical_activity = (
                await session.get(GameActivity, encounter.activity_id)
                if encounter is not None and encounter.activity_id is not None
                else None
            )
            if (
                activity is None
                or activity.id != activity_id
                or activity.status != "active"
                or encounter is None
                or encounter.status != "active"
                or canonical_activity is None
                or canonical_activity.status != "active"
                or canonical_activity.state_version != version
                or activity.state_version != version
            ):
                return await self._run_view(session, character, run, member, activity=activity)
            pair = await CombatRepository(session).combat(canonical_activity)
            _combat_encounter, record = pair
            state = decode(
                record.snapshot,
                record.id,
                canonical_activity.ruleset_version,
                canonical_activity.state_version,
            )
            actor_key = f"member_{member.position}" if run.initial_group_size > 1 else "player"
            if active_player_key(state) != actor_key:
                return await self._run_view(
                    session,
                    character,
                    run,
                    member,
                    activity=activity,
                    combat=state,
                    record=record,
                    encounter=encounter,
                )
            stack = None
            if consumable_id is not None:
                stack = await session.scalar(
                    select(ConsumableStack)
                    .where(
                        ConsumableStack.character_id == character.id,
                        ConsumableStack.consumable_id == consumable_id,
                        ConsumableStack.belt_quantity > 0,
                    )
                    .with_for_update()
                )
                if stack is None:
                    return await self._run_view(
                        session,
                        character,
                        run,
                        member,
                        activity=activity,
                        combat=state,
                        record=record,
                        encounter=encounter,
                    )
                updated = use_combat_consumable(
                    state,
                    consumable_id,
                    target_id=target_id or actor_key,
                    effect_id=effect_id,
                    actor_key=actor_key,
                )
            else:
                updated = act(
                    state,
                    action_id,
                    target_id=target_id,
                    actor_key=actor_key,
                    effect_id=effect_id,
                )
            if updated.version == state.version:
                return await self._run_view(
                    session,
                    character,
                    run,
                    member,
                    activity=activity,
                    combat=state,
                    record=record,
                    encounter=encounter,
                )
            if stack is not None:
                stack.belt_quantity -= 1
                member.consumable_uses += 1
            record.snapshot = encode(updated)
            now = datetime.now(UTC)
            canonical_activity.state_version = updated.version
            canonical_activity.last_valid_action_at = now
            for run_member in members:
                shell = await session.get(GameActivity, run_member.foreground_activity_id)
                if shell is not None and shell.status == "active":
                    shell.state_version = updated.version
                    shell.last_valid_action_at = now
            run.last_activity_at = datetime.now(UTC)
            for run_member in members:
                fighter_key = (
                    f"member_{run_member.position}" if run.initial_group_size > 1 else "player"
                )
                fighter = updated.fighters.get(fighter_key)
                if fighter is None:
                    continue
                run_member.hp = fighter.hp
                member_character = character_by_id[run_member.character_id]
                member_character.hp = fighter.hp
                if fighter.hp <= 0 and run_member.status == "active":
                    run_member.status = "defeated"
                elif fighter.hp > 0 and run_member.status == "defeated":
                    run_member.status = "active"
            self._record_contribution(member, state, updated, actor_key, character.max_hp)
            await self._record_combat_events(session, character, run, encounter, state, updated)
            if updated.result == "victory":
                await self._encounter_victory(
                    session,
                    character,
                    run,
                    members,
                    character_by_id,
                    encounter,
                    canonical_activity,
                    updated,
                )
                return await self._chain_next_encounter(session, character, run, member)
            if updated.result == "defeat":
                await self._encounter_defeat(
                    session,
                    character,
                    run,
                    members,
                    character_by_id,
                    encounter,
                    canonical_activity,
                    updated,
                )
                return await self._run_view(session, character, run, member)
            return await self._run_view(
                session,
                character,
                run,
                member,
                activity=activity,
                combat=updated,
                record=record,
                encounter=encounter,
            )

    @staticmethod
    def _record_contribution(member, before, after, actor_key, max_hp) -> None:
        """Accumulate objective useful actions; rewards use relative party bands."""
        new_events = after.events[len(before.events) :]
        events = [event for event in new_events if event.actor == actor_key and not event.internal]
        if not events:
            return
        contribution = dict(member.contribution or {})
        points = D(contribution.get("points", 0))
        scale = max(D(1), D(max_hp))
        for event in events:
            points += D(1)
            points += D(max(0, event.effective_damage)) / scale
            points += max(D(0), D(event.healed)) / scale
            points += max(D(0), D(event.barrier_absorbed)) / scale
            points += D(max(0, event.defender_prevented_damage)) / scale
            if event.effect_id or event.actor_effect_id:
                points += D("0.25")
        contribution["points"] = str(points)
        contribution["actions"] = int(contribution.get("actions", 0)) + 1
        contribution["event_count"] = int(contribution.get("event_count", 0)) + len(events)
        member.contribution = contribution

    async def activate_brazier(
        self, actor: int, run_id: UUID, state_version: int
    ) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._lock_run_party(session, actor, run_id)
            if character is None:
                return None
            run, member = await self._active_run(session, character.id, run_id=run_id, lock=True)
            if run is None:
                return self._view(character, kind="stale")
            if self._expired(run):
                await self._expire(session, character, run, member)
                return await self._run_view(session, character, run, member, kind="expired")
            progress = dict(run.progress or {})
            if (
                run.state_version != state_version
                or not run.has_brazier
                or run.brazier_activated
                or not progress.get("awaiting_brazier")
                or run.current_encounter_ordinal != 4
                or not await self._is_run_leader(session, run, character.id)
            ):
                return await self._run_view(session, character, run, member)
            members = (
                await session.scalars(
                    select(DungeonRunMember)
                    .where(DungeonRunMember.run_id == run.id)
                    .order_by(DungeonRunMember.position)
                    .with_for_update()
                )
            ).all()
            characters = (
                await session.scalars(
                    select(Character)
                    .where(Character.id.in_([row.character_id for row in members]))
                    .order_by(Character.id)
                    .with_for_update()
                )
            ).all()
            character_by_id = {row.id: row for row in characters}
            for run_member in members:
                if run_member.status not in {"active", "defeated"}:
                    continue
                run_member.status = "active"
                run_member.hp = run_member.max_hp
                character_by_id[run_member.character_id].hp = run_member.max_hp
            run.brazier_activated = True
            run.active_checkpoint_encounter = 4
            run.state_version += 1
            run.last_activity_at = datetime.now(UTC)
            progress["awaiting_brazier"] = False
            progress["retry_available"] = False
            run.progress = progress
            return await self._chain_next_encounter(session, character, run, member)

    async def retry(self, actor: int, run_id: UUID, state_version: int) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            run, member = await self._active_run(session, character.id, run_id=run_id, lock=True)
            if run is None:
                return self._view(character, kind="stale")
            if self._expired(run):
                await self._expire(session, character, run, member)
                return await self._run_view(session, character, run, member, kind="expired")
            progress = dict(run.progress or {})
            if (
                run.state_version != state_version
                or not run.brazier_activated
                or not progress.get("retry_available")
                or not await self._is_run_leader(session, run, character.id)
            ):
                return await self._run_view(session, character, run, member)
            progress["retry_available"] = False
            run.progress = progress
            run.state_version += 1
            run.last_activity_at = datetime.now(UTC)
            return await self._chain_next_encounter(session, character, run, member)

    async def abandon(self, actor: int, run_id: UUID, state_version: int) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._lock_run_party(session, actor, run_id)
            if character is None:
                return None
            run, member = await self._active_run(session, character.id, run_id=run_id, lock=True)
            if run is None:
                return self._view(character, kind="stale")
            if self._expired(run):
                await self._expire(session, character, run, member)
                return await self._run_view(session, character, run, member, kind="expired")
            members = (
                await session.scalars(
                    select(DungeonRunMember)
                    .where(DungeonRunMember.run_id == run.id)
                    .order_by(DungeonRunMember.position)
                    .with_for_update()
                )
            ).all()
            characters = (
                await session.scalars(
                    select(Character)
                    .where(Character.id.in_([row.character_id for row in members]))
                    .order_by(Character.id)
                    .with_for_update()
                )
            ).all()
            character_by_id = {row.id: row for row in characters}
            character = character_by_id.get(character.id)
            if character is None:
                return None
            active_encounter = await session.scalar(
                select(DungeonRunEncounter).where(
                    DungeonRunEncounter.run_id == run.id,
                    DungeonRunEncounter.status == "active",
                )
            )
            if run.state_version != state_version:
                return await self._run_view(session, character, run, member)
            combat_after = None
            if active_encounter is not None:
                others_active = [
                    row
                    for row in members
                    if row.status == "active" and row.character_id != member.character_id
                ]
                canonical = (
                    await session.get(GameActivity, active_encounter.activity_id)
                    if active_encounter.activity_id is not None
                    else None
                )
                if not others_active or canonical is None or canonical.status != "active":
                    # Último ativo (Solo): a incursão falha e o encontro volta a pendente.
                    active_encounter.status = "pending"
                else:
                    # Grupo: quem sai deixa o combate como derrotado, sem dano nem gatilhos;
                    # os demais seguem lutando.
                    _combat_row, record = await CombatRepository(session).combat(canonical)
                    state = decode(
                        record.snapshot,
                        record.id,
                        canonical.ruleset_version,
                        canonical.state_version,
                    )
                    combat_after = withdraw_fighter(state, f"member_{member.position}")
                    record.snapshot = encode(combat_after)
                    canonical.state_version = combat_after.version
                    canonical.last_valid_action_at = datetime.now(UTC)
                    if member.foreground_activity_id == canonical.id:
                        # O combate pertencia a quem sai: passa para o próximo ativo.
                        heir = others_active[0]
                        heir_shell = await session.get(GameActivity, heir.foreground_activity_id)
                        if heir_shell is not None and heir_shell.status == "active":
                            heir_shell.status = "completed"
                            # A luta continua: só troca de dono, então o cinto não é reposto.
                            keep_belt(session, heir.character_id)
                        await session.flush()
                        canonical.character_id = heir.character_id
                        member.foreground_activity_id = None
                        await session.flush()
                        heir.foreground_activity_id = canonical.id
                        await session.flush()
                    for row in others_active:
                        row_shell = await session.get(GameActivity, row.foreground_activity_id)
                        if row_shell is not None and row_shell.status == "active":
                            row_shell.state_version = combat_after.version
                    for row in members:
                        fighter = combat_after.fighters.get(f"member_{row.position}")
                        if fighter is not None and row.character_id != member.character_id:
                            row.hp = fighter.hp
                            character_by_id[row.character_id].hp = fighter.hp
                            if fighter.hp <= 0 and row.status == "active":
                                row.status = "defeated"
            # Masmorras v1.0 §6: abandono individual; sem votação.
            now = datetime.now(UTC)
            member.status = "left"
            shell = (
                await session.get(GameActivity, member.foreground_activity_id)
                if member.foreground_activity_id is not None
                else None
            )
            if shell is not None and shell.status == "active":
                shell.status = "failed"
            await self._return_to_entry(session, member.character_id, run.dungeon_family_id)
            progress = dict(run.progress or {})
            progress.pop("abandon_votes", None)
            remaining = [row for row in members if row.status in {"active", "defeated"}]
            run.state_version += 1
            run.last_activity_at = now
            if not any(row.status == "active" for row in remaining):
                for run_member in remaining:
                    run_member.status = "left"
                    other_shell = await session.get(
                        GameActivity, run_member.foreground_activity_id
                    )
                    if other_shell is not None and other_shell.status == "active":
                        other_shell.status = "failed"
                    await self._return_to_entry(
                        session, run_member.character_id, run.dungeon_family_id
                    )
                run.status = "failed"
                run.failed_at = now
                progress["internal_xp"] = 0
                progress["abandoned"] = True
                run.progress = progress
                return await self._run_view(session, character, run, member, kind="failed")
            run.progress = progress
            if combat_after is not None:
                if combat_after.result == "defeat":
                    await self._encounter_defeat(
                        session,
                        character,
                        run,
                        [row for row in members if row.status != "left"],
                        character_by_id,
                        active_encounter,
                        canonical,
                        combat_after,
                    )
            else:
                for run_member in remaining:
                    other_shell = await session.get(
                        GameActivity, run_member.foreground_activity_id
                    )
                    if other_shell is not None and other_shell.status == "active":
                        other_shell.state_version = run.state_version
            return self._view(character, kind="left", family_id=run.dungeon_family_id)

    async def pass_brazier(
        self, actor: int, run_id: UUID, state_version: int
    ) -> DungeonView | None:
        """Masmorras v1.0 §6: Prosseguir segue sem acender o Braseiro e sem curar."""
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            run, member = await self._active_run(session, character.id, run_id=run_id, lock=True)
            if run is None:
                return self._view(character, kind="stale")
            if self._expired(run):
                await self._expire(session, character, run, member)
                return await self._run_view(session, character, run, member, kind="expired")
            progress = dict(run.progress or {})
            if (
                run.state_version != state_version
                or not progress.get("awaiting_brazier")
                or not await self._is_run_leader(session, run, character.id)
            ):
                return await self._run_view(session, character, run, member)
            progress["awaiting_brazier"] = False
            run.progress = progress
            run.state_version += 1
            run.last_activity_at = datetime.now(UTC)
            return await self._chain_next_encounter(session, character, run, member)

    async def _run_party(self, session, run):
        """Membros que seguem na run (ativos e derrotados), na ordem do Grupo."""
        return (
            await session.execute(
                select(DungeonRunMember, Character)
                .join(Character, Character.id == DungeonRunMember.character_id)
                .where(
                    DungeonRunMember.run_id == run.id,
                    DungeonRunMember.status.in_(("active", "defeated")),
                )
                .order_by(DungeonRunMember.position)
            )
        ).all()

    @staticmethod
    def _run_leader_id(members):
        """Líder = primeiro membro ativo na ordem do Grupo; passa adiante quando ele sai."""
        return next((row.character_id for row in members if row.status == "active"), None)

    async def _is_run_leader(self, session, run, character_id) -> bool:
        party = await self._run_party(session, run)
        return self._run_leader_id([row for row, _ in party]) == character_id

    async def _encounter_victory(
        self, session, character, run, members, character_by_id, encounter, activity, combat
    ) -> None:
        members = [row for row in members if row.status != "left"]
        ordinal = encounter.encounter_ordinal
        for participant in members:
            participant_character = character_by_id[participant.character_id]
            await self._record_combat_events(
                session, participant_character, run, encounter, combat, combat
            )
        specs = _encounter_specs(run, ordinal)
        for participant in members:
            participant_character = character_by_id[participant.character_id]
            if self._participation_factor(participant, members) <= 0:
                continue
            if participant.status == "active":
                # Consolida o nível só no fim da Masmorra: o HP Máximo não muda no meio dela.
                recover_fallen_xp(participant_character, SCOPE_DUNGEON, run.dungeon_family_id)
            for spec in specs:
                fighter = combat.fighters[spec.fighter_key]
                if spec.required_for_victory and fighter.hp <= 0:
                    await self.bestiary.record(
                        session,
                        participant_character.id,
                        spec.creature.creature_id,
                        victory=True,
                        elite=spec.creature.category == "elite",
                        observation_category=spec.creature.category,
                    )
                    if spec.creature.creature_id == "sem_nome":
                        await self._grant_boss_milestone(
                            session, participant_character, run, spec.creature.creature_id
                        )
                        await self._refresh_crypt_boss_mastery(session, participant_character.id)
                    elif spec.creature.creature_id == "custodio_primeiro_selo":
                        await self._grant_boss_milestone(
                            session,
                            participant_character,
                            run,
                            spec.creature.creature_id,
                            fixed_xp=boss_milestone_xp(10),
                        )
                    elif spec.creature.creature_id == "o_que_retorna":
                        await self._grant_boss_milestone(
                            session,
                            participant_character,
                            run,
                            spec.creature.creature_id,
                            fixed_xp=boss_milestone_xp(27),
                        )
                    elif spec.creature.creature_id == "guardiao_referencia":
                        await self._grant_boss_milestone(
                            session,
                            participant_character,
                            run,
                            spec.creature.creature_id,
                            fixed_xp=boss_milestone_xp(30),
                        )
                    elif spec.creature.creature_id == "o_persistente":
                        await self._grant_boss_milestone(
                            session,
                            participant_character,
                            run,
                            spec.creature.creature_id,
                            fixed_xp=_reference_percent_xp(37),
                        )
                    elif spec.creature.creature_id == "coracao_transferencia":
                        await self._grant_boss_milestone(
                            session,
                            participant_character,
                            run,
                            spec.creature.creature_id,
                            fixed_xp=_reference_percent_xp(40),
                        )
                    elif spec.creature.creature_id == "boss.altos.pedreira.peso_sem_fim":
                        await self._grant_boss_milestone(
                            session,
                            participant_character,
                            run,
                            spec.creature.creature_id,
                            fixed_xp=boss_milestone_xp(47),
                        )
                    elif spec.creature.creature_id == ALTOS_BASTILHA_GUARDIAN:
                        await self._grant_boss_milestone(
                            session,
                            participant_character,
                            run,
                            spec.creature.creature_id,
                            fixed_xp=boss_milestone_xp(50),
                        )
                    if spec.creature.category == "boss":
                        await self.bestiary.refresh_boss_mastery(
                            session, participant_character.id, spec.creature.creature_id
                        )
            if run.dungeon_family_id == CONFINS_ARQUIVO_FAMILY_ID:
                await self._record_confins_arquivo_codex(
                    session, participant_character.id, ordinal
                )
            elif run.dungeon_family_id == CONFINS_CONTRADICOES_FAMILY_ID:
                await self._record_confins_contradicoes_codex(
                    session, participant_character.id, ordinal
                )

        encounter.status = "completed"
        encounter.reward_settled = True
        encounter.completed_at = datetime.now(UTC)
        activity.status = "completed"
        progress = dict(run.progress or {})
        encounter_rewards = _enemy_rewards_for(run, ordinal)
        earned = sum(
            enemy_xp(level, category, powerlevel_factor=D("0.25"))
            for _, level, category in encounter_rewards
        )
        progress["internal_xp"] = int(progress.get("internal_xp", 0)) + earned
        progress["internal_rewards"] = list(progress.get("internal_rewards", ())) + [
            [level, category] for _, level, category in encounter_rewards
        ]
        progress["retry_available"] = False
        run.progress = progress
        if ordinal == _encounter_count(run.dungeon_family_id):
            if is_lair(run.dungeon_family_id):
                await self._settle_lair(session, run, members, character_by_id)
            else:
                await self._settle_run(session, character, run, members, character_by_id)
            for participant in members:
                shell = await session.get(GameActivity, participant.foreground_activity_id)
                if shell is not None and shell.status == "active":
                    shell.status = "completed"
                await self._return_to_entry(
                    session, participant.character_id, run.dungeon_family_id
                )
            return
        run.current_encounter_ordinal = ordinal + 1
        run.state_version += 1
        run.last_activity_at = datetime.now(UTC)
        if ordinal == 3 and run.has_brazier:
            progress["awaiting_brazier"] = True
            run.progress = progress
        await self._create_lobby_activity(session, character, run)
        await refill_belts(session, [row.character_id for row in members])

    async def _encounter_defeat(
        self, session, character, run, members, character_by_id, encounter, activity, combat
    ) -> None:
        members = [row for row in members if row.status != "left"]
        for participant in members:
            participant_character = character_by_id[participant.character_id]
            await self._record_combat_events(
                session, participant_character, run, encounter, combat, combat
            )
        encounter.status = "pending"
        activity.status = "failed"
        progress = dict(run.progress or {})
        progress["retry_available"] = False
        if not run.brazier_activated:
            run.status = "failed"
            run.failed_at = datetime.now(UTC)
            progress["internal_xp"] = 0
            progress["internal_rewards"] = []
            run.progress = progress
            run.state_version += 1
            for participant in members:
                fallen = character_by_id[participant.character_id]
                apply_pve_death(fallen, SCOPE_DUNGEON, run.dungeon_family_id, f"dungeon:{run.id}")
                await consolidate_character_level(session, fallen)
                shell = await session.get(GameActivity, participant.foreground_activity_id)
                if shell is not None and shell.status == "active":
                    shell.status = "failed"
                participant.status = "left"
                await self._return_to_entry(
                    session, participant.character_id, run.dungeon_family_id
                )
            return
        for participant in members:
            participant_character = character_by_id[participant.character_id]
            participant.hp = participant.max_hp
            participant.status = "active"
            participant_character.hp = participant.max_hp
        progress["retry_available"] = True
        progress["brazier_defeats"] = int(progress.get("brazier_defeats", 0)) + 1
        run.progress = progress
        run.state_version += 1
        run.last_activity_at = datetime.now(UTC)
        await self._create_lobby_activity(session, character, run)
        await refill_belts(session, [row.character_id for row in members])

    @staticmethod
    def _participation_factor(member, members) -> Decimal:
        """Classify useful participation relative to the expedition average.

        At least 75% of the party-average score is normal (100%); 35–75% is
        low (70%); 10–35% is very low (25%); below 10%, including AFK, is 0%.
        The persisted score includes valid actions plus objective combat impact.
        """
        scores = [D((row.contribution or {}).get("points", 0)) for row in members]
        total = sum(scores, D(0))
        if total <= 0:
            return D(0)
        expected = total / max(1, len(members))
        ratio = D((member.contribution or {}).get("points", 0)) / expected
        if ratio >= D("0.75"):
            return D(1)
        if ratio >= D("0.35"):
            return D("0.70")
        if ratio >= D("0.10"):
            return D("0.25")
        return D(0)

    async def _settle_lair(self, session, run, members, character_by_id) -> None:
        """Fecha o covil: avança a história e paga o prêmio único da primeira vitória.

        O chefe não dá XP genérica nem Coroas; a missão paga na entrega. Todos os que ainda
        estão na luta contam, mesmo caídos ou com pouca participação: chamar um aliado mais
        forte é um caminho previsto (decisão do Pedro, 2026-12-24).
        """
        family = _family(run.dungeon_family_id)
        progress = dict(run.progress or {})
        reward_lines, advanced = {}, {}
        for member in members:
            character = character_by_id[member.character_id]
            member.status = "left"
            advanced[str(character.id)] = await advance_after_lair(
                session, character.id, LAIR_ACT[family.family_id]
            )
            await self._ensure_codex_entry(session, character.id, family.codex_entry)
            if family.family_id == REGENCIA_LAIR_ID:
                # A Missão P36 da fonte virou este covil: vencer aqui vale como ela concluída.
                await self._add_bestiary_evidence(
                    session, character.id, REGENT_ID, "p36_completed", "completion", 0
                )
                await self.bestiary.refresh_boss_mastery(session, character.id, REGENT_ID)
            source = f"{family.reward_prefix}{family.family_id}"
            if await session.scalar(
                select(RewardEvent.id).where(
                    RewardEvent.character_id == character.id, RewardEvent.source_id == source
                )
            ):
                await self._reconcile_lair_feats(session, character, LAIR_ACT[family.family_id])
                continue
            event = RewardEvent(character_id=character.id, source_id=source)
            session.add(event)
            await session.flush()
            act = LAIR_ACT[family.family_id]
            boss_id, recipe = _LAIR_PRIZES[act]
            if act == 1:
                await self._grant_boss_milestone(
                    session,
                    character,
                    run,
                    boss_id,
                    fixed_xp=boss_milestone_xp(family.reference_level),
                )
            else:
                # Mesma chave do Bestiário: o marco do chefe é pago uma vez só.
                await self.bestiary._grant_regional_victory_xp(
                    session,
                    character.id,
                    boss_id,
                    reference_level=family.reference_level,
                    configured_xp=boss_milestone_xp(family.reference_level),
                )
            session.add(
                RewardComponent(
                    reward_event_id=event.id,
                    kind="material",
                    item_id=family.core_id,
                    quantity=1,
                    payload={"material_id": family.core_id, "bound": True},
                )
            )
            await self.road.deliver_material(
                session, character, family.core_id, 1, f"{source}:core", bound=True
            )
            lines = [f"📦 {family.core_name} · 1"]
            if not await self._has_unlock(session, character.id, family.recipe_unlock):
                await grant_recipe_item(
                    session, character.id, family.recipe_unlock, f"{source}:recipe"
                )
                session.add(
                    RewardComponent(
                        reward_event_id=event.id,
                        kind="unlock",
                        item_id=family.recipe_unlock,
                        quantity=1,
                        payload={"revealed": True},
                    )
                )
                lines.append(f"📜 Receita · {recipe} · Revelada")
            reward_lines[str(character.id)] = lines
            await consolidate_character_level(session, character)
            await self._reconcile_lair_feats(session, character, act)
        progress.update(
            completed=True,
            reward_lines_by_character=reward_lines,
            first_clear_by_character=advanced,
        )
        run.progress = progress
        run.status = "completed"
        run.completed_at = run.last_activity_at = datetime.now(UTC)
        run.state_version += 1

    @staticmethod
    async def _reconcile_lair_feats(session, character, act: int) -> None:
        """Feitos da Região do ato: ``<região>_feats.reconcile_<região>_feats``."""
        region = story.ACTS[act].region
        # Os Altos ainda não têm módulo de Feitos regionais.
        if find_spec(f"asterion.application.{region}_feats"):
            feats = import_module(f"asterion.application.{region}_feats")
            await getattr(feats, f"reconcile_{region}_feats")(session, character)

    async def _settle_run(self, session, character, run, members, character_by_id) -> None:
        family = _family(run.dungeon_family_id)
        root_source = family.reward_prefix + run.id.hex
        progress = dict(run.progress or {})
        reward_lines_by_character = dict(progress.get("reward_lines_by_character", {}))
        first_clear_by_character = dict(progress.get("first_clear_by_character", {}))
        participation_by_character = dict(progress.get("participation_by_character", {}))
        vigor_short_by_character = {str(row.character_id): row.vigor_short for row in members}
        raw_internal_rewards = tuple(progress.get("internal_rewards", ()))
        # PowerlevelFactor individual (GDD 3795): gap para o maior nível do Grupo.
        top_level = max(character_by_id[row.character_id].level for row in members)
        honor_ids: list[UUID] = []
        for member in members:
            character = character_by_id[member.character_id]
            participation = self._participation_factor(member, members)
            participation_by_character[str(character.id)] = str(participation)
            source = (
                root_source
                if run.initial_group_size == 1
                else f"dungeon:{run.id.hex}:{character.id.hex}"
            )
            event = await session.scalar(
                select(RewardEvent)
                .where(
                    RewardEvent.character_id == character.id,
                    RewardEvent.source_id == source,
                )
                .with_for_update()
            )
            # Regra geral de Vigor (2026-11-30): entrada com Vigor insuficiente paga
            # XP, Coroas e chance de drops x0,5.
            penalized = member.vigor_short
            member.status = "left"
            if participation <= 0:
                continue
            if event is not None:
                continue
            # O Despertar dos Flagelos §4.2: Masmorra concluída +6, uma vez por run e membro.
            await record_contribution(
                session,
                character,
                "dungeon",
                f"dungeon:{run.id.hex}",
                region=family.region_display,
            )
            # Trilha da Crônica: 25 points per valid run, once per run (§49.16).
            await record_repeatable(
                session,
                character.server_id,
                character,
                "rep_cr01_masmorra",
                run.id.hex,
                now=datetime.now(UTC),
                started_at=run.created_at,
            )
            # The same run also completes one Masmorra objective of the Crônica (§0.3.4).
            await record_dungeon_run(
                session,
                character,
                family.family_id,
                self.road.latest_explorable_local,
                now=datetime.now(UTC),
                started_at=run.created_at,
            )
            first_clear_id = family.first_clear_prefix + FIRST_CLEAR_SUFFIX
            first_clear = not await self._has_unlock(session, character.id, first_clear_id)
            completion_xp = family.first_clear_xp if first_clear else family.completion_xp
            legacy_factor = legacy_xp_factor(character.legacy_level)
            if completion_xp is None:
                completion_xp = dungeon_completion_xp(
                    run.reference_level,
                    first_clear=first_clear,
                    legacy_factor=legacy_factor,
                )
            elif legacy_factor != Decimal(1):
                # Baseline 2.0 (§1): um ceil só (corte na 9ª casa), sem arredondar de 10 em 10.
                completion_xp = ceil_int(Decimal(completion_xp) * legacy_factor)
            internal_xp = sum(
                enemy_xp(
                    int(row[0]),
                    str(row[1]),
                    player_level=character.level,
                    # 25% da XP de Caçada (GDD 3846) x PowerlevelFactor individual.
                    powerlevel_factor=D("0.25") * powerlevel_factor(top_level - character.level),
                    participation_factor=participation,
                    legacy_factor=legacy_factor,
                )
                for row in raw_internal_rewards
            )
            base_crowns = (
                family.crowns
                if family.crowns is not None
                else dungeon_crowns(run.reference_level)
            )
            honor_points = await member_honor(session, character.id) or 0
            base_xp = internal_xp + completion_xp
            xp_penalized = penalized and not first_clear
            total_xp = vigor_xp(
                with_bonus(base_xp, dungeon_xp_percent(honor_points)), xp_penalized
            )
            guild_xp = total_xp - vigor_xp(base_xp, xp_penalized)
            percent = dungeon_crown_percent(honor_points)
            crown_reward = vigor_scaled(with_bonus(base_crowns, percent), penalized)
            guild_crowns = crown_reward - vigor_scaled(base_crowns, penalized)
            character.xp += total_xp
            character.crowns += crown_reward
            event = RewardEvent(character_id=character.id, source_id=source)
            session.add(event)
            await session.flush()
            components = [
                RewardComponent(
                    reward_event_id=event.id,
                    kind="xp",
                    item_id=None,
                    quantity=total_xp,
                    payload={
                        "internal": internal_xp,
                        "completion": completion_xp,
                        "first_clear": first_clear,
                        "participation_factor": str(participation),
                    },
                ),
                RewardComponent(
                    reward_event_id=event.id,
                    kind="crowns",
                    item_id=None,
                    quantity=crown_reward,
                    payload={},
                ),
            ]
            member_seed = f"{run.seed}:member:{character.id.hex}"
            material_counts: dict[str, int] = {}
            for ordinal in range(DUNGEON_RULES.basic_materials):
                material_id = (
                    weighted_material_for_ordinal(
                        member_seed, ordinal, family.basic_material_weights
                    )
                    if family.basic_material_weights
                    else material_for_ordinal(
                        member_seed,
                        ordinal,
                        family.basic_material_pool or BASIC_MATERIALS,
                    )
                )
                material_counts[material_id] = material_counts.get(material_id, 0) + 1
            catalyst_id = family.catalyst_material or catalyst_material_id(run.reference_level)
            fragment_id = family.fragment_material or fragment_material_id(run.reference_level)
            material_counts[catalyst_id] = DUNGEON_RULES.catalysts
            material_counts[family.core_id] = DUNGEON_RULES.cores
            material_counts[fragment_id] = DUNGEON_RULES.fragments
            delivered_materials: dict[str, int] = {}
            for material_id, full_quantity in sorted(material_counts.items()):
                quantity = vigor_units(full_quantity, f"{member_seed}:{material_id}", penalized)
                if quantity <= 0:
                    continue
                delivered_materials[material_id] = quantity
                material_source = f"{source}:material:{material_id}"
                if len(material_source) > 96:
                    material_digest = hashlib.sha256(material_id.encode("utf-8")).hexdigest()[:16]
                    material_source = f"{source}:m:{material_digest}"
                components.append(
                    RewardComponent(
                        reward_event_id=event.id,
                        kind="material",
                        item_id=material_id,
                        quantity=quantity,
                        payload={"material_id": material_id, "bound": False},
                    )
                )
                await self.road.deliver_material(
                    session,
                    character,
                    material_id,
                    quantity,
                    material_source,
                    bound=False,
                )
            # D-PEND-10: a masmorra garante 1 item por membro; o Vigor insuficiente
            # NÃO cancela este item (só os drops normais, runas e receitas).
            pity = await session.scalar(
                select(DungeonPityState)
                .where(DungeonPityState.character_id == character.id)
                .with_for_update()
            )
            if pity is None:
                pity = DungeonPityState(
                    character_id=character.id, legendary_plus_points=0, mythic_points=0
                )
                session.add(pity)
                await session.flush()
            rarity, legendary_points, mythic_points = rarity_with_pity(
                member_seed,
                pity.legendary_plus_points,
                pity.mythic_points,
            )
            pity.legendary_plus_points = legendary_points
            pity.mythic_points = mythic_points
            equipment_payload = materialize_equipment(
                f"{source}:equipment",
                rarity,
                run.reference_level,
                bound=False,
                region_key=REGION_KEY_BY_DISPLAY[_family(run.dungeon_family_id).region_display],
            )
            components.append(
                RewardComponent(
                    reward_event_id=event.id,
                    kind="equipment",
                    item_id=None,
                    quantity=1,
                    payload=equipment_payload,
                )
            )
            await self._deliver_equipment(
                session, character.id, f"{source}:equipment", equipment_payload
            )
            rune_payload = self._roll_rune(run, seed=member_seed)
            if not vigor_keep_drop(member_seed, "rune", penalized):
                rune_payload = None
            if rune_payload is not None:
                components.append(
                    RewardComponent(
                        reward_event_id=event.id,
                        kind="rune",
                        item_id=rune_payload["family"],
                        quantity=1,
                        payload=rune_payload,
                    )
                )
                await self._deliver_rune(session, character.id, f"{source}:rune", rune_payload)
            # Receita Lendária de uma peça da Região (itens v0.2.0 §4). A repetida se vende.
            recipe_unlock = legendary_recipe_drop(
                member_seed, REGION_KEY_BY_DISPLAY[family.region_display]
            )
            recipe_revealed = (
                stable_draw(member_seed, "recipe.discovery", 10_000)
                < DUNGEON_RULES.recipe_chance * 100
                and vigor_keep_drop(member_seed, "recipe", penalized)
            )
            if recipe_revealed:
                # v1.4: a Receita especial vem como item na bolsa; usar o item a aprende.
                await grant_recipe_item(
                    session, character.id, recipe_unlock, f"{source}:recipe"
                )
                components.append(
                    RewardComponent(
                        reward_event_id=event.id,
                        kind="unlock",
                        item_id=recipe_unlock,
                        quantity=1,
                        payload={"revealed": True},
                    )
                )
            # Set da Masmorra: peça, ou a Receita dela, ou nada.
            set_key = DUNGEON_SET_OF_FAMILY[run.dungeon_family_id]
            set_roll = stable_draw(member_seed, "set.drop", 100)
            if set_roll < SET_PIECE_CHANCE + SET_RECIPE_CHANCE and vigor_keep_drop(
                member_seed, "set.drop", penalized
            ):
                pick = stable_draw(member_seed, "set.pick", 10_000)
                options = (
                    []
                    if set_roll < SET_PIECE_CHANCE
                    else DUNGEON_SET_RECIPES[set_key]
                )
                # A Receita pode repetir uma já sabida (autor, 2026-12-31).
                if not options:
                    templates = CONTENT_TEMPLATES[set_key]
                    template = templates[pick % len(templates)]
                    piece_key = f"{source}:set"
                    piece_rarity = roll_weighted(
                        member_seed, "set.rarity", DUNGEON_RULES.equipment_bands
                    )
                    if piece_rarity == "Mítico" and getattr(template, "slot", "") == "Torso":
                        piece_rarity = "Lendário"
                    set_payload = materialize_regional_equipment(
                        piece_key, piece_rarity, run.reference_level,
                        template.template_id, bound=False,
                    )
                    components.append(
                        RewardComponent(
                            reward_event_id=event.id,
                            kind="equipment",
                            item_id=None,
                            quantity=1,
                            payload=set_payload,
                        )
                    )
                    await self._deliver_equipment(session, character.id, piece_key, set_payload)
                else:
                    unlock = options[pick % len(options)]
                    await grant_recipe_item(session, character.id, unlock, f"{source}:set.recipe")
                    components.append(
                        RewardComponent(
                            reward_event_id=event.id,
                            kind="unlock",
                            item_id=unlock,
                            quantity=1,
                            payload={"revealed": True},
                        )
                    )
            if vigor_keep_drop(member_seed, "recipe.tier", penalized):
                found = await drop_recipe(
                    session,
                    character.id,
                    "dungeon",
                    REGION_KEY_BY_DISPLAY[family.region_display],
                    stable_draw(member_seed, "recipe.tier", 10_000),
                    stable_draw(member_seed, "recipe.pick", 10_000),
                    f"{source}:recipe.tier",
                )
                if found:
                    components.append(
                        RewardComponent(
                            reward_event_id=event.id,
                            kind="unlock",
                            item_id=found,
                            quantity=1,
                            payload={"revealed": True},
                        )
                    )
            if first_clear:
                await self._ensure_unlock(session, character.id, first_clear_id)
                first_clear_by_character[str(character.id)] = True
                if run.dungeon_family_id == ALTOS_PEDREIRA_FAMILY_ID:
                    await self._ensure_achievement(
                        session,
                        character.id,
                        "achievement.altos.pedreira_primeira",
                    )
                if run.dungeon_family_id == ALTOS_BASTILHA_FAMILY_ID:
                    await self._ensure_achievement(
                        session,
                        character.id,
                        "achievement.altos.bastilha_primeira",
                    )
                if run.dungeon_family_id == CONFINS_ARQUIVO_FAMILY_ID:
                    await self._ensure_achievement(
                        session,
                        character.id,
                        "achievement.confins.arquivo_estavel",
                    )
                if run.dungeon_family_id == CONFINS_CONTRADICOES_FAMILY_ID:
                    await self._ensure_achievement(
                        session,
                        character.id,
                        "achievement.confins.contradicoes_estavel",
                    )
                if run.dungeon_family_id == CRYPT_FAMILY_ID:
                    await self._refresh_crypt_boss_mastery(session, character.id)
                elif run.dungeon_family_id == GALLERIES_FAMILY_ID:
                    await self._refresh_galleries_boss_mastery(session, character.id)
                elif run.dungeon_family_id == SANCTUARY_FAMILY_ID:
                    await self._refresh_sanctuary_boss_mastery(session, character.id)
            else:
                first_clear_by_character[str(character.id)] = False
            if run.dungeon_family_id == CRYPT_FAMILY_ID:
                await self._record_crypt_codex_completion(session, character.id)
            elif run.dungeon_family_id == GALLERIES_FAMILY_ID:
                await self._record_galleries_codex_completion(session, character.id)
            elif run.dungeon_family_id == FOSSO_FAMILY_ID:
                await self._record_fosso_codex_completion(session, character.id)
            elif run.dungeon_family_id == SANCTUARY_FAMILY_ID:
                await self._record_sanctuary_codex_completion(session, character.id)
            elif run.dungeon_family_id in {
                NARETH_GALLERIES_FAMILY_ID,
                NARETH_OBSERVATORY_FAMILY_ID,
            }:
                await self._record_nareth_codex_completion(
                    session, character.id, run.dungeon_family_id
                )
            elif run.dungeon_family_id in {
                VARZEAS_INFIRMARY_FAMILY_ID,
                VARZEAS_CISTERN_FAMILY_ID,
            }:
                await self._record_varzeas_codex_completion(
                    session, character.id, run.dungeon_family_id
                )
            elif run.dungeon_family_id == ALTOS_PEDREIRA_FAMILY_ID:
                await self._ensure_codex_entry(
                    session, character.id, ALTOS_PEDREIRA_CODEX_ENTRY
                )
            elif run.dungeon_family_id == ALTOS_BASTILHA_FAMILY_ID:
                await self._ensure_codex_entry(
                    session, character.id, ALTOS_BASTILHA_CODEX_ENTRY
                )
            elif run.dungeon_family_id == CONFINS_ARQUIVO_FAMILY_ID:
                if first_clear:
                    await self._add_bestiary_evidence(
                        session,
                        character.id,
                        CONFINS_ARQUIVO_BOSS,
                        "stable_first_clear",
                        "completion",
                        0,
                    )
                    await self.bestiary.refresh_boss_mastery(
                        session, character.id, CONFINS_ARQUIVO_BOSS
                    )
            elif run.dungeon_family_id == CONFINS_CONTRADICOES_FAMILY_ID:
                if first_clear:
                    await self._add_bestiary_evidence(
                        session,
                        character.id,
                        CONFINS_CONTRADICOES_BOSS,
                        "stable_first_clear",
                        "completion",
                        0,
                    )
                    await self.bestiary.refresh_boss_mastery(
                        session, character.id, CONFINS_CONTRADICOES_BOSS
                    )
            session.add_all(components)
            # Chefe: 20% de mistura Rara ou Épica da Região (itens v0.2.0 §7).
            mixture_id = boss_mixture_drop(
                consumable_definition(
                    HEALING_POTION_BY_REGION[
                        REGION_NAMES[REGION_KEY_BY_DISPLAY[family.region_display]]
                    ]
                ).grade,
                stable_draw(member_seed, "flask.chance", 100),
                stable_draw(member_seed, "flask.pick", 1000),
            )
            if mixture_id and not vigor_keep_drop(member_seed, "flask", penalized):
                mixture_id = None
            if mixture_id:
                payload = {"consumable_id": mixture_id}
                if await self.road._deliver_consumable_to_inventory(
                    session, character, mixture_id, 1
                ):
                    await self.road._pending(
                        session, character.id, f"{source}:flask", "consumable", payload
                    )
                session.add(
                    RewardComponent(
                        reward_event_id=event.id,
                        kind="consumable",
                        item_id=mixture_id,
                        quantity=1,
                        payload=payload,
                    )
                )
            vigor_lines = []
            for kind, item_id in await drop_vigor_items(
                session,
                character,
                "dungeon",
                REGION_ORDER.index(REGION_KEY_BY_DISPLAY[family.region_display]) + 1,
                member_seed,
                penalized,
                f"{source}:vigor",
            ):
                is_item = kind == "consumable"
                session.add(
                    RewardComponent(
                        reward_event_id=event.id,
                        kind=kind,
                        item_id=item_id,
                        quantity=1,
                        payload={"consumable_id": item_id} if is_item else {"revealed": True},
                    )
                )
                name = vigor_drop_name(item_id)
                vigor_lines.append(f"{consumable_emoji(name)} 1 {name}")
            reward_lines_by_character[str(character.id)] = self._reward_lines(
                total_xp,
                crown_reward,
                delivered_materials,
                equipment_payload,
                rune_payload,
                RECIPE_BY_ID[recipe_unlock].name if recipe_revealed else None,
                family=family,
                mixture=consumable_definition(mixture_id).name if mixture_id else None,
                guild_crowns=guild_crowns,
                guild_xp=guild_xp,
                vigor_lines=vigor_lines,
            )
            if dungeon_counts(run.reference_level, character.level):
                honor_ids.append(character.id)
            await consolidate_character_level(session, character)
            from asterion.application.nareth_feats import reconcile_nareth_feats
            from asterion.application.tdo_feats import reconcile_tdo_feats
            from asterion.application.vde_feats import reconcile_vde_feats

            await reconcile_tdo_feats(session, character)
            await reconcile_vde_feats(session, character)
            await reconcile_nareth_feats(session, character)
            from asterion.application.varzeas_feats import reconcile_varzeas_feats

            await reconcile_varzeas_feats(session, character)
        honor = await grant_to_members(
            session,
            honor_ids,
            HonorSource.DUNGEON,
            run.id.hex,
            DUNGEON_HONOR,
            datetime.now(UTC),
        )
        for character_id, grant in honor.items():
            reward_lines_by_character[str(character_id)] = [
                *reward_lines_by_character[str(character_id)],
                f"🎖️ Honra da Guilda · +{grant.amount} "
                f"({grant.member_week}/{MEMBER_WEEKLY_CAP})",
            ]
        progress.update(
            internal_xp=0,
            internal_rewards=[],
            completed=True,
            reward_lines_by_character=reward_lines_by_character,
            first_clear_by_character=first_clear_by_character,
            participation_by_character=participation_by_character,
            reward_lines=reward_lines_by_character.get(str(character.id), ()),
            first_clear=first_clear_by_character.get(str(character.id), False),
            vigor_short_by_character=vigor_short_by_character,
        )
        run.progress = progress
        run.status = "completed"
        run.completed_at = datetime.now(UTC)
        run.last_activity_at = datetime.now(UTC)
        run.state_version += 1

    def _roll_rune(self, run, *, seed: str | None = None) -> dict | None:
        seed = seed or run.seed
        grade = min(6, max(1, (run.reference_level - 1) // 10 + 1))
        return component_drop("masmorra", grade, seed)

    def _reward_lines(
        self,
        xp,
        crowns,
        materials,
        equipment,
        rune,
        recipe,
        *,
        family=None,
        mixture=None,
        guild_crowns=0,
        guild_xp=0,
        vigor_lines=(),
    ) -> tuple[str, ...]:
        family = family or DUNGEON_FAMILIES[CRYPT_FAMILY_ID]
        lines = [f"✨ XP · {xp:,}".replace(",", "."), f"🪙 Coroas · {crowns:,}".replace(",", ".")]
        if guild_xp:
            lines[0] += f" (+{guild_xp} da Guilda)"
        if guild_crowns:
            lines[1] += f" (+{guild_crowns} da Guilda)"
        labels = {
            "material.tdo.ferro_de_fuligem": "Ferro de Fuligem",
            "material.tdo.couro_escoriado": "Couro Escoriado",
            "material.tdo.erva_cinzenta": "Erva Cinzenta",
            "material.tdo.residuo_ocaso": "Resíduo do Ocaso",
            "material.tdo.catalisador_elite_i": "Catalisador de Elite I",
            family.core_id: family.core_name,
            "material.tdo.fragmento_aprimoramento_i": "Pó de Têmpera I",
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
            "material.varzeas.ferro_de_salmoura": "Ferro de Salmoura",
            "material.varzeas.couro_de_varzea": "Couro de Várzea",
            "material.varzeas.junco_ferruginoso": "Junco Ferruginoso",
            "material.varzeas.soro_antigo": "Soro Antigo",
            "material.varzeas.catalisador_elite_iv": "Catalisador de Elite IV",
            "material.varzeas.fragmento_aprimoramento_iv": "Pó de Têmpera IV",
            "material.altos.ferro_contrapeso": "Ferro de Contrapeso",
            "material.altos.cinza_basalto": "Cinza de Basalto",
            "material.altos.couro_escarpa": "Couro de Escarpa",
            "material.altos.liquen_pedreira": "Líquen de Pedreira",
            "material.confins.ferro_baliza": "Ferro de Baliza",
            "material.confins.couro_marcha": "Couro de Marcha",
            "material.confins.musgo_limiar": "Musgo de Limiar",
            "material.confins.po_referencia": "Pó de Referência",
            "material.tdo.catalisador_elite_v": "Catalisador de Elite V",
            "material.tdo.catalisador_elite_vi": "Catalisador de Elite VI",
            "material.tdo.fragmento_aprimoramento_v": "Pó de Têmpera V",
            "material.tdo.fragmento_aprimoramento_vi": "Pó de Têmpera VI",
        }
        for material_id, quantity in sorted(materials.items()):
            lines.append(f"📦 {labels.get(material_id, material_id)} · {quantity}")
        if equipment:
            lines.append(f"🛡️ {equipment['item_name']} · {equipment['rarity']}")
        if rune:
            lines.append(f"🔷 Runa · {rune['family']} · {rune['rarity']} · Grau {rune['grade']}")
        if recipe:
            lines.append(f"📜 Receita · {recipe} · Revelada")
        if mixture:
            lines.append(f"{consumable_emoji(mixture)} {mixture} · 1")
        lines.extend(vigor_lines)
        return tuple(lines)

    async def _deliver_equipment(self, session, character_id, source_key, payload):
        item_id, item_data = equipment_instance_payload(payload)
        if await self.road._inventory_slots(session, character_id) < 60:
            session.add(
                EquipmentItem(
                    id=item_id,
                    character_id=character_id,
                    source_key=source_key,
                    item_name=item_data["item_name"],
                    rarity=item_data["rarity"],
                    slot=item_data["slot"],
                    item_level=item_data["item_level"],
                    bound=False,
                    payload=item_data,
                )
            )
        else:
            await self.road._pending(session, character_id, source_key, "equipment", item_data)

    async def _deliver_rune(self, session, character_id, source_key, payload):
        stack = await session.scalar(
            select(RuneStack)
            .where(
                RuneStack.character_id == character_id,
                RuneStack.family == payload["family"],
                RuneStack.rarity == payload["rarity"],
                RuneStack.grade == payload["grade"],
                RuneStack.bound.is_(False),
            )
            .with_for_update()
        )
        if stack is not None:
            stack.quantity += 1
        elif await self.road._inventory_slots(session, character_id) < 60:
            session.add(
                RuneStack(
                    character_id=character_id,
                    family=payload["family"],
                    rarity=payload["rarity"],
                    grade=payload["grade"],
                    potency=payload["potency"],
                    quantity=1,
                    bound=False,
                )
            )
        else:
            await self.road._pending(session, character_id, source_key, "rune", payload)

    async def _grant_boss_milestone(
        self, session, character, run, creature_id, *, fixed_xp: int = boss_milestone_xp(7)
    ):
        source = f"bestiary.first_victory:{creature_id}"
        event = await session.scalar(
            select(RewardEvent)
            .where(RewardEvent.character_id == character.id, RewardEvent.source_id == source)
            .with_for_update()
        )
        if event is not None:
            return
        event = RewardEvent(character_id=character.id, source_id=source)
        session.add(event)
        await session.flush()
        character.xp += fixed_xp
        session.add(
            RewardComponent(
                reward_event_id=event.id,
                kind="xp",
                item_id=None,
                quantity=fixed_xp,
                payload={"bestiary_milestone": True},
            )
        )

    async def _refresh_crypt_boss_mastery(self, session, character_id):
        if not await self._has_unlock(session, character_id, CRYPT_FIRST_CLEAR_PREFIX + "stable"):
            return
        entry = await session.scalar(
            select(BestiaryEntry)
            .where(
                BestiaryEntry.character_id == character_id, BestiaryEntry.creature_id == "sem_nome"
            )
            .with_for_update()
        )
        if entry is None:
            return
        evidence = set(
            (
                await session.scalars(
                    select(BestiaryEvidence.evidence_id).where(
                        BestiaryEvidence.character_id == character_id,
                        BestiaryEvidence.creature_id == "sem_nome",
                    )
                )
            ).all()
        )
        required = {
            "first_victory",
            "phase:nobody_rest",
            "action:peso_sepulcro",
            "action:maos_esquecidos",
        }
        entry.stage = "dominated" if required.issubset(evidence) else entry.stage

    async def _record_encounter_observations(
        self, session, character, ordinal, *, family_id=CRYPT_FAMILY_ID
    ):
        dummy_run = type(
            "EncounterContext",
            (),
            {
                "dungeon_family_id": family_id,
                "initial_group_size": 1,
                "reference_level": _family(family_id).reference_level,
            },
        )()
        for spec in _encounter_specs(dummy_run, ordinal):
            if spec.passive:
                continue
            await self.bestiary.record(
                session,
                character.id,
                spec.creature.creature_id,
                elite=spec.creature.category == "elite",
                observation_category=spec.creature.category,
            )
            if (
                family_id == CONFINS_ARQUIVO_FAMILY_ID
                and ordinal == 5
                and spec.creature.creature_id == CONFINS_ARQUIVO_BOSS
            ):
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    CONFINS_ARQUIVO_BOSS,
                    "phase:registro_antecipado",
                    "phase",
                    5,
                )

    async def _record_combat_events(self, session, character, run, encounter, before, after):
        family_id = getattr(run, "dungeon_family_id", CRYPT_FAMILY_ID)
        progress = dict(encounter.progress or {})
        member_cursors = dict(progress.get("member_event_cursors", {}))
        cursor_data = member_cursors.get(str(character.id), {})
        group_size = getattr(run, "initial_group_size", 1)
        legacy_event_cursor = progress.get("event_cursor", 0) if group_size == 1 else 0
        legacy_mechanic_cursor = progress.get("mechanic_cursor", 0) if group_size == 1 else 0
        cursor = int(cursor_data.get("event", legacy_event_cursor))
        mechanic_cursor = int(cursor_data.get("mechanic", legacy_mechanic_cursor))
        if cursor > len(after.events):
            cursor = 0
        mechanic_events = getattr(after, "mechanic_events", ())
        if mechanic_cursor > len(mechanic_events):
            mechanic_cursor = 0
        specs = _encounter_specs(run, encounter.encounter_ordinal)
        creature_by_key = {spec.fighter_key: spec.creature for spec in specs}
        boss_key = next(
            (spec.fighter_key for spec in specs if spec.creature.category == "boss"),
            "enemy",
        )
        boss = after.fighters.get(boss_key) if encounter.encounter_ordinal == 5 else None
        boss_creature_id = (
            "sem_nome"
            if family_id == CRYPT_FAMILY_ID
            else "o_que_pende"
            if family_id == FOSSO_FAMILY_ID
            else "guardiao_no_antigo"
            if family_id == SANCTUARY_FAMILY_ID
            else "o_que_retorna"
            if family_id == NARETH_GALLERIES_FAMILY_ID
            else "guardiao_referencia"
            if family_id == NARETH_OBSERVATORY_FAMILY_ID
            else "o_persistente"
            if family_id == VARZEAS_INFIRMARY_FAMILY_ID
            else "coracao_transferencia"
            if family_id == VARZEAS_CISTERN_FAMILY_ID
            else "boss.altos.pedreira.peso_sem_fim"
            if family_id == ALTOS_PEDREIRA_FAMILY_ID
            else ALTOS_BASTILHA_GUARDIAN
            if family_id == ALTOS_BASTILHA_FAMILY_ID
            else CONFINS_ARQUIVO_BOSS
            if family_id == CONFINS_ARQUIVO_FAMILY_ID
            else CONFINS_CONTRADICOES_BOSS
            if family_id == CONFINS_CONTRADICOES_FAMILY_ID
            else "custodio_primeiro_selo"
        )
        for event in after.events[cursor:]:
            if boss is not None:
                for fighter_id, hp in event.fighter_hp_after:
                    if fighter_id == boss.id and boss.stats.hp > 0:
                        ratio = D(hp) / D(boss.stats.hp)
                        if family_id == CRYPT_FAMILY_ID:
                            await self._phase_evidence(session, character.id, ratio)
                        elif family_id == GALLERIES_FAMILY_ID and ratio <= D("0.35"):
                            await self._add_bestiary_evidence(
                                session,
                                character.id,
                                boss_creature_id,
                                "phase:ultima_ordem",
                                "phase",
                                5,
                            )
                        elif family_id == GALLERIES_FAMILY_ID and ratio < D("0.70"):
                            await self._add_bestiary_evidence(
                                session,
                                character.id,
                                boss_creature_id,
                                "phase:ordem_de_contencao",
                                "phase",
                                5,
                            )
            creature = creature_by_key.get(event.actor)
            if creature is None:
                continue
            action_id = event.action.removeprefix("prepare:")
            prefix, separator, suffix = action_id.partition("_")
            if separator and prefix.startswith("e") and prefix[1:].isdigit():
                action_id = suffix
            entry = await session.scalar(
                select(BestiaryEntry)
                .where(
                    BestiaryEntry.character_id == character.id,
                    BestiaryEntry.creature_id == creature.creature_id,
                )
                .with_for_update()
            )
            if (
                entry is None
                and family_id == CONFINS_CONTRADICOES_FAMILY_ID
                and creature.category in {"elite", "boss"}
            ):
                entry = BestiaryEntry(
                    character_id=character.id,
                    creature_id=creature.creature_id,
                    bkp=0,
                    wins=0,
                )
                session.add(entry)
                await session.flush()
            if entry is not None:
                await self.bestiary.add_evidence(
                    session,
                    entry,
                    character.id,
                    creature.creature_id,
                    f"action:{action_id}",
                    "behavior",
                    4,
                )
                if event.action.startswith("prepare:"):
                    await self.bestiary.add_evidence(
                        session,
                        entry,
                        character.id,
                        creature.creature_id,
                        f"mechanic:prepared_{action_id}",
                        "mechanic",
                        5,
                    )

        for event in mechanic_events[mechanic_cursor:]:
            if event.action == "phase:fosso.phase.ii":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    boss_creature_id,
                    "phase:cordas_tensas",
                    "phase",
                    5,
                )
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    boss_creature_id,
                    "mechanic:raizes_sustentacao",
                    "mechanic",
                    5,
                )
            elif event.action == "phase:fosso.phase.iii":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    boss_creature_id,
                    "phase:nada_sustenta",
                    "phase",
                    5,
                )
            elif event.action == "phase:galleries.order_of_containment":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    boss_creature_id,
                    "mechanic:fragmentos_ativos",
                    "mechanic",
                    5,
                )
            elif event.action == "phase:galleries.last_order":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    boss_creature_id,
                    "phase:ultima_ordem",
                    "phase",
                    5,
                )
            elif event.action == "phase:sanctuary.phase.ii":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "guardiao_no_antigo",
                    "phase:o_no_se_fecha",
                    "phase",
                    5,
                )
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "guardiao_no_antigo",
                    "mechanic:selos_radicular",
                    "mechanic",
                    5,
                )
                await self._ensure_codex_entry(
                    session, character.id, "codex.history.selos_radicular"
                )
                await self._ensure_fragment(
                    session,
                    character.id,
                    "codex.history.selos_radicular",
                    "codex.fragment.sanctuary.radicular_seals",
                )
            elif event.action == "phase:sanctuary.phase.iii":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "guardiao_no_antigo",
                    "phase:raiz_e_pedra",
                    "phase",
                    5,
                )
            elif event.action == f"phase:{NARETH_GALLERIES_PHASE_II}":
                await self._add_bestiary_evidence(
                    session, character.id, "o_que_retorna", "phase:o_mesmo_trajeto", "phase", 5
                )
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "o_que_retorna",
                    "mechanic:marcos_retorno_observados",
                    "mechanic",
                    5,
                )
                await self._ensure_codex_entry(
                    session, character.id, "codex.history.marcos_de_retorno"
                )
                await self._ensure_fragment(
                    session,
                    character.id,
                    "codex.history.marcos_de_retorno",
                    "codex.fragment.nareth.galerias.return_markers",
                )
            elif event.action == f"phase:{NARETH_GALLERIES_PHASE_III}":
                await self._add_bestiary_evidence(
                    session, character.id, "o_que_retorna", "phase:o_trajeto_fecha", "phase", 5
                )
            elif event.action == f"phase:{NARETH_OBSERVATORY_PHASE_II}":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "guardiao_referencia",
                    "phase:corrigir_o_mundo",
                    "phase",
                    5,
                )
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "guardiao_referencia",
                    "mechanic:eixos_calibracao_observados",
                    "mechanic",
                    5,
                )
                await self._ensure_codex_entry(
                    session, character.id, "codex.history.eixos_de_calibracao"
                )
                await self._ensure_fragment(
                    session,
                    character.id,
                    "codex.history.eixos_de_calibracao",
                    "codex.fragment.nareth.observatory.calibration_axes",
                )
            elif event.action == f"phase:{NARETH_OBSERVATORY_PHASE_III}":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "guardiao_referencia",
                    "phase:referencia_absoluta",
                    "phase",
                    5,
                )
            elif family_id == CONFINS_ARQUIVO_FAMILY_ID and event.action == (
                f"phase:{CONFINS_ARQUIVO_PHASE_II}"
            ):
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    CONFINS_ARQUIVO_BOSS,
                    "phase:registro_refeito",
                    "phase",
                    5,
                )
            elif family_id == CONFINS_ARQUIVO_FAMILY_ID and event.action == (
                f"phase:{CONFINS_ARQUIVO_PHASE_III}"
            ):
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    CONFINS_ARQUIVO_BOSS,
                    "phase:retorno_sem_ida",
                    "phase",
                    5,
                )
            elif family_id == CONFINS_CONTRADICOES_FAMILY_ID and event.action == (
                f"phase:{CONFINS_CONTRADICOES_PHASE_II}"
            ):
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    CONFINS_CONTRADICOES_BOSS,
                    "phase:afirmacoes_incompativeis",
                    "phase",
                    5,
                )
            elif family_id == CONFINS_CONTRADICOES_FAMILY_ID and event.action == (
                "phase:affirmation_plates_observed"
            ):
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    CONFINS_CONTRADICOES_BOSS,
                    "mechanic:affirmation_plates_observed",
                    "mechanic",
                    5,
                )
            elif family_id == CONFINS_CONTRADICOES_FAMILY_ID and event.action == (
                f"phase:{CONFINS_CONTRADICOES_PHASE_III}"
            ):
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    CONFINS_CONTRADICOES_BOSS,
                    "phase:afirmacao_final",
                    "phase",
                    5,
                )
            elif family_id == CONFINS_CONTRADICOES_FAMILY_ID and event.action == (
                "phase:affirmation_phase_final"
            ):
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    CONFINS_CONTRADICOES_BOSS,
                    "mechanic:placas_consumidas",
                    "mechanic",
                    5,
                )
            elif event.action == f"phase:{VARZEAS_PERSISTENT_PHASE_II}":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "o_persistente",
                    "phase:persistencia",
                    "phase",
                    5,
                )
            elif event.action == f"phase:{VARZEAS_PERSISTENT_PHASE_III}":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "o_persistente",
                    "phase:sem_alta",
                    "phase",
                    5,
                )
            elif event.action == f"phase:{VARZEAS_HEART_PHASE_II}":
                await self._ensure_codex_entry(
                    session, character.id, "codex.mystery.linhas_transferencia_ativas"
                )
            elif event.action == f"phase:{VARZEAS_HEART_PHASE_III}":
                await self._ensure_codex_entry(
                    session, character.id, "codex.mystery.linhas_transferencia_ativas"
                )
            elif event.action == f"phase:{ALTOS_BASTILHA_PHASE_II}":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    ALTOS_BASTILHA_GUARDIAN,
                    "phase:ancoragem_ativa",
                    "phase",
                    5,
                )
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    ALTOS_BASTILHA_GUARDIAN,
                    "mechanic:ponto_ancoragem_observado",
                    "mechanic",
                    5,
                )
            elif event.action == f"phase:{ALTOS_BASTILHA_PHASE_III}":
                await self._ensure_codex_entry(
                    session, character.id, ALTOS_BASTILHA_PROTOCOLS_CODEX_ENTRY
                )
            elif event.action == f"phase:{REGENT_LAIR_PHASE_II}":
                # Virada única: a Fase II do covil junta as Fases II e III da fonte.
                for evidence_id, category in (
                    ("phase:manter", "phase"),
                    ("phase:referencias_incompativeis", "phase"),
                    ("phase:protocolo_que_nao_pode_concluir", "phase"),
                    ("mechanic:anchor_registry_observed", "mechanic"),
                ):
                    await self._add_bestiary_evidence(
                        session, character.id, REGENT_ID, evidence_id, category, 5
                    )
            elif event.action == f"phase:{NARETH_GALLERIES_RETURN_RESOLVED}":
                await self._add_bestiary_evidence(
                    session,
                    character.id,
                    "o_que_retorna",
                    "mechanic:retorno_ao_marco_resolvido",
                    "mechanic",
                    5,
                )
                await self._ensure_fragment(
                    session,
                    character.id,
                    "codex.history.marcos_de_retorno",
                    "codex.fragment.nareth.galerias.return_resolved",
                )
        member_cursors[str(character.id)] = {
            "event": len(after.events),
            "mechanic": len(mechanic_events),
        }
        progress.update(member_event_cursors=member_cursors)
        if group_size == 1:
            progress.update(event_cursor=len(after.events), mechanic_cursor=len(mechanic_events))
        encounter.progress = progress
        if encounter.encounter_ordinal == 5:
            if family_id == CRYPT_FAMILY_ID:
                await self._refresh_crypt_boss_mastery(session, character.id)
            elif family_id == GALLERIES_FAMILY_ID:
                await self._refresh_galleries_boss_mastery(session, character.id)
            elif family_id == SANCTUARY_FAMILY_ID:
                await self._refresh_sanctuary_boss_mastery(session, character.id)
            elif family_id in {
                NARETH_GALLERIES_FAMILY_ID,
                NARETH_OBSERVATORY_FAMILY_ID,
            }:
                await self.bestiary.refresh_boss_mastery(
                    session, character.id, boss_creature_id
                )
            elif family_id in {
                VARZEAS_INFIRMARY_FAMILY_ID,
                VARZEAS_CISTERN_FAMILY_ID,
            }:
                await self.bestiary.refresh_boss_mastery(
                    session, character.id, boss_creature_id
                )
            elif family_id == ALTOS_BASTILHA_FAMILY_ID:
                await self.bestiary.refresh_boss_mastery(
                    session, character.id, boss_creature_id
                )
            elif family_id == CONFINS_ARQUIVO_FAMILY_ID:
                await self.bestiary.refresh_boss_mastery(
                    session, character.id, boss_creature_id
                )
            elif family_id == CONFINS_CONTRADICOES_FAMILY_ID:
                await self.bestiary.refresh_boss_mastery(
                    session, character.id, boss_creature_id
                )

    async def _add_bestiary_evidence(
        self, session, character_id, creature_id, evidence_id, category, value
    ):
        entry = await session.scalar(
            select(BestiaryEntry)
            .where(
                BestiaryEntry.character_id == character_id,
                BestiaryEntry.creature_id == creature_id,
            )
            .with_for_update()
        )
        if entry is None and creature_id == CONFINS_CONTRADICOES_BOSS:
            entry = BestiaryEntry(
                character_id=character_id,
                creature_id=creature_id,
                bkp=0,
                wins=0,
            )
            session.add(entry)
            await session.flush()
        if entry is not None:
            await self.bestiary.add_evidence(
                session, entry, character_id, creature_id, evidence_id, category, value
            )

    async def _refresh_galleries_boss_mastery(self, session, character_id):
        if not await self._has_unlock(
            session, character_id, GALLERIES_FIRST_CLEAR_PREFIX + "stable"
        ):
            return
        entry = await session.scalar(
            select(BestiaryEntry)
            .where(
                BestiaryEntry.character_id == character_id,
                BestiaryEntry.creature_id == "custodio_primeiro_selo",
            )
            .with_for_update()
        )
        if entry is None:
            return
        evidence = set(
            (
                await session.scalars(
                    select(BestiaryEvidence.evidence_id).where(
                        BestiaryEvidence.character_id == character_id,
                        BestiaryEvidence.creature_id == "custodio_primeiro_selo",
                    )
                )
            ).all()
        )
        required = {
            "first_victory",
            "phase:ultima_ordem",
            "mechanic:fragmentos_ativos",
            "action:ruptura_selo",
        }
        entry.stage = "dominated" if required.issubset(evidence) else entry.stage

    async def _refresh_sanctuary_boss_mastery(self, session, character_id):
        if not await self._has_unlock(
            session, character_id, SANCTUARY_FIRST_CLEAR_PREFIX + "stable"
        ):
            return
        entry = await session.scalar(
            select(BestiaryEntry)
            .where(
                BestiaryEntry.character_id == character_id,
                BestiaryEntry.creature_id == "guardiao_no_antigo",
            )
            .with_for_update()
        )
        if entry is None:
            return
        evidence = set(
            (
                await session.scalars(
                    select(BestiaryEvidence.evidence_id).where(
                        BestiaryEvidence.character_id == character_id,
                        BestiaryEvidence.creature_id == "guardiao_no_antigo",
                    )
                )
            ).all()
        )
        required = {
            "first_victory",
            "phase:o_no_se_fecha",
            "phase:raiz_e_pedra",
            "mechanic:selos_radicular",
            "action:egide_raizes",
            "action:fechamento_no",
        }
        if required.issubset(evidence):
            entry.stage = "dominated"

    async def _phase_evidence(self, session, character_id, hp_ratio):
        entry = await session.scalar(
            select(BestiaryEntry)
            .where(
                BestiaryEntry.character_id == character_id, BestiaryEntry.creature_id == "sem_nome"
            )
            .with_for_update()
        )
        if entry is None:
            return
        if hp_ratio < D("0.70"):
            await self.bestiary.add_evidence(
                session, entry, character_id, "sem_nome", "phase:weight_of_dead", "phase", 5
            )
        if hp_ratio <= D("0.35"):
            await self.bestiary.add_evidence(
                session, entry, character_id, "sem_nome", "phase:nobody_rest", "phase", 5
            )

    async def _ensure_codex_for_encounter(
        self, session, character_id, ordinal, *, family_id=CRYPT_FAMILY_ID
    ):
        if is_lair(family_id):
            return
        if family_id == CONFINS_CONTRADICOES_FAMILY_ID:
            if ordinal == 1:
                await self._ensure_codex_entry(
                    session, character_id, CONFINS_CONTRADICOES_CODEX_ENTRY
                )
            elif ordinal == 5:
                await self._ensure_codex_entry(
                    session, character_id, CONFINS_CONTRADICOES_BOSS_CODEX_ENTRY
                )
            return
        if family_id == CONFINS_ARQUIVO_FAMILY_ID:
            if ordinal == 1:
                await self._ensure_codex_entry(
                    session, character_id, CONFINS_ARQUIVO_CODEX_ENTRY
                )
            return
        if family_id == ALTOS_PEDREIRA_FAMILY_ID:
            entry_id = {
                1: ALTOS_PEDREIRA_CODEX_ENTRY,
                4: ALTOS_PEDREIRA_CYCLE_CODEX_ENTRY,
                5: ALTOS_PEDREIRA_BOSS_CODEX_ENTRY,
            }.get(ordinal)
            if entry_id is not None:
                await self._ensure_codex_entry(session, character_id, entry_id)
            return
        if family_id == ALTOS_BASTILHA_FAMILY_ID:
            entry_id = {
                1: ALTOS_BASTILHA_CODEX_ENTRY,
                4: ALTOS_BASTILHA_PROTOCOLS_CODEX_ENTRY,
                5: ALTOS_BASTILHA_BOSS_CODEX_ENTRY,
            }.get(ordinal)
            if entry_id is not None:
                await self._ensure_codex_entry(session, character_id, entry_id)
            return
        if family_id == FOSSO_FAMILY_ID:
            fragments = {
                1: (
                    "codex.location.fosso_das_raizes",
                    "codex.fragment.fosso.entry",
                ),
                2: (
                    "codex.mystery.cordas_sob_a_mata",
                    "codex.fragment.fosso.cordas_sob_a_mata",
                ),
                4: (
                    "codex.history.nos_pulsantes",
                    "codex.fragment.fosso.nos_pulsantes",
                ),
                5: (
                    "codex.history.aquilo_que_pende",
                    "codex.fragment.fosso.aquilo_que_pende",
                ),
            }
            values = fragments.get(ordinal)
            if values is not None:
                await self._ensure_codex_entry(session, character_id, values[0])
                await self._ensure_fragment(session, character_id, values[0], values[1])
            return
        if family_id == SANCTUARY_FAMILY_ID:
            fragments = {
                1: (
                    "codex.location.santuario_do_no_antigo",
                    "codex.fragment.sanctuary.entry",
                ),
                3: (
                    "codex.history.protocolos_sepultados",
                    "codex.fragment.sanctuary.protocols",
                ),
                4: (
                    "codex.history.camara_das_quatro_raizes",
                    "codex.fragment.sanctuary.chamber",
                ),
                5: (
                    "codex.history.guardiao_no_antigo",
                    "codex.fragment.sanctuary.guardian",
                ),
            }
            values = fragments.get(ordinal)
            if values is not None:
                await self._ensure_codex_entry(session, character_id, values[0])
                await self._ensure_fragment(session, character_id, values[0], values[1])
            if ordinal in {1, 5}:
                await self._ensure_codex_entry(session, character_id, "codex.mystery.o_no_antigo")
                await self._ensure_codex_entry(
                    session, character_id, "codex.mystery.estruturas_interligadas"
                )
            return
        if family_id == GALLERIES_FAMILY_ID:
            fragments = {
                1: ("codex.location.galerias_do_vigia", "codex.fragment.galleries.entry"),
                3: ("codex.history.rede_de_defesa", "codex.fragment.galleries.defense_network"),
                4: ("codex.history.camara_de_contencao", "codex.fragment.galleries.containment"),
            }
            if ordinal == 5:
                return
            values = fragments.get(ordinal)
            if values is not None:
                await self._ensure_codex_entry(session, character_id, values[0])
                await self._ensure_fragment(session, character_id, values[0], values[1])
            return
        if family_id == NARETH_GALLERIES_FAMILY_ID:
            fragments = {
                1: (
                    "codex.location.galerias_do_meridiano",
                    "codex.fragment.nareth.galerias.entry",
                ),
                2: (
                    "codex.history.juncao_circular",
                    "codex.fragment.nareth.galerias.circular_junction",
                ),
                3: (
                    "codex.history.circuitos_de_servico",
                    "codex.fragment.nareth.galerias.service_circuits",
                ),
                5: (
                    "codex.history.o_que_retorna",
                    "codex.fragment.nareth.galerias.returning_boss",
                ),
            }
            values = fragments.get(ordinal)
            if values is not None:
                await self._ensure_codex_entry(session, character_id, values[0])
                await self._ensure_fragment(session, character_id, values[0], values[1])
            return
        if family_id == NARETH_OBSERVATORY_FAMILY_ID:
            fragments = {
                1: (
                    "codex.location.observatorio_afundado",
                    "codex.fragment.nareth.observatory.submerged_entry",
                ),
                4: (
                    "codex.history.sala_de_recalibracao",
                    "codex.fragment.nareth.observatory.recalibration_room",
                ),
                5: (
                    "codex.history.guardiao_referencia",
                    "codex.fragment.nareth.observatory.reference_guardian",
                ),
            }
            values = fragments.get(ordinal)
            if values is not None:
                await self._ensure_codex_entry(session, character_id, values[0])
                await self._ensure_fragment(session, character_id, values[0], values[1])
            return
        fragments = {
            1: ("codex.location.cripta_do_ocaso", "codex.fragment.crypt.entry"),
            3: ("codex.history.camadas_de_sepultamento", "codex.fragment.crypt.layers"),
            4: ("codex.history.camara_dos_nomes", "codex.fragment.crypt.names"),
        }
        if ordinal == 5:
            return
        values = fragments.get(ordinal)
        if values is None:
            return
        entry_id, fragment_id = values
        await self._ensure_codex_entry(session, character_id, entry_id)
        await self._ensure_fragment(session, character_id, entry_id, fragment_id)

    async def _record_confins_arquivo_codex(self, session, character_id, ordinal):
        if ordinal == 1:
            await self._ensure_codex_entry(
                session, character_id, CONFINS_ARQUIVO_CODEX_ENTRY
            )
            await self._ensure_fragment(
                session,
                character_id,
                CONFINS_ARQUIVO_CODEX_ENTRY,
                "codex.fragment.confins.arquivo.cabecalho_entrada",
            )
        elif ordinal in {2, 3, 4}:
            await self._ensure_codex_entry(
                session, character_id, CONFINS_ARQUIVO_RECORD_CODEX_ENTRY
            )
            fragments = {
                2: (
                    "codex.fragment.confins.arquivo.livro_a",
                    "codex.fragment.confins.arquivo.livro_b",
                ),
                3: ("codex.fragment.confins.arquivo.guardiao_retorno",),
                4: (
                    "codex.fragment.confins.arquivo.placa_entrada",
                    "codex.fragment.confins.arquivo.placa_saida",
                ),
            }
            for fragment_id in fragments[ordinal]:
                await self._ensure_fragment(
                    session,
                    character_id,
                    CONFINS_ARQUIVO_RECORD_CODEX_ENTRY,
                    fragment_id,
                )
        elif ordinal == 5:
            await self._ensure_codex_entry(
                session, character_id, CONFINS_ARQUIVO_BOSS_CODEX_ENTRY
            )
            await self._ensure_fragment(
                session,
                character_id,
                CONFINS_ARQUIVO_BOSS_CODEX_ENTRY,
                "codex.fragment.confins.arquivo.chegada_antes",
            )

    async def _record_confins_contradicoes_codex(self, session, character_id, ordinal):
        if ordinal == 1:
            await self._ensure_codex_entry(
                session, character_id, CONFINS_CONTRADICOES_CODEX_ENTRY
            )
            await self._ensure_fragment(
                session,
                character_id,
                CONFINS_CONTRADICOES_CODEX_ENTRY,
                "codex.fragment.confins.contradicoes.camara",
            )
        elif ordinal in {2, 3, 4}:
            await self._ensure_codex_entry(
                session, character_id, CONFINS_CONTRADICOES_RECORD_CODEX_ENTRY
            )
            fragment_id = {
                2: "codex.fragment.confins.contradicoes.ponto_controle",
                3: "codex.fragment.confins.contradicoes.mesa_ordens",
                4: "codex.fragment.confins.contradicoes.duas_ordens",
            }[ordinal]
            await self._ensure_fragment(
                session,
                character_id,
                CONFINS_CONTRADICOES_RECORD_CODEX_ENTRY,
                fragment_id,
            )
        elif ordinal == 5:
            await self._ensure_codex_entry(
                session, character_id, CONFINS_CONTRADICOES_BOSS_CODEX_ENTRY
            )
            await self._ensure_fragment(
                session,
                character_id,
                CONFINS_CONTRADICOES_BOSS_CODEX_ENTRY,
                "codex.fragment.confins.contradicoes.testemunha",
            )

    async def _record_crypt_codex_completion(self, session, character_id):
        for entry_id, fragment_id in (
            ("codex.history.o_ultimo_guardiao", "codex.fragment.crypt.last_guardian"),
            ("codex.history.os_sem_nome", "codex.fragment.crypt.sem_nome"),
        ):
            await self._ensure_codex_entry(session, character_id, entry_id)
            await self._ensure_fragment(session, character_id, entry_id, fragment_id)

    async def _record_galleries_codex_completion(self, session, character_id):
        for entry_id, fragment_id in (
            ("codex.history.primeiro_selo", "codex.fragment.galleries.first_seal"),
            ("codex.history.ordens_que_permanecem", "codex.fragment.galleries.orders_remain"),
        ):
            await self._ensure_codex_entry(session, character_id, entry_id)
            await self._ensure_fragment(session, character_id, entry_id, fragment_id)

    async def _record_fosso_codex_completion(self, session, character_id):
        for entry_id, fragment_id in (
            (
                "codex.history.profundezas_suspensas",
                "codex.fragment.fosso.profundezas_suspensas",
            ),
        ):
            await self._ensure_codex_entry(session, character_id, entry_id)
            await self._ensure_fragment(session, character_id, entry_id, fragment_id)

    async def _record_sanctuary_codex_completion(self, session, character_id):
        for entry_id, fragment_id in (
            (
                "codex.mystery.o_no_antigo",
                "codex.fragment.sanctuary.ancient_knot",
            ),
            (
                "codex.mystery.estruturas_interligadas",
                "codex.fragment.sanctuary.interlinked_structures",
            ),
        ):
            await self._ensure_codex_entry(session, character_id, entry_id)
            await self._ensure_fragment(session, character_id, entry_id, fragment_id)

    async def _record_nareth_codex_completion(self, session, character_id, family_id):
        if family_id == NARETH_GALLERIES_FAMILY_ID:
            records = (
                (
                    "codex.history.marcos_de_retorno",
                    "codex.fragment.nareth.galerias.return_markers",
                ),
            )
        else:
            records = (
                (
                    "codex.history.eixos_de_calibracao",
                    "codex.fragment.nareth.observatory.calibration_axes",
                ),
                (
                    "codex.history.referencias_afundadas",
                    "codex.fragment.nareth.observatory.submerged_references",
                ),
            )
        for entry_id, fragment_id in records:
            await self._ensure_codex_entry(session, character_id, entry_id)
            await self._ensure_fragment(session, character_id, entry_id, fragment_id)

    async def _record_varzeas_codex_completion(self, session, character_id, family_id):
        if family_id == VARZEAS_INFIRMARY_FAMILY_ID:
            records = (
                (
                    VARZEAS_INFIRMARY_CODEX_ENTRY,
                    "codex.fragment.varzeas.enfermaria.afundada",
                ),
                (
                    "codex.history.restituicao_e_persistencia",
                    "codex.fragment.varzeas.enfermaria.rotinas_de_suporte",
                ),
            )
        else:
            records = (
                (
                    VARZEAS_CISTERN_CODEX_ENTRY,
                    "codex.fragment.varzeas.cisterna.transferencia",
                ),
                (
                    "codex.mystery.linhas_transferencia_ativas",
                    "codex.fragment.varzeas.cisterna.linhas_ativas",
                ),
            )
        for entry_id, fragment_id in records:
            await self._ensure_codex_entry(session, character_id, entry_id)
            await self._ensure_fragment(session, character_id, entry_id, fragment_id)

    async def _eligibility_reason(
        self,
        session,
        character,
        family,
        *,
        allowed_activity_id=None,
        allowed_lobby_id=None,
    ):
        if family is None:
            return "gate"
        await reconcile_character_vigor(session, character)
        # Covil da história: só quem lidera precisa estar nesse ponto dela (``_entry_open``);
        # qualquer aliado pode entrar para ajudar (decisão do Pedro, 2026-12-24).
        if not is_lair(family.family_id) and not await self._entry_open(
            session, character.id, family
        ):
            return "discovery"
        if not await self._has_required_quests(session, character.id, family):
            return "gate"
        if not is_lair(family.family_id) and (
            await self._key_count(session, character.id) < dungeon_keys.DUNGEON_KEY_COST
        ):
            return "key"
        world = await session.get(WorldState, character.id)
        if world is None:
            return "location"
        active = await session.scalar(
            select(GameActivity)
            .where(GameActivity.character_id == character.id, GameActivity.status == "active")
            .with_for_update()
        )
        if active is not None and active.id != allowed_activity_id:
            return "foreground"
        run, _member = await self._active_run(session, character.id)
        if run is not None:
            return "foreground"
        # Salas que já começaram ou fecharam não prendem ninguém. A entrada já
        # libera os membros; isto solta os que ficaram presos em salas antigas.
        await session.execute(
            update(DungeonLobbyMember)
            .where(
                DungeonLobbyMember.character_id == character.id,
                DungeonLobbyMember.status.in_(
                    ("invited", *OPEN_LOBBY_MEMBER_STATUSES, *LEGACY_LOBBY_MEMBER_STATUSES)
                ),
                DungeonLobbyMember.lobby_id.in_(
                    select(DungeonLobby.id).where(
                        DungeonLobby.status.not_in(("forming", *LEGACY_LOBBY_STATUSES))
                    )
                ),
            )
            .values(status="left")
        )
        lobby_membership = select(DungeonLobbyMember.character_id).where(
            DungeonLobbyMember.character_id == character.id,
            DungeonLobbyMember.status.in_(("invited", *OPEN_LOBBY_MEMBER_STATUSES)),
        )
        if allowed_lobby_id is not None:
            lobby_membership = lobby_membership.where(
                DungeonLobbyMember.lobby_id != allowed_lobby_id
            )
        open_member = await session.scalar(lobby_membership)
        if open_member is not None:
            return "foreground"
        return None

    async def _new_lobby_foreground(self, session, character, family, lobby_id, version):
        activity = GameActivity(
            id=uuid4(),
            character_id=character.id,
            content_id=f"dungeon_lobby_{lobby_id.hex}",
            status="active",
            state_version=version,
            ruleset_version=family.ruleset_version,
            last_valid_action_at=datetime.now(UTC),
        )
        session.add(activity)
        await session.flush()
        return activity.id

    async def _lobby_view(
        self, session, character, lobby, member, *, kind=None, reason=None, invite_id=None
    ):
        if lobby is None:
            return self._view(character, kind="stale")
        rows = (
            await session.execute(
                select(DungeonLobbyMember, Character)
                .join(Character, Character.id == DungeonLobbyMember.character_id)
                .where(
                    DungeonLobbyMember.lobby_id == lobby.id,
                    DungeonLobbyMember.status.in_(OPEN_LOBBY_MEMBER_STATUSES),
                )
                .order_by(DungeonLobbyMember.position)
            )
        ).all()
        tags = await guild_tags_of(session, [row.id for _member, row in rows])
        party_members = tuple(
            (
                member_character.name,
                member_character.level,
                D(member_character.hp),
                D(member_character.max_hp),
                member_character.vigor,
                lobby_member.status,
            )
            for lobby_member, member_character in rows
        )
        if kind is None:
            kind = "lobby"
        view = self._view(
            character,
            kind=kind,
            family_id=lobby.dungeon_family_id,
            reason=reason,
            activity_id=member.foreground_activity_id if member is not None else None,
            lobby_id=lobby.id,
            lobby_mode=lobby.mode,
            party_members=party_members,
            lobby_version=lobby.state_version,
            invite_id=invite_id,
        )
        return replace(
            view,
            party_identity=tuple(
                (row.character_class, tags.get(row.id)) for _member, row in rows
            ),
            lobby_leader=lobby.leader_character_id == character.id,
            lobby_member_status=member.status if member is not None else None,
        )

    async def _view_for_lobby(self, session, character, lobby_id, *, kind="stale"):
        lobby = await session.get(DungeonLobby, lobby_id) if lobby_id else None
        return await self._lobby_view(session, character, lobby, None, kind=kind)

    async def _finish_lobby_foreground(self, session, lobby_member):
        if lobby_member.foreground_activity_id is None:
            return
        activity = await session.get(GameActivity, lobby_member.foreground_activity_id)
        if activity is not None and activity.status == "active":
            activity.status = "failed"

    async def _cancel_lobby(self, session, lobby, *, expired=False):
        if lobby.status not in {"forming", *LEGACY_LOBBY_STATUSES}:
            return
        lobby.status = "expired" if expired else "cancelled"
        lobby.state_version += 1
        members = (
            await session.scalars(
                select(DungeonLobbyMember)
                .where(DungeonLobbyMember.lobby_id == lobby.id)
                .with_for_update()
            )
        ).all()
        for member in members:
            if member.status not in {"left", "declined"}:
                member.status = "left"
            await self._finish_lobby_foreground(session, member)
        invites = (
            await session.scalars(
                select(DungeonInvite).where(
                    DungeonInvite.lobby_id == lobby.id,
                    DungeonInvite.status == "pending",
                )
            )
        ).all()
        for invite in invites:
            invite.status = "expired" if expired else "cancelled"
            invite.state_version += 1

    async def _materialize_lobby_run(self, session, lobby, lobby_members):
        family = ALL_FAMILIES.get(lobby.dungeon_family_id)
        if family is None or not 2 <= len(lobby_members) <= 4:
            return None
        character_ids = sorted((row.character_id for row in lobby_members), key=str)
        characters = list(
            (
                await session.scalars(
                    select(Character)
                    .where(Character.id.in_(character_ids))
                    .order_by(Character.id)
                    .with_for_update()
                )
            ).all()
        )
        by_id = {row.id: row for row in characters}
        if len(by_id) != len(character_ids):
            return None
        ordered_members = sorted(lobby_members, key=lambda row: row.position)
        for lobby_member in ordered_members:
            character = by_id[lobby_member.character_id]
            reason = await self._eligibility_reason(
                session,
                character,
                family,
                allowed_activity_id=lobby_member.foreground_activity_id,
                allowed_lobby_id=lobby.id,
            )
            if reason or lobby_member.status != "confirmed":
                return None
        shell_ids = [row.foreground_activity_id for row in ordered_members]
        shells = (
            await session.scalars(
                select(GameActivity)
                .where(
                    GameActivity.id.in_(shell_ids),
                    GameActivity.status == "active",
                )
                .order_by(GameActivity.id)
                .with_for_update()
            )
        ).all()
        shell_by_id = {row.id: row for row in shells}
        if len(shell_by_id) != len(shell_ids):
            return None
        configs = {}
        for lobby_member in ordered_members:
            character = by_id[lobby_member.character_id]
            equipment = await load_equipment_configuration(session, character)
            reconcile_character_hp(character, equipment)
            arts = await load_active_art_configuration(session, character)
            configs[character.id] = equipment.to_data(RULESET) | arts.to_data()
        run_id = uuid4()
        seed = uuid4().hex
        now = datetime.now(UTC)
        run = DungeonRun(
            id=run_id,
            dungeon_family_id=family.family_id,
            difficulty=DUNGEON_DIFFICULTY_COLUMN,
            status="active",
            ruleset_version=family.ruleset_version,
            content_version=family.content_version,
            reference_level=family.reference_level,
            initial_group_size=len(ordered_members),
            current_encounter_ordinal=1,
            state_version=0,
            seed=seed,
            has_brazier=(
                not is_lair(family.family_id) and roll_brazier(seed)
            ),
            brazier_activated=False,
            brazier_after_encounter=3,
            active_checkpoint_encounter=None,
            progress={"internal_xp": 0, "retry_available": False, "family_id": family.family_id},
            created_at=now,
            last_activity_at=now,
        )
        session.add(run)
        for position, lobby_member in enumerate(ordered_members, 1):
            character = by_id[lobby_member.character_id]
            shell = shell_by_id[lobby_member.foreground_activity_id]
            # A posse já foi conferida em ``_eligibility_reason``, com a linha travada.
            await self._spend_key(session, character, family)
            vigor_short = await self._consume_entry_vigor(session, character, DUNGEON_RULES.vigor)
            shell.content_id = f"{DUNGEON_ACTIVITY_PREFIX}{run_id.hex}"
            shell.state_version = run.state_version
            shell.ruleset_version = family.ruleset_version
            world = await session.scalar(
                select(WorldState).where(WorldState.character_id == character.id).with_for_update()
            )
            if world is not None:
                world.region = family.region_display
                world.location = family.name
            session.add(
                DungeonRunMember(
                    run_id=run_id,
                    foreground_activity_id=lobby_member.foreground_activity_id,
                    character_id=character.id,
                    position=position,
                    status="active",
                    vigor_short=vigor_short,
                    consumable_uses=0,
                    combat_configuration=configs[character.id],
                    hp=character.hp,
                    max_hp=character.max_hp,
                    run_state={},
                    contribution={},
                )
            )
            await self._ensure_codex_entry(session, character.id, family.codex_entry)
        session.add_all(
            DungeonRunEncounter(
                run_id=run_id,
                encounter_ordinal=ordinal,
                definition_id=_encounter_definition(family.family_id, ordinal),
                status="pending",
                activity_id=None,
                attempt_count=0,
                progress={},
                reward_settled=False,
            )
            for ordinal in range(1, _encounter_count(family.family_id) + 1)
        )
        await session.flush()
        await record_recent_contacts(session, [row.id for row in characters], now)
        await record_linked_cooccurrence(
            session,
            server_id=self.server_id,
            activity_kind="dungeon_run",
            activity_reference=f"{DUNGEON_ACTIVITY_PREFIX}{run_id.hex}",
            characters=characters,
            now=now,
        )
        return run

    async def _create_lobby_activity(self, session, character, run):
        members = (
            await session.scalars(
                select(DungeonRunMember)
                .where(
                    DungeonRunMember.run_id == run.id,
                    DungeonRunMember.status.in_(("active", "defeated")),
                )
                .order_by(DungeonRunMember.position)
                .with_for_update()
            )
        ).all()
        for member in members:
            old = await session.scalar(
                select(GameActivity).where(
                    GameActivity.character_id == member.character_id,
                    GameActivity.status == "active",
                )
            )
            if old is not None:
                old.status = "completed"
            activity = GameActivity(
                id=uuid4(),
                character_id=member.character_id,
                content_id=f"{DUNGEON_ACTIVITY_PREFIX}{run.id.hex}",
                status="active",
                state_version=run.state_version,
                ruleset_version=_family(run.dungeon_family_id).ruleset_version,
                last_valid_action_at=datetime.now(UTC),
            )
            session.add(activity)
            await session.flush()
            member.foreground_activity_id = activity.id
        await session.flush()

    async def _run_view(
        self,
        session,
        character,
        run,
        member,
        *,
        activity=None,
        combat=None,
        record=None,
        encounter=None,
        kind=None,
    ):
        member_activity = (
            await session.get(GameActivity, member.foreground_activity_id)
            if member is not None and member.foreground_activity_id is not None
            else None
        )
        if member_activity is None or member_activity.status != "active":
            member_activity = await self._active_activity(session, character.id)
        activity = member_activity
        encounter = encounter or await session.scalar(
            select(DungeonRunEncounter).where(
                DungeonRunEncounter.run_id == run.id,
                DungeonRunEncounter.encounter_ordinal == run.current_encounter_ordinal,
            )
        )
        canonical_activity = None
        if encounter is not None and encounter.activity_id is not None:
            canonical_activity = await session.get(GameActivity, encounter.activity_id)
        if (
            combat is None
            and encounter is not None
            and encounter.status == "active"
            and canonical_activity is not None
            and canonical_activity.status == "active"
        ):
            _, record = await CombatRepository(session).combat(canonical_activity)
            combat = decode(
                record.snapshot,
                record.id,
                canonical_activity.ruleset_version,
                canonical_activity.state_version,
            )
        if combat is not None and activity is not None:
            quantities = tuple(
                (row.consumable_id, row.belt_quantity)
                for row in (
                    await session.scalars(
                        select(ConsumableStack)
                        .where(
                            ConsumableStack.character_id == character.id,
                            ConsumableStack.belt_quantity > 0,
                        )
                        .order_by(ConsumableStack.consumable_id)
                    )
                ).all()
            )
            actor_key = (
                f"member_{member.position}"
                if run.initial_group_size > 1 and member.status == "active"
                else "player"
                if run.initial_group_size == 1 and member.status == "active"
                else None
            )
            options = combat_consumable_options(
                combat,
                tuple(item for item, _ in quantities),
                actor_key=actor_key,
            )
            return self._view(
                character,
                kind=kind or "combat",
                run=run,
                member=member,
                activity_id=activity.id,
                encounter_id=record.id if record is not None else None,
                combat=combat,
                consumable_options=options,
                consumable_quantities=quantities,
                family_id=run.dungeon_family_id,
                combat_actor_key=actor_key,
                member_status=member.status if member is not None else None,
            )
        if kind is None:
            progress = run.progress or {}
            if run.status == "completed":
                kind = "completed"
            elif run.status in {"failed", "expired"}:
                kind = run.status
            elif progress.get("awaiting_brazier"):
                kind = "brazier"
            elif progress.get("retry_available"):
                kind = "retry"
            else:
                # Masmorras v1.0 §6: derrotado vê a mesma tela, sem ações.
                kind = "ready"
        party = await self._run_party(session, run) if run.status == "active" else ()
        party_members = tuple(
            (
                member_character.name,
                member_character.level,
                D(run_member.hp) if run_member.status == "active" else D(0),
                D(run_member.max_hp),
                member_character.vigor,
                run_member.status,
            )
            for run_member, member_character in party
        )
        tags = (
            dict(
                (
                    await session.execute(
                        select(GuildMember.character_id, Guild.tag)
                        .join(Guild, Guild.id == GuildMember.guild_id)
                        .where(
                            GuildMember.character_id.in_(
                                [row.id for _, row in party]
                            ),
                            Guild.status == "active",
                        )
                    )
                ).all()
            )
            if party
            else {}
        )
        view = self._view(
            character,
            kind=kind,
            run=run,
            member=member,
            party_members=party_members,
            member_status=member.status if member is not None else None,
            run_leader=self._run_leader_id([row for row, _ in party]) == character.id,
        )
        return replace(
            view,
            party_identity=tuple(
                (row.character_class, tags.get(row.id)) for _, row in party
            ),
        )

    def _view(
        self,
        character,
        *,
        kind,
        run=None,
        member=None,
        reason=None,
        activity_id=None,
        encounter_id=None,
        combat=None,
        consumable_options=(),
        consumable_quantities=(),
        family_id=CRYPT_FAMILY_ID,
        known_dungeons=(),
        lobby_id=None,
        lobby_mode=None,
        party_members=(),
        combat_actor_key=None,
        lobby_version=0,
        invite_id=None,
        member_status=None,
        run_leader=False,
    ):
        ordinal = run.current_encounter_ordinal if run is not None else 0
        family_id = run.dungeon_family_id if run is not None else family_id
        family = _family(family_id)
        environment = (
            _encounter_environment(family_id, ordinal)
            if ordinal and ordinal <= _encounter_count(family_id)
            else ""
        )
        progress = run.progress or {} if run is not None else {}
        member_key = str(character.id)
        member_reward_lines = progress.get("reward_lines_by_character", {}).get(
            member_key, progress.get("reward_lines", ())
        )
        member_first_clear = progress.get("first_clear_by_character", {}).get(
            member_key, progress.get("first_clear", False)
        )
        keys_bought = (
            character.dungeon_keys_bought or 0
            if character.dungeon_key_cycle == daily_consumable_cycle(datetime.now(UTC))
            else 0
        )
        return DungeonView(
            kind=kind,
            character_id=character.id,
            character_name=character.name,
            level=character.level,
            location=(
                family.name if run is not None and run.status == "active" else self._location(None)
            ),
            hp=D(character.hp),
            max_hp=D(character.max_hp),
            vigor=character.vigor,
            max_vigor=character.max_vigor,
            run_id=run.id if run is not None else None,
            state_version=run.state_version if run is not None else 0,
            ordinal=ordinal,
            environment=environment,
            has_brazier=run.has_brazier if run is not None and ordinal >= 4 else None,
            brazier_activated=run.brazier_activated if run is not None else False,
            consumable_uses=member.consumable_uses if member is not None else 0,
            activity_id=activity_id,
            encounter_id=encounter_id,
            combat=combat,
            context="dungeon",
            stage="dungeon",
            xp=character.xp,
            consumable_options=tuple(consumable_options),
            consumable_quantities=tuple(consumable_quantities),
            reward_lines=tuple(member_reward_lines),
            first_clear=bool(member_first_clear),
            fallen_xp=fallen_from(character, f"dungeon:{run.id}") if run is not None else 0,
            reason=reason,
            key_price=dungeon_keys.dungeon_key_price(character.level, keys_bought),
            keys_bought=keys_bought,
            family_id=family.family_id,
            dungeon_name=family.name,
            range_label=family.range_label,
            entry_display=family.entry_display,
            region_display=family.region_display,
            brazier_label=family.brazier_label,
            known_dungeons=tuple(known_dungeons),
            lobby_id=lobby_id,
            lobby_mode=lobby_mode,
            party_members=tuple(party_members),
            combat_actor_key=combat_actor_key,
            lobby_version=lobby_version,
            invite_id=invite_id,
            member_status=member_status,
            run_leader=run_leader,
            group_size=run.initial_group_size if run is not None else 1,
            brazier_defeats=int(progress.get("brazier_defeats", 0)),
        )

    @staticmethod
    def _location(_world):
        return "Charneca da Fuligem"

    @staticmethod
    def _expired(run) -> bool:
        now = datetime.now(UTC)
        return (
            now - run.last_activity_at >= DUNGEON_IDLE_LIMIT
            or now - run.created_at >= DUNGEON_ABSOLUTE_LIMIT
        )

    async def _expire(self, session, character, run, member):
        members = (
            await session.scalars(
                select(DungeonRunMember)
                .where(DungeonRunMember.run_id == run.id)
                .order_by(DungeonRunMember.position)
                .with_for_update()
            )
        ).all()
        run.status = "expired"
        run.expired_at = datetime.now(UTC)
        run.state_version += 1
        run.progress = {**(run.progress or {}), "internal_xp": 0, "expired": True}
        for run_member in members:
            if run_member.status == "left":
                continue
            run_member.status = "left"
            shell = await session.get(GameActivity, run_member.foreground_activity_id)
            if shell is not None and shell.status == "active":
                shell.status = "failed"
            await self._return_to_entry(session, run_member.character_id, run.dungeon_family_id)

    async def _key_stacks(self, session, character_id) -> list[MaterialStack]:
        rows = await session.scalars(
            select(MaterialStack)
            .where(
                MaterialStack.character_id == character_id,
                MaterialStack.material_id == dungeon_keys.DUNGEON_KEY_ITEM_ID,
                MaterialStack.quantity > 0,
            )
            # A vinculada (se houver) sai antes da que pode ser negociada.
            .order_by(MaterialStack.bound.desc(), MaterialStack.id)
            .with_for_update()
        )
        return list(rows)

    async def _key_count(self, session, character_id) -> int:
        return sum(row.quantity for row in await self._key_stacks(session, character_id))

    async def _spend_key(self, session, character, family) -> bool:
        """Gasta a Chave da Masmorra; o Covil da história não pede. Exige a linha travada."""
        if is_lair(family.family_id):
            return True
        missing = dungeon_keys.DUNGEON_KEY_COST
        stacks = await self._key_stacks(session, character.id) if missing else []
        if sum(row.quantity for row in stacks) < missing:
            return False
        for row in stacks:
            taken = min(row.quantity, missing)
            row.quantity -= taken
            missing -= taken
        await session.flush()
        return True

    async def _detail(self, session, character, **fields) -> DungeonView:
        """Tela da Masmorra com o saldo de chaves do Inventário."""
        keys = await self._key_count(session, character.id)
        return replace(self._view(character, kind="detail", **fields), keys=keys)

    async def _key_fits(self, session, character) -> bool:
        """Comprar não manda para Entregas Pendentes: precisa caber agora."""
        stacks = await self._key_stacks(session, character.id)
        if any(row.quantity < 999 and not row.bound for row in stacks):
            return True
        used = await inventory_slots(session, character.id)
        return used < await inventory_capacity(session, character.id)

    async def buy_key(self, actor: int, family_id: str) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            cycle = daily_consumable_cycle(datetime.now(UTC))
            if character.dungeon_key_cycle != cycle:
                character.dungeon_key_cycle = cycle
                character.dungeon_keys_bought = 0
            price = dungeon_keys.dungeon_key_price(
                character.level, character.dungeon_keys_bought
            )
            if character.dungeon_keys_bought >= dungeon_keys.DUNGEON_KEY_DAILY_BUY_LIMIT:
                reason = "key_limit"
            elif character.crowns < price:
                reason = "key_crowns"
            elif not await self._key_fits(session, character):
                reason = "key_space"
            else:
                reason = "key_bought"
                character.crowns -= price
                await self.road.deliver_material(
                    session, character, dungeon_keys.DUNGEON_KEY_ITEM_ID, 1,
                    f"dungeon-key-shop:{uuid4().hex}",
                )
                character.dungeon_keys_bought += 1
            return await self._detail(session, character, reason=reason, family_id=family_id)

    async def _consume_entry_vigor(self, session, character, cost: int) -> bool:
        """Masmorras v1.0 §5: Vigor não bloqueia; consome na entrada, sem reembolso.

        Devolve ``True`` quando o personagem entrou com Vigor insuficiente.
        """
        await reconcile_character_vigor(session, character)
        vigor_short = character.vigor < cost
        character.vigor = max(0, character.vigor - cost)
        return vigor_short

    async def _active_run(self, session, character_id, *, run_id=None, lock=False):
        statement = (
            select(DungeonRun)
            .join(DungeonRunMember, DungeonRunMember.run_id == DungeonRun.id)
            .where(
                DungeonRunMember.character_id == character_id,
                DungeonRunMember.status.in_(("active", "defeated")),
                DungeonRun.status == "active",
            )
            .order_by(DungeonRun.created_at.desc())
            .limit(1)
        )
        if run_id is not None:
            statement = statement.where(DungeonRun.id == run_id)
        if lock:
            statement = statement.with_for_update(of=DungeonRun)
        run = await session.scalar(statement)
        if run is None:
            return None, None
        member_statement = select(DungeonRunMember).where(
            DungeonRunMember.run_id == run.id,
            DungeonRunMember.character_id == character_id,
        )
        if lock:
            member_statement = member_statement.with_for_update()
        member = await session.scalar(member_statement)
        return run, member

    async def _active_activity(self, session, character_id):
        return await session.scalar(
            select(GameActivity)
            .where(GameActivity.character_id == character_id, GameActivity.status == "active")
            .with_for_update()
        )

    async def _lock_run_party(self, session, actor, run_id):
        """Trava o grupo inteiro (em ordem de id) antes da expedição e devolve quem clicou.

        Os outros cliques travam o próprio personagem e depois a expedição. Travar o grupo
        depois dela fazia dois cliques simultâneos esperarem um pelo outro (deadlock).
        """
        actor_id = await session.scalar(
            select(Character.id).where(
                Character.telegram_id == actor, Character.server_id == self.server_id
            )
        )
        if actor_id is None:
            return None
        member_ids = await session.scalars(
            select(DungeonRunMember.character_id).where(DungeonRunMember.run_id == run_id)
        )
        rows = await session.scalars(
            select(Character)
            .where(Character.id.in_({actor_id, *member_ids}))
            .order_by(Character.id)
            .with_for_update()
        )
        return next(row for row in rows.all() if row.id == actor_id)

    async def _locked_character(self, session, actor):
        character = await session.scalar(
            select(Character)
            .where(Character.telegram_id == actor, Character.server_id == self.server_id)
            .with_for_update()
        )
        if character is not None:
            await reconcile_character_vigor(session, character)
        return character

    async def _character(self, session, actor):
        return await self._locked_character(session, actor)

    async def _has_unlock(self, session, character_id, unlock_id):
        return (
            await session.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == character_id, Unlock.unlock_id == unlock_id
                )
            )
            is not None
        )

    async def _entry_open(self, session, character_id, family) -> bool:
        if is_lair(family.family_id):
            return await lair_open(session, character_id, LAIR_ACT[family.family_id])
        return await self._has_unlock(session, character_id, family.discovery_unlock)

    async def _has_required_quests(self, session, character_id, family):
        # Missões removidas (decisão do autor 2026-12-02): sem requisito de missão.
        return True

    async def _ensure_unlock(self, session, character_id, unlock_id):
        existing = await session.scalar(
            select(Unlock)
            .where(Unlock.character_id == character_id, Unlock.unlock_id == unlock_id)
            .with_for_update()
        )
        if existing is None:
            session.add(Unlock(character_id=character_id, unlock_id=unlock_id))
            await session.flush()
            return True
        return False

    async def _ensure_achievement(self, session, character_id, achievement_id):
        existing = await session.scalar(
            select(Achievement)
            .where(
                Achievement.character_id == character_id,
                Achievement.achievement_id == achievement_id,
            )
            .with_for_update()
        )
        if existing is not None:
            return False
        session.add(Achievement(character_id=character_id, achievement_id=achievement_id))
        await session.flush()
        return True

    async def _ensure_codex_entry(self, session, character_id, entry_id):
        existing = await session.scalar(
            select(CodexEntry).where(
                CodexEntry.character_id == character_id, CodexEntry.entry_id == entry_id
            )
        )
        if existing is None:
            session.add(CodexEntry(character_id=character_id, entry_id=entry_id))
            await session.flush()

    async def _ensure_fragment(self, session, character_id, entry_id, fragment_id):
        existing = await session.scalar(
            select(CodexFragment).where(
                CodexFragment.character_id == character_id,
                CodexFragment.fragment_id == fragment_id,
            )
        )
        if existing is None:
            session.add(
                CodexFragment(character_id=character_id, entry_id=entry_id, fragment_id=fragment_id)
            )
            await session.flush()

    async def _return_to_charneca(self, session, character_id):
        await self._return_to_entry(session, character_id, CRYPT_FAMILY_ID)

    async def _return_to_entry(self, session, character_id, family_id):
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == character_id).with_for_update()
        )
        if world is not None:
            world.region = _family(family_id).region_display
            world.location = _family(family_id).entry_location

    @staticmethod
    def _view_base(character, kind):
        return DungeonView(
            kind=kind,
            character_id=character.id,
            character_name=character.name,
            level=character.level,
            location=CHARNECA,
            hp=D(character.hp),
            max_hp=D(character.max_hp),
            vigor=character.vigor,
            max_vigor=character.max_vigor,
            xp=character.xp,
        )

    async def consume_for_activity(
        self,
        actor: int,
        activity_id: UUID,
        version: int,
        *,
        item_id: str,
        target_id: str,
        effect_id: str | None,
    ) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            run, _member = await self._active_run(session, character.id)
            if run is None:
                return None
            # Em grupo cada membro tem a sua atividade; a do encontro é só a de um deles.
            activity = await self._active_activity(session, character.id)
            if activity is None or activity.id != activity_id:
                return None
        return await self.action(
            actor,
            run.id,
            activity_id,
            version,
            "consumable",
            target_id,
            consumable_id=item_id,
            effect_id=effect_id,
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
    ) -> DungeonView | None:
        async with self.sessions.begin() as session:
            character = await self._locked_character(session, actor)
            if character is None:
                return None
            run, member = await self._active_run(session, character.id, lock=True)
            if run is None:
                return None
            activity = await self._active_activity(session, character.id)
            if activity is None or activity.id != activity_id:
                return await self._run_view(session, character, run, member, activity=activity)
            current = await self._run_view(session, character, run, member, activity=activity)
            if activity.state_version != version:
                return replace(
                    current, consumable_notice="⚠️ Consumível · A tela ficou desatualizada."
                )
            if screen == "combat":
                return current
            if screen == "items":
                return (
                    replace(current, consumable_screen="items")
                    if current.consumable_options
                    else current
                )
            item = consumable_definition(item_id or "")
            options = tuple(
                option for option in current.consumable_options if option.item_id == item_id
            )
            if item is None or not options:
                return replace(
                    current,
                    consumable_screen="items",
                    consumable_notice="⚠️ Consumível · Não está disponível.",
                )
            if screen == "choose_item":
                if item.targets_enemy:
                    target_ids = tuple(dict.fromkeys(option.target_id for option in options))
                    if len(target_ids) > 1:
                        return replace(
                            current, consumable_screen="targets", selected_consumable_id=item.id
                        )
                    target_id = target_ids[0] if target_ids else None
                    parent = "items"
                else:
                    target_id = options[0].target_id
                    parent = "items"
                selected = tuple(option for option in options if option.target_id == target_id)
                return self._selection_after_target(
                    current, item, target_id, selected, parent=parent
                )
            if screen == "choose_target" and item.targets_enemy:
                selected = tuple(option for option in options if option.target_id == target_id)
                return self._selection_after_target(
                    current, item, target_id, selected, parent="targets"
                )
            if screen == "targets" and item.targets_enemy:
                target_ids = tuple(dict.fromkeys(option.target_id for option in options))
                return (
                    replace(current, consumable_screen="targets", selected_consumable_id=item.id)
                    if len(target_ids) > 1
                    else replace(current, consumable_screen="items")
                )
            if screen == "effects" and target_id is not None:
                selected = tuple(
                    option
                    for option in options
                    if option.target_id == target_id and option.effect_id is not None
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
            return replace(
                current,
                consumable_screen="items",
                consumable_notice="⚠️ Consumível · Não está disponível.",
            )

    @staticmethod
    def _selection_after_target(current, item, target_id, selected, *, parent):
        if not selected:
            return replace(
                current,
                consumable_screen="items",
                consumable_notice="⚠️ Consumível · Sem alvo válido.",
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

    async def consume(
        self,
        actor: int,
        run_id: UUID,
        activity_id: UUID,
        version: int,
        item_id: str,
        target_id: str,
        effect_id: str | None = None,
    ) -> DungeonView | None:
        return await self.action(
            actor,
            run_id,
            activity_id,
            version,
            "consumable",
            target_id,
            consumable_id=item_id,
            effect_id=effect_id,
        )
