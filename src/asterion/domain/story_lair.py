"""Covis da história em 6 atos: a luta única contra o chefe do ato.

O chefe usa os atributos canônicos de Chefe de Campanha e a escala de Grupo do GDD v1.8.0
(linha 4349: HP ×1/1,55/2,10/2,65 e ATQ ×1/1,04/1,08/1,12). Nenhum número novo.
"""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from asterion.domain.combat import Combat
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import (
    VIGIA_PARTIDO,
    CreatureCombatantSpec,
    PlayerCombatantSpec,
    create_creature_party_combat,
)

CAMARA_LAIR_ID = "story.tdo.camara_poente"
LAIR_ACT = {CAMARA_LAIR_ID: 1}
_LAIR_BOSS = {CAMARA_LAIR_ID: (VIGIA_PARTIDO, 10)}


def is_lair(family_id: str | None) -> bool:
    return family_id in LAIR_ACT


def lair_encounter_specs(
    family_id: str, initial_group_size: int
) -> tuple[CreatureCombatantSpec, ...]:
    boss, level = _LAIR_BOSS[family_id]
    return (
        CreatureCombatantSpec(
            boss, level, "enemy", campaign_boss_group_size=initial_group_size
        ),
    )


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
    state.configuration_snapshot = (state.configuration_snapshot or {}) | {
        "dungeon": {
            "family_id": family_id,
            "difficulty": "stable",
            "ordinal": 1,
            "seed": run_seed,
            "initial_group_size": initial_group_size,
        }
    }
    return state
