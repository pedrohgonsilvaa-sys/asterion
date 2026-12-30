"""Canonical P12 Matriarch combat content on the shared combat engine."""

from __future__ import annotations

from decimal import Decimal

from asterion.domain.combat import (
    Action,
    Combat,
    CombatDamageAura,
    CombatPhaseTrigger,
    Fighter,
)
from asterion.domain.combat_math import CombatStats
from asterion.domain.road import Creature, road_enemy_stats
from asterion.domain.rounding import game_ceil

D = Decimal

CONNECTION_KEYS = (
    "connection_a",
    "connection_b",
    "connection_c",
)
CONNECTION_AURA_ID = "matriarca.connections"
PHASE_II_ID = "matriarca.phase.ii"
PHASE_III_ID = "matriarca.phase.iii"

# Covil da História (Ato 2): duas fases, decisão do Pedro. A fonte Vales §14 tem três; aqui a
# II e a III viram uma só.
LAIR_PHASE_II_ID = "matriarca.lair.ii"
LAIR_PHASE_II_AT = D("0.50")
# Só no covil, calibrado em 2026-12-25 (a fonte diz 4% por Conexão e 30% da vida de um Comum):
# com aqueles valores, gastar vezes quebrando as Conexões fazia perder mais do que ignorá-las.
LAIR_CONNECTION_REDUCTION = D("0.08")  # por Conexão viva
LAIR_CONNECTION_HP = D("0.10")  # fração da vida de um Comum Nv. 20: cai em um golpe


def configure_matriarch_combat(combat: Combat, *, shared: bool) -> Combat:
    """Install phase actions and dormant targetable connections on a boss fight."""
    boss_key = "enemy"
    combat.phase_id = "I"
    combat.party_mode = True
    if not shared:
        combat.manual_sides = ("player",)

    combat.enemy_actions.update(
        {
            "varredura_raizes": Action(
                "varredura_raizes",
                "Varredura das Raízes",
                D("0.80"),
                cooldown=3,
                target_mode="all_opponents",
                phase_ids=("II", "III"),
            ),
            "abraco_berco": Action(
                "abraco_berco",
                "Abraço do Berço",
                D(0),
                cooldown=5,
                self_barrier_hp_fraction=D("0.08"),
                self_barrier_duration=2,
                skip_if_barrier_active=True,
                max_uses_per_combat=2,
                phase_ids=("II",),
            ),
            "estrangulamento_vale": Action(
                "estrangulamento_vale",
                "Estrangulamento do Vale",
                D("1.80"),
                prepared=True,
                cooldown=5,
                phase_ids=("III",),
            ),
        }
    )
    combat.enemy_actions["raiz_constritiva"] = Action(
        "raiz_constritiva",
        "Raiz Constritiva",
        D("0.90"),
        attack_debuff=D("0.10"),
        duration=2,
        cooldown=3,
        effect_stat="agility",
        effect_id="raiz_constritiva",
        skip_if_target_effect_active="raiz_constritiva",
    )
    combat.enemy_actions["seiva_corrompida"] = Action(
        "seiva_corrompida",
        "Seiva Corrompida",
        D("0.80"),
        cooldown=3,
        native_dot_kind="poison",
        native_dot_stacks=1,
        skip_if_target_dot_at_cap="poison",
    )
    combat.enemy_actions["chicote_radicular"] = Action(
        "chicote_radicular",
        "Chicote Radicular",
        D("1.30"),
        cooldown=3,
    )
    combat.ai_cycles[boss_key] = (
        "golpe_matriarca",
        "raiz_constritiva",
        "seiva_corrompida",
        "chicote_radicular",
        "varredura_raizes",
        "abraco_berco",
        "estrangulamento_vale",
    )
    combat.ai_priorities[boss_key] = (
        "estrangulamento_vale",
        "abraco_berco",
        "varredura_raizes",
        "raiz_constritiva",
        "seiva_corrompida",
        "chicote_radicular",
        "golpe_matriarca",
    )
    combat.ai_cycle = combat.ai_cycles[boss_key]
    combat.ai_priority = combat.ai_priorities[boss_key]

    common = Creature("common_reference", "Comum", "common", "balanced", 20, 20, 0, (), ())
    common_stats = road_enemy_stats(common, 20)
    labels = (
        "Conexão Radicular A",
        "Conexão Radicular B",
        "Conexão Radicular C",
    )
    for key, label in zip(CONNECTION_KEYS, labels, strict=True):
        stats = CombatStats(
            game_ceil(common_stats.hp * D("0.30")),
            D(0),
            common_stats.defense * D("0.90"),
            D(0),
        )
        combat.fighters[key] = Fighter(
            id=key,
            name=label,
            level=20,
            stats=stats,
            hp=D(0),
            side="enemy",
            takes_turn=False,
            defeat_on_zero=False,
            required_for_victory=False,
        )
    combat.damage_auras = (
        CombatDamageAura(
            CONNECTION_AURA_ID,
            CONNECTION_KEYS,
            (boss_key,),
            D("0.04"),
        ),
    )
    combat.phase_triggers = (
        CombatPhaseTrigger(
            PHASE_II_ID,
            boss_key,
            D("0.70"),
            activate_fighter_keys=CONNECTION_KEYS,
            phase_id="II",
        ),
        CombatPhaseTrigger(
            PHASE_III_ID,
            boss_key,
            D("0.35"),
            phase_id="III",
        ),
    )
    return combat


def configure_matriarch_lair(combat: Combat) -> Combat:
    """Fase II do Berço: três Conexões viram alvo e a Matriarca ganha três golpes.

    A Fase I é o kit de ``road.VDE_MATRIARCH``, sem alteração. Os golpes novos usam os valores
    da fonte Vales §14 com o mesmo corte do kit (×0,52, commit 62b7d154). Não muda o modo da
    luta: o solo continua como nas outras lutas com vários alvos.
    """
    boss_key = "enemy"
    added = (
        Action(
            "estrangulamento_vale",
            "Estrangulamento do Vale",
            D("0.94"),
            prepared=True,
            cooldown=5,
            phase_ids=("II",),
        ),
        Action(
            "abraco_berco",
            "Abraço do Berço",
            D(0),
            cooldown=5,
            self_barrier_hp_fraction=D("0.08"),
            self_barrier_duration=2,
            skip_if_barrier_active=True,
            max_uses_per_combat=2,
            phase_ids=("II",),
        ),
        Action(
            "varredura_raizes",
            "Varredura das Raízes",
            D("0.42"),
            cooldown=3,
            target_mode="all_opponents",
            phase_ids=("II",),
        ),
    )
    ids = tuple(action.id for action in added)
    combat.enemy_actions.update({action.id: action for action in added})
    priority = combat.ai_priorities.get(boss_key, combat.ai_priority)
    cycle = combat.ai_cycles.get(boss_key, combat.ai_cycle)
    combat.ai_priorities[boss_key] = (*ids, *priority)
    combat.ai_cycles[boss_key] = (*cycle, *ids)
    combat.ai_priority = combat.ai_priorities[boss_key]
    combat.ai_cycle = combat.ai_cycles[boss_key]

    common = Creature("common_reference", "Comum", "common", "balanced", 20, 20, 0, (), ())
    stats = road_enemy_stats(common, 20)
    # A vida não cresce com o grupo: cada Conexão custa uma ação, e o grupo tem mais ações.
    hp = game_ceil(stats.hp * LAIR_CONNECTION_HP)
    for key, letter in zip(CONNECTION_KEYS, "ABC", strict=True):
        combat.fighters[key] = Fighter(
            id=key,
            name=f"Conexão Radicular {letter}",
            level=20,
            stats=CombatStats(hp, D(0), stats.defense * D("0.90"), D(0)),
            hp=D(0),
            side="enemy",
            takes_turn=False,
            defeat_on_zero=False,
            required_for_victory=False,
            encounter_hidden=True,
        )
    combat.damage_auras = (
        *combat.damage_auras,
        CombatDamageAura(
            CONNECTION_AURA_ID, CONNECTION_KEYS, (boss_key,), LAIR_CONNECTION_REDUCTION
        ),
    )
    combat.phase_triggers = (
        *combat.phase_triggers,
        CombatPhaseTrigger(
            LAIR_PHASE_II_ID,
            boss_key,
            LAIR_PHASE_II_AT,
            activate_fighter_keys=CONNECTION_KEYS,
            phase_id="II",
        ),
    )
    return combat


def matriarch_phase_evidence(combat: Combat) -> tuple[str, ...]:
    evidence: set[str] = set()
    if PHASE_II_ID in combat.phase_triggered_ids:
        evidence.add("phase:a_rede")
        evidence.add("mechanic:conexoes_radicular_observadas")
    if PHASE_III_ID in combat.phase_triggered_ids:
        evidence.add("phase:aquilo_que_permanece")
    if any(
        event.actor_entity_id == "enemy"
        and event.action.removeprefix("prepare:") == "abraco_berco"
        for event in combat.events
    ):
        evidence.add("action:abraco_do_berco")
    if any(
        event.actor_entity_id == "enemy"
        and event.action.removeprefix("prepare:") == "estrangulamento_vale"
        for event in combat.events
    ):
        evidence.add("action:estrangulamento_do_vale")
    return tuple(sorted(evidence))
