"""P30 encounter rules for the Colosso Cinéreo and its structural Escoras."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from asterion.domain.combat import Combat, CombatDamageAura, CombatPhaseTrigger, Fighter
from asterion.domain.combat_math import CombatStats, enemy_stats, game_ceil
from asterion.domain.road import ARCHETYPE, CATEGORY

D = Decimal

COLOSSUS_ID = "boss.altos.colosso_cinereo"
ESCORA_KEYS = ("escora_a", "escora_b", "escora_c")
ESCORA_IDS = tuple(f"encounter_element.altos.colosso.{key}" for key in ESCORA_KEYS)

# Virada única do covil da História (Ato 5); o texto está em ``boss_phase_texts``.
COLOSSUS_LAIR_PHASE_II = "altos.colosso.lair.ii"
COLOSSUS_LAIR_PHASE_II_AT = D("0.50")
# Só no covil (a fonte diz 25% da vida de um Comum e 4% por Escora): com aqueles valores,
# gastar vezes derrubando as Escoras fazia perder mais do que ignorá-las.
COLOSSUS_LAIR_ESCORA_HP = D("0.10")  # fração da vida de um Comum Nv.50
COLOSSUS_LAIR_ESCORA_REDUCTION = D("0.12")  # dano a menos no Colosso por Escora de pé


def _add_escoras(
    combat: Combat,
    hp_fraction: Decimal,
    reduction: Decimal,
    *,
    round_hp: bool = False,
) -> None:
    """As 3 Escoras, escondidas até a virada, e a proteção que dão ao Colosso."""
    reference = enemy_stats(50, CATEGORY["common"], ARCHETYPE["balanced"])
    hp = reference.hp * hp_fraction
    for key, element_id, suffix in zip(ESCORA_KEYS, ESCORA_IDS, ("A", "B", "C"), strict=True):
        combat.fighters[key] = Fighter(
            id=element_id,
            name=f"Escora de Sustentação {suffix}",
            level=50,
            stats=CombatStats(
                hp=game_ceil(hp) if round_hp else hp,
                attack=D(0),
                defense=reference.defense * D("0.80"),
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
            aura_id="colosso.escoras.sustentacao",
            source_fighter_keys=ESCORA_KEYS,
            target_fighter_keys=("enemy",),
            reduction_per_source=reduction,
        ),
    )


def configure_colossus_lair(combat: Combat) -> Combat:
    """Covil do Ato 5: duas fases, virada única; a Fase II junta as Fases II e III da fonte.

    Os golpes vêm de ``road`` (já com o corte dos kits) e rodam em rodízio, na ordem da fonte.
    Não muda o modo da luta, como nos outros covis.
    """
    _add_escoras(
        combat, COLOSSUS_LAIR_ESCORA_HP, COLOSSUS_LAIR_ESCORA_REDUCTION, round_hp=True
    )
    actions = combat.enemy_actions
    actions["marca_carga"] = replace(
        actions["marca_carga"],
        effect_id="marca_carga",
        skip_if_target_effect_active="marca_carga",
    )
    actions["placa_sustentacao"] = replace(
        actions["placa_sustentacao"],
        self_barrier_hp_fraction=D("0.08"),
        self_barrier_duration=-1,
        skip_if_barrier_active=True,
        max_uses_per_combat=2,
        target_mode="self",
    )
    actions["varredura_contrapeso"] = replace(
        actions["varredura_contrapeso"], target_mode="all_opponents", phase_ids=("II",)
    )
    actions["carga_distribuida"] = replace(
        actions["carga_distribuida"],
        target_mode="all_opponents",
        phase_ids=("II",),
        skip_if_actor_last_action=("carga_distribuida",),
    )
    combat.phase_triggers = (
        CombatPhaseTrigger(
            COLOSSUS_LAIR_PHASE_II,
            "enemy",
            COLOSSUS_LAIR_PHASE_II_AT,
            activate_fighter_keys=ESCORA_KEYS,
            phase_id="II",
        ),
    )
    combat.phase_id = "I"
    return combat


def configure_colossus_encounter(combat: Combat) -> Combat:
    """Attach the source-defined phase machine and non-economic encounter elements."""
    _add_escoras(combat, D("0.25"), D("0.04"))
    combat.phase_id = "phase_i"
    combat.phase_triggers = (
        CombatPhaseTrigger(
            trigger_id="colosso.phase_ii",
            source_fighter_key="enemy",
            hp_fraction_at_most=D("0.70"),
            activate_fighter_keys=ESCORA_KEYS,
            phase_id="phase_ii",
        ),
        CombatPhaseTrigger(
            trigger_id="colosso.phase_iii",
            source_fighter_key="enemy",
            hp_fraction_at_most=D("0.35"),
            phase_id="phase_iii",
            consume_active_fighter_keys=ESCORA_KEYS,
            barrier_source_per_active_fighter_fraction=D("0.03"),
        ),
    )

    actions = combat.enemy_actions
    actions["marca_carga"] = replace(
        actions["marca_carga"],
        effect_id="marca_carga",
        skip_if_target_effect_active="marca_carga",
        phase_ids=("phase_i", "phase_ii", "phase_iii"),
    )
    actions["placa_sustentacao"] = replace(
        actions["placa_sustentacao"],
        self_barrier_hp_fraction=D("0.08"),
        self_barrier_duration=-1,
        skip_if_barrier_active=True,
        max_uses_per_combat=2,
        target_mode="self",
        phase_ids=("phase_i", "phase_ii"),
    )
    actions["varredura_contrapeso"] = replace(
        actions["varredura_contrapeso"],
        target_mode="all_opponents",
        phase_ids=("phase_ii", "phase_iii"),
    )
    actions["carga_distribuida"] = replace(
        actions["carga_distribuida"],
        target_mode="all_opponents",
        phase_ids=("phase_iii",),
        skip_if_actor_last_action=("carga_distribuida",),
    )
    combat.party_mode = True
    combat.manual_sides = ("player",)
    return combat
