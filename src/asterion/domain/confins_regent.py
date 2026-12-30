"""P36 encounter phases and the Regente's two non-economic record anchors."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from asterion.domain.combat import Combat, CombatDamageAura, CombatPhaseTrigger, Fighter
from asterion.domain.combat_math import CombatStats, enemy_stats, game_ceil
from asterion.domain.road import ARCHETYPE, CATEGORY

D = Decimal

# Virada única do covil da História (Ato 6); o texto está em ``boss_phase_texts``.
REGENT_LAIR_PHASE_II = "confins.regent.lair.ii"
REGENT_LAIR_PHASE_II_AT = D("0.50")
# Só no covil (a fonte diz 25% da vida de um Comum e 5% por Âncora): já com 10% e 12%, o
# jogador sozinho vencia mais ignorando as Âncoras do que derrubando.
REGENT_LAIR_ANCHOR_HP = D("0.10")  # fração da vida de um Comum Nv.60
REGENT_LAIR_ANCHOR_REDUCTION = D("0.18")  # dano a menos no Regente por Âncora de pé
# Valores da fonte Confins §16.1 com o corte de ×0,78 dos outros covis: em ``road`` o kit do
# Regente ainda está cheio.
REGENT_LAIR_COEFFICIENTS = {
    "ordem_sobreposta": D("0.78"),  # fonte 1,00
    "marca_divergencia": D("0.70"),  # fonte 0,90
    "leitura_duas_ordens": D("0.62"),  # fonte 0,80
    "ancoragem_conflito": D("1.01"),  # fonte 1,30
    "desfecho_ultima_ordem": D("1.44"),  # fonte 1,85
}

REGENT_ID = "boss.confins.regente_fraturado"
ANCHOR_KEYS = ("record_anchor_a", "record_anchor_b")
ANCHOR_IDS = (
    "encounter_element.confins.regente.ancora_registro_a",
    "encounter_element.confins.regente.ancora_registro_b",
)


def configure_regent_lair(combat: Combat) -> Combat:
    """Covil do Ato 6: duas fases, virada única; a Fase II junta as Fases II e III da fonte.

    Os golpes rodam em rodízio, na ordem da fonte. Sem a Barreira por Âncora restante (era da
    Fase III). Não muda o modo da luta, como nos outros covis.
    """
    reference = enemy_stats(60, CATEGORY["common"], ARCHETYPE["balanced"])
    for key, element_id, label in zip(ANCHOR_KEYS, ANCHOR_IDS, ("A", "B"), strict=True):
        combat.fighters[key] = Fighter(
            id=element_id,
            name=f"Âncora de Registro {label}",
            level=60,
            stats=CombatStats(
                hp=game_ceil(reference.hp * REGENT_LAIR_ANCHOR_HP),
                attack=D(0),
                defense=reference.defense,
                agility=D(0),
                per=D(0),
                crit=D(0),
                evasion=D(0),
                block=D(0),
            ),
            hp=D(0),
            side="enemy",
            takes_turn=False,
            defeat_on_zero=False,
            required_for_victory=False,
            encounter_hidden=True,
        )
    combat.damage_auras = (
        CombatDamageAura(
            aura_id="confins.regent.record_anchors",
            source_fighter_keys=ANCHOR_KEYS,
            target_fighter_keys=("enemy",),
            reduction_per_source=REGENT_LAIR_ANCHOR_REDUCTION,
        ),
    )

    actions = combat.enemy_actions
    for action_id, coefficient in REGENT_LAIR_COEFFICIENTS.items():
        actions[action_id] = replace(actions[action_id], coefficient=coefficient)
    actions["selo_continuidade"] = replace(
        actions["selo_continuidade"],
        self_barrier_hp_fraction=D("0.08"),
        self_barrier_duration=-1,
        skip_if_barrier_active=True,
        max_uses_per_combat=2,
        target_mode="self",
    )
    actions["marca_divergencia"] = replace(
        actions["marca_divergencia"],
        effect_id="marca_divergencia",
        skip_if_target_effect_active="marca_divergencia",
    )
    actions["leitura_duas_ordens"] = replace(
        actions["leitura_duas_ordens"], target_mode="all_opponents", phase_ids=("II",)
    )
    actions["desfecho_ultima_ordem"] = replace(
        actions["desfecho_ultima_ordem"], prepared=True, phase_ids=("II",)
    )
    cycle = (
        "ordem_sobreposta",
        "selo_continuidade",
        "marca_divergencia",
        "leitura_duas_ordens",
        "ancoragem_conflito",
        "desfecho_ultima_ordem",
    )
    combat.ai_cycles = {**combat.ai_cycles, "enemy": cycle}
    combat.ai_priorities = {**combat.ai_priorities, "enemy": ()}
    combat.ai_cycle = cycle
    combat.ai_priority = ()
    combat.phase_triggers = (
        CombatPhaseTrigger(
            REGENT_LAIR_PHASE_II,
            "enemy",
            REGENT_LAIR_PHASE_II_AT,
            activate_fighter_keys=ANCHOR_KEYS,
            phase_id="II",
        ),
    )
    combat.phase_id = "I"
    return combat


def configure_regent_encounter(combat: Combat) -> Combat:
    """Attach the source-defined phases and passive, non-rewarding objects."""
    reference = enemy_stats(60, CATEGORY["common"], ARCHETYPE["balanced"])
    for key, element_id, label in zip(
        ANCHOR_KEYS, ANCHOR_IDS, ("A", "B"), strict=True
    ):
        combat.fighters[key] = Fighter(
            id=element_id,
            name=f"Âncora de Registro {label}",
            level=60,
            stats=CombatStats(
                hp=game_ceil(reference.hp * D("0.25")),
                attack=D(0),
                defense=reference.defense,
                agility=D(0),
                per=D(0),
                crit=D(0),
                evasion=D(0),
                block=D(0),
            ),
            hp=D(0),
            side="enemy",
            takes_turn=False,
            defeat_on_zero=False,
            required_for_victory=False,
            encounter_hidden=True,
        )

    actions = combat.enemy_actions
    actions["selo_continuidade"] = replace(
        actions["selo_continuidade"],
        cooldown=4,
        max_uses_per_combat=2,
        self_barrier_hp_fraction=D("0.08"),
        self_barrier_duration=-1,
        skip_if_barrier_active=True,
        target_mode="self",
        phase_ids=("I", "II", "III"),
    )
    actions["marca_divergencia"] = replace(
        actions["marca_divergencia"],
        cooldown=3,
        attack_debuff=D("0.12"),
        duration=2,
        effect_stat="defense",
        effect_id="marca_divergencia",
        skip_if_target_effect_active="marca_divergencia",
        phase_ids=("I", "II", "III"),
    )
    actions["leitura_duas_ordens"] = replace(
        actions["leitura_duas_ordens"],
        cooldown=3,
        target_mode="all_opponents",
        phase_ids=("II", "III"),
    )
    actions["ancoragem_conflito"] = replace(
        actions["ancoragem_conflito"],
        cooldown=3,
        phase_ids=("I", "II", "III"),
    )
    actions["desfecho_ultima_ordem"] = replace(
        actions["desfecho_ultima_ordem"],
        cooldown=5,
        prepared=True,
        phase_ids=("III",),
    )
    actions["ordem_sobreposta"] = replace(
        actions["ordem_sobreposta"], phase_ids=("I", "II", "III")
    )

    combat.damage_auras = (
        *combat.damage_auras,
        CombatDamageAura(
            aura_id="confins.regent.record_anchors",
            source_fighter_keys=ANCHOR_KEYS,
            target_fighter_keys=("enemy",),
            reduction_per_source=D("0.05"),
        ),
    )
    combat.phase_id = "I"
    combat.phase_triggers = (
        *combat.phase_triggers,
        CombatPhaseTrigger(
            trigger_id="confins.regent.phase.ii",
            source_fighter_key="enemy",
            hp_fraction_at_most=D("0.70"),
            activate_fighter_keys=ANCHOR_KEYS,
            phase_id="II",
            resolution_id="referencias_incompativeis",
        ),
        CombatPhaseTrigger(
            trigger_id="confins.regent.phase.iii",
            source_fighter_key="enemy",
            hp_fraction_at_most=D("0.35"),
            phase_id="III",
            resolution_id="protocolo_que_nao_pode_concluir",
            consume_active_fighter_keys=ANCHOR_KEYS,
            barrier_source_per_active_fighter_fraction=D("0.05"),
        ),
    )
    combat.ai_priorities["enemy"] = (
        "selo_continuidade",
        "marca_divergencia",
        "desfecho_ultima_ordem",
        "leitura_duas_ordens",
        "ancoragem_conflito",
        "ordem_sobreposta",
    )
    combat.ai_priority = combat.ai_priorities["enemy"]
    combat.party_mode = True
    combat.manual_sides = ("player",)
    return combat
