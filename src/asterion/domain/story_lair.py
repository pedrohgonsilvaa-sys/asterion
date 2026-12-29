"""Covis da história em 6 atos: a luta única contra o chefe do ato.

O chefe usa os atributos canônicos de Chefe de Campanha e a escala de Grupo do GDD v1.8.0
(linha 4349: HP ×1/1,55/2,10/2,65 e ATQ ×1/1,04/1,08/1,12), vezes o reforço do covil por
tamanho do grupo (balanceamento de 2026-12-24; medir com ``scripts/sim_chefes.py``).
"""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from asterion.domain.altos_colossus import configure_colossus_lair
from asterion.domain.balance import apply_boss_pressure, belt_attack
from asterion.domain.campaign_combat import campaign_boss_multipliers
from asterion.domain.combat import Combat
from asterion.domain.combat_math import StatMultipliers
from asterion.domain.confins_regent import configure_regent_lair
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.nareth_bosses import configure_archon_lair
from asterion.domain.road import (
    CAMPAIGN_BOSS_CREATURES,
    CONFINS_REGENT_BOSS,
    NARETH_ARCONTE_INVERTIDO,
    VARZEAS_CAMPAIGN_BOSSES,
    VDE_MATRIARCH,
    VIGIA_PARTIDO,
    CreatureCombatantSpec,
    PlayerCombatantSpec,
    create_creature_party_combat,
)
from asterion.domain.varzeas_bosses import configure_matrix_lair
from asterion.domain.vde_matriarch import configure_matriarch_lair

CAMARA_LAIR_ID = "story.tdo.camara_poente"
BERCO_LAIR_ID = "story.vde.berco_matriarca"
ARCONTE_LAIR_ID = "story.nareth.camara_arconte"
MATRIZ_LAIR_ID = "story.varzeas.camara_matriz"
COLOSSO_LAIR_ID = "story.altos.coracao_colosso"
REGENCIA_LAIR_ID = "story.confins.camara_regencia"
LAIR_ACT = {
    CAMARA_LAIR_ID: 1,
    BERCO_LAIR_ID: 2,
    ARCONTE_LAIR_ID: 3,
    MATRIZ_LAIR_ID: 4,
    COLOSSO_LAIR_ID: 5,
    REGENCIA_LAIR_ID: 6,
}
_COLOSSUS = next(
    c for c in CAMPAIGN_BOSS_CREATURES if c.creature_id == "boss.altos.colosso_cinereo"
)
_LAIR_BOSS = {
    CAMARA_LAIR_ID: (VIGIA_PARTIDO, 10),
    BERCO_LAIR_ID: (VDE_MATRIARCH, 20),
    ARCONTE_LAIR_ID: (NARETH_ARCONTE_INVERTIDO, 30),
    MATRIZ_LAIR_ID: (VARZEAS_CAMPAIGN_BOSSES[0], 40),
    COLOSSO_LAIR_ID: (_COLOSSUS, 50),
    REGENCIA_LAIR_ID: (CONFINS_REGENT_BOSS, 60),
}
# (HP, ATQ) por tamanho do grupo, 1 a 4: a escala canônica sozinha deixava o grupo sem risco.
# ATQ aliviado nos Atos 2, 3 e 6 onde o iniciante vencia menos de 60% (etapa 6).
_LAIR_FACTORS = {
    CAMARA_LAIR_ID: (
        (Decimal("1.00"), Decimal("1.10")),
        (Decimal("1.30"), Decimal("2.00")),
        (Decimal("1.35"), Decimal("2.45")),
        (Decimal("1.40"), Decimal("3.05")),
    ),
    BERCO_LAIR_ID: (
        (Decimal("1.07"), Decimal("1.23")),
        (Decimal("1.42"), Decimal("2.09")),
        (Decimal("1.60"), Decimal("2.81")),
        (Decimal("1.72"), Decimal("3.23")),
    ),
    ARCONTE_LAIR_ID: (
        (Decimal("1.07"), Decimal("1.14")),
        (Decimal("1.42"), Decimal("1.90")),
        (Decimal("1.60"), Decimal("2.47")),
        (Decimal("1.72"), Decimal("2.92")),
    ),
    MATRIZ_LAIR_ID: (
        (Decimal("1.14"), Decimal("1.58")),
        (Decimal("1.35"), Decimal("2.41")),
        (Decimal("1.50"), Decimal("2.77")),
        (Decimal("1.55"), Decimal("2.98")),
    ),
    COLOSSO_LAIR_ID: (
        (Decimal("1.14"), Decimal("0.87")),
        (Decimal("1.28"), Decimal("1.40")),
        (Decimal("1.36"), Decimal("1.67")),
        (Decimal("1.45"), Decimal("1.82")),
    ),
    REGENCIA_LAIR_ID: (
        (Decimal("1.14"), Decimal("0.87")),
        (Decimal("1.35"), Decimal("1.65")),
        (Decimal("1.50"), Decimal("2.15")),
        (Decimal("1.55"), Decimal("2.41")),
    ),
}


def is_lair(family_id: str | None) -> bool:
    return family_id in LAIR_ACT


def lair_encounter_specs(
    family_id: str, initial_group_size: int
) -> tuple[CreatureCombatantSpec, ...]:
    boss, level = _LAIR_BOSS[family_id]
    scale = campaign_boss_multipliers(initial_group_size)
    hp, attack = _LAIR_FACTORS[family_id][initial_group_size - 1]
    attack *= belt_attack(level)
    factors = StatMultipliers(scale.hp * hp, scale.attack * attack, Decimal(1), Decimal(1))
    return (CreatureCombatantSpec(boss, level, "enemy", stat_multipliers=factors),)


def create_lair_combat(
    combat_id: UUID,
    *,
    family_id: str,
    environment: str,
    name: str,
    character_class: str,
    race: str,
    hp: Decimal,
    level: int,
    equipment: EquipmentConfigurationSnapshot,
    active_art_ids: tuple[str, ...],
    run_seed: str,
    initial_group_size: int = 1,
    party: tuple[PlayerCombatantSpec, ...] | None = None,
) -> Combat:
    state = create_creature_party_combat(
        combat_id,
        name,
        character_class,
        race,
        hp,
        lair_encounter_specs(family_id, initial_group_size),
        player_level=level,
        equipment_configuration=equipment,
        active_art_ids=active_art_ids,
        flavor=environment,
        opening_log=f"🚪 {environment}",
        party=party,
        player_first=True,
    )
    if family_id == BERCO_LAIR_ID:
        configure_matriarch_lair(state)
    elif family_id == ARCONTE_LAIR_ID:
        configure_archon_lair(state)
    elif family_id == MATRIZ_LAIR_ID:
        configure_matrix_lair(state)
    elif family_id == COLOSSO_LAIR_ID:
        configure_colossus_lair(state)
    elif family_id == REGENCIA_LAIR_ID:
        configure_regent_lair(state)
    apply_boss_pressure(state, family_id, initial_group_size)
    state.configuration_snapshot = (state.configuration_snapshot or {}) | {
        "dungeon": {
            "family_id": family_id,
            "ordinal": 1,
            "seed": run_seed,
            "initial_group_size": initial_group_size,
        }
    }
    return state
