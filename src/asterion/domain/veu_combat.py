"""Resolução de rodada de A Ruptura do Véu (domínio puro, sem banco nem motor).

Modelo (v1.3.0 §13, §17): a IA do inimigo decide antes da janela; todas as ações válidas são
calculadas a partir do estado inicial da rodada e aplicadas em lote. O dano dos jogadores
(Atacar e Artes) vem do motor de combate existente, medido por ação pela camada de aplicação;
aqui só entram a soma em lote, a Barreira/Defender, a resposta inimiga e as mortes.

Decisões técnicas (a fonte não define; comportamento existente mais próximo):

- Desempate da IA: ação válida escolhida por ``seed`` entre as que não estão em recarga.
- Defender reduz o dano recebido em 60% (``combat.py``, ``defender_reduction``).
- Dano inimigo usa ``combat_math.direct_damage`` com o ATQ e o nível de referência do Evento.
- Debuffs dos kits sobre jogadores não persistem entre rodadas nesta primeira versão
  (só a parte de dano é aplicada); buffs próprios e Barreiras do inimigo duram os turnos do kit.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from typing import Any
from uuid import NAMESPACE_URL, UUID, uuid5

from asterion.domain import item_passives as passives
from asterion.domain.balance import DEFEND_REDUCTION, agility_damage
from asterion.domain.combat import (
    BLOCK_CAP,
    DOT_DEFAULT_TICK_COEFFICIENT,
    DOT_DURATIONS,
    DOT_STACK_CAPS,
    DOT_TICK_COEFFICIENTS,
    MIXTURE_PREFIX,
    PERCENT_POINT_STATS,
    REGENERATION_STAT,
    SET_DEFEND_READY,
    SET_HURT,
    SET_KILL_READY,
    SET_SURE_CRIT,
    Effect,
    resguardo_eligible,
)
from asterion.domain.combat_math import (
    CombatRng,
    chance_from_percentage_points,
    combine_active_mitigation,
    direct_damage,
    dot_damage,
)
from asterion.domain.content_sets import CAMARA_TAKEN
from asterion.domain.special_components import ENCHANT_ANTIDOTE
from asterion.domain.veu_bestiary import (
    BARRIER_DURATION_TURNS,
    EVENT_REFERENCE_LEVEL,
    ActionKind,
    VeuAction,
    creature,
)

D = Decimal
DEFEND_MITIGATION = DEFEND_REDUCTION
BLOCK_MITIGATION = D("0.35")  # o mesmo do Desbravar
# Lutas por rodada: só quem veste um destes sets bloqueia ou (na Ruptura) esquiva.
BLOCK_SETS = (("nharvek", 4), ("pedreira", 2), ("pedreira", 4))
DODGE_SETS = (("observatorio", 2), ("observatorio", 4))


@dataclass(slots=True)
class EnemyUnit:
    code: str
    hp: Decimal
    max_hp: Decimal
    attack: Decimal
    defense: Decimal
    barrier: Decimal = D(0)
    barrier_turns: int = 0
    cooldowns: dict[str, int] = field(default_factory=dict)
    uses: dict[str, int] = field(default_factory=dict)
    last_action: str | None = None
    buff_attack: Decimal = D(0)  # fração, ex.: 0.10
    buff_turns: int = 0
    agility: Decimal = D(0)
    # Buff/debuff próprio de DEF (Flagelos: "Escora Inversa"). Zero no Véu.
    defense_mod: Decimal = D(0)
    defense_mod_turns: int = 0
    # Cinza Cegante e Quebra-Guarda (frascos), à parte dos buffs do kit: frações perdidas.
    ash_attack: Decimal = D(0)
    ash_turns: int = 0
    crack_defense: Decimal = D(0)
    crack_turns: int = 0
    # Marcas para os bônus de set: alvo com atributo reduzido e acúmulos de Veneno.
    weak_turns: int = 0
    poison_stacks: int = 0
    poison_turns: int = 0
    # Nharvek 4: ataque perdido por ter sido bloqueado.
    block_weak: Decimal = D(0)
    block_weak_turns: int = 0

    @property
    def defeated(self) -> bool:
        return self.hp <= 0

    @property
    def effective_defense(self) -> Decimal:
        defense = self.defense
        if self.defense_mod_turns > 0 and self.defense_mod:
            defense *= D(1) + self.defense_mod
        if self.crack_turns > 0:
            defense *= D(1) - self.crack_defense
        return defense

    @property
    def effective_attack(self) -> Decimal:
        attack = self.attack * (D(1) + (self.buff_attack if self.buff_turns > 0 else D(0)))
        if self.ash_turns > 0:
            attack *= D(1) - self.ash_attack
        if self.block_weak_turns > 0:
            attack *= D(1) - self.block_weak
        return attack

    def to_data(self) -> dict:
        return {
            "hp": str(self.hp),
            "max_hp": str(self.max_hp),
            "attack": str(self.attack),
            "defense": str(self.defense),
            "barrier": str(self.barrier),
            "barrier_turns": self.barrier_turns,
            "cooldowns": dict(self.cooldowns),
            "uses": dict(self.uses),
            "last_action": self.last_action,
            "buff_attack": str(self.buff_attack),
            "buff_turns": self.buff_turns,
            "agility": str(self.agility),
            "defense_mod": str(self.defense_mod),
            "defense_mod_turns": self.defense_mod_turns,
            "ash_attack": str(self.ash_attack),
            "ash_turns": self.ash_turns,
            "crack_defense": str(self.crack_defense),
            "crack_turns": self.crack_turns,
            "weak_turns": self.weak_turns,
            "poison_stacks": self.poison_stacks,
            "poison_turns": self.poison_turns,
            "block_weak": str(self.block_weak),
            "block_weak_turns": self.block_weak_turns,
        }

    @classmethod
    def from_data(cls, code: str, data: dict) -> EnemyUnit:
        return cls(
            code=code,
            hp=D(data["hp"]),
            max_hp=D(data["max_hp"]),
            attack=D(data["attack"]),
            defense=D(data["defense"]),
            barrier=D(data.get("barrier", "0")),
            barrier_turns=int(data.get("barrier_turns", 0)),
            cooldowns={k: int(v) for k, v in data.get("cooldowns", {}).items()},
            uses={k: int(v) for k, v in data.get("uses", {}).items()},
            last_action=data.get("last_action"),
            buff_attack=D(data.get("buff_attack", "0")),
            buff_turns=int(data.get("buff_turns", 0)),
            agility=D(data.get("agility", "0")),
            defense_mod=D(data.get("defense_mod", "0")),
            defense_mod_turns=int(data.get("defense_mod_turns", 0)),
            ash_attack=D(data.get("ash_attack", "0")),
            ash_turns=int(data.get("ash_turns", 0)),
            crack_defense=D(data.get("crack_defense", "0")),
            crack_turns=int(data.get("crack_turns", 0)),
            weak_turns=int(data.get("weak_turns", 0)),
            poison_stacks=int(data.get("poison_stacks", 0)),
            poison_turns=int(data.get("poison_turns", 0)),
            block_weak=D(data.get("block_weak", "0")),
            block_weak_turns=int(data.get("block_weak_turns", 0)),
        )


STAT_MAP = {"ATQ": "attack", "DEF": "defense", "AGI": "agility", "PER": "per"}

# Prioridade explícita do conteúdo (§10, Núcleo D): com 3 ou mais participantes ativos o
# Tecelão de Ossos usa Trama Óssea em prioridade quando disponível.
CONTENT_PRIORITY = {"VEU-09": ("trama_ossea", 3)}


@dataclass(slots=True)
class PlayerEffect:
    """Efeito sobre um jogador, no contrato do ``combat.Effect`` do motor.

    ``Fighter.stat`` do motor aplica ``kind``/``magnitude``/``stat``; aqui só se guarda e
    envelhece por rodada. Não existe um segundo sistema de status.
    """

    id: str
    stat: str  # attack | defense | agility | per | regeneration (Orvalho)
    magnitude: Decimal  # fração positiva; kind diz o sentido
    remaining: int
    kind: str = "debuff"  # debuff | buff
    source: str = ""  # personagem que apoiou (buff) ou criatura (debuff)

    def to_data(self) -> dict:
        return {
            "id": self.id,
            "stat": self.stat,
            "magnitude": str(self.magnitude),
            "remaining": self.remaining,
            "kind": self.kind,
            "source": self.source,
        }

    @classmethod
    def from_data(cls, data: dict) -> PlayerEffect:
        return cls(
            data["id"],
            data["stat"],
            D(data["magnitude"]),
            int(data["remaining"]),
            data.get("kind", "debuff"),
            data.get("source", ""),
        )


@dataclass(slots=True)
class PlayerDot:
    """DoT do motor (``combat.DotState``) carregado por um jogador entre rodadas.

    Duração, teto de pilhas e coeficiente de tick vêm do motor (``combat.DOT_*``); o tick usa
    ``combat_math.dot_damage``. Só os kits dos Flagelos aplicam DoT; o Véu não.
    """

    kind: str
    snapshots: list[Decimal]
    remaining: int
    source: str = ""

    def to_data(self) -> dict:
        return {
            "kind": self.kind,
            "snapshots": [str(value) for value in self.snapshots],
            "remaining": self.remaining,
            "source": self.source,
        }

    @classmethod
    def from_data(cls, data: dict) -> PlayerDot:
        return cls(
            data["kind"],
            [D(value) for value in data.get("snapshots", ())],
            int(data["remaining"]),
            data.get("source", ""),
        )


@dataclass(slots=True)
class PlayerUnit:
    character_id: UUID
    hp: Decimal
    max_hp: Decimal
    defense: Decimal
    barrier: Decimal = D(0)
    barrier_turns: int = 0
    barrier_source: UUID | None = None
    effects: list[PlayerEffect] = field(default_factory=list)
    dots: list[PlayerDot] = field(default_factory=list)
    # Esquiva do motor (``Fighter.stat("evasion")``, p.p.) e a sequência de esquivas seguidas
    # (trava anti-sequência do motor). Só usadas quando ``resolve_batch`` recebe
    # ``evasion_seed`` (Flagelos); o Véu não as usa.
    evasion: Decimal = D(0)
    # AGI efetiva e nível (``balance.agility_damage``); AGI 0 deixa o golpe como está.
    agility: Decimal = D(0)
    level: int = 0
    # Amparo da Ruptura para nível baixo: divide o dano recebido (``balance.veu_level_aid``).
    aid: Decimal = D(1)
    evasion_streak: int = 0
    block: Decimal = D(0)  # Bloqueio do motor, p.p.; só vale com um dos ``BLOCK_SETS``
    # Resguardo (Consumível): 1 carga que bloqueia a próxima aplicação de debuff/DoT elegível,
    # por ``ward_remaining`` rodadas (mesma regra do motor: ``ward_charges``/``ward_remaining``).
    ward_charges: int = 0
    ward_remaining: int = 0
    # Óleo na arma: dano contínuo e golpes que restam.
    oil_kind: str = ""
    oil_hits: int = 0
    # Mistura de Pureza: tipo impedido ("dot:<tipo>" ou "stat:<atributo>") e rodadas.
    immunity: str = ""
    immunity_remaining: int = 0
    # Passivas das peças equipadas e o que elas já gastaram na luta (``item_passives``).
    passives: dict[str, Decimal] = field(default_factory=dict)
    passive_flags: dict[str, Any] = field(default_factory=dict)

    def passive(self, passive_id: str) -> Decimal:
        return self.passives.get(passive_id, D(0))

    def heal_received(self) -> Decimal:
        """Vigor da Carne e Estandarte 2 peças."""
        return (1 + self.passive(passives.VIGOR_DA_CARNE)) * (
            1 + self.passive(passives.SET_ESTANDARTE_2)
        )

    def passive_barrier(self, passive_id: str, value: Decimal | None = None) -> int:
        """Muralha, Último Suspiro, Véu Partido e Estandarte: uma vez por luta cada."""
        value = self.passive(passive_id) if value is None else value
        if not value or self.passive_flags.get(passive_id):
            return 0
        self.passive_flags[passive_id] = True
        value *= 1 + self.passive(passives.SET_ESTANDARTE_2)
        granted = int((self.max_hp * value).to_integral_value(ROUND_CEILING))
        if self.barrier <= 0:
            self.barrier_source = None
        self.barrier += granted
        self.barrier_turns = max(self.barrier_turns, passives.BARRIER_TURNS)
        return granted

    def set_value(self, key: str, pieces: int) -> Decimal:
        return self.passive(f"conjunto_{key}_{pieces}")

    def set_barrier(self, passive_id: str, amount: Decimal) -> int:
        """Barreira de set: pode repetir na mesma luta."""
        amount *= 1 + self.passive(passives.SET_ESTANDARTE_2)
        granted = int(amount.to_integral_value(ROUND_CEILING))
        if granted <= 0:
            return 0
        if self.barrier <= 0:
            self.barrier_source = None
        self.barrier += granted
        self.barrier_turns = max(self.barrier_turns, passives.BARRIER_TURNS)
        return granted

    def wears(self, sets) -> bool:
        return any(self.set_value(key, pieces) for key, pieces in sets)

    def camara_risk(self) -> Decimal:
        return 1 + sum(
            (D(taken) for pieces, taken in CAMARA_TAKEN.items()
             if self.set_value("camara", pieces)),
            D(0),
        )

    def state_data(self) -> dict:
        data = {
            "barrier": str(self.barrier),
            "barrier_turns": self.barrier_turns,
            "barrier_source": str(self.barrier_source) if self.barrier_source else None,
            "effects": [effect.to_data() for effect in self.effects],
        }
        if self.dots:
            data["dots"] = [dot.to_data() for dot in self.dots]
        if self.evasion_streak:
            data["evasion_streak"] = self.evasion_streak
        if self.ward_charges and self.ward_remaining:
            data["ward_charges"] = self.ward_charges
            data["ward_remaining"] = self.ward_remaining
        if self.oil_hits > 0:
            data["oil_kind"] = self.oil_kind
            data["oil_hits"] = self.oil_hits
        if self.immunity_remaining > 0:
            data["immunity"] = self.immunity
            data["immunity_remaining"] = self.immunity_remaining
        if self.passive_flags:
            data["passives"] = dict(self.passive_flags)
        return data

    def load_state(self, data: dict) -> None:
        self.barrier = D(data.get("barrier", "0"))
        self.barrier_turns = int(data.get("barrier_turns", 0))
        source = data.get("barrier_source")
        self.barrier_source = UUID(source) if source else None
        self.effects = [PlayerEffect.from_data(item) for item in data.get("effects", ())]
        self.dots = [PlayerDot.from_data(item) for item in data.get("dots", ())]
        self.evasion_streak = int(data.get("evasion_streak", 0))
        self.ward_charges = int(data.get("ward_charges", 0))
        self.ward_remaining = int(data.get("ward_remaining", 0))
        self.oil_kind = str(data.get("oil_kind", ""))
        self.oil_hits = int(data.get("oil_hits", 0))
        self.immunity = str(data.get("immunity", ""))
        self.immunity_remaining = int(data.get("immunity_remaining", 0))
        self.passive_flags = dict(data.get("passives", {}))


@dataclass(frozen=True, slots=True)
class SupportResult:
    """Suporte direto medido pelo motor: o que uma Arte ou Consumível fez."""

    source: UUID
    target: UUID
    # heal | barrier | protection | cleanse | dispel | ward (os três últimos: só Consumíveis)
    # passive: Sede, Vínculo e Ímpeto (cura e efeito sem crédito; ``removed`` diz qual)
    # oil | immunity | weaken: só Consumíveis; ``removed`` diz o dano contínuo ou o tipo.
    kind: str
    amount: int = 0
    barrier_turns: int = 0
    effects: tuple[PlayerEffect, ...] = ()
    # False em Consumível: a cura/Barreira vale para o jogador, mas não entra nas métricas
    # de participação e ranking (``heal_by_character``/``barrier_absorbed_for``).
    credited: bool = True
    # cleanse: o que sai do jogador ("dot:<tipo>" ou id do efeito); remove_all: todas as pilhas
    # do DoT (Antídoto). dispel: código do inimigo que perde o buff de ATQ (Dissipador).
    removed: str = ""
    remove_all: bool = False
    enemy: str = ""


@dataclass(frozen=True, slots=True)
class PlayerIntent:
    character_id: UUID
    kind: str  # attack | defend | art
    target: str | None  # código do inimigo; None em defender
    damage: int  # medido pelo motor sobre o estado inicial; 0 em defender
    support: tuple[SupportResult, ...] = ()
    # O motor aplicou de fato um efeito novo/renovado/empilhado no inimigo (Flagelos).
    effect_applied: bool = False
    # Nome da Arte ou do Consumível usado (só para o Histórico; vazio em ataque/defesa).
    label: str = ""
    # Só para o Histórico dos Flagelos: golpe crítico e o que a ação aplicou no inimigo.
    critical: bool = False
    applied: tuple[dict, ...] = ()
    # Ruptura: marcas que a ação deixou no inimigo, ``(tipo, acúmulos, turnos)``.
    marks: tuple[tuple[str, int, int], ...] = ()


@dataclass(frozen=True, slots=True)
class EnemyDecisionData:
    enemy_code: str
    action_key: str
    target_ids: tuple[UUID, ...]
    telegraph: bool


@dataclass(slots=True)
class RoundOutcome:
    damage_by_character: dict[UUID, int] = field(default_factory=dict)  # dano efetivo
    absorbed_by_character: dict[UUID, int] = field(default_factory=dict)  # Barreira inimiga
    kills_by_character: dict[UUID, list[str]] = field(default_factory=dict)
    damage_taken: dict[UUID, int] = field(default_factory=dict)
    defeated_players: list[UUID] = field(default_factory=list)
    defeated_enemies: list[str] = field(default_factory=list)
    # Impacto real de suporte creditado a quem apoiou (§23.3): cura efetiva, Barreira
    # efetivamente absorvida e proteção que de fato reduziu dano de um aliado.
    heal_by_character: dict[UUID, int] = field(default_factory=dict)
    barrier_absorbed_for: dict[UUID, int] = field(default_factory=dict)
    protection_credit: set[UUID] = field(default_factory=set)
    # Dano que o Defender do próprio jogador impediu de fato (dano sem Defender − com).
    prevented_by_character: dict[UUID, int] = field(default_factory=dict)
    # Golpes inimigos esquivados por alvo (esquiva global; só com ``evasion_seed``).
    dodged_by_character: dict[UUID, int] = field(default_factory=dict)
    history: list[dict] = field(default_factory=list)  # linhas estruturadas, sem texto


def engine_effect(effect: PlayerEffect) -> Effect:
    """O mesmo efeito no tipo do motor; ``Fighter.stat`` calcula o impacto nos atributos."""
    # O preço da Fúria (DEF menor) não sai com Purificação nem é barrado por Resguardo.
    own_price = effect.kind == "debuff" and effect.id.startswith(MIXTURE_PREFIX)
    return Effect(
        id=effect.id,
        stat=effect.stat,
        magnitude=effect.magnitude,
        remaining=effect.remaining,
        applied_opportunity=0,
        kind=effect.kind,
        removable=not own_price,
        fixed_mechanic=own_price,
        # Buff de Arte em pontos percentuais (Passo Velado: +25 de Esquiva). O ``PlayerEffect``
        # não guarda o modo; sem ele o motor ignora o buff e a tela mostra 2500%.
        # Fração nunca chega a 1, então valor >= 1 nesses atributos é ponto percentual.
        stat_modifier_mode=(
            "percentage_points"
            if effect.stat in PERCENT_POINT_STATS and effect.magnitude >= 1
            else "multiplicative"
        ),
    )


def kit_action(code: str, action_key: str) -> VeuAction:
    return next(a for a in creature(code).actions if a.key == action_key)


def decide_enemy(
    enemy: EnemyUnit,
    present: list[UUID],
    round_number: int,
    seed: int,
) -> EnemyDecisionData | None:
    """Ação e alvos do inimigo, antes da janela dos jogadores (§17.1)."""
    if enemy.defeated or not present:
        return None
    options = []
    for action in creature(enemy.code).actions:
        if enemy.cooldowns.get(action.key, 0) > 0:
            continue
        if action.max_uses is not None and enemy.uses.get(action.key, 0) >= action.max_uses:
            continue
        if action.not_consecutive and enemy.last_action == action.key:
            continue
        if action.kind is ActionKind.BARRIER and enemy.barrier > 0:
            continue
        options.append(action)
    if not options:
        return None
    chosen = options[seed % len(options)]
    prioritized = CONTENT_PRIORITY.get(enemy.code)
    if prioritized is not None and len(present) >= prioritized[1]:
        forced = next((a for a in options if a.key == prioritized[0]), None)
        if forced is not None:
            chosen = forced
    ordered = sorted(present, key=str)
    if chosen.kind is ActionKind.AOE:
        targets = tuple(ordered)
    elif chosen.kind in (ActionKind.BARRIER, ActionKind.SELF_BUFF):
        targets = ()
    else:
        count = min(chosen.targets or 1, len(ordered))
        start = (seed // 7) % len(ordered)
        targets = tuple(ordered[(start + step) % len(ordered)] for step in range(count))
    return EnemyDecisionData(
        enemy.code, chosen.key, targets, chosen.prepared or chosen.always_telegraphed
    )


def support_kinds(action) -> tuple[str, ...]:
    """Categorias de suporte direto de uma ação do motor (``combat.Action``).

    Só cura, Barreira e proteção/mitigação em aliado entram (§22.1); ataque, debuff e
    controle ofensivo não.
    """
    if action.target_mode not in {"ally", "all_allies"}:
        return ()
    kinds = []
    if action.heal_coefficient > 0:
        kinds.append("heal")
    if action.target_barrier_coefficient > 0:
        kinds.append("barrier")
    if any(effect.kind == "buff" for effect in action.target_effects):
        kinds.append("protection")
    return tuple(kinds)


def _tick(player: PlayerUnit) -> None:
    player.effects = [
        PlayerEffect(e.id, e.stat, e.magnitude, e.remaining - 1, e.kind, e.source)
        for e in player.effects
        if e.remaining - 1 > 0
    ]
    if player.barrier_turns > 0:
        player.barrier_turns -= 1
        if player.barrier_turns == 0:
            player.barrier = D(0)
            player.barrier_source = None


def _apply_player_dot(player: PlayerUnit, kind: str, stacks: int, snapshot: Decimal, source: str):
    """Mesma regra do motor (``apply_dot_stacks``): pilhas até o teto, duração renovada."""
    cap = max(1, DOT_STACK_CAPS.get(kind, 3))
    current = next((dot for dot in player.dots if dot.kind == kind), None)
    if current is None:
        current = PlayerDot(kind, [], 0, source)
        player.dots.append(current)
    for _ in range(max(0, stacks)):
        while len(current.snapshots) >= cap:
            current.snapshots.pop(0)
        current.snapshots.append(snapshot)
    current.remaining = max(current.remaining, DOT_DURATIONS.get(kind, 2))
    current.source = source


def _remove_player_status(player: PlayerUnit, removed: str, remove_all: bool) -> None:
    """Purificação/Antídoto: tira do jogador o efeito (ou DoT) escolhido pelo motor."""
    if removed.startswith("dot:"):
        kind = removed[4:]
        for index, dot in enumerate(player.dots):
            if dot.kind != kind:
                continue
            if remove_all or len(dot.snapshots) <= 1:
                player.dots.pop(index)  # Antídoto: todas as pilhas
            else:
                dot.snapshots.pop(0)  # Purificação: 1 pilha, a mais antiga
            return
        return
    player.effects = [effect for effect in player.effects if effect.id != removed]


def _weaken(enemy: EnemyUnit | None, effects: Sequence[PlayerEffect]) -> None:
    """Cinza Cegante e Quebra-Guarda num inimigo do lote.

    A Cinza já vale na resposta desta rodada. A DEF menor vale a partir da próxima (o dano da
    rodada parte do estado inicial), por isso ganha uma rodada a mais no envelhecimento.
    """
    if enemy is None:
        return
    for effect in effects:
        if effect.stat == "attack":
            enemy.ash_attack, enemy.ash_turns = effect.magnitude, effect.remaining
        elif effect.stat == "defense":
            enemy.crack_defense, enemy.crack_turns = effect.magnitude, effect.remaining + 1


def _thorns(
    outcome: RoundOutcome, enemy: EnemyUnit, player: PlayerUnit, dealt: Decimal
) -> None:
    """Espinhos: parte do dano sofrido volta para o inimigo, contada como dano do jogador."""
    returned = min(
        (dealt * player.passive(passives.ESPINHOS)).quantize(D(1), ROUND_HALF_UP), enemy.hp
    )
    if returned <= 0:
        return
    who = player.character_id
    enemy.hp -= returned
    outcome.damage_by_character[who] = outcome.damage_by_character.get(who, 0) + int(returned)
    outcome.history.append(
        _passive_row(player, passives.ESPINHOS, int(returned)) | {"enemy": enemy.code}
    )
    if enemy.hp <= 0 and enemy.code not in outcome.defeated_enemies:
        outcome.defeated_enemies.append(enemy.code)
        outcome.kills_by_character.setdefault(who, []).append(enemy.code)
        outcome.history.append({"kind": "enemy_defeated", "enemy": enemy.code})


def _passive_row(player: PlayerUnit, passive_id: str, amount: int) -> dict:
    return {
        "kind": "player_passive",
        "passive": passive_id,
        "character": str(player.character_id),
        "amount": amount,
    }


def resolve_batch(
    enemies: dict[str, EnemyUnit],
    players: dict[UUID, PlayerUnit],
    intents: list[PlayerIntent],
    decisions: list[EnemyDecisionData],
    *,
    kit: Callable[[str], Sequence[VeuAction]] | None = None,
    level: int = EVENT_REFERENCE_LEVEL,
    evasion_seed: str | None = None,
    set_seed: str | None = None,
) -> RoundOutcome:
    """Aplica a rodada em lote a partir do estado inicial (§13.1 passos 8–11).

    ``kit``/``level``: o kit do inimigo e o nível de referência do dano inimigo. Sem eles,
    valem o Bestiário do Véu e o nível do Véu (comportamento original).

    ``evasion_seed``: liga a esquiva global nos golpes inimigos (Flagelos, espec. final §3).
    Mesma regra do motor (``combat._apply_action``): todo golpe com coeficiente direto rola
    a Esquiva do alvo com ``CombatRng``; depois de 2 esquivas seguidas o golpe seguinte não
    rola. Golpe esquivado não causa dano nem aplica DoT/debuff. Sem a semente (Véu), nada muda.

    ``set_seed`` (ou ``evasion_seed``): sorteios de set, só para quem o veste (autor,
    2026-12-31): Bloqueio (``BLOCK_SETS``) e, sem a esquiva global, Esquiva (``DODGE_SETS``).

    A Barreira concedida nesta rodada entra antes da resposta inimiga e já conta este turno na
    duração, como no Desbravar (decisão do autor, 2026-12-24).
    """
    evasion_rng = (
        CombatRng(uuid5(NAMESPACE_URL, f"evasion|{evasion_seed}")) if evasion_seed else None
    )
    set_seed = set_seed or evasion_seed
    set_rng = CombatRng(uuid5(NAMESPACE_URL, f"set|{set_seed}")) if set_seed else None
    walled: set[UUID] = set()  # Pedreira 4: uma Barreira por rodada
    fresh_barrier: dict[UUID, int] = {}  # não envelhece na rodada em que nasceu
    outcome = RoundOutcome()
    initial_barrier = {code: enemy.barrier for code, enemy in enemies.items()}
    defending = {i.character_id for i in intents if i.kind == "defend"}
    start_hp = {character_id: player.hp for character_id, player in players.items()}
    start_effects = {
        character_id: [e for e in player.effects if e.kind == "buff"]
        for character_id, player in players.items()
    }
    # Resguardo vale só se já estava ativo no início da rodada (como a Barreira de Consumível).
    warded_at_start = {
        character_id
        for character_id, player in players.items()
        if player.ward_charges > 0 and player.ward_remaining > 0
    }

    for intent in intents:
        if (actor := players.get(intent.character_id)) is not None:
            actor.passive_flags.pop(SET_HURT, None)

    # 1) dano dos jogadores, ordem determinística; overkill não conta.
    for intent in sorted(intents, key=lambda i: str(i.character_id)):
        if intent.kind == "defend" or intent.target is None or intent.damage <= 0:
            continue
        enemy = enemies.get(intent.target)
        if enemy is None or enemy.defeated:
            continue
        remaining = D(intent.damage)
        absorbed = min(initial_barrier[enemy.code], remaining)
        if absorbed > 0:
            initial_barrier[enemy.code] -= absorbed
            enemy.barrier -= absorbed
            remaining -= absorbed
            outcome.absorbed_by_character[intent.character_id] = (
                outcome.absorbed_by_character.get(intent.character_id, 0) + int(absorbed)
            )
            outcome.history.append(
                {"kind": "barrier_absorbed", "enemy": enemy.code, "amount": int(absorbed)}
            )
        effective = min(remaining, enemy.hp)
        if effective > 0:
            enemy.hp -= effective
            outcome.damage_by_character[intent.character_id] = (
                outcome.damage_by_character.get(intent.character_id, 0) + int(effective)
            )
            outcome.history.append(
                {"kind": "enemy_damaged", "enemy": enemy.code, "amount": int(effective)}
            )
            if enemy.hp <= 0 and enemy.code not in outcome.defeated_enemies:
                outcome.defeated_enemies.append(enemy.code)
                outcome.kills_by_character.setdefault(intent.character_id, []).append(enemy.code)
                outcome.history.append({"kind": "enemy_defeated", "enemy": enemy.code})

    # Ação de cada jogador na rodada (só apresentação): vai à frente do histórico.
    support_items: dict[int, dict] = {}
    action_items = []
    # Quem usa frasco e age tem duas linhas: o dano do golpe não se repete na do frasco.
    twice = Counter(intent.character_id for intent in intents)
    for intent in sorted(intents, key=lambda i: str(i.character_id)):
        item = {
            "kind": "player_action",
            "character": str(intent.character_id),
            "action": intent.kind,  # attack | defend | art | consumable
            "label": intent.label,
            "damage": 0
            if intent.kind == "consumable" and twice[intent.character_id] > 1
            else outcome.damage_by_character.get(intent.character_id, 0),
            "effects": sorted({result.kind for result in intent.support}),
        }
        if intent.critical:
            item["critical"] = True
        if intent.applied:
            item["applied"] = [dict(entry) for entry in intent.applied]
        if intent.support:
            item["support"] = []
            for result in intent.support:
                entry = {
                    "kind": result.kind,
                    "target": str(result.target),
                    "amount": result.amount,
                    "turns": result.barrier_turns,
                }
                if result.removed:
                    entry["removed"] = result.removed
                support_items[id(result)] = entry
                item["support"].append(entry)
        action_items.append(item)
    outcome.history[0:0] = action_items

    # 1b) Dissipador (Consumível): tira o buff de ATQ do inimigo antes da resposta dele.
    for intent in sorted(intents, key=lambda i: str(i.character_id)):
        for result in intent.support:
            if result.kind == "weaken" and start_hp.get(result.source, D(0)) > 0:
                _weaken(enemies.get(result.enemy), result.effects)
            if result.kind != "dispel" or start_hp.get(result.target, D(0)) <= 0:
                continue
            enemy = enemies.get(result.enemy)
            if enemy is not None and enemy.buff_turns > 0 and enemy.buff_attack:
                enemy.buff_attack = D(0)
                enemy.buff_turns = 0
                outcome.history.append({"kind": "enemy_dispelled", "enemy": enemy.code})

    # 1c) Barreira dos jogadores: já segura o golpe deste turno; só o excedente vai para a vida.
    for intent in sorted(intents, key=lambda i: str(i.character_id)):
        for result in intent.support:
            target = players.get(result.target)
            if result.kind != "barrier" or result.amount <= 0 or target is None:
                continue
            if start_hp[result.target] <= 0:
                continue
            was_empty = target.barrier <= 0
            target.barrier += D(result.amount)
            target.barrier_turns = max(target.barrier_turns, result.barrier_turns)
            if result.credited:
                target.barrier_source = result.source
            elif was_empty:
                target.barrier_source = None

    # 1d) Defender: Korvann 2 dá Barreira; Sentinela 4 prepara o próximo golpe.
    for character_id in sorted(defending, key=str):
        player = players.get(character_id)
        if player is None or start_hp[character_id] <= 0:
            continue
        if player.set_value("sentinela_vigia", 4):
            player.passive_flags[SET_DEFEND_READY] = True
        if guard := player.set_value("korvann", 2):
            granted = player.set_barrier("conjunto_korvann_2", player.max_hp * guard)
            outcome.history.append(_passive_row(player, "conjunto_korvann_2", granted))

    # 2) resposta inimiga: decisões já comprometidas; inimigo derrotado nesta rodada ainda age
    # (as ações são simultâneas a partir do estado inicial, §13.4). A vida dos jogadores é
    # acumulada sem piso: curas da mesma rodada entram antes da checagem de derrota.
    pending_effects: dict[UUID, list[PlayerEffect]] = {}
    pending_dots: list[tuple[UUID, str, int, Decimal, str]] = []
    unclamped = dict(start_hp)
    for decision in decisions:
        enemy = enemies[decision.enemy_code]
        action = (
            next(a for a in kit(enemy.code) if a.key == decision.action_key)
            if kit is not None
            else kit_action(enemy.code, decision.action_key)
        )
        enemy.uses[action.key] = enemy.uses.get(action.key, 0) + 1
        enemy.last_action = action.key
        if action.cooldown:
            enemy.cooldowns[action.key] = action.cooldown
        attack = enemy.effective_attack
        if action.kind is ActionKind.BARRIER:
            amount = (
                enemy.max_hp * action.barrier_hp_fraction
                if action.barrier_hp_fraction is not None
                else enemy.attack * (action.barrier_attack_coefficient or D(0))
            )
            enemy.barrier = D(int(amount))
            enemy.barrier_turns = BARRIER_DURATION_TURNS
            outcome.history.append(
                {
                    "kind": "enemy_barrier",
                    "enemy": enemy.code,
                    "action": action.key,
                    "amount": int(enemy.barrier),
                }
            )
            continue
        if action.kind is ActionKind.HEAL:
            # Cura própria nunca reergue um inimigo derrotado nesta mesma rodada.
            if enemy.hp > 0 and action.heal_hp_fraction is not None:
                healed = min(enemy.max_hp - enemy.hp, int(enemy.max_hp * action.heal_hp_fraction))
                enemy.hp += max(D(0), D(healed))
                outcome.history.append(
                    {"kind": "enemy_healed", "enemy": enemy.code, "amount": int(max(0, healed))}
                )
            continue
        if action.kind is ActionKind.SELF_BUFF:
            for stat, magnitude in (
                (action.stat, action.magnitude),
                (action.second_stat, action.second_magnitude),
            ):
                if stat == "ATQ":
                    enemy.buff_attack = abs(magnitude or D(0))
                    enemy.buff_turns = action.turns or 0
                elif stat == "DEF" and action.second_stat is not None:
                    enemy.defense_mod = magnitude or D(0)
                    enemy.defense_mod_turns = action.turns or 0
            outcome.history.append(
                {"kind": "enemy_buff", "enemy": enemy.code, "action": action.key}
            )
            continue
        for target_id in decision.target_ids:
            player = players.get(target_id)
            if player is None or start_hp[target_id] <= 0:
                continue
            dodge_rng = evasion_rng or (set_rng if player.wears(DODGE_SETS) else None)
            if (
                dodge_rng is not None
                and action.coefficient is not None
                and action.coefficient > 0
                and action.kind is not ActionKind.DEBUFF
            ):
                if player.evasion_streak >= 2:
                    player.evasion_streak = 0
                else:
                    chance = chance_from_percentage_points(player.evasion)
                    dodged = chance > 0 and dodge_rng.chance(
                        chance, f"evasion:{enemy.code}:{action.key}:{target_id}"
                    )
                    if dodged:
                        player.evasion_streak += 1
                        for passive_id in (passives.CONTRAGOLPE, passives.SET_VIGILIA_4):
                            if player.passive(passive_id):
                                player.passive_flags[passive_id] = True
                        if player.set_value("observatorio", 4):
                            player.passive_flags[SET_SURE_CRIT] = True
                        outcome.dodged_by_character[target_id] = (
                            outcome.dodged_by_character.get(target_id, 0) + 1
                        )
                        outcome.history.append(
                            {
                                "kind": "player_dodged",
                                "enemy": enemy.code,
                                "action": action.key,
                                "character": str(target_id),
                            }
                        )
                        continue
                    player.evasion_streak = 0
            if action.coefficient is not None and action.kind is not ActionKind.DEBUFF:
                glance = agility_damage(player.level or level, player.agility, enemy.agility)
                glance /= player.aid
                blocked = False
                if set_rng is not None and player.wears(BLOCK_SETS):
                    chance = chance_from_percentage_points(min(BLOCK_CAP, player.block))
                    blocked = chance > 0 and set_rng.chance(
                        chance, f"block:{enemy.code}:{action.key}:{target_id}"
                    )
                wall = (BLOCK_MITIGATION,) if blocked else ()
                guard = (
                    (DEFEND_MITIGATION + player.set_value("sentinela_vigia", 2),)
                    if target_id in defending
                    else ()
                )
                value = D(
                    direct_damage(
                        attack * glance,
                        action.coefficient,
                        player.defense,
                        level,
                        mitigation=combine_active_mitigation(*guard, *wall),
                    )
                )
                if target_id in defending:
                    unmitigated = direct_damage(
                        attack * glance, action.coefficient, player.defense, level,
                        mitigation=combine_active_mitigation(*wall),
                    )
                    prevented = max(0, unmitigated - int(value))
                    if prevented > 0:
                        outcome.prevented_by_character[target_id] = (
                            outcome.prevented_by_character.get(target_id, 0) + prevented
                        )
                value = (value * player.camara_risk()).to_integral_value(ROUND_CEILING)
                if unclamped[target_id] < player.max_hp * passives.PELE_DE_CINZA_HP:
                    value = (
                        value * (1 - player.passive(passives.PELE_DE_CINZA))
                    ).to_integral_value(ROUND_CEILING)
                absorbed = min(player.barrier, value)
                if absorbed > 0:
                    player.barrier -= absorbed
                    if player.barrier_source is not None:
                        outcome.barrier_absorbed_for[player.barrier_source] = (
                            outcome.barrier_absorbed_for.get(player.barrier_source, 0)
                            + int(absorbed)
                        )
                dealt = value - absorbed
                if dealt > 0 and player.set_value("meridiano", 4):
                    player.passive_flags[SET_HURT] = True
                before = max(unclamped[target_id], D(0))
                unclamped[target_id] -= dealt
                shown = min(dealt, before)
                outcome.damage_taken[target_id] = outcome.damage_taken.get(target_id, 0) + int(
                    shown
                )
                damaged = {
                    "kind": "player_damaged",
                    "enemy": enemy.code,
                    "action": action.key,
                    "character": str(target_id),
                    "amount": int(shown),
                }
                if decision.telegraph:
                    damaged["prepared"] = True
                outcome.history.append(damaged)
                if blocked:
                    outcome.history.append(
                        {
                            "kind": "player_blocked",
                            "enemy": enemy.code,
                            "character": str(target_id),
                        }
                    )
                    for passive_id in (passives.REVIDE, passives.SET_VIGILIA_4):
                        if player.passive(passive_id):
                            player.passive_flags[passive_id] = True
                    if weaken := player.set_value("nharvek", 4):
                        # 3: envelhece já nesta rodada e vale nas 2 seguintes.
                        enemy.block_weak, enemy.block_weak_turns = weaken, 3
                    if (shell := player.set_value("pedreira", 4)) and target_id not in walled:
                        walled.add(target_id)
                        if granted := player.set_barrier(
                            "conjunto_pedreira_4", player.max_hp * shell
                        ):
                            fresh_barrier[target_id] = granted
                            outcome.history.append(
                                _passive_row(player, "conjunto_pedreira_4", granted)
                            )
                _thorns(outcome, enemy, player, shown)
                if dealt > 0:
                    for effect in start_effects[target_id]:
                        if effect.stat == "defense" and effect.source:
                            outcome.protection_credit.add(UUID(effect.source))
                if action.dot_kind and action.dot_stacks > 0:
                    pending_dots.append(
                        (target_id, action.dot_kind, action.dot_stacks, attack, enemy.code)
                    )
            if action.kind in (ActionKind.DAMAGE_DEBUFF, ActionKind.DEBUFF) or (
                action.kind is ActionKind.AOE and action.stat is not None
            ):
                stat = STAT_MAP.get(action.stat or "")
                if stat and action.turns:
                    pending_effects.setdefault(target_id, []).append(
                        PlayerEffect(
                            f"veu:{enemy.code}:{action.key}",
                            stat,
                            abs(action.magnitude or D(0)),
                            action.turns,
                            "debuff",
                            enemy.code,
                        )
                    )

    def overheal(character_id: UUID, excess: Decimal) -> None:
        """Hemrath 4: a cura acima da Vida cheia vira Barreira."""
        player = players[character_id]
        limit = player.set_value("hemrath", 4)
        if not limit or excess <= 0:
            return
        cap = (player.max_hp * limit).to_integral_value(ROUND_CEILING)
        if granted := player.set_barrier("conjunto_hemrath_4", min(excess, cap)):
            fresh_barrier[character_id] = granted
            outcome.history.append(_passive_row(player, "conjunto_hemrath_4", granted))

    # 3) suporte direto (cura, proteção): efetivo e simultâneo ao dano.
    for intent in sorted(intents, key=lambda i: str(i.character_id)):
        for result in intent.support:
            target = players.get(result.target)
            if target is None or start_hp[result.target] <= 0:
                continue
            if result.kind == "heal" and result.amount > 0:
                room = target.max_hp - max(unclamped[result.target], D(0))
                effective = max(D(0), min(D(result.amount), room))
                unclamped[result.target] += effective
                support_items[id(result)]["amount"] = int(effective)
                overheal(result.target, D(result.amount) - effective)
                if effective > 0 and result.credited:
                    outcome.heal_by_character[result.source] = (
                        outcome.heal_by_character.get(result.source, 0) + int(effective)
                    )
            elif result.kind == "passive":
                room = target.max_hp - max(unclamped[result.target], D(0))
                effective = max(D(0), min(D(result.amount), room))
                unclamped[result.target] += effective
                overheal(result.target, D(result.amount) - effective)
                if effective > 0 or result.removed == passives.ECO:
                    outcome.history.append(
                        _passive_row(players[result.source], result.removed, int(effective))
                        | {"target": str(result.target)}
                    )
                pending_effects.setdefault(result.target, []).extend(result.effects)
            elif result.kind == "protection":
                pending_effects.setdefault(result.target, []).extend(result.effects)
            elif result.kind == "cleanse":
                _remove_player_status(target, result.removed, result.remove_all)
            elif result.kind == "oil":
                target.oil_kind = result.removed.removeprefix("dot:")
                target.oil_hits = result.amount
            elif result.kind == "immunity":
                target.immunity = result.removed
                target.immunity_remaining = result.barrier_turns
            elif result.kind == "ward":
                target.ward_charges = max(1, int(result.amount))
                target.ward_remaining = max(1, result.barrier_turns)

    # 3a) Orvalho bebido em rodada anterior (o gole já curou na rodada em que foi bebido).
    for character_id, player in sorted(players.items(), key=lambda item: str(item[0])):
        fraction = max(
            (e.magnitude for e in start_effects[character_id] if e.stat == REGENERATION_STAT),
            default=D(0),
        )
        if start_hp[character_id] <= 0 or not fraction:
            continue
        room = player.max_hp - max(unclamped[character_id], D(0))
        fraction *= player.heal_received()
        healed = max(D(0), min(D(int(player.max_hp * fraction)), room))
        unclamped[character_id] += healed
        overheal(character_id, D(int(player.max_hp * fraction)) - healed)
        if healed > 0:
            outcome.history.append(
                {"kind": "player_regen", "character": str(character_id), "amount": int(healed)}
            )

    # 3b) ticks de DoT já carregados (aplicados em rodadas anteriores), regra do motor.
    for character_id, player in sorted(players.items(), key=lambda item: str(item[0])):
        if start_hp[character_id] <= 0 or not player.dots:
            continue
        for dot in player.dots:
            tick = dot_damage(
                dot.snapshots,
                DOT_TICK_COEFFICIENTS.get(dot.kind, DOT_DEFAULT_TICK_COEFFICIENT),
                player.defense,
                level,
            )
            for reduction in (passives.COURO_GROSSO, ENCHANT_ANTIDOTE):
                if player.passive(reduction):
                    tick = int(
                        (tick * (1 - player.passive(reduction))).to_integral_value(
                            ROUND_CEILING
                        )
                    )
            tick = int((tick * player.camara_risk()).to_integral_value(ROUND_CEILING))
            if tick > 0 and player.set_value("meridiano", 4):
                player.passive_flags[SET_HURT] = True
            before = max(unclamped[character_id], D(0))
            unclamped[character_id] -= D(tick)
            shown = int(min(D(tick), before))
            outcome.damage_taken[character_id] = outcome.damage_taken.get(character_id, 0) + shown
            outcome.history.append(
                {
                    "kind": "player_dot",
                    "dot": dot.kind,
                    "stacks": len(dot.snapshots),
                    "character": str(character_id),
                    "amount": shown,
                }
            )
        player.dots = [
            PlayerDot(d.kind, d.snapshots, d.remaining - 1, d.source)
            for d in player.dots
            if d.remaining - 1 > 0
        ]

    # 3c) bônus de quem derrotou um inimigo nesta rodada.
    for character_id in sorted(outcome.kills_by_character, key=str):
        player = players.get(character_id)
        if player is None or start_hp[character_id] <= 0:
            continue
        if fury := player.set_value("hemrath", 2):
            pending_effects.setdefault(character_id, []).append(
                PlayerEffect("conjunto_hemrath_2", "attack", fury, 2, "buff")
            )
        if reap := player.set_value("cripta", 2):
            amount = D(int(player.max_hp * reap * player.heal_received()))
            room = player.max_hp - max(unclamped[character_id], D(0))
            healed = max(D(0), min(amount, room))
            unclamped[character_id] += healed
            if healed > 0:
                outcome.history.append(_passive_row(player, "conjunto_cripta_2", int(healed)))
            overheal(character_id, amount - healed)
        if player.set_value("cripta", 4):
            player.passive_flags[SET_KILL_READY] = True

    # 4) vida final e derrotas; envelhecimento; efeitos novos valem a partir da próxima rodada.
    for character_id, player in players.items():
        if (
            start_hp[character_id] > 0
            and unclamped[character_id] <= 0
            and player.passive(passives.ULTIMO_SUSPIRO)
            and not player.passive_flags.get(passives.ULTIMO_SUSPIRO)
        ):
            unclamped[character_id] = D(1)
            fresh_barrier[character_id] = player.passive_barrier(passives.ULTIMO_SUSPIRO)
            outcome.history.append(
                _passive_row(player, passives.ULTIMO_SUSPIRO, fresh_barrier[character_id])
            )
        player.hp = min(player.max_hp, max(unclamped[character_id], D(0)))
        if start_hp[character_id] > 0 and unclamped[character_id] <= 0:
            outcome.defeated_players.append(character_id)
            outcome.history.append({"kind": "player_fallen", "character": str(character_id)})
    for enemy in enemies.values():
        enemy.cooldowns = {k: v - 1 for k, v in enemy.cooldowns.items() if v - 1 > 0}
        if enemy.barrier_turns > 0:
            enemy.barrier_turns -= 1
            if enemy.barrier_turns == 0:
                enemy.barrier = D(0)
        if enemy.buff_turns > 0:
            enemy.buff_turns -= 1
            if enemy.buff_turns == 0:
                enemy.buff_attack = D(0)
        if enemy.defense_mod_turns > 0:
            enemy.defense_mod_turns -= 1
            if enemy.defense_mod_turns == 0:
                enemy.defense_mod = D(0)
        if enemy.ash_turns > 0:
            enemy.ash_turns -= 1
        if enemy.crack_turns > 0:
            enemy.crack_turns -= 1
        if enemy.block_weak_turns > 0:
            enemy.block_weak_turns -= 1
        if enemy.weak_turns > 0:
            enemy.weak_turns -= 1
        if enemy.poison_turns > 0:
            enemy.poison_turns -= 1
            if enemy.poison_turns == 0:
                enemy.poison_stacks = 0
    # Marcas novas valem a partir da próxima rodada.
    for intent in sorted(intents, key=lambda i: str(i.character_id)):
        enemy = enemies.get(intent.target or "")
        if enemy is None:
            continue
        for kind, stacks, turns in intent.marks:
            if kind == "weak":
                enemy.weak_turns = max(enemy.weak_turns, turns)
            else:
                cap = DOT_STACK_CAPS.get("poison", 3)
                enemy.poison_stacks = min(cap, enemy.poison_stacks + stacks)
                enemy.poison_turns = max(enemy.poison_turns, turns)
    for character_id, player in players.items():
        if character_id in fresh_barrier:
            player.barrier_turns += 1
        _tick(player)
        # Resguardo: bloqueia a primeira aplicação elegível desta rodada (DoT ou debuff de uma
        # mesma ação inimiga) e se consome; o recém-aplicado não envelhece nesta rodada.
        incoming_dots = [d for d in pending_dots if d[0] == character_id]
        incoming_effects = list(pending_effects.get(character_id, ()))
        if player.immunity_remaining > 0:
            # Pureza: o tipo que saiu não volta enquanto ela durar.
            incoming_dots = [d for d in incoming_dots if f"dot:{d[1]}" != player.immunity]
            incoming_effects = [
                e
                for e in incoming_effects
                if e.kind != "debuff"
                or f"stat:{e.stat}" != player.immunity
                or not resguardo_eligible(engine_effect(e))
            ]
            if not any(
                r.kind == "immunity" and r.target == character_id
                for i in intents
                for r in i.support
            ):
                player.immunity_remaining -= 1
        if character_id in warded_at_start and player.hp > 0:
            sources = [d[4] for d in incoming_dots] + [
                e.source for e in incoming_effects if resguardo_eligible(engine_effect(e))
            ]
            if sources:
                for blocked in tuple(dict.fromkeys(sources))[: player.ward_charges]:
                    incoming_dots = [d for d in incoming_dots if d[4] != blocked]
                    incoming_effects = [
                        e
                        for e in incoming_effects
                        if e.source != blocked or not resguardo_eligible(engine_effect(e))
                    ]
                    player.ward_charges -= 1
                    outcome.history.append(
                        {"kind": "ward_blocked", "character": str(character_id), "enemy": blocked}
                    )
                if player.ward_charges == 0:
                    player.ward_remaining = 0
        fresh_ward = any(
            r.kind == "ward" and r.target == character_id for i in intents for r in i.support
        )
        if player.ward_remaining > 0 and not fresh_ward:
            player.ward_remaining -= 1
            if player.ward_remaining == 0:
                player.ward_charges = 0
        if (
            player.hp > 0
            and player.passive(passives.SET_VEU_4)
            and not player.passive_flags.get(passives.SET_VEU_4)
        ):
            # Véu 4 peças: só o primeiro efeito negativo da luta.
            debuffs = [e for e in incoming_effects if resguardo_eligible(engine_effect(e))]
            if incoming_dots or debuffs:
                player.passive_flags[passives.SET_VEU_4] = True
                if incoming_dots:
                    incoming_dots = incoming_dots[1:]
                else:
                    incoming_effects.remove(debuffs[0])
                outcome.history.append(_passive_row(player, passives.SET_VEU_4, 0))
        for _target, kind, stacks, snapshot, source in incoming_dots:
            if player.hp > 0:
                _apply_player_dot(player, kind, stacks, snapshot, source)
        if player.hp > 0 and (
            incoming_dots or any(resguardo_eligible(engine_effect(e)) for e in incoming_effects)
        ) and (granted := player.passive_barrier(passives.VEU_PARTIDO)):
            outcome.history.append(_passive_row(player, passives.VEU_PARTIDO, granted))
        for effect in incoming_effects:
            player.effects = [e for e in player.effects if e.id != effect.id]
            player.effects.append(
                PlayerEffect(
                    effect.id,
                    effect.stat,
                    effect.magnitude,
                    effect.remaining,
                    effect.kind,
                    effect.source,
                )
            )
    return outcome
