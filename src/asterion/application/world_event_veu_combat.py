"""Simulador de rodada de A Ruptura do Véu sobre o motor de combate existente.

Para cada ação válida cria uma instância do motor com o equipamento, as Artes e os efeitos
reais do personagem, contra os inimigos do Núcleo com o HP/atributos do início da rodada, e
mede o resultado (§13.1 passo 8: tudo parte do estado inicial):

- Atacar e Artes ofensivas: dano causado ao alvo inimigo (``Fighter.stat`` do motor já
  reflete os efeitos que o jogador carrega, inclusive os debuffs dos kits).
- Artes de suporte (alvo aliado): instância em grupo com o apoiador e o(s) aliado(s); mede cura,
  Barreira e efeitos de proteção aplicados pelo próprio motor.
- Defender: sem dano; a redução é aplicada na resposta inimiga (``domain.veu_combat``).

Decisões técnicas (a fonte não define): Arte ``all_allies`` atinge o apoiador e até 3 aliados
presentes (limite de 4 membros do motor), os de menor fração de vida primeiro; Arte aliada sem
alvo válido não faz nada.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from types import SimpleNamespace
from uuid import NAMESPACE_URL, UUID, uuid5

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from asterion.application.active_arts import load_active_art_configuration
from asterion.application.battle_recharge import HASTE
from asterion.application.equipment_configuration import load_equipment_configuration
from asterion.application.world_event_veu import RoundInputs
from asterion.domain import item_passives as passives
from asterion.domain import veu_combat as vc
from asterion.domain.balance import veu_level_aid
from asterion.domain.combat import (
    DOT_DEFAULT_TICK_COEFFICIENT,
    DOT_DURATIONS,
    DOT_TICK_COEFFICIENTS,
    MIXTURE_PREFIX,
    OIL_KEY,
    PASSIVE_STATE_KEY,
    REGENERATION_STAT,
    SET_ARTS,
    SET_DEFEND_READY,
    SET_KILL_READY,
    SET_LAST_KIND,
    SET_SURE_CRIT,
    DotState,
    Effect,
    act,
    allowed_actions,
    coated_oil,
    consumable_effect_options,
    flask_damage_power,
    flask_heal_power,
    player_actions_for,
    pure_against,
    use_combat_consumable,
)
from asterion.domain.combat_math import CombatStats, dot_damage
from asterion.domain.consumables import (
    BOMB_STACKS,
    CLEANSE_FAMILIES,
    OIL_HITS,
    ConsumableFamily,
)
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.road import (
    CREATURES,
    CreatureCombatantSpec,
    PlayerCombatantSpec,
    create_creature_party_combat,
)
from asterion.domain.road import (
    RULESET as COMBAT_RULESET,
)
from asterion.domain.special_components import ENCHANT_BREATH, RUNE_THIRST
from asterion.domain.veu_bestiary import EVENT_REFERENCE_LEVEL, Category, creature
from asterion.infrastructure.db.models import Character, VeuEventAction, VeuEventParticipant

_ACTOR = "player"
# Criatura-molde do motor: só o corpo da instância; atributos e HP vêm do estado do Evento.
_MOLD = CREATURES[0]
MAX_ALLIES = 3
# Resguardo: duração do Consumível ("duration:2T" em ``consumables.FAMILY_POLICIES``).
WARD_DURATION = 2


@dataclass(slots=True)
class _Ctx:
    participant: VeuEventParticipant
    character: Character
    equipment: object
    arts: object
    unit: vc.PlayerUnit | None = None


class EngineRoundSimulator:
    """``reference_level``: nível das instâncias-molde do inimigo (o Véu usa o do Evento)."""

    def __init__(self, reference_level: int = EVENT_REFERENCE_LEVEL):
        self.reference_level = reference_level

    async def prepare(
        self,
        session: AsyncSession,
        participants: Sequence[VeuEventParticipant],
        actions: Sequence[VeuEventAction],
        enemies: dict[str, vc.EnemyUnit],
        combat_key: str,
    ) -> RoundInputs:
        by_action: dict[UUID, list] = {}
        for action in actions:
            # O frasco não gasta o turno: entra antes da ação registrada na mesma rodada.
            rows = by_action.setdefault(action.character_id, [])
            if action.flask_id:
                rows.append(
                    SimpleNamespace(
                        id=action.id,
                        character_id=action.character_id,
                        action_type="consumable",
                        art_slot=None,
                        target_ref=action.flask_id,
                    )
                )
            rows.append(action)
        characters = {
            row.id: row
            for row in (
                await session.scalars(
                    select(Character).where(
                        Character.id.in_([p.character_id for p in participants])
                    )
                )
            ).all()
        }
        contexts: dict[UUID, _Ctx] = {}
        for participant in participants:
            character = characters.get(participant.character_id)
            if character is None:
                continue
            contexts[character.id] = _Ctx(
                participant,
                character,
                await load_equipment_configuration(session, character),
                await load_active_art_configuration(session, character),
            )
        # Estado de cada jogador no início da rodada: vida, Barreira e efeitos carregados.
        for ctx in contexts.values():
            combat = self._solo(ctx, enemies, f"{combat_key}|{ctx.character.id}|state")
            stats = combat.fighters[_ACTOR]
            hp = ctx.participant.hp if ctx.participant.hp is not None else stats.stats.hp
            ctx.unit = vc.PlayerUnit(
                ctx.character.id,
                Decimal(hp),
                Decimal(stats.stats.hp),
                Decimal(stats.stat("defense")),
            )
            ctx.unit.load_state(ctx.participant.combat_state or {})
            ctx.unit.passives = dict(ctx.equipment.passives)
            ctx.unit.passive_barrier(passives.MURALHA)
            ctx.unit.passive_barrier(ENCHANT_BREATH)
            self._apply_effects(combat.fighters[_ACTOR], ctx.unit)
            ctx.unit.defense = Decimal(combat.fighters[_ACTOR].stat("defense"))
            # Esquiva efetiva do motor (equipamento, Talentos e efeitos carregados). O lote só
            # a usa quando a esquiva global está ligada (Flagelos); o Véu não a rola.
            ctx.unit.evasion = Decimal(combat.fighters[_ACTOR].stat("evasion"))
            ctx.unit.agility = Decimal(combat.fighters[_ACTOR].stat("agility"))
            ctx.unit.block = Decimal(combat.fighters[_ACTOR].stat("block"))
            ctx.unit.level = combat.fighters[_ACTOR].level
            ctx.unit.aid = self._level_aid(ctx.unit.level)
        players = {cid: ctx.unit for cid, ctx in contexts.items() if ctx.unit is not None}
        # Estandarte 4 peças: protege todos da rodada; dois donos não somam.
        if banner := max(
            (unit.passive(passives.SET_ESTANDARTE_4) for unit in players.values()),
            default=Decimal(0),
        ):
            for unit in players.values():
                unit.passive_barrier(passives.SET_ESTANDARTE_4, banner)
        intents: list[vc.PlayerIntent] = []
        for ctx, action in (
            (each, row)
            for each in contexts.values()
            for row in by_action.get(each.character.id, ())
        ):
            if ctx.unit.hp <= 0:
                continue
            key = f"{combat_key}|{ctx.character.id}"
            if action.action_type == "defend":
                intents.append(vc.PlayerIntent(ctx.character.id, "defend", None, 0))
                continue
            if action.action_type == "consumable":
                # Consumível (Véu e Flagelos): o mesmo ``use_combat_consumable`` do Desbravar.
                thrown = self._thrown(ctx, action, enemies, key)
                if thrown is not None:
                    intents.append(
                        replace(
                            thrown,
                            support=(*thrown.support, *self._flask_sets(ctx, action)),
                        )
                    )
                    continue
                results = self._consumable(ctx, action.target_ref or "", enemies, key)
                if results:
                    results += self._flask_sets(ctx, action)
                    results += self._bond(ctx, contexts, results)
                    intents.append(
                        vc.PlayerIntent(
                            ctx.character.id,
                            "consumable",
                            None,
                            0,
                            tuple(results),
                            label=consumable_definition(action.target_ref or "").name,
                        )
                    )
                continue
            art_id = self._art_id(ctx, action)
            solo = self._solo(ctx, enemies, key)
            definition = player_actions_for(solo, _ACTOR).get(art_id)
            mode = definition.target_mode if definition is not None else "opponent"
            art_name = definition.name if definition is not None else ""
            if action.action_type == "art" and mode in {"ally", "all_allies", "self"}:
                results = self._support(ctx, action, art_id, mode, contexts, enemies, key)
                results += self._bond(ctx, contexts, results)
                intents.append(
                    vc.PlayerIntent(
                        ctx.character.id, "art", None, 0, tuple(results), label=art_name
                    )
                )
                continue
            target = self._target(action, enemies)
            if target is None:
                continue
            damage, updated = self._measure_with_result(solo, art_id, target)
            if updated is not None:
                oil = coated_oil(updated.fighters[_ACTOR])
                ctx.unit.oil_kind, ctx.unit.oil_hits = oil or ("", 0)
                ctx.unit.passive_flags |= self._strike_flags(updated)
            intent = self._attack_intent(
                ctx, action.action_type, target, damage, solo, updated
            )
            intent = replace(
                intent, support=(*intent.support, *self._after_strike(ctx, intent, updated))
            )
            if action.action_type == "art":
                intent = replace(intent, label=art_name)
                intent = self._echo(ctx, action, updated, intent)
            if intent.critical and ctx.unit.set_value("azharel", 4):
                self._haste(ctx, action, "one")
            intents.append(intent)
        return RoundInputs(intents, players)

    def _level_aid(self, level: int) -> Decimal:
        return veu_level_aid(level)

    def _attack_intent(self, ctx, action_type, target, damage, before, updated):
        """Gancho: o Véu usa o dano e o crítico; os Flagelos também leem o efeito aplicado."""
        critical = updated is not None and any(
            event.critical for event in updated.events if event not in before.events
        )
        damage = int(
            (damage + self._status_damage(target, before, updated))
            * self._level_aid(ctx.character.level)
        )
        return vc.PlayerIntent(
            ctx.character.id, action_type, target, damage, critical=critical,
            marks=self._marks(target, before, updated),
        )

    @staticmethod
    def _marks(target, before, updated) -> tuple[tuple[str, int, int], ...]:
        """O que a ação deixou no inimigo da Ruptura para os bônus de set das próximas rodadas."""
        if updated is None or target not in updated.fighters:
            return ()
        old = {effect.id for effect in before.fighters[target].effects}
        marks = []
        weak = [
            effect.remaining for effect in updated.fighters[target].effects
            if effect.id not in old and effect.kind == "debuff" and not effect.fixed_mechanic
        ]
        if weak:
            marks.append(("weak", 1, max(weak)))

        def poison(state):
            dots = state.dot_states.get(state.fighters[target].id, ())
            return [dot for dot in dots if dot.kind == "poison"]

        stacks = sum(d.stacks for d in poison(updated)) - sum(d.stacks for d in poison(before))
        if stacks > 0:
            marks.append(("poison", stacks, max(d.remaining for d in poison(updated))))
        return tuple(marks)

    @staticmethod
    def _strike_flags(updated) -> dict[str, bool]:
        """Primeiro Sangue, Contragolpe e Revide depois do golpe, para a próxima rodada."""
        flags = updated.fighters[_ACTOR].path_state.get(PASSIVE_STATE_KEY, {})
        worn = updated.fighters[_ACTOR].passives
        kept = {
            name: flags[name] for name in (SET_LAST_KIND, SET_ARTS) if name in flags
        } if any(passive_id.startswith("conjunto_") for passive_id in worn) else {}
        kept |= {
            name: bool(flags.get(name))
            for name, passive_id in (
                (SET_KILL_READY, "conjunto_cripta_4"),
                (SET_DEFEND_READY, "conjunto_sentinela_vigia_4"),
                (SET_SURE_CRIT, "conjunto_observatorio_4"),
            )
            if passive_id in worn
        }
        return kept | {
            passive_id: bool(flags.get(passive_id))
            for passive_id in (
                passives.PRIMEIRO_SANGUE,
                passives.CONTRAGOLPE,
                passives.REVIDE,
                passives.SET_VIGILIA_4,
            )
            if passive_id in updated.fighters[_ACTOR].passives
        }

    @staticmethod
    def _after_strike(ctx, intent, updated) -> tuple[vc.SupportResult, ...]:
        """Fome Hemária, Sede e Ímpeto, que saem do golpe já medido."""
        who, unit = ctx.character.id, ctx.unit
        results = []
        if updated is not None:
            # A instância do golpe é descartada: a cura do próprio golpe precisa sair daqui.
            healed = sum(int(event.healed) for event in updated.events if event.actor == _ACTOR)
            if healed > 0:
                results.append(vc.SupportResult(who, who, "heal", healed, credited=False))
            drained = sum(
                int(event.healed)
                for event in updated.mechanic_events
                if event.action == "passive:conjunto_bastilha_4"
            )
            if drained > 0:
                results.append(
                    vc.SupportResult(
                        who, who, "passive", drained, credited=False,
                        removed="conjunto_bastilha_4",
                    )
                )
        if thirst := unit.passive(passives.SEDE):
            heal = intent.damage * thirst * unit.heal_received()
            if (amount := int(heal.quantize(Decimal(1), ROUND_HALF_UP))) > 0:
                results.append(
                    vc.SupportResult(
                        who, who, "passive", amount, credited=False, removed=passives.SEDE
                    )
                )
        if runic := unit.passive(RUNE_THIRST):
            heal = intent.damage * runic * unit.heal_received()
            if (amount := int(heal.quantize(Decimal(1), ROUND_HALF_UP))) > 0:
                results.append(
                    vc.SupportResult(
                        who, who, "passive", amount, credited=False, removed=RUNE_THIRST
                    )
                )
        if updated is not None and intent.critical and (power := unit.passive(passives.IMPETO)):
            effect = vc.PlayerEffect(
                passives.IMPETO_EFFECT, "attack", power, passives.IMPETO_TURNS, "buff"
            )
            results.append(
                vc.SupportResult(
                    who, who, "passive", effects=(effect,), credited=False,
                    removed=passives.IMPETO,
                )
            )
        return tuple(results)

    @staticmethod
    def _echo(ctx, action, updated, intent):
        """Eco: a Arte não entra em recarga (``battle_recharge`` pula a ação anotada)."""
        if updated is None or not any(
            event.action == f"passive:{passives.ECO}" for event in updated.mechanic_events
        ):
            return intent
        ctx.unit.passive_flags[passives.ECO] = [
            *ctx.unit.passive_flags.get(passives.ECO, ())[-9:], str(action.id)
        ]
        who = ctx.character.id
        row = vc.SupportResult(who, who, "passive", credited=False, removed=passives.ECO)
        return replace(intent, support=(*intent.support, row))

    @staticmethod
    def _haste(ctx, action, scope: str) -> None:
        """Azharel 4 ("one") e Cisterna 4 ("all"): ``battle_recharge`` lê a anotação."""
        noted = list(ctx.unit.passive_flags.get(HASTE, {}).items())[-9:]
        ctx.unit.passive_flags[HASTE] = dict(noted) | {str(action.id): scope}

    def _flask_sets(self, ctx, action) -> list[vc.SupportResult]:
        """Enfermaria e Cisterna ao usar um frasco (``combat._set_after_flask``)."""
        item = consumable_definition(action.target_ref or "")
        unit, who = ctx.unit, ctx.character.id
        results = []
        healing = {ConsumableFamily.HEALING, ConsumableFamily.LAST_BREATH}
        if item.family in healing and unit.set_value("enfermaria", 2):
            removed = next(
                (f"dot:{dot.kind}" for dot in unit.dots if dot.remaining > 0),
                None,
            ) or next(
                (
                    effect.id for effect in unit.effects
                    if effect.kind == "debuff" and not effect.id.startswith(MIXTURE_PREFIX)
                ),
                None,
            )
            if removed:
                results.append(
                    vc.SupportResult(
                        who, who, "cleanse", credited=False, removed=removed, remove_all=True
                    )
                )
        if shell := unit.set_value("enfermaria", 4):
            amount = (unit.max_hp * shell).to_integral_value(ROUND_CEILING)
            amount *= 1 + unit.passive(passives.SET_ESTANDARTE_2)
            results.append(
                vc.SupportResult(
                    who, who, "barrier", int(amount), passives.BARRIER_TURNS, credited=False
                )
            )
        if unit.set_value("cisterna", 4):
            self._haste(ctx, action, "all")
        return results

    @staticmethod
    def _bond(ctx, contexts, results) -> list[vc.SupportResult]:
        """Vínculo: cura extra para o aliado de menor fração de vida."""
        value = ctx.unit.passive(passives.VINCULO)
        healed = sum(result.amount for result in results if result.kind == "heal")
        hurt = [
            (c.unit.hp / c.unit.max_hp, str(c.character.id), c)
            for c in contexts.values()
            if c is not ctx and c.unit is not None and 0 < c.unit.hp < c.unit.max_hp
        ]
        if not value or healed <= 0 or not hurt:
            return []
        ally = min(hurt, key=lambda row: row[:2])[2]
        amount = healed * value * ally.unit.heal_received()
        return [
            vc.SupportResult(
                ctx.character.id, ally.character.id, "passive",
                int(amount.quantize(Decimal(1), ROUND_HALF_UP)), credited=False,
                removed=passives.VINCULO,
            )
        ]

    @staticmethod
    def _load_passives(fighter, unit: vc.PlayerUnit) -> None:
        """A instância mede uma ação só: Barreiras de início, Véu e Vínculo ficam com o lote."""
        fighter.path_state[PASSIVE_STATE_KEY] = dict(unit.passive_flags)
        fighter.barrier_layers = [
            layer
            for layer in fighter.barrier_layers
            if layer.source_label
            not in {f"passive.{passives.MURALHA}", f"passive.{passives.SET_ESTANDARTE_4}"}
        ]
        fighter.passives = {
            passive_id: value
            for passive_id, value in fighter.passives.items()
            if passive_id
            not in {
                passives.MURALHA,
                passives.VINCULO,
                passives.SET_ESTANDARTE_4,
                passives.SET_VEU_4,
            }
        }

    @staticmethod
    def _status_damage(target, before, updated) -> int:
        """Óleo e arremessável na Ruptura: os acúmulos viram dano na hora.

        Os inimigos da Ruptura não carregam dano contínuo entre rodadas; vale a soma do que os
        acúmulos do frasco causariam até acabar.
        """
        if updated is None or target not in updated.fighters:
            return 0
        player = updated.fighters[_ACTOR]
        oil = coated_oil(before.fighters[_ACTOR])
        used = next(
            (
                item
                for event in updated.events[len(before.events) :]
                if (item := consumable_definition(event.action.removeprefix("consumable:")))
                is not None
            ),
            None,
        )
        power = flask_damage_power(updated, player)
        applied: list[tuple[str, int, Decimal]] = []
        if used is not None and used.family is ConsumableFamily.BOMB:
            applied.append((used.dot_kind, BOMB_STACKS, power))
        elif oil is not None and coated_oil(player) != oil:
            applied.append((oil[0], 1, power))
        # Sangria, Peçonha e Brasa: o acúmulo da passiva segue a mesma conta.
        applied.extend(
            (event.dot_kind, 1, Decimal(1))
            for event in updated.mechanic_events[len(before.mechanic_events) :]
            if event.dot_kind and event.action.startswith("passive:")
        )
        bonus = 1 + player.passives.get("conjunto_varkhenn_2", Decimal(0))
        longer = int(player.passives.get("conjunto_fosso_2", 0))
        total = sum(
            dot_damage(
                [player.stat("attack") * strength] * stacks,
                DOT_TICK_COEFFICIENTS.get(kind, DOT_DEFAULT_TICK_COEFFICIENT),
                updated.fighters[target].stat("defense"),
                player.level,
                penetration=player.stat("per"),
            )
            * (DOT_DURATIONS[kind] + (longer if kind == "poison" else 0))
            for kind, stacks, strength in applied
        )
        return int(total * bonus)

    def _thrown(self, ctx, action, enemies, key: str) -> vc.PlayerIntent | None:
        """Frasco jogado no inimigo (menos o Dissipador): conta como a ação do jogador."""
        item = consumable_definition(action.target_ref or "")
        if (
            item is None
            or not item.targets_enemy
            or item.family is ConsumableFamily.DISPELLER
            or (target := self._target(action, enemies)) is None
        ):
            return None
        combat = self._first_turn(self._solo(ctx, enemies, f"{key}|consumable"))
        before = combat.fighters[target].hp
        updated = use_combat_consumable(combat, item.id, target_id=target, actor_key=_ACTOR)
        if updated.version == combat.version:
            return None
        damage = max(0, int(before - updated.fighters[target].hp))
        intent = self._attack_intent(ctx, "consumable", target, damage, combat, updated)
        return replace(
            intent, label=item.name, support=self._weakening(ctx, combat, updated, target)
        )

    def _weakening(self, ctx, before, updated, target) -> tuple[vc.SupportResult, ...]:
        """Cinza Cegante e Quebra-Guarda nos inimigos da Ruptura (o Flagelo guarda os seus)."""
        known = {effect.id for effect in before.fighters[target].effects}
        effects = tuple(
            vc.PlayerEffect(effect.id, effect.stat, effect.magnitude, effect.remaining)
            for effect in updated.fighters[target].effects
            if effect.id not in known and effect.id.startswith("consumable.")
        )
        who = ctx.character.id
        return (
            (vc.SupportResult(who, who, "weaken", credited=False, effects=effects, enemy=target),)
            if effects
            else ()
        )

    @staticmethod
    def _first_turn(combat):
        """A simulação mede a ação do jogador: ele vai primeiro."""
        if combat.order and combat.order[combat.turn_index] != _ACTOR:
            combat.order = (_ACTOR, *(k for k in combat.order if k != _ACTOR))
            combat.turn_index = 0
        return combat

    # ------------------------------------------------------------------ alvos / ações

    @staticmethod
    def _art_id(ctx: _Ctx, action: VeuEventAction) -> str:
        if action.action_type != "art":
            return "attack"
        slot = action.art_slot or 0
        ids = list(ctx.arts.art_ids)
        wanted = ids[slot - 1] if 0 < slot <= len(ids) else "art"
        return wanted

    @staticmethod
    def _target(action: VeuEventAction, enemies: dict[str, vc.EnemyUnit]) -> str | None:
        alive = sorted(code for code, unit in enemies.items() if not unit.defeated)
        if not alive:
            return None
        if action.target_ref in alive:
            return action.target_ref
        # Um só alvo válido: não há escolha (§21). Com dois ou mais e sem alvo, o primeiro.
        return alive[0]

    # --------------------------------------------------------------- instâncias do motor

    def _enemy_specs(self, enemies: dict[str, vc.EnemyUnit]):
        level = self.reference_level
        return tuple(
            CreatureCombatantSpec(_MOLD, level, code, passive=True)
            for code, unit in sorted(enemies.items())
            if not unit.defeated
        ) or (CreatureCombatantSpec(_MOLD, level, "sentinel", passive=True),)

    @staticmethod
    def _sync_enemies(combat, enemies: dict[str, vc.EnemyUnit]) -> None:
        for code, unit in enemies.items():
            fighter = combat.fighters.get(code)
            if fighter is None:
                continue
            fighter.stats = CombatStats(
                unit.max_hp, unit.attack, unit.effective_defense, unit.agility
            )
            fighter.hp = unit.hp
            fighter.boss = EngineRoundSimulator._is_boss(code)
            fighter.elite = True  # Veu e Flagelo: a Runa do Caçador vale em todos

    @staticmethod
    def _is_boss(code: str) -> bool:
        return creature(code).category is Category.BOSS

    @staticmethod
    def _apply_effects(fighter, unit: vc.PlayerUnit) -> None:
        fighter.effects = [vc.engine_effect(effect) for effect in unit.effects]

    def _solo(self, ctx: _Ctx, enemies, key: str):
        combat = create_creature_party_combat(
            uuid5(NAMESPACE_URL, key),
            ctx.character.name,
            ctx.character.character_class,
            ctx.character.race,
            Decimal(ctx.character.max_hp),
            self._enemy_specs(enemies),
            player_level=ctx.character.level,
            equipment_configuration=ctx.equipment,
            ruleset_version=COMBAT_RULESET,
            active_art_ids=tuple(ctx.arts.art_ids),
        )
        self._sync_enemies(combat, enemies)
        fighter = combat.fighters[_ACTOR]
        if ctx.unit is not None:
            fighter.hp = ctx.unit.hp
            self._apply_effects(fighter, ctx.unit)
            self._load_passives(fighter, ctx.unit)
            # Korvann 4 precisa ver a Barreira; as demais ficam com o lote.
            if ctx.unit.barrier > 0 and ctx.unit.set_value("korvann", 4):
                fighter.barrier = ctx.unit.barrier
                fighter.barrier_remaining = ctx.unit.barrier_turns
            self._load_marks(combat, enemies, ctx.unit)
            if ctx.unit.oil_hits > 0:
                fighter.path_state[OIL_KEY] = {
                    "kind": ctx.unit.oil_kind,
                    "hits": ctx.unit.oil_hits,
                }
        return combat

    def _load_marks(self, combat, enemies, unit: vc.PlayerUnit) -> None:
        """Marcas guardadas no inimigo, só para quem veste o set que as lê."""
        for code, enemy in enemies.items():
            fighter = combat.fighters.get(code)
            if fighter is None:
                continue
            weak = any(
                (enemy.weak_turns, enemy.block_weak_turns, enemy.ash_turns, enemy.crack_turns)
            )
            if weak and unit.set_value("nharvek", 2):
                fighter.effects.append(
                    Effect(f"{code}:weak", "attack", Decimal(0), 2, 0, kind="debuff")
                )
            if enemy.poison_stacks >= 2 and unit.set_value("fosso", 4):
                combat.dot_states[fighter.id] = [
                    DotState(
                        "poison", enemy.poison_stacks, 2, Decimal(0), "mark",
                        stack_snapshots=[Decimal(0)] * enemy.poison_stacks,
                    )
                ]

    @staticmethod
    def _measure(combat, action_id: str, target: str) -> int:
        return EngineRoundSimulator._measure_with_result(combat, action_id, target)[0]

    @staticmethod
    def _measure_with_result(combat, action_id: str, target: str):
        """Dano no alvo e o estado do motor depois da ação (``None`` se nada aconteceu)."""
        allowed = allowed_actions(combat, _ACTOR)
        if action_id not in allowed:
            action_id = "art" if action_id != "attack" and "art" in allowed else action_id
        before = combat.fighters[target].hp
        updated = act(combat, action_id, target_id=target, actor_key=_ACTOR)
        if updated.version == combat.version:
            return 0, None
        return max(0, int(before - updated.fighters[target].hp)), updated

    # ---------------------------------------------------------------------- consumível

    def _consumable(self, ctx, item_id: str, enemies, key: str) -> list[vc.SupportResult]:
        """Efeito do Consumível, medido pelo motor sobre o estado inicial.

        Roda ``use_combat_consumable`` (o mesmo do Desbravar) numa instância solo e devolve o que
        mudou: Cura e Proteção (a força vem do Grau), Purificação (1 efeito/pilha), Antídoto (todas
        as pilhas de 1 DoT), Dissipador (buff de ATQ do inimigo) e Resguardo (cargas do
        Grau, 2 turnos). Misturas e óleos saem do mesmo motor.
        Quando há mais de um alvo possível, vale o primeiro da ordem do motor. Não conta nas
        métricas de participação.
        """
        item = consumable_definition(item_id)
        if item is None:
            return []
        combat = self._first_turn(self._solo(ctx, enemies, f"{key}|consumable"))
        target_id: str | None = None
        effect_id: str | None = None
        if item.family in CLEANSE_FAMILIES:
            self._load_player_dots(combat, ctx)
            options = consumable_effect_options(combat, item_id)
            if not options:
                return []
            effect_id = options[0][0]
        elif item.has(ConsumableFamily.PURITY):
            self._load_player_dots(combat, ctx)
        elif item.family is ConsumableFamily.DISPELLER:
            target_id = self._load_enemy_buff(combat, enemies)
            if target_id is None:
                return []
            options = consumable_effect_options(combat, item_id, target_id=target_id)
            if not options:
                return []
            effect_id = options[0][0]
        updated = use_combat_consumable(
            combat, item_id, target_id=target_id, effect_id=effect_id, actor_key=_ACTOR
        )
        if updated.version == combat.version:
            return []
        event = next(
            (e for e in reversed(updated.events) if e.action == f"consumable:{item_id}"), None
        )
        if event is None:
            return []
        who = ctx.character.id
        results: list[vc.SupportResult] = []
        if item.has(*CLEANSE_FAMILIES) and event.effect_id:
            results.append(
                vc.SupportResult(
                    who,
                    who,
                    "cleanse",
                    credited=False,
                    removed=event.effect_id,
                    remove_all=item.family is not ConsumableFamily.PURIFICATION,
                )
            )
            blocked = pure_against(updated.fighters[_ACTOR])
            if blocked is not None:
                turns = next(
                    part.mixture_turns
                    for part in item.effects
                    if part.family is ConsumableFamily.PURITY
                )
                results.append(
                    vc.SupportResult(
                        who, who, "immunity", 0, turns, credited=False, removed=blocked[0],
                    )
                )
        elif item.family is ConsumableFamily.DISPELLER and target_id is not None:
            results.append(
                vc.SupportResult(who, who, "dispel", credited=False, enemy=target_id)
            )
        elif item.family is ConsumableFamily.WARDING:
            if updated.fighters[_ACTOR].ward_charges > 0:
                results.append(
                    vc.SupportResult(
                        who,
                        who,
                        "ward",
                        updated.fighters[_ACTOR].ward_charges,
                        WARD_DURATION,
                        credited=False,
                    )
                )
        elif item.family is ConsumableFamily.OIL:
            results.append(
                vc.SupportResult(
                    who, who, "oil", OIL_HITS, credited=False, removed=f"dot:{item.dot_kind}"
                )
            )
        healed = int(event.healed)
        cup = flask_heal_power(updated, updated.fighters[_ACTOR])
        for part in item.effects:
            if part.family not in {
                ConsumableFamily.WAR, ConsumableFamily.FURY, ConsumableFamily.DEW,
                ConsumableFamily.WIND, ConsumableFamily.GAZE, ConsumableFamily.WALL,
            }:
                continue
            carried = tuple(
                vc.PlayerEffect(
                    effect.id,
                    effect.stat,
                    effect.magnitude * (cup if effect.stat == REGENERATION_STAT else 1),
                    effect.remaining,
                    effect.kind,
                )
                for effect in updated.fighters[_ACTOR].effects
                if effect.id.startswith("consumable.")
                and (part.family is ConsumableFamily.DEW) == (effect.stat == REGENERATION_STAT)
            )
            results.append(
                vc.SupportResult(who, who, "protection", credited=False, effects=carried)
            )
            if part.family is ConsumableFamily.DEW:
                # O primeiro gole cura já nesta rodada; o teto fica com ``resolve_batch``.
                healed += int(
                    ctx.unit.max_hp
                    * part.regeneration_fraction
                    * cup
                    * ctx.unit.heal_received()
                )
        if healed > 0:
            results.append(vc.SupportResult(who, who, "heal", healed, credited=False))
        if event.barrier_value > 0:
            results.append(
                vc.SupportResult(
                    who,
                    who,
                    "barrier",
                    int(event.barrier_value),
                    int(event.barrier_duration),
                    credited=False,
                )
            )
        return results

    @staticmethod
    def _load_player_dots(combat, ctx) -> None:
        """DoTs que o jogador carrega entram na instância, para o motor escolher o que tirar."""
        dots = [
            DotState(
                dot.kind,
                len(dot.snapshots),
                dot.remaining,
                dot.snapshots[0],
                dot.source,
                stack_snapshots=list(dot.snapshots),
            )
            for dot in (ctx.unit.dots if ctx.unit is not None else ())
            if dot.snapshots and dot.remaining > 0
        ]
        if dots:
            combat.dot_states[_ACTOR] = dots

    @staticmethod
    def _load_enemy_buff(combat, enemies) -> str | None:
        """O buff de ATQ do inimigo (``buff_attack``) como efeito positivo do motor.

        Devolve o código do primeiro inimigo (ordem estável) que o tem ativo, ou ``None``.
        """
        for code, unit in sorted(enemies.items()):
            fighter = combat.fighters.get(code)
            if fighter is None or unit.defeated or unit.buff_turns <= 0 or not unit.buff_attack:
                continue
            fighter.effects.append(
                Effect(
                    id=f"{code}:buff_attack",
                    stat="attack",
                    magnitude=unit.buff_attack,
                    remaining=unit.buff_turns,
                    applied_opportunity=0,
                    kind="buff",
                )
            )
            return code
        return None

    # ------------------------------------------------------------------------- suporte

    def _support(self, ctx, action, art_id, mode, contexts, enemies, key):
        allies: list[_Ctx] = []
        if mode == "ally":
            ref = (action.target_ref or "")
            target = next(
                (c for c in contexts.values() if f"c:{c.character.id.hex}" == ref), None
            )
            if target is not None and target.character.id != ctx.character.id:
                allies = [target]
            elif target is None:
                return []
        elif mode == "all_allies":
            others = sorted(
                (c for c in contexts.values() if c.character.id != ctx.character.id
                 and c.unit is not None and c.unit.hp > 0),
                key=lambda c: (c.unit.hp / c.unit.max_hp, str(c.character.id)),
            )
            allies = others[:MAX_ALLIES]
        members = [ctx, *allies]
        if len(members) == 1:
            combat = self._solo(ctx, enemies, key)
            keys = {_ACTOR: ctx}
            target_key = _ACTOR
            actor_key = _ACTOR
        else:
            specs = tuple(
                PlayerCombatantSpec(
                    fighter_key=f"p{index}",
                    character_id=str(member.character.id),
                    name=member.character.name,
                    character_class=member.character.character_class,
                    race=member.character.race,
                    level=member.character.level,
                    hp=Decimal(member.unit.hp),
                    equipment_configuration=member.equipment,
                    active_art_ids=tuple(member.arts.art_ids),
                    active_art_snapshots=tuple(slot.to_data() for slot in member.arts.slots),
                )
                for index, member in enumerate(members, start=1)
            )
            combat = create_creature_party_combat(
                uuid5(NAMESPACE_URL, key + "|support"),
                ctx.character.name,
                ctx.character.character_class,
                ctx.character.race,
                Decimal(ctx.unit.hp),
                self._enemy_specs(enemies),
                player_level=ctx.character.level,
                equipment_configuration=ctx.equipment,
                ruleset_version=COMBAT_RULESET,
                party=specs,
            )
            self._sync_enemies(combat, enemies)
            keys = {f"p{index}": member for index, member in enumerate(members, start=1)}
            for fighter_key, member in keys.items():
                combat.fighters[fighter_key].hp = member.unit.hp
                self._apply_effects(combat.fighters[fighter_key], member.unit)
                self._load_passives(combat.fighters[fighter_key], member.unit)
            actor_key = "p1"
            target_key = "p2" if mode == "ally" else None
            # Com atributos inteiros a iniciativa empata e o aliado podia abrir o turno,
            # recusando a Arte de suporte. A simulação mede a ação do ator: ele vai primeiro.
            if combat.order and combat.order[combat.turn_index] != actor_key:
                combat.order = (actor_key, *(k for k in combat.order if k != actor_key))
                combat.turn_index = 0
        before = {
            k: (
                Decimal(combat.fighters[k].hp),
                Decimal(combat.fighters[k].barrier),
                {e.id for e in combat.fighters[k].effects},
            )
            for k in keys
        }
        if art_id not in allowed_actions(combat, actor_key):
            return []
        updated = act(combat, art_id, target_id=target_key, actor_key=actor_key)
        if updated.version == combat.version:
            return []
        results: list[vc.SupportResult] = []
        for fighter_key, member in keys.items():
            fighter = updated.fighters[fighter_key]
            hp0, barrier0, effects0 = before[fighter_key]
            heal = int(Decimal(fighter.hp) - hp0)
            if heal > 0 and (fighter_key != actor_key or mode == "self"):
                results.append(
                    vc.SupportResult(ctx.character.id, member.character.id, "heal", heal)
                )
            gained = Decimal(fighter.barrier) - barrier0
            if gained > 0:
                results.append(
                    vc.SupportResult(
                        ctx.character.id,
                        member.character.id,
                        "barrier",
                        int(gained),
                        int(fighter.barrier_remaining),
                    )
                )
            buffs = tuple(
                vc.PlayerEffect(
                    f"support:{ctx.character.id.hex}:{effect.id}",
                    effect.stat,
                    Decimal(effect.magnitude),
                    int(effect.remaining),
                    "buff",
                    str(ctx.character.id),
                )
                for effect in fighter.effects
                if effect.id not in effects0 and effect.kind == "buff"
            )
            if buffs:
                results.append(
                    vc.SupportResult(
                        ctx.character.id, member.character.id, "protection", 0, 0, buffs
                    )
                )
        return results
