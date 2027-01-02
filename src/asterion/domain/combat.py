"""Reusable deterministic duel engine. Inputs and outputs are pure domain snapshots."""

from copy import deepcopy
from dataclasses import InitVar, dataclass, field, replace
from decimal import ROUND_HALF_UP, Decimal, localcontext
from typing import Any
from uuid import UUID

from asterion.domain import content_sets, turn_clock
from asterion.domain import item_passives as passives
from asterion.domain import mission_effects as missions
from asterion.domain import special_components as components
from asterion.domain.balance import (
    PVP_BARRIER_RATE,
    PVP_DAMAGE_SPREAD,
    PVP_HEALING_RATE,
    PVP_RUNICO_BARRIER_RATE,
    agility_damage,
    contra_ataque_bonus,
    defend_reduction,
    pvp_comeback,
    pvp_damage,
    pvpve_damage,
)
from asterion.domain.class_resources import (
    BRECHA_BONUS_BASE,
    BRECHA_BONUS_CARRASCO,
    BRECHA_BONUS_SABOTADOR,
    BRECHA_DURATION,
    LUMINAR_BONUS_BASE,
    LUMINAR_BONUS_MAJOR,
    LUMINAR_BONUS_MINOR,
    LUMINAR_DURATION,
    MIRA_ATIRADOR_CRIT,
    MIRA_ATIRADOR_PER_PER_STACK,
    MIRA_BONUS_BASE,
    MIRA_DURATION,
    MIRA_MAX_ATIRADOR,
    MIRA_MAX_BASE,
    MIRA_MAX_RASTREADOR,
    MIRA_RASTREADOR_TARGETS,
    OPORTUNISMO_BONUS,
    OPORTUNISMO_BONUS_AMPLIADO,
    PRESSAGIO_BONUS_AGOUREIRO,
    PRESSAGIO_BONUS_BASE,
    PRESSAGIO_DURATION,
    RETALIATION_BONUS_BASE,
    RETALIATION_DURATION,
    TRAMA_BONUS_BASE,
    TRAMA_BONUS_MAJOR,
    TRAMA_BONUS_MINOR,
    TRAMA_DURATION,
)
from asterion.domain.combat_math import (
    CURRENT_MECHANICS_COMBAT_RULESETS,
    PRECISION,
    CombatRng,
    CombatStats,
    chance_from_percentage_points,
    combine_active_mitigation,
    direct_damage,
    dot_damage,
    stable_priority,
)
from asterion.domain.consumables import (
    BLINDING_ASH_ATTACK,
    BOMB_COEFFICIENT,
    BOMB_STACKS,
    BOSS_THROWN_FACTOR,
    CLEANSE_FAMILIES,
    DUEL_GUARD,
    ENEMY_FAMILIES,
    GAG_TURNS,
    GUARD_BREAK_DEFENSE,
    HEAL_BY_GRADE,
    HUNT_OIL_BONUS,
    LAST_BREATH_BELOW,
    MIXTURE_TURNS,
    OIL_HITS,
    PVP_CONSUMABLE_LIMIT,
    ConsumableDefinition,
    ConsumableFamily,
    UseContext,
    definition,
)
from asterion.domain.rounding import game_ceil

D = Decimal
ZERO = D(0)
BLOCK_CAP = D(30)
VOLEIO_ART_ID = "class_art.vigia.voleio"
# Voleio contra um só monstro: 130% do ATQ; no Atirador, que vive de um alvo só, 160%. Entre
# jogadores fica em 130%: com 160%, o Voleio seria obrigatório na Arena.
VOLEIO_ATIRADOR_LONE_POWER = D("1.00")
PERCENT_POINT_STATS = frozenset({"per", "crit", "evasion", "block"})


@dataclass
class Effect:
    id: str
    stat: str
    magnitude: Decimal
    remaining: int
    applied_opportunity: int
    kind: str = "debuff"
    stat_modifier_mode: str = "multiplicative"
    removable: bool = True
    duration_eligible: bool = True
    protected: bool = False
    unremovable: bool = False
    fixed_mechanic: bool = False
    boss_protected: bool = False
    dissipatable: bool | None = None
    resguardo_eligible: bool | None = None
    hard_cc: bool = False
    stackable: bool = False
    stacks: int = 1
    stack_cap: int = 3
    stack_orders: list[int] = field(default_factory=list)
    application_event: str = ""
    instance_id: str = ""


@dataclass
class DotState:
    kind: str
    stacks: int
    remaining: int
    snapshot_attack: Decimal
    source: str
    stack_snapshots: list[Decimal] = field(default_factory=list)
    removable: bool = True
    protected: bool = False
    unremovable: bool = False
    fixed_mechanic: bool = False
    boss_protected: bool = False
    resguardo_eligible: bool | None = None
    application_event: str = ""
    instance_id: str = ""
    stack_cap: int = 3


@dataclass(frozen=True)
class ActionEffect:
    """Additional deterministic effect applied by a single committed action."""

    id: str
    stat: str
    magnitude: Decimal
    duration: int
    kind: str = "buff"
    stat_modifier_mode: str = "multiplicative"
    removable: bool = True
    unremovable: bool = False
    fixed_mechanic: bool = False
    hard_cc: bool = False


@dataclass(frozen=True)
class ActionEffectRemoval:
    """One explicit Purification/Dispel component of an active action.

    The component resolves after the action's ordinary damage/status/healing/
    barrier effects. Target and effect selection are validated before commit;
    the component itself never owns a separate action, RNG roll, or cooldown.
    """

    kind: str
    count: int = 1
    trigger: str = "action"
    scope: str = "per_action"
    selection_required: bool = True
    resolution_order: str = "after_primary"

    def __post_init__(self) -> None:
        if self.kind not in {"purification", "dispel"}:
            raise ValueError("Action effect removal must be Purification or Dispel.")
        if self.count < 1:
            raise ValueError("Action effect removal count must be positive.")
        if self.trigger not in {"action", "successful_direct_hit"}:
            raise ValueError("Action effect removal trigger is invalid.")
        if self.scope not in {"per_action", "per_target"}:
            raise ValueError("Action effect removal scope is invalid.")
        if self.resolution_order != "after_primary":
            raise ValueError("Action effect removal resolution order is invalid.")


_CLASS_RESOURCE_IDS = frozenset(
    {
        "retaliation",
        "aim",
        "trama",
        "omen_offensive",
        "omen_defensive",
        "luminar_state",
    }
)


@dataclass(frozen=True)
class ActionResourceUse:
    """Declarative snapshot requirement and consumption for an internal class resource.

    Class resources remain owned by their existing state machines. This metadata
    only states when an action needs a resource and when its committed use is
    paid; it does not turn the resource into a normal removable combat effect.
    """

    resource: str
    minimum: int = 1
    consume: int = 0
    consume_at: str = "never"
    target_selector: str = "actor"
    consumption_scope: str = "per_action"
    required: bool = False
    state_kind: str | None = None

    def __post_init__(self) -> None:
        if self.resource not in _CLASS_RESOURCE_IDS:
            raise ValueError("Action resource use references an unknown class resource.")
        if self.minimum < 1 or self.consume < 0:
            raise ValueError("Action resource quantities must be valid positive counts.")
        if self.consume > 0 and self.consume_at not in {"commit", "after_resolution"}:
            raise ValueError("Consumed action resources need a valid consumption phase.")
        if self.consume == 0 and self.consume_at != "never":
            raise ValueError("Non-consuming action resources must use the never phase.")
        if self.target_selector not in {"actor", "primary_target", "each_target"}:
            raise ValueError("Action resource target selector is invalid.")
        if self.consumption_scope not in {"per_action", "per_target"}:
            raise ValueError("Action resource consumption scope is invalid.")
        actor_resources = {"retaliation", "trama", "luminar_state"}
        if self.resource in actor_resources and self.target_selector != "actor":
            raise ValueError("This class resource belongs to the acting character.")
        if self.resource in {"aim", "omen_offensive", "omen_defensive"} and (
            self.target_selector == "actor"
        ):
            raise ValueError("This class resource is associated with a target.")
        if self.resource != "luminar_state" and self.state_kind is not None:
            raise ValueError("Only a Luminar state may declare its state kind.")
        if self.state_kind not in {None, "fulgor", "julgamento"}:
            raise ValueError("Luminar resource state kind is invalid.")
        if self.resource == "luminar_state" and self.state_kind is None:
            raise ValueError("Luminar resource use must identify Fulgor or Julgamento.")
        if self.resource != "aim" and max(self.minimum, self.consume) > 1:
            raise ValueError("This class resource has at most one consumable instance.")
        if self.consume_at == "after_resolution" and self.resource != "aim":
            raise ValueError("Only target-linked Mira may be consumed after resolution.")
        if (
            self.consume > 0
            and self.target_selector == "each_target"
            and self.consumption_scope != "per_target"
        ):
            raise ValueError(
                "AoE resource consumption must declare per-target scope explicitly."
            )


@dataclass(frozen=True)
class ActionCondition:
    """A condition read from the immutable beginning-of-action snapshot."""

    kind: str
    threshold: Decimal = ZERO
    resource: str | None = None
    minimum: int = 1
    state_kind: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in {
            "actor_hp_fraction_below",
            "target_hp_fraction_at_most",
            "target_has_normal_negative_effect",
            "target_has_normal_debuff",
            "target_distinct_normal_negative_effects_at_least",
            "class_resource_at_least",
        }:
            raise ValueError("Action condition kind is unsupported.")
        if self.kind in {"actor_hp_fraction_below", "target_hp_fraction_at_most"}:
            if not ZERO <= self.threshold <= D(1):
                raise ValueError("Action HP condition threshold must be between zero and one.")
        if self.kind == "class_resource_at_least":
            if self.resource not in _CLASS_RESOURCE_IDS or self.minimum < 1:
                raise ValueError("Action class-resource condition is invalid.")
        elif self.resource is not None or self.state_kind is not None:
            raise ValueError("Only a class-resource condition accepts resource metadata.")
        if (
            self.kind == "target_distinct_normal_negative_effects_at_least"
            and self.minimum < 1
        ):
            raise ValueError("Distinct negative-effect conditions need a positive count.")
        if self.resource != "luminar_state" and self.state_kind is not None:
            raise ValueError("Only a Luminar condition may specify its state kind.")
        if self.state_kind not in {None, "fulgor", "julgamento"}:
            raise ValueError("Luminar condition state kind is invalid.")
        if self.resource == "luminar_state" and self.state_kind is None:
            raise ValueError("Luminar condition must identify Fulgor or Julgamento.")
        if self.resource is not None and self.resource != "aim" and self.minimum > 1:
            raise ValueError("This class resource has at most one instance.")


@dataclass(frozen=True)
class ActionConditionalModifier:
    """One typed modifier activated by a snapshot condition."""

    id: str
    condition: ActionCondition
    component: str
    magnitude: Decimal
    operation: str = "add"
    target_scope: str = "per_target"
    evaluation_scope: str = "per_target"

    def __post_init__(self) -> None:
        if not self.id or not isinstance(self.condition, ActionCondition):
            raise ValueError("Conditional action modifiers need an id and typed condition.")
        if self.component not in {
            "damage_power",
            "healing_power",
            "barrier_power",
            "attack_debuff",
            "final_damage_bonus",
            "precision_bonus",
            "crit_bonus",
        }:
            raise ValueError("Conditional action modifier component is unsupported.")
        if self.operation not in {"add", "multiply"}:
            raise ValueError("Conditional action modifier operation is unsupported.")
        if self.operation == "multiply" and self.component not in {
            "damage_power",
            "healing_power",
            "barrier_power",
        }:
            raise ValueError("Multiplication is only valid for power components.")
        if self.target_scope not in {"per_target", "primary_target"}:
            raise ValueError("Conditional action modifier target scope is invalid.")
        if self.evaluation_scope not in {"per_action", "per_target"}:
            raise ValueError("Conditional action modifier evaluation scope is invalid.")


@dataclass(frozen=True)
class Action:
    id: str
    name: str
    coefficient: Decimal
    blocked_opportunities: int = 0
    attack_debuff: Decimal = D(0)
    duration: int = 0
    native_dot_kind: str | None = None
    native_dot_stacks: int = 0
    prepared: bool | None = None
    # Explicit canonical cooldowns coexist with the legacy blocked-opportunity
    # encoding so existing combat snapshots keep their exact timing.
    cooldown: int | None = None
    effect_stat: str | None = None
    per_bonus_if_target_poisoned: Decimal = D(0)
    self_barrier_coefficient: Decimal = D(0)
    self_barrier_duration: int = 0
    skip_if_barrier_active: bool = False
    effect_id: str | None = None
    self_effect_stat: str | None = None
    self_effect_magnitude: Decimal = ZERO
    self_effect_duration: int = 0
    self_effect_id: str | None = None
    self_effect_kind: str = "debuff"
    self_effect_modifier_mode: str = "multiplicative"
    target_mode: str = "opponent"
    heal_coefficient: Decimal = ZERO
    target_barrier_coefficient: Decimal = ZERO
    target_barrier_duration: int = 0
    next_direct_crit_bonus: Decimal = ZERO
    next_direct_crit_duration: int = 0
    next_direct_crit_effect_id: str | None = None
    crit_bonus_if_target_debuffed: Decimal = ZERO
    hit_count: int = 1
    # Arte em área contra um inimigo só: bônus de potência (contra vários, o valor normal).
    lone_target_power: Decimal = ZERO
    self_effects: tuple[ActionEffect, ...] = ()
    self_state_tags_after: tuple[str, ...] | None = None
    effect_trigger_scope: str = "per_target"
    prepares_chain: str | None = None
    consumes_chain: str | None = None
    chain_power_bonus: Decimal = ZERO
    chain_power_bonus_damage: Decimal | None = None
    chain_power_bonus_healing: Decimal | None = None
    chain_power_bonus_barrier: Decimal | None = None
    prepares_chain_duration: int = 2
    self_barrier_debuff_magnitude_reduction: Decimal = ZERO
    target_barrier_debuff_magnitude_reduction: Decimal = ZERO
    target_effects: tuple[ActionEffect, ...] = ()
    manifestation_kind: str | None = None
    enemy_hp_fraction_below: Decimal | None = None
    enemy_hp_fraction_at_most: Decimal | None = None
    max_uses_per_combat: int | None = None
    revive_fighter_keys: tuple[str, ...] = ()
    revive_hp_fraction: Decimal = D("0.50")
    requires_defeated_fighter_keys: tuple[str, ...] = ()
    self_barrier_hp_fraction: Decimal = ZERO
    actor_per_bonus: Decimal = ZERO
    actor_per_bonus_if_target_bleeding: Decimal = ZERO
    actor_per_bonus_if_target_hp_fraction_at_most: Decimal = ZERO
    actor_per_bonus_hp_fraction_threshold: Decimal = D("0.40")
    native_dot_stacks_if_target_poisoned: int = 0
    vampirism_fraction: Decimal = ZERO
    # Optional shared-engine encounter constraints. Empty values preserve the
    # legacy action contract used by existing combat content.
    phase_ids: tuple[str, ...] = ()
    skip_if_target_effect_active: str | None = None
    skip_if_target_dot_at_cap: str | None = None
    vampirism_cap_hp_fraction: Decimal | None = None
    skip_if_self_effect_active: str | None = None
    skip_if_any_self_effect_active: tuple[str, ...] = ()
    skip_if_actor_last_action: tuple[str, ...] = ()
    # The AI only picks this action with at least this many living opponents
    # (an AoE "só com 2+ alvos válidos"). Zero keeps the legacy contract.
    min_living_opponents: int = 0
    ai_priority_after: tuple[str, ...] = ()
    barrier_bound_effect_ids: tuple[str, ...] = ()
    effect_removal: ActionEffectRemoval | None = None
    resource_uses: tuple[ActionResourceUse, ...] = ()
    conditional_modifiers: tuple[ActionConditionalModifier, ...] = ()

    def __post_init__(self) -> None:
        if self.hit_count < 1:
            raise ValueError("An action must resolve at least one hit.")
        if self.chain_power_bonus < ZERO:
            raise ValueError("Action chain power bonus cannot be negative.")
        if not ZERO <= self.vampirism_fraction <= D(1):
            raise ValueError("Action vampirism must be between zero and one.")
        if (
            self.vampirism_cap_hp_fraction is not None
            and not ZERO <= self.vampirism_cap_hp_fraction <= D(1)
        ):
            raise ValueError("Action vampirism HP cap must be between zero and one.")
        if any(
            bonus is not None and bonus < ZERO
            for bonus in (
                self.chain_power_bonus_damage,
                self.chain_power_bonus_healing,
                self.chain_power_bonus_barrier,
            )
        ):
            raise ValueError("Action component chain power bonus cannot be negative.")
        if self.prepares_chain and self.prepares_chain_duration < 1:
            raise ValueError("Prepared action chains require a positive duration.")
        if self.effect_trigger_scope not in {"per_action", "per_hit", "per_target"}:
            raise ValueError("Action effect trigger scope is invalid.")
        if self.effect_removal is not None:
            if not isinstance(self.effect_removal, ActionEffectRemoval):
                raise ValueError("Action effect removal must use its typed component.")
            if (
                self.effect_removal.trigger == "successful_direct_hit"
                and self.coefficient <= ZERO
            ):
                raise ValueError("Direct-hit effect removal requires direct damage.")
        if any(not isinstance(use, ActionResourceUse) for use in self.resource_uses):
            raise ValueError("Action resources must use typed resource-use declarations.")
        if any(
            not isinstance(modifier, ActionConditionalModifier)
            for modifier in self.conditional_modifiers
        ):
            raise ValueError("Conditional action effects must use typed declarations.")
        if (
            self.enemy_hp_fraction_below is not None
            and not ZERO <= self.enemy_hp_fraction_below <= D(1)
        ):
            raise ValueError("Enemy HP phase threshold must be between zero and one.")
        if (
            self.enemy_hp_fraction_at_most is not None
            and not ZERO <= self.enemy_hp_fraction_at_most <= D(1)
        ):
            raise ValueError("Enemy HP phase threshold must be between zero and one.")
        if self.max_uses_per_combat is not None and self.max_uses_per_combat < 1:
            raise ValueError("Combat action use limit must be positive.")
        if self.self_barrier_hp_fraction < ZERO or self.self_barrier_hp_fraction > D(1):
            raise ValueError("HP-based barrier fraction must be between zero and one.")
        if not ZERO < self.revive_hp_fraction <= D(1):
            raise ValueError("Revive HP fraction must be between zero and one.")


@dataclass
class BarrierLayer:
    """One independently expiring barrier source in FIFO absorption order."""

    applier_id: str | None
    effect_definition_id: str | None
    value: Decimal
    remaining: int
    applied_opportunity: int
    debuff_magnitude_reduction: Decimal = ZERO
    source_label: str = ""
    bound_effect_ids: tuple[str, ...] = ()
    legacy: bool = False

    def __post_init__(self) -> None:
        self.value = max(ZERO, D(self.value))
        self.debuff_magnitude_reduction = max(
            ZERO, D(self.debuff_magnitude_reduction)
        )
        self.remaining = int(self.remaining)
        self.applied_opportunity = int(self.applied_opportunity)
        self.bound_effect_ids = tuple(self.bound_effect_ids)
        if not self.legacy and (not self.applier_id or not self.effect_definition_id):
            raise ValueError("A barrier source requires an applier and effect definition.")

    @property
    def identity(self) -> tuple[str | None, str | None] | None:
        if self.legacy:
            return None
        return self.applier_id, self.effect_definition_id


@dataclass
class Fighter:
    id: str
    name: str
    level: int
    stats: CombatStats
    hp: Decimal
    race: str = ""
    character_class: str = ""
    opportunity: int = 0
    defending: bool = False
    last_action: str | None = None
    cooldowns: dict[str, int] = field(default_factory=dict)
    effects: list[Effect] = field(default_factory=list)
    # InitVars preserve construction from callers and scalar snapshots. Runtime
    # access is provided by aggregate compatibility properties installed below.
    barrier: InitVar[Decimal] = D(0)
    barrier_remaining: InitVar[int] = 0
    barrier_applied_opportunity: InitVar[int] = 0
    barrier_source: InitVar[str] = ""
    ward_remaining: int = 0
    ward_charges: int = 0
    ward_applied_opportunity: int = 0
    damage_taken_modifiers: dict[str, Decimal] = field(default_factory=dict)
    next_direct_crit_bonus: Decimal = ZERO
    next_direct_crit_expires_opportunity: int | None = None
    next_direct_crit_effect_id: str = ""
    retaliation_charges: int = 0
    retaliation_remaining: int = 0
    retaliation_applied_opportunity: int = 0
    retaliation_activation_id: str = ""
    retaliation_source_type: str = ""
    retaliation_source_event_id: str = ""
    retaliation_source_actor_id: str = ""
    retaliation_duration_bonus: int = 0
    side: str = ""
    takes_turn: bool = True
    encounter_hidden: bool = False
    defeat_on_zero: bool | None = None
    required_for_victory: bool | None = None
    protection_layers: int = 0
    protection_reduction_per_layer: Decimal = ZERO
    training_state_tags: tuple[str, ...] = ()
    tagged_direct_damage_reductions: dict[str, Decimal] = field(default_factory=dict)
    action_chains: dict[str, dict[str, str]] = field(default_factory=dict)
    barrier_debuff_magnitude_reduction: InitVar[Decimal] = ZERO
    selected_path: str | None = None
    talent_ids: tuple[str, ...] = ()
    mission_effects: tuple[str, ...] = ()
    # Passivas das peças equipadas: ID e valor (``item_passives``).
    passives: dict[str, Decimal] = field(default_factory=dict)
    path_state: dict[str, Any] = field(default_factory=dict)
    action_use_counts: dict[str, int] = field(default_factory=dict)
    barrier_layers: list[BarrierLayer] = field(default_factory=list)
    barrier_cap_fraction: Decimal | None = None
    # Chefe: Quebra-Guarda e Cinza Cegante valem metade nele.
    boss: bool = False
    # Elite: a Runa do Caçador e o Óleo do Caçador valem nele e no Chefe.
    elite: bool = False

    def __post_init__(
        self,
        barrier: Decimal,
        barrier_remaining: int,
        barrier_applied_opportunity: int,
        barrier_source: str,
        barrier_debuff_magnitude_reduction: Decimal,
    ) -> None:
        # Old snapshots had one scalar barrier. Preserve it as an explicitly
        # anonymous legacy layer instead of inventing canonical source IDs.
        if not self.barrier_layers and D(barrier) > ZERO and barrier_remaining != 0:
            self.barrier_layers.append(
                BarrierLayer(
                    applier_id=None,
                    effect_definition_id=None,
                    value=D(barrier),
                    remaining=int(barrier_remaining),
                    applied_opportunity=int(barrier_applied_opportunity),
                    debuff_magnitude_reduction=D(barrier_debuff_magnitude_reduction),
                    source_label=barrier_source,
                    legacy=True,
                )
            )
        self._enforce_barrier_cap()

    def __setattr__(self, name: str, value: Any) -> None:
        object.__setattr__(self, name, value)
        if name in {"stats", "barrier_cap_fraction"}:
            data = object.__getattribute__(self, "__dict__")
            if data.get("barrier_layers") and data.get("barrier_cap_fraction") is not None:
                self._enforce_barrier_cap()

    def _active_barrier_layers(self) -> tuple[BarrierLayer, ...]:
        return tuple(
            layer
            for layer in self.barrier_layers
            if layer.value > ZERO and layer.remaining != 0
        )

    def _remove_barrier_linked_effects(self, removed: tuple[BarrierLayer, ...]) -> None:
        linked = {effect_id for layer in removed for effect_id in layer.bound_effect_ids}
        retained = {
            effect_id
            for layer in self._active_barrier_layers()
            for effect_id in layer.bound_effect_ids
        }
        expired = linked - retained
        if expired:
            self.effects = [effect for effect in self.effects if effect.id not in expired]

    def _enforce_barrier_cap(self) -> None:
        data = object.__getattribute__(self, "__dict__")
        cap_fraction = data.get("barrier_cap_fraction")
        stats = data.get("stats")
        layers = data.get("barrier_layers")
        if cap_fraction is None or stats is None or layers is None:
            return
        fraction = max(ZERO, D(cap_fraction))
        cap = game_ceil(stats.hp * fraction)
        total = sum((layer.value for layer in self._active_barrier_layers()), ZERO)
        excess = max(ZERO, total - cap)
        if excess <= ZERO:
            return
        removed: list[BarrierLayer] = []
        # On an HP-cap reduction, trim newest layers first. Existing layers
        # retain their FIFO protection priority and their own durations.
        for index in range(len(layers) - 1, -1, -1):
            layer = layers[index]
            if layer.remaining == 0 or layer.value <= ZERO:
                continue
            cut = min(excess, layer.value)
            remainder = layer.value - cut
            excess -= cut
            if remainder <= ZERO:
                removed.append(layer)
                layers.pop(index)
            else:
                layers[index] = replace(layer, value=remainder)
            if excess <= ZERO:
                break
        if removed:
            self._remove_barrier_linked_effects(tuple(removed))

    @property
    def barriers(self) -> tuple[BarrierLayer, ...]:
        """Compatibility view for consumers that only ask whether a shield exists."""
        return self._active_barrier_layers()

    def stat(self, name: str) -> Decimal:
        value = getattr(self.stats, name)
        if self.passives and name in passives.PASSIVE_OF_STAT:
            bonus = self.passives.get(passives.PASSIVE_OF_STAT[name], ZERO)
            # O teto de Barreira só existe entre jogadores: lá a passiva vale metade.
            value += bonus if self.barrier_cap_fraction is None else bonus / 2
        if self.passives and name in content_sets.STAT_BONUSES:
            extra = self.passives.get(content_sets.STAT_BONUSES[name], ZERO)
            value += extra if self.barrier_cap_fraction is None else extra / 2
        # These attributes use percentage points; the existing Effect magnitude
        # contract is multiplicative and must not be applied to them implicitly.
        if name in PERCENT_POINT_STATS:
            for effect in self.effects:
                if effect.stat == name and effect.stat_modifier_mode == "percentage_points":
                    direction = -1 if effect.kind == "debuff" else 1
                    value += effect.magnitude * max(0, effect.stacks) * direction
            return value
        for effect in self.effects:
            if effect.stat == name:
                modifier = (
                    D(1) - effect.magnitude
                    if effect.kind == "debuff"
                    else D(1) + effect.magnitude
                )
                value *= modifier ** max(0, effect.stacks)
        if (
            name == "defense"
            and self.character_class == "oraculo"
            and "talent.oraculo.antevisao_defensiva" in self.talent_ids
            and self.barrier > ZERO
        ):
            # Derive the conditional bonus from live layers on each read so
            # partial absorption and expiry cannot leave stale DEF behind.
            value *= D("1.10")
        if (
            name == "defense"
            and self.character_class == "tecelao"
            and "talent.tecelao.reforco_do_veu" in self.talent_ids
            and self.barrier > ZERO
        ):
            # Reforço do Véu is derived from the recipient's active barrier
            # layers, regardless of their source, so depletion and expiry are
            # reflected without persisting a second DEF modifier.
            value *= D("1.10")
        if (
            name == "defense"
            and self.character_class == "luminar"
            and "talent.luminar.luz_protetora" in self.talent_ids
            and self.barrier > ZERO
        ):
            # Luz Protetora is derived from the Luminar's active barrier layers
            # on every read, so absorption and expiry cannot leave stale DEF.
            value *= D("1.10")
        if (
            name == "defense"
            and self.character_class == "errante"
            and "talent.errante.sobrevivencia" in self.talent_ids
            and self.hp > ZERO
            and self.hp * D(100) <= self.stats.hp * D(40)
        ):
            # Sobrevivência is a live HP threshold, not a timed buff. Derive it
            # from the current combat HP/maximum HP so healing, reconciliation,
            # and HP-maximum changes enter or leave the condition immediately.
            value *= D("1.10")
        if name == "defense" and self.hp > ZERO and self.stats.hp > ZERO:
            if (
                self.character_class == "sentinela"
                and "talent.sentinela.persistencia" in self.talent_ids
                and self.hp * D(100) <= self.stats.hp * D(35)
            ):
                value *= D("1.12")
            if (
                self.character_class == "vigia"
                and "talent.vigia.ultimo_horizonte" in self.talent_ids
                and self.hp * D(100) <= self.stats.hp * D(35)
            ):
                value *= D("1.12")
        return value


def _fighter_barrier(fighter: Fighter) -> Decimal:
    return sum((layer.value for layer in fighter._active_barrier_layers()), ZERO)


def _legacy_layer_index(fighter: Fighter) -> int | None:
    return next(
        (index for index, layer in enumerate(fighter.barrier_layers) if layer.legacy),
        None,
    )


def _set_legacy_barrier_component(fighter: Fighter, **changes: Any) -> None:
    active_indexes = [
        current
        for current, layer in enumerate(fighter.barrier_layers)
        if layer.value > ZERO and layer.remaining != 0
    ]
    # Scalar callers address the compatibility view, which represents the
    # most recently applied active source.
    index = active_indexes[-1] if active_indexes else _legacy_layer_index(fighter)
    if index is None:
        meaningful = any(
            value not in (0, ZERO, "", None)
            for value in changes.values()
        )
        if not meaningful:
            return
        layer = BarrierLayer(
            applier_id=None,
            effect_definition_id=None,
            value=ZERO,
            remaining=0,
            applied_opportunity=0,
            legacy=True,
        )
        fighter.barrier_layers.append(replace(layer, **changes))
        return
    updated = replace(fighter.barrier_layers[index], **changes)
    if updated.value <= ZERO or updated.remaining == 0:
        removed = (fighter.barrier_layers.pop(index),)
        fighter._remove_barrier_linked_effects(removed)
        return
    fighter.barrier_layers[index] = updated


def _set_fighter_barrier(fighter: Fighter, amount: Decimal | int) -> None:
    value = max(ZERO, D(amount))
    removed = tuple(fighter.barrier_layers)
    fighter.barrier_layers.clear()
    if value > ZERO:
        fighter.barrier_layers.append(
            BarrierLayer(
                applier_id=None,
                effect_definition_id=None,
                value=value,
                remaining=0,
                applied_opportunity=fighter.opportunity,
                legacy=True,
            )
        )
    fighter._remove_barrier_linked_effects(removed)
    fighter._enforce_barrier_cap()


def _set_fighter_barrier_remaining(fighter: Fighter, remaining: int) -> None:
    _set_legacy_barrier_component(fighter, remaining=int(remaining))


def _set_fighter_barrier_applied_opportunity(fighter: Fighter, opportunity: int) -> None:
    _set_legacy_barrier_component(fighter, applied_opportunity=int(opportunity))


def _set_fighter_barrier_source(fighter: Fighter, source: str) -> None:
    _set_legacy_barrier_component(fighter, source_label=str(source))


def _set_fighter_barrier_debuff_reduction(fighter: Fighter, reduction: Decimal) -> None:
    _set_legacy_barrier_component(
        fighter, debuff_magnitude_reduction=max(ZERO, D(reduction))
    )


def _fighter_barrier_remaining(fighter: Fighter) -> int:
    layers = fighter._active_barrier_layers()
    if any(layer.remaining < 0 for layer in layers):
        return -1
    return max((layer.remaining for layer in layers), default=0)


def _fighter_barrier_applied_opportunity(fighter: Fighter) -> int:
    layers = fighter._active_barrier_layers()
    return layers[-1].applied_opportunity if layers else 0


def _fighter_barrier_source(fighter: Fighter) -> str:
    layers = fighter._active_barrier_layers()
    return layers[-1].source_label if layers else ""


def _fighter_barrier_debuff_reduction(fighter: Fighter) -> Decimal:
    # There is no stacking rule for distinct barrier-derived reductions;
    # retain the former scalar semantics by using the strongest active source.
    return max(
        (layer.debuff_magnitude_reduction for layer in fighter._active_barrier_layers()),
        default=ZERO,
    )


# InitVars keep the old Fighter(...) constructor while these descriptors expose
# aggregate compatibility views; barrier_layers is the only authoritative state.
Fighter.barrier = property(_fighter_barrier, _set_fighter_barrier)
Fighter.barrier_remaining = property(
    _fighter_barrier_remaining, _set_fighter_barrier_remaining
)
Fighter.barrier_applied_opportunity = property(
    _fighter_barrier_applied_opportunity, _set_fighter_barrier_applied_opportunity
)
Fighter.barrier_source = property(_fighter_barrier_source, _set_fighter_barrier_source)
Fighter.barrier_debuff_magnitude_reduction = property(
    _fighter_barrier_debuff_reduction, _set_fighter_barrier_debuff_reduction
)


@dataclass(frozen=True)
class Tutorial:
    responses: dict[str, str]
    required_basics: tuple[str, ...] = ("attack", "defend")
    required_art: str = "art"


@dataclass(frozen=True)
class CombatEvent:
    sequence: int
    round: int
    actor: str
    action: str
    target: str = ""
    damage: int = 0
    critical: bool = False
    healed: Decimal = D(0)
    effect_id: str = ""
    barrier_absorbed: Decimal = D(0)
    barrier_value: Decimal = D(0)
    barrier_total_after: Decimal = D(0)
    barrier_duration: int = 0
    barrier_absorbed_sources: tuple[str, ...] = ()
    effect_removal_kind: str | None = None
    effect_removal_component: str | None = None
    effect_removal_result: str | None = None
    removed_effect_ids: tuple[str, ...] = ()
    effect_removal_kinds: tuple[str, ...] = ()
    remaining_effect_stacks: tuple[int, ...] = ()
    dodged: bool = False
    blocked: bool = False
    actor_entity_id: str = ""
    actor_effect_id: str = ""
    calculated_damage: int = 0
    effective_damage: int = 0
    target_defending: bool = False
    defender_mitigation_applied: bool = False
    target_barrier_source: str = ""
    prepared_resolution: bool = False
    target_effect_ids: tuple[str, ...] = ()
    defender_prevented_damage: int = 0
    retaliation_valid: bool = False
    retaliation_used: bool = False
    retaliation_event: str = ""
    retaliation_activation_id: str = ""
    retaliation_source_type: str = ""
    retaliation_source_event_id: str = ""
    retaliation_source_actor_id: str = ""
    retaliation_remaining: int = 0
    internal: bool = False
    action_instance_id: str = ""
    actor_effect_ids: tuple[str, ...] = ()
    prepared_action_instance_id: str = ""
    response_to_prepared_action_instance_id: str = ""
    dot_kind: str = ""
    dot_application_event_id: str = ""
    dot_source_id: str = ""
    hit_index: int = 1
    hit_count: int = 1
    protection_layers_before: int = 0
    protection_layers_after: int = 0
    target_state_tags: tuple[str, ...] = ()
    target_effect_application_event_ids: tuple[str, ...] = ()
    effect_application_event_id: str = ""
    chain_state_before: str = ""
    chain_state_after: str = ""
    chain_prepared_by_action_id: str = ""
    chain_consumed: bool = False
    chain_empowered: bool = False
    empowered_by_action_instance_id: str = ""
    chain_prepared_by_action_instance_id: str = ""
    chain_consumed_by_action_instance_id: str = ""
    chain_window_before: int = 0
    chain_window_after: int = 0
    power_component: str = ""
    power_multiplier: Decimal = D(1)
    damage_power_multiplier: Decimal = D(1)
    healing_power_multiplier: Decimal = D(1)
    barrier_power_multiplier: Decimal = D(1)
    trigger_scope: str = "per_action"
    barrier_applied_source: str = ""
    applied_effect_stat: str = ""
    applied_effect_magnitude: Decimal = ZERO
    applied_effect_duration: int = 0
    applied_effect_kind: str = ""
    applied_effect_removable: bool = False
    actor_effect_facts: tuple[tuple[str, str, Decimal, int, str], ...] = ()
    actor_applied_effect_stat: str = ""
    actor_applied_effect_magnitude: Decimal = ZERO
    actor_applied_effect_duration: int = 0
    actor_applied_effect_kind: str = ""
    base_healing: Decimal = ZERO
    calculated_healing: Decimal = ZERO
    effective_healing: Decimal = ZERO
    healing_received_multiplier: Decimal = D(1)
    overheal: Decimal = ZERO
    target_hp_after: Decimal | None = None
    fighter_hp_after: tuple[tuple[str, Decimal], ...] = ()
    path_triggers: tuple[str, ...] = ()
    class_resource_changes: tuple[tuple[str, str, int, int], ...] = ()
    path_power_multiplier: Decimal = D(1)
    path_final_damage_bonus: Decimal = ZERO
    aim_stacks: int = 0
    aim_gained: int = 0
    # Passiva de equipamento: ``sequence`` do evento a que a linha do Histórico pertence.
    anchor: int = -1
    path_per_bonus: Decimal = ZERO
    path_crit_bonus: Decimal = ZERO
    pressure_stacks: int = 0


@dataclass(frozen=True, slots=True)
class CombatStatAura:
    """A live source-counted modifier applied to selected combatants."""

    aura_id: str
    stat: str
    source_fighter_keys: tuple[str, ...]
    target_fighter_keys: tuple[str, ...]
    multiplier_per_source: Decimal


@dataclass(frozen=True, slots=True)
class CombatDamageAura:
    """A final-damage reduction supplied by a set of living combat entities."""

    aura_id: str
    source_fighter_keys: tuple[str, ...]
    target_fighter_keys: tuple[str, ...]
    reduction_per_source: Decimal
    reduction_mode: str = "per_source"
    barrier_received_per_source: Decimal = ZERO


@dataclass(frozen=True, slots=True)
class CombatPhaseTrigger:
    """One-shot, HP-threshold event that activates or revives encounter objects."""

    trigger_id: str
    source_fighter_key: str
    hp_fraction_at_most: Decimal
    activate_fighter_keys: tuple[str, ...] = ()
    revive_fighter_keys: tuple[str, ...] = ()
    revive_hp_fraction: Decimal = D("0.50")
    phase_id: str | None = None
    resolution_id: str | None = None
    heal_source_per_active_fighter_fraction: Decimal = ZERO
    consume_active_fighter_keys: tuple[str, ...] = ()
    barrier_source_per_active_fighter_fraction: Decimal = ZERO
    ai_priority: tuple[str, ...] = ()
    # Puts these source actions on cooldown for N opportunities when the trigger
    # fires, so a "every Nth opportunity of the phase" action counts from the entry.
    cooldown_action_ids: tuple[str, ...] = ()
    cooldown_opportunities: int = 0


@dataclass(frozen=True, slots=True)
class CombatConsumableOption:
    item_id: str
    target_id: str
    effect_id: str | None
    label: str


@dataclass(frozen=True, slots=True)
class CombatEffectRemovalOption:
    target_id: str
    effect_id: str
    label: str
    stacks: int
    remaining: int
    stackable: bool


@dataclass
class Combat:
    id: UUID
    ruleset: str
    fighters: dict[str, Fighter]
    player_actions: dict[str, Action]
    enemy_actions: dict[str, Action]
    ai_cycle: tuple[str, ...]
    tutorial: Tutorial | None = None
    flavor: str = ""
    opening_log: str = ""
    version: int = 0
    round: int = 1
    order: tuple[str, ...] = ()
    turn_index: int = 0
    used_attack: bool = False
    used_defend: bool = False
    used_art: bool = False
    pending_response: str | None = None
    ai_position: int = 0
    rng_cursor: int = 0
    result: str | None = None
    events: list[CombatEvent] = field(default_factory=list)
    mechanic_events: list[CombatEvent] = field(default_factory=list)
    prepared_action: str | None = None
    prepared_source: str | None = None
    prepared_target: str | None = None
    prepared_action_instance_id: str | None = None
    resolving_prepared: bool = False
    response_window_seen: bool = False
    variant: str | None = None
    # v1.0: raridade da criatura (None = Comum ou combate salvo antes da v1.0).
    rarity: str | None = None
    dot_states: dict[str, list[DotState]] = field(default_factory=dict)
    effect_sequence: int = 0
    application_sequence: int = 0
    blocked_application_events: list[str] = field(default_factory=list)
    consumable_uses: int = 0
    evasion_streaks: dict[str, int] = field(default_factory=dict)
    configuration_snapshot: dict | None = None
    ai_priority: tuple[str, ...] = ()
    external_consumables_allowed: bool = True
    ai_target_cycle: tuple[str, ...] = ()
    ai_target_position: int = 0
    ai_cycles: dict[str, tuple[str, ...]] = field(default_factory=dict)
    ai_positions: dict[str, int] = field(default_factory=dict)
    ai_priorities: dict[str, tuple[str, ...]] = field(default_factory=dict)
    pressure_start_opportunity: int = 0
    pressure_cap: int = 0
    pressure_step: Decimal = D("0.03")
    pressure_stacks: int = 0
    stat_auras: tuple[CombatStatAura, ...] = ()
    player_actions_by_fighter: dict[str, dict[str, Action]] = field(default_factory=dict)
    player_configuration_snapshots: dict[str, dict[str, Any]] = field(default_factory=dict)
    party_mode: bool = False
    damage_auras: tuple[CombatDamageAura, ...] = ()
    phase_triggers: tuple[CombatPhaseTrigger, ...] = ()
    phase_triggered_ids: set[str] = field(default_factory=set)
    phase_id: str = "default"
    # Epoch seconds at which the open player turn expires (server clock); None = no timer.
    turn_deadline: float | None = None
    manual_sides: tuple[str, ...] = ()
    pvp_mode: bool = False
    # True only while a simultaneous round is being resolved: nobody wins or loses until
    # every committed action has landed (domain/simultaneous_round.py). Not a dataclass
    # field on purpose: it never reaches the saved snapshot.
    round_open = False
    # Share of Direct Damage kept by the action being resolved (a fallen fighter's last blow).
    # Not a dataclass field either, for the same reason.
    blow_factor = D(1)

    def __post_init__(self) -> None:
        for fighter in self.fighters.values():
            fighter.barrier_cap_fraction = D("0.35") if self.pvp_mode else None

    @property
    def tutorial_stage(self) -> str:
        if self.tutorial is None or self.used_art:
            return "normal"
        if self.used_attack and self.used_defend:
            return "art"
        if self.used_attack:
            return "defend"
        if self.used_defend:
            return "attack"
        return "basics"


TARGET_MODES = frozenset({"opponent", "ally", "self", "all_opponents", "all_allies"})


def _fighter_side(state: Combat, key: str) -> str:
    fighter = state.fighters[key]
    return fighter.side or ("player" if key == "player" else "enemy")


def _fighter_stat(state: Combat, fighter_key: str, stat_name: str) -> Decimal:
    value = state.fighters[fighter_key].stat(stat_name)
    for aura in state.stat_auras:
        if aura.stat != stat_name or fighter_key not in aura.target_fighter_keys:
            continue
        active_sources = sum(
            state.fighters[source_key].hp > 0
            for source_key in aura.source_fighter_keys
            if source_key in state.fighters
        )
        if active_sources:
            value *= D(1) + aura.multiplier_per_source * active_sources
    return value


def _fighter_defeat_on_zero(state: Combat, key: str) -> bool:
    value = state.fighters[key].defeat_on_zero
    if value is not None:
        return value
    if state.party_mode and _fighter_side(state, key) == "player":
        return False
    return key == "player"


def active_player_key(state: Combat) -> str | None:
    """Return the manually controlled fighter whose opportunity is open."""
    if not state.order:
        return None
    key = state.order[state.turn_index]
    is_player_turn = _is_player_turn_actor(state, key)
    if key in state.fighters and is_player_turn:
        return key
    return None


def _is_player_turn_actor(state: Combat, key: str) -> bool:
    """Identify sides whose turns are submitted by a player rather than AI."""
    if not state.party_mode:
        return key == "player"
    side = _fighter_side(state, key)
    if state.manual_sides:
        return side in state.manual_sides
    return side == "player"


def player_actions_for(state: Combat, fighter_key: str | None = None) -> dict[str, Action]:
    if fighter_key is None:
        fighter_key = active_player_key(state) or "player"
    actions = state.player_actions_by_fighter.get(fighter_key, state.player_actions)
    actor = state.fighters.get(fighter_key)
    if (
        actor is None
        or actor.character_class != "oraculo"
        or actor.selected_path != "invocador"
    ):
        return actions
    triad_action_id = next(
        (
            action_id
            for action_id, action in actions.items()
            if action.manifestation_kind == "triade_encarnada"
        ),
        None,
    )
    if triad_action_id is None:
        return actions
    manifestation = actor.path_state.get("manifestation_state")
    if (
        not isinstance(manifestation, dict)
        or int(manifestation.get("remaining", 0)) <= 0
        or actor.opportunity > int(manifestation.get("expires_opportunity", -1))
        or manifestation.get("kind") not in {"lobo", "coruja", "urso"}
    ):
        return {key: action for key, action in actions.items() if key != triad_action_id}

    base_action = actions[triad_action_id]
    kind = manifestation["kind"]
    if kind == "lobo":
        variant = replace(base_action, coefficient=D("1.55"), target_mode="opponent")
    elif kind == "coruja":
        variant = replace(
            base_action,
            coefficient=D("0.95"),
            attack_debuff=D("0.20"),
            duration=2,
            effect_stat="agility",
            effect_id=triad_action_id,
            target_mode="opponent",
        )
    else:
        variant = replace(
            base_action,
            target_barrier_coefficient=D("1.20"),
            target_barrier_duration=2,
            target_mode="self",
        )
    return {**actions, triad_action_id: variant}


def _resolve_phase_triggers(state: Combat) -> None:
    for trigger in state.phase_triggers:
        if trigger.trigger_id in state.phase_triggered_ids:
            continue
        source = state.fighters.get(trigger.source_fighter_key)
        if source is None or source.stats.hp <= ZERO:
            continue
        if source.hp > source.stats.hp * trigger.hp_fraction_at_most:
            continue
        if trigger.phase_id is not None:
            state.phase_id = trigger.phase_id
        if trigger.ai_priority:
            state.ai_priorities[trigger.source_fighter_key] = trigger.ai_priority
        for action_id in trigger.cooldown_action_ids:
            source.cooldowns[action_id] = source.opportunity + trigger.cooldown_opportunities
        for key in trigger.activate_fighter_keys:
            fighter = state.fighters.get(key)
            if fighter is not None and fighter.hp <= ZERO:
                fighter.hp = fighter.stats.hp
                fighter.encounter_hidden = False
        for key in trigger.revive_fighter_keys:
            fighter = state.fighters.get(key)
            if fighter is not None and fighter.hp <= ZERO:
                fighter.hp = game_ceil(fighter.stats.hp * trigger.revive_hp_fraction)
        active_resolution_fighters = [
            state.fighters[key]
            for key in trigger.consume_active_fighter_keys
            if key in state.fighters and state.fighters[key].hp > ZERO
        ]
        if active_resolution_fighters and trigger.heal_source_per_active_fighter_fraction > ZERO:
            healing = (
                source.stats.hp
                * trigger.heal_source_per_active_fighter_fraction
                * len(active_resolution_fighters)
            )
            source.hp = min(source.stats.hp, source.hp + healing)
        if (
            active_resolution_fighters
            and trigger.barrier_source_per_active_fighter_fraction > ZERO
        ):
            barrier_value = game_ceil(
                source.stats.hp
                * trigger.barrier_source_per_active_fighter_fraction
                * len(active_resolution_fighters)
                * _barrier_received_multiplier(state, trigger.source_fighter_key)
            )
            barrier_value = _apply_barrier(
                source,
                applier_id=source.id,
                effect_definition_id=trigger.trigger_id,
                value=barrier_value,
                duration=-1,
                applied_opportunity=source.opportunity,
                round_number=state.round,
            )
            if barrier_value > ZERO:
                state.mechanic_events.append(
                    CombatEvent(
                        len(state.mechanic_events),
                        state.round,
                        trigger.source_fighter_key,
                        f"phase:{trigger.trigger_id}:barrier",
                        target=source.id,
                        barrier_value=barrier_value,
                        barrier_total_after=source.barrier,
                        barrier_duration=-1,
                        barrier_applied_source=f"{source.id}:{trigger.trigger_id}",
                        actor_entity_id=source.id,
                        internal=True,
                    )
                )
        for fighter in active_resolution_fighters:
            fighter.hp = ZERO
            fighter.encounter_hidden = True
        state.phase_triggered_ids.add(trigger.trigger_id)
        state.mechanic_events.append(
            CombatEvent(
                len(state.mechanic_events),
                state.round,
                trigger.source_fighter_key,
                f"phase:{trigger.trigger_id}",
                target=source.id,
                actor_entity_id=source.id,
                internal=True,
            )
        )
        if trigger.resolution_id is not None:
            state.mechanic_events.append(
                CombatEvent(
                    len(state.mechanic_events),
                    state.round,
                    trigger.source_fighter_key,
                    f"phase:{trigger.resolution_id}",
                    target=source.id,
                    actor_entity_id=source.id,
                    internal=True,
                )
            )


def _damage_aura_reduction(state: Combat, target_key: str) -> Decimal:
    reduction = ZERO
    for aura in state.damage_auras:
        if target_key not in aura.target_fighter_keys:
            continue
        active_sources = sum(
            state.fighters[key].hp > ZERO
            for key in aura.source_fighter_keys
            if key in state.fighters
        )
        if aura.reduction_mode == "any_source":
            reduction += aura.reduction_per_source if active_sources else ZERO
        else:
            reduction += aura.reduction_per_source * active_sources
    return min(D(1), max(ZERO, reduction))


def _barrier_received_multiplier(state: Combat, target_key: str) -> Decimal:
    multiplier = D(1)
    for aura in state.damage_auras:
        if target_key not in aura.target_fighter_keys or aura.barrier_received_per_source <= ZERO:
            continue
        active_sources = sum(
            state.fighters[key].hp > ZERO
            for key in aura.source_fighter_keys
            if key in state.fighters
        )
        multiplier += aura.barrier_received_per_source * active_sources
    recipient = state.fighters.get(target_key)
    if recipient is not None and _has_talent(recipient, "protecao_tecida"):
        # Receiving bonuses share this multiplier stage with barrier auras;
        # source/path potency is composed separately before the final floor.
        multiplier += D("0.08")
    if recipient is not None and recipient.passives:
        multiplier += _passive(state, recipient, passives.SET_ESTANDARTE_2)
    if (
        recipient is not None
        and recipient.character_class == "sentinela"
        and _has_talent(recipient, "barreira_densa")
    ):
        multiplier += D("0.08")
    return multiplier


def _apply_barrier(
    target: Fighter,
    *,
    applier_id: str,
    effect_definition_id: str,
    value: Decimal | int,
    duration: int,
    applied_opportunity: int,
    round_number: int = 1,
    debuff_magnitude_reduction: Decimal = ZERO,
    bound_effect_ids: tuple[str, ...] = (),
    source_label: str | None = None,
) -> Decimal:
    """Apply or replace one source-keyed barrier and return the granted amount."""
    requested = max(ZERO, D(value))
    duration = int(duration)
    if target.hp <= ZERO or requested <= ZERO or duration == 0:
        return ZERO

    if target.barrier_cap_fraction is not None:
        own_runes = target.selected_path == "runico" and applier_id == target.id
        rate = PVP_RUNICO_BARRIER_RATE if own_runes else PVP_BARRIER_RATE
        requested = game_ceil(requested * rate * pvp_exhaustion_multiplier(round_number))
        if requested <= ZERO:
            return ZERO

    identity = (applier_id, effect_definition_id)
    existing_index = next(
        (
            index
            for index, layer in enumerate(target.barrier_layers)
            if not layer.legacy and layer.identity == identity
        ),
        None,
    )
    existing = (
        target.barrier_layers[existing_index]
        if existing_index is not None
        else None
    )
    other_total = sum(
        (
            layer.value
            for index, layer in enumerate(target._active_barrier_layers())
            if layer is not existing
        ),
        ZERO,
    )
    granted = requested
    if target.barrier_cap_fraction is not None:
        cap = game_ceil(target.stats.hp * target.barrier_cap_fraction)
        granted = min(granted, max(ZERO, cap - other_total))

    if granted <= ZERO:
        removed = ()
        if existing_index is not None:
            removed = (target.barrier_layers.pop(existing_index),)
            target._remove_barrier_linked_effects(removed)
        return ZERO

    layer = BarrierLayer(
        applier_id=applier_id,
        effect_definition_id=effect_definition_id,
        value=granted,
        remaining=duration,
        applied_opportunity=applied_opportunity,
        debuff_magnitude_reduction=debuff_magnitude_reduction,
        source_label=source_label or f"{applier_id}:{effect_definition_id}",
        bound_effect_ids=bound_effect_ids,
    )
    if existing_index is None:
        target.barrier_layers.append(layer)
    else:
        # Same-source refresh replaces its amount and duration in place; this
        # preserves deterministic FIFO priority without renewing other sources.
        previous = target.barrier_layers[existing_index]
        target.barrier_layers[existing_index] = layer
        target._remove_barrier_linked_effects((previous,))
    target._enforce_barrier_cap()
    return layer.value


def _fighter_required_for_victory(state: Combat, key: str) -> bool:
    value = state.fighters[key].required_for_victory
    return _fighter_side(state, key) == "enemy" if value is None else value


def _resolve_fighter_key(state: Combat, target_id: str | None) -> str | None:
    if target_id is None:
        return None
    if target_id in state.fighters:
        return target_id
    matches = [key for key, fighter in state.fighters.items() if fighter.id == target_id]
    return matches[0] if len(matches) == 1 else None


def _action_is_pure_self(action: Action) -> bool:
    return bool(
        action.coefficient <= ZERO
        and action.attack_debuff <= ZERO
        and action.native_dot_stacks <= 0
        and action.heal_coefficient <= ZERO
        and action.target_barrier_coefficient <= ZERO
        and (
            action.self_barrier_coefficient > ZERO
            or action.self_barrier_hp_fraction > ZERO
            or (
                action.self_effect_id
                and action.self_effect_stat
                and action.self_effect_magnitude > ZERO
                and action.self_effect_duration > 0
            )
            or bool(action.self_effects)
        )
    )


def _resolve_action_targets(
    state: Combat,
    actor_key: str,
    action: Action,
    requested_target: str | None = None,
) -> tuple[str, ...]:
    if actor_key not in state.fighters or state.fighters[actor_key].hp <= 0:
        return ()
    if action.target_mode not in TARGET_MODES:
        return ()
    if _action_is_pure_self(action) or action.target_mode == "self":
        return (actor_key,)

    actor_side = _fighter_side(state, actor_key)
    wants_allies = action.target_mode in {"ally", "all_allies"}
    candidates = [
        key
        for key, fighter in state.fighters.items()
        if fighter.hp > 0
        and ((_fighter_side(state, key) == actor_side) == wants_allies)
    ]
    candidates.sort(key=lambda key: (state.fighters[key].id, key))
    if action.target_mode in {"all_opponents", "all_allies"}:
        if requested_target is not None:
            requested_key = _resolve_fighter_key(state, requested_target)
            if requested_key not in candidates:
                return ()
        return tuple(candidates)

    requested_key = _resolve_fighter_key(state, requested_target)
    if requested_key is not None:
        return (requested_key,) if requested_key in candidates else ()
    if requested_target is not None:
        return ()
    if len(candidates) == 1:
        return (candidates[0],)
    if _fighter_side(state, actor_key) == "enemy":
        player_candidates = tuple(
            key for key in candidates if _fighter_side(state, key) == "player"
        )
        if len(player_candidates) == 1:
            return player_candidates
    return ()


def action_target_ids(
    state: Combat, action_id: str, *, actor_key: str = "player"
) -> tuple[str, ...]:
    """Return deterministic, alive target entity IDs selectable for one action."""
    actions = (
        player_actions_for(state, actor_key)
        if _is_player_turn_actor(state, actor_key)
        else state.enemy_actions
    )
    action = actions.get(action_id)
    if action is None:
        return ()
    if (
        action.target_mode in {"all_opponents", "all_allies", "self"}
        or _action_is_pure_self(action)
    ):
        keys = _resolve_action_targets(state, actor_key, action)
    else:
        actor_side = _fighter_side(state, actor_key)
        wants_allies = action.target_mode == "ally"
        keys = tuple(
            sorted(
                (
                    key
                    for key, fighter in state.fighters.items()
                    if fighter.hp > 0
                    and ((_fighter_side(state, key) == actor_side) == wants_allies)
                ),
                key=lambda key: (state.fighters[key].id, key),
            )
        )
    return tuple(state.fighters[key].id for key in keys)


# Aberto ao Defender um golpe (ou ao responder a um Preparado); vale até a próxima vez.
CONTRA_ATAQUE_KEY = "contra_ataque"
# Marca quem luta no PvPvE do Desbravar, que tem um fator próprio (balance.pvpve_damage).
PVPVE_KEY = "pvpve"
_CLASS_MECHANIC_STATE_KEYS = (
    "luminar_state",
    "trama_state",
    "omen_offensive",
    "omen_defensive",
    "guard_prepared_barrier",
    "guard_integrity_debuff",
    "trama_next_per",
    "aim_next_per",
    "aim_current_target_id",
    "errante_sangue_frio_crit",
    "errante_desvio_ofensivo_per",
    "errante_brecha",
    CONTRA_ATAQUE_KEY,
)
# Cadeia da Marca da Morte (Carrasco); o literal evita importar path_arts (ciclo).
_CARRASCO_MARCA_CHAIN = "errante.carrasco.marca_da_morte"
_CLASS_MECHANIC_COMBAT_FLAGS = (
    "vigilia_retaliation_triggered",
    "vigia_recuo_instintivo_used",
    "trama_expiry_renewed",
    "omen_flexible_used",
    "luminar_cycle_used",
    "aim_acquisition_used",
    "vigia_antecipacao_used",
    "oraculo_destino_adiado_used",
    "tecelao_defensive_barrier_used",
    "errante_instinto_de_fuga_used",
    "errante_primeiro_desvio_used",
    "tecelao_veu_de_emergencia_used",
    "oraculo_ultima_visao_used",
    "luminar_ultimo_alvorecer_used",
)


def _clear_class_mechanics_for_death(state: Combat, fighter_key: str) -> None:
    dead = state.fighters.get(fighter_key)
    if dead is None:
        return
    _clear_retaliation(dead)
    for key in _CLASS_MECHANIC_STATE_KEYS:
        dead.path_state.pop(key, None)
    dead.path_state.pop("aim_from", None)
    dead.effects = [effect for effect in dead.effects if not _is_class_mechanic_effect(effect)]

    for fighter in state.fighters.values():
        aim_from = fighter.path_state.get("aim_from")
        if isinstance(aim_from, dict):
            aim_from.pop(dead.id, None)
            if not aim_from:
                fighter.path_state.pop("aim_from", None)
        brecha = fighter.path_state.get("errante_brecha")
        if isinstance(brecha, dict) and brecha.get("target_id") == dead.id:
            fighter.path_state.pop("errante_brecha", None)
        for key in ("omen_offensive", "omen_defensive"):
            omens = fighter.path_state.get(key)
            if isinstance(omens, dict):
                omens.pop(dead.id, None)


def _clear_class_mechanics_at_combat_end(state: Combat) -> None:
    for fighter in state.fighters.values():
        _clear_retaliation(fighter)
        for key in (*_CLASS_MECHANIC_STATE_KEYS, *_CLASS_MECHANIC_COMBAT_FLAGS, "aim_from"):
            fighter.path_state.pop(key, None)
        fighter.effects = [
            effect for effect in fighter.effects if not _is_class_mechanic_effect(effect)
        ]


def _is_class_mechanic_effect(effect: Effect) -> bool:
    return effect.id.startswith("class_mechanic.") or effect.id == (
        "talent.sentinela.ritmo_de_guarda.agility"
    )


def _finish_combat(state: Combat, result: str) -> None:
    state.result = result
    _clear_prepared_action(state)
    _clear_class_mechanics_at_combat_end(state)


def _refresh_result(state: Combat) -> None:
    if state.round_open:
        return
    if state.party_mode:
        if not any(
            _fighter_side(state, key) == "player"
            and fighter.hp > ZERO
            and fighter.takes_turn
            for key, fighter in state.fighters.items()
        ):
            _finish_combat(state, "defeat")
            return
    if any(
        fighter.hp <= 0 and _fighter_defeat_on_zero(state, key)
        for key, fighter in state.fighters.items()
    ):
        _finish_combat(state, "defeat")
        return
    required_enemies = [
        key
        for key, fighter in state.fighters.items()
        if _fighter_side(state, key) == "enemy"
        and _fighter_required_for_victory(state, key)
    ]
    if required_enemies and all(state.fighters[key].hp <= 0 for key in required_enemies):
        _finish_combat(state, "victory")


def initiative(state: Combat) -> tuple[str, ...]:
    return tuple(
        sorted(
            (
                key
                for key, fighter in state.fighters.items()
                if fighter.hp > 0 and fighter.takes_turn
            ),
            key=lambda key: (
                -state.fighters[key].stat("agility"),
                -stable_priority(state.id, key),
            ),
        )
    )


def allowed_actions(state: Combat, fighter_key: str | None = None) -> tuple[str, ...]:
    active_key = active_player_key(state)
    fighter_key = fighter_key or active_key
    if state.result or active_key is None or fighter_key != active_key:
        return ()
    player = state.fighters[fighter_key]
    actions = player_actions_for(state, fighter_key)
    allowed = [
        key for key in actions if player.cooldowns.get(key, 0) <= player.opportunity
    ]
    if player.last_action != "defend":
        allowed.append("defend")
    # Decisão do autor 2026-11-27 (Correções oficiais Tutorial/HUD §1): o tutorial não
    # libera mais Atacar, Defender e Arte um por um; todas as ações valem desde o turno 1.
    return tuple(allowed)


_RESGUARDO_DEFAULT_STATS = frozenset(
    {
        "attack",
        "defense",
        "agility",
        "perception",
        "precision",
        "accuracy",
        "crit",
        "critical",
        "block",
        "evasion",
        "healing_received",
        "action_restriction",
    }
)
_DOT_STACK_CAPS = {"poison": 3, "bleed": 3, "burn": 2}
_DOT_DURATIONS = {"poison": 3, "bleed": 2, "burn": 2}
# Official tick coefficient per DoT kind (any other kind: 10% ATQ). Public so the shared
# World Event batch resolution ticks with the same numbers instead of a copy.
DOT_TICK_COEFFICIENTS = {"poison": D("0.12"), "burn": D("0.15")}
DOT_DEFAULT_TICK_COEFFICIENT = D("0.10")
DOT_STACK_CAPS = _DOT_STACK_CAPS
DOT_DURATIONS = _DOT_DURATIONS


def dissipatable(effect: Effect) -> bool:
    return bool(
        effect.kind == "buff"
        and effect.removable
        and effect.remaining > 0
        and effect.stacks > 0
        and not effect.unremovable
        and not effect.protected
        and not effect.fixed_mechanic
        and not effect.boss_protected
        and effect.dissipatable is not False
    )


def purifiable(effect: Effect) -> bool:
    return bool(
        effect.kind == "debuff"
        and effect.removable
        and effect.remaining > 0
        and effect.stacks > 0
        and not effect.unremovable
        and not effect.protected
        and not effect.fixed_mechanic
        and not effect.boss_protected
    )


def resguardo_eligible(effect: Effect) -> bool:
    if (
        effect.kind != "debuff"
        or not effect.removable
        or effect.unremovable
        or effect.protected
        or effect.fixed_mechanic
        or effect.boss_protected
        or effect.hard_cc
    ):
        return False
    if effect.resguardo_eligible is not None:
        return effect.resguardo_eligible
    return effect.stat in _RESGUARDO_DEFAULT_STATS


def _next_instance_id(state: Combat, prefix: str) -> tuple[str, int]:
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    existing = {
        effect.instance_id or f"e{index + 1:x}"
        for fighter in state.fighters.values()
        for index, effect in enumerate(fighter.effects)
    }
    existing.update(
        dot.instance_id or f"d{index + 1:x}"
        for dots in state.dot_states.values()
        for index, dot in enumerate(dots)
    )
    while True:
        state.effect_sequence += 1
        value = state.effect_sequence
        parts = []
        while value:
            value, remainder = divmod(value, 36)
            parts.append(digits[remainder])
        encoded = "".join(reversed(parts)) or "0"
        candidate = f"{prefix}{encoded}"
        if candidate not in existing:
            return candidate, state.effect_sequence


def _next_application_event(state: Combat) -> str:
    state.application_sequence += 1
    return f"{state.id.hex}:application:{state.application_sequence:x}"


def _consume_ward(target: Fighter) -> None:
    target.ward_charges = max(0, target.ward_charges - 1)
    if target.ward_charges == 0:
        target.ward_remaining = 0


def _matching_effect_index(effects: list[Effect], candidate: Effect) -> int | None:
    return next(
        (
            index
            for index, current in enumerate(effects)
            if current.id == candidate.id
            and current.kind == candidate.kind
            and current.stat == candidate.stat
        ),
        None,
    )


def _effect_application_would_apply(existing: Effect | None, candidate: Effect) -> bool:
    if existing is None:
        return True
    if candidate.stackable != existing.stackable or candidate.magnitude > existing.magnitude:
        return True
    if candidate.magnitude < existing.magnitude:
        return False
    if candidate.stackable:
        cap = max(1, candidate.stack_cap)
        return min(candidate.stacks, max(0, cap - existing.stacks)) > 0
    return True


def _simulate_effect_application(effects: list[Effect], candidate: Effect) -> None:
    index = _matching_effect_index(effects, candidate)
    if index is None:
        effects.append(deepcopy(candidate))
        return
    existing = effects[index]
    if candidate.stackable != existing.stackable or candidate.magnitude > existing.magnitude:
        effects[index] = deepcopy(candidate)
    elif candidate.magnitude == existing.magnitude and candidate.stackable:
        existing.stacks += min(
            candidate.stacks,
            max(0, max(1, candidate.stack_cap) - existing.stacks),
        )


def _apply_effect_duration(state: Combat, target: Fighter, effect: Effect) -> None:
    if target.race == "velado" and effect.duration_eligible and effect.remaining >= 2:
        rng = CombatRng(state.id, state.rng_cursor)
        if rng.chance(D("0.25"), f"racial-duration:{target.id}:{effect.id}"):
            effect.remaining += 1 if effect.kind == "buff" else -1
        state.rng_cursor = rng.cursor


def _prepare_effect_identity(state: Combat, target: Fighter, effect: Effect) -> None:
    order_values = sorted(effect.stack_orders[: max(0, effect.stacks)])
    while len(order_values) < max(0, effect.stacks):
        _instance_id, order = _next_instance_id(state, "e")
        order_values.append(order)
    effect.stack_orders = order_values
    if not effect.instance_id or any(
        current.instance_id == effect.instance_id for current in target.effects
    ):
        effect.instance_id, _ = _next_instance_id(state, "e")


# Estados de frasco guardados em ``Fighter.path_state`` (viajam no snapshot sem migração).
OIL_KEY = "consumable_oil"
IMMUNITY_KEY = "consumable_immunity"
REGENERATION_STAT = "regeneration"
MIXTURE_PREFIX = "consumable.mistura."


def coated_oil(fighter: Fighter) -> tuple[str, int] | None:
    """``(dano contínuo, golpes que restam)`` do Óleo na arma, ou ``None``."""
    oil = fighter.path_state.get(OIL_KEY)
    if not isinstance(oil, dict) or int(oil.get("hits", 0)) <= 0:
        return None
    return str(oil["kind"]), int(oil["hits"])


def pure_against(fighter: Fighter) -> tuple[str, int] | None:
    """``(tipo impedido, turnos)`` da Mistura de Pureza: ``dot:bleed``, ``stat:defense``..."""
    immunity = fighter.path_state.get(IMMUNITY_KEY)
    if not isinstance(immunity, dict) or int(immunity.get("remaining", 0)) <= 0:
        return None
    return str(immunity["kind"]), int(immunity["remaining"])


def _pure_against(fighter: Fighter, kind: str) -> bool:
    immunity = pure_against(fighter)
    return immunity is not None and immunity[0] == kind


def apply_effect_batch(
    state: Combat,
    target: Fighter,
    effects: list[Effect] | tuple[Effect, ...],
    *,
    application_event: str | None = None,
    immunity_passed: bool = True,
    resistance_passed: bool = True,
) -> bool:
    """Resolve one status application after immunity and resistance checks.

    Effects in one batch share an application event. Resguardo therefore blocks
    every eligible stack in that application while consuming one charge.
    """
    if not effects or not immunity_passed or not resistance_passed:
        return False
    event_id = application_event or _next_application_event(state)
    if event_id in state.blocked_application_events:
        return False

    pending = [
        deepcopy(effect)
        for effect in effects
        if effect.remaining > 0
        and effect.stacks > 0
        and not (purifiable(effect) and _pure_against(target, f"stat:{effect.stat}"))
    ]
    if not pending:
        return False
    # Alvorano's reduction resolves before the success check and Resguardo.
    for effect in pending:
        if target.race == "alvorano" and effect.kind == "debuff" and effect.removable:
            effect.magnitude *= D("0.88")
        barrier_reduction = target.barrier_debuff_magnitude_reduction
        numeric_stat = hasattr(target.stats, effect.stat) or effect.stat == "healing_received"
        if (
            barrier_reduction > ZERO
            and target.barrier > ZERO
            and target.barrier_remaining != 0
            and effect.kind == "debuff"
            and effect.removable
            and not effect.fixed_mechanic
            and not effect.hard_cc
            and numeric_stat
        ):
            effect.magnitude *= max(ZERO, D(1) - barrier_reduction)
        if (
            target.character_class == "oraculo"
            and _has_talent(target, "mente_velada")
            and effect.kind == "debuff"
            and effect.removable
            and not effect.unremovable
            and not effect.protected
            and not effect.fixed_mechanic
            and not effect.hard_cc
            and numeric_stat
        ):
            # Mente Velada reduces the magnitude of an eligible numeric
            # Debuff; it does not change duration or incoming damage.
            effect.magnitude *= D("0.94")

    simulated_effects = deepcopy(target.effects)
    would_apply: list[bool] = []
    for effect in pending:
        index = _matching_effect_index(simulated_effects, effect)
        existing = simulated_effects[index] if index is not None else None
        accepted = _effect_application_would_apply(existing, effect)
        would_apply.append(accepted)
        if accepted:
            _simulate_effect_application(simulated_effects, effect)

    if (
        target.ward_charges > 0
        and target.ward_remaining > 0
        and any(
            accepted and resguardo_eligible(effect)
            for accepted, effect in zip(would_apply, pending, strict=True)
        )
    ):
        _consume_ward(target)
        state.blocked_application_events.append(event_id)
        return False
    for index, effect in enumerate(pending):
        if would_apply[index] and resguardo_eligible(effect) and _set_ignores(state, target):
            would_apply[index] = False
            break

    applied_any = False
    for accepted, effect in zip(would_apply, pending, strict=True):
        if not accepted:
            continue
        if effect.stackable:
            effect.stack_cap = max(1, effect.stack_cap)
            effect.stacks = min(effect.stacks, effect.stack_cap)
        effect.applied_opportunity = target.opportunity
        effect.application_event = event_id
        existing_index = _matching_effect_index(target.effects, effect)
        if existing_index is None:
            _apply_effect_duration(state, target, effect)
            _prepare_effect_identity(state, target, effect)
            target.effects.append(effect)
            applied_any = True
            continue

        existing = target.effects[existing_index]
        if effect.stackable != existing.stackable or effect.magnitude > existing.magnitude:
            _apply_effect_duration(state, target, effect)
            _prepare_effect_identity(state, target, effect)
            target.effects[existing_index] = effect
            applied_any = True
            continue
        if effect.magnitude < existing.magnitude:
            continue
        if effect.stackable:
            cap = max(1, effect.stack_cap)
            accepted = min(effect.stacks, max(0, cap - existing.stacks))
            if accepted <= 0:
                continue
            _apply_effect_duration(state, target, effect)
            existing.stack_cap = cap
            existing_orders = sorted(existing.stack_orders[: existing.stacks])
            while len(existing_orders) < existing.stacks:
                _instance_id, order = _next_instance_id(state, "e")
                existing_orders.append(order)
            incoming_orders = sorted(effect.stack_orders[: effect.stacks])
            while len(incoming_orders) < effect.stacks:
                _instance_id, order = _next_instance_id(state, "e")
                incoming_orders.append(order)
            if not existing.instance_id:
                existing.instance_id, _ = _next_instance_id(state, "e")
            existing.stacks += accepted
            existing.stack_orders = sorted(
                existing_orders + incoming_orders[:accepted]
            )
        else:
            _apply_effect_duration(state, target, effect)
            if not existing.instance_id:
                existing.instance_id, _ = _next_instance_id(state, "e")
        existing.remaining = max(existing.remaining, effect.remaining)
        existing.applied_opportunity = target.opportunity
        existing.application_event = event_id
        applied_any = True
    if applied_any and any(
        accepted and effect.kind == "debuff" and not effect.fixed_mechanic
        for accepted, effect in zip(would_apply, pending, strict=True)
    ):
        _passive_veil(state, target)
    return applied_any


def apply_effect(
    state: Combat,
    target: Fighter,
    effect: Effect,
    *,
    application_event: str | None = None,
    immunity_passed: bool = True,
    resistance_passed: bool = True,
) -> bool:
    """Apply one effect through the same protection/interception pipeline."""
    return apply_effect_batch(
        state,
        target,
        (effect,),
        application_event=application_event,
        immunity_passed=immunity_passed,
        resistance_passed=resistance_passed,
    )


def _dot_is_resguardo_eligible(dot: DotState) -> bool:
    if (
        not dot.removable
        or dot.unremovable
        or dot.protected
        or dot.fixed_mechanic
        or dot.boss_protected
    ):
        return False
    return dot.resguardo_eligible is not False


def apply_dot_stacks(
    state: Combat,
    target: Fighter,
    *,
    kind: str,
    snapshots: list[Decimal] | tuple[Decimal, ...],
    source: str,
    duration: int,
    application_event: str,
    immunity_passed: bool = True,
    resistance_passed: bool = True,
    removable: bool = True,
    protected: bool = False,
    unremovable: bool = False,
    fixed_mechanic: bool = False,
    boss_protected: bool = False,
    resguardo_eligible: bool | None = None,
    stack_cap: int | None = None,
) -> bool:
    """Add one DoT application, respecting Resguardo before stack mutation."""
    if not snapshots or duration <= 0 or not immunity_passed or not resistance_passed:
        return False
    dots = state.dot_states.get(target.id, [])
    if kind == "poison" and duration > 0:
        applier = state.fighters.get(_resolve_fighter_key(state, source))
        if applier is not None and applier.passives and _set_happens(
            state, applier, "fosso", 2, f"set:fosso:{source}:{application_event}"
        ):
            duration += 1
    current = next((dot for dot in dots if dot.kind == kind), None)
    cap = max(1, stack_cap or _DOT_STACK_CAPS.get(kind, 3))
    candidate = DotState(
        kind,
        0,
        duration,
        snapshots[0],
        source,
        [],
        removable,
        protected,
        unremovable,
        fixed_mechanic,
        boss_protected,
        resguardo_eligible,
        stack_cap=cap,
    )
    if application_event in state.blocked_application_events:
        return False
    if _dot_is_resguardo_eligible(candidate) and _pure_against(target, f"dot:{kind}"):
        return False
    if (
        target.ward_charges > 0
        and target.ward_remaining > 0
        and _dot_is_resguardo_eligible(candidate)
    ):
        _consume_ward(target)
        state.blocked_application_events.append(application_event)
        return False
    if _dot_is_resguardo_eligible(candidate) and _set_ignores(state, target):
        return False

    if current is None:
        current = candidate
        current.instance_id, _ = _next_instance_id(state, "d")
        current.application_event = application_event
        if target.id not in state.dot_states:
            state.dot_states[target.id] = dots
        dots.append(current)
    existing_snapshots = current.stack_snapshots or [
        current.snapshot_attack
    ] * current.stacks
    merged = list(existing_snapshots)
    for snapshot in snapshots:
        while len(merged) >= cap:
            merged.pop(0)
        merged.append(snapshot)
    current.stack_snapshots = merged
    current.snapshot_attack = merged[0]
    current.stacks = len(merged)
    current.remaining = duration
    current.source = source
    current.removable = removable
    current.protected = protected
    current.unremovable = unremovable
    current.fixed_mechanic = fixed_mechanic
    current.boss_protected = boss_protected
    current.resguardo_eligible = resguardo_eligible
    current.application_event = application_event
    current.stack_cap = cap
    if not fixed_mechanic:
        _passive_veil(state, target)
    return True


# Frascos bebidos (ou passados na arma), sem nada a escolher.
_SELF_FAMILIES = frozenset(
    {
        ConsumableFamily.HEALING,
        ConsumableFamily.PROTECTION,
        ConsumableFamily.WARDING,
        ConsumableFamily.BLOOD_STONE,
        ConsumableFamily.DEW,
        ConsumableFamily.WAR,
        ConsumableFamily.FURY,
        ConsumableFamily.WIND,
        ConsumableFamily.GAZE,
        ConsumableFamily.WALL,
        ConsumableFamily.COLOSSUS,
        ConsumableFamily.LAST_BREATH,
        ConsumableFamily.OIL,
        ConsumableFamily.HUNT_OIL,
        ConsumableFamily.DUEL,
        ConsumableFamily.GRAND,
    }
)
# Arremessáveis: basta escolher o inimigo (o Dissipador pede também o efeito).
_THROWN_FAMILIES = ENEMY_FAMILIES - {ConsumableFamily.DISPELLER}


def consumable_effect_options(
    state: Combat, item_id: str, *, target_id: str = "player"
) -> tuple[tuple[str, str], ...]:
    """Return stable IDs for currently selectable effects, not display indexes."""
    item = definition(item_id)
    if (
        item is None
        or not state.external_consumables_allowed
        or target_id not in state.fighters
    ):
        return ()
    if item.family in {ConsumableFamily.PURIFICATION, ConsumableFamily.PURITY}:
        return tuple(
            (option.effect_id, option.label)
            for option in _effect_removal_options_for_target(
                state, "purification", target_id
            )
        )
    if item.family == ConsumableFamily.ANTIDOTE:
        return tuple(
            (option.effect_id, option.label)
            for option in _dot_removal_options_for_target(state, target_id)
        )
    if item.family == ConsumableFamily.DISPELLER and (target_id != "player" or state.pvp_mode):
        return tuple(
            (option.effect_id, option.label)
            for option in _effect_removal_options_for_target(state, "dispel", target_id)
        )
    return ()


def _dot_is_removable(dot: DotState) -> bool:
    return bool(
        dot.stacks > 0
        and dot.remaining > 0
        and dot.removable
        and not dot.unremovable
        and not dot.protected
        and not dot.fixed_mechanic
        and not dot.boss_protected
    )


def _dot_removal_options_for_target(
    state: Combat, target_id: str
) -> tuple[CombatEffectRemovalOption, ...]:
    options = []
    for index, dot in enumerate(state.dot_states.get(target_id, ())):
        if not _dot_is_removable(dot):
            continue
        options.append(
            CombatEffectRemovalOption(
                target_id,
                _dot_token(dot, index),
                f"dot:{dot.kind}",
                dot.stacks,
                dot.remaining,
                True,
            )
        )
    return tuple(options)


def _effect_removal_options_for_target(
    state: Combat, component: str, target_id: str
) -> tuple[CombatEffectRemovalOption, ...]:
    target = state.fighters.get(target_id)
    if target is None:
        return ()
    options: list[CombatEffectRemovalOption] = []
    if component == "purification":
        options.extend(_dot_removal_options_for_target(state, target_id))
    for index, effect in enumerate(target.effects):
        eligible = (
            purifiable(effect)
            if component == "purification"
            else dissipatable(effect)
            if component == "dispel"
            else False
        )
        if eligible:
            options.append(
                CombatEffectRemovalOption(
                    target_id,
                    _effect_token(effect, index),
                    f"effect:{effect.id}",
                    effect.stacks,
                    effect.remaining,
                    effect.stackable,
                )
            )
    return tuple(options)


def action_effect_removal_options(
    state: Combat,
    action_id: str,
    *,
    target_id: str | None = None,
    actor_key: str | None = None,
) -> tuple[CombatEffectRemovalOption, ...]:
    """Expose only currently valid, stable effect selections for an Action."""
    actor_key = actor_key or active_player_key(state)
    if actor_key is None:
        return ()
    action = player_actions_for(state, actor_key).get(action_id)
    if action is None or action.effect_removal is None:
        return ()
    targets = _resolve_action_targets(state, actor_key, action, target_id)
    actor_side = _fighter_side(state, actor_key)
    options = []
    for target_key in targets:
        target_side = _fighter_side(state, target_key)
        if action.effect_removal.kind == "purification" and target_side != actor_side:
            continue
        if action.effect_removal.kind == "dispel" and target_side == actor_side:
            continue
        options.extend(
            _effect_removal_options_for_target(
                state, action.effect_removal.kind, target_key
            )
        )
    return tuple(options)


def _effect_display_name(state: Combat, target_id: str, selection: str) -> str:
    if selection.startswith("dot:"):
        return {
            "dot:poison": "Veneno",
            "dot:bleed": "Sangramento",
            "dot:burn": "Queimadura",
        }.get(selection, "Dano ao Longo do Tempo")
    effect_id = selection.removeprefix("effect:")
    actions = state.enemy_actions if target_id != "player" else state.player_actions
    action = actions.get(effect_id)
    if action is not None:
        return action.name
    return "Efeito Negativo" if target_id == "player" else "Efeito Positivo"


def combat_consumable_options(
    state: Combat,
    item_ids: tuple[str, ...] | list[str],
    *,
    budget_limit: int | None = None,
    actor_key: str | None = None,
) -> tuple[CombatConsumableOption, ...]:
    """Project stock-backed, currently valid actions for a combat screen."""
    actor_key = actor_key or active_player_key(state) or "player"
    actor = state.fighters.get(actor_key)
    if actor is None:
        return ()
    if not state.external_consumables_allowed:
        return ()
    options: list[CombatConsumableOption] = []
    for item_id in sorted(set(item_ids)):
        item = definition(item_id)
        if item is None or item.use_context is not UseContext.COMBAT_PVE:
            continue
        if item.family in _SELF_FAMILIES:
            if combat_consumable_usable(
                state, item_id, target_id=actor_key, budget_limit=budget_limit,
                actor_key=actor_key,
            ):
                options.append(CombatConsumableOption(item_id, actor_key, None, item.name))
        elif item.family in _THROWN_FAMILIES:
            options.extend(
                CombatConsumableOption(item_id, target_id, None, f"{item.name} · {target.name}")
                for target_id, target in state.fighters.items()
                if combat_consumable_usable(
                    state, item_id, target_id=target_id, budget_limit=budget_limit,
                    actor_key=actor_key,
                )
            )
        elif item.family in CLEANSE_FAMILIES:
            for effect_id, selection in consumable_effect_options(
                state, item_id, target_id=actor_key
            ):
                if combat_consumable_usable(
                    state,
                    item_id,
                    target_id=actor_key,
                    effect_id=effect_id,
                    budget_limit=budget_limit,
                    actor_key=actor_key,
                ):
                    options.append(
                        CombatConsumableOption(
                            item_id,
                            actor_key,
                            effect_id,
                            f"{item.name} · {_effect_display_name(state, actor_key, selection)}",
                        )
                    )
        elif item.family == ConsumableFamily.DISPELLER:
            for target_id, target in state.fighters.items():
                if (
                    _fighter_side(state, target_id) == _fighter_side(state, actor_key)
                    or target_id == actor_key
                    or target.hp <= 0
                ):
                    continue
                for effect_id, selection in consumable_effect_options(
                    state, item_id, target_id=target_id
                ):
                    if combat_consumable_usable(
                        state,
                        item_id,
                        target_id=target_id,
                        effect_id=effect_id,
                        budget_limit=budget_limit,
                        actor_key=actor_key,
                    ):
                        options.append(
                            CombatConsumableOption(
                                item_id,
                                target_id,
                                effect_id,
                                f"{item.name} · {target.name} · "
                                f"{_effect_display_name(state, target_id, selection)}",
                            )
                        )
    return tuple(options)


def _deal_damage(
    target: Fighter,
    amount: Decimal | int,
    *,
    absorbed_sources: list[str] | None = None,
) -> tuple[Decimal, Decimal]:
    incoming = max(D(0), D(amount))
    absorbed = D(0)
    remaining = incoming
    layers: list[BarrierLayer] = []
    depleted: list[BarrierLayer] = []
    # FIFO by source application order is deterministic; refreshes replace in
    # place. No canonical source-order rule exists, so this is a stable engine
    # policy that preserves the legacy single-layer behavior.
    for layer in target.barrier_layers:
        if layer.value <= ZERO or layer.remaining == 0:
            depleted.append(layer)
            continue
        if remaining <= ZERO:
            layers.append(layer)
            continue
        consumed = min(layer.value, remaining)
        if consumed > ZERO and absorbed_sources is not None and layer.source_label:
            if layer.source_label not in absorbed_sources:
                absorbed_sources.append(layer.source_label)
        remaining -= consumed
        absorbed += consumed
        layer_remaining = layer.value - consumed
        if layer_remaining > ZERO:
            layers.append(replace(layer, value=layer_remaining))
        else:
            depleted.append(layer)
    target.barrier_layers[:] = layers
    target._remove_barrier_linked_effects(tuple(depleted))
    hp_damage = min(max(D(0), target.hp), remaining)
    target.hp = max(D(0), target.hp - hp_damage)
    return hp_damage, absorbed


def _remove_barrier_bound_effects(
    state: Combat,
    fighter: Fighter,
    source: BarrierLayer | str,
) -> None:
    if isinstance(source, BarrierLayer):
        linked = set(source.bound_effect_ids)
        action_id = source.effect_definition_id
        if action_id is None and source.source_label:
            action_id = source.source_label.rsplit(":", 1)[-1]
    else:
        if not source:
            return
        linked = set()
        action_id = source.rsplit(":", 1)[-1]
    action = state.enemy_actions.get(action_id or "") or state.player_actions.get(
        action_id or ""
    )
    if action is not None:
        linked.update(action.barrier_bound_effect_ids)
    retained = {
        effect_id
        for layer in fighter._active_barrier_layers()
        for effect_id in layer.bound_effect_ids
    }
    linked -= retained
    if linked:
        fighter.effects = [effect for effect in fighter.effects if effect.id not in linked]


def _advance_barrier_sources(fighter: Fighter) -> tuple[BarrierLayer, ...]:
    active: list[BarrierLayer] = []
    expired: list[BarrierLayer] = []
    for layer in fighter.barrier_layers:
        if layer.value <= ZERO or layer.remaining == 0:
            expired.append(layer)
        elif layer.remaining > 0 and fighter.opportunity > layer.applied_opportunity:
            remaining = layer.remaining - 1
            if remaining == 0:
                expired.append(layer)
            else:
                active.append(replace(layer, remaining=remaining))
        else:
            active.append(layer)
    fighter.barrier_layers[:] = active
    fighter._remove_barrier_linked_effects(tuple(expired))
    return tuple(expired)


def pvp_exhaustion_multiplier(round_number: int) -> Decimal:
    """GDD §13: share of PvP Healing and Barrier kept in one Round."""
    if round_number < 20:
        return D(1)
    if round_number >= 25:
        return D("0.35")
    return D(1) - D("0.10") * (round_number - 19)


def _pvp_adjusted_healing(state: Combat, amount: Decimal) -> Decimal:
    """Apply PVP_HEALING_RATE and then Exhaustion (GDD §13)."""
    if not state.pvp_mode:
        return amount
    return game_ceil(
        amount * PVP_HEALING_RATE * pvp_exhaustion_multiplier(state.round)
    )


# Passivas de equipamento: o que já aconteceu na luta (golpe dado, Barreira usada...).
PASSIVE_STATE_KEY = "passives"
SET_LAST_KIND, SET_ARTS, SET_HURT = "set_last_kind", "set_arts", "set_hurt"
SET_KILL_READY, SET_DEFEND_READY = "set_kill_ready", "set_defend_ready"
SET_SURE_CRIT, SET_BLOCK_TURN = "set_sure_crit", "set_block_turn"


def _passive(state: Combat, fighter: Fighter, passive_id: str) -> Decimal:
    """Valor da passiva; metade entre jogadores, e zero se ela não vale lá."""
    if not fighter.passives:
        return ZERO
    value = fighter.passives.get(passive_id, ZERO)
    if value and state.pvp_mode:
        return value / 2 if passives.PASSIVE_BY_ID[passive_id].works_in_pvp else ZERO
    return value


def _passive_flags(fighter: Fighter) -> dict[str, Any]:
    return fighter.path_state.setdefault(PASSIVE_STATE_KEY, {})


# Estas saem da ação já registrada; as outras acontecem antes de o golpe virar evento.
_AFTER_ACTION_PASSIVES = frozenset(
    {passives.SEDE, passives.VINCULO, passives.ECO, components.RUNE_THIRST}
)


def _passive_event(state: Combat, fighter_key: str, passive_id: str, target: Fighter, **facts):
    actor = state.fighters[fighter_key]
    last = state.events[-1].sequence if state.events else -1
    state.mechanic_events.append(
        CombatEvent(
            len(state.mechanic_events),
            state.round,
            fighter_key,
            f"passive:{passive_id}",
            target.id,
            actor_entity_id=actor.id,
            internal=True,
            anchor=last if passive_id in _AFTER_ACTION_PASSIVES or last < 0 else last + 1,
            **facts,
        )
    )


def _passive_barrier(
    state: Combat, fighter_key: str, passive_id: str, value: Decimal | None = None
) -> None:
    """Muralha, Último Suspiro, Véu Partido e Estandarte, uma vez por luta cada.

    Entre jogadores a Barreira já é cortada pela metade em ``_apply_barrier``.
    """
    fighter = state.fighters[fighter_key]
    value = fighter.passives.get(passive_id, ZERO) if value is None else value
    flags = _passive_flags(fighter) if value else {}
    if not value or fighter.hp <= ZERO or flags.get(passive_id):
        return
    flags[passive_id] = True
    granted = _apply_barrier(
        fighter,
        applier_id=fighter.id,
        effect_definition_id=f"passive.{passive_id}",
        value=game_ceil(
            game_ceil(fighter.stats.hp * value) * _barrier_received_multiplier(state, fighter_key)
        ),
        duration=passives.BARRIER_TURNS,
        applied_opportunity=fighter.opportunity,
        round_number=state.round,
        source_label=f"passive.{passive_id}",
    )
    _passive_event(
        state, fighter_key, passive_id, fighter,
        barrier_value=granted, barrier_total_after=fighter.barrier,
    )


def _passive_veil(state: Combat, target: Fighter) -> None:
    if passives.VEU_PARTIDO in target.passives:
        key = _resolve_fighter_key(state, target.id)
        if key is not None:
            _passive_barrier(state, key, passives.VEU_PARTIDO)


def _group_barrier(state: Combat) -> None:
    """Estandarte 4 peças: o grupo todo começa com a Barreira; dois donos não somam."""
    owners = {
        _fighter_side(state, key): value
        for key, fighter in state.fighters.items()
        if (value := fighter.passives.get(passives.SET_ESTANDARTE_4))
    }
    for key in state.fighters:
        if value := owners.get(_fighter_side(state, key)):
            _passive_barrier(state, key, passives.SET_ESTANDARTE_4, value)


def _set_ignores(state: Combat, target: Fighter) -> bool:
    """Véu 4 peças: o primeiro efeito negativo da luta não pega (não vale entre jogadores)."""
    if not _passive(state, target, passives.SET_VEU_4):
        return False
    key = _resolve_fighter_key(state, target.id)
    if key is None or _passive_flags(target).get(passives.SET_VEU_4):
        return False
    _passive_flags(target)[passives.SET_VEU_4] = True
    _passive_event(state, key, passives.SET_VEU_4, target)
    return True


def _passive_chance(state: Combat, chance: Decimal, purpose: str) -> bool:
    if chance <= ZERO:
        return False
    rng = CombatRng(state.id, state.rng_cursor)
    hit = rng.chance(chance, purpose)
    state.rng_cursor = rng.cursor
    return hit


def _passive_heal(
    state: Combat, source_key: str, target_key: str, passive_id: str, amount: Decimal
) -> None:
    target = state.fighters[target_key]
    healed = min(
        (amount * healing_received_multiplier(state, target_key)).quantize(D(1), ROUND_HALF_UP),
        target.stats.hp - target.hp,
    )
    _set_overheal(
        state, target_key,
        (amount * healing_received_multiplier(state, target_key)) - (target.stats.hp - target.hp),
    )
    if target.hp <= ZERO or healed <= ZERO:
        return
    target.hp += healed
    _passive_event(state, source_key, passive_id, target, healed=healed)


def _passive_bond(state: Combat, healer_key: str, healed: Decimal) -> None:
    """Vínculo: uma cura extra para o aliado de menor fração de HP."""
    healer = state.fighters[healer_key]
    # A cura de origem já veio cortada entre jogadores; por isso o valor inteiro aqui.
    value = healer.passives.get(passives.VINCULO, ZERO)
    if not value or healed <= ZERO:
        return
    side = _fighter_side(state, healer_key)
    hurt = [
        (fighter.hp / fighter.stats.hp, fighter.id, key)
        for key, fighter in state.fighters.items()
        if key != healer_key
        and _fighter_side(state, key) == side
        and ZERO < fighter.hp < fighter.stats.hp
    ]
    if hurt:
        _passive_heal(state, healer_key, min(hurt)[2], passives.VINCULO, healed * value)


def _set_value(state: Combat, fighter: Fighter, key: str, pieces: int) -> Decimal:
    return _passive(state, fighter, f"conjunto_{key}_{pieces}")


def _set_happens(state: Combat, fighter: Fighter, key: str, pieces: int, purpose: str) -> bool:
    """Efeito de "sim ou não": sempre contra criaturas, metade das vezes entre jogadores."""
    value = _set_value(state, fighter, key, pieces)
    if not value:
        return False
    return not state.pvp_mode or _passive_chance(state, D("0.5"), purpose)


def _set_barrier(state: Combat, fighter_key: str, passive_id: str, value: Decimal) -> None:
    """Barreira de set, que pode repetir na mesma luta. O corte do PvP é da própria Barreira."""
    fighter = state.fighters[fighter_key]
    if value <= ZERO or fighter.hp <= ZERO:
        return
    granted = _apply_barrier(
        fighter,
        applier_id=fighter.id,
        effect_definition_id=f"passive.{passive_id}",
        value=game_ceil(D(value) * _barrier_received_multiplier(state, fighter_key)),
        duration=passives.BARRIER_TURNS,
        applied_opportunity=fighter.opportunity,
        round_number=state.round,
        source_label=f"passive.{passive_id}",
    )
    _passive_event(
        state, fighter_key, passive_id, fighter,
        barrier_value=granted, barrier_total_after=fighter.barrier,
    )


def _set_overheal(state: Combat, fighter_key: str, excess: Decimal) -> None:
    fighter = state.fighters[fighter_key]
    limit = fighter.passives.get("conjunto_hemrath_4", ZERO) if fighter.passives else ZERO
    if limit and excess > ZERO:
        _set_barrier(
            state, fighter_key, "conjunto_hemrath_4",
            min(excess, game_ceil(fighter.stats.hp * limit)),
        )


def _set_strike_bonus(
    state: Combat, actor: Fighter, target: Fighter, is_art: bool
) -> Decimal:
    flags = actor.path_state.get(PASSIVE_STATE_KEY, {})
    bonus = ZERO
    if _has_valid_normal_debuff(target):
        bonus += _set_value(state, actor, "nharvek", 2)
    if actor.barrier > ZERO:
        bonus += _set_value(state, actor, "korvann", 4)
    last = flags.get(SET_LAST_KIND)
    if last and last != ("art" if is_art else "basic"):
        bonus += _set_value(state, actor, "vaelith", 4)
    if flags.get(SET_KILL_READY):
        bonus += _set_value(state, actor, "cripta", 4)
    if flags.get(SET_DEFEND_READY):
        bonus += _set_value(state, actor, "sentinela_vigia", 4)
    poison = sum(
        dot.stacks for dot in state.dot_states.get(target.id, ())
        if dot.kind == "poison" and dot.remaining > 0
    )
    if poison >= 2:
        bonus += _set_value(state, actor, "fosso", 4)
    if target.hp > target.stats.hp * D("0.90"):
        bonus += _set_value(state, actor, "meridiano", 2)
    if not flags.get(SET_HURT):
        bonus += _set_value(state, actor, "meridiano", 4)
    if actor.hp < actor.stats.hp * D("0.50"):
        bonus += _set_value(state, actor, "bastilha", 2)
    if is_art:
        bonus += _set_value(state, actor, "arquivo", 2)
        if (int(flags.get(SET_ARTS, 0)) + 1) % 3 == 0:
            bonus += _set_value(state, actor, "arquivo", 4)
    return bonus + _set_value(state, actor, "camara", 2) + _set_value(state, actor, "camara", 4)


def _sets_after_action(
    state: Combat, actor_key: str, action_id: str, action: Action,
    rows: list, hostile: list,
) -> None:
    actor = state.fighters[actor_key]
    flags = _passive_flags(actor)
    is_art = _is_art_action(action_id, action)
    if action.coefficient > ZERO:
        flags[SET_LAST_KIND] = "art" if is_art else "basic"
        if is_art:
            flags[SET_ARTS] = int(flags.get(SET_ARTS, 0)) + 1
    flags.pop(SET_HURT, None)
    if actor.hp <= ZERO:
        return
    fallen = any(
        event.effective_damage > 0
        and state.fighters[_resolve_fighter_key(state, event.target)].hp <= ZERO
        for event in hostile
    )
    if fallen:
        if fury := _set_value(state, actor, "hemrath", 2):
            _apply_class_mechanic_buff(
                actor, mechanic="conjunto_hemrath_2", stat="attack", magnitude=fury, duration=2
            )
        if reap := _set_value(state, actor, "cripta", 2):
            _passive_heal(
                state, actor_key, actor_key, "conjunto_cripta_2", actor.stats.hp * reap
            )
        if "conjunto_cripta_4" in actor.passives:
            flags[SET_KILL_READY] = True
    if any(event.critical for event in hostile) and _set_happens(
        state, actor, "azharel", 4, f"set:azharel:{actor_key}:{action_id}"
    ):
        actions = player_actions_for(state, actor_key)
        for key, deadline in actor.cooldowns.items():
            option = actions.get(key)
            if (
                key != action_id and option is not None and _is_art_action(key, option)
                and deadline > actor.opportunity
            ):
                actor.cooldowns[key] = deadline - 1
                _passive_event(state, actor_key, "conjunto_azharel_4", actor)
                break
    drained = D(sum(event.effective_damage for event in hostile))
    if actor.hp < actor.stats.hp * D("0.50") and drained > ZERO:
        if leech := _set_value(state, actor, "bastilha", 4):
            _passive_heal(state, actor_key, actor_key, "conjunto_bastilha_4", drained * leech)
    if zeal := _set_value(state, actor, "santuario", 4):
        side = _fighter_side(state, actor_key)
        for event in rows:
            key = _resolve_fighter_key(state, event.target)
            if (
                event.effective_healing > ZERO and key is not None and key != actor_key
                and _fighter_side(state, key) == side
            ):
                _apply_class_mechanic_buff(
                    state.fighters[key], mechanic="conjunto_santuario_4", stat="attack",
                    magnitude=zeal, duration=2,
                )


def _set_on_block(state: Combat, attacker: Fighter, target: Fighter, target_key: str) -> None:
    if weaken := _set_value(state, target, "nharvek", 4):
        effect_id = f"conjunto.nharvek.{target.id}"
        attacker.effects[:] = [e for e in attacker.effects if e.id != effect_id]
        attacker.effects.append(
            Effect(effect_id, "attack", weaken, 2, attacker.opportunity, kind="debuff")
        )
    if wall := target.passives.get("conjunto_pedreira_4", ZERO):
        flags = _passive_flags(target)
        if flags.get(SET_BLOCK_TURN) != target.opportunity:
            flags[SET_BLOCK_TURN] = target.opportunity
            _set_barrier(
                state, target_key, "conjunto_pedreira_4", game_ceil(target.stats.hp * wall)
            )


def _set_on_defend(state: Combat, actor_key: str) -> None:
    actor = state.fighters[actor_key]
    if not actor.passives:
        return
    if "conjunto_sentinela_vigia_4" in actor.passives:
        _passive_flags(actor)[SET_DEFEND_READY] = True
    if guard := actor.passives.get("conjunto_korvann_2", ZERO):
        _set_barrier(
            state, actor_key, "conjunto_korvann_2", game_ceil(actor.stats.hp * guard)
        )


def _set_cleanse_one(state: Combat, fighter: Fighter) -> None:
    dots = state.dot_states.get(fighter.id, [])
    for index, dot in enumerate(dots):
        if not (dot.unremovable or dot.fixed_mechanic or dot.protected) and dot.removable:
            del dots[index]
            return
    for index, effect in enumerate(fighter.effects):
        if effect.kind == "debuff" and not effect.fixed_mechanic and effect.remaining > 0:
            del fighter.effects[index]
            return


def _set_after_flask(state: Combat, actor_key: str, family) -> None:
    actor = state.fighters[actor_key]
    if not actor.passives:
        return
    if family in {ConsumableFamily.HEALING, ConsumableFamily.LAST_BREATH} and _set_happens(
        state, actor, "enfermaria", 2, f"set:enfermaria:{actor_key}:{state.version}"
    ):
        _set_cleanse_one(state, actor)
    if shell := actor.passives.get("conjunto_enfermaria_4", ZERO):
        _set_barrier(
            state, actor_key, "conjunto_enfermaria_4", game_ceil(actor.stats.hp * shell)
        )
    if _set_happens(state, actor, "cisterna", 4, f"set:cisterna:{actor_key}:{state.version}"):
        _hasten_arts_on_defend(state, actor_key)


def _apply_passive_strike(
    state: Combat, actor: Fighter, target: Fighter, entry: dict, is_art: bool = False
) -> None:
    """Passivas que aumentam o dano de um golpe direto num inimigo."""
    flags = actor.path_state.get(PASSIVE_STATE_KEY, {})
    bonus = ZERO
    if _has_valid_negative_effect(state, target):
        bonus += _passive(state, actor, passives.ALGOZ)
        bonus += _passive(state, actor, passives.SET_VEU_2)
        bonus += _passive(
            state, actor, passives.CARNICEIRO
        ) * _distinct_valid_negative_effect_count(state, target)
    if target.hp < target.stats.hp * passives.EXECUTOR_HP:
        bonus += _passive(state, actor, passives.EXECUTOR)
    if not flags.get(passives.PRIMEIRO_SANGUE):
        bonus += _passive(state, actor, passives.PRIMEIRO_SANGUE)
    for passive_id in (passives.CONTRAGOLPE, passives.REVIDE, passives.SET_VIGILIA_4):
        if flags.get(passive_id):
            bonus += _passive(state, actor, passive_id)
    bonus += _set_strike_bonus(state, actor, target, is_art)
    entry["damage_power"] *= D(1) + bonus


def _passives_after_action(
    state: Combat, actor_key: str, action_id: str, action: Action, instance_id: str
) -> None:
    """Uma vez por ação, com todos os golpes e alvos já resolvidos."""
    actor = state.fighters[actor_key]
    if not actor.passives:
        return
    side = _fighter_side(state, actor_key)
    rows = [
        event
        for event in state.events
        if event.actor_entity_id == actor.id
        and event.action_instance_id == instance_id
        and event.action == action_id
    ]
    hostile = [
        event
        for event in rows
        if (key := _resolve_fighter_key(state, event.target)) is not None
        and _fighter_side(state, key) != side
    ]
    if actor.hp > ZERO:
        drained = D(sum(event.effective_damage for event in hostile))
        # Sede e Vínculo saem de um valor que o corte de cura entre jogadores já reduz.
        thirst = actor.passives.get(passives.SEDE, ZERO)
        if thirst and drained > ZERO:
            _passive_heal(
                state, actor_key, actor_key, passives.SEDE,
                _pvp_adjusted_healing(state, drained * thirst)
                if state.pvp_mode
                else drained * thirst,
            )
        # Runa da Sede: só do dano em criaturas.
        hunted = D(sum(
            event.effective_damage for event in hostile
            if not state.fighters[_resolve_fighter_key(state, event.target)].character_class
        ))
        if (runic := actor.passives.get(components.RUNE_THIRST, ZERO)) and hunted > ZERO:
            _passive_heal(
                state, actor_key, actor_key, components.RUNE_THIRST, hunted * runic
            )
        fervor = _passive(state, actor, passives.IMPETO)
        if fervor and any(event.critical for event in hostile):
            _apply_class_mechanic_buff(
                actor,
                mechanic=passives.IMPETO,
                stat="attack",
                magnitude=fervor,
                duration=passives.IMPETO_TURNS,
                effect_id=passives.IMPETO_EFFECT,
            )
    _passive_bond(state, actor_key, sum((event.effective_healing for event in rows), ZERO))
    _sets_after_action(state, actor_key, action_id, action, rows, hostile)
    if (
        action_id in actor.cooldowns
        and _is_art_action(action_id, action)
        and _passive_chance(
            state, _passive(state, actor, passives.ECO), f"passive:eco:{actor_key}:{action_id}"
        )
    ):
        actor.cooldowns.pop(action_id)
        _passive_event(state, actor_key, passives.ECO, actor)


HUNT_OIL_KEY = "consumable_hunt_oil"
DUEL_GUARD_STAT, GAG_STAT = "guarda_de_duelo", "mordaca"


def _component_damage(
    state: Combat, source_key: str | None, target: Fighter, amount: Decimal | int
) -> Decimal | int:
    """Runas, Encantamentos e frascos da fase 4b que mudam o dano entre os dois lados."""
    source = state.fighters.get(source_key) if source_key is not None else None
    target_key = _resolve_fighter_key(state, target.id)
    if (
        source is None
        or target_key is None
        or _fighter_side(state, source_key) == _fighter_side(state, target_key)
    ):
        return amount
    between_players = bool(source.character_class and target.character_class)
    bonus = less = ZERO
    if target.elite or target.boss:
        bonus += source.passives.get(components.RUNE_HUNTER, ZERO)
        if int(source.path_state.get(HUNT_OIL_KEY, 0)) > 0:
            bonus += HUNT_OIL_BONUS
    if between_players:
        bonus += source.passives.get(components.RUNE_DUELIST, ZERO)
        less += target.passives.get(components.RUNE_CUIRASS, ZERO)
        less += sum(
            (effect.magnitude for effect in target.effects
             if effect.stat == DUEL_GUARD_STAT and effect.remaining > 0),
            ZERO,
        )
    if target.hp < target.stats.hp * components.THRESHOLD_HP:
        bonus += source.passives.get(components.ENCHANT_EXECUTION, ZERO)
    if source.hp < source.stats.hp * components.THRESHOLD_HP:
        bonus += source.passives.get(components.ENCHANT_RETORT, ZERO)
    if not bonus and not less:
        return amount
    return game_ceil(D(amount) * (D(1) + bonus) * (D(1) - less))


def _deal_combat_damage(
    state: Combat,
    target_key: str,
    amount: Decimal | int,
    *,
    source_key: str | None = None,
    absorbed_sources: list[str] | None = None,
) -> tuple[Decimal, Decimal]:
    target = state.fighters[target_key]
    if (
        target.path_state.get(FLEE_MITIGATION_KEY)
        and source_key is not None
        and _fighter_side(state, source_key) == "enemy"
    ):
        amount = game_ceil(D(amount) * D("0.50"))
    if state.pvp_mode and state.round >= 26:
        # §13: Final Damage from Round 26 on, with no artificial cap.
        amount = game_ceil(
            D(amount) * (D(1) + D("0.10") * (state.round - 25))
        )
    if target.passives and target.hp < target.stats.hp * passives.PELE_DE_CINZA_HP:
        amount = game_ceil(
            D(amount) * (D(1) - _passive(state, target, passives.PELE_DE_CINZA))
        )
    amount = _component_damage(state, source_key, target, amount)
    if target.passives and source_key != target_key:
        risk = sum(
            (D(taken) for pieces, taken in content_sets.CAMARA_TAKEN.items()
             if _set_value(state, target, "camara", pieces)),
            ZERO,
        )
        if risk:
            amount = game_ceil(D(amount) * (D(1) + risk / (2 if state.pvp_mode else 1)))
    hp_before = target.hp
    layers_before = tuple(target.barrier_layers)
    actual_damage, barrier_absorbed = _deal_damage(
        target, amount, absorbed_sources=absorbed_sources
    )
    if actual_damage > ZERO and "conjunto_meridiano_4" in target.passives:
        _passive_flags(target)[SET_HURT] = True
    last_breath = (
        hp_before > ZERO
        and target.hp <= ZERO
        and _passive(state, target, passives.ULTIMO_SUSPIRO) > ZERO
        and not _passive_flags(target).get(passives.ULTIMO_SUSPIRO)
    )
    if last_breath:
        target.hp = D(1)
        actual_damage = max(ZERO, hp_before - 1)
    remaining_identities = {
        (layer.legacy, layer.applier_id, layer.effect_definition_id, layer.source_label)
        for layer in target.barrier_layers
    }
    for layer in layers_before:
        identity = (
            layer.legacy,
            layer.applier_id,
            layer.effect_definition_id,
            layer.source_label,
        )
        if identity not in remaining_identities:
            _remove_barrier_bound_effects(state, target, layer)
    if last_breath:
        _passive_barrier(state, target_key, passives.ULTIMO_SUSPIRO)
    threshold = target.stats.hp * D("0.50")
    if hp_before > threshold and target.hp <= threshold:
        _grant_vigilia_retaliation(state, target_key, source_key)
    _grant_vigia_recuo_instintivo(state, target_key, reason="hp_loss")
    _grant_nv55_hp_threshold_effects(state, target_key, reason="hp_loss")
    if hp_before > ZERO and target.hp <= ZERO:
        _clear_class_mechanics_for_death(state, target_key)
    return actual_damage, barrier_absorbed


def _begin_turn(state: Combat) -> None:
    if state.result or not state.order:
        return
    actor_key = state.order[state.turn_index]
    actor = state.fighters[actor_key]
    actor.opportunity += 1
    actor.defending = False
    state.turn_deadline = (
        turn_clock.now() + turn_clock.TURN_SECONDS
        if _is_player_turn_actor(state, actor_key)
        else None
    )
    guard_integrity = actor.path_state.get("guard_integrity_debuff")
    if (
        isinstance(guard_integrity, dict)
        and str(guard_integrity.get("combat_id", "")) == str(state.id)
        and actor.opportunity >= int(guard_integrity.get("expires_opportunity", 0))
    ):
        actor.path_state.pop("guard_integrity_debuff", None)
    for fighter_key, fighter in state.fighters.items():
        if fighter.hp > ZERO and fighter.hp <= fighter.stats.hp * D("0.50"):
            _grant_vigilia_retaliation(state, fighter_key)
        if fighter.hp > ZERO:
            _grant_vigia_recuo_instintivo(
                state, fighter_key, reason="first_combat_observation"
            )
        _grant_nv55_hp_threshold_effects(
            state, fighter_key, reason="first_combat_observation"
        )
    if _is_player_turn_actor(state, actor_key) and state.prepared_action is not None:
        state.response_window_seen = True


def _clear_prepared_action(state: Combat) -> None:
    state.prepared_action = None
    state.prepared_source = None
    state.prepared_target = None
    state.prepared_action_instance_id = None
    state.resolving_prepared = False
    state.response_window_seen = False


def _cooldown_deadline(
    state: Combat, actor_key: str, actor: Fighter, action: Action
) -> int:
    # Contagem visível = contagem real: uma Arte de CD N usada na oportunidade T mostra
    # (N) em T+1, (N-1) em T+2... e volta a ficar disponível em T+N+1. É a mesma regra
    # de ``blocked_opportunities`` (N oportunidades bloqueadas depois do uso).
    if action.cooldown is not None:
        # Só as Artes do lado do jogador: inimigos/chefes mantêm o ritmo canônico.
        extra = 1 if _is_player_turn_actor(state, actor_key) else 0
        return actor.opportunity + action.cooldown + extra
    return actor.opportunity + action.blocked_opportunities + 1


def _hasten_arts_on_defend(state: Combat, actor_key: str) -> None:
    """Defender adianta em 1 turno a recarga das Artes."""
    if not _is_player_turn_actor(state, actor_key):
        return
    actor = state.fighters[actor_key]
    actions = player_actions_for(state, actor_key)
    for key, deadline in actor.cooldowns.items():
        action = actions.get(key)
        if action is not None and _is_art_action(key, action) and deadline > actor.opportunity:
            actor.cooldowns[key] = deadline - 1


def _has_talent(actor: Fighter, slug: str) -> bool:
    return f"talent.{actor.character_class}.{slug}" in actor.talent_ids


# Hemário: com 40% de HP ou menos, cura esta parte do dano, até o teto do HP Máximo por ação.
HEMARIO_VAMPIRISM = D("0.10")
HEMARIO_HEAL_CAP = D("0.025")
# Talentos que dão AGI ou DEF depois de um gatilho: 1 turno e 5% não chegavam a valer um golpe.
TALENT_AGILITY_BUFF = D("0.10")
TALENT_DEFENSE_BUFF = D("0.10")
TALENT_BUFF_TURNS = 2
GUARDA_PREPARADA_BARRIER = D("0.04")
GUARDA_PREPARADA_TURNS = 2


def _apply_class_mechanic_buff(
    actor: Fighter,
    *,
    mechanic: str,
    stat: str,
    magnitude: Decimal,
    duration: int = 1,
    effect_id: str | None = None,
    stat_modifier_mode: str = "multiplicative",
) -> None:
    resolved_effect_id = effect_id or f"class_mechanic.{mechanic}.{stat}"
    existing = next(
        (effect for effect in actor.effects if effect.id == resolved_effect_id), None
    )
    if existing is None:
        actor.effects.append(
            Effect(
                resolved_effect_id,
                stat,
                magnitude,
                duration,
                actor.opportunity,
                kind="buff",
                stat_modifier_mode=stat_modifier_mode,
            )
        )
        return
    existing.magnitude = magnitude
    existing.remaining = duration
    existing.applied_opportunity = actor.opportunity
    existing.stat_modifier_mode = stat_modifier_mode


def _retaliation_duration(actor: Fighter) -> int:
    talent_bonus = 1 if _has_talent(actor, "retaliacao_persistente") else 0
    return max(
        1,
        RETALIATION_DURATION + max(0, actor.retaliation_duration_bonus, talent_bonus),
    )


def _retaliation_active(actor: Fighter) -> bool:
    return actor.retaliation_charges > 0 and actor.retaliation_remaining > 0


def _clear_retaliation(actor: Fighter) -> None:
    actor.retaliation_charges = 0
    actor.retaliation_remaining = 0
    actor.retaliation_applied_opportunity = 0
    actor.retaliation_activation_id = ""
    actor.retaliation_source_type = ""
    actor.retaliation_source_event_id = ""
    actor.retaliation_source_actor_id = ""


def _retaliation_event(
    state: Combat,
    *,
    actor_key: str,
    target_id: str,
    kind: str,
    activation_id: str,
    source_type: str,
    source_event_id: str,
    source_actor_id: str,
    remaining: int,
) -> None:
    state.mechanic_events.append(
        CombatEvent(
            len(state.mechanic_events),
            state.round,
            actor_key,
            f"retaliation:{kind}",
            target_id,
            actor_entity_id=state.fighters[actor_key].id,
            retaliation_event=kind,
            retaliation_activation_id=activation_id,
            retaliation_source_type=source_type,
            retaliation_source_event_id=source_event_id,
            retaliation_source_actor_id=source_actor_id,
            retaliation_remaining=remaining,
            internal=True,
        )
    )


def _grant_retaliation(
    state: Combat,
    *,
    target_key: str,
    source_actor: Fighter,
    source_event_id: str,
    source_type: str = "defender",
) -> None:
    target = state.fighters[target_key]
    if target.character_class != "sentinela" or target.hp <= ZERO:
        return
    duration = _retaliation_duration(target)
    if _retaliation_active(target):
        target.retaliation_charges = 1
        target.retaliation_remaining = duration
        target.retaliation_applied_opportunity = target.opportunity
        target.retaliation_source_type = source_type
        target.retaliation_source_event_id = source_event_id
        target.retaliation_source_actor_id = source_actor.id
        kind = "refreshed"
    else:
        target.retaliation_charges = 1
        target.retaliation_remaining = duration
        target.retaliation_applied_opportunity = target.opportunity
        target.retaliation_activation_id = (
            f"{state.id.hex}:retaliation:{state.version}:{len(state.events)}:{target.id}"
        )
        target.retaliation_source_type = source_type
        target.retaliation_source_event_id = source_event_id
        target.retaliation_source_actor_id = source_actor.id
        kind = "granted"
    _retaliation_event(
        state,
        actor_key=target_key,
        target_id=target.id,
        kind=kind,
        activation_id=target.retaliation_activation_id,
        source_type=target.retaliation_source_type,
        source_event_id=target.retaliation_source_event_id,
        source_actor_id=target.retaliation_source_actor_id,
        remaining=target.retaliation_remaining,
    )
    if _has_talent(target, "ritmo_de_guarda"):
        _apply_class_mechanic_buff(
            target,
            mechanic="sentinela.ritmo_de_guarda",
            stat="agility",
            magnitude=TALENT_AGILITY_BUFF,
            duration=TALENT_BUFF_TURNS,
            effect_id="talent.sentinela.ritmo_de_guarda.agility",
        )
    if source_type == "defender" and target.selected_path == "bastiao":
        source = "path.bastiao.fortaleza"
        if not (
            any(
                not layer.legacy
                and layer.identity == (target.id, source)
                for layer in target._active_barrier_layers()
            )
        ):
            value = game_ceil(target.stats.hp * D("0.04") * D("1.10"))
            if value > ZERO:
                value = _apply_barrier(
                    target,
                    applier_id=target.id,
                    effect_definition_id=source,
                    value=value,
                    duration=1,
                    applied_opportunity=target.opportunity,
                    round_number=state.round,
                    source_label=source,
                )
                if value > ZERO:
                    state.mechanic_events.append(
                        CombatEvent(
                            len(state.mechanic_events),
                            state.round,
                            target_key,
                            "path.bastiao.fortaleza",
                            target.id,
                            actor_entity_id=target.id,
                            barrier_value=value,
                            barrier_total_after=target.barrier,
                            barrier_duration=1,
                            barrier_applied_source=f"{target.id}:{source}",
                            path_triggers=("bastiao.fortaleza",),
                            internal=True,
                        )
                    )


def _grant_defender_retaliation(
    state: Combat,
    *,
    target_key: str,
    source_actor: Fighter,
    source_event_id: str,
) -> None:
    target = state.fighters[target_key]
    if target.hp <= ZERO or target.character_class != "sentinela":
        return
    _grant_retaliation(
        state,
        target_key=target_key,
        source_actor=source_actor,
        source_event_id=source_event_id,
    )
    if _has_talent(target, "guarda_preparada"):
        _grant_prepared_guard(state, target_key)
    _arm_guard_integrity(state, target_key)


def _grant_prepared_guard(state: Combat, target_key: str) -> None:
    """Guarda Preparada: Defender que segura um golpe deixa uma Barreira pequena."""
    target = state.fighters[target_key]
    source = "talent.sentinela.guarda_preparada"
    value = _apply_barrier(
        target,
        applier_id=target.id,
        effect_definition_id=source,
        value=game_ceil(target.stats.hp * GUARDA_PREPARADA_BARRIER),
        duration=GUARDA_PREPARADA_TURNS,
        applied_opportunity=target.opportunity,
        round_number=state.round,
        source_label=source,
    )
    if value > ZERO:
        state.mechanic_events.append(
            CombatEvent(
                len(state.mechanic_events),
                state.round,
                target_key,
                source,
                target.id,
                actor_entity_id=target.id,
                barrier_value=value,
                barrier_total_after=target.barrier,
                barrier_duration=GUARDA_PREPARADA_TURNS,
                barrier_applied_source=f"{target.id}:{source}",
                path_triggers=("sentinela.guarda_preparada",),
                internal=True,
            )
        )


def _arm_guard_integrity(state: Combat, target_key: str) -> None:
    target = state.fighters[target_key]
    if target.character_class == "sentinela" and _has_talent(target, "guarda_integra"):
        target.path_state["guard_integrity_debuff"] = {
            "combat_id": str(state.id),
            "expires_opportunity": target.opportunity + 1,
        }


def _grant_vigilia_retaliation(
    state: Combat,
    target_key: str,
    source_key: str | None = None,
) -> None:
    target = state.fighters[target_key]
    if (
        target.hp <= ZERO
        or target.character_class != "sentinela"
        or target.hp > target.stats.hp * D("0.50")
        or not _has_talent(target, "vigilia")
        or target.path_state.get("vigilia_retaliation_triggered")
    ):
        return
    target.path_state["vigilia_retaliation_triggered"] = True
    source = state.fighters.get(source_key or "", target)
    _grant_retaliation(
        state,
        target_key=target_key,
        source_actor=source,
        source_event_id=f"{state.id.hex}:{state.version}:{len(state.events)}:vigilia",
        source_type="vigilia",
    )


def _grant_vigia_recuo_instintivo(
    state: Combat, fighter_key: str, *, reason: str
) -> bool:
    fighter = state.fighters[fighter_key]
    if (
        fighter.character_class != "vigia"
        or not _has_talent(fighter, "recuo_instintivo")
        or fighter.stats.hp <= ZERO
        or fighter.hp > fighter.stats.hp * D("0.60")
    ):
        return False
    marker_key = "vigia_recuo_instintivo_used"
    combat_id = str(state.id)
    used = fighter.path_state.get(marker_key)
    if isinstance(used, dict) and used.get("combat_id") == combat_id:
        return False
    fighter.path_state[marker_key] = {
        "combat_id": combat_id,
        "reason": reason,
        "applied_opportunity": fighter.opportunity,
    }
    # Record the first occurrence even if it defeats the Vigia, but never
    # create protection retroactively or on a defeated fighter.
    if fighter.hp > ZERO:
        _apply_class_mechanic_buff(
            fighter,
            mechanic="vigia.recuo_instintivo",
            stat="defense",
            magnitude=D("0.30"),
            duration=4,
        )
    return True


def _grant_nv55_hp_threshold_effects(
    state: Combat, fighter_key: str, *, reason: str
) -> None:
    fighter = state.fighters[fighter_key]
    if fighter.stats.hp <= ZERO:
        return
    combat_id = str(state.id)

    if (
        fighter.hp > ZERO
        and missions.COLOSSO in fighter.mission_effects
        and fighter.hp <= fighter.stats.hp * missions.COLOSSO_HP
        and not fighter.path_state.get("mission_load_used")
    ):
        fighter.path_state["mission_load_used"] = True
        _apply_barrier(
            fighter,
            applier_id=fighter.id,
            effect_definition_id=missions.COLOSSO,
            value=game_ceil(
                game_ceil(fighter.stats.hp * missions.COLOSSO_BARRIER)
                * _barrier_received_multiplier(state, fighter_key)
            ),
            duration=missions.COLOSSO_DURATION,
            applied_opportunity=fighter.opportunity,
            round_number=state.round,
            source_label=missions.COLOSSO,
        )

    if (
        fighter.hp > ZERO
        and fighter.character_class == "errante"
        and _has_talent(fighter, "instinto_de_fuga")
        and fighter.hp * D(100) <= fighter.stats.hp * D(30)
        and fighter.path_state.get("errante_instinto_de_fuga_used") != combat_id
    ):
        fighter.path_state["errante_instinto_de_fuga_used"] = combat_id
        _apply_class_mechanic_buff(
            fighter,
            mechanic="errante.instinto_de_fuga",
            stat="evasion",
            magnitude=D(10),
            duration=1,
            stat_modifier_mode="percentage_points",
        )

    emergency_effects = {
        "tecelao": (
            "veu_de_emergencia",
            "tecelao_veu_de_emergencia_used",
            "class_mechanic.tecelao.veu_de_emergencia.barrier",
            "barrier",
        ),
        "oraculo": (
            "ultima_visao",
            "oraculo_ultima_visao_used",
            "class_mechanic.oraculo.ultima_visao.barrier",
            "barrier",
        ),
        "luminar": (
            "ultimo_alvorecer",
            "luminar_ultimo_alvorecer_used",
            "class_mechanic.luminar.ultimo_alvorecer.heal",
            "heal",
        ),
    }
    emergency = emergency_effects.get(fighter.character_class)
    if emergency is None:
        return
    talent_slug, marker_key, source_id, effect_kind = emergency
    if (
        not _has_talent(fighter, talent_slug)
        or fighter.hp > fighter.stats.hp * D("0.30")
        or fighter.path_state.get(marker_key) == combat_id
    ):
        return

    # Mark the combat-scoped first occurrence before applying an effect. A
    # lethal crossing is recorded but cannot grant a Barrier or resurrect.
    fighter.path_state[marker_key] = combat_id
    if fighter.hp <= ZERO:
        return
    if effect_kind == "barrier":
        requested = game_ceil(fighter.stats.hp * D("0.06"))
        requested = game_ceil(
            requested * _barrier_received_multiplier(state, fighter_key)
        )
        _apply_barrier(
            fighter,
            applier_id=fighter.id,
            effect_definition_id=source_id,
            value=requested,
            duration=1,
            applied_opportunity=fighter.opportunity,
            round_number=state.round,
            source_label=source_id,
        )
        return

    # Último Alvorecer is a restricted passive heal: it intentionally bypasses
    # the ordinary Arte healing pipeline, its Crit and all healing triggers.
    amount = game_ceil(fighter.stats.hp * D("0.05"))
    amount = _pvp_adjusted_healing(state, amount)
    healed = min(max(ZERO, fighter.stats.hp - fighter.hp), amount)
    if healed <= ZERO:
        return
    fighter.hp += healed
    state.mechanic_events.append(
        CombatEvent(
            len(state.mechanic_events),
            state.round,
            fighter_key,
            source_id,
            fighter.id,
            healed=healed,
            effect_id=source_id,
            actor_entity_id=fighter.id,
            internal=True,
        )
    )


def _consume_retaliation(
    state: Combat,
    actor_key: str,
    actor: Fighter,
    action_id: str,
    action: Action,
    target_keys: tuple[str, ...],
) -> dict[str, str | bool | int]:
    targets_enemy = any(
        _fighter_side(state, target_key) != _fighter_side(state, actor_key)
        for target_key in target_keys
    )
    eligible = targets_enemy and (
        action_id == "attack"
        or (_is_art_action(action_id, action) and action.coefficient > ZERO)
    )
    if (
        actor.character_class != "sentinela"
        or not _retaliation_active(actor)
        or not eligible
    ):
        return {"used": False}
    context: dict[str, str | bool | int] = {
        "used": True,
        "activation_id": actor.retaliation_activation_id,
        "source_type": actor.retaliation_source_type,
        "source_event_id": actor.retaliation_source_event_id,
        "source_actor_id": actor.retaliation_source_actor_id,
    }
    _retaliation_event(
        state,
        actor_key=actor_key,
        target_id=actor.id,
        kind="consumed",
        activation_id=actor.retaliation_activation_id,
        source_type=actor.retaliation_source_type,
        source_event_id=actor.retaliation_source_event_id,
        source_actor_id=actor.retaliation_source_actor_id,
        remaining=0,
    )
    _clear_retaliation(actor)
    return context


def _retaliation_action_resolved(
    state: Combat, actor_key: str, actor: Fighter, context: dict[str, str | bool | int]
) -> None:
    if not context.get("used"):
        return
    # GDD §49.5 says "after Retaliation" without naming grant, refresh, or
    # consumption. This hook follows the distinct action_resolved event after
    # a committed offensive consumption; grant/refresh remain separate events.
    if _has_talent(actor, "contrapeso"):
        _apply_class_mechanic_buff(
            actor,
            mechanic="sentinela.contrapeso",
            stat="defense",
            magnitude=D("0.04"),
        )
    _retaliation_event(
        state,
        actor_key=actor_key,
        target_id=actor.id,
        kind="action_resolved",
        activation_id=str(context.get("activation_id", "")),
        source_type=str(context.get("source_type", "")),
        source_event_id=str(context.get("source_event_id", "")),
        source_actor_id=str(context.get("source_actor_id", "")),
        remaining=0,
    )


def _advance_turn_cursor(state: Combat) -> None:
    if state.result:
        return
    while True:
        ended_key = state.order[state.turn_index]
        state.turn_index += 1
        if state.turn_index >= len(state.order):
            state.round += 1
            state.order = initiative(state)
            # Regra do autor (v1.92): cada um tem um ataque por rodada. Quem acabou de
            # agir não age de novo logo na virada da rodada.
            if len(state.order) > 1 and state.order[0] == ended_key:
                state.order = (*state.order[1:], state.order[0])
            state.turn_index = 0
            if not state.order:
                return
        actor = state.fighters[state.order[state.turn_index]]
        if actor.hp > 0 and actor.takes_turn:
            break
    _begin_turn(state)


def _heal_matrix_pulse(state: Combat, fighter: Fighter) -> None:
    """Item da Matriz: cura um pouco a cada 3 turnos de quem o usa."""
    if (
        missions.MATRIZ not in fighter.mission_effects
        or fighter.opportunity <= 0
        or fighter.opportunity % missions.MATRIZ_EVERY
        or not ZERO < fighter.hp < fighter.stats.hp
    ):
        return
    amount = _pvp_adjusted_healing(state, game_ceil(fighter.stats.hp * missions.MATRIZ_HEAL))
    fighter.hp = min(fighter.stats.hp, fighter.hp + max(ZERO, amount))


def _end_turn(state: Combat) -> None:
    if not state.order:
        return
    _settle_turn(state, state.order[state.turn_index])
    if not state.result:
        _advance_turn_cursor(state)


def _tick_regeneration(state: Combat, actor_key: str) -> None:
    """Orvalho: cura no fim de cada turno, a começar pelo turno em que foi bebido."""
    actor = state.fighters[actor_key]
    fraction = max(
        (
            effect.magnitude
            for effect in actor.effects
            if effect.stat == REGENERATION_STAT and effect.remaining > 0
        ),
        default=ZERO,
    )
    healed = (
        effective_heal_amount(state, actor_key, fraction * flask_heal_power(state, actor))
        if fraction
        else ZERO
    )
    if healed <= ZERO:
        return
    actor.hp += healed
    state.mechanic_events.append(
        CombatEvent(
            len(state.mechanic_events),
            state.round,
            actor_key,
            "regeneration:tick",
            actor.id,
            healed=healed,
            actor_entity_id=actor.id,
            internal=True,
        )
    )
    _passive_bond(state, actor_key, healed)


def _settle_turn(state: Combat, actor_key: str) -> None:
    """Damage over time, durations and resources at the end of one fighter's turn."""
    actor = state.fighters[actor_key]
    for dot in state.dot_states.get(actor.id, []):
        coefficient = DOT_TICK_COEFFICIENTS.get(dot.kind, DOT_DEFAULT_TICK_COEFFICIENT)
        snapshots = dot.stack_snapshots or [dot.snapshot_attack] * dot.stacks
        source_key = _resolve_fighter_key(state, dot.source)
        source = state.fighters.get(source_key) if source_key is not None else None
        attacker_level = source.level if source is not None else actor.level
        damage = dot_damage(
            snapshots,
            coefficient,
            actor.stat("defense"),
            attacker_level,
            penetration=(
                source.stat("per")
                if source is not None and state.ruleset in CURRENT_MECHANICS_COMBAT_RULESETS
                else ZERO
            ),
        )
        modifier = actor.damage_taken_modifiers.get(dot.kind, D(1))
        if source is not None and source.passives:
            modifier *= D(1) + _set_value(state, source, "varkhenn", 2)
        if (
            actor.character_class == "errante"
            and _has_talent(actor, "pele_endurecida")
        ) or (
            actor.character_class == "vigia"
            and _has_talent(actor, "couro_de_campo")
        ):
            modifier *= D("0.92")
        if actor.passives:
            modifier *= D(1) - _passive(state, actor, passives.COURO_GROSSO)
            modifier *= D(1) - actor.passives.get(components.ENCHANT_ANTIDOTE, ZERO)
        if modifier != D(1) and damage > 0:
            damage = max(
                1,
                int(
                    game_ceil(D(damage) * modifier)
                ),
            )
        aura_reduction = (
            _damage_aura_reduction(state, actor_key) if actor_key is not None else ZERO
        )
        if aura_reduction > ZERO and damage > 0:
            damage = int(
                game_ceil(D(damage) * (D(1) - aura_reduction))
            )
        barrier_absorbed_sources: list[str] = []
        actual_damage, barrier_absorbed = _deal_combat_damage(
            state,
            actor_key,
            damage,
            source_key=source_key,
            absorbed_sources=barrier_absorbed_sources,
        )
        if actual_damage > ZERO:
            _resolve_phase_triggers(state)
        source_actor = source.id if source is not None else dot.source
        state.mechanic_events.append(
            CombatEvent(
                len(state.mechanic_events),
                state.round,
                source_key or source_actor,
                f"dot:{dot.kind}:tick",
                actor.id,
                int(actual_damage),
                actor_entity_id=source_actor,
                calculated_damage=int(damage),
                effective_damage=int(actual_damage),
                barrier_absorbed=barrier_absorbed,
                barrier_total_after=actor.barrier,
                barrier_absorbed_sources=tuple(barrier_absorbed_sources),
                internal=True,
                dot_kind=dot.kind,
                dot_application_event_id=dot.application_event,
                dot_source_id=dot.source,
            )
        )
        dot.remaining -= 1
    state.dot_states[actor.id] = [
        dot for dot in state.dot_states.get(actor.id, []) if dot.remaining > 0
    ]
    _heal_matrix_pulse(state, actor)
    _refresh_result(state)
    if actor.hp > ZERO:
        _tick_regeneration(state, actor_key)
    immunity = actor.path_state.get(IMMUNITY_KEY)
    if (
        isinstance(immunity, dict)
        and actor.opportunity > int(immunity.get("applied_opportunity", 0))
    ):
        immunity["remaining"] = int(immunity.get("remaining", 0)) - 1
        if immunity["remaining"] <= 0:
            actor.path_state.pop(IMMUNITY_KEY)
    for effect in actor.effects:
        if actor.opportunity > effect.applied_opportunity:
            effect.remaining -= 1
    actor.effects = [effect for effect in actor.effects if effect.remaining > 0]
    if (
        actor.next_direct_crit_expires_opportunity is not None
        and actor.opportunity > actor.next_direct_crit_expires_opportunity
    ):
        actor.next_direct_crit_bonus = ZERO
        actor.next_direct_crit_expires_opportunity = None
        actor.next_direct_crit_effect_id = ""
    sangue_frio = actor.path_state.get("errante_sangue_frio_crit")
    expires_opportunity = (
        sangue_frio.get("expires_opportunity")
        if isinstance(sangue_frio, dict)
        else None
    )
    if (
        isinstance(expires_opportunity, int)
        and not isinstance(expires_opportunity, bool)
        and actor.opportunity > expires_opportunity
    ):
        actor.path_state.pop("errante_sangue_frio_crit", None)
    expired_barriers = _advance_barrier_sources(actor)
    for layer in expired_barriers:
        _remove_barrier_bound_effects(state, actor, layer)
        state.mechanic_events.append(
            CombatEvent(
                len(state.mechanic_events),
                state.round,
                layer.applier_id or layer.source_label,
                "barrier.expired",
                actor.id,
                barrier_value=layer.value,
                barrier_total_after=actor.barrier,
                barrier_applied_source=layer.source_label,
                internal=True,
            )
        )
    if actor.opportunity > actor.ward_applied_opportunity and actor.ward_remaining > 0:
        actor.ward_remaining -= 1
        if actor.ward_remaining == 0:
            actor.ward_charges = 0
    if (
        _retaliation_active(actor)
        and actor.opportunity > actor.retaliation_applied_opportunity
    ):
        actor.retaliation_remaining -= 1
        if actor.retaliation_remaining <= 0:
            activation_id = actor.retaliation_activation_id
            source_type = actor.retaliation_source_type
            source_event_id = actor.retaliation_source_event_id
            source_actor_id = actor.retaliation_source_actor_id
            _clear_retaliation(actor)
            _retaliation_event(
                state,
                actor_key=actor_key,
                target_id=actor.id,
                kind="expired",
                activation_id=activation_id,
                source_type=source_type,
                source_event_id=source_event_id,
                source_actor_id=source_actor_id,
                remaining=0,
            )
    for chain_key, chain in tuple(sorted(actor.action_chains.items())):
        applied_opportunity = int(chain.get("applied_opportunity", actor.opportunity))
        if actor.opportunity <= applied_opportunity:
            continue
        window_before = int(chain.get("remaining", chain.get("duration", 2)))
        window_after = max(0, window_before - 1)
        if window_after > 0:
            chain["remaining"] = window_after
            continue
        actor.action_chains.pop(chain_key, None)
        state.events.append(
            CombatEvent(
                len(state.events),
                state.round,
                actor_key,
                "chain:expired",
                actor.id,
                actor_entity_id=actor.id,
                action_instance_id=str(chain.get("action_instance_id", "")),
                chain_state_before="ready",
                chain_state_after="expired",
                chain_prepared_by_action_id=str(chain.get("prepared_by_action_id", "")),
                chain_prepared_by_action_instance_id=str(
                    chain.get("action_instance_id", "")
                ),
                chain_window_before=window_before,
                chain_window_after=0,
                internal=True,
            )
        )
    _tick_path_resources(state, actor_key)


def _chain_bonus(action: Action, component: str) -> Decimal:
    component_bonus = getattr(action, f"chain_power_bonus_{component}", None)
    return action.chain_power_bonus if component_bonus is None else component_bonus


def _path_chain_bonus(actor: Fighter, action: Action, component: str) -> Decimal:
    if actor.character_class == "tecelao" and actor.selected_path == "conjurador":
        return D("0.15") if component == "damage" else D("0.06")
    if actor.character_class == "tecelao" and actor.selected_path == "runico":
        return D("0.06") if component == "damage" else D("0.15")
    return _chain_bonus(action, component)


def _path_target_context(path_resolution: dict, target: Fighter) -> dict:
    return path_resolution.get("by_target", {}).get(target.id, {})


def _action_power_component(action: Action) -> str:
    if action.coefficient > ZERO:
        return "damage"
    if action.heal_coefficient > ZERO:
        return "healing"
    if (
        action.self_barrier_coefficient > ZERO
        or action.self_barrier_hp_fraction > ZERO
        or action.target_barrier_coefficient > ZERO
    ):
        return "barrier"
    return ""


def _is_art_action(action_id: str, action: Action) -> bool:
    return action_id == "art" or action.id.startswith(("class_art.", "path_art."))


def _has_valid_negative_effect(state: Combat, target: Fighter) -> bool:
    return any(
        effect.kind == "debuff"
        and not effect.fixed_mechanic
        and effect.remaining > 0
        and effect.stacks > 0
        for effect in target.effects
    ) or any(
        not dot.fixed_mechanic
        and dot.remaining > 0
        and dot.stacks > 0
        for dot in state.dot_states.get(target.id, ())
    )


def _has_valid_dot(state: Combat, target: Fighter) -> bool:
    return any(
        not dot.fixed_mechanic and dot.remaining > 0 and dot.stacks > 0
        for dot in state.dot_states.get(target.id, ())
    )


def _distinct_valid_negative_effect_count(state: Combat, target: Fighter) -> int:
    """Count live normal DoT/Debuff kinds once, ignoring repeated stacks."""
    kinds = {
        ("debuff", effect.id)
        for effect in target.effects
        if effect.kind == "debuff"
        and not effect.fixed_mechanic
        and effect.remaining > 0
        and effect.stacks > 0
    }
    kinds.update(
        ("dot", dot.kind)
        for dot in state.dot_states.get(target.id, ())
        if not dot.fixed_mechanic and dot.remaining > 0 and dot.stacks > 0
    )
    return len(kinds)


def _has_valid_normal_debuff(target: Fighter) -> bool:
    """Whether the action-start snapshot has a live normal Debuff, not just a DoT."""
    return any(
        effect.kind == "debuff"
        and not effect.fixed_mechanic
        and effect.remaining > 0
        and effect.stacks > 0
        for effect in target.effects
    )


def _has_valid_defense_reduction(target: Fighter) -> bool:
    """Whether the action-start target snapshot contains a live −DEF debuff."""
    return any(
        effect.kind == "debuff"
        and not effect.fixed_mechanic
        and effect.stat == "defense"
        and effect.magnitude > ZERO
        and effect.remaining > 0
        and effect.stacks > 0
        for effect in target.effects
    )


def _aim_entry(target: Fighter, source: Fighter) -> dict | None:
    entries = target.path_state.get("aim_from", {})
    if not isinstance(entries, dict):
        return None
    entry = entries.get(source.id)
    if (
        source.hp <= ZERO
        or target.hp <= ZERO
        or not isinstance(entry, dict)
        or int(entry.get("remaining", 0)) <= 0
    ):
        return None
    return entry


def _remove_aim_entry(target: Fighter, source_id: str) -> None:
    entries = target.path_state.get("aim_from")
    if not isinstance(entries, dict):
        return
    entries.pop(source_id, None)
    if not entries:
        target.path_state.pop("aim_from", None)


def _consume_aim_stacks(target: Fighter, source: Fighter, count: int) -> int:
    entry = _aim_entry(target, source)
    if entry is None or count <= 0:
        return 0
    consumed = min(int(entry.get("stacks", 0)), count)
    entry["stacks"] = max(0, int(entry.get("stacks", 0)) - consumed)
    if entry["stacks"] == 0:
        _remove_aim_entry(target, source.id)
    return consumed


def _grant_aim(
    state: Combat,
    source_key: str,
    target_key: str,
    *,
    trigger: str,
) -> int:
    source = state.fighters[source_key]
    target = state.fighters[target_key]
    if (
        source.hp <= ZERO
        or target.hp <= ZERO
        or source.character_class != "vigia"
        or _fighter_side(state, source_key) == _fighter_side(state, target_key)
    ):
        return 0
    specialization = source.selected_path if source.character_class == "vigia" else None
    maximum = (
        MIRA_MAX_ATIRADOR
        if specialization == "atirador"
        else MIRA_MAX_RASTREADOR
        if specialization == "rastreador"
        else MIRA_MAX_BASE
    )
    current_entry = _aim_entry(target, source)
    if specialization == "rastreador":
        current_targets = [
            fighter
            for fighter in state.fighters.values()
            if _aim_entry(fighter, source) is not None
        ]
        if current_entry is None and len(current_targets) >= MIRA_RASTREADOR_TARGETS:
            return 0
    entries = target.path_state.setdefault("aim_from", {})
    stacks = min(maximum, int(current_entry.get("stacks", 0)) + 1) if current_entry else 1
    entries[source.id] = {
        "stacks": stacks,
        "remaining": MIRA_DURATION + 1 if _has_talent(source, "mira_estavel") else MIRA_DURATION,
        "applied_opportunity": source.opportunity,
        "trigger": trigger,
    }
    return stacks


def _switch_aim_target(
    state: Combat, source_key: str, primary_target_id: str | None
) -> None:
    source = state.fighters[source_key]
    if (
        source.character_class != "vigia"
        or source.selected_path == "rastreador"
        or primary_target_id is None
    ):
        return
    previous_target_id = source.path_state.get("aim_current_target_id")
    if primary_target_id == previous_target_id:
        # Re-selecting the current target is not a target switch and must not
        # run the non-Rastreador cleanup a second time.
        return
    for other in state.fighters.values():
        if other.id == primary_target_id:
            continue
        entry = _aim_entry(other, source)
        if entry is None:
            _remove_aim_entry(other, source.id)
            continue
        if (
            _has_talent(source, "visao_persistente")
            and other.id == previous_target_id
        ):
            other.path_state.setdefault("aim_from", {})[source.id] = {
                "stacks": 1,
                "remaining": 1,
                "applied_opportunity": source.opportunity,
                "trigger": "visao_persistente",
            }
        else:
            # §56.4's exception preserves only the immediately previous
            # target for this switch. All other marks follow the normal
            # non-Rastreador cleanup, so the talent does not create a
            # multi-target tracking capacity.
            _remove_aim_entry(other, source.id)
    source.path_state["aim_current_target_id"] = primary_target_id


def _tick_path_resources(state: Combat, actor_key: str) -> None:
    actor = state.fighters[actor_key]
    state_data = actor.path_state
    for key in (
        "luminar_state",
        "trama_state",
        "guard_prepared_barrier",
        "trama_next_per",
        "aim_next_per",
        "manifestation_state",
        "devastador_charge",
        "errante_brecha",
    ):
        entry = state_data.get(key)
        if not isinstance(entry, dict):
            continue
        if key == "devastador_charge":
            if actor.opportunity > int(entry.get("expires_opportunity", -1)):
                state_data.pop(key, None)
            continue
        applied = int(entry.get("applied_opportunity", actor.opportunity))
        if actor.opportunity <= applied:
            continue
        remaining = max(0, int(entry.get("remaining", 0)) - 1)
        if remaining <= 0:
            renewal_talent = {
                "luminar_state": "ciclo_luminoso",
                "trama_state": "fio_persistente",
            }.get(key)
            renewal_flag = {
                "luminar_state": "luminar_cycle_used",
                "trama_state": "trama_expiry_renewed",
            }.get(key)
            if (
                renewal_talent
                and renewal_flag
                and _has_talent(actor, renewal_talent)
                and not state_data.get(renewal_flag)
            ):
                state_data[renewal_flag] = True
                entry["remaining"] = 1
                entry["applied_opportunity"] = actor.opportunity
            else:
                state_data.pop(key, None)
        else:
            entry["remaining"] = remaining
    # If multiple Omens reach their natural expiry on the same Oráculo
    # opportunity, resolve the single Presságio Flexível allowance in stable
    # order: offensive before defensive, then target entity ID. The GDD grants
    # one shared renewal, not one per kind or target.
    for key in ("omen_offensive", "omen_defensive"):
        entries = state_data.get(key)
        if not isinstance(entries, dict):
            continue
        for target_id, entry in sorted(
            tuple(entries.items()), key=lambda item: str(item[0])
        ):
            if not isinstance(entry, dict):
                entries.pop(target_id, None)
                continue
            applied = int(entry.get("applied_opportunity", actor.opportunity))
            if actor.opportunity > applied:
                entry["remaining"] = max(0, int(entry.get("remaining", 0)) - 1)
            if int(entry.get("remaining", 0)) <= 0:
                target = next(
                    (fighter for fighter in state.fighters.values() if fighter.id == target_id),
                    None,
                )
                if (
                    target is not None
                    and _has_talent(actor, "pressagio_flexivel")
                    and not state_data.get("omen_flexible_used")
                ):
                    state_data["omen_flexible_used"] = True
                    entry["remaining"] = 1
                    entry["applied_opportunity"] = actor.opportunity
                else:
                    entries.pop(target_id, None)
    for target in state.fighters.values():
        incoming = target.path_state.get("aim_from")
        if not isinstance(incoming, dict):
            continue
        entry = incoming.get(actor.id)
        if not isinstance(entry, dict):
            continue
        if actor.hp <= ZERO or target.hp <= ZERO:
            incoming.pop(actor.id, None)
            continue
        applied = int(entry.get("applied_opportunity", actor.opportunity))
        if actor.opportunity > applied:
            entry["remaining"] = max(0, int(entry.get("remaining", 0)) - 1)
            entry["applied_opportunity"] = actor.opportunity
        if int(entry.get("remaining", 0)) <= 0:
            incoming.pop(actor.id, None)
        if not incoming:
            target.path_state.pop("aim_from", None)


def _new_omen(actor: Fighter, kind: str, target: Fighter) -> None:
    if target.hp <= ZERO:
        return
    key = "omen_offensive" if kind == "offensive" else "omen_defensive"
    actor.path_state.setdefault(key, {})[target.id] = {
        "remaining": PRESSAGIO_DURATION + int(_has_talent(actor, "sinal_persistente")),
        "applied_opportunity": actor.opportunity,
    }


def _brecha_bonus(actor: Fighter) -> Decimal:
    """Bônus de potência da Brecha conforme o Caminho do Errante."""
    if actor.selected_path == "carrasco":
        return BRECHA_BONUS_CARRASCO
    if actor.selected_path == "sabotador":
        return BRECHA_BONUS_SABOTADOR
    return BRECHA_BONUS_BASE


def _new_brecha(actor: Fighter, target: Fighter) -> None:
    """Uma Brecha por vez: substitui a anterior (outro alvo) ou renova (mesmo alvo)."""
    if target.hp <= ZERO:
        return
    actor.path_state["errante_brecha"] = {
        "target_id": target.id,
        "remaining": BRECHA_DURATION,
        "applied_opportunity": actor.opportunity,
    }


def _brecha_bonus_for_action(
    state: Combat,
    actor_id: str,
    target_key: str,
    action_id: str,
    action: Action,
    *,
    direct: bool,
    is_art: bool,
) -> Decimal:
    """Bônus que esta Arte receberia ao consumir a Brecha do alvo (ZERO se não consome)."""
    actor = state.fighters[actor_id]
    target = state.fighters[target_key]
    if actor.character_class != "errante" or not is_art or not direct:
        return ZERO
    if _fighter_side(state, actor_id) == _fighter_side(state, target_key):
        return ZERO
    brecha = actor.path_state.get("errante_brecha")
    if (
        not isinstance(brecha, dict)
        or brecha.get("target_id") != target.id
        or int(brecha.get("remaining", 0)) <= 0
    ):
        return ZERO
    if action.consumes_chain == _CARRASCO_MARCA_CHAIN:
        marca = actor.action_chains.get(_CARRASCO_MARCA_CHAIN)
        if (
            marca
            and int(marca.get("remaining", marca.get("duration", 2))) > 0
            and str(marca.get("prepared_by_action_id", "")) != action_id
        ):
            # A Marca da Morte pronta já fortalece esta Arte: a Brecha fica guardada.
            return ZERO
    return _brecha_bonus(actor)


def _is_named_art(action_id: str, action: Action, slug: str) -> bool:
    return any(
        value.casefold().endswith(slug)
        for value in (action_id, action.id)
        if value
    )


def _primary_target_key(
    state: Combat,
    actor_id: str,
    action: Action,
    target_keys: tuple[str, ...],
    requested_target: str | None,
) -> str | None:
    if action.target_mode in {"all_opponents", "all_allies"}:
        requested_key = _resolve_fighter_key(state, requested_target)
        return requested_key if requested_key in target_keys else None
    return target_keys[0] if target_keys else actor_id if action.target_mode == "self" else None


def _action_has_barrier(action: Action) -> bool:
    return bool(
        action.self_barrier_coefficient > ZERO
        or action.self_barrier_hp_fraction > ZERO
        or action.target_barrier_coefficient > ZERO
    )


def _action_has_support(action: Action) -> bool:
    return action.heal_coefficient > ZERO or _action_has_barrier(action)


def _class_resource_count(
    state: Combat,
    actor_key: str,
    target_key: str | None,
    resource: str,
    *,
    state_kind: str | None = None,
    action_id: str = "",
    action: Action | None = None,
) -> int:
    """Read one class machine without converting it into a removable Effect."""
    actor = state.fighters[actor_key]
    if resource == "retaliation":
        return int(actor.retaliation_charges > 0 and actor.retaliation_remaining > 0)
    if resource == "trama":
        entry = actor.path_state.get("trama_state")
        eligible_art = bool(
            action is not None
            and _is_art_action(action_id, action)
            and (action.coefficient > ZERO or _action_has_support(action))
            and isinstance(entry, dict)
            and entry.get("origin_art") != action.id
        )
        return int(
            actor.character_class == "tecelao"
            and eligible_art
            and int(entry.get("remaining", 0)) > 0
        )
    if resource == "luminar_state":
        entry = actor.path_state.get("luminar_state")
        return int(
            actor.character_class == "luminar"
            and isinstance(entry, dict)
            and int(entry.get("remaining", 0)) > 0
            and (state_kind is None or entry.get("kind") == state_kind)
        )
    if target_key is None:
        return 0
    target = state.fighters[target_key]
    if resource == "aim":
        entry = _aim_entry(target, actor) if actor.character_class == "vigia" else None
        return int(entry.get("stacks", 0)) if entry is not None else 0
    if resource in {"omen_offensive", "omen_defensive"}:
        eligible_action = bool(
            action is not None
            and _is_art_action(action_id, action)
            and (
                resource == "omen_offensive"
                and action.coefficient > ZERO
                and _fighter_side(state, actor_key) != _fighter_side(state, target_key)
                or resource == "omen_defensive"
                and _action_has_support(action)
                and _fighter_side(state, actor_key) == _fighter_side(state, target_key)
            )
        )
        if not eligible_action:
            return 0
        entries = actor.path_state.get(resource, {})
        entry = entries.get(target.id) if isinstance(entries, dict) else None
        return int(
            actor.character_class == "oraculo"
            and isinstance(entry, dict)
            and int(entry.get("remaining", 0)) > 0
        )
    return 0


def _resource_selector_targets(
    state: Combat,
    actor_key: str,
    target_keys: tuple[str, ...],
    primary_target_key: str | None,
    selector: str,
) -> tuple[str, ...]:
    if selector == "actor":
        return (actor_key,)
    if selector == "primary_target":
        return (primary_target_key,) if primary_target_key is not None else ()
    return target_keys


def _snapshot_action_resource_uses(
    state: Combat,
    actor_key: str,
    action_id: str,
    action: Action,
    target_keys: tuple[str, ...],
    requested_target_id: str | None,
) -> tuple[dict, ...] | None:
    if not action.resource_uses:
        return ()
    primary_target_key = _primary_target_key(
        state, actor_key, action, target_keys, requested_target_id
    )
    plans: list[dict] = []
    for index, use in enumerate(action.resource_uses):
        selected_keys = _resource_selector_targets(
            state,
            actor_key,
            target_keys,
            primary_target_key,
            use.target_selector,
        )
        if not selected_keys:
            if use.required:
                return None
            continue
        snapshots = tuple(
            (
                key,
                state.fighters[key].id,
                _class_resource_count(
                    state,
                    actor_key,
                    key if key != actor_key else None,
                    use.resource,
                    state_kind=use.state_kind,
                    action_id=action_id,
                    action=action,
                ),
            )
            for key in selected_keys
        )
        if use.resource == "retaliation" and use.consume and use.consume_at == "commit":
            eligible_retaliation_action = bool(
                action_id == "attack"
                or _is_art_action(action_id, action) and action.coefficient > ZERO
            ) and any(
                _fighter_side(state, actor_key) != _fighter_side(state, target_key)
                for target_key in target_keys
            )
            if not eligible_retaliation_action:
                if use.required:
                    return None
                continue
        threshold = max(use.minimum, use.consume)
        eligible = tuple(row for row in snapshots if row[2] >= threshold)
        if use.required and len(eligible) != len(snapshots):
            return None
        if use.consume and eligible:
            if use.consumption_scope == "per_action":
                eligible = eligible[:1]
            plans.append(
                {
                    "index": index,
                    "use": use,
                    "targets": eligible,
                    "action_id": action_id,
                }
            )
    return tuple(plans)


def _action_condition_matches(
    state: Combat,
    actor_key: str,
    target_key: str | None,
    condition: ActionCondition,
    *,
    action_id: str,
    action: Action,
) -> bool:
    actor = state.fighters[actor_key]
    if condition.kind == "actor_hp_fraction_below":
        return actor.stats.hp > ZERO and actor.hp < actor.stats.hp * condition.threshold
    if condition.kind == "target_hp_fraction_at_most":
        if target_key is None:
            return False
        target = state.fighters[target_key]
        return target.stats.hp > ZERO and target.hp <= target.stats.hp * condition.threshold
    if condition.kind == "target_has_normal_negative_effect":
        return target_key is not None and _has_valid_negative_effect(
            state, state.fighters[target_key]
        )
    if condition.kind == "target_has_normal_debuff":
        return target_key is not None and _has_valid_normal_debuff(
            state.fighters[target_key]
        )
    if condition.kind == "target_distinct_normal_negative_effects_at_least":
        return (
            target_key is not None
            and _distinct_valid_negative_effect_count(state, state.fighters[target_key])
            >= condition.minimum
        )
    if condition.kind == "class_resource_at_least" and condition.resource is not None:
        count = _class_resource_count(
            state,
            actor_key,
            target_key,
            condition.resource,
            state_kind=condition.state_kind,
            action_id=action_id,
            action=action,
        )
        return count >= condition.minimum
    return False


def _apply_declared_conditional_modifiers(
    state: Combat,
    actor_key: str,
    action_id: str,
    action: Action,
    target_keys: tuple[str, ...],
    primary_target_key: str | None,
    context: dict,
) -> None:
    condition_snapshot = context.get("condition_snapshot", {})
    for modifier_index, modifier in enumerate(action.conditional_modifiers):
        selected_keys = (
            (primary_target_key,)
            if modifier.target_scope == "primary_target"
            and primary_target_key is not None
            else target_keys
            if modifier.target_scope == "per_target"
            else ()
        )
        for target_key in selected_keys:
            target = state.fighters[target_key]
            entry = context["by_target"].get(target.id)
            condition_target_key = (
                primary_target_key
                if modifier.evaluation_scope == "per_action"
                else target_key
            )
            condition_target_id = (
                state.fighters[condition_target_key].id
                if condition_target_key is not None
                else "__action__"
            )
            if entry is None or not condition_snapshot.get(
                (modifier_index, condition_target_id), False
            ):
                continue
            component = modifier.component
            if component in {"damage_power", "healing_power", "barrier_power"}:
                if modifier.operation == "multiply":
                    entry[component] *= D(1) + modifier.magnitude
                else:
                    entry[component] += modifier.magnitude
            elif component == "final_damage_bonus":
                entry[component] += modifier.magnitude
            elif component == "attack_debuff":
                entry["attack_debuff_bonus"] = (
                    entry.get("attack_debuff_bonus", ZERO) + modifier.magnitude
                )
            elif component == "precision_bonus":
                entry["per_bonus"] += modifier.magnitude
            elif component == "crit_bonus":
                entry[component] += modifier.magnitude
            entry["triggers"].append(modifier.id)


def _guard_integrity_can_reduce(
    state: Combat, target: Fighter, effect: ActionEffect | Effect
) -> bool:
    token = target.path_state.get("guard_integrity_debuff")
    return bool(
        target.character_class == "sentinela"
        and isinstance(token, dict)
        and str(token.get("combat_id", "")) == str(state.id)
        and target.opportunity < int(token.get("expires_opportunity", 0))
        and effect.kind == "debuff"
        and effect.magnitude > ZERO
        and (hasattr(target.stats, effect.stat) or effect.stat == "healing_received")
        and getattr(effect, "removable", True)
        and not getattr(effect, "unremovable", False)
        and not getattr(effect, "protected", False)
        and not getattr(effect, "fixed_mechanic", False)
        and not getattr(effect, "hard_cc", False)
    )


def _trama_component_bonus(actor: Fighter, component: str) -> Decimal:
    if actor.selected_path == "conjurador":
        return TRAMA_BONUS_MAJOR if component == "damage" else TRAMA_BONUS_MINOR
    if actor.selected_path == "runico":
        return TRAMA_BONUS_MINOR if component == "damage" else TRAMA_BONUS_MAJOR
    return TRAMA_BONUS_BASE


def _apply_mission_strike(
    state: Combat, actor: Fighter, target: Fighter, entry: dict
) -> None:
    """Bônus dos itens de missão em um golpe direto."""
    effects = actor.mission_effects
    if missions.ARCONTE in effects and actor.opportunity <= missions.ARCONTE_TURNS:
        entry["per_bonus"] += missions.ARCONTE_PER
    if missions.MATRIARCA in effects and _has_valid_negative_effect(state, target):
        entry["damage_power"] *= missions.MATRIARCA_DAMAGE
    if missions.REGENTE in effects and actor.path_state.get("mission_guarded"):
        entry["damage_power"] *= missions.REGENTE_DAMAGE


def contra_ataque_ready(actor: Fighter) -> bool:
    """O personagem segurou um golpe com Defender e ainda não respondeu."""
    entry = actor.path_state.get(CONTRA_ATAQUE_KEY)
    return isinstance(entry, dict) and actor.opportunity <= int(
        entry.get("expires_opportunity", -1)
    )


def _prepare_path_action(
    state: Combat,
    actor_id: str,
    action_id: str,
    action: Action,
    target_keys: tuple[str, ...],
    requested_target: str | None = None,
    resource_uses: tuple[dict, ...] = (),
) -> dict:
    actor = state.fighters[actor_id]
    is_art = _is_art_action(action_id, action)
    direct = action.coefficient > ZERO
    support = _action_has_support(action)
    primary_key = _primary_target_key(
        state, actor_id, action, target_keys, requested_target
    )
    primary_target = state.fighters.get(primary_key) if primary_key else None
    condition_snapshot: dict[tuple[int, str], bool] = {}
    for modifier_index, modifier in enumerate(action.conditional_modifiers):
        condition_targets = (
            (primary_key,)
            if modifier.evaluation_scope == "per_action"
            else target_keys
        )
        if not condition_targets and modifier.evaluation_scope == "per_action":
            condition_snapshot[(modifier_index, "__action__")] = (
                _action_condition_matches(
                    state,
                    actor_id,
                    None,
                    modifier.condition,
                    action_id=action_id,
                    action=action,
                )
            )
        for condition_target_key in condition_targets:
            if condition_target_key is None:
                continue
            condition_target = state.fighters[condition_target_key]
            condition_snapshot[(modifier_index, condition_target.id)] = (
                _action_condition_matches(
                    state,
                    actor_id,
                    condition_target_key,
                    modifier.condition,
                    action_id=action_id,
                    action=action,
                )
            )
    context = {
        "by_target": {},
        "target_ids": {state.fighters[key].id for key in target_keys},
        "primary_target_id": primary_target.id if primary_target else None,
        "primary_target_key": primary_key,
        "luminar_consumed": False,
        "trama_consumed": False,
        "class_resources_committed": False,
        "omen_consumptions": [],
        "generated_triggers": [],
        "oportunism_triggered": False,
        "resource_uses": resource_uses,
        "condition_snapshot": condition_snapshot,
        "resource_changes": [],
        "automatic_resource_changes": [],
        "target_keys": target_keys,
        "action_instance_id": "",
        "next_direct_crit_bonus": ZERO,
        "next_direct_crit_effect_ids": (),
        "next_direct_crit_consumed": False,
        "next_direct_crit_committed": False,
        "next_direct_per_bonus": ZERO,
        "next_direct_per_consumed": False,
        "next_direct_per_committed": False,
        "errante_negative_effect_applied": False,
    }

    if direct:
        prepared_bonus = ZERO
        prepared_effect_ids: list[str] = []
        if (
            actor.next_direct_crit_expires_opportunity is not None
            and actor.opportunity <= actor.next_direct_crit_expires_opportunity
        ):
            prepared_bonus += actor.next_direct_crit_bonus
            if actor.next_direct_crit_effect_id:
                prepared_effect_ids.append(actor.next_direct_crit_effect_id)
        sangue_frio = actor.path_state.get("errante_sangue_frio_crit")
        expires_opportunity = (
            sangue_frio.get("expires_opportunity")
            if isinstance(sangue_frio, dict)
            else None
        )
        if (
            actor.character_class == "errante"
            and _has_talent(actor, "sangue_frio")
            and isinstance(expires_opportunity, int)
            and not isinstance(expires_opportunity, bool)
            and actor.opportunity <= expires_opportunity
        ):
            prepared_bonus += D(10)
            prepared_effect_ids.append("errante.sangue_frio.crit")
            context["sangue_frio_source_action_instance_id"] = str(
                sangue_frio.get("source_action_instance_id", "")
            )
            context["sangue_frio_applied_opportunity"] = sangue_frio.get(
                "applied_opportunity"
            )
        context["next_direct_crit_bonus"] = prepared_bonus
        context["next_direct_crit_effect_ids"] = tuple(sorted(set(prepared_effect_ids)))
        context["next_direct_crit_consumed"] = bool(prepared_effect_ids)
        prepared_per = actor.path_state.get("errante_desvio_ofensivo_per")
        if (
            actor.character_class == "errante"
            and _has_talent(actor, "desvio_ofensivo")
            and isinstance(prepared_per, dict)
            and str(prepared_per.get("combat_id", "")) == str(state.id)
        ):
            context["next_direct_per_bonus"] = D(8)
            context["next_direct_per_consumed"] = True
            context["desvio_ofensivo_source_event_index"] = prepared_per.get(
                "source_event_index"
            )
            context["desvio_ofensivo_applied_opportunity"] = prepared_per.get(
                "applied_opportunity"
            )

    for target_key in target_keys:
        target = state.fighters[target_key]
        aim = _aim_entry(target, actor) if actor.character_class == "vigia" else None
        stacks = int(aim.get("stacks", 0)) if aim is not None else 0
        entry = {
            "damage_power": D(1),
            "healing_power": D(1),
            "barrier_power": D(1),
            # AoE primary results use action-start target state. Keep source-
            # counted auras and DEF stable if an earlier target is defeated.
            "pre_event_defense": _fighter_stat(state, target_key, "defense"),
            "pre_event_damage_aura_reduction": _damage_aura_reduction(
                state, target_key
            ),
            "final_damage_bonus": D(0),
            "per_bonus": (
                D(MIRA_ATIRADOR_PER_PER_STACK) * stacks
                if actor.selected_path == "atirador"
                else ZERO
            ),
            "crit_bonus": (
                D(MIRA_ATIRADOR_CRIT)
                if actor.selected_path == "atirador" and stacks >= MIRA_MAX_ATIRADOR
                else ZERO
            ),
            "aim_stacks": stacks,
            "triggers": [],
            "oportunism": (
                actor.character_class == "errante"
                and direct
                and _fighter_side(state, actor_id) != _fighter_side(state, target_key)
                and _has_valid_negative_effect(state, target)
            ),
        }
        if direct and action.lone_target_power > ZERO:
            foes = [
                key
                for key, fighter in state.fighters.items()
                if fighter.hp > ZERO
                and not fighter.encounter_hidden
                and _fighter_side(state, key) != _fighter_side(state, actor_id)
            ]
            if len(foes) == 1:
                lone = action.lone_target_power
                if (
                    action_id == VOLEIO_ART_ID
                    and actor.selected_path == "atirador"
                    and not state.pvp_mode
                ):
                    lone = VOLEIO_ATIRADOR_LONE_POWER
                entry["damage_power"] *= D(1) + lone
        if direct and actor.mission_effects:
            _apply_mission_strike(state, actor, target, entry)
        if (
            direct
            and actor.passives
            and _fighter_side(state, actor_id) != _fighter_side(state, target_key)
        ):
            _apply_passive_strike(
                state, actor, target, entry, _is_art_action(action_id, action)
            )
        if direct and _fighter_side(state, actor_id) != _fighter_side(state, target_key):
            opening_bonus = ZERO
            if contra_ataque_ready(actor):
                opening_bonus += contra_ataque_bonus(state.pvp_mode)
                entry["triggers"].append("contra_ataque.consumido")
                context["contra_ataque_consumed"] = True
            if (
                actor.character_class == "sentinela"
                and _retaliation_active(actor)
                and (action_id == "attack" or is_art)
            ):
                opening_bonus += RETALIATION_BONUS_BASE
            if actor.character_class == "vigia" and actor.selected_path != "atirador":
                opening_bonus += MIRA_BONUS_BASE * stacks
            entry["damage_power"] *= D(1) + opening_bonus
            if state.pvp_mode:
                # ``round_open``: only the Batalha de Guildas resolves rounds that way. It has
                # its own factors for each team size.
                team = len(state.fighters) // 2
                entry["damage_power"] *= state.blow_factor * pvp_damage(
                    actor.character_class,
                    actor.selected_path,
                    actor.level,
                    guild=state.round_open,
                    team=team,
                )
                if actor.path_state.get(PVPVE_KEY):
                    entry["damage_power"] *= pvpve_damage(
                        actor.selected_path, actor.level, team
                    )
                entry["damage_power"] *= pvp_comeback(
                    actor.hp / actor.stats.hp, target.hp / target.stats.hp
                )
                entry["damage_power"] *= CombatRng(state.id, state.rng_cursor).spread(
                    PVP_DAMAGE_SPREAD, f"{state.round}:{actor_id}:{action_id}:{target.id}"
                )
        low_hp_direct_talents = {
            "sentinela": ("punicao_final", D("0.40")),
            "errante": ("fim_proximo", D("0.35")),
            "vigia": ("disparo_implacavel", D("0.35")),
            "oraculo": ("fim_anunciado", D("0.35")),
            "luminar": ("sentenca_solar", D("0.35")),
        }
        low_hp_talent = low_hp_direct_talents.get(actor.character_class)
        if (
            direct
            and low_hp_talent is not None
            and _has_talent(actor, low_hp_talent[0])
            and target.stats.hp > ZERO
            and target.hp <= target.stats.hp * low_hp_talent[1]
        ):
            # These are direct-damage bonuses evaluated from the action-start
            # target HP snapshot, using the same component-power stage as the
            # existing direct-damage Talents in §49.5.
            entry["damage_power"] *= D("1.08")
            entry["triggers"].append(
                f"{actor.character_class}.{low_hp_talent[0]}"
            )
        if (
            direct
            and actor.character_class == "tecelao"
            and _has_talent(actor, "ruptura_profunda")
        ):
            weakened = _has_valid_negative_effect(state, target)
            entry["damage_power"] *= D("1.06") if weakened else D("1.03")
            entry["triggers"].append("tecelao.ruptura_profunda")
        if (
            direct
            and actor.character_class == "oraculo"
            and _has_talent(actor, "fraqueza_prevista")
            and _has_valid_normal_debuff(target)
        ):
            entry["damage_power"] *= D("1.05")
            entry["triggers"].append("oraculo.fraqueza_prevista")
        if (
            direct
            and actor.character_class == "luminar"
            and _has_talent(actor, "punicao_da_fraqueza")
            and healing_received_multiplier(state, target_key) < D(1)
        ):
            # This is target-specific and uses the action-start healing
            # modifier snapshot; a status applied by this action cannot enable
            # the bonus retroactively.
            entry["damage_power"] *= D("1.05")
            entry["triggers"].append("luminar.punicao_da_fraqueza")
        if (
            actor.character_class == "sentinela"
            and direct
            and _has_talent(actor, "pressao_de_fissuras")
            and _has_valid_defense_reduction(target)
        ):
            # §49.5 grants a direct-damage power increase against the target's
            # action-start −DEF state. It belongs in the damage component power
            # stage, before the shared DEF/PER/Crit/mitigation calculation.
            entry["damage_power"] *= D("1.05")
            entry["triggers"].append("sentinela.pressao_de_fissuras")
        if entry["oportunism"]:
            entry["final_damage_bonus"] += (
                OPORTUNISMO_BONUS_AMPLIADO
                if _has_talent(actor, "oportunismo_ampliado")
                else OPORTUNISMO_BONUS
            )
            entry["triggers"].append("oportunismo")
            context["oportunism_triggered"] = True
            if _has_talent(actor, "brecha_exposta"):
                entry["per_bonus"] += D(8)
        brecha_bonus = _brecha_bonus_for_action(
            state, actor_id, target_key, action_id, action, direct=direct, is_art=is_art
        )
        if brecha_bonus > ZERO:
            # A Brecha entra no estágio de potência (como o Presságio); a Sentença
            # (Dano Final) continua somando por cima. Consumo único por ação.
            entry["damage_power"] *= D(1) + brecha_bonus
            entry["triggers"].append("errante.brecha_consumida")
            context["brecha_consumed"] = True
            context["brecha_target_id"] = target.id
        if actor.character_class == "vigia":
            if direct and stacks >= 2 and _has_talent(actor, "alvo_exposto"):
                # §49.5 names a direct-damage bonus. Apply it in the shared
                # component-power stage, using the action-start Mira snapshot,
                # rather than adding it to Dano Final.
                entry["damage_power"] *= D("1.05")
                entry["triggers"].append("vigia.alvo_exposto")
            if stacks >= 3 and _has_talent(actor, "ponto_fraco"):
                entry["crit_bonus"] += D(6)
                entry["triggers"].append("vigia.ponto_fraco")
        if direct:
            if context.get("next_direct_per_consumed"):
                entry["per_bonus"] += D(context["next_direct_per_bonus"])
                entry["triggers"].append("errante.desvio_ofensivo_consumido")
            for key, slug in (("trama_next_per", "tecelao"), ("aim_next_per", "vigia")):
                next_bonus = actor.path_state.get(key)
                if (
                    actor.character_class == slug
                    and isinstance(next_bonus, dict)
                    and int(next_bonus.get("remaining", 0)) > 0
                ):
                    entry["per_bonus"] += D(next_bonus.get("magnitude", 3))
                    entry["triggers"].append(f"{slug}.proximo_dano_consumido")

        if (
            actor.selected_path == "devastador"
            and is_art
            and direct
            and isinstance(actor.path_state.get("devastador_charge"), dict)
            and actor.opportunity
            <= int(actor.path_state["devastador_charge"].get("expires_opportunity", -1))
        ):
            entry["final_damage_bonus"] += D("0.12")
            entry["triggers"].append("devastador.impacto_consumido")
            context["devastador_consumed"] = True

        if actor.character_class == "oraculo" and is_art:
            if direct and _fighter_side(state, actor_id) != _fighter_side(state, target_key):
                omen = actor.path_state.get("omen_offensive", {}).get(target.id)
                if isinstance(omen, dict) and int(omen.get("remaining", 0)) > 0:
                    entry["damage_power"] *= D(1) + (
                        PRESSAGIO_BONUS_AGOUREIRO
                        if actor.selected_path == "agoureiro"
                        else PRESSAGIO_BONUS_BASE
                    )
                    if _has_talent(actor, "profecia_dolorosa"):
                        # The catalog says +4% potency (not +4 p.p. potency),
                        # so this is a relative 1.04 multiplier on the Omen-
                        # empowered component, after its path-specific factor.
                        entry["damage_power"] *= D("1.04")
                    if _has_talent(actor, "pressagio_cortante"):
                        entry["per_bonus"] += D(6)
                    if _has_talent(actor, "sinais_convergentes"):
                        entry["crit_bonus"] += D(6)
                    entry["triggers"].append("pressagio.ofensivo_consumido")
                    context["omen_consumptions"].append(("offensive", target.id))
            if support and _fighter_side(state, actor_id) == _fighter_side(state, target_key):
                omen = actor.path_state.get("omen_defensive", {}).get(target.id)
                if isinstance(omen, dict) and int(omen.get("remaining", 0)) > 0:
                    multiplier = D(1) + PRESSAGIO_BONUS_BASE
                    if _has_talent(actor, "sinais_convergentes"):
                        multiplier *= D("1.06")
                    entry["healing_power"] *= multiplier
                    entry["barrier_power"] *= multiplier
                    entry["triggers"].append("pressagio.defensivo_consumido")
                    context["omen_consumptions"].append(("defensive", target.id))

        if actor.character_class == "luminar" and is_art and support:
            if (
                action.heal_coefficient > ZERO
                and target.stats.hp > ZERO
                and target.hp <= target.stats.hp * D("0.60")
                and _has_talent(actor, "cura_prudente")
            ):
                entry["healing_power"] *= D("1.25")
                entry["triggers"].append("luminar.cura_prudente")
            if _action_has_barrier(action) and _has_talent(actor, "egide_densa"):
                # Égide Densa is source-side: modify this Luminar action's
                # Barrier output before recipient-side modifiers are composed.
                entry["barrier_power"] *= D("1.08")
                entry["triggers"].append("luminar.egide_densa")

        if (
            actor.character_class == "tecelao"
            and is_art
            and support
            and _action_has_barrier(action)
            and _has_talent(actor, "tecelagem_defensiva")
            and not (
                isinstance(
                    actor.path_state.get("tecelao_defensive_barrier_used"), dict
                )
                and actor.path_state["tecelao_defensive_barrier_used"].get(
                    "combat_id"
                )
                == str(state.id)
            )
        ):
            # §49.5's "primeira Barreira própria" is source-side in the current
            # barrier model: this modifies the Tecelão's first committed barrier
            # output action, once for the action and all its recipients.
            entry["barrier_power"] *= D("1.10")
            entry["triggers"].append("tecelao.tecelagem_defensiva")
            context["tecelao_defensive_barrier_candidate"] = True

        context["by_target"][target.id] = entry

    if actor.character_class == "luminar" and is_art:
        state_entry = actor.path_state.get("luminar_state")
        expected_kind = (
            "fulgor"
            if support and not direct
            else "julgamento"
            if direct and not support
            else None
        )
        if (
            isinstance(state_entry, dict)
            and expected_kind is not None
            and state_entry.get("kind") == expected_kind
            and int(state_entry.get("remaining", 0)) > 0
        ):
            percent = (
                LUMINAR_BONUS_MAJOR
                if actor.selected_path == "guardiao" and expected_kind == "fulgor"
                else LUMINAR_BONUS_MINOR
                if actor.selected_path == "guardiao" and expected_kind == "julgamento"
                else LUMINAR_BONUS_MINOR
                if actor.selected_path == "inquisidor" and expected_kind == "fulgor"
                else LUMINAR_BONUS_MAJOR
                if actor.selected_path == "inquisidor" and expected_kind == "julgamento"
                else LUMINAR_BONUS_BASE
            )
            multiplier = D(1) + percent
            if expected_kind == "fulgor" and _has_talent(actor, "contraluz_perfeita"):
                # The canonical description says +4% potency, which is a
                # relative modifier after the path's Fulgor strengthening.
                multiplier *= D("1.04")
            for entry in context["by_target"].values():
                if expected_kind == "julgamento":
                    entry["damage_power"] *= multiplier
                    if _has_talent(actor, "julgamento_preciso"):
                        entry["crit_bonus"] += D(6)
                    if _has_talent(actor, "veredito_ardente"):
                        entry["damage_power"] *= D("1.04")
                    if _has_talent(actor, "contraluz_perfeita"):
                        entry["per_bonus"] += D(6)
                else:
                    entry["healing_power"] *= multiplier
                    entry["barrier_power"] *= multiplier
                entry["triggers"].append(f"luminar.{expected_kind}_consumido")
            context["luminar_consumed"] = True
            context["luminar_consumed_kind"] = expected_kind

    trama_state = actor.path_state.get("trama_state")
    trial_chain = (
        action.prepares_chain == "trama_encadeada"
        or action.consumes_chain == "trama_encadeada"
    )
    if (
        actor.character_class == "tecelao"
        and is_art
        and (direct or support)
        and not trial_chain
        and isinstance(trama_state, dict)
        and int(trama_state.get("remaining", 0)) > 0
        and trama_state.get("origin_art") != action.id
    ):
        context["trama_consumed"] = True
        context["trama_consumed_origin"] = str(trama_state.get("origin_art", ""))
        for target_id, entry in context["by_target"].items():
            target = next(
                fighter for fighter in state.fighters.values() if fighter.id == target_id
            )
            if direct:
                bonus = _trama_component_bonus(actor, "damage")
                if _has_talent(actor, "trama_agressiva"):
                    bonus += D("0.04")
                damage_multiplier = D(1) + bonus
                if _has_talent(actor, "sobrecarga_controlada"):
                    if target.stats.hp > ZERO and target.hp <= target.stats.hp * D("0.40"):
                        # +8% potency is relative to the already strengthened
                        # path/Trama component, matching the same wording in
                        # Profecia Dolorosa and Veredito Ardente.
                        damage_multiplier *= D("1.08")
                entry["damage_power"] *= damage_multiplier
                if _has_talent(actor, "trama_precisa"):
                    entry["crit_bonus"] += D(6)
                entry["triggers"].append("tecelao.trama_dano_consumida")
            if action.heal_coefficient > ZERO:
                bonus = _trama_component_bonus(actor, "healing")
                healing_multiplier = D(1) + bonus
                if _has_talent(actor, "trama_precisa"):
                    healing_multiplier *= D("1.04")
                entry["healing_power"] *= healing_multiplier
                entry["triggers"].append("tecelao.trama_cura_consumida")
            if _action_has_barrier(action):
                bonus = _trama_component_bonus(actor, "barrier")
                barrier_multiplier = D(1) + bonus
                if _has_talent(actor, "trama_precisa"):
                    barrier_multiplier *= D("1.04")
                entry["barrier_power"] *= barrier_multiplier
                entry["triggers"].append("tecelao.trama_barreira_consumida")

    if actor.character_class == "tecelao" and direct:
        trama_next_per = actor.path_state.get("trama_next_per")
        if isinstance(trama_next_per, dict) and int(trama_next_per.get("remaining", 0)) > 0:
            context["trama_next_per_consumed"] = True
    if actor.character_class == "vigia" and direct:
        aim_next_per = actor.path_state.get("aim_next_per")
        if isinstance(aim_next_per, dict) and int(aim_next_per.get("remaining", 0)) > 0:
            context["aim_next_per_consumed"] = True

    if (
        actor.selected_path == "invocador"
        and action.manifestation_kind
        and action.manifestation_kind != "triade_encarnada"
    ):
        previous = actor.path_state.get("manifestation_state")
        if (
            isinstance(previous, dict)
            and int(previous.get("remaining", 0)) > 0
            and actor.opportunity <= int(previous.get("expires_opportunity", -1))
            and previous.get("kind") != action.manifestation_kind
        ):
            for entry in context["by_target"].values():
                component = _action_power_component(action)
                if component:
                    entry[f"{component}_power"] *= D("1.12")
                    entry["triggers"].append("invocador.triade")
        actor.path_state["manifestation_state"] = {
            "kind": action.manifestation_kind,
            "remaining": 2,
            "applied_opportunity": actor.opportunity,
            "expires_opportunity": actor.opportunity + 2,
        }
    _apply_declared_conditional_modifiers(
        state,
        actor_id,
        action_id,
        action,
        target_keys,
        primary_key,
        context,
    )
    return context


def _commit_path_action(
    state: Combat,
    actor_id: str,
    action_id: str,
    action: Action,
    context: dict,
) -> None:
    if context.get("class_resources_committed"):
        return
    actor = state.fighters[actor_id]
    if action.coefficient > ZERO:
        actor.path_state.pop("mission_guarded", None)
        if actor.passives:
            flags = _passive_flags(actor)
            flags.pop(passives.CONTRAGOLPE, None)
            flags.pop(passives.REVIDE, None)
            flags.pop(passives.SET_VIGILIA_4, None)
            flags.pop(SET_KILL_READY, None)
            flags.pop(SET_DEFEND_READY, None)
            flags[passives.PRIMEIRO_SANGUE] = True
    if (
        action.coefficient > ZERO
        and context.get("next_direct_crit_consumed")
        and not context.get("next_direct_crit_committed")
    ):
        if (
            actor.next_direct_crit_expires_opportunity is not None
            and actor.opportunity <= actor.next_direct_crit_expires_opportunity
            and actor.next_direct_crit_effect_id
            in context.get("next_direct_crit_effect_ids", ())
        ):
            actor.next_direct_crit_bonus = ZERO
            actor.next_direct_crit_expires_opportunity = None
            actor.next_direct_crit_effect_id = ""
        expected_source = str(context.get("sangue_frio_source_action_instance_id", ""))
        sangue_frio = actor.path_state.get("errante_sangue_frio_crit")
        if (
            "errante.sangue_frio.crit"
            in context.get("next_direct_crit_effect_ids", ())
            and isinstance(sangue_frio, dict)
            and str(sangue_frio.get("source_action_instance_id", "")) == expected_source
            and sangue_frio.get("applied_opportunity")
            == context.get("sangue_frio_applied_opportunity")
        ):
            actor.path_state.pop("errante_sangue_frio_crit", None)
            context.setdefault("automatic_resource_changes", []).append(
                ("errante_sangue_frio_crit", actor.id, 1, 0)
            )
        context["next_direct_crit_committed"] = True
    if (
        action.coefficient > ZERO
        and context.get("next_direct_per_consumed")
        and not context.get("next_direct_per_committed")
    ):
        prepared_per = actor.path_state.get("errante_desvio_ofensivo_per")
        if (
            isinstance(prepared_per, dict)
            and str(prepared_per.get("combat_id", "")) == str(state.id)
            and prepared_per.get("source_event_index")
            == context.get("desvio_ofensivo_source_event_index")
            and prepared_per.get("applied_opportunity")
            == context.get("desvio_ofensivo_applied_opportunity")
        ):
            actor.path_state.pop("errante_desvio_ofensivo_per", None)
            context.setdefault("automatic_resource_changes", []).append(
                ("errante_desvio_ofensivo_per", actor.id, 1, 0)
            )
        context["next_direct_per_committed"] = True
    for plan in context.get("resource_uses", ()):
        use = plan["use"]
        if use.consume_at != "commit":
            continue
        if use.resource == "trama" and not context.get("trama_consumed"):
            trama = actor.path_state.get("trama_state")
            if isinstance(trama, dict) and int(trama.get("remaining", 0)) > 0:
                context["trama_consumed"] = True
                context["trama_consumed_origin"] = str(trama.get("origin_art", ""))
        elif use.resource == "luminar_state" and not context.get("luminar_consumed"):
            luminar = actor.path_state.get("luminar_state")
            if (
                isinstance(luminar, dict)
                and int(luminar.get("remaining", 0)) > 0
                and (use.state_kind is None or luminar.get("kind") == use.state_kind)
            ):
                context["luminar_consumed"] = True
                context["luminar_consumed_kind"] = str(luminar.get("kind", ""))
        elif use.resource in {"omen_offensive", "omen_defensive"}:
            kind = "offensive" if use.resource == "omen_offensive" else "defensive"
            for _key, target_id, _available in plan["targets"]:
                consumption = (kind, target_id)
                if consumption not in context["omen_consumptions"]:
                    context["omen_consumptions"].append(consumption)
        elif use.resource == "aim":
            for target_key, _target_id, _available in plan["targets"]:
                _consume_aim_stacks(
                    state.fighters[target_key], actor, use.consume
                )
    aim_primary_target = (
        context.get("primary_target_id") if action.coefficient > ZERO else None
    )
    _switch_aim_target(state, actor_id, aim_primary_target)
    if context.get("devastador_consumed"):
        actor.path_state.pop("devastador_charge", None)
    if context.get("brecha_consumed"):
        brecha = actor.path_state.pop("errante_brecha", None)
        if isinstance(brecha, dict):
            context["automatic_resource_changes"].append(
                ("errante_brecha", str(brecha.get("target_id", "")), 1, 0)
            )
    if context.get("contra_ataque_consumed"):
        actor.path_state.pop(CONTRA_ATAQUE_KEY, None)
    if context.get("trama_consumed"):
        trama = actor.path_state.pop("trama_state", None)
        if isinstance(trama, dict):
            context["automatic_resource_changes"].append(
                ("trama", actor.id, 1, 0)
            )
    if context.get("luminar_consumed"):
        luminar = actor.path_state.pop("luminar_state", None)
        if isinstance(luminar, dict):
            context["automatic_resource_changes"].append(
                ("luminar_state", actor.id, 1, 0)
            )
    consumed_omen = False
    for kind, target_id in context.get("omen_consumptions", ()):
        key = "omen_offensive" if kind == "offensive" else "omen_defensive"
        omen = actor.path_state.get(key, {}).get(target_id)
        if isinstance(omen, dict) and int(omen.get("remaining", 0)) > 0:
            actor.path_state[key].pop(target_id, None)
            context["automatic_resource_changes"].append(
                (key, target_id, 1, 0)
            )
            if not actor.path_state[key]:
                actor.path_state.pop(key, None)
            consumed_omen = True
    if consumed_omen and _has_talent(actor, "sequencia_profetica"):
        _apply_class_mechanic_buff(
            actor,
            mechanic="oraculo.sequencia_profetica",
            stat="agility",
            magnitude=TALENT_AGILITY_BUFF,
            duration=TALENT_BUFF_TURNS,
        )
    if context.get("trama_next_per_consumed"):
        actor.path_state.pop("trama_next_per", None)
    if context.get("aim_next_per_consumed"):
        actor.path_state.pop("aim_next_per", None)
    context["class_resources_committed"] = True


def _record_class_path_trigger(
    state: Combat,
    context: dict,
    trigger: str,
    target_id: str | None = None,
) -> None:
    actor_id = context.get("actor_entity_id")
    action_instance_id = context.get("action_instance_id")
    indices = [
        index
        for index, event in enumerate(state.events)
        if event.actor_entity_id == actor_id
        and event.action_instance_id == action_instance_id
        and (target_id is None or event.target == target_id)
    ]
    if not indices:
        return
    index = indices[0]
    event = state.events[index]
    if trigger not in event.path_triggers:
        state.events[index] = replace(event, path_triggers=event.path_triggers + (trigger,))


def _finalize_path_action(
    state: Combat,
    actor_id: str,
    action_id: str,
    action: Action,
    context: dict,
) -> str | None:
    actor = state.fighters[actor_id]
    if context.get("path_action_finalized"):
        return None
    context["path_action_finalized"] = True
    _passives_after_action(
        state, actor_id, action_id, action, str(context.get("action_instance_id", ""))
    )
    resource_changes: list[tuple[str, str, int, int]] = []
    for plan in context.get("resource_uses", ()):
        use = plan["use"]
        for target_key, target_id, _available in plan["targets"]:
            if use.consume_at == "after_resolution":
                _consume_aim_stacks(state.fighters[target_key], actor, use.consume)
            remaining = _class_resource_count(
                state,
                actor_id,
                target_key if target_key != actor_id else None,
                use.resource,
                state_kind=use.state_kind,
                action_id=action_id,
                action=action,
            )
            resource_changes.append((use.resource, target_id, use.consume, remaining))
    seen_resource_targets = {(row[0], row[1]) for row in resource_changes}
    for row in context.get("automatic_resource_changes", ()):
        if (row[0], row[1]) not in seen_resource_targets:
            resource_changes.append(row)
            seen_resource_targets.add((row[0], row[1]))
    if resource_changes:
        context["resource_changes"] = resource_changes
        actor_entity_id = context.get("actor_entity_id", actor.id)
        action_instance_id = context.get("action_instance_id", "")
        indices = [
            index
            for index, event in enumerate(state.events)
            if event.actor_entity_id == actor_entity_id
            and event.action_instance_id == action_instance_id
            and event.action == action_id
        ]
        if indices:
            first = indices[0]
            event = state.events[first]
            state.events[first] = replace(
                event,
                class_resource_changes=tuple(resource_changes),
            )
    if state.result:
        return None
    generated: list[tuple[str, str | None]] = []
    if (
        actor.character_class == "luminar"
        and actor.hp > ZERO
        and context.get("luminar_consumed")
        and _has_talent(actor, "alternancia_radiante")
    ):
        # The resource leaves at commit, but its reward is post-resolution.
        # This keeps the action's primary snapshot independent of the new AGI.
        _apply_class_mechanic_buff(
            actor,
            mechanic="luminar.alternancia_radiante",
            stat="agility",
            magnitude=TALENT_AGILITY_BUFF,
            duration=TALENT_BUFF_TURNS,
        )
        generated.append(("luminar.alternancia_radiante", None))
    if (
        actor.character_class == "tecelao"
        and actor.hp > ZERO
        and context.get("trama_consumed")
        and _has_talent(actor, "alternancia_fluida")
    ):
        _apply_class_mechanic_buff(
            actor,
            mechanic="tecelao.alternancia_fluida",
            stat="agility",
            magnitude=TALENT_AGILITY_BUFF,
            duration=TALENT_BUFF_TURNS,
        )
        generated.append(("tecelao.alternancia_fluida", None))
    if (
        actor.character_class == "errante"
        and actor.hp > ZERO
        and context.get("errante_negative_effect_applied")
        and _has_talent(actor, "passos_da_sombra")
    ):
        _apply_class_mechanic_buff(
            actor,
            mechanic="errante.passos_da_sombra",
            stat="agility",
            magnitude=TALENT_AGILITY_BUFF,
            duration=TALENT_BUFF_TURNS,
        )
        generated.append(("errante.passos_da_sombra", None))
    brecha_target_id = context.get("errante_brecha_target_id")
    if actor.character_class == "errante" and brecha_target_id:
        brecha_target = next(
            (fighter for fighter in state.fighters.values() if fighter.id == brecha_target_id),
            None,
        )
        if brecha_target is not None and brecha_target.hp > ZERO:
            _new_brecha(actor, brecha_target)
            generated.append(("errante.brecha_gerada", brecha_target.id))
    for kind in ("offensive", "defensive"):
        target_id = context.get(f"omen_{kind}_applied_target_id")
        if (
            actor.character_class == "oraculo"
            and _is_art_action(action_id, action)
            and target_id
        ):
            target = next(
                (fighter for fighter in state.fighters.values() if fighter.id == target_id),
                None,
            )
            if target is not None and target.hp > ZERO:
                _new_omen(actor, kind, target)
                generated.append((f"oraculo.pressagio_{kind}_criado", target.id))
                target_key = next(
                    (key for key, fighter in state.fighters.items() if fighter.id == target.id),
                    None,
                )
                if (
                    kind == "offensive"
                    and target_key is not None
                    and _fighter_side(state, target_key) != _fighter_side(state, actor_id)
                    and _has_talent(actor, "leitura_dos_sinais")
                ):
                    # This context flag is emitted by a successful Omen
                    # application after resolution, never by reading or consuming one.
                    _apply_class_mechanic_buff(
                        actor,
                        mechanic="oraculo.leitura_dos_sinais",
                        stat="agility",
                        magnitude=TALENT_AGILITY_BUFF,
                        duration=TALENT_BUFF_TURNS,
                    )
                    generated.append(("oraculo.leitura_dos_sinais", None))

    is_art = _is_art_action(action_id, action)
    direct = action.coefficient > ZERO
    support = _action_has_support(action)
    if actor.character_class == "luminar" and is_art and not context.get("luminar_consumed"):
        kind = (
            "fulgor"
            if direct and not support
            else "julgamento"
            if support and not direct
            else None
        )
        if kind:
            actor.path_state["luminar_state"] = {
                "kind": kind,
                "remaining": LUMINAR_DURATION
                + int(_has_talent(actor, "contraluz_persistente")),
                "applied_opportunity": actor.opportunity,
            }
            generated.append((f"luminar.{kind}_gerado", None))
    if (
        actor.character_class == "tecelao"
        and is_art
        and not context.get("trama_consumed")
        and not (
            action.prepares_chain == "trama_encadeada"
            or action.consumes_chain == "trama_encadeada"
        )
        and not (
            isinstance(actor.path_state.get("trama_state"), dict)
            and int(actor.path_state["trama_state"].get("remaining", 0)) > 0
        )
    ):
        origin_art = action.id if action.id.startswith(("class_art.", "path_art.")) else action_id
        actor.path_state["trama_state"] = {
            "origin_art": origin_art,
            "remaining": TRAMA_DURATION + int(_has_talent(actor, "trama_duradoura")),
            "applied_opportunity": actor.opportunity,
        }
        generated.append(("tecelao.trama_gerada", None))
    if context.get("oportunism_triggered") and _has_talent(actor, "ritmo_predatorio"):
        _apply_class_mechanic_buff(
            actor,
            mechanic="errante.ritmo_predatorio",
            stat="agility",
            magnitude=TALENT_AGILITY_BUFF,
            duration=TALENT_BUFF_TURNS,
        )
        generated.append(("errante.ritmo_predatorio", None))
    if context.get("rastreador_agility_applied") and _has_talent(actor, "leitura_de_movimento"):
        _apply_class_mechanic_buff(
            actor,
            mechanic="vigia.leitura_de_movimento",
            stat="agility",
            magnitude=TALENT_AGILITY_BUFF,
            duration=TALENT_BUFF_TURNS,
        )
        generated.append(("vigia.leitura_de_movimento", None))
    aim_max_hit_target_id = context.get("aim_max_hit_target_id")
    if aim_max_hit_target_id and _has_talent(actor, "cacada_metodica"):
        actor.path_state["aim_next_per"] = {
            "magnitude": 8,
            "remaining": 2,
            "applied_opportunity": actor.opportunity,
        }
        generated.append(("vigia.cacada_metodica", None))
    if context.get("trama_consumed") and _has_talent(actor, "eco_de_alternancia"):
        actor.path_state["trama_next_per"] = {
            "magnitude": 8,
            "remaining": 2,
            "applied_opportunity": actor.opportunity,
            "source_action_instance_id": str(context.get("action_instance_id", "")),
        }
        generated.append(("tecelao.eco_de_alternancia", None))
    if (
        context.get("luminar_consumed_kind") == "fulgor"
        and _has_talent(actor, "fluxo_restaurador")
    ):
        healed_target_ids = dict.fromkeys(
            event.target
            for event in state.events
            if event.actor_entity_id == actor.id
            and event.action_instance_id == context.get("action_instance_id")
            and (event.effective_healing > ZERO or event.barrier_value > ZERO)
        )
        for healed_target_id in healed_target_ids:
            target = next(
                (
                    fighter
                    for fighter in state.fighters.values()
                    if fighter.id == healed_target_id
                ),
                None,
            )
            if target is None:
                continue
            _apply_class_mechanic_buff(
                target,
                mechanic="luminar.fluxo_restaurador",
                stat="defense",
                magnitude=TALENT_DEFENSE_BUFF,
                duration=TALENT_BUFF_TURNS,
            )
            generated.append(("luminar.fluxo_restaurador", target.id))

    if context.get("tecelao_defensive_barrier_candidate") and any(
        event.actor_entity_id == actor.id
        and event.action_instance_id == context.get("action_instance_id")
        and event.barrier_value > ZERO
        for event in state.events
    ):
        actor.path_state["tecelao_defensive_barrier_used"] = {
            "combat_id": str(state.id),
            "action_instance_id": str(context.get("action_instance_id", "")),
        }

    context["actor_entity_id"] = actor.id
    for trigger, target_id in generated:
        _record_class_path_trigger(state, context, trigger, target_id)
    return None


def _path_effect_duration(actor: Fighter, effect: ActionEffect, duration: int) -> int:
    if (
        actor.selected_path == "sabotador"
        and effect.kind == "debuff"
        and effect.removable
        and not effect.unremovable
        and not effect.fixed_mechanic
        and not effect.hard_cc
        and duration in {1, 2}
    ):
        return min(3, duration + 1)
    return duration


def _record_devastador_charge(
    state: Combat, actor_key: str, event_start: int, action_id: str
) -> None:
    for target_key, target in state.fighters.items():
        hp_loss = sum(
            (
                D(event.effective_damage)
                for event in state.events[event_start:]
                if event.actor == actor_key
                and event.target == target.id
                and event.action == action_id
                and not event.action.startswith("dot:")
            ),
            ZERO,
        )
        if hp_loss <= ZERO:
            continue
        if (
            target.selected_path == "devastador"
            and hp_loss >= target.stats.hp * D("0.08")
        ):
            target.path_state["devastador_charge"] = {
                "expires_opportunity": target.opportunity + 2,
                "source_action": action_id,
            }
        if (
            target.character_class == "sentinela"
            and target.hp > ZERO
            and _fighter_side(state, actor_key) != _fighter_side(state, target_key)
            and _has_talent(target, "firme_sob_impacto")
            and hp_loss >= target.stats.hp * D("0.08")
        ):
            _apply_class_mechanic_buff(
                target,
                mechanic="sentinela.firme_sob_impacto",
                stat="defense",
                magnitude=TALENT_DEFENSE_BUFF,
                duration=TALENT_BUFF_TURNS,
            )

def _perform(
    state: Combat,
    actor_id: str,
    action_id: str,
    *,
    target_id: str | None = None,
    _hit_index: int | None = None,
    _hit_count: int = 1,
    _action_instance_id: str = "",
    _grant_action_retaliation: bool = True,
    _chain_resolution: dict[str, object] | None = None,
    _path_resolution: dict | None = None,
) -> bool:
    actor = state.fighters[actor_id]
    response_to_prepared_action_instance_id = (
        state.prepared_action_instance_id
        if _fighter_side(state, actor_id) == "player"
        and state.prepared_action is not None
        and state.response_window_seen
        and state.prepared_target == actor.id
        else ""
    )
    if action_id == "hold":
        actor.last_action = "hold"
        state.events.append(
            CombatEvent(
                len(state.events),
                state.round,
                actor_id,
                action_id,
                actor_entity_id=actor.id,
            )
        )
        return True
    if action_id == "defend":
        actor.defending = True
        actor.last_action = action_id
        if missions.REGENTE in actor.mission_effects:
            actor.path_state["mission_guarded"] = True
        # Turnos simultâneos: o golpe pode ter chegado antes da vez de quem Defende.
        if response_to_prepared_action_instance_id or contra_ataque_ready(actor):
            actor.path_state[CONTRA_ATAQUE_KEY] = {
                "expires_opportunity": actor.opportunity + 1
            }
        _arm_guard_integrity(state, actor_id)
        _hasten_arts_on_defend(state, actor_id)
        _set_on_defend(state, actor_id)
        state.events.append(
            CombatEvent(
                len(state.events),
                state.round,
                actor_id,
                action_id,
                actor_entity_id=actor.id,
                response_to_prepared_action_instance_id=(
                    response_to_prepared_action_instance_id
                ),
            )
        )
        return True

    # Bleed recoil belongs to the acting entity and resolves before its action.
    for dot in state.dot_states.get(actor.id, []) if _hit_index in {None, 1} else ():
        if dot.kind == "bleed":
            snapshots = dot.stack_snapshots or [dot.snapshot_attack] * dot.stacks
            recoil = game_ceil(
                sum(snapshots, D(0))
                * D("0.03")
                * (D(1) - _passive(state, actor, passives.COURO_GROSSO))
                * (D(1) - actor.passives.get(components.ENCHANT_ANTIDOTE, ZERO))
            )
            recoil_damage, recoil_absorbed = _deal_combat_damage(
                state, actor_id, recoil, source_key=actor_id
            )
            # Parcela de ação agressiva do Sangramento: consequência separada do tick.
            state.mechanic_events.append(
                CombatEvent(
                    len(state.mechanic_events),
                    state.round,
                    actor_id,
                    "dot:bleed:recoil",
                    actor.id,
                    int(recoil_damage),
                    actor_entity_id=actor.id,
                    calculated_damage=int(recoil),
                    effective_damage=int(recoil_damage),
                    barrier_absorbed=recoil_absorbed,
                    internal=True,
                    dot_kind="bleed",
                    dot_application_event_id=dot.application_event,
                    dot_source_id=dot.source,
                )
            )
    if actor.hp == 0:
        _refresh_result(state)
        return True

    actions = (
        player_actions_for(state, actor_id)
        if _is_player_turn_actor(state, actor_id)
        else state.enemy_actions
    )
    action = actions.get(action_id)
    if action is None:
        return False
    if action.requires_defeated_fighter_keys and not any(
        key in state.fighters and state.fighters[key].hp <= ZERO
        for key in action.requires_defeated_fighter_keys
    ):
        return False
    target_keys = _resolve_action_targets(state, actor_id, action, target_id)
    if not target_keys:
        return False
    if _path_resolution is None:
        resource_uses = _snapshot_action_resource_uses(
            state, actor_id, action_id, action, target_keys, target_id
        )
        if resource_uses is None:
            return False
        _path_resolution = _prepare_path_action(
            state,
            actor_id,
            action_id,
            action,
            target_keys,
            target_id,
            resource_uses,
        )

    if action.hit_count > 1 and _hit_index is None:
        common_instance_id = (
            f"{state.id.hex}:{state.version}:{len(state.events)}:{actor.id}:{action_id}"
        )
        actions[action_id] = replace(action, hit_count=1)
        _path_resolution["action_instance_id"] = common_instance_id
        committed = False
        chain_resolution = _chain_resolution
        try:
            for hit_index in range(1, action.hit_count + 1):
                if state.result or not _resolve_action_targets(
                    state, actor_id, action, target_id
                ):
                    break
                event_start = len(state.events)
                if not _perform(
                    state,
                    actor_id,
                    action_id,
                    target_id=target_id,
                    _hit_index=hit_index,
                    _hit_count=action.hit_count,
                    _action_instance_id=common_instance_id,
                    _grant_action_retaliation=False,
                    _chain_resolution=chain_resolution,
                    _path_resolution=_path_resolution,
                ):
                    break
                committed = True
                for index in range(event_start, len(state.events)):
                    event = state.events[index]
                    if (
                        event.actor == actor_id
                        and event.actor_entity_id == actor.id
                        and event.action == action_id
                        and event.target
                    ):
                        state.events[index] = replace(
                            event,
                            action_instance_id=common_instance_id,
                            hit_index=hit_index,
                            hit_count=action.hit_count,
                        )
                if chain_resolution is None:
                    action_event = next(
                        (
                            event
                            for event in state.events[event_start:]
                            if event.actor_entity_id == actor.id
                            and event.action == action_id
                            and event.action_instance_id == common_instance_id
                        ),
                        None,
                    )
                    if action_event is not None:
                        chain_resolution = {
                            "chain_state_before": action_event.chain_state_before,
                            "chain_state_after": action_event.chain_state_after,
                            "chain_prepared_by_action_id": (
                                action_event.chain_prepared_by_action_id
                            ),
                            "chain_prepared_by_action_instance_id": (
                                action_event.chain_prepared_by_action_instance_id
                            ),
                            "chain_consumed_by_action_instance_id": (
                                action_event.chain_consumed_by_action_instance_id
                            ),
                            "chain_consumed": action_event.chain_consumed,
                            "chain_empowered": action_event.chain_empowered,
                            "empowered_by_action_instance_id": (
                                action_event.empowered_by_action_instance_id
                            ),
                            "chain_window_before": action_event.chain_window_before,
                            "chain_window_after": action_event.chain_window_after,
                            "power_component": action_event.power_component,
                            "power_multiplier": action_event.power_multiplier,
                            "damage_power_multiplier": (
                                action_event.damage_power_multiplier
                            ),
                            "healing_power_multiplier": (
                                action_event.healing_power_multiplier
                            ),
                            "barrier_power_multiplier": (
                                action_event.barrier_power_multiplier
                            ),
                        }
            if committed and state.ruleset in CURRENT_MECHANICS_COMBAT_RULESETS:
                first_by_target: dict[str, int] = {}
                for index, event in enumerate(state.events):
                    if (
                        event.action == action_id
                        and event.action_instance_id == common_instance_id
                        and event.defender_prevented_damage > 0
                        and event.target
                        and event.target not in first_by_target
                    ):
                        first_by_target[event.target] = index
                for target_entity_id, index in first_by_target.items():
                    target_key = _resolve_fighter_key(state, target_entity_id)
                    if target_key is not None:
                        _grant_defender_retaliation(
                            state,
                            target_key=target_key,
                            source_actor=actor,
                            source_event_id=f"{state.id.hex}:{state.events[index].sequence}",
                        )
            if committed:
                generated_path_trigger = _finalize_path_action(
                    state, actor_id, action_id, action, _path_resolution
                )
                if generated_path_trigger:
                    for index, event in enumerate(state.events):
                        if (
                            event.actor_entity_id == actor.id
                            and event.action == action_id
                            and event.action_instance_id == common_instance_id
                        ):
                            state.events[index] = replace(
                                event,
                                path_triggers=event.path_triggers
                                + (generated_path_trigger,),
                            )
        finally:
            actions[action_id] = action
        if committed:
            actor.action_use_counts[action_id] = actor.action_use_counts.get(action_id, 0) + 1
        return committed

    prepared = action.prepared is True or (
        action.prepared is None and action_id == "leap"
    )
    if (
        not _is_player_turn_actor(state, actor_id)
        and prepared
        and not state.resolving_prepared
    ):
        state.prepared_action = action_id
        state.prepared_source = actor_id
        state.prepared_target = state.fighters[target_keys[0]].id
        state.prepared_action_instance_id = (
            f"{state.id.hex}:{state.version}:{len(state.events)}:{actor.id}:{action_id}:prepared"
        )
        state.response_window_seen = False
        actor.last_action = f"prepare:{action_id}"
        actor.cooldowns[action_id] = _cooldown_deadline(state, actor_id, actor, action)
        actor.action_use_counts[action_id] = actor.action_use_counts.get(action_id, 0) + 1
        state.events.append(
            CombatEvent(
                len(state.events),
                state.round,
                actor_id,
                f"prepare:{action_id}",
                actor_entity_id=actor.id,
                action_instance_id=state.prepared_action_instance_id,
                prepared_action_instance_id=state.prepared_action_instance_id,
            )
        )
        return True

    action_instance_id = _action_instance_id or (
        f"{state.id.hex}:{state.version}:{len(state.events)}:{actor.id}:{action_id}"
    )
    _path_resolution["action_instance_id"] = action_instance_id
    _path_resolution["actor_entity_id"] = actor.id
    chain_key = action.consumes_chain or action.prepares_chain
    if _chain_resolution is None:
        chain_state = actor.action_chains.get(chain_key, {}) if chain_key else {}
        chain_window_before = int(
            chain_state.get("remaining", chain_state.get("duration", 2))
        ) if chain_state else 0
        if chain_state and chain_window_before <= 0 and chain_key:
            actor.action_chains.pop(chain_key, None)
            chain_state = {}
            chain_window_before = 0
        chain_state_before = "ready" if chain_state and chain_window_before > 0 else "none"
        chain_prepared_by_action_id = str(chain_state.get("prepared_by_action_id", ""))
        chain_prepared_by_action_instance_id = str(
            chain_state.get("action_instance_id", "")
        )
        chain_consumed = bool(
            action.consumes_chain
            and chain_state
            and chain_window_before > 0
            and chain_prepared_by_action_id != action_id
        )
        if chain_consumed and action.consumes_chain:
            actor.action_chains.pop(action.consumes_chain, None)
        damage_power_multiplier = (
            D(1) + _path_chain_bonus(actor, action, "damage")
            if chain_consumed and action.coefficient > ZERO
            else D(1)
        )
        healing_power_multiplier = (
            D(1) + _path_chain_bonus(actor, action, "healing")
            if chain_consumed and action.heal_coefficient > ZERO
            else D(1)
        )
        barrier_power_multiplier = (
            D(1) + _path_chain_bonus(actor, action, "barrier")
            if chain_consumed
            and (
                action.self_barrier_coefficient > ZERO
                or action.self_barrier_hp_fraction > ZERO
                or action.target_barrier_coefficient > ZERO
            )
            else D(1)
        )
        chain_empowered = chain_consumed and any(
            multiplier > D(1)
            for multiplier in (
                damage_power_multiplier,
                healing_power_multiplier,
                barrier_power_multiplier,
            )
        )
        chain_state_after = (
            "consumed"
            if chain_consumed
            else "ready"
            if chain_state_before == "ready" or action.prepares_chain
            else "none"
        )
        chain_window_after = (
            0
            if chain_consumed
            else chain_window_before
            if chain_state_before == "ready"
            else action.prepares_chain_duration
            if action.prepares_chain
            else 0
        )
        if not chain_prepared_by_action_id and action.prepares_chain:
            chain_prepared_by_action_id = action_id
            chain_prepared_by_action_instance_id = action_instance_id
        empowered_by_action_instance_id = (
            chain_prepared_by_action_instance_id if chain_consumed else ""
        )
        chain_consumed_by_action_instance_id = action_instance_id if chain_consumed else ""
    else:
        chain_state = actor.action_chains.get(chain_key, {}) if chain_key else {}
        chain_state_before = str(_chain_resolution["chain_state_before"])
        chain_state_after = str(_chain_resolution["chain_state_after"])
        chain_prepared_by_action_id = str(
            _chain_resolution["chain_prepared_by_action_id"]
        )
        chain_prepared_by_action_instance_id = str(
            _chain_resolution["chain_prepared_by_action_instance_id"]
        )
        chain_consumed_by_action_instance_id = str(
            _chain_resolution["chain_consumed_by_action_instance_id"]
        )
        chain_consumed = bool(_chain_resolution["chain_consumed"])
        chain_empowered = bool(_chain_resolution["chain_empowered"])
        empowered_by_action_instance_id = str(
            _chain_resolution["empowered_by_action_instance_id"]
        )
        chain_window_before = int(_chain_resolution["chain_window_before"])
        chain_window_after = int(_chain_resolution["chain_window_after"])
        damage_power_multiplier = D(
            _chain_resolution["damage_power_multiplier"]
        )
        healing_power_multiplier = D(
            _chain_resolution["healing_power_multiplier"]
        )
        barrier_power_multiplier = D(
            _chain_resolution["barrier_power_multiplier"]
        )
    power_component = _action_power_component(action)
    power_multiplier = {
        "damage": damage_power_multiplier,
        "healing": healing_power_multiplier,
        "barrier": barrier_power_multiplier,
    }.get(power_component, D(1))

    secondary_self_barrier = bool(
        action.target_barrier_coefficient > ZERO
        and (
            action.self_barrier_coefficient > ZERO
            or action.self_barrier_hp_fraction > ZERO
        )
    )
    if secondary_self_barrier:
        primary_key = _path_resolution.get("primary_target_key")
        if primary_key is not None and primary_key != actor_id:
            # A declared secondary self Barrier is part of the same committed
            # action. Use the action's selected-target power snapshot so source
            # modifiers and Fulgor are applied once to both recipients.
            _commit_path_action(state, actor_id, action_id, action, _path_resolution)
            primary_target = state.fighters[primary_key]
            primary_context = _path_target_context(
                _path_resolution, primary_target
            )
            self_barrier_path_multiplier = D(
                primary_context.get("barrier_power", D(1))
            )
            if actor.selected_path == "bastiao":
                self_barrier_path_multiplier *= D("1.10")
            if action.self_barrier_hp_fraction > ZERO:
                self_value = game_ceil(
                    actor.stats.hp
                    * action.self_barrier_hp_fraction
                    * barrier_power_multiplier
                    * self_barrier_path_multiplier
                    * _barrier_received_multiplier(state, actor_id)
                )
            else:
                self_value = game_ceil(
                    actor.stat("attack")
                    * action.self_barrier_coefficient
                    * barrier_power_multiplier
                    * self_barrier_path_multiplier
                    * _barrier_received_multiplier(state, actor_id)
                )
            self_value = _apply_barrier(
                actor,
                applier_id=actor.id,
                effect_definition_id=action.id,
                value=max(ZERO, self_value),
                duration=(
                    action.self_barrier_duration
                    if action.self_barrier_duration < 0
                    else max(0, action.self_barrier_duration)
                ),
                applied_opportunity=actor.opportunity,
                round_number=state.round,
                debuff_magnitude_reduction=(
                    action.self_barrier_debuff_magnitude_reduction
                ),
                bound_effect_ids=action.barrier_bound_effect_ids,
            )
            state.events.append(
                CombatEvent(
                    len(state.events),
                    state.round,
                    actor_id,
                    action_id,
                    actor.id,
                    barrier_value=self_value,
                    barrier_total_after=actor.barrier,
                    barrier_duration=(
                        action.self_barrier_duration if self_value > ZERO else 0
                    ),
                    actor_entity_id=actor.id,
                    barrier_applied_source=(
                        f"{actor.id}:{action.id}" if self_value > ZERO else ""
                    ),
                    action_instance_id=action_instance_id,
                    chain_state_before=chain_state_before,
                    chain_state_after=chain_state_after,
                    chain_prepared_by_action_id=chain_prepared_by_action_id,
                    chain_consumed=chain_consumed,
                    chain_empowered=chain_empowered,
                    empowered_by_action_instance_id=empowered_by_action_instance_id,
                    chain_prepared_by_action_instance_id=(
                        chain_prepared_by_action_instance_id
                    ),
                    chain_consumed_by_action_instance_id=(
                        chain_consumed_by_action_instance_id
                    ),
                    chain_window_before=chain_window_before,
                    chain_window_after=chain_window_after,
                    power_component="barrier",
                    power_multiplier=(
                        barrier_power_multiplier * self_barrier_path_multiplier
                    ),
                    barrier_power_multiplier=(
                        barrier_power_multiplier * self_barrier_path_multiplier
                    ),
                    path_triggers=tuple(primary_context.get("triggers", ())),
                    path_power_multiplier=self_barrier_path_multiplier,
                )
            )

    if (
        (action.self_barrier_coefficient > ZERO or action.self_barrier_hp_fraction > ZERO)
        and not secondary_self_barrier
    ):
        _commit_path_action(state, actor_id, action_id, action, _path_resolution)
        self_context = _path_target_context(_path_resolution, actor)
        path_barrier_multiplier = D(self_context.get("barrier_power", D(1)))
        if actor.selected_path == "bastiao":
            path_barrier_multiplier *= D("1.10")
        if action.self_barrier_hp_fraction > ZERO:
            value = game_ceil(
                actor.stats.hp
                * action.self_barrier_hp_fraction
                * barrier_power_multiplier
                * path_barrier_multiplier
                * _barrier_received_multiplier(state, actor_id)
            )
        else:
            barrier_coefficient = (
                action.self_barrier_coefficient
                * barrier_power_multiplier
                * path_barrier_multiplier
                * _barrier_received_multiplier(state, actor_id)
            )
            value = game_ceil(actor.stat("attack") * barrier_coefficient)
        value = _apply_barrier(
            actor,
            applier_id=actor.id,
            effect_definition_id=action.id,
            value=max(ZERO, value),
            duration=(
                action.self_barrier_duration
                if action.self_barrier_duration < 0
                else max(0, action.self_barrier_duration)
            ),
            applied_opportunity=actor.opportunity,
            round_number=state.round,
            debuff_magnitude_reduction=action.self_barrier_debuff_magnitude_reduction,
            bound_effect_ids=action.barrier_bound_effect_ids,
        )
        barrier_source = f"{actor.id}:{action.id}" if value > ZERO else ""
        actor.last_action = action_id
        if _hit_index is None:
            actor.action_use_counts[action_id] = actor.action_use_counts.get(action_id, 0) + 1
        if (action.cooldown or action.blocked_opportunities) and not state.resolving_prepared:
            actor.cooldowns[action_id] = _cooldown_deadline(state, actor_id, actor, action)
        state.events.append(
            CombatEvent(
                len(state.events),
                state.round,
                actor_id,
                action_id,
                actor.id,
                barrier_value=value,
                barrier_total_after=actor.barrier,
                barrier_duration=(
                    action.self_barrier_duration
                    if value > ZERO
                    else 0
                ),
                actor_entity_id=actor.id,
                response_to_prepared_action_instance_id=(
                    response_to_prepared_action_instance_id
                ),
                barrier_applied_source=barrier_source,
                action_instance_id=action_instance_id,
                chain_state_before=chain_state_before,
                chain_state_after=chain_state_after,
                chain_prepared_by_action_id=chain_prepared_by_action_id,
                chain_consumed=chain_consumed,
                chain_empowered=chain_empowered,
                empowered_by_action_instance_id=empowered_by_action_instance_id,
                chain_prepared_by_action_instance_id=(
                    chain_prepared_by_action_instance_id
                ),
                chain_consumed_by_action_instance_id=(
                    chain_consumed_by_action_instance_id
                ),
                chain_window_before=chain_window_before,
                chain_window_after=chain_window_after,
                power_component=power_component,
                power_multiplier=power_multiplier,
                damage_power_multiplier=damage_power_multiplier,
                healing_power_multiplier=healing_power_multiplier,
                barrier_power_multiplier=barrier_power_multiplier * path_barrier_multiplier,
                path_triggers=tuple(self_context.get("triggers", ())),
                path_power_multiplier=path_barrier_multiplier,
                aim_stacks=int(self_context.get("aim_stacks", 0)),
            )
        )
        if action.prepares_chain and not chain_state and _hit_index in {None, 1}:
            if not chain_state:
                actor.action_chains[action.prepares_chain] = {
                    "prepared_by_action_id": action_id,
                    "action_instance_id": action_instance_id,
                    "duration": action.prepares_chain_duration,
                    "remaining": action.prepares_chain_duration,
                    "applied_opportunity": actor.opportunity,
                }
        if (
            value > ZERO
            and actor.character_class == "oraculo"
            and _is_art_action(action_id, action)
        ):
            _path_resolution["omen_defensive_applied_target_id"] = actor.id
        if _hit_index is None:
            _finalize_path_action(state, actor_id, action_id, action, _path_resolution)
        state.resolving_prepared = False
        return True

    # Action-level resources are committed once, after action/target validation and
    # before any per-target hit outcome. This keeps AoE from consuming them per target.
    damage_coefficient = action.coefficient * damage_power_multiplier
    prepared_action_instance_id = (
        state.prepared_action_instance_id if state.resolving_prepared else ""
    )
    active_actor_effect_ids = {
        effect.id for effect in actor.effects if effect.remaining > 0
    }
    active_actor_effect_ids.update(
        _path_resolution.get("next_direct_crit_effect_ids", ())
    )
    if (
        actor.next_direct_crit_effect_id
        and actor.next_direct_crit_expires_opportunity is not None
        and actor.opportunity <= actor.next_direct_crit_expires_opportunity
    ):
        active_actor_effect_ids.add(actor.next_direct_crit_effect_id)
    actor_effect_ids = tuple(sorted(active_actor_effect_ids))
    actor_effect_facts = tuple(
        sorted(
            (
                effect.id,
                effect.stat,
                effect.magnitude,
                effect.remaining,
                effect.kind,
            )
            for effect in actor.effects
            if effect.remaining > 0
        )
    )
    _commit_path_action(state, actor_id, action_id, action, _path_resolution)
    retaliation_context = _path_resolution.get("retaliation_context")
    if not isinstance(retaliation_context, dict):
        retaliation_context = _consume_retaliation(
            state, actor_id, actor, action_id, action, target_keys
        )
        _path_resolution["retaliation_context"] = retaliation_context
    retaliation_used = bool(retaliation_context.get("used"))
    retaliation_source_type = str(retaliation_context.get("source_type", ""))
    retaliation_source_actor_id = str(retaliation_context.get("source_actor_id", ""))
    if retaliation_used:
        _path_resolution["automatic_resource_changes"].append(
            (
                "retaliation",
                actor.id,
                1,
                int(actor.retaliation_charges),
            )
        )
    retaliation_valid = retaliation_used and retaliation_source_type == "defender"

    current_ruleset = state.ruleset in CURRENT_MECHANICS_COMBAT_RULESETS
    direct_eligible = action.coefficient > ZERO
    prepared_resolution = state.resolving_prepared
    resolved_hit_index = _hit_index or 1
    resolved_hit_count = _hit_count if _hit_index is not None else action.hit_count
    action_event_indices: list[int] = []
    total_vamp_damage = D(0)
    defer_aoe_phase_triggers = (
        action.target_mode == "all_opponents" and action.hit_count == 1
    )
    aoe_phase_trigger_pending = False

    # The target set is frozen before the first primary result. Target ordering is
    # stable by entity id and never depends on database order.
    for target_index, target_key in enumerate(target_keys):
        target = state.fighters[target_key]
        target_path = _path_target_context(_path_resolution, target)
        target_damage_power = damage_power_multiplier * D(
            target_path.get("damage_power", D(1))
        )
        target_healing_power = healing_power_multiplier * D(
            target_path.get("healing_power", D(1))
        )
        target_barrier_power = barrier_power_multiplier * D(
            target_path.get("barrier_power", D(1))
        )
        if actor.selected_path == "bastiao":
            target_barrier_power *= D("1.10")
        damage_coefficient = action.coefficient * target_damage_power
        effect_trigger_applies = (
            action.effect_trigger_scope == "per_hit"
            or (
                action.effect_trigger_scope == "per_target"
                and resolved_hit_index == 1
            )
            or (
                action.effect_trigger_scope == "per_action"
                and resolved_hit_index == 1
                and target_index == 0
            )
        )
        target_defending = target.defending
        target_effect_ids = tuple(
            sorted(effect.id for effect in target.effects if effect.remaining > 0)
        )
        target_effect_application_event_ids = tuple(
            sorted(
                effect.application_event
                for effect in target.effects
                if effect.remaining > 0 and effect.application_event
            )
        )
        target_state_tags = tuple(sorted(target.training_state_tags))
        protection_layers_before = target.protection_layers
        target_barrier_source = (
            target.barrier_source
            if target.barrier > ZERO and target.barrier_remaining != 0
            else ""
        )
        applied_barrier_source = ""
        applied_barrier_duration = 0

        dodged = False
        if current_ruleset and direct_eligible:
            streak = state.evasion_streaks.get(target.id, 0)
            if streak >= 2:
                state.evasion_streaks[target.id] = 0
            else:
                evasion_points = target.stat("evasion")
                if state.pvp_mode:
                    evasion_points = min(D(25), evasion_points)
                evasion_chance = chance_from_percentage_points(evasion_points)
                if evasion_chance > ZERO:
                    rng = CombatRng(state.id, state.rng_cursor)
                    dodged = rng.chance(
                        evasion_chance,
                        (
                            f"evasion:{actor_id}:{action_id}:{target.id}:hit:{resolved_hit_index}"
                            if resolved_hit_count > 1
                            else f"evasion:{actor_id}:{action_id}:{target.id}"
                        ),
                    )
                    state.rng_cursor = rng.cursor
                if dodged:
                    state.evasion_streaks[target.id] = streak + 1
                else:
                    state.evasion_streaks[target.id] = 0

        if dodged:
            dodge_path_triggers = tuple(target_path.get("triggers", ()))
            for passive_id in (passives.CONTRAGOLPE, passives.SET_VIGILIA_4):
                if passive_id in target.passives:
                    _passive_flags(target)[passive_id] = True
            if "conjunto_observatorio_4" in target.passives:
                _passive_flags(target)[SET_SURE_CRIT] = True
            event_index = len(state.events)
            if (
                target.character_class == "errante"
                and _has_talent(target, "desvio_ofensivo")
            ):
                # The catalog grants the next direct action, with no turn
                # deadline. Keep one combat-scoped preparation and replace its
                # identity on a later real dodge; it is consumed at commit.
                target.path_state["errante_desvio_ofensivo_per"] = {
                    "combat_id": str(state.id),
                    "applied_opportunity": target.opportunity,
                    "source_action_instance_id": action_instance_id,
                    "source_event_index": event_index,
                }
                dodge_path_triggers += ("errante.desvio_ofensivo_preparado",)
            if (
                target.character_class == "errante"
                and _has_talent(target, "sangue_frio")
            ):
                target.path_state["errante_sangue_frio_crit"] = {
                    "applied_opportunity": target.opportunity,
                    "expires_opportunity": target.opportunity + 2,
                    "source_action_instance_id": action_instance_id,
                }
                dodge_path_triggers += ("errante.sangue_frio_preparado",)
            state.events.append(
                CombatEvent(
                    event_index,
                    state.round,
                    actor_id,
                    action_id,
                    target.id,
                    dodged=True,
                    actor_entity_id=actor.id,
                    target_defending=target_defending,
                    prepared_resolution=prepared_resolution,
                    target_effect_ids=target_effect_ids,
                    target_barrier_source=target_barrier_source,
                    retaliation_valid=retaliation_valid,
                    retaliation_used=retaliation_used,
                    retaliation_activation_id=str(
                        retaliation_context.get("activation_id", "")
                    ),
                    retaliation_source_type=retaliation_source_type,
                    retaliation_source_event_id=str(
                        retaliation_context.get("source_event_id", "")
                    ),
                    retaliation_source_actor_id=retaliation_source_actor_id,
                    action_instance_id=action_instance_id,
                    hit_index=resolved_hit_index,
                    hit_count=resolved_hit_count,
                    protection_layers_before=protection_layers_before,
                    protection_layers_after=target.protection_layers,
                    target_state_tags=target_state_tags,
                    target_effect_application_event_ids=target_effect_application_event_ids,
                    chain_state_before=chain_state_before,
                    chain_state_after=chain_state_after,
                    chain_prepared_by_action_id=chain_prepared_by_action_id,
                    chain_consumed=chain_consumed,
                    chain_empowered=chain_empowered,
                    empowered_by_action_instance_id=empowered_by_action_instance_id,
                    chain_prepared_by_action_instance_id=(
                        chain_prepared_by_action_instance_id
                    ),
                    chain_consumed_by_action_instance_id=(
                        chain_consumed_by_action_instance_id
                    ),
                    chain_window_before=chain_window_before,
                    chain_window_after=chain_window_after,
                    power_component=power_component,
                    power_multiplier=power_multiplier,
                    damage_power_multiplier=damage_power_multiplier,
                    healing_power_multiplier=healing_power_multiplier,
                    barrier_power_multiplier=barrier_power_multiplier,
                    path_triggers=dodge_path_triggers,
                    path_power_multiplier=D(target_path.get("damage_power", D(1))),
                    path_final_damage_bonus=D(
                        target_path.get("final_damage_bonus", ZERO)
                    ),
                    aim_stacks=int(target_path.get("aim_stacks", 0)),
                    path_per_bonus=D(target_path.get("per_bonus", ZERO)),
                    path_crit_bonus=D(target_path.get("crit_bonus", ZERO)),
                )
            )
            action_event_indices.append(event_index)
            continue

        rng = CombatRng(state.id, state.rng_cursor)
        critical = False
        if direct_eligible:
            target_debuff_bonus = (
                action.crit_bonus_if_target_debuffed
                if any(
                    effect.kind == "debuff" and effect.remaining > 0
                    for effect in target.effects
                )
                else ZERO
            )
            next_direct_bonus = D(
                _path_resolution.get("next_direct_crit_bonus", ZERO)
            )
            crit_points = (
                actor.stat("crit")
                + target_debuff_bonus
                + next_direct_bonus
                + D(target_path.get("crit_bonus", ZERO))
            )
            if state.pvp_mode:
                crit_points = min(D(40), crit_points)
            crit_chance = (
                chance_from_percentage_points(crit_points)
                if current_ruleset
                else D("0.05")
            )
            if crit_chance > ZERO:
                crit_purpose = (
                    (
                        f"critical:{actor_id}:{action_id}:{target.id}:hit:{resolved_hit_index}"
                        if resolved_hit_count > 1
                        else f"critical:{actor_id}:{action_id}:{target.id}"
                    )
                    if current_ruleset
                    else f"critical:{actor_id}:{action_id}"
                )
                critical = rng.chance(crit_chance, crit_purpose)
        if (
            direct_eligible
            and actor.passives
            and _fighter_side(state, actor_id) != _fighter_side(state, target_key)
        ):
            if actor.path_state.get(PASSIVE_STATE_KEY, {}).get(SET_SURE_CRIT) and _set_happens(
                state, actor, "observatorio", 4, f"set:observatorio:{actor_id}:{action_id}"
            ):
                critical = True
            _passive_flags(actor).pop(SET_SURE_CRIT, None)
            if critical and (sharp := _set_value(state, actor, "vaelith", 2)):
                damage_coefficient *= D(1) + sharp

        defender_reduction = ZERO
        if target.defending:
            defender_reduction = defend_reduction(
                creature=not target.character_class,
                pvp=state.pvp_mode,
                art=_is_art_action(action_id, action),
                round_=state.round,
            )
            if target.race == "cinereo":
                defender_reduction += D("0.07")
            if target.character_class == "sentinela" and _has_talent(
                target, "postura_de_ferro"
            ):
                defender_reduction += D("0.02")
            if target.passives:
                defender_reduction += _set_value(state, target, "sentinela_vigia", 2)
        blocked = False
        if current_ruleset and direct_eligible:
            # GDD §9.3: Bloqueio tem teto de 30% em qualquer combate.
            block_chance = chance_from_percentage_points(min(BLOCK_CAP, target.stat("block")))
            if block_chance > ZERO:
                blocked = rng.chance(
                    block_chance,
                    (
                        f"block:{actor_id}:{action_id}:{target.id}:hit:{resolved_hit_index}"
                        if resolved_hit_count > 1
                        else f"block:{actor_id}:{action_id}:{target.id}"
                    ),
                )
        state.rng_cursor = rng.cursor
        if blocked:
            if target.passives:
                _set_on_block(state, actor, target, target_key)
            for passive_id in (passives.REVIDE, passives.SET_VIGILIA_4):
                if passive_id in target.passives:
                    _passive_flags(target)[passive_id] = True

        mitigation_without_defender = (
            combine_active_mitigation(D("0.35")) if blocked else ZERO
        )
        mitigation_parts = []
        if target.defending:
            mitigation_parts.append(defender_reduction)
        if blocked:
            mitigation_parts.append(D("0.35"))
        mitigation = combine_active_mitigation(*mitigation_parts)
        penetration = (actor.stat("per") if current_ruleset else ZERO) + (
            action.per_bonus_if_target_poisoned
            if any(
                dot.kind == "poison" and dot.stacks > 0 and dot.remaining > 0
                for dot in state.dot_states.get(target.id, ())
            )
            else ZERO
        ) + action.actor_per_bonus + (
            action.actor_per_bonus_if_target_bleeding
            if any(
                dot.kind == "bleed" and dot.stacks > 0 and dot.remaining > 0
                for dot in state.dot_states.get(target.id, ())
            )
            else ZERO
        ) + (
            action.actor_per_bonus_if_target_hp_fraction_at_most
            if target.stats.hp > ZERO
            and target.hp <= target.stats.hp * action.actor_per_bonus_hp_fraction_threshold
            else ZERO
        ) + D(target_path.get("per_bonus", ZERO)) + (
            D(8)
            if retaliation_used
            and actor.character_class == "sentinela"
            and _has_talent(actor, "ponta_revidada")
            else ZERO
        )
        damage = (
            direct_damage(
                _fighter_stat(state, actor_id, "attack"),
                damage_coefficient,
                D(
                    target_path.get(
                        "pre_event_defense",
                        _fighter_stat(state, target_key, "defense"),
                    )
                ),
                actor.level,
                critical=critical,
                mitigation=mitigation,
                penetration=penetration,
            )
            if direct_eligible
            else 0
        )
        # Agilidade: o golpe de um monstro pega de raspão em quem é mais ágil que o normal.
        agility_factor = (
            agility_damage(
                target.level, target.stat("agility"), _fighter_stat(state, actor_id, "agility")
            )
            if direct_eligible and target.character_class and not actor.character_class
            else D(1)
        )
        if damage > 0 and agility_factor != D(1):
            # Arredonda para o mais próximo: para cima, +2% num golpe de 8 viraria +12%.
            damage = max(1, int((D(damage) * agility_factor).quantize(D(1), ROUND_HALF_UP)))
        direct_damage_before_final_reduction = damage
        interpor_effect = next(
            (
                effect
                for effect in target.effects
                if effect.stat == "interpor_next_direct"
                and effect.kind == "buff"
                and effect.remaining > 0
            ),
            None,
        )
        interpor_reduction = (
            min(D(1), interpor_effect.magnitude)
            if direct_eligible and interpor_effect is not None
            else ZERO
        )
        direct_final_reduction = min(
            D(1),
            target.protection_layers * target.protection_reduction_per_layer
            + D(
                target_path.get(
                    "pre_event_damage_aura_reduction",
                    _damage_aura_reduction(state, target_key),
                )
            )
            + sum(
                (
                    target.tagged_direct_damage_reductions.get(tag, ZERO)
                    for tag in target_state_tags
                ),
                ZERO,
            )
            + interpor_reduction,
        )
        if direct_eligible and direct_final_reduction > ZERO:
            damage = int(
                game_ceil(
                    D(direct_damage_before_final_reduction)
                    * (D(1) - direct_final_reduction)
                )
            )
        # Antecipação protects against the first positive direct-damage
        # component resolved in a combat. A miss or a component already reduced
        # to zero by other direct-damage reductions does not spend the trigger;
        # a Barrier is later in the pipeline, so full Barrier absorption still
        # counts. The 7 percentage points join the existing direct-reduction
        # stage and are capped by that stage's normal 100% limit.
        anticipation_used = target.path_state.get("vigia_antecipacao_used")
        if (
            direct_eligible
            and damage > 0
            and target.character_class == "vigia"
            and _has_talent(target, "antecipacao")
            and not anticipation_used
        ):
            direct_final_reduction = min(D(1), direct_final_reduction + D("0.07"))
            damage = int(
                game_ceil(
                    D(direct_damage_before_final_reduction)
                    * (D(1) - direct_final_reduction)
                )
            )
            target.path_state["vigia_antecipacao_used"] = True
        # Destino Adiado shares Antecipação's first-positive-component timing:
        # after existing direct reductions, before Barrier absorption. Keep its
        # combat-scoped use separate so another Class's first-hit Talent cannot
        # consume the Oráculo's allowance.
        if (
            direct_eligible
            and damage > 0
            and target.character_class == "oraculo"
            and _has_talent(target, "destino_adiado")
            and not target.path_state.get("oraculo_destino_adiado_used")
        ):
            direct_final_reduction = min(
                D(1), direct_final_reduction + D("0.07")
            )
            damage = int(
                game_ceil(
                    D(direct_damage_before_final_reduction)
                    * (D(1) - direct_final_reduction)
                )
            )
            target.path_state["oraculo_destino_adiado_used"] = True
        primeiro_desvio_used = target.path_state.get(
            "errante_primeiro_desvio_used"
        )
        if (
            direct_eligible
            and damage > 0
            and target.character_class == "errante"
            and _has_talent(target, "primeiro_desvio")
            and primeiro_desvio_used != str(state.id)
        ):
            # Like Antecipação and Destino Adiado, this is a first positive
            # Direct Damage component reduction after existing direct
            # reductions and before Barrier absorption. The combat id keeps
            # each Class' one-use allowance independent and reconnect-safe.
            direct_final_reduction = min(
                D(1), direct_final_reduction + D("0.08")
            )
            damage = int(
                game_ceil(
                    D(direct_damage_before_final_reduction)
                    * (D(1) - direct_final_reduction)
                )
            )
            target.path_state["errante_primeiro_desvio_used"] = str(state.id)
        if (
            direct_eligible
            and damage > 0
            and missions.VIGIA in target.mission_effects
            and not target.path_state.get("mission_gate_used")
        ):
            # Item do Vigia: mesma etapa dos Talentos de primeiro golpe, antes da Barreira.
            direct_final_reduction = min(
                D(1), direct_final_reduction + missions.VIGIA_REDUCTION
            )
            damage = int(
                game_ceil(
                    D(direct_damage_before_final_reduction)
                    * (D(1) - direct_final_reduction)
                )
            )
            target.path_state["mission_gate_used"] = True
        path_final_damage_bonus = D(target_path.get("final_damage_bonus", ZERO))
        path_triggers = list(target_path.get("triggers", ()))
        if (
            direct_eligible
            and direct_damage_before_final_reduction > ZERO
            and interpor_effect is not None
        ):
            # Interpor is a recipient-bound next Direct Damage reduction. It
            # joins the shared pre-Barrier mitigation stage and is consumed by
            # the first positive component, even when a Barrier absorbs it all.
            target.effects = [
                effect
                for effect in target.effects
                if effect.instance_id != interpor_effect.instance_id
            ]
            path_triggers.append("sentinela.interpor_consumido")
        if (
            actor.selected_path == "carrasco"
            and direct_eligible
            and target.hp <= target.stats.hp * D("0.40")
        ):
            path_final_damage_bonus += D("0.08")
            path_triggers.append("carrasco.sentenca")
        if direct_eligible and path_final_damage_bonus > ZERO:
            damage = int(
                game_ceil(D(damage) * (D(1) + path_final_damage_bonus))
            )
        pressure_stacks = (
            state.pressure_stacks
            if _fighter_side(state, actor_id) == "enemy"
            else 0
        )
        if direct_eligible and pressure_stacks > 0:
            damage = int(
                game_ceil(
                    D(damage)
                    * (D(1) + state.pressure_step * pressure_stacks)
                )
            )
        damage_without_defender = damage
        if target.defending and direct_eligible:
            damage_without_defender = direct_damage(
                _fighter_stat(state, actor_id, "attack"),
                damage_coefficient,
                D(
                    target_path.get(
                        "pre_event_defense",
                        _fighter_stat(state, target_key, "defense"),
                    )
                ),
                actor.level,
                critical=critical,
                mitigation=mitigation_without_defender,
                penetration=penetration,
            )
            if agility_factor != D(1):
                damage_without_defender = max(
                    1, int(game_ceil(D(damage_without_defender) * agility_factor))
                )
            if direct_final_reduction > ZERO:
                damage_without_defender = int(
                    game_ceil(
                        D(damage_without_defender)
                        * (D(1) - direct_final_reduction)
                    )
                )
            if path_final_damage_bonus > ZERO:
                damage_without_defender = int(
                    game_ceil(
                        D(damage_without_defender)
                        * (D(1) + path_final_damage_bonus)
                    )
                )
            if pressure_stacks > 0:
                damage_without_defender = int(
                    game_ceil(
                        D(damage_without_defender)
                        * (D(1) + state.pressure_step * pressure_stacks)
                    )
                )
        defender_prevented_damage = (
            max(0, damage_without_defender - damage)
            if target.defending and direct_eligible
            else 0
        )

        barrier_absorbed_sources: list[str] = []
        actual_damage, barrier_absorbed = _deal_combat_damage(
            state,
            target_key,
            damage,
            source_key=actor_id,
            absorbed_sources=barrier_absorbed_sources,
        )
        if actual_damage > 0:
            if defer_aoe_phase_triggers:
                aoe_phase_trigger_pending = True
            else:
                _resolve_phase_triggers(state)
        if (
            direct_eligible
            and actual_damage > 0
            and passives.ESPINHOS in target.passives
            and _fighter_side(state, actor_id) != _fighter_side(state, target_key)
        ):
            thorns = (
                actual_damage * _passive(state, target, passives.ESPINHOS)
            ).quantize(D(1), ROUND_HALF_UP)
            if thorns > ZERO:
                returned, _ = _deal_combat_damage(
                    state, actor_id, thorns, source_key=target_key
                )
                _passive_event(
                    state, target_key, passives.ESPINHOS, actor, damage=int(returned)
                )
                if returned > ZERO:
                    if defer_aoe_phase_triggers:
                        aoe_phase_trigger_pending = True
                    else:
                        _resolve_phase_triggers(state)
        if (
            direct_eligible
            and damage > 0
            and actor.character_class == "vigia"
            and _fighter_side(state, actor_id) != _fighter_side(state, target_key)
        ):
            generated = _path_resolution.setdefault("aim_generated_targets", set())
            snapshot_stacks = int(target_path.get("aim_stacks", 0))
            maximum = (
                4
                if actor.selected_path == "atirador"
                else 2
                if actor.selected_path == "rastreador"
                else 3
            )
            if (
                snapshot_stacks >= maximum
                and _has_talent(actor, "cacada_metodica")
                and not _path_resolution.get("aim_max_hit_target_id")
            ):
                _path_resolution["aim_max_hit_target_id"] = target.id

            is_rastros_area = (
                actor.selected_path == "rastreador"
                and _is_named_art(action_id, action, "chuva_de_rastros")
            )
            primary_target_id = _path_resolution.get("primary_target_id")
            can_generate_base = target.id == primary_target_id or is_rastros_area
            stacks = 0
            generated_normal_mira = False
            if target.id not in generated and can_generate_base:
                stacks = _grant_aim(
                    state,
                    actor_id,
                    target_key,
                    trigger="chuva_de_rastros" if is_rastros_area else "direct",
                )
                generated_normal_mira = stacks > 0

            used_acquisition = actor.path_state.setdefault("aim_acquisition_used", {})
            if (
                snapshot_stacks == 0
                and _has_talent(actor, "aquisicao_rapida")
                and isinstance(used_acquisition, dict)
                and not used_acquisition.get(target.id)
            ):
                # This is the explicit per-target exception in GDD §49.5.
                # Unlike ordinary Mira generation, it may apply to a valid
                # secondary AoE target. Eligibility was frozen from the
                # action-start Mira snapshot above, and positive pre-Barrier
                # direct damage has already been established here.
                extra_stacks = _grant_aim(
                    state,
                    actor_id,
                    target_key,
                    trigger="aquisicao_rapida",
                )
                # Consume the per-target combat allowance on the first
                # eligible event even if the path cap currently prevents a
                # Mira from being added. A later retry or newly freed target
                # slot must not replay this one-time trigger.
                used_acquisition[target.id] = True
                if extra_stacks:
                    stacks = extra_stacks

            if (
                target.id not in generated
                and can_generate_base
                and actor.selected_path == "atirador"
                and _is_named_art(action_id, action, "fixar_alvo")
            ):
                extra_stacks = _grant_aim(
                    state,
                    actor_id,
                    target_key,
                    trigger="fixar_alvo",
                )
                stacks = extra_stacks or stacks
                generated_normal_mira = generated_normal_mira or extra_stacks > 0

            if generated_normal_mira:
                generated.add(target.id)
            if stacks:
                path_triggers.append("vigia.mira_gerada")
                target_path["aim_stacks_after"] = stacks
        if direct_eligible and protection_layers_before > 0:
            target.protection_layers -= 1
        protection_layers_after = target.protection_layers
        total_vamp_damage += actual_damage
        ward_blocked: list[str] = []
        status_applied = False
        effect_application_event_id = ""
        applied_effect = None
        dot_application_event_id = ""
        dot_application_kind = ""
        target_effects_application_id = ""
        target_effects_applied = False
        target_attack_debuff = action.attack_debuff + target_path.get(
            "attack_debuff_bonus", ZERO
        )
        if target_attack_debuff and target.hp > 0 and effect_trigger_applies:
            wards_before = target.ward_charges if target.ward_remaining > 0 else 0
            applied_effect_id = action.effect_id or action.id
            effect_application_event_id = (
                f"{state.id.hex}:{state.version}:{len(state.events)}:effect:"
                f"{applied_effect_id}:{target.id}"
            )
            attack_debuff_effect = Effect(
                id=applied_effect_id,
                stat=action.effect_stat or "attack",
                magnitude=target_attack_debuff,
                remaining=(
                    min(3, action.duration + 1)
                    if actor.selected_path == "sabotador" and action.duration in {1, 2}
                    else action.duration
                ),
                applied_opportunity=target.opportunity,
            )
            guard_integrity_applied = _guard_integrity_can_reduce(
                state, target, attack_debuff_effect
            )
            if guard_integrity_applied:
                attack_debuff_effect.magnitude *= D("0.90")
            status_applied = apply_effect(
                state,
                target,
                attack_debuff_effect,
                application_event=effect_application_event_id,
            )
            if status_applied and guard_integrity_applied:
                target.path_state.pop("guard_integrity_debuff", None)
            if not status_applied and target.ward_charges < wards_before:
                ward_blocked.append(action.id)
            if not status_applied:
                effect_application_event_id = ""
            else:
                applied_effect = next(
                    (
                        effect
                        for effect in target.effects
                        if effect.application_event == effect_application_event_id
                    ),
                    None,
                )

        if action.target_effects and target.hp > 0 and effect_trigger_applies:
            application_id = (
                f"{state.id.hex}:{state.version}:{len(state.events)}:target-effects:"
                f"{action.id}:{target.id}"
            )
            guard_effect_index = next(
                (
                    index
                    for index, effect in enumerate(action.target_effects)
                    if _guard_integrity_can_reduce(state, target, effect)
                ),
                None,
            )
            target_effects = tuple(
                Effect(
                    id=effect.id,
                    stat=effect.stat,
                    magnitude=(
                        effect.magnitude * D("0.90")
                        if index == guard_effect_index
                        else effect.magnitude
                    ),
                    remaining=_path_effect_duration(
                        actor, effect, effect.duration
                    ),
                    applied_opportunity=target.opportunity,
                    kind=effect.kind,
                    stat_modifier_mode=effect.stat_modifier_mode,
                    removable=effect.removable,
                    unremovable=effect.unremovable,
                    fixed_mechanic=effect.fixed_mechanic,
                    hard_cc=effect.hard_cc,
                )
                for index, effect in enumerate(action.target_effects)
            )
            target_effects_applied = apply_effect_batch(
                state, target, target_effects, application_event=application_id
            )
            if target_effects_applied:
                target_effects_application_id = application_id
                status_applied = True
                effect_application_event_id = application_id
                applied_effect = next(
                    (
                        effect
                        for effect in target.effects
                        if effect.application_event == application_id
                    ),
                    None,
                )
                if guard_effect_index is not None:
                    guarded_id = action.target_effects[guard_effect_index].id
                    guarded_effect_applied = any(
                        effect.application_event == application_id
                        and effect.id == guarded_id
                        for effect in target.effects
                    )
                    if guarded_effect_applied:
                        target.path_state.pop("guard_integrity_debuff", None)

        if damage > 0 and target.hp > 0:
            enemy_actor = _fighter_side(state, actor_id) == "enemy"
            rider = (
                "bleed"
                if state.variant == "hemorrhagic"
                else "poison"
                if state.variant == "venomous"
                else None
            ) if enemy_actor else None
            native_kind = action.native_dot_kind
            native_stacks = action.native_dot_stacks
            if native_kind == "poison" and any(
                dot.kind == "poison" and dot.stacks > 0 and dot.remaining > 0
                for dot in state.dot_states.get(target.id, ())
            ):
                native_stacks += action.native_dot_stacks_if_target_poisoned
            if (
                enemy_actor
                and native_kind is None
                and native_stacks == 0
                and action_id == "rend"
            ):
                native_kind, native_stacks = "bleed", 1
            chosen = native_kind or rider
            if chosen and effect_trigger_applies:
                snapshot = actor.stat("attack")
                wards_before = target.ward_charges if target.ward_remaining > 0 else 0
                candidate_application_event_id = (
                    f"{state.id.hex}:{state.version}:{len(state.events)}:dot:"
                    f"{chosen}:{target.id}"
                )
                applied = apply_dot_stacks(
                    state,
                    target,
                    kind=chosen,
                    snapshots=[snapshot] * (native_stacks if native_kind else 1),
                    source=actor.id,
                    duration=_DOT_DURATIONS[chosen],
                    application_event=candidate_application_event_id,
                )
                if applied:
                    dot_application_event_id = candidate_application_event_id
                    dot_application_kind = chosen
                if not applied and target.ward_charges < wards_before:
                    ward_blocked.append(chosen)

            if (
                int(actor.path_state.get(HUNT_OIL_KEY, 0)) > 0
                and direct_eligible
                and target_index == 0
                and resolved_hit_index == 1
                and (target.elite or target.boss)
                and _fighter_side(state, actor_id) != _fighter_side(state, target_key)
            ):
                actor.path_state[HUNT_OIL_KEY] -= 1
            oil = coated_oil(actor)
            if (
                oil is not None
                and direct_eligible
                and target_index == 0
                and resolved_hit_index == 1
                and _fighter_side(state, actor_id) != _fighter_side(state, target_key)
            ):
                # Um golpe gasta uma carga, mesmo em área: o Óleo pega no alvo principal.
                _apply_consumable_dot(state, actor, target, oil[0], 1, flask=True)
                actor.path_state[OIL_KEY]["hits"] = oil[1] - 1
                if oil[1] <= 1:
                    actor.path_state.pop(OIL_KEY)
            if (
                actor.passives
                and direct_eligible
                and target_index == 0
                and resolved_hit_index == 1
                and _fighter_side(state, actor_id) != _fighter_side(state, target_key)
            ):
                # Como o Óleo: um sorteio por golpe, no alvo principal.
                for passive_id, dot_kind in passives.DOT_OF.items():
                    if _passive_chance(
                        state,
                        _passive(state, actor, passive_id),
                        f"passive:{passive_id}:{actor_id}:{action_id}:{target.id}",
                    ) and _apply_consumable_dot(state, actor, target, dot_kind, 1):
                        _passive_event(
                            state, actor_id, passive_id, target, dot_kind=dot_kind
                        )
                if (
                    _is_art_action(action_id, action)
                    and _passive_chance(
                        # O valor é a chance; entre jogadores já vem pela metade.
                        state, _set_value(state, actor, "varkhenn", 4),
                        f"set:varkhenn:{actor_id}:{action_id}:{target.id}",
                    )
                    and _apply_consumable_dot(state, actor, target, "burn", 1)
                ):
                    _passive_event(
                        state, actor_id, "conjunto_varkhenn_4", target, dot_kind="burn"
                    )

        if actor.character_class == "errante":
            applied_event_ids = {
                event_id
                for event_id in (
                    effect_application_event_id,
                    target_effects_application_id,
                )
                if event_id
            }
            applied_normal_debuff = any(
                effect.application_event in applied_event_ids
                and effect.kind == "debuff"
                and effect.remaining > 0
                and effect.stacks > 0
                and not effect.fixed_mechanic
                for effect in target.effects
            )
            if dot_application_event_id or applied_normal_debuff:
                _path_resolution["errante_negative_effect_applied"] = True
                if (
                    _is_art_action(action_id, action)
                    and target.id == _path_resolution.get("primary_target_id")
                    and _fighter_side(state, actor_id) != _fighter_side(state, target_key)
                ):
                    # Brecha: só Arte, só o alvo primário, no máximo uma por ação.
                    _path_resolution["errante_brecha_target_id"] = target.id

        agility_debuff_applied = False
        if actor.character_class == "vigia":
            agility_debuff_applied = any(
                effect.application_event == target_effects_application_id
                and effect.stat == "agility"
                and effect.kind == "debuff"
                and effect.remaining > 0
                and not effect.fixed_mechanic
                for effect in target.effects
            ) or bool(
                applied_effect is not None
                and applied_effect.stat == "agility"
                and applied_effect.kind == "debuff"
                and not applied_effect.fixed_mechanic
            )
            if agility_debuff_applied:
                _path_resolution["rastreador_agility_applied"] = True
        if actor.character_class == "vigia" and actor.selected_path == "rastreador":
            if dot_application_event_id or agility_debuff_applied:
                generated = _path_resolution.setdefault("aim_generated_targets", set())
                if target.id not in generated:
                    stacks = _grant_aim(
                        state,
                        actor_id,
                        target_key,
                        trigger="status",
                    )
                    if stacks:
                        generated.add(target.id)
                        path_triggers.append("rastreador.mira_gerada")
                        target_path["aim_stacks_after"] = stacks

        target_healed = D(0)
        base_healing = D(0)
        calculated_healing = D(0)
        received_healing_multiplier = D(1)
        overheal = D(0)
        if (
            action.heal_coefficient > ZERO
            and target.hp > 0
            and effect_trigger_applies
        ):
            base_healing = (
                actor.stat("attack")
                * action.heal_coefficient
                * target_healing_power
            )
            received_healing_multiplier = healing_received_multiplier(state, target_key)
            calculated_healing = game_ceil(
                base_healing * received_healing_multiplier
            )
            calculated_healing = _pvp_adjusted_healing(state, calculated_healing)
            ally = target_key != actor_id and _fighter_side(state, target_key) == _fighter_side(
                state, actor_id
            )
            if ally and actor.passives and (mend := _set_value(state, actor, "santuario", 2)):
                calculated_healing = game_ceil(calculated_healing * (D(1) + mend))
            target_healed = calculated_healing
            target_healed = min(
                max(ZERO, target_healed),
                max(ZERO, target.stats.hp - target.hp),
            )
            overheal = max(ZERO, calculated_healing - target_healed)
            target.hp += target_healed
            _set_overheal(state, target_key, overheal)

        target_barrier = ZERO
        if (
            action.target_barrier_coefficient > ZERO
            and target.hp > 0
            and effect_trigger_applies
        ):
            target_barrier = game_ceil(
                actor.stat("attack")
                * action.target_barrier_coefficient
                * target_barrier_power
                * _barrier_received_multiplier(state, target_key)
            )
            target_barrier = max(ZERO, target_barrier)
            if target_barrier > ZERO:
                target_barrier = _apply_barrier(
                    target,
                    applier_id=actor.id,
                    effect_definition_id=action.id,
                    value=target_barrier,
                    duration=max(0, action.target_barrier_duration),
                    applied_opportunity=target.opportunity,
                    round_number=state.round,
                    debuff_magnitude_reduction=(
                    action.target_barrier_debuff_magnitude_reduction
                    ),
                    bound_effect_ids=action.barrier_bound_effect_ids,
                )
                if target_barrier > ZERO:
                    applied_barrier_source = f"{actor.id}:{action.id}"
                    applied_barrier_duration = max(0, action.target_barrier_duration)

        if actor.character_class == "oraculo" and _is_art_action(action_id, action):
            applied_target_effects = [
                effect
                for effect in target.effects
                if effect.remaining > 0
                and not effect.fixed_mechanic
                and (
                    effect.application_event == effect_application_event_id
                    or effect.application_event == target_effects_application_id
                )
            ]
            if target.id == _path_resolution.get("primary_target_id"):
                if (
                    _fighter_side(state, actor_id) != _fighter_side(state, target_key)
                    and (dot_application_event_id or any(
                    effect.kind == "debuff" for effect in applied_target_effects
                    ))
                ):
                    _path_resolution["omen_offensive_applied_target_id"] = target.id
                if (
                    _fighter_side(state, actor_id) == _fighter_side(state, target_key)
                    and (
                        target_barrier > ZERO
                        or any(effect.kind == "buff" for effect in applied_target_effects)
                    )
                ):
                    _path_resolution["omen_defensive_applied_target_id"] = target.id

        action_event_sequence = len(state.events)
        state.events.append(
            CombatEvent(
                action_event_sequence,
                state.round,
                actor_id,
                action_id,
                target.id,
                damage,
                critical,
                target_healed,
                applied_effect.id if applied_effect is not None else "",
                barrier_absorbed=barrier_absorbed,
                barrier_value=target_barrier,
                barrier_total_after=target.barrier,
                barrier_duration=applied_barrier_duration,
                barrier_absorbed_sources=tuple(barrier_absorbed_sources),
                blocked=blocked,
                actor_entity_id=actor.id,
                calculated_damage=damage,
                effective_damage=int(actual_damage),
                target_defending=target_defending,
                defender_mitigation_applied=defender_prevented_damage > 0,
                defender_prevented_damage=defender_prevented_damage,
                target_barrier_source=target_barrier_source,
                barrier_applied_source=applied_barrier_source,
                prepared_resolution=prepared_resolution,
                target_effect_ids=target_effect_ids,
                target_effect_application_event_ids=target_effect_application_event_ids,
                actor_effect_ids=actor_effect_ids,
                effect_application_event_id=effect_application_event_id,
                prepared_action_instance_id=prepared_action_instance_id,
                response_to_prepared_action_instance_id=response_to_prepared_action_instance_id,
                dot_kind=dot_application_kind,
                dot_application_event_id=dot_application_event_id,
                retaliation_valid=retaliation_valid,
                retaliation_used=retaliation_used,
                retaliation_activation_id=str(
                    retaliation_context.get("activation_id", "")
                ),
                retaliation_source_type=retaliation_source_type,
                retaliation_source_event_id=str(
                    retaliation_context.get("source_event_id", "")
                ),
                retaliation_source_actor_id=retaliation_source_actor_id,
                action_instance_id=action_instance_id,
                hit_index=resolved_hit_index,
                hit_count=resolved_hit_count,
                protection_layers_before=protection_layers_before,
                protection_layers_after=protection_layers_after,
                target_state_tags=target_state_tags,
                chain_state_before=chain_state_before,
                chain_state_after=chain_state_after,
                chain_prepared_by_action_id=chain_prepared_by_action_id,
                chain_consumed=chain_consumed,
                chain_empowered=chain_empowered,
                empowered_by_action_instance_id=empowered_by_action_instance_id,
                    chain_prepared_by_action_instance_id=(
                        chain_prepared_by_action_instance_id
                    ),
                    chain_consumed_by_action_instance_id=(
                        chain_consumed_by_action_instance_id
                    ),
                    chain_window_before=chain_window_before,
                    chain_window_after=chain_window_after,
                    power_component=power_component,
                    power_multiplier=power_multiplier,
                    damage_power_multiplier=damage_power_multiplier,
                    healing_power_multiplier=healing_power_multiplier,
                    barrier_power_multiplier=target_barrier_power,
                    path_triggers=tuple(path_triggers),
                    path_power_multiplier=(
                        D(target_path.get("damage_power", D(1)))
                        if power_component == "damage"
                        else D(target_path.get("healing_power", D(1)))
                        if power_component == "healing"
                        else D(target_path.get("barrier_power", D(1)))
                        * (D("1.10") if actor.selected_path == "bastiao" else D(1))
                        if power_component == "barrier"
                        else D(1)
                    ),
                    path_final_damage_bonus=path_final_damage_bonus,
                    aim_stacks=int(
                        target_path.get("aim_stacks_after", target_path.get("aim_stacks", 0))
                    ),
                    aim_gained=max(
                        0,
                        int(target_path.get("aim_stacks_after", 0))
                        - int(target_path.get("aim_stacks", 0)),
                    ),
                path_per_bonus=D(target_path.get("per_bonus", ZERO)),
                path_crit_bonus=D(target_path.get("crit_bonus", ZERO)),
                trigger_scope=action.effect_trigger_scope,
                applied_effect_stat=applied_effect.stat if applied_effect else "",
                applied_effect_magnitude=(
                    applied_effect.magnitude if applied_effect else ZERO
                ),
                applied_effect_duration=applied_effect.remaining if applied_effect else 0,
                applied_effect_kind=applied_effect.kind if applied_effect else "",
                applied_effect_removable=(
                    applied_effect.removable if applied_effect else False
                ),
                actor_effect_facts=actor_effect_facts,
                base_healing=base_healing,
                calculated_healing=calculated_healing,
                effective_healing=target_healed,
                healing_received_multiplier=received_healing_multiplier,
                overheal=overheal,
                target_hp_after=target.hp,
                    fighter_hp_after=tuple(
                        sorted((fighter.id, fighter.hp) for fighter in state.fighters.values())
                    ),
                    pressure_stacks=pressure_stacks,
                )
        )
        action_event_indices.append(action_event_sequence)

        if current_ruleset and defender_prevented_damage > 0 and target.character_class:
            target.path_state[CONTRA_ATAQUE_KEY] = {"expires_opportunity": target.opportunity + 1}
        if (
            current_ruleset
            and defender_prevented_damage > 0
            and target.character_class == "sentinela"
            and _grant_action_retaliation
        ):
            _grant_defender_retaliation(
                state,
                target_key=target_key,
                source_actor=actor,
                source_event_id=f"{state.id.hex}:{action_event_sequence}",
            )

        for effect_id in ward_blocked:
            state.events.append(
                CombatEvent(
                    len(state.events),
                    state.round,
                    target_key,
                    "resguardo:block",
                    target.id,
                    effect_id=effect_id,
                    actor_entity_id=target.id,
                    action_instance_id=action_instance_id,
                )
            )

    applied_actor_effect_ids = (
        _apply_action_self_effect(state, actor, action)
        if _hit_index in {None, 1}
        else ()
    )
    if actor.character_class == "oraculo" and _is_art_action(action_id, action):
        applied_actor_buffs = [
            effect
            for effect in actor.effects
            if effect.id in applied_actor_effect_ids
            and effect.kind == "buff"
            and effect.remaining > 0
            and not effect.fixed_mechanic
        ]
        if applied_actor_buffs:
            _path_resolution["omen_defensive_applied_target_id"] = actor.id
    if applied_actor_effect_ids and action_event_indices:
        first = action_event_indices[0]
        applied_actor_effect = next(
            (
                effect
                for effect in actor.effects
                if effect.id == applied_actor_effect_ids[0]
                and effect.remaining > 0
            ),
            None,
        )
        state.events[first] = replace(
            state.events[first],
            actor_effect_id=applied_actor_effect_ids[0],
            actor_effect_ids=tuple(
                sorted(set(state.events[first].actor_effect_ids) | set(applied_actor_effect_ids))
            ),
            actor_applied_effect_stat=(
                applied_actor_effect.stat if applied_actor_effect else ""
            ),
            actor_applied_effect_magnitude=(
                applied_actor_effect.magnitude if applied_actor_effect else ZERO
            ),
            actor_applied_effect_duration=(
                applied_actor_effect.remaining if applied_actor_effect else 0
            ),
            actor_applied_effect_kind=(
                applied_actor_effect.kind if applied_actor_effect else ""
            ),
        )

    # Content vampirism is applied from eligible direct HP damage for this action.
    action_vamp_healed = D(0)
    if (
        _fighter_side(state, actor_id) == "enemy"
        and action.vampirism_fraction > ZERO
        and total_vamp_damage > ZERO
    ):
        action_vamp_cap = (
            actor.stats.hp * action.vampirism_cap_hp_fraction
            if action.vampirism_cap_hp_fraction is not None
            else actor.stats.hp - actor.hp
        )
        action_vamp_healed = min(
            _pvp_adjusted_healing(
                state,
                min(
                    game_ceil(total_vamp_damage * action.vampirism_fraction),
                    action_vamp_cap,
                ),
            ),
            actor.stats.hp - actor.hp,
        )
        action_vamp_healed = max(ZERO, action_vamp_healed)
        actor.hp += action_vamp_healed
        if action_vamp_healed > ZERO and action_event_indices:
            event_index = next(
                (
                    index
                    for index in action_event_indices
                    if state.events[index].effective_damage > 0
                ),
                action_event_indices[0],
            )
            state.events[event_index] = replace(
                state.events[event_index],
                healed=state.events[event_index].healed + action_vamp_healed,
            )

    # Hemário vampirism is per action, including AoE: aggregate eligible HP damage
    # and apply the existing 3% HP-Max cap once.
    vamp_healed = D(0)
    if (
        actor.race == "hemario"
        and actor.hp <= actor.stats.hp * D("0.40")
        and total_vamp_damage > ZERO
    ):
        vamp_healed = game_ceil(min(
            _pvp_adjusted_healing(
                state,
                min(
                    total_vamp_damage * HEMARIO_VAMPIRISM,
                    actor.stats.hp * HEMARIO_HEAL_CAP,
                ),
            ),
            actor.stats.hp - actor.hp,
        ))
        vamp_healed = max(ZERO, vamp_healed)
        actor.hp += vamp_healed
        if vamp_healed > ZERO and action_event_indices:
            target_event = next(
                (
                    index
                    for index in action_event_indices
                    if state.events[index].effective_damage > 0
                ),
                action_event_indices[0],
            )
            state.events[target_event] = replace(
                state.events[target_event],
                healed=state.events[target_event].healed + vamp_healed,
            )

    # Resolve encounter phases only after every simultaneous AoE result and
    # action-level vampirism have completed against the frozen target snapshot.
    if aoe_phase_trigger_pending:
        _resolve_phase_triggers(state)

    if action.self_state_tags_after is not None:
        actor.training_state_tags = tuple(sorted(set(action.self_state_tags_after)))
    if action.prepares_chain and not chain_state and _hit_index in {None, 1}:
        actor.action_chains[action.prepares_chain] = {
            "prepared_by_action_id": action_id,
            "action_instance_id": action_instance_id,
            "duration": action.prepares_chain_duration,
            "remaining": action.prepares_chain_duration,
            "applied_opportunity": actor.opportunity,
        }
    actor.last_action = action_id
    if _hit_index is None and not prepared_resolution:
        actor.action_use_counts[action_id] = actor.action_use_counts.get(action_id, 0) + 1
    if (action.cooldown or action.blocked_opportunities) and not state.resolving_prepared:
        actor.cooldowns[action_id] = _cooldown_deadline(state, actor_id, actor, action)
    if action.next_direct_crit_bonus > ZERO:
        actor.next_direct_crit_bonus = action.next_direct_crit_bonus
        actor.next_direct_crit_expires_opportunity = (
            actor.opportunity + max(1, action.next_direct_crit_duration)
        )
        actor.next_direct_crit_effect_id = action.next_direct_crit_effect_id or ""
    if _hit_index is None or _hit_index == _hit_count:
        _retaliation_action_resolved(state, actor_id, actor, retaliation_context)
    if action.revive_fighter_keys and _hit_index in {None, 1}:
        defeated = sorted(
            (
                key
                for key in action.revive_fighter_keys
                if key in state.fighters and state.fighters[key].hp <= ZERO
            ),
            key=lambda key: (state.fighters[key].id, key),
        )
        if defeated:
            revived_key = defeated[0]
            revived = state.fighters[revived_key]
            revived.hp = game_ceil(revived.stats.hp * action.revive_hp_fraction)
            revived.encounter_hidden = False
            state.mechanic_events.append(
                CombatEvent(
                    len(state.mechanic_events),
                    state.round,
                    actor_id,
                    f"revive:{revived_key}",
                    target=revived.id,
                    actor_entity_id=actor.id,
                    internal=True,
                )
            )
    _refresh_result(state)
    if prepared_resolution:
        state.prepared_action_instance_id = None
    generated_path_trigger = (
        _finalize_path_action(state, actor_id, action_id, action, _path_resolution)
        if _hit_index is None
        else None
    )
    if generated_path_trigger:
        for index in action_event_indices:
            state.events[index] = replace(
                state.events[index],
                path_triggers=state.events[index].path_triggers
                + (generated_path_trigger,),
            )
    state.resolving_prepared = False
    return True

def _apply_action_self_effect(
    state: Combat, actor: Fighter, action: Action
) -> tuple[str, ...]:
    applied_ids: list[str] = []
    if (
        not action.self_effect_id
        or not action.self_effect_stat
        or action.self_effect_magnitude < ZERO
        or action.self_effect_duration <= 0
    ):
        pass
    else:
        if apply_effect(
            state,
            actor,
            Effect(
                id=action.self_effect_id,
                stat=action.self_effect_stat,
                magnitude=action.self_effect_magnitude,
                remaining=action.self_effect_duration,
                applied_opportunity=actor.opportunity,
                kind=action.self_effect_kind,
                stat_modifier_mode=action.self_effect_modifier_mode,
            ),
            application_event=(
                f"{state.id.hex}:{state.version}:{len(state.events)}:self-effect:"
                f"{action.self_effect_id}"
            ),
        ):
            applied_ids.append(action.self_effect_id)
    for effect in action.self_effects:
        if apply_effect(
            state,
            actor,
            Effect(
                id=effect.id,
                stat=effect.stat,
                magnitude=effect.magnitude,
                remaining=effect.duration,
                applied_opportunity=actor.opportunity,
                kind=effect.kind,
                stat_modifier_mode=effect.stat_modifier_mode,
                removable=effect.removable,
                unremovable=effect.unremovable,
                fixed_mechanic=effect.fixed_mechanic,
                hard_cc=effect.hard_cc,
            ),
            application_event=(
                f"{state.id.hex}:{state.version}:{len(state.events)}:self-effect:{effect.id}"
            ),
        ):
            applied_ids.append(effect.id)
    return tuple(applied_ids)


def _enemy_action(state: Combat, actor_key: str = "enemy") -> str:
    if state.pressure_start_opportunity and state.pressure_cap:
        enemy = state.fighters[actor_key]
        state.pressure_stacks = min(
            state.pressure_cap,
            max(0, enemy.opportunity - state.pressure_start_opportunity + 1),
        )
    if state.pending_response is not None:
        action = state.pending_response
        state.pending_response = None
        return action
    if (
        state.prepared_action is not None
        and state.prepared_source == actor_key
        and state.response_window_seen
    ):
        action = state.prepared_action
        state.prepared_action = None
        state.resolving_prepared = True
        state.response_window_seen = False
        return action
    if state.prepared_action is not None:
        return "hold"
    enemy = state.fighters[actor_key]

    def current_target_key() -> str | None:
        candidates = [
            key
            for key, fighter in state.fighters.items()
            if fighter.hp > ZERO and _fighter_side(state, key) != _fighter_side(state, actor_key)
        ]
        candidates.sort(key=lambda key: (state.fighters[key].id, key))
        if state.ai_target_cycle:
            requested = state.ai_target_cycle[
                state.ai_target_position % len(state.ai_target_cycle)
            ]
            requested_key = _resolve_fighter_key(state, requested)
            if requested_key in candidates:
                return requested_key
        player_candidates = [key for key in candidates if _fighter_side(state, key) == "player"]
        if player_candidates:
            return player_candidates[0]
        return candidates[0] if candidates else None

    def target_condition_blocks(action: Action) -> bool:
        target_key = current_target_key()
        if target_key is None:
            return False
        target = state.fighters[target_key]
        if action.skip_if_target_effect_active and any(
            effect.id == action.skip_if_target_effect_active and effect.remaining > 0
            for effect in target.effects
        ):
            return True
        if action.skip_if_target_dot_at_cap:
            cap = _DOT_STACK_CAPS.get(action.skip_if_target_dot_at_cap, 3)
            if any(
                dot.kind == action.skip_if_target_dot_at_cap
                and dot.remaining > 0
                and dot.stacks >= cap
                for dot in state.dot_states.get(target.id, ())
            ):
                return True
        return False

    def ready(action_id: str) -> bool:
        action = state.enemy_actions.get(action_id)
        if action is None or enemy.cooldowns.get(action_id, 0) > enemy.opportunity:
            return False
        if action.phase_ids and state.phase_id not in action.phase_ids:
            return False
        if enemy.last_action in action.skip_if_actor_last_action:
            return False
        if action.min_living_opponents and sum(
            1
            for key, fighter in state.fighters.items()
            if fighter.hp > ZERO and _fighter_side(state, key) != _fighter_side(state, actor_key)
        ) < action.min_living_opponents:
            return False
        if (
            action.max_uses_per_combat is not None
            and enemy.action_use_counts.get(action_id, 0) >= action.max_uses_per_combat
        ):
            return False
        if action.skip_if_self_effect_active and any(
            effect.id == action.skip_if_self_effect_active and effect.remaining > 0
            for effect in enemy.effects
        ):
            return False
        if action.skip_if_any_self_effect_active and any(
            effect.id in action.skip_if_any_self_effect_active and effect.remaining > 0
            for effect in enemy.effects
        ):
            return False
        if action.requires_defeated_fighter_keys and not any(
            key in state.fighters and state.fighters[key].hp <= ZERO
            for key in action.requires_defeated_fighter_keys
        ):
            return False
        if (
            action.enemy_hp_fraction_below is not None
            and enemy.hp >= enemy.stats.hp * action.enemy_hp_fraction_below
        ):
            return False
        if (
            action.enemy_hp_fraction_at_most is not None
            and enemy.hp > enemy.stats.hp * action.enemy_hp_fraction_at_most
        ):
            return False
        if target_condition_blocks(action):
            return False
        return not (
            action.skip_if_barrier_active
            and enemy.barrier > ZERO
            and enemy.barrier_remaining != 0
        )

    priority = state.ai_priorities.get(actor_key, state.ai_priority)
    if priority:
        for action in priority:
            if ready(action):
                return action
    # Alfa Cinéreo uses content priority rather than a positional cycle.
    cycle = state.ai_cycles.get(actor_key, state.ai_cycle)
    if {"rend", "leap", "bite"}.issubset(cycle):
        # Em grupo as chaves são p1, p2...: vale o jogador de pé com menos Sangramento.
        bleed_count = min(
            (
                next(
                    (
                        dot.stacks
                        for dot in state.dot_states.get(fighter.id, [])
                        if dot.kind == "bleed"
                    ),
                    0,
                )
                for key, fighter in state.fighters.items()
                if _fighter_side(state, key) == "player" and fighter.hp > ZERO
            ),
            default=0,
        )
        if ready("rend") and bleed_count == 0:
            return "rend"
        if ready("leap"):
            return "leap"
        if ready("rend") and bleed_count < 3:
            return "rend"
        return "bite"
    if not cycle:
        return "hold"
    position = state.ai_positions.get(actor_key, 0)
    for _ in range(len(cycle)):
        action = cycle[position]
        position = (position + 1) % len(cycle)
        state.ai_positions[actor_key] = position
        if actor_key == 'enemy':
            state.ai_position = position
        if ready(action):
            return action
    return "hold"


def _advance_to_player(state: Combat) -> None:
    while (
        not state.result
        and state.order
        and not _is_player_turn_actor(state, state.order[state.turn_index])
    ):
        actor_key = state.order[state.turn_index]
        if _fighter_side(state, actor_key) == "enemy":
            action_id = _enemy_action(state, actor_key)
            action = state.enemy_actions.get(action_id)
            resolving_prepared = state.resolving_prepared
            prepared_declaration = bool(
                action
                and (action.prepared is True or (action.prepared is None and action_id == "leap"))
                and not resolving_prepared
            )
            target_id = None
            if action and action.target_mode == "opponent" and state.ai_target_cycle:
                if resolving_prepared:
                    target_id = state.prepared_target
                else:
                    requested = state.ai_target_cycle[
                        state.ai_target_position % len(state.ai_target_cycle)
                    ]
                    requested_key = _resolve_fighter_key(state, requested)
                    if requested_key is not None and state.fighters[requested_key].hp > ZERO:
                        target_id = requested
                    else:
                        candidates = sorted(
                            (
                                fighter.id
                                for key, fighter in state.fighters.items()
                                if fighter.hp > ZERO
                                and _fighter_side(state, key) != _fighter_side(state, actor_key)
                            )
                        )
                        target_id = candidates[0] if candidates else None
            event_start = len(state.events)
            committed = _perform(
                state, actor_key, action_id, target_id=target_id
            )
            if committed and action and action.ai_priority_after:
                state.ai_priorities[actor_key] = action.ai_priority_after
            if committed and not prepared_declaration:
                _record_devastador_charge(
                    state, actor_key, event_start, action_id
                )
            if (
                committed
                and action
                and action.target_mode == "opponent"
                and state.ai_target_cycle
                and not prepared_declaration
            ):
                state.ai_target_position = (
                    state.ai_target_position + 1
                ) % len(state.ai_target_cycle)
        else:
            _perform(state, actor_key, "hold")
        if state.result:
            break
        if state.fighters[actor_key].hp <= 0:
            _advance_turn_cursor(state)
        else:
            _end_turn(state)



def start_combat(state: Combat, *, player_first: bool = False) -> Combat:
    with localcontext() as ctx:
        ctx.prec = PRECISION
        state = deepcopy(state)
        for fighter in state.fighters.values():
            recuo_used = fighter.path_state.get("vigia_recuo_instintivo_used")
            if not (
                isinstance(recuo_used, dict)
                and recuo_used.get("combat_id") == str(state.id)
            ):
                fighter.path_state.pop("vigia_recuo_instintivo_used", None)
                fighter.effects = [
                    effect
                    for effect in fighter.effects
                    if effect.id != "class_mechanic.vigia.recuo_instintivo.defense"
                ]
            prepared_per = fighter.path_state.get("errante_desvio_ofensivo_per")
            if (
                isinstance(prepared_per, dict)
                and str(prepared_per.get("combat_id", "")) != str(state.id)
            ):
                fighter.path_state.pop("errante_desvio_ofensivo_per", None)
        _refresh_result(state)
        if state.result:
            state.order = ()
            state.turn_index = 0
            return state
        state.order = initiative(state)
        if player_first and "player" in state.fighters:
            state.order = (
                "player",
                *tuple(key for key in state.order if key != "player"),
            )
        state.turn_index = 0
        for key, fighter in state.fighters.items():
            if passives.MURALHA in fighter.passives:
                _passive_barrier(state, key, passives.MURALHA)
            if components.ENCHANT_BREATH in fighter.passives:
                _passive_barrier(state, key, components.ENCHANT_BREATH)
        _group_barrier(state)
        _begin_turn(state)
        _advance_to_player(state)
        return state


CONSUMABLE_COOLDOWN_KEY = "consumable"


def consumable_available(state: Combat, actor_key: str | None = None) -> bool:
    actor_key = actor_key or active_player_key(state) or "player"
    if state.result or not state.order or state.order[state.turn_index] != actor_key:
        return False
    player = state.fighters.get(actor_key)
    if player is None or not _is_player_turn_actor(state, actor_key):
        return False
    if any(effect.stat == GAG_STAT and effect.remaining > 0 for effect in player.effects):
        return False
    return player.cooldowns.get(CONSUMABLE_COOLDOWN_KEY, 0) <= player.opportunity


def _finish_consumable(
    state: Combat,
    action: str,
    healed: Decimal | None = None,
    *,
    target: str = "player",
    effect_id: str = "",
    effect_removal_kind: str | None = None,
    barrier_value: Decimal = ZERO,
    barrier_absorbed: Decimal = ZERO,
    barrier_source: str = "",
    barrier_duration: int = 0,
    damage: int = 0,
    actor_key: str = "player",
) -> Combat:
    _record_consumable(
        state,
        action,
        healed,
        target=target,
        effect_id=effect_id,
        effect_removal_kind=effect_removal_kind,
        barrier_value=barrier_value,
        barrier_absorbed=barrier_absorbed,
        barrier_source=barrier_source,
        barrier_duration=barrier_duration,
        damage=damage,
        actor_key=actor_key,
    )
    """O consumível não gasta o turno: o jogador ainda age (decisão do autor, 2026-12-31)."""
    _refresh_result(state)
    state.version += 1
    return state


def _record_consumable(
    state: Combat,
    action: str,
    healed: Decimal | None = None,
    *,
    target: str = "player",
    effect_id: str = "",
    effect_removal_kind: str | None = None,
    barrier_value: Decimal = ZERO,
    barrier_absorbed: Decimal = ZERO,
    barrier_source: str = "",
    barrier_duration: int = 0,
    damage: int = 0,
    actor_key: str = "player",
) -> None:
    """Cooldown, event and use count of one flask, without moving the turn."""
    healed = D(0) if healed is None else healed
    player = state.fighters[actor_key]
    # CD2: unavailable on the next opportunity and available on the following one.
    player.cooldowns[CONSUMABLE_COOLDOWN_KEY] = player.opportunity + 2
    state.events.append(
        CombatEvent(
            len(state.events),
            state.round,
            actor_key,
            action,
            target,
            damage,
            healed=healed,
            effective_damage=damage,
            effect_id=effect_id,
            effect_removal_kind=effect_removal_kind,
            barrier_absorbed=barrier_absorbed,
            barrier_value=barrier_value,
            barrier_total_after=player.barrier,
            barrier_duration=barrier_duration,
            barrier_applied_source=barrier_source,
        )
    )
    state.consumable_uses += 1


def healing_received_multiplier(state: Combat, target_id: str = "player") -> Decimal:
    target = state.fighters[target_id]
    multiplier = D(1)
    for effect in target.effects:
        if (
            effect.stat != "healing_received"
            or effect.remaining <= 0
            or effect.stacks <= 0
        ):
            continue
        multiplier *= (
            max(D(0), D(1) - effect.magnitude)
            if effect.kind == "debuff"
            else D(1) + effect.magnitude
        )

    burn_stacks = min(
        _DOT_STACK_CAPS["burn"],
        sum(
            max(0, dot.stacks)
            for dot in state.dot_states.get(target.id, ())
            if dot.kind == "burn" and dot.remaining > 0
        ),
    )
    if burn_stacks:
        multiplier *= max(D(0), D(1) - D("0.05") * burn_stacks)
    if target.passives:
        multiplier *= D(1) + _passive(state, target, passives.VIGOR_DA_CARNE)
        multiplier *= D(1) + _passive(state, target, passives.SET_ESTANDARTE_2)
    return multiplier


POTION_HEAL_MAX_HP = HEAL_BY_GRADE[0]


def effective_heal_amount(
    state: Combat, target_id: str = "player", fraction: Decimal = POTION_HEAL_MAX_HP
) -> Decimal:
    target = state.fighters[target_id]
    multiplier = healing_received_multiplier(state, target_id)
    amount = _pvp_adjusted_healing(state, game_ceil(target.stats.hp * fraction * multiplier))
    return min(max(D(0), amount), max(D(0), target.stats.hp - target.hp))


def use_heal_consumable(
    state: Combat, *, actor_key: str | None = None, fraction: Decimal = POTION_HEAL_MAX_HP
) -> Combat:
    """Heal a fraction of HP Max without spending the turn (used by the simulators)."""
    actor_key = actor_key or active_player_key(state) or "player"
    if not consumable_available(state, actor_key):
        return state
    with localcontext() as ctx:
        ctx.prec = PRECISION
        updated = deepcopy(state)
        player = updated.fighters[actor_key]
        healed = effective_heal_amount(updated, actor_key, fraction)
        if healed <= 0:
            return state
        player.hp += healed
        return _finish_consumable(
            updated, "consumable:heal", healed, actor_key=actor_key
        )


def use_purification_consumable(
    state: Combat, *, dot_index: int | None = None, effect_index: int | None = None,
    actor_key: str | None = None,
) -> Combat:
    """Remove one oldest DoT stack or one removable non-stack debuff."""
    actor_key = actor_key or active_player_key(state) or "player"
    if not consumable_available(state, actor_key) or (dot_index is None) == (effect_index is None):
        return state
    with localcontext() as ctx:
        ctx.prec = PRECISION
        updated = deepcopy(state)
        player = updated.fighters[actor_key]
        if dot_index is not None:
            dots = updated.dot_states.get(actor_key, [])
            if not 0 <= dot_index < len(dots):
                return state
            selection_id = _dot_token(dots[dot_index], dot_index)
        else:
            if not 0 <= effect_index < len(player.effects):
                return state
            selection_id = _effect_token(player.effects[effect_index], effect_index)
        if _remove_selected_effect_component(
            updated, actor_key, selection_id, "purification"
        ) is None:
            return state
        return _finish_consumable(
            updated, "consumable:purify", actor_key=actor_key
        )


def _effect_token(effect: Effect, index: int) -> str:
    return effect.instance_id or f"e{index + 1:x}"


def _dot_token(dot: DotState, index: int) -> str:
    return dot.instance_id or f"d{index + 1:x}"


def _remove_selected_dot(
    state: Combat, target_id: str, selection_id: str, *, all_stacks: bool
) -> str | None:
    dots = state.dot_states.get(target_id, [])
    for index, dot in enumerate(dots):
        if _dot_token(dot, index) != selection_id:
            continue
        snapshots = list(dot.stack_snapshots or [dot.snapshot_attack] * dot.stacks)
        if not snapshots or dot.stacks <= 0 or dot.remaining <= 0:
            return None
        if all_stacks:
            dots.pop(index)
        else:
            snapshots.pop(0)
            if snapshots:
                dot.stack_snapshots = snapshots
                dot.snapshot_attack = snapshots[0]
                dot.stacks = len(snapshots)
            else:
                dots.pop(index)
        if not dots:
            state.dot_states.pop(target_id, None)
        return f"dot:{dot.kind}"
    return None


def _remove_selected_effect(
    target: Fighter, selection_id: str, *, one_stack: bool
) -> str | None:
    for index, effect in enumerate(target.effects):
        if _effect_token(effect, index) != selection_id:
            continue
        if one_stack and effect.stackable and effect.stacks > 1:
            if effect.stack_orders:
                effect.stack_orders.pop(0)
            effect.stacks -= 1
        else:
            target.effects.pop(index)
        return effect.id
    return None


def _remove_selected_effect_component(
    state: Combat,
    target_id: str,
    selection_id: str,
    component: str,
) -> tuple[str, str] | None:
    """Remove exactly one eligible unit, preserving the remaining stack state."""
    if component == "purification":
        dots = state.dot_states.get(target_id, [])
        for index, dot in enumerate(dots):
            if _dot_token(dot, index) != selection_id or not _dot_is_removable(dot):
                continue
            snapshots = list(dot.stack_snapshots or [dot.snapshot_attack] * dot.stacks)
            if not snapshots:
                return None
            snapshots.pop(0)
            if snapshots:
                dot.stack_snapshots = snapshots
                dot.snapshot_attack = snapshots[0]
                dot.stacks = len(snapshots)
            else:
                dots.pop(index)
                if not dots:
                    state.dot_states.pop(target_id, None)
            return f"dot:{dot.kind}", "stack"

    target = state.fighters.get(target_id)
    if target is None:
        return None
    for index, effect in enumerate(target.effects):
        if _effect_token(effect, index) != selection_id:
            continue
        eligible = (
            purifiable(effect)
            if component == "purification"
            else dissipatable(effect)
            if component == "dispel"
            else False
        )
        if not eligible:
            return None
        removal_kind = "stack" if effect.stackable else "effect"
        effect_id = _remove_selected_effect(target, selection_id, one_stack=True)
        return (effect_id, removal_kind) if effect_id else None
    return None


def _remaining_effect_stack_count(
    state: Combat, target_id: str, selection_id: str
) -> int:
    for index, dot in enumerate(state.dot_states.get(target_id, ())):
        if _dot_token(dot, index) == selection_id:
            return max(0, dot.stacks)
    target = state.fighters.get(target_id)
    if target is not None:
        for index, effect in enumerate(target.effects):
            if _effect_token(effect, index) == selection_id:
                return max(0, effect.stacks)
    return 0


CONSUMABLE_ACTION = "consumable:"


def consumables_used(state: Combat, actor_key: str) -> int:
    """Frascos que o combatente já usou nesta luta."""
    return sum(
        event.actor == actor_key and event.action.startswith(CONSUMABLE_ACTION)
        for event in state.events
    )


def pvp_consumable_blocked(state: Combat, actor_key: str) -> bool:
    """PvP: no máximo 3 frascos por luta, de qualquer tipo (decisão do autor, 2026-12-31)."""
    return state.pvp_mode and consumables_used(state, actor_key) >= PVP_CONSUMABLE_LIMIT


def combat_consumable_usable(
    state: Combat,
    item_id: str,
    *,
    target_id: str | None = None,
    effect_id: str | None = None,
    budget_limit: int | None = None,
    actor_key: str | None = None,
) -> bool:
    actor_key = actor_key or active_player_key(state) or "player"
    item = definition(item_id)
    actor = state.fighters.get(actor_key)
    if (
        item is None
        or item.use_context is not UseContext.COMBAT_PVE
        or not state.external_consumables_allowed
        or state.tutorial_stage != "normal"
        or not consumable_available(state, actor_key)
        or actor is None
        or not _is_player_turn_actor(state, actor_key)
        or actor.hp <= 0
        or (budget_limit is not None and state.consumable_uses >= budget_limit)
        or pvp_consumable_blocked(state, actor_key)
    ):
        return False
    if item.family == ConsumableFamily.HUNT_OIL:
        if state.pvp_mode:
            return False
    elif item.family in {ConsumableFamily.DUEL, ConsumableFamily.GAG} and not state.pvp_mode:
        return False
    if item.family == ConsumableFamily.HEALING:
        return (
            effective_heal_amount(state, actor_key, item.heal_fraction) > 0
            and effect_id is None
            and target_id in {None, actor_key}
        )
    if item.family == ConsumableFamily.GRAND and item.has(ConsumableFamily.LAST_BREATH):
        # O frasco inteiro segue a regra do Último Fôlego.
        if actor.hp >= actor.stats.hp * LAST_BREATH_BELOW:
            return False
    if item.family == ConsumableFamily.LAST_BREATH:
        return (
            actor.hp < actor.stats.hp * LAST_BREATH_BELOW
            and effective_heal_amount(state, actor_key, item.heal_fraction) > 0
            and effect_id is None
            and target_id in {None, actor_key}
        )
    if item.family in _THROWN_FAMILIES:
        target = state.fighters.get(target_id or "")
        return (
            effect_id is None
            and target is not None
            and target.hp > 0
            and not target.encounter_hidden
            and _fighter_side(state, target_id) != _fighter_side(state, actor_key)
        )
    if item.family in CLEANSE_FAMILIES or item.family == ConsumableFamily.DISPELLER:
        if item.family == ConsumableFamily.DISPELLER:
            if (
                target_id is None
                or _fighter_side(state, target_id) == _fighter_side(state, actor_key)
                or target_id == actor_key
            ):
                return False
            target = state.fighters.get(target_id)
            if target is None or target.hp <= 0:
                return False
        else:
            target_id = actor_key
            target = actor
        choices = {option_id for option_id, _ in consumable_effect_options(
            state, item_id, target_id=target_id
        )}
        return bool(choices) and effect_id in choices
    if item.family in _SELF_FAMILIES:
        return effect_id is None and target_id in {None, actor_key}
    return False


def use_combat_consumable(
    state: Combat,
    item_id: str,
    *,
    target_id: str | None = None,
    effect_id: str | None = None,
    budget_limit: int | None = None,
    actor_key: str | None = None,
) -> Combat:
    """Apply a valid Consumable as a versioned free action: the turn stays open."""
    actor_key = actor_key or active_player_key(state) or "player"
    if actor_key == active_player_key(state) and turn_expired(state):
        # Turno esgotado: recusa sem agir. Passar o turno aqui mudava a versão, e os
        # serviços liam isso como "consumível usado" e descontavam o item sem curar.
        # A oportunidade vencida é gasta uma única vez por act/expire_turn.
        return state
    if not combat_consumable_usable(
        state,
        item_id,
        target_id=target_id,
        effect_id=effect_id,
        budget_limit=budget_limit,
        actor_key=actor_key,
    ):
        return state
    updated = deepcopy(state)
    outcome = _apply_consumable(updated, item_id, actor_key, target_id, effect_id)
    if outcome is None:
        return state
    return _finish_consumable(updated, f"{CONSUMABLE_ACTION}{item_id}", **outcome)


def commit_round_consumable(
    state: Combat,
    actor_key: str,
    item_id: str,
    target_id: str | None,
    effect_id: str | None,
) -> bool:
    """Use a flask inside an open simultaneous round: changes ``state``, keeps the turn."""
    turn_index = state.turn_index
    state.turn_index = state.order.index(actor_key)
    try:
        effect_id = _live_consumable_effect(state, item_id, actor_key, target_id, effect_id)
        if not combat_consumable_usable(
            state, item_id, target_id=target_id, effect_id=effect_id, actor_key=actor_key
        ):
            return False
        outcome = _apply_consumable(state, item_id, actor_key, target_id, effect_id)
        if outcome is None:
            return False
        _record_consumable(state, f"{CONSUMABLE_ACTION}{item_id}", **outcome)
        return True
    finally:
        state.turn_index = turn_index


def use_flask_now(
    state: Combat,
    actor_key: str,
    item_id: str,
    target_id: str | None,
    effect_id: str | None = None,
    *,
    pending_turn: bool = False,
) -> Combat | None:
    """Lutas por rodada: o frasco vale na hora e o jogador ainda escolhe a ação.

    Não muda a versão (as telas dos outros continuam valendo), a não ser que o frasco
    encerre a luta. ``pending_turn``: o motor ainda não abriu a oportunidade dele.
    """
    if state.result or actor_key not in state.order:
        return None
    with localcontext() as ctx:
        ctx.prec = PRECISION
        updated = deepcopy(state)
        fighter = updated.fighters[actor_key]
        ahead = int(pending_turn and active_player_key(updated) != actor_key)
        fighter.opportunity += ahead
        used = commit_round_consumable(updated, actor_key, item_id, target_id, effect_id)
        fighter.opportunity -= ahead
        if not used:
            return None
        _refresh_result(updated)
        if updated.result:
            updated.version += 1
        return updated


def _live_consumable_effect(
    state: Combat, item_id: str, actor_key: str, target_id: str | None, effect_id: str | None
) -> str | None:
    """Turnos simultâneos: se o efeito escolhido já saiu, vale o primeiro que restou."""
    if effect_id is None:
        return None
    choices = [
        option
        for option, _ in consumable_effect_options(
            state, item_id, target_id=target_id or actor_key
        )
    ]
    return effect_id if effect_id in choices or not choices else choices[0]


def flask_damage_power(state: Combat, actor: Fighter) -> Decimal:
    """Mão do Alquimista: óleos e arremessáveis."""
    return (
        D(1) + _passive(state, actor, passives.MAO_DO_ALQUIMISTA)
        + _set_value(state, actor, "cisterna", 2)
    )


def flask_heal_power(state: Combat, actor: Fighter) -> Decimal:
    """Cálice: a cura dos frascos."""
    return D(1) + _passive(state, actor, passives.CALICE)


def _apply_consumable_dot(
    state: Combat, actor: Fighter, target: Fighter, kind: str, stacks: int, *, flask: bool = False
) -> bool:
    """Acúmulos de Óleo, arremessável ou passiva: o mesmo dano contínuo das Artes."""
    power = flask_damage_power(state, actor) if flask else D(1)
    return apply_dot_stacks(
        state,
        target,
        kind=kind,
        snapshots=[actor.stat("attack") * power] * stacks,
        source=actor.id,
        duration=_DOT_DURATIONS[kind],
        application_event=_next_application_event(state),
    )


def _thrown_damage(state: Combat, actor_key: str, target_key: str) -> int:
    """Dano do arremessável: passa pela DEF, por Defender e pelas proteções do alvo.

    Não rola crítico, esquiva nem bloqueio e não conta como golpe da Classe.
    """
    actor, target = state.fighters[actor_key], state.fighters[target_key]
    coefficient = BOMB_COEFFICIENT * state.blow_factor * flask_damage_power(state, actor)
    if state.pvp_mode:
        team = len(state.fighters) // 2
        coefficient *= pvp_damage(
            actor.character_class, actor.selected_path, actor.level,
            guild=state.round_open, team=team,
        )
        if actor.path_state.get(PVPVE_KEY):
            coefficient *= pvpve_damage(actor.selected_path, actor.level, team)
        coefficient *= pvp_comeback(actor.hp / actor.stats.hp, target.hp / target.stats.hp)
    defending = defend_reduction(
        creature=not target.character_class, pvp=state.pvp_mode, round_=state.round
    )
    damage = direct_damage(
        _fighter_stat(state, actor_key, "attack"),
        coefficient,
        _fighter_stat(state, target_key, "defense"),
        actor.level,
        mitigation=combine_active_mitigation(defending) if target.defending else ZERO,
        penetration=actor.stat("per"),
    )
    reduction = min(
        D(1),
        target.protection_layers * target.protection_reduction_per_layer
        + _damage_aura_reduction(state, target_key),
    )
    return int(game_ceil(D(damage) * (D(1) - reduction)))


def _drink_mixture(state: Combat, actor: Fighter, item: ConsumableDefinition) -> None:
    """Só uma mistura de atributo age por vez: a nova tira a antiga."""
    actor.effects = [e for e in actor.effects if not e.id.startswith(MIXTURE_PREFIX)]
    if item.stat_buffs:
        apply_effect_batch(
            state,
            actor,
            tuple(
                Effect(
                    f"{MIXTURE_PREFIX}{stat}", stat, value, MIXTURE_TURNS, actor.opportunity,
                    kind="buff",
                    stat_modifier_mode="percentage_points" if points else "multiplicative",
                )
                for stat, value, points in item.stat_buffs
            ),
        )
        return
    change = item.defense_change
    apply_effect_batch(
        state,
        actor,
        (
            Effect(
                f"{MIXTURE_PREFIX}attack", "attack", item.attack_bonus, MIXTURE_TURNS,
                actor.opportunity, kind="buff",
            ),
            Effect(
                f"{MIXTURE_PREFIX}defense", "defense", abs(change), MIXTURE_TURNS,
                actor.opportunity, kind="buff" if change > 0 else "debuff",
                # O preço da Fúria não é um efeito negativo do inimigo: Purificação não o tira.
                removable=change > 0, fixed_mechanic=change < 0,
            ),
        ),
    )


def _apply_consumable(
    state: Combat,
    item_id: str,
    actor_key: str,
    target_id: str | None,
    effect_id: str | None,
) -> dict | None:
    """Apply the flask's effect to ``state``; ``None`` when nothing could be done."""
    item = definition(item_id)
    assert item is not None
    if not item.parts:
        outcome = _apply_flask(state, item, actor_key, target_id, effect_id)
        if outcome is not None:
            _set_after_flask(state, actor_key, item.family)
        return outcome
    # Grande Mistura: as duas partes, uma depois da outra, contadas num evento só.
    merged: dict | None = None
    for part in item.parts:
        chosen = None
        if part.family == ConsumableFamily.PURITY:
            # Sem escolha: sai o primeiro efeito negativo removível, se houver.
            options = consumable_effect_options(state, part.id, target_id=actor_key)
            if not options:
                continue
            chosen = options[0][0]
        outcome = _apply_flask(state, part, actor_key, None, chosen)
        if outcome is None:
            continue
        if merged is None:
            merged = outcome
            continue
        merged["healed"] += outcome["healed"]
        for key in ("effect_id", "barrier_value", "barrier_source", "barrier_duration"):
            merged[key] = merged[key] or outcome[key]
    if merged is not None:
        _set_after_flask(state, actor_key, item.parts[0].family)
    return merged


def _apply_flask(
    state: Combat,
    item: ConsumableDefinition,
    actor_key: str,
    target_id: str | None,
    effect_id: str | None,
) -> dict | None:
    """O efeito de um frasco simples, ou de uma das partes da Grande Mistura."""
    player = state.fighters[actor_key]
    cup = flask_heal_power(state, player)
    resolved_target = target_id or actor_key
    healed = D(0)
    effect_name = ""
    effect_removal_kind = None
    barrier_value = D(0)
    barrier_source = ""
    barrier_duration = 0
    barrier_absorbed = D(0)
    damage = 0

    if item.family in {ConsumableFamily.HEALING, ConsumableFamily.LAST_BREATH}:
        healed = effective_heal_amount(state, actor_key, item.heal_fraction * cup)
        if healed <= 0:
            return None
        player.hp += healed
        _set_overheal(
            state, actor_key,
            game_ceil(
                player.stats.hp * item.heal_fraction * cup
                * healing_received_multiplier(state, actor_key)
            ) - healed,
        )
    elif item.family == ConsumableFamily.PURIFICATION:
        assert effect_id is not None
        removed = _remove_selected_effect_component(
            state, actor_key, effect_id, "purification"
        )
        if removed is None:
            return None
        effect_name, _removal_kind = removed
        healed = effective_heal_amount(state, actor_key, item.heal_fraction * cup)
        player.hp += healed
    elif item.family == ConsumableFamily.ANTIDOTE:
        assert effect_id is not None
        effect_name = _remove_selected_dot(state, actor_key, effect_id, all_stacks=True) or ""
        if not effect_name:
            return None
        healed = effective_heal_amount(state, actor_key, item.heal_fraction * cup)
        player.hp += healed
    elif item.family == ConsumableFamily.PURITY:
        assert effect_id is not None
        effect_name = _remove_selected_dot(state, actor_key, effect_id, all_stacks=True) or ""
        if effect_name:
            blocked = effect_name
        else:
            chosen = next(
                (
                    effect
                    for index, effect in enumerate(player.effects)
                    if _effect_token(effect, index) == effect_id and purifiable(effect)
                ),
                None,
            )
            if chosen is None:
                return None
            player.effects.remove(chosen)
            effect_name, blocked = chosen.id, f"stat:{chosen.stat}"
        player.path_state[IMMUNITY_KEY] = {
            "kind": blocked,
            "remaining": item.mixture_turns,
            "applied_opportunity": player.opportunity,
        }
    elif item.family in {
        ConsumableFamily.WAR,
        ConsumableFamily.FURY,
        ConsumableFamily.WIND,
        ConsumableFamily.GAZE,
        ConsumableFamily.WALL,
    }:
        _drink_mixture(state, player, item)
    elif item.family == ConsumableFamily.DEW:
        # O turno em que se bebe já cura; depois dele restam ``MIXTURE_TURNS - 1``.
        apply_effect(
            state,
            player,
            Effect(
                "consumable.orvalho", REGENERATION_STAT, item.regeneration_fraction,
                MIXTURE_TURNS - 1, player.opportunity, kind="buff",
            ),
        )
    elif item.family == ConsumableFamily.HUNT_OIL:
        player.path_state[HUNT_OIL_KEY] = OIL_HITS
    elif item.family == ConsumableFamily.DUEL:
        apply_effect(
            state,
            player,
            Effect(
                "consumable.tonico_duelo", DUEL_GUARD_STAT, DUEL_GUARD, MIXTURE_TURNS,
                player.opportunity, kind="buff",
            ),
        )
    elif item.family == ConsumableFamily.GAG:
        target = state.fighters[resolved_target]
        apply_effect(
            state,
            target,
            Effect("consumable.mordaca", GAG_STAT, D(1), GAG_TURNS, target.opportunity),
        )
    elif item.family == ConsumableFamily.OIL:
        player.path_state[OIL_KEY] = {"kind": item.dot_kind, "hits": OIL_HITS}
    elif item.family == ConsumableFamily.BOMB:
        assert item.dot_kind is not None
        target = state.fighters[resolved_target]
        dealt, absorbed = _deal_combat_damage(
            state,
            resolved_target,
            _thrown_damage(state, actor_key, resolved_target),
            source_key=actor_key,
        )
        damage = int(dealt)
        barrier_absorbed = absorbed
        if damage > 0:
            _resolve_phase_triggers(state)
        if target.hp > 0:
            _apply_consumable_dot(
                state, player, target, item.dot_kind, BOMB_STACKS, flask=True
            )
    elif item.family in {ConsumableFamily.GUARD_BREAK, ConsumableFamily.BLINDING_ASH}:
        target = state.fighters[resolved_target]
        breaks = item.family == ConsumableFamily.GUARD_BREAK
        effect_name = "consumable.quebra_guarda" if breaks else "consumable.cinza_cegante"
        apply_effect(
            state,
            target,
            Effect(
                effect_name,
                "defense" if breaks else "attack",
                (GUARD_BREAK_DEFENSE if breaks else BLINDING_ASH_ATTACK)
                * (BOSS_THROWN_FACTOR if target.boss else D(1)),
                MIXTURE_TURNS,
                target.opportunity,
            ),
        )
    elif item.family in {
        ConsumableFamily.PROTECTION,
        ConsumableFamily.BLOOD_STONE,
        ConsumableFamily.COLOSSUS,
    }:
        if item.family == ConsumableFamily.BLOOD_STONE:
            healed = effective_heal_amount(state, actor_key, item.heal_fraction * cup)
            player.hp += healed
        barrier_multiplier = D("1.10") if player.selected_path == "bastiao" else D(1)
        # This layer is applied by the active fighter, as recorded by applier_id.
        application_multiplier = (
            D("1.08")
            if player.character_class == "luminar" and _has_talent(player, "egide_densa")
            else D(1)
        )
        barrier_value = game_ceil(
            player.stats.hp
            * item.barrier_fraction
            * barrier_multiplier
            * application_multiplier
            * _barrier_received_multiplier(state, actor_key)
        )
        if barrier_value <= 0:
            return None
        turns = MIXTURE_TURNS if item.family == ConsumableFamily.COLOSSUS else 2
        barrier_value = _apply_barrier(
            player,
            applier_id=player.id,
            effect_definition_id="consumable.protecao",
            value=barrier_value,
            duration=turns,
            applied_opportunity=player.opportunity,
            round_number=state.round,
        )
        if barrier_value <= ZERO:
            return None
        barrier_source = f"{player.id}:consumable.protecao"
        barrier_duration = turns
    elif item.family == ConsumableFamily.DISPELLER:
        assert effect_id is not None
        removed = _remove_selected_effect_component(
            state, resolved_target, effect_id, "dispel"
        )
        if removed is None:
            return None
        effect_name, effect_removal_kind = removed
        for _ in range(item.dispel_count - 1):
            left = _effect_removal_options_for_target(state, "dispel", resolved_target)
            if not left:
                break
            _remove_selected_effect_component(
                state, resolved_target, left[0].effect_id, "dispel"
            )
    elif item.family == ConsumableFamily.WARDING:
        player.ward_charges = item.ward_charges
        player.ward_remaining = 2
        player.ward_applied_opportunity = player.opportunity
    else:
        return None
    _passive_bond(state, actor_key, healed)

    return {
        "healed": healed,
        "target": resolved_target,
        "effect_id": effect_name,
        "effect_removal_kind": effect_removal_kind,
        "barrier_value": barrier_value,
        "barrier_source": barrier_source,
        "barrier_duration": barrier_duration,
        "barrier_absorbed": barrier_absorbed,
        "damage": damage,
        "actor_key": actor_key,
    }


def _action_has_primary_component(action: Action) -> bool:
    return bool(
        action.coefficient > ZERO
        or action.attack_debuff
        or action.native_dot_stacks
        or action.heal_coefficient > ZERO
        or action.self_barrier_coefficient > ZERO
        or action.self_barrier_hp_fraction > ZERO
        or action.target_barrier_coefficient > ZERO
        or action.target_effects
        or action.self_effects
        or action.self_effect_stat
        or action.revive_fighter_keys
        or action.next_direct_crit_bonus > ZERO
        or action.prepares_chain
        or action.self_state_tags_after is not None
        or action.manifestation_kind
    )


def _prepare_action_effect_removal(
    state: Combat,
    action: Action,
    target_keys: tuple[str, ...],
    *,
    actor_key: str,
    effect_id: str | None,
    effect_selections: tuple[tuple[str, str], ...],
) -> tuple[bool, tuple[tuple[str, str], ...]]:
    spec = action.effect_removal
    if spec is None:
        return (effect_id is None and not effect_selections, ())

    if actor_key not in state.fighters:
        return False, ()
    actor_side = _fighter_side(state, actor_key)
    eligible_targets = tuple(
        key
        for key in target_keys
        if (
            _fighter_side(state, key) == actor_side
            if spec.kind == "purification"
            else _fighter_side(state, key) != actor_side
        )
    )
    options_by_target = {
        key: _effect_removal_options_for_target(state, spec.kind, key)
        for key in eligible_targets
    }
    candidates = tuple(
        (key, option.effect_id)
        for key in eligible_targets
        for option in options_by_target[key]
    )

    if effect_id is not None and effect_selections:
        return False, ()
    selected: list[tuple[str, str]] = []
    if effect_id is not None:
        matches = tuple(pair for pair in candidates if pair[1] == effect_id)
        if len(matches) != 1:
            return False, ()
        selected.extend(matches)
    elif effect_selections:
        selected.extend((str(key), str(selection)) for key, selection in effect_selections)
        if any(pair not in candidates for pair in selected):
            return False, ()
    elif candidates:
        if spec.selection_required:
            return False, ()
        else:
            remaining = spec.count
            for key in eligible_targets:
                for option in options_by_target[key]:
                    if remaining <= 0:
                        break
                    units = min(remaining, option.stacks if option.stackable else 1)
                    selected.extend((key, option.effect_id) for _ in range(units))
                    remaining -= units
                if spec.scope == "per_action" and remaining <= 0:
                    break
                if spec.scope == "per_target":
                    remaining = spec.count

    selection_counts: dict[tuple[str, str], int] = {}
    option_by_selection = {
        (key, option.effect_id): option
        for key, options in options_by_target.items()
        for option in options
    }
    for selection in selected:
        selection_counts[selection] = selection_counts.get(selection, 0) + 1
        option = option_by_selection.get(selection)
        if option is None:
            return False, ()
        capacity = option.stacks if option.stackable else 1
        if selection_counts[selection] > capacity:
            return False, ()

    if spec.scope == "per_action" and len(selected) > spec.count:
        return False, ()
    if spec.scope == "per_target":
        selected_counts: dict[str, int] = {}
        for key, _ in selected:
            selected_counts[key] = selected_counts.get(key, 0) + 1
        if any(count > spec.count for count in selected_counts.values()):
            return False, ()
        if spec.selection_required and selected:
            if any(
                options_by_target[key]
                and selected_counts.get(key, 0) == 0
                for key in eligible_targets
            ):
                return False, ()

    if not selected and not _action_has_primary_component(action):
        return False, ()
    return True, tuple(selected)


def _resolve_action_effect_removal(
    state: Combat,
    actor_key: str,
    action_id: str,
    action: Action,
    plan: tuple[tuple[str, str], ...],
    target_keys: tuple[str, ...],
    *,
    event_start: int,
) -> None:
    spec = action.effect_removal
    if spec is None:
        return
    selected_by_target: dict[str, list[str]] = {}
    for target_key, selection_id in plan:
        selected_by_target.setdefault(target_key, []).append(selection_id)
    actor = state.fighters[actor_key]
    allowed_targets = {
        key
        for key in target_keys
        if (
            _fighter_side(state, key) == _fighter_side(state, actor_key)
            if spec.kind == "purification"
            else _fighter_side(state, key) != _fighter_side(state, actor_key)
        )
    }
    if spec.scope == "per_action":
        component_targets = (
            set(selected_by_target)
            if selected_by_target
            else set(tuple(key for key in target_keys if key in allowed_targets)[:1])
        )
    else:
        component_targets = allowed_targets
    for target_key in target_keys:
        if target_key not in component_targets:
            continue
        matching = [
            index
            for index in range(event_start, len(state.events))
            if state.events[index].actor_entity_id == actor.id
            and state.events[index].action == action_id
            and state.events[index].target == state.fighters[target_key].id
        ]
        if not matching:
            continue
        event_index = matching[-1]
        target_events = [state.events[index] for index in matching]
        if spec.trigger == "successful_direct_hit" and not any(
            not event.dodged for event in target_events
        ):
            state.events[event_index] = replace(
                state.events[event_index],
                effect_removal_component=spec.kind,
                effect_removal_result="missed",
            )
            continue
        selections = selected_by_target.get(target_key, [])
        removed = []
        for selection_id in selections:
            result = _remove_selected_effect_component(
                state, target_key, selection_id, spec.kind
            )
            if result is not None:
                removed.append(
                    (
                        result[0],
                        result[1],
                        _remaining_effect_stack_count(state, target_key, selection_id),
                    )
                )
        if removed:
            effect_ids = tuple(result[0] for result in removed)
            removal_kinds = tuple(result[1] for result in removed)
            remaining_stacks = tuple(result[2] for result in removed)
            result_label = "removed"
        else:
            effect_ids = ()
            removal_kinds = ()
            remaining_stacks = ()
            result_label = "no_eligible_effect"
        state.events[event_index] = replace(
            state.events[event_index],
            effect_removal_component=spec.kind,
            effect_removal_result=result_label,
            removed_effect_ids=effect_ids,
            effect_removal_kinds=removal_kinds,
            remaining_effect_stacks=remaining_stacks,
            effect_removal_kind=removal_kinds[0] if removal_kinds else None,
        )


def turn_seconds_left(state: Combat, at: float | None = None) -> float | None:
    """Seconds left in the open player turn, or None when the turn has no timer."""
    if state.result or state.turn_deadline is None:
        return None
    return max(0.0, state.turn_deadline - (turn_clock.now() if at is None else at))


def turn_expired(state: Combat, at: float | None = None) -> bool:
    return (
        not state.result
        and state.turn_deadline is not None
        and (turn_clock.now() if at is None else at) > state.turn_deadline
    )


def expire_turn(state: Combat, actor_key: str | None = None) -> Combat:
    """Resolve an overdue turn as a spent opportunity. Idempotent: the version bump
    opens a fresh turn with a fresh deadline, so a second call finds nothing overdue."""
    actor_key = actor_key or active_player_key(state)
    if actor_key is None or not turn_expired(state):
        return state
    return pass_turn(state, actor_key)


def pass_turn(state: Combat, actor_key: str) -> Combat:
    """Spend the current opportunity without acting, as a PvP turn timeout does."""
    if state.result or active_player_key(state) != actor_key:
        return state
    with localcontext() as ctx:
        ctx.prec = PRECISION
        updated = deepcopy(state)
        _perform(updated, actor_key, "hold")
        if not updated.result:
            _end_turn(updated)
            _advance_to_player(updated)
        updated.version += 1
        return updated


def choice_state(state: Combat, fighter_key: str) -> Combat:
    """O combate como ``fighter_key`` o verá quando a vez dele abrir nesta rodada.

    Usado nos turnos simultâneos do PvP: recargas e ações liberadas contam a
    oportunidade que ainda vai começar.
    """
    view = deepcopy(state)
    if active_player_key(state) != fighter_key:
        fighter = view.fighters[fighter_key]
        fighter.opportunity += 1
        fighter.defending = False
        view.order = (fighter_key,)
        view.turn_index = 0
    view.turn_deadline = None
    return view


def _spend_choice(state: Combat, key: str, choice: tuple[str | None, ...] | None) -> Combat:
    if choice is not None and choice[0].startswith(CONSUMABLE_ACTION):
        item_id = choice[0].removeprefix(CONSUMABLE_ACTION)
        target, effect = choice[1], choice[2] if len(choice) > 2 else None
        updated = use_combat_consumable(
            state,
            item_id,
            target_id=target,
            effect_id=_live_consumable_effect(state, item_id, key, target, effect),
            actor_key=key,
        )
        return pass_turn(updated, key)
    if choice is not None:
        action, target = choice[:2]
        updated = act(state, action, target_id=target, actor_key=key)
        if updated is not state:
            return updated
        # O alvo caiu antes: o golpe vai para o próximo oponente de pé.
        side = _fighter_side(state, key)
        for other, fighter in sorted(state.fighters.items()):
            if fighter.hp > ZERO and _fighter_side(state, other) != side:
                updated = act(state, action, target_id=other, actor_key=key)
                if updated is not state:
                    return updated
    return pass_turn(state, key)


def resolve_simultaneous_round(
    state: Combat, choices: dict[str, tuple[str | None, ...]]
) -> Combat:
    """Resolve uma rodada inteira de uma vez, na ordem de iniciativa (Agilidade).

    Quem cai antes da própria vez não age; quem não escolheu perde a vez; Defender
    vale desde o começo da rodada (decisões do autor 2026-12-22).
    """
    if state.result or not state.order:
        return state
    updated = deepcopy(state)
    for key, fighter in updated.fighters.items():
        fighter.defending = choices.get(key, ("", None))[0] == "defend"
    number = updated.round
    while not updated.result and updated.round == number:
        key = active_player_key(updated)
        if key is None:
            break
        updated.turn_deadline = None
        updated = _spend_choice(updated, key, choices.get(key))
    updated.turn_deadline = None
    updated.version = state.version + 1
    return updated


FLEE_ACTION = "flee"
FLEE_MITIGATION_KEY = "flee_enemy_hit_mitigation"


def flee(state: Combat, actor_key: str | None = None) -> Combat:
    """Fugir (GDD §18.3, spec Penalidade de Morte v0.2.0 §6): o turno acaba sem ataque, os
    inimigos agem normalmente e o resultado é ``fled``.

    Nunca falha: desde 2026-12-28 o golpe de despedida deixa pelo menos 1 HP, então fugir
    quase morrendo salva o XP. Só vale em combate solo; Grupo e PvP têm regra própria.
    """
    actor_key = actor_key or active_player_key(state)
    if state.result or state.party_mode or actor_key is None:
        return state
    if active_player_key(state) != actor_key:
        return state
    if turn_expired(state):
        return pass_turn(state, actor_key)
    with localcontext() as ctx:
        ctx.prec = PRECISION
        updated = deepcopy(state)
        if _player_outpaces_enemies(updated, actor_key):
            # Mais ágil que todos os inimigos vivos: foge sem levar golpe.
            _finish_combat(updated, "fled")
            updated.version += 1
            return updated
        _perform(updated, actor_key, "hold")
        if not updated.result:
            _end_turn(updated)
        if not updated.result:
            # Inimigo mais ágil: o golpe dele ainda acerta, mas reduzido em 50%.
            fleer = updated.fighters[actor_key]
            fleer.path_state[FLEE_MITIGATION_KEY] = str(updated.id)
            try:
                _advance_to_player(updated)
            finally:
                fleer.path_state.pop(FLEE_MITIGATION_KEY, None)
        if updated.result != "victory":
            fleer = updated.fighters[actor_key]
            fleer.hp = max(fleer.hp, D(1))
            updated.result = None
            _finish_combat(updated, "fled")
        updated.version += 1
        return updated


def _player_outpaces_enemies(state: Combat, actor_key: str) -> bool:
    """Empate de Agilidade conta como não ser superado: o jogador foge sem golpe."""
    fleer_agility = state.fighters[actor_key].stat("agility")
    return all(
        fleer_agility >= fighter.stat("agility")
        for key, fighter in state.fighters.items()
        if _fighter_side(state, key) == "enemy" and fighter.hp > ZERO and fighter.takes_turn
    )


def withdraw_fighter(state: Combat, fighter_key: str) -> Combat:
    """Remove an AFK fighter as defeated; the team fights on (Batalha de Guildas).

    The fighter drops to zero HP without any damage, death or on-hit trigger. If it
    held the open opportunity, the turn moves on as after a spent opportunity.
    """
    fighter = state.fighters.get(fighter_key)
    if state.result or fighter is None or fighter.hp <= ZERO:
        return state
    with localcontext() as ctx:
        ctx.prec = PRECISION
        updated = deepcopy(state)
        held_turn = active_player_key(updated) == fighter_key
        updated.fighters[fighter_key].hp = ZERO
        _refresh_result(updated)
        if updated.result:
            updated.order = ()
            updated.turn_index = 0
        elif held_turn:
            _advance_turn_cursor(updated)
            _advance_to_player(updated)
        updated.version += 1
        return updated


def active_art_entries(state: Combat, actor_key: str | None) -> tuple[dict, ...]:
    """Artes nos espaços de quem age; em Grupo, cada um tem as suas."""
    snapshot = (
        state.player_configuration_snapshots.get(actor_key)
        if state.party_mode
        else state.configuration_snapshot
    )
    if not isinstance(snapshot, dict):
        return ()
    return tuple(e for e in snapshot.get("active_arts", ()) if isinstance(e, dict))


def slot_action_id(state: Combat, action: str, actor_key: str) -> str:
    """``a1``..``a3`` viram a Arte do espaço; em Grupo, a Arte de quem está agindo."""
    if len(action) != 2 or action[0] != "a" or action[1] not in "123":
        return action
    for entry in active_art_entries(state, actor_key):
        if entry.get("slot") == int(action[1]):
            return str(entry.get("art_id", action))
    return action


def act(
    state: Combat,
    action: str,
    *,
    target_id: str | None = None,
    actor_key: str | None = None,
    effect_id: str | None = None,
    effect_selections: tuple[tuple[str, str], ...] = (),
) -> Combat:
    """Resolve one player action; invalid action/target intentions are a no-op.

    An action that arrives after the turn deadline is not accepted: the overdue
    turn is resolved as a timeout instead and the late intention is discarded.
    """
    actor_key = actor_key or active_player_key(state)
    if actor_key is None:
        return state
    if actor_key == active_player_key(state) and turn_expired(state):
        return pass_turn(state, actor_key)
    action = slot_action_id(state, action, actor_key)
    if action not in allowed_actions(state, actor_key):
        return state
    actions = player_actions_for(state, actor_key)
    action_definition = actions.get(action)
    effect_removal_plan: tuple[tuple[str, str], ...] = ()
    target_keys: tuple[str, ...] = ()
    if action_definition is not None:
        target_keys = _resolve_action_targets(state, actor_key, action_definition, target_id)
        if not target_keys:
            return state
        valid_removal, effect_removal_plan = _prepare_action_effect_removal(
            state,
            action_definition,
            target_keys,
            actor_key=actor_key,
            effect_id=effect_id,
            effect_selections=effect_selections,
        )
        if not valid_removal:
            return state
    elif effect_id is not None or effect_selections:
        return state
    with localcontext() as ctx:
        ctx.prec = PRECISION
        updated = deepcopy(state)
        if updated.tutorial and updated.tutorial_stage != "normal":
            updated.pending_response = updated.tutorial.responses.get(action)
        event_start = len(updated.events)
        committed = _perform(updated, actor_key, action, target_id=target_id)
        if not committed:
            return state
        if action_definition is not None and action_definition.effect_removal is not None:
            _resolve_action_effect_removal(
                updated,
                actor_key,
                action,
                action_definition,
                effect_removal_plan,
                target_keys,
                event_start=event_start,
            )
        _record_devastador_charge(updated, actor_key, event_start, action)
        updated.used_attack |= action == "attack"
        updated.used_defend |= action == "defend"
        updated.used_art |= action == "art"
        if not updated.result:
            _end_turn(updated)
            _advance_to_player(updated)
        updated.version += 1
        return updated
