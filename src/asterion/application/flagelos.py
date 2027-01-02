"""O Despertar dos Flagelos: orquestração (barras, Flagelo global, combate, liquidação).

Exceção autoral ao GDD §21/§49.15 (``SOURCE_AUTHORITY.md``): o Flagelo não expira, não se
fortalece com o tempo (2026-12-24), custa 1 Vigor por entrada, paga ``0,50×C + 3 básicos + 1
Fragmento do Flagelo`` e exige 1 Participation Point. O Evento Mundial genérico e A Ruptura do
Véu não mudam.

Infraestrutura reaproveitada, sem sistema paralelo:

- combate: motor existente via simulador do Véu (``flagelo_combat``) e lote simultâneo
  ``veu_combat.resolve_batch`` (rodada de 10 s, Barreira, Defender, efeitos);
- recompensa: ``grant_bundle``/``return_to_owner`` (Coroas, materiais, Pending);
- XP: ``level_xp`` + ``consolidate_character_level``;
- receitas: ``Unlock`` (o mesmo vínculo das Receitas especiais do Crafting);
- Bestiário/Códice: ``BestiaryRecorder`` e ``CodexEntry``;
- notificações: Transactional Outbox (``OutboxMessage``) gravada na mesma transação.

Ordem de travas (todas as escritas a seguem; impede deadlock):
``flagelo_region_progress`` (ordem de ``region_id``) → ``flagelo_events`` → ``flagelo_rounds``
→ ``characters`` → ``flagelo_participants``. A liquidação paga um personagem por transação e
não trava progresso nem rodada.

Lock da Configuração de Combate (espec. final §3): ``in_combat`` é o lock. Ele é lido pelo
guarda global ``combat_configuration_guard`` e só termina pela resolução válida do encontro
(derrota, saída registrada, inatividade do GDD §49 ou morte do Flagelo).

Idempotência: contribuição por ``activity_id + character_id``; um único ``active`` por
servidor (índice único parcial); morte registrada uma vez (``status``); rodada resolvida uma
vez (OPEN → RESOLVING → RESOLVED); cada recompensa com ``settlement_key`` única; notificações
com ``dedup_key`` única no Outbox.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from math import ceil
from typing import Protocol
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

from sqlalchemy import func, or_, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.active_arts import load_active_art_configuration
from asterion.application.battle_recharge import (
    action_key,
    art_action,
    blocked_turns,
    hastened_actions,
    recharge_from_rows,
)
from asterion.application.belt import give_back, refill_belts
from asterion.application.bestiary import BestiaryRecorder
from asterion.application.combat_configuration_guard import (
    FLAGELO_ACTIVITY_CONTENT,
    find_combat_configuration_blocker,
)
from asterion.application.combat_names import (
    character_classes_of,
    guild_tags_of,
    tagged_label,
)
from asterion.application.engagement import grant_bundle
from asterion.application.equipment import equipment_instance_payload
from asterion.application.equipment_configuration import load_equipment_configuration
from asterion.application.fallen_xp import (
    SCOPE_FLAGELO,
    drop_event_xp,
    fallen_from,
    recover_fallen_xp,
)
from asterion.application.flagelo_combat import (
    BossEffects,
    FlageloRoundSimulator,
    next_boss_state,
)
from asterion.application.guild_honor import grant_to_members
from asterion.application.item_escrow import return_to_owner
from asterion.application.progression import consolidate_character_level, level_xp
from asterion.application.recipe_items import drop_recipe, grant_recipe_item
from asterion.application.social import SocialService
from asterion.application.vigor import (
    reconcile_character_vigor,
    spend_action_vigor,
    vigor_short,
)
from asterion.application.vigor_drops import drop_vigor_items, vigor_drop_title
from asterion.application.world_event_veu import RoundInputs
from asterion.domain import consumables as cons
from asterion.domain import flagelo_catalog as catalog
from asterion.domain import flagelo_lore
from asterion.domain import flagelos as fl
from asterion.domain import veu_combat as vc
from asterion.domain.balance import flagelo_hp_factor
from asterion.domain.combat import Effect
from asterion.domain.combat_math import CombatStats
from asterion.domain.engagement import Bundle
from asterion.domain.guild_honor import FLAGELO_HONOR, HonorSource
from asterion.domain.npc_shop import REGION_ORDER
from asterion.domain.professions import RECIPE_BY_ID
from asterion.domain.recipe_items import (
    recipe_for_item_family,
    recipe_item_payload,
    recipe_item_title,
)
from asterion.domain.regional_equipment import REGION_KEY_BY_DISPLAY
from asterion.domain.road import RULESET as COMBAT_RULESET
from asterion.domain.road import materialize_equipment
from asterion.domain.rounding import game_ceil
from asterion.domain.rune_drops import event_rune
from asterion.domain.veu_bestiary import ActionKind
from asterion.domain.vigor import vigor_xp
from asterion.infrastructure.db.models import (
    BestiaryEntry,
    Character,
    CodexEntry,
    CodexFragment,
    ConsumableStack,
    FlageloAction,
    FlageloContribution,
    FlageloEvent,
    FlageloParticipant,
    FlageloRegionProgress,
    FlageloRewardSettlement,
    FlageloRound,
    GameActivity,
    OutboxMessage,
    WorldState,
)

# Exclusividade de atividade: o combate no Flagelo mantém uma ``GameActivity`` ativa, como o
# Evento Mundial genérico. É a "linha de primeiro plano" única (``uq_active_foreground``) que
# Caçada, Desbravar, Masmorra, PvP, Missões e Ofícios já consultam: nenhuma trava paralela.
ACTIVITY_CONTENT = FLAGELO_ACTIVITY_CONTENT
ACTION_TYPES = ("attack", "defend", "art", "consumable")
# Consumíveis do combate do Flagelo: todas as famílias de combate do Desbravar
# (``use_combat_consumable``). Decisão do autor (2026-12-11).
CONSUMABLE_FAMILIES = (
    cons.ConsumableFamily.HEALING,
    cons.ConsumableFamily.PROTECTION,
    cons.ConsumableFamily.PURIFICATION,
    cons.ConsumableFamily.ANTIDOTE,
    cons.ConsumableFamily.DISPELLER,
    cons.ConsumableFamily.WARDING,
    cons.ConsumableFamily.BLOOD_STONE,
    cons.ConsumableFamily.DEW,
    cons.ConsumableFamily.WAR,
    cons.ConsumableFamily.PURITY,
    cons.ConsumableFamily.FURY,
    cons.ConsumableFamily.WIND,
    cons.ConsumableFamily.GAZE,
    cons.ConsumableFamily.WALL,
    cons.ConsumableFamily.COLOSSUS,
    cons.ConsumableFamily.LAST_BREATH,
    cons.ConsumableFamily.GRAND,
    cons.ConsumableFamily.OIL,
    cons.ConsumableFamily.BOMB,
    cons.ConsumableFamily.GUARD_BREAK,
    cons.ConsumableFamily.BLINDING_ASH,
)
NOTICE_TOPIC = "flagelo.community_notice"
# Mensagem privada com a recompensa, uma por participante pago.
OPEN, RESOLVING, RESOLVED = "OPEN", "RESOLVING", "RESOLVED"


class FlageloError(ValueError):
    def __init__(self, code: str, seconds: int = 0):
        self.code = code
        self.seconds = seconds
        super().__init__(code)


class RoundSimulator(Protocol):
    async def prepare(self, session, participants, actions, enemies, combat_key) -> RoundInputs: ...


SimulatorFactory = Callable[[int, BossEffects], RoundSimulator]


def _engine_simulator(level: int, boss: BossEffects) -> FlageloRoundSimulator:
    return FlageloRoundSimulator(level, boss)


def _utc(now: datetime | None) -> datetime:
    current = now or datetime.now(UTC)
    if current.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    return current.astimezone(UTC)


def _seconds(deadline: datetime | None, now: datetime) -> int:
    return 0 if deadline is None else max(0, int((deadline - now).total_seconds()))


def _wait_seconds(available_at: datetime | None, now: datetime) -> int:
    """Espera da reentrada, arredondada para cima: 0 só quando ela já abriu de verdade."""
    return 0 if available_at is None else max(0, ceil((available_at - now).total_seconds()))


def _has_consumable_target(item, event, participant) -> bool:
    """O Consumível tem o que fazer? (Cura e Proteção são checadas à parte; Resguardo sempre.)

    Purificação: um debuff ou DoT no jogador. Antídoto: um DoT. Dissipador: o Flagelo com buff
    de ATQ ativo. Lê o estado salvo no início da rodada (o que o lote usa ao resolver).
    """
    family = item.family
    state = participant.combat_state or {}
    dots = [
        d for d in state.get("dots", ()) if int(d.get("remaining", 0)) > 0 and d.get("snapshots")
    ]
    if family is cons.ConsumableFamily.ANTIDOTE:
        return bool(dots)
    if family in {cons.ConsumableFamily.PURIFICATION, cons.ConsumableFamily.PURITY}:
        debuffs = [
            e
            for e in state.get("effects", ())
            if e.get("kind", "debuff") == "debuff" and int(e.get("remaining", 0)) > 0
        ]
        return bool(dots or debuffs)
    if family is cons.ConsumableFamily.DISPELLER:
        unit = (event.enemy_state or {}).get("unit", {})
        return int(unit.get("buff_turns", 0)) > 0 and Decimal(unit.get("buff_attack", "0")) != 0
    return True


def _metrics(row: FlageloParticipant) -> fl.ParticipationMetrics:
    return fl.ParticipationMetrics(
        int(row.effective_damage),
        int(row.effective_healing),
        int(row.barrier_absorbed),
        int(row.defender_prevented_damage),
        int(row.meaningful_effects),
    )


def _ranked(participants, category: str, size: int = fl.RANKING_SIZE):
    """Ranking de uma categoria a partir das linhas de participação."""
    entries = []
    for row in participants:
        stamp = (row.first_metric_timestamps or {}).get(category)
        entries.append(
            fl.RankingEntry(
                row.character_id,
                _metrics(row),
                datetime.fromisoformat(stamp) if stamp else None,
            )
        )
    return fl.rank(category, entries, size)


async def _configuration_snapshot(session, character: Character) -> dict:
    """A Configuração de Combate efetiva na entrada (equipamento, Caminho, Talentos, Artes)."""
    equipment = await load_equipment_configuration(session, character)
    arts = await load_active_art_configuration(session, character)
    return {
        "combat_configuration_version": int(character.combat_configuration_version),
        "equipment": equipment.to_data(COMBAT_RULESET),
        "active_arts": arts.to_data(),
    }


def _rebase_to_definition(event: FlageloEvent) -> bool:
    """Alinha o Flagelo vivo aos números vigentes do domínio (HP, ATQ, DEF e AGI base).

    Um Flagelo grava os números do momento em que nasceu e os mantinha até morrer; por isso
    a luta em curso ignorava o balanceamento novo (HP da tela acima da meta). Mantém a
    fração de HP atual e desfaz o reforço por abandono, regra que saiu em 2026-12-24: o HP
    máximo e o ATQ voltam ao normal e o HP atual, que o reforço nunca curou, não muda.
    """
    definition = fl.FLAGELOS_BY_ID[event.flagelo_id].flagelo
    boosted = bool(event.abandonment_steps or event.hp_scaling_bonus or event.atq_scaling_bonus)
    if boosted:
        event.abandonment_steps = 0
        event.hp_scaling_bonus = event.atq_scaling_bonus = Decimal(0)
        event.max_hp, event.attack = event.base_hp, event.base_atq
        event.hp_current = min(event.max_hp, event.hp_current)
    current = (event.base_hp, event.base_atq, event.base_def, event.base_agi)
    target = (definition.hp, definition.attack, definition.defense, definition.agility)
    if current == target:
        return boosted
    old_max = event.max_hp or 1
    event.base_hp, event.base_atq, event.base_def, event.base_agi = target
    event.max_hp, event.attack = event.base_hp, event.base_atq
    event.hp_current = min(event.max_hp, event.hp_current * event.max_hp // old_max)
    return True


def _scale_to_fighters(event: FlageloEvent, fighters: int) -> None:
    """O HP Máximo acompanha quem já causou dano: só sobe, e mantém a fração de HP atual."""
    target = game_ceil(Decimal(event.base_hp) * flagelo_hp_factor(fighters))
    if event.hp_current <= 0 or target <= event.max_hp:
        return
    event.hp_current = max(1, int(event.hp_current * target // event.max_hp))
    event.max_hp = int(target)


def _art_name(character: Character, art_id: str) -> str:
    """Nome da Arte equipada, pelo mesmo catálogo das Artes de Classe (como no Véu)."""
    action = art_action(character, art_id)
    if action is not None:
        return action.name
    return art_id.rsplit(".", 1)[-1].replace("_", " ").title()


def _boss_snapshot(event: FlageloEvent) -> dict:
    return {
        "max_hp": event.max_hp,
        "attack": event.attack,
        "defense": event.base_def,
        "agility": event.base_agi,
        "steps": event.abandonment_steps,
    }


# ---------------------------------------------------------------------- views


@dataclass(frozen=True, slots=True)
class RegionBar:
    region_id: str
    emoji: str
    label: str
    points: int
    threshold: int
    percent: int
    active: bool


@dataclass(frozen=True, slots=True)
class ActiveFlagelo:
    event_id: UUID
    region_id: str
    region: str
    name: str
    hp: int
    max_hp: int
    active_seconds: int
    combatants: int
    capacity: int
    scaling_steps: int
    scaling_paused: bool


@dataclass(frozen=True, slots=True)
class SelfState:
    joined: bool
    in_combat: bool
    reentry_seconds: int
    participation_points: int
    eligible: bool
    metrics: fl.ParticipationMetrics | None = None


@dataclass(frozen=True, slots=True)
class RankingLine:
    category: str
    position: int
    name: str
    value: int
    guild_tag: str | None = None
    character_class: str | None = None
    character_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class RegionStatus:
    """Barra da Região atual do personagem e se o Flagelo dela está desperto (HUD da Região)."""

    bar: RegionBar
    flagelo_awake: bool


@dataclass(frozen=True, slots=True)
class HubView:
    bars: tuple[RegionBar, ...]
    active: ActiveFlagelo | None
    me: SelfState | None
    last_rankings: tuple[RankingLine, ...] = ()
    last_name: str | None = None
    # Recompensa do personagem no último Flagelo morto (quando já liquidada).
    last_reward: dict | None = None
    # Quando o último Flagelo caiu (para mostrar Data e Hora no Ranking).
    last_at: datetime | None = None


# Por quanto tempo um botão da luta ainda abre a tela de Flagelo Derrotado (só apresentação).
OUTCOME_VISIBLE = timedelta(hours=1)


@dataclass(frozen=True, slots=True)
class CombatStatus:
    """Efeitos ativos de um combatente, para a linha abaixo da vida (como no Desbravar)."""

    effects: tuple[Effect, ...] = ()
    dots: tuple[tuple[str, int, int], ...] = ()  # (tipo, acúmulos, turnos)
    barrier: int = 0
    barrier_turns: int = 0
    ward: int = 0
    ward_turns: int = 0


def _player_status(data: dict | None) -> CombatStatus:
    unit = vc.PlayerUnit(UUID(int=0), Decimal(0), Decimal(0), Decimal(0))
    unit.load_state(data or {})
    return CombatStatus(
        tuple(vc.engine_effect(effect) for effect in unit.effects),
        tuple((dot.kind, len(dot.snapshots), dot.remaining) for dot in unit.dots),
        int(unit.barrier),
        unit.barrier_turns,
        unit.ward_charges,
        unit.ward_remaining,
    )


def _boss_status(state: dict | None) -> CombatStatus:
    """O que os jogadores aplicaram no Flagelo e os reforços dele mesmo."""
    state = state or {}
    carried = BossEffects.from_data(state.get("player_effects"))
    unit = state.get("unit", {})
    effects = list(carried.effects)
    for stat, key in (("attack", "buff"), ("defense", "defense_mod")):
        amount = Decimal(unit.get("buff_attack" if key == "buff" else key, "0"))
        turns = int(unit.get(f"{key}_turns", 0))
        if amount and turns > 0:
            effects.append(
                Effect(
                    id=f"flagelo:{key}",
                    stat=stat,
                    magnitude=abs(amount),
                    remaining=turns,
                    applied_opportunity=0,
                    kind="buff" if amount > 0 else "debuff",
                )
            )
    return CombatStatus(
        tuple(effects),
        tuple(
            (
                dot.state.kind,
                len(dot.state.stack_snapshots) or dot.state.stacks,
                dot.state.remaining,
            )
            for dot in carried.dots
        ),
        int(Decimal(unit.get("barrier", "0"))),
        int(unit.get("barrier_turns", 0)),
    )


@dataclass(frozen=True, slots=True)
class GroupMember:
    """Um combatente do grupo, como a tela da luta mostra."""

    character_id: UUID
    name: str  # já com a TAG do clã
    character_class: str
    hp: int
    max_hp: int
    acted: bool
    status: CombatStatus | None = None


@dataclass(frozen=True, slots=True)
class OutcomeView:
    """Fim da luta para um jogador: Flagelo derrotado, derrota ou saída por inatividade."""

    kind: str  # victory | defeat | idle
    event_id: UUID
    region_id: str
    boss_hp: int
    boss_max_hp: int
    rankings: tuple[RankingLine, ...] = ()
    # None: participou pouco e não recebeu recompensa.
    reward: dict | None = None
    # Só para os botões de perfil do ranking: quem olha e os amigos dele.
    viewer_id: UUID | None = None
    friends: frozenset[UUID] = frozenset()


@dataclass(frozen=True, slots=True)
class NoticeView:
    """Dados do aviso da comunidade."""

    region_id: str
    fighters: int
    rankings: tuple[RankingLine, ...] = ()


@dataclass(frozen=True, slots=True)
class CombatScreen:
    event_id: UUID
    name: str
    round_number: int
    seconds_left: int
    boss_hp: int
    boss_max_hp: int
    self_name: str
    self_hp: int
    self_max_hp: int
    art_slots: tuple[tuple[int, str], ...]  # (slot, nome da Arte equipada)
    acted: bool
    waiting: bool
    telegraph: str | None
    history: tuple[dict, ...]
    participation_points: int
    # Passos do reforço antigo (sempre 0 desde 2026-12-24) e métricas do próprio personagem.
    scaling_steps: int = 0
    metrics: fl.ParticipationMetrics | None = None
    self_class: str = ""  # emoji da Classe no nome
    # Todos os combatentes presentes; ``self_id`` diz qual deles é quem olha a tela.
    group: tuple[GroupMember, ...] = ()
    self_id: UUID | None = None
    # Turno pessoal: conta a partir da entrada atual (sair e voltar recomeça em 1).
    personal_turn: int = 1
    # Caído em combate: segundos até poder se reerguer (0 = já pode). None = está lutando.
    revive_seconds: int | None = None
    fallen_xp: int = 0  # XP que caiu com a derrota e volta com a vitória do evento
    # Turnos que faltam para usar de novo: "defend" e "art1".."art3" (só o que está em recarga).
    recharge: dict[str, int] = field(default_factory=dict)
    boss_status: CombatStatus | None = None


@dataclass(frozen=True, slots=True)
class UpkeepReport:
    applied: int
    spawned: tuple[UUID, ...]
    rounds_resolved: int
    rounds_opened: int
    defeated: tuple[UUID, ...]
    settled: int


# ---------------------------------------------------------------------- service


class FlageloService:
    def __init__(
        self,
        sessions: async_sessionmaker[AsyncSession],
        server_id: str,
        simulator: SimulatorFactory | None = _engine_simulator,
    ):
        if not server_id or len(server_id) > 64:
            raise ValueError("server_id must contain 1..64 characters")
        self.sessions = sessions
        self.server_id = server_id
        self.simulator = simulator

    # ------------------------------------------------------------ progresso

    async def _ensure_progress(self, session: AsyncSession) -> None:
        await session.execute(
            insert(FlageloRegionProgress)
            .values(
                [
                    {
                        "server_id": self.server_id,
                        "region_id": region.region_id,
                        "current_points": 0,
                        "threshold": fl.THRESHOLD,
                        "cycle": 1,
                        "version": 0,
                    }
                    for region in fl.REGIONS
                ]
            )
            .on_conflict_do_nothing(index_elements=["server_id", "region_id"])
        )

    async def _lock_progress(self, session, region_ids: Sequence[str] | None = None):
        query = (
            select(FlageloRegionProgress)
            .where(FlageloRegionProgress.server_id == self.server_id)
            .order_by(FlageloRegionProgress.region_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        if region_ids is not None:
            query = query.where(FlageloRegionProgress.region_id.in_(sorted(region_ids)))
        return {row.region_id: row for row in (await session.scalars(query)).all()}

    async def apply_contributions(
        self, *, now: datetime | None = None, limit: int = 1000
    ) -> tuple[int, tuple[UUID, ...]]:
        """Aplicador serializado: soma as contribuições pendentes em ordem e faz o spawn.

        Contribuição de região congelada (Flagelo vivo, ou criada antes da morte que zerou a
        barra) fica registrada com ``counted_points = 0``.
        """
        now = _utc(now)
        async with self.sessions.begin() as session:
            await self._ensure_progress(session)
            progress = await self._lock_progress(session)
            rows = (
                await session.scalars(
                    select(FlageloContribution)
                    .where(
                        FlageloContribution.server_id == self.server_id,
                        FlageloContribution.applied_at.is_(None),
                    )
                    .order_by(FlageloContribution.seq)
                    .limit(limit)
                    .with_for_update(skip_locked=True)
                )
            ).all()
            for row in rows:
                bar = progress.get(row.region_id)
                if bar is None:
                    row.applied_at, row.counted_points = now, 0
                    continue
                frozen = bar.active_flagelo_id is not None or (
                    bar.last_defeated_at is not None and row.created_at < bar.last_defeated_at
                )
                new, added = fl.apply_points(bar.current_points, row.points, frozen=frozen)
                if added:
                    bar.current_points = new
                    bar.version += 1
                    bar.updated_at = now
                    if new >= bar.threshold and bar.threshold_reached_at is None:
                        bar.threshold_reached_at = now
                row.applied_at, row.counted_points, row.cycle = now, added, bar.cycle
            spawned = await self._spawn_if_due(session, progress, now)
            return len(rows), spawned

    async def _spawn_if_due(self, session, progress, now: datetime) -> tuple[UUID, ...]:
        """Zero ou um Flagelo ativo: a região que chegou a 500 primeiro desperta o seu.

        Duas regiões no limite ao mesmo tempo não criam dois Flagelos: o índice único parcial
        recusa o segundo, e a outra barra fica em 500/500 até o Flagelo atual morrer.
        """
        active = await session.scalar(
            select(FlageloEvent.id).where(
                FlageloEvent.server_id == self.server_id, FlageloEvent.status == "active"
            )
        )
        if active is not None:
            return ()
        waiting = sorted(
            (
                bar
                for bar in progress.values()
                if bar.active_flagelo_id is None
                and bar.threshold_reached_at is not None
                and bar.current_points >= bar.threshold
            ),
            key=lambda bar: (
                bar.threshold_reached_at,
                [r.region_id for r in fl.REGIONS].index(bar.region_id),
            ),
        )
        if not waiting:
            return ()
        bar = waiting[0]
        definition = fl.region(bar.region_id).flagelo
        event_id = uuid4()
        inserted = await session.execute(
            insert(FlageloEvent)
            .values(
                id=event_id,
                server_id=self.server_id,
                region_id=bar.region_id,
                flagelo_id=definition.flagelo_id,
                cycle=bar.cycle,
                status="active",
                spawned_at=now,
                base_hp=definition.hp,
                base_atq=definition.attack,
                base_def=definition.defense,
                base_agi=definition.agility,
                max_hp=definition.hp,
                attack=definition.attack,
                hp_current=definition.hp,
                abandonment_steps=0,
                hp_scaling_bonus=Decimal(0),
                atq_scaling_bonus=Decimal(0),
                last_zero_combat_at=now,
                enemy_state={},
                round_number=0,
                rankings={},
                version=0,
            )
            .on_conflict_do_nothing()
            .returning(FlageloEvent.id)
        )
        if inserted.first() is None:
            return ()
        bar.active_flagelo_id = event_id
        bar.version += 1
        bar.updated_at = now
        self._notice(session, "spawn", event_id, bar.region_id)
        return (event_id,)

    def _notice(self, session, kind: str, event_id: UUID, region_id: str) -> None:
        """Notificação única por ocorrência, na mesma transação do fato (Outbox)."""
        session.add(
            OutboxMessage(
                topic=NOTICE_TOPIC,
                dedup_key=f"flagelo:{kind}:{event_id}",
                aggregate_key=f"flagelo:{self.server_id}",
                payload={"kind": kind, "event_id": str(event_id), "region_id": region_id},
            )
        )

    # ------------------------------------------------------------ leitura

    async def active_event(self, session, *, lock: bool = False) -> FlageloEvent | None:
        query = select(FlageloEvent).where(
            FlageloEvent.server_id == self.server_id, FlageloEvent.status == "active"
        )
        if lock:
            query = query.with_for_update().execution_options(populate_existing=True)
        return await session.scalar(query)

    async def _character(self, session, actor: int, *, lock: bool = False) -> Character:
        query = select(Character).where(
            Character.telegram_id == actor, Character.server_id == self.server_id
        )
        character = await session.scalar(query.with_for_update() if lock else query)
        if character is None:
            raise FlageloError("no_character")
        return character

    async def _combatants(self, session, event_id: UUID) -> int:
        return int(
            await session.scalar(
                select(func.count())
                .select_from(FlageloParticipant)
                .where(
                    FlageloParticipant.flagelo_id == event_id,
                    FlageloParticipant.in_combat.is_(True),
                )
            )
            or 0
        )

    async def hub(self, actor: int, *, now: datetime | None = None) -> HubView:
        now = _utc(now)
        async with self.sessions.begin() as session:
            await self._ensure_progress(session)
        async with self.sessions() as session:
            character = await self._character(session, actor)
            rows = (
                await session.scalars(
                    select(FlageloRegionProgress).where(
                        FlageloRegionProgress.server_id == self.server_id
                    )
                )
            ).all()
            by_id = {row.region_id: row for row in rows}
            bars = tuple(
                RegionBar(
                    region.region_id,
                    region.emoji,
                    region.short_label,
                    by_id[region.region_id].current_points,
                    by_id[region.region_id].threshold,
                    fl.percent(by_id[region.region_id].current_points),
                    by_id[region.region_id].active_flagelo_id is not None,
                )
                for region in fl.REGIONS
            )
            event = await self.active_event(session)
            active = me = None
            if event is not None:
                count = await self._combatants(session, event.id)
                region = fl.region(event.region_id)
                active = ActiveFlagelo(
                    event.id,
                    event.region_id,
                    region.region,
                    region.flagelo.name,
                    event.hp_current,
                    event.max_hp,
                    max(0, int((now - event.spawned_at).total_seconds())),
                    count,
                    fl.PARTICIPANT_CAP,
                    event.abandonment_steps,
                    count > 0,
                )
                participant = await session.get(FlageloParticipant, (event.id, character.id))
                if participant is not None:
                    me = SelfState(
                        True,
                        participant.in_combat,
                        _seconds(participant.reentry_available_at, now),
                        participant.participation_points,
                        fl.is_eligible(_metrics(participant)),
                        _metrics(participant),
                    )
            last_rankings, last_name, last_reward, last_at = await self._last_rankings(
                session, character.id
            )
            return HubView(bars, active, me, last_rankings, last_name, last_reward, last_at)

    async def region_status(self, actor: int) -> RegionStatus | None:
        """Barra da Região onde o personagem está (``WorldState.region``). Só leitura."""
        async with self.sessions() as session:
            character = await self._character(session, actor)
            place = await session.scalar(
                select(WorldState.region).where(WorldState.character_id == character.id)
            )
            region = fl.REGIONS_BY_NAME.get(place or "")
            if region is None:
                return None
            row = await session.get(FlageloRegionProgress, (self.server_id, region.region_id))
            points = row.current_points if row is not None else 0
            event = await self.active_event(session)
            return RegionStatus(
                RegionBar(
                    region.region_id,
                    region.emoji,
                    region.short_label,
                    points,
                    fl.THRESHOLD,
                    fl.percent(points),
                    row is not None and row.active_flagelo_id is not None,
                ),
                # Só avisa na Região do próprio Flagelo, e só com ele vivo.
                event is not None and event.region_id == region.region_id,
            )

    async def ranking_history(self, page: int):
        """Um Flagelo por página (a última derrota de cada um), o mais recente primeiro.

        Devolve (linhas, nome do Flagelo, página, total de páginas, id do Flagelo).
        """
        async with self.sessions() as session:
            rows = await session.execute(
                select(FlageloEvent.id, FlageloEvent.flagelo_id)
                .where(
                    FlageloEvent.server_id == self.server_id,
                    FlageloEvent.status.in_(("defeated", "settled")),
                    FlageloEvent.rankings != {},
                )
                .order_by(FlageloEvent.defeated_at.desc(), FlageloEvent.id)
            )
            latest: dict[str, UUID] = {}
            for event_id, flagelo_id in rows:
                latest.setdefault(flagelo_id, event_id)
            if not latest:
                return (), None, 0, 1, None
            pages = len(latest)
            page = min(max(0, page), pages - 1)
            event = await session.get(FlageloEvent, list(latest.values())[page])
            lines = await self._board_lines(session, event)
            name = fl.region(event.region_id).flagelo.name
            return lines, name, page, pages, event.flagelo_id

    async def _board_lines(self, session, event: FlageloEvent) -> tuple[RankingLine, ...]:
        """Os 5 primeiros de cada categoria, recontados pelas medidas de quem participou.

        ``event.rankings`` guarda só o Top 3, que é o que dá recompensa.
        """
        participants = list(
            await session.scalars(
                select(FlageloParticipant).where(FlageloParticipant.flagelo_id == event.id)
            )
        )
        ranked = {
            category: _ranked(participants, category, fl.BOARD_SIZE)
            for category in fl.RANKING_CATEGORIES
        }
        ids = {entry.character_id for entries in ranked.values() for entry in entries}
        names = dict(
            (
                await session.execute(
                    select(Character.id, Character.name).where(Character.id.in_(ids))
                )
            ).all()
        )
        # O nome é o do momento da derrota, quando o Top 3 o guardou.
        for entries in event.rankings.values():
            for entry in entries:
                names[UUID(entry["character_id"])] = entry["name"]
        tags = await guild_tags_of(session, list(ids))
        classes = await character_classes_of(session, list(ids))
        return tuple(
            RankingLine(
                category,
                position,
                names.get(entry.character_id, ""),
                fl.ranking_metric(category, entry.metrics),
                tags.get(entry.character_id),
                classes.get(entry.character_id),
                entry.character_id,
            )
            for category, entries in ranked.items()
            for position, entry in enumerate(entries, start=1)
        )

    async def _last_rankings(self, session, character_id: UUID | None = None):
        event = await session.scalar(
            select(FlageloEvent)
            .where(
                FlageloEvent.server_id == self.server_id,
                FlageloEvent.status.in_(("defeated", "settled")),
            )
            .order_by(FlageloEvent.defeated_at.desc())
            .limit(1)
        )
        if event is None:
            return (), None, None, None
        reward = None
        if character_id is not None:
            mine = await session.get(FlageloParticipant, (event.id, character_id))
            if mine is not None and mine.settled_at is not None and mine.eligible:
                reward = dict(mine.reward or {})
        lines = await self._ranking_lines(session, event)
        return lines, fl.region(event.region_id).flagelo.name, reward, event.defeated_at

    @staticmethod
    async def _ranking_lines(session, event: FlageloEvent) -> tuple[RankingLine, ...]:
        # Clã atual de cada participante do ranking (o nome é o do momento da derrota).
        ranked_ids = [
            UUID(entry["character_id"])
            for category in fl.RANKING_CATEGORIES
            for entry in event.rankings.get(category, ())
            if entry.get("character_id")
        ]
        tags = await guild_tags_of(session, ranked_ids)
        classes = await character_classes_of(session, ranked_ids)
        lines = []
        for category in fl.RANKING_CATEGORIES:
            for entry in event.rankings.get(category, ()):
                entry_id = entry.get("character_id")
                lines.append(
                    RankingLine(
                        category,
                        int(entry["position"]),
                        entry["name"],
                        entry["value"],
                        tags.get(UUID(entry_id)) if entry_id else None,
                        classes.get(UUID(entry_id)) if entry_id else None,
                        UUID(entry_id) if entry_id else None,
                    )
                )
        return tuple(lines)

    # ------------------------------------------------------------ entrada e saída

    async def enter(self, actor: int, *, now: datetime | None = None) -> UUID:
        """Entra (ou reentra) no combate do Flagelo ativo. Capacidade 200.

        A primeira entrada custa 1 Vigor (nunca bloqueia por falta dele). Sem rodada aberta,
        ela abre na hora (como no Véu), sem esperar o tick de 2 s; com rodada aberta, quem
        entra age nela.
        """
        now = _utc(now)
        # Rodada vencida que o job de 2 s ainda não fechou: fecha antes, para quem entra agir
        # na próxima (aberta logo abaixo) em vez de ficar preso numa janela que já acabou.
        for round_id in await self.due_rounds(now):
            await self.resolve_round(round_id, now=now)
        event_id = await self._enter(actor, now)
        await self.open_round(now=now)
        return event_id

    async def fighting(self, actor: int) -> bool:
        """O jogador já está no combate do Flagelo ativo? (reabrir a tela não puxa o Grupo)."""
        async with self.sessions() as session:
            event = await self.active_event(session)
            if event is None:
                return False
            character = await self._character(session, actor)
            participant = await session.get(FlageloParticipant, (event.id, character.id))
            return participant is not None and participant.in_combat

    async def _enter(self, actor: int, now: datetime) -> UUID:
        async with self.sessions.begin() as session:
            event = await self.active_event(session, lock=True)
            if event is None:
                raise FlageloError("no_flagelo")
            # Trava do personagem primeiro: é a mesma trava das mutações de Configuração
            # (``combat_configuration_guard``), então entrada e troca de equipamento se
            # serializam e nenhuma escapa do lock.
            character = await self._character(session, actor, lock=True)
            participant = await session.scalar(
                select(FlageloParticipant)
                .where(
                    FlageloParticipant.flagelo_id == event.id,
                    FlageloParticipant.character_id == character.id,
                )
                .with_for_update()
            )
            if participant is not None and participant.in_combat:
                return event.id
            blocker = await find_combat_configuration_blocker(session, character.id)
            if blocker is not None:
                # Outra atividade autoritativa já detém a Configuração (Caçada, Masmorra...).
                raise FlageloError("busy")
            if (
                participant is not None
                and participant.reentry_available_at is not None
                and now < participant.reentry_available_at
            ):
                raise FlageloError(
                    "reentry_wait", _wait_seconds(participant.reentry_available_at, now)
                )
            if await self._combatants(session, event.id) >= fl.PARTICIPANT_CAP:
                raise FlageloError("full")
            if participant is None:
                # Primeira entrada neste Flagelo custa 1 Vigor; falta de Vigor não bloqueia.
                await reconcile_character_vigor(session, character)
                spend_action_vigor(character)
                participant = FlageloParticipant(
                    flagelo_id=event.id,
                    character_id=character.id,
                    joined_at=now,
                    effective_damage=0,
                    effective_healing=0,
                    barrier_absorbed=0,
                    defender_prevented_damage=0,
                    meaningful_effects=0,
                    participation_points=0,
                    first_metric_timestamps={},
                    combat_state={},
                    reward={},
                )
                session.add(participant)
            elif participant.hp is not None and participant.hp <= 0:
                # Reentrada depois de derrota volta com a vida cheia (regra do Evento
                # existente); a vida do Flagelo e o escalonamento não mudam.
                participant.hp = None
                participant.combat_state = {}
            participant.in_combat = True
            participant.combat_entered_at = now
            # Decisão do autor (2026-12-11): quem entra no meio de uma rodada aberta age nela.
            # Só espera a próxima se a rodada atual já fechou.
            open_number = await session.scalar(
                select(FlageloRound.round_number).where(
                    FlageloRound.flagelo_id == event.id, FlageloRound.state == OPEN
                )
            )
            participant.acts_from_round = (
                open_number if open_number is not None else event.round_number + 1
            )
            participant.idle_rounds = 0
            participant.left_at = None
            # Snapshot autoritativo da entrada: atributos do Flagelo e a Configuração de
            # Combate travada. Reentrada grava um novo.
            participant.entry_snapshot = {
                **_boss_snapshot(event),
                "configuration": await _configuration_snapshot(session, character),
            }
            event.last_zero_combat_at = None
            event.version += 1
            session.add(
                GameActivity(
                    character_id=character.id,
                    content_id=ACTIVITY_CONTENT,
                    status="active",
                    state_version=0,
                    ruleset_version=fl.RULESET,
                    last_valid_action_at=now,
                )
            )
            await session.flush()
            return event.id

    @staticmethod
    async def _release_activities(session, character_ids: Sequence[UUID] | None = None) -> None:
        """Encerra a ``GameActivity`` do combate no Flagelo (saída, derrota, inatividade ou
        morte do Flagelo). Idempotente: sem linha ativa não faz nada."""
        statement = (
            update(GameActivity)
            .where(GameActivity.content_id == ACTIVITY_CONTENT, GameActivity.status == "active")
            .values(status="completed")
        )
        if character_ids is not None:
            if not character_ids:
                return
            statement = statement.where(GameActivity.character_id.in_(list(character_ids)))
        await session.execute(statement)

    async def _release_orphans(self, session) -> int:
        """Rede de segurança do restart: nenhuma linha ativa sem ``in_combat`` correspondente."""
        in_combat = (
            select(FlageloParticipant.character_id)
            .where(FlageloParticipant.in_combat.is_(True))
            .scalar_subquery()
        )
        result = await session.execute(
            update(GameActivity)
            .where(
                GameActivity.content_id == ACTIVITY_CONTENT,
                GameActivity.status == "active",
                GameActivity.character_id.not_in(in_combat),
            )
            .values(status="completed")
        )
        return int(result.rowcount or 0)

    async def leave(self, actor: int, *, now: datetime | None = None) -> None:
        now = _utc(now)
        async with self.sessions.begin() as session:
            event = await self.active_event(session, lock=True)
            if event is None:
                raise FlageloError("no_flagelo")
            character = await self._character(session, actor)
            participant = await session.get(
                FlageloParticipant, (event.id, character.id), with_for_update=True
            )
            if participant is None or not participant.in_combat:
                return
            await self._refund_open_consumable(session, event, character.id)
            self._exit(participant, now)
            await self._release_activities(session, [character.id])
            # A luta deste jogador acabou: o cinto se enche, como na derrota.
            await refill_belts(session, (character.id,))
            await session.flush()
            await self._mark_idle_if_empty(session, event, now)

    @staticmethod
    def _exit(
        participant: FlageloParticipant,
        now: datetime,
        *,
        defeated: bool = False,
        idle: bool = False,
    ):
        participant.in_combat = False
        # Quem saiu por inatividade guarda a contagem: é o que a tela de saída lê.
        participant.idle_rounds = fl.INACTIVE_ROUNDS if idle else 0
        participant.reentry_available_at = now + fl.REENTRY_DELAY
        if defeated:
            participant.defeated_at = now
            participant.hp = Decimal(0)
        else:
            participant.left_at = now

    async def _mark_idle_if_empty(self, session, event: FlageloEvent, now: datetime) -> None:
        if event.status == "active" and await self._combatants(session, event.id) == 0:
            if event.last_zero_combat_at is None:
                event.last_zero_combat_at = now
                event.version += 1

    # ------------------------------------------------------------ ações

    async def register_action(
        self,
        actor: int,
        round_number: int,
        action_type: str,
        *,
        art_slot: int | None = None,
        target_ref: str | None = None,
        now: datetime | None = None,
    ) -> bool:
        """Registra a ação da oportunidade. Repetir a mesma ação é idempotente (``False``)."""
        now = _utc(now)
        if action_type not in ACTION_TYPES:
            raise FlageloError("invalid_action")
        if (action_type == "art") != (art_slot is not None) or (
            art_slot is not None and not 1 <= art_slot <= 3
        ):
            raise FlageloError("invalid_action")
        if target_ref is not None and len(target_ref) > 64:
            raise FlageloError("invalid_action")
        resolve_now: UUID | None = None
        async with self.sessions.begin() as session:
            event = await self.active_event(session, lock=True)
            if event is None:
                raise FlageloError("no_flagelo")
            round_ = await session.scalar(
                select(FlageloRound)
                .where(
                    FlageloRound.flagelo_id == event.id,
                    FlageloRound.round_number == round_number,
                )
                .with_for_update()
            )
            if round_ is None or round_.state != OPEN or now > round_.decision_deadline:
                raise FlageloError("window_closed")
            character = await self._character(session, actor)
            participant = await session.get(
                FlageloParticipant, (event.id, character.id), with_for_update=True
            )
            if participant is None or not participant.in_combat:
                raise FlageloError("not_in_combat")
            if round_number < participant.acts_from_round:
                raise FlageloError("waiting_next_round")
            action_id = uuid5(NAMESPACE_URL, f"flagelo:{round_.id}:{character.id}")
            existing = await session.get(FlageloAction, action_id)
            flask_only = existing is not None and existing.action_type == "consumable"
            if existing is not None and action_type == "consumable":
                # O frasco não gasta o turno: vale antes ou depois da ação, um por rodada.
                used = existing.target_ref if flask_only else existing.flask_id
                if used == target_ref:
                    return False
                if used is not None:
                    raise FlageloError("consumable_cooldown")
                await self._spend_consumable(
                    session, event, round_, character, participant, target_ref
                )
                existing.flask_id = target_ref
                return True
            same = (action_type, art_slot, target_ref)
            if existing is not None and not flask_only:
                if (existing.action_type, existing.art_slot, existing.target_ref) == same:
                    return False
            if action_type in {"art", "defend"}:
                recharge = await self._recharge(
                    session, event, character, participant, round_number
                )
                wait = recharge.get(action_key(action_type, art_slot), 0)
                if wait:
                    raise FlageloError("recharging", wait)
            if action_type == "consumable":
                await self._spend_consumable(
                    session, event, round_, character, participant, target_ref
                )
            if flask_only:
                existing.flask_id = existing.target_ref
            if existing is not None:
                # Troca de ação: vale a última escolha enquanto o turno está aberto.
                existing.action_type = action_type
                existing.art_slot = art_slot
                existing.target_ref = target_ref
                existing.registered_at = now
            else:
                session.add(
                    FlageloAction(
                        id=action_id,
                        round_id=round_.id,
                        character_id=character.id,
                        action_type=action_type,
                        art_slot=art_slot,
                        target_ref=target_ref,
                        registered_at=now,
                    )
                )
            await session.flush()
            if await self._everyone_acted(session, event, round_):
                # Todos agiram: a rodada fecha já, sem esperar os 30 s.
                round_.decision_deadline = now
                resolve_now = round_.id
        if resolve_now is not None:
            await self.resolve_round(resolve_now, now=now)
            # O próximo turno abre na hora, sem esperar o job de 2 s.
            await self.open_round(now=now)
        return True

    @staticmethod
    async def _recharge(
        session, event, character, participant, round_number: int
    ) -> dict[str, int]:
        """Recarga na rodada ``round_number`` (regra em ``battle_recharge``).

        Lê as ações da entrada atual: sair e voltar começa com tudo pronto.
        """
        blocked = await blocked_turns(session, character)
        used = (
            select(
                FlageloAction.id,
                FlageloAction.action_type,
                FlageloAction.art_slot,
                FlageloRound.round_number,
            )
            .join(FlageloRound, FlageloRound.id == FlageloAction.round_id)
            .where(
                FlageloRound.flagelo_id == event.id,
                FlageloRound.round_number < round_number,
                FlageloRound.round_number >= round_number - max(blocked.values()),
                FlageloAction.character_id == character.id,
                or_(
                    FlageloAction.action_type.in_(("art", "defend")),
                    FlageloAction.id.in_(tuple(hastened_actions(participant))),
                ),
            )
        )
        if participant.combat_entered_at is not None:
            used = used.where(FlageloAction.registered_at >= participant.combat_entered_at)
        rows = (await session.execute(used)).all()
        return recharge_from_rows(participant, blocked, rows, round_number)

    @staticmethod
    async def _spend_consumable(
        session, event, round_, character, participant, item_id: str | None
    ) -> None:
        """Valida e gasta 1 unidade do Consumível ao registrar a ação.

        Regras reaproveitadas do motor: o item precisa ser de combate PvE, a Cura só vale com
        vida faltando e vale a recarga CD2 (não pode na oportunidade seguinte ao uso).
        """
        item = cons.definition(item_id or "")
        if (
            item is None
            or item.use_context is not cons.UseContext.COMBAT_PVE
            or item.family not in CONSUMABLE_FAMILIES
        ):
            raise FlageloError("invalid_action")
        used_before = await session.scalar(
            select(FlageloAction.id)
            .join(FlageloRound, FlageloRound.id == FlageloAction.round_id)
            .where(
                FlageloRound.flagelo_id == event.id,
                FlageloRound.round_number == round_.round_number - 1,
                FlageloAction.character_id == character.id,
                or_(
                    FlageloAction.action_type == "consumable",
                    FlageloAction.flask_id.is_not(None),
                ),
            )
        )
        if used_before is not None:
            raise FlageloError("consumable_cooldown")
        if item.family is cons.ConsumableFamily.HEALING and (
            participant.hp is None or participant.hp >= character.max_hp
        ):
            raise FlageloError("consumable_useless")
        if item.has(cons.ConsumableFamily.LAST_BREATH) and (
            participant.hp is None
            or participant.hp >= character.max_hp * cons.LAST_BREATH_BELOW
        ):
            raise FlageloError("consumable_useless")
        if not _has_consumable_target(item, event, participant):
            raise FlageloError("consumable_no_target")
        stack = await session.scalar(
            select(ConsumableStack)
            .where(
                ConsumableStack.character_id == character.id,
                ConsumableStack.consumable_id == item.id,
                ConsumableStack.belt_quantity > 0,
            )
            .with_for_update()
        )
        if stack is None:
            raise FlageloError("no_consumable")
        stack.belt_quantity -= 1

    @staticmethod
    async def _refund_open_consumable(session, event, character_id: UUID) -> None:
        """Sair antes de a rodada fechar devolve o Consumível ainda não usado."""
        row = await session.execute(
            select(FlageloAction, FlageloRound.id)
            .join(FlageloRound, FlageloRound.id == FlageloAction.round_id)
            .where(
                FlageloRound.flagelo_id == event.id,
                FlageloRound.state == OPEN,
                FlageloAction.character_id == character_id,
                or_(
                    FlageloAction.action_type == "consumable",
                    FlageloAction.flask_id.is_not(None),
                ),
            )
            .with_for_update(of=FlageloAction)
        )
        found = row.first()
        if found is None:
            return
        action = found[0]
        flask = action.target_ref if action.action_type == "consumable" else action.flask_id
        await give_back(session, character_id, flask)
        await session.delete(action)

    @staticmethod
    async def _everyone_acted(session, event, round_) -> bool:
        """Todos os combatentes que agem nesta rodada já registraram ação."""
        acting = set(
            (
                await session.scalars(
                    select(FlageloParticipant.character_id).where(
                        FlageloParticipant.flagelo_id == event.id,
                        FlageloParticipant.in_combat.is_(True),
                        FlageloParticipant.acts_from_round <= round_.round_number,
                    )
                )
            ).all()
        )
        acted = set(
            (
                await session.scalars(
                    select(FlageloAction.character_id).where(
                        FlageloAction.round_id == round_.id,
                        FlageloAction.action_type != "consumable",
                    )
                )
            ).all()
        )
        return bool(acting) and acting <= acted

    # ------------------------------------------------------------ rodadas

    async def open_round(self, *, now: datetime | None = None) -> FlageloRound | None:
        """Abre a próxima oportunidade se há combatentes e nenhuma rodada aberta.

        A IA escolhe a ação do Flagelo na abertura (a Preparada é anunciada durante a janela,
        como no Véu/motor: uma janela de resposta antes do golpe).
        """
        now = _utc(now)
        async with self.sessions.begin() as session:
            event = await self.active_event(session, lock=True)
            if event is None:
                return None
            unresolved = await session.scalar(
                select(FlageloRound).where(
                    FlageloRound.flagelo_id == event.id, FlageloRound.state != RESOLVED
                )
            )
            if unresolved is not None:
                return None
            present = list(
                (
                    await session.scalars(
                        select(FlageloParticipant.character_id).where(
                            FlageloParticipant.flagelo_id == event.id,
                            FlageloParticipant.in_combat.is_(True),
                        )
                    )
                ).all()
            )
            if not present:
                return None
            number = event.round_number + 1
            state = event.enemy_state or {}
            chosen = fl.choose_action(
                event.flagelo_id,
                cooldowns={k: int(v) for k, v in state.get("cooldowns", {}).items()},
                uses={k: int(v) for k, v in state.get("uses", {}).items()},
                hp=Decimal(event.hp_current),
                max_hp=Decimal(event.max_hp),
            )
            seed = fl.seed_for(str(event.id), number)
            targets = fl.choose_targets(chosen, present, seed)
            round_ = FlageloRound(
                flagelo_id=event.id,
                round_number=number,
                state=OPEN,
                opened_at=now,
                decision_deadline=now + fl.DECISION_WINDOW,
                boss_snapshot=_boss_snapshot(event),
                decision={
                    "action_key": chosen.key,
                    "targets": [str(target) for target in targets],
                    "telegraph": chosen.prepared,
                    "seed": seed,
                },
                result={},
            )
            session.add(round_)
            event.round_number = number
            event.version += 1
            await session.flush()
            return round_

    async def due_rounds(self, now: datetime) -> list[UUID]:
        async with self.sessions() as session:
            rows = await session.scalars(
                select(FlageloRound.id)
                .join(FlageloEvent, FlageloEvent.id == FlageloRound.flagelo_id)
                .where(
                    FlageloEvent.server_id == self.server_id,
                    FlageloRound.state != RESOLVED,
                    FlageloRound.decision_deadline <= now,
                )
                .order_by(FlageloRound.round_number)
            )
            return list(rows.all())

    async def resolve_round(self, round_id: UUID, *, now: datetime | None = None) -> bool:
        """Resolve a oportunidade uma única vez. ``True`` se resolveu agora."""
        now = _utc(now)
        fallen: list[UUID] = []
        async with self.sessions.begin() as session:
            probe = await session.get(FlageloRound, round_id)
            if probe is None:
                return False
            event_probe = await session.get(FlageloEvent, probe.flagelo_id)
            if event_probe is None or event_probe.server_id != self.server_id:
                return False
            progress = await self._lock_progress(session, [event_probe.region_id])
            event = await session.scalar(
                select(FlageloEvent)
                .where(FlageloEvent.id == probe.flagelo_id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
            round_ = await session.scalar(
                select(FlageloRound)
                .where(FlageloRound.id == round_id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
            if round_.state == RESOLVED:
                return False
            if round_.state == OPEN and now < round_.decision_deadline:
                raise FlageloError("window_open")
            round_.state = RESOLVING
            if event.status != "active":
                # Morte já registrada (callback antigo): fecha sem combate.
                round_.state, round_.resolved_at = RESOLVED, now
                return True
            history = await self._resolve_combat(session, event, round_, now)
            round_.result = {"history": history}
            round_.state, round_.resolved_at = RESOLVED, now
            if event.hp_current <= 0:
                await self._defeat(session, event, progress[event.region_id], now)
            else:
                await session.flush()
                await self._mark_idle_if_empty(session, event, now)
                fallen = list(
                    await session.scalars(
                        select(FlageloParticipant.character_id).where(
                            FlageloParticipant.flagelo_id == event.id,
                            FlageloParticipant.defeated_at == now,
                        )
                    )
                )
            scope_id, source = event.flagelo_id, f"flagelo:{event.id}"
        await drop_event_xp(self.sessions, fallen, SCOPE_FLAGELO, scope_id, source)
        return True

    async def _resolve_combat(self, session, event, round_, now: datetime) -> list[dict]:
        definition = fl.FLAGELOS_BY_ID[event.flagelo_id].flagelo
        snapshot = round_.boss_snapshot
        stats = CombatStats(
            Decimal(snapshot["max_hp"]),
            Decimal(snapshot["attack"]),
            Decimal(snapshot["defense"]),
            Decimal(snapshot["agility"]),
        )
        state = dict(event.enemy_state or {})
        boss = BossEffects.from_data(state.get("player_effects"))
        code = event.flagelo_id
        unit = vc.EnemyUnit.from_data(
            code,
            {
                **state.get("unit", {}),
                "hp": str(event.hp_current),
                "max_hp": str(snapshot["max_hp"]),
                # ATQ/DEF com os efeitos que jogadores aplicaram (``Fighter.stat`` do motor).
                "attack": str(boss.stat(stats, "attack")),
                "defense": str(snapshot["defense"]),
                "agility": str(snapshot["agility"]),
            },
        )
        participants = list(
            (
                await session.scalars(
                    select(FlageloParticipant)
                    .where(
                        FlageloParticipant.flagelo_id == event.id,
                        FlageloParticipant.in_combat.is_(True),
                    )
                    .order_by(FlageloParticipant.character_id)
                    .with_for_update()
                )
            ).all()
        )
        acting = [p for p in participants if round_.round_number >= p.acts_from_round]
        actions = list(
            (
                await session.scalars(
                    select(FlageloAction).where(FlageloAction.round_id == round_.id)
                )
            ).all()
        )
        acting_ids = {p.character_id for p in acting}
        actions = [action for action in actions if action.character_id in acting_ids]
        await self._record_observations(session, definition, {a.character_id for a in actions})
        decisions = self._decisions(event, round_, unit, participants)
        enemies = {code: unit}
        players: dict[UUID, vc.PlayerUnit] = {}
        intents: list[vc.PlayerIntent] = []
        simulator = None
        if self.simulator is not None and participants:
            simulator = self.simulator(definition.level, boss)
            inputs = await simulator.prepare(
                session, participants, actions, enemies, f"{event.id}|{round_.round_number}"
            )
            players, intents = inputs.players, inputs.intents
        outcome = vc.resolve_batch(
            enemies,
            players,
            intents,
            decisions,
            kit=fl.kit,
            level=definition.level,
            # Esquiva global (espec. final §3): semente da ocorrência e da rodada.
            evasion_seed=f"{event.id}|{round_.round_number}",
        )
        # Efeitos de jogadores no Flagelo: ticks dos DoTs carregados, envelhecimento e os novos.
        merged = simulator.merged() if isinstance(simulator, FlageloRoundSimulator) else boss
        next_boss, ticks = next_boss_state(boss, merged, boss.stat(stats, "defense"))
        dot_credit: dict[UUID, int] = {}
        for source, damage, dot_kind in ticks:
            effective = int(min(Decimal(damage), max(unit.hp, Decimal(0))))
            if effective <= 0:
                continue
            unit.hp -= effective
            try:
                credited = UUID(source)
            except ValueError:
                continue
            dot_credit[credited] = dot_credit.get(credited, 0) + effective
            outcome.history.append(
                {"kind": "boss_dot", "amount": effective, "dot": dot_kind, "source": source}
            )
        event.hp_current = max(0, int(unit.hp))
        state["unit"] = {
            key: value
            for key, value in unit.to_data().items()
            if key not in {"hp", "max_hp", "attack", "defense", "agility"}
        }
        state["cooldowns"] = dict(unit.cooldowns)
        state["uses"] = dict(unit.uses)
        state["player_effects"] = next_boss.to_data()
        event.enemy_state = state
        event.version += 1
        # Quem podia agir e não agiu perde a oportunidade (linha própria no Histórico).
        acted_ids = {action.character_id for action in actions}
        outcome.history.extend(
            {"kind": "player_idle", "character": str(p.character_id)}
            for p in acting
            if p.character_id not in acted_ids
        )
        # O DoT continua valendo depois que o aplicador saiu ou morreu: o dano efetivo do tick é
        # creditado a quem aplicou (identidade vinda do motor em ``BossDot.source_character``).
        present_ids = {p.character_id for p in participants}
        absent = sorted(set(dot_credit) - present_ids, key=str)
        departed = []
        if absent:
            departed = list(
                (
                    await session.scalars(
                        select(FlageloParticipant)
                        .where(
                            FlageloParticipant.flagelo_id == event.id,
                            FlageloParticipant.character_id.in_(absent),
                        )
                        .order_by(FlageloParticipant.character_id)
                        .with_for_update()
                    )
                ).all()
            )
        self._credit([*participants, *departed], actions, outcome, intents, dot_credit, now)
        await session.flush()
        fighters = await session.scalar(
            select(func.count())
            .select_from(FlageloParticipant)
            .where(
                FlageloParticipant.flagelo_id == event.id,
                FlageloParticipant.effective_damage > 0,
            )
        )
        _scale_to_fighters(event, int(fighters or 0))
        released: list[UUID] = []
        for participant in participants:
            player = players.get(participant.character_id)
            if player is not None:
                participant.hp = player.hp
                # HP Máximo do motor (com equipamento), para a tela mostrar a barra certa.
                participant.combat_state = {
                    **player.state_data(),
                    "max_hp": str(player.max_hp),
                }
            if participant.character_id in outcome.defeated_players or (
                player is not None and player.hp <= 0
            ):
                self._exit(participant, now, defeated=True)
                released.append(participant.character_id)
                continue
            if participant in acting:
                if any(a.character_id == participant.character_id for a in actions):
                    participant.idle_rounds = 0
                else:
                    participant.idle_rounds += 1
                    if participant.idle_rounds >= fl.INACTIVE_ROUNDS:
                        self._exit(participant, now, idle=True)
                        released.append(participant.character_id)
        await self._release_activities(session, released)
        await refill_belts(
            session, [p.character_id for p in participants if not p.in_combat]
        )
        return outcome.history

    @staticmethod
    def _decisions(event, round_, unit, participants) -> list[vc.EnemyDecisionData]:
        """A ação comprometida na abertura; recalcula alvo/ação se o estado mudou."""
        decision = round_.decision or {}
        key = decision.get("action_key")
        if not key:
            return []
        present = sorted(p.character_id for p in participants)
        chosen = fl.action(event.flagelo_id, key)
        skipped: list[str] = []
        while True:
            executable = not (chosen.kind is ActionKind.HEAL and unit.hp >= unit.max_hp)
            if executable:
                break
            skipped.append(chosen.key)
            chosen = fl.choose_action(
                event.flagelo_id,
                cooldowns=unit.cooldowns,
                uses=unit.uses,
                hp=unit.hp,
                max_hp=unit.max_hp,
                skip=skipped,
            )
        targets = [UUID(value) for value in decision.get("targets", ()) if UUID(value) in present]
        if chosen.key != key or (
            not targets
            and chosen.kind
            not in (
                ActionKind.SELF_BUFF,
                ActionKind.HEAL,
                ActionKind.BARRIER,
            )
        ):
            targets = list(fl.choose_targets(chosen, present, int(decision.get("seed", 0))))
        return [vc.EnemyDecisionData(event.flagelo_id, chosen.key, tuple(targets), chosen.prepared)]

    @staticmethod
    def _credit(participants, actions, outcome, intents, dot_credit, now: datetime) -> None:
        """Métricas reais do motor/lote: dano efetivo, cura efetiva, Barreira absorvida, dano
        prevenido pelo Defender e aplicação significativa de efeito (§12, §13)."""
        by_id = {p.character_id: p for p in participants}
        effects: dict[UUID, int] = {}
        for intent in intents:
            if intent.effect_applied:
                effects[intent.character_id] = effects.get(intent.character_id, 0) + 1
            if any(result.kind == "protection" for result in intent.support):
                effects[intent.character_id] = effects.get(intent.character_id, 0) + 1
        stamp = now.isoformat()
        for character_id, participant in by_id.items():
            before = {
                category: fl.ranking_metric(category, _metrics(participant))
                for category in fl.RANKING_CATEGORIES
            }
            participant.effective_damage += outcome.damage_by_character.get(
                character_id, 0
            ) + dot_credit.get(character_id, 0)
            participant.effective_healing += outcome.heal_by_character.get(character_id, 0)
            participant.barrier_absorbed += outcome.barrier_absorbed_for.get(character_id, 0)
            participant.defender_prevented_damage += outcome.prevented_by_character.get(
                character_id, 0
            )
            participant.meaningful_effects += effects.get(character_id, 0)
            metrics = _metrics(participant)
            participant.participation_points = fl.participation_points(metrics)
            stamps = dict(participant.first_metric_timestamps or {})
            for category in fl.RANKING_CATEGORIES:
                if fl.ranking_metric(category, metrics) > before[category]:
                    stamps[category] = stamp
            participant.first_metric_timestamps = stamps
        # Dano de DoT de quem já saiu do combate também é efetivo: quem saiu é carregado por
        # ``_resolve_combat`` e creditado aqui; só um aplicador sem linha no evento fica de fora.
        missing = set(dot_credit) - set(by_id)
        if missing:
            outcome.history.append({"kind": "dot_credit_unassigned", "count": len(missing)})

    async def _record_observations(self, session, definition, character_ids: set[UUID]):
        """Primeira observação no Bestiário quando o personagem age validamente (como o Véu)."""
        if not character_ids:
            return
        known = set(
            (
                await session.scalars(
                    select(BestiaryEntry.character_id).where(
                        BestiaryEntry.character_id.in_(character_ids),
                        BestiaryEntry.creature_id == definition.bestiary_key,
                    )
                )
            ).all()
        )
        recorder = BestiaryRecorder()
        for character_id in sorted(character_ids - known, key=str):
            await recorder.record(session, character_id, definition.bestiary_key)

    # ------------------------------------------------------------ morte

    async def _defeat(self, session, event, bar, now: datetime) -> None:
        """Morte registrada uma vez: congela o resultado, calcula ranking e o sorteio do
        equipamento, zera a barra da região e abre o novo ciclo, na mesma transação."""
        if event.status != "active":
            return
        participants = list(
            (
                await session.scalars(
                    select(FlageloParticipant)
                    .where(FlageloParticipant.flagelo_id == event.id)
                    .order_by(FlageloParticipant.character_id)
                    .with_for_update()
                )
            ).all()
        )
        fighting = [p.character_id for p in participants if p.in_combat]
        for participant in participants:
            if participant.in_combat:
                participant.in_combat = False
        await self._release_activities(session, [p.character_id for p in participants])
        await refill_belts(session, fighting)
        eligible = [p for p in participants if fl.is_eligible(_metrics(p))]
        names = {
            row.id: row.name
            for row in (
                await session.scalars(
                    select(Character).where(
                        Character.id.in_([p.character_id for p in participants])
                    )
                )
            ).all()
        }
        rankings = {}
        for category in fl.RANKING_CATEGORIES:
            rankings[category] = [
                {
                    "position": index,
                    "character_id": str(entry.character_id),
                    "name": names.get(entry.character_id, ""),
                    "value": fl.ranking_metric(category, entry.metrics),
                }
                for index, entry in enumerate(_ranked(participants, category), start=1)
            ]
        event.status = "defeated"
        event.hp_current = 0
        event.defeated_at = now
        event.lifetime_seconds = max(0, int((now - event.spawned_at).total_seconds()))
        event.rankings = rankings
        # A peça é sorteada por participante (autor, 2026-12-31): não há mais um vencedor.
        event.equipment_status = "rolled" if eligible else None
        event.last_zero_combat_at = None
        event.version += 1
        bar.current_points = 0
        bar.active_flagelo_id = None
        bar.threshold_reached_at = None
        bar.last_defeated_at = now
        bar.cycle += 1
        bar.version += 1
        bar.updated_at = now
        self._notice(session, "defeat", event.id, event.region_id)

    # ------------------------------------------------------------ liquidação

    async def settle(self, event_id: UUID, *, now: datetime | None = None) -> int:
        """Paga cada participante uma única vez; restart retoma de onde parou."""
        now = _utc(now)
        async with self.sessions() as session:
            event = await session.get(FlageloEvent, event_id)
            if event is None or event.status != "defeated":
                return 0
            ids = list(
                (
                    await session.scalars(
                        select(FlageloParticipant.character_id)
                        .where(
                            FlageloParticipant.flagelo_id == event_id,
                            FlageloParticipant.settled_at.is_(None),
                        )
                        .order_by(FlageloParticipant.character_id)
                    )
                ).all()
            )
        paid = 0
        for character_id in ids:
            paid += await self._settle_one(event_id, character_id, now)
        async with self.sessions.begin() as session:
            event = await session.scalar(
                select(FlageloEvent).where(FlageloEvent.id == event_id).with_for_update()
            )
            pending = await session.scalar(
                select(func.count())
                .select_from(FlageloParticipant)
                .where(
                    FlageloParticipant.flagelo_id == event_id,
                    FlageloParticipant.settled_at.is_(None),
                )
            )
            if event.status == "defeated" and not pending:
                event.status = "settled"
                event.settled_at = now
                event.version += 1
        return paid

    async def _grant_once(
        self, session, event, character, reward_type: str, status: str, payload: dict
    ) -> bool:
        result = await session.execute(
            insert(FlageloRewardSettlement)
            .values(
                flagelo_id=event.id,
                character_id=character.id,
                reward_type=reward_type,
                settlement_key=f"flagelo:{event.id.hex}:{character.id.hex}:{reward_type}",
                status=status,
                payload=payload,
            )
            .on_conflict_do_nothing()
            .returning(FlageloRewardSettlement.reward_type)
        )
        return result.first() is not None

    async def _settle_one(self, event_id: UUID, character_id: UUID, now: datetime) -> int:
        async with self.sessions.begin() as session:
            character = await session.scalar(
                select(Character).where(Character.id == character_id).with_for_update()
            )
            participant = await session.scalar(
                select(FlageloParticipant)
                .where(
                    FlageloParticipant.flagelo_id == event_id,
                    FlageloParticipant.character_id == character_id,
                )
                .with_for_update()
            )
            if character is None or participant is None or participant.settled_at is not None:
                return 0
            event = await session.get(FlageloEvent, event_id)
            region = fl.region(event.region_id)
            definition = region.flagelo
            eligible = fl.is_eligible(_metrics(participant))
            reward: dict = {"items": []}
            paid = False
            if eligible:
                recovered = recover_fallen_xp(character, SCOPE_FLAGELO, event.flagelo_id)
                if recovered:
                    reward["recovered_xp"] = recovered
                key = f"flagelo:{event.id.hex}:{character.id.hex}"
                if await self._grant_once(session, event, character, "base", "granted", {}):
                    paid = True
                    await reconcile_character_vigor(session, character)
                    short = vigor_short(character)
                    granted = await grant_bundle(
                        session,
                        character,
                        fl.reward_bundle(region.reference_level),
                        f"{key}:base",
                        region=region.region,
                        penalized=short,
                    )
                    xp = vigor_xp(fl.reward_xp(level_xp(region.reference_level)), short)
                    character.xp += xp
                    await self._fragment(
                        session, character, definition, fl.REWARD_FLAGELO_FRAGMENTS, f"{key}:base"
                    )
                    reward["crowns"] = granted.crowns
                    reward["xp"] = xp
                    honor = await grant_to_members(
                        session,
                        [character.id],
                        HonorSource.FLAGELO,
                        event.id.hex,
                        FLAGELO_HONOR,
                        now,
                    )
                    if character.id in honor:
                        reward["honor"] = honor[character.id].amount
                    reward["items"].extend(
                        {"name": item.name, "quantity": item.quantity} for item in granted.items
                    )
                    reward["items"].append(
                        {"name": definition.fragment_name, "quantity": fl.REWARD_FLAGELO_FRAGMENTS}
                    )
                for category in fl.RANKING_CATEGORIES:
                    for entry in event.rankings.get(category, ()):
                        if entry["character_id"] != str(character.id):
                            continue
                        fragments, basics = fl.RANKING_REWARDS[int(entry["position"])]
                        reward_type = f"ranking:{category}"
                        if not await self._grant_once(
                            session,
                            event,
                            character,
                            reward_type,
                            "granted",
                            {"position": int(entry["position"])},
                        ):
                            continue
                        granted = await grant_bundle(
                            session,
                            character,
                            Bundle(basics=basics),
                            f"{key}:{reward_type}",
                            region=region.region,
                        )
                        await self._fragment(
                            session, character, definition, fragments, f"{key}:{reward_type}"
                        )
                        reward["items"].extend(
                            {"name": item.name, "quantity": item.quantity} for item in granted.items
                        )
                        reward["items"].append(
                            {"name": definition.fragment_name, "quantity": fragments}
                        )
                        reward.setdefault("rankings", []).append(
                            {"category": category, "position": int(entry["position"])}
                        )
                if fl.personal_drop(str(event.id), character.id) == "piece":
                    reward["equipment"] = await self._equipment(
                        session, event, character, region, definition
                    )
                await self._recipe(session, event, character, definition, reward)
                await self._rune(session, event, character, reward)
                await self._vigor_items(session, event, character, region, reward)
                await consolidate_character_level(session, character)
                await self._knowledge(session, character, definition)
            participant.eligible = eligible
            if paid or not eligible:
                participant.reward = reward if eligible else {}
            participant.settled_at = now
            return 1 if paid else 0

    async def _equipment(self, session, event, character, region, definition) -> dict | None:
        """A peça do participante sorteado: um dos 42 templates, +0,
        materializado pelo materializador global (núcleo, secundários e metadata de arma), no
        nível de referência do Flagelo. Entrega pelo caminho comum (Inventário → Pendentes →
        retenção).
        """
        roll_key = f"{event.id}:{character.id}"
        template_id = fl.equipment_template(roll_key, definition.flagelo_id)
        template = catalog.TEMPLATES_BY_ID[template_id]
        source_key = f"flagelo:{event.id.hex}:equipment:{character.id.hex}"
        if not await self._grant_once(
            session, event, character, "equipment", "granted", {"template_id": template_id}
        ):
            return None
        rarity = fl.equipment_rarity(roll_key, definition.flagelo_id)
        payload = materialize_equipment(
            source_key,
            rarity,
            region.reference_level,
            forced_name=template.name,
            forced_slot=template.slot,
            bound=True,
            weapon_type_id=template.weapon_type_id,
        )
        payload["template_id"] = template_id
        payload["catalog_item_id"] = template_id
        instance_id, instance = equipment_instance_payload(
            payload, instance_id=uuid5(NAMESPACE_URL, source_key)
        )
        await return_to_owner(
            session,
            character,
            "equipment",
            {
                "id": str(instance_id),
                "source_key": source_key,
                "item_name": instance["item_name"],
                "rarity": instance["rarity"],
                "slot": instance["slot"],
                "item_level": instance["item_level"],
                "bound": True,
                "payload": instance,
            },
            1,
            source_key,
        )
        return {
            "template_id": template_id,
            "name": template.name,
            "rarity": rarity,
            "item_level": instance["item_level"],
            "slot": template.slot,
            "item_id": str(instance_id),
        }

    async def _fragment(self, session, character, definition, quantity: int, key: str) -> None:
        if quantity <= 0:
            return
        await return_to_owner(
            session,
            character,
            "material",
            {"material_id": definition.fragment_material_id, "bound": True},
            quantity,
            f"{key}:{definition.fragment_material_id}",
        )

    async def _recipe(self, session, event, character, definition, reward: dict) -> None:
        """Espec. final §12: quem não tirou a peça tem 15% de chance de uma Receita daquele
        Flagelo (uniforme, sem pity; pode repetir uma já sabida, autor 2026-12-31). As Receitas
        são conhecimento do personagem (``Unlock``, o mesmo das especiais do Crafting).
        """
        recipes = definition.recipe_unlock_ids()
        found = fl.recipe_roll(str(event.id), character.id, list(recipes))
        status = "granted" if found else "skipped"
        payload = {"recipe": found} if found else {}
        if not await self._grant_once(session, event, character, "recipe", status, payload):
            return
        # Receita Lendária ou Mítica por raridade, além da Receita do próprio Flagelo.
        draws = sha256(f"{event.id}:{character.id}:recipe.tier".encode()).digest()
        extra = await drop_recipe(
            session,
            character.id,
            "flagelo",
            REGION_KEY_BY_DISPLAY[fl.region(event.region_id).region],
            int.from_bytes(draws[:8], "big") % 10_000,
            int.from_bytes(draws[8:16], "big"),
            f"recipe_tier:{event.id}",
        )
        if extra:
            family = recipe_item_payload(extra)["family"]
            reward["recipe_extra_name"] = recipe_item_title(family)
            reward["recipe_extra_rarity"] = recipe_for_item_family(family).rarity
        if found:
            # v1.4: a Receita especial vem como item na bolsa; usar o item a aprende.
            await grant_recipe_item(session, character.id, found, f"recipe_item:{event.id}")
            reward["recipe"] = found
            reward["recipe_name"] = catalog.TEMPLATES_BY_RECIPE[found].name
            reward["recipe_rarity"] = RECIPE_BY_ID[found].rarity

    async def _rune(self, session, event, character, reward: dict) -> None:
        found = event_rune(
            "flagelo",
            REGION_KEY_BY_DISPLAY[fl.region(event.region_id).region],
            f"{event.id}:{character.id}",
        )
        status = "granted" if found else "skipped"
        if not await self._grant_once(session, event, character, "rune", status, found or {}):
            return
        if found:
            await return_to_owner(
                session, character, "rune", found, 1, f"flagelo_rune:{event.id}"
            )
            reward["rune"] = found

    async def _vigor_items(self, session, event, character, region, reward: dict) -> None:
        if not await self._grant_once(session, event, character, "vigor", "granted", {}):
            return
        # A penalidade já foi cobrada no prêmio base: aqui vale o Vigor de agora.
        found = await drop_vigor_items(
            session,
            character,
            "flagelo",
            REGION_ORDER.index(REGION_KEY_BY_DISPLAY[region.region]) + 1,
            f"{event.id}:{character.id}",
            vigor_short(character),
            f"flagelo:{event.id.hex}:vigor",
        )
        reward["items"].extend(
            {"name": vigor_drop_title(kind, item_id), "quantity": 1} for kind, item_id in found
        )

    async def _knowledge(self, session, character, definition) -> None:
        """Bestiário: derrota + material associado; Códice: a entrada geral do evento e a do
        Flagelo, com o texto aprovado (espec. final §16) como fragmento da entrada."""
        await BestiaryRecorder().record(
            session,
            character.id,
            definition.bestiary_key,
            victory=True,
            evidence_id=f"material:{definition.fragment_material_id}",
            evidence_category="material",
        )
        for text in (flagelo_lore.GENERAL_CODEX, flagelo_lore.FLAGELO_CODEX[definition.flagelo_id]):
            await session.execute(
                insert(CodexEntry)
                .values(id=uuid4(), character_id=character.id, entry_id=text.entry_id)
                .on_conflict_do_nothing(constraint="uq_character_codex")
            )
            await session.execute(
                insert(CodexFragment)
                .values(
                    id=uuid4(),
                    character_id=character.id,
                    entry_id=text.entry_id,
                    fragment_id=text.fragment_id,
                )
                .on_conflict_do_nothing(constraint="uq_character_fragment")
            )

    async def align_active(self, *, now: datetime | None = None) -> bool:
        """Mantém o Flagelo vivo nos números atuais do domínio, sem reforço por tempo.

        O Flagelo não ganha mais HP nem ATQ quando ninguém luta (decisão do Pedro, 2026-12-24).
        """
        now = _utc(now)
        async with self.sessions.begin() as session:
            event = await self.active_event(session, lock=True)
            if event is None:
                return False
            changed = _rebase_to_definition(event)
            if changed:
                event.version += 1
            if await self._combatants(session, event.id) > 0:
                event.last_zero_combat_at = None
            elif event.last_zero_combat_at is None:
                event.last_zero_combat_at = now
            return changed

    # ------------------------------------------------------------ telas

    async def combat_screen(self, actor: int, *, now: datetime | None = None) -> CombatScreen:
        now = _utc(now)
        async with self.sessions() as session:
            event = await self.active_event(session)
            if event is None:
                raise FlageloError("no_flagelo")
            character = await self._character(session, actor)
            participant = await session.get(FlageloParticipant, (event.id, character.id))
            # Vida zerada fora do combate só existe na derrota: a reentrada limpa ``hp``.
            fallen = (
                participant is not None
                and not participant.in_combat
                and participant.hp is not None
                and participant.hp <= 0
            )
            if participant is None or not (participant.in_combat or fallen):
                raise FlageloError("not_in_combat")
            resolved = select(FlageloRound).where(
                FlageloRound.flagelo_id == event.id, FlageloRound.state == RESOLVED
            )
            # Quem caiu continua vendo a luta dos outros, turno a turno (autor, 2026-12-24).
            open_round = await session.scalar(
                select(FlageloRound).where(
                    FlageloRound.flagelo_id == event.id, FlageloRound.state != RESOLVED
                )
            )
            last = await session.scalar(
                resolved.order_by(FlageloRound.round_number.desc()).limit(1)
            )
            acted = False
            if open_round is not None:
                acted = (
                    await session.scalar(
                        select(FlageloAction.id).where(
                            FlageloAction.round_id == open_round.id,
                            FlageloAction.character_id == character.id,
                            FlageloAction.action_type != "consumable",
                        )
                    )
                    is not None
                )
            telegraph = None
            if open_round is not None and (open_round.decision or {}).get("telegraph"):
                telegraph = fl.action(event.flagelo_id, open_round.decision["action_key"]).label
            arts = await load_active_art_configuration(session, character, lock_rows=False)
            slots = tuple(
                (int(entry["slot"]), _art_name(character, str(entry.get("art_id", ""))))
                for entry in arts.to_data().get("active_arts", ())
                if isinstance(entry, dict) and entry.get("slot")
            )
            number = open_round.round_number if open_round else event.round_number
            # O Histórico é do próprio jogador: vazio até ele agir nesta entrada e a rodada
            # dele fechar, mesmo que outros já tenham agido.
            if last is not None and not await session.scalar(
                select(func.count())
                .select_from(FlageloAction)
                .join(FlageloRound, FlageloRound.id == FlageloAction.round_id)
                .where(
                    FlageloRound.flagelo_id == event.id,
                    FlageloRound.round_number >= participant.acts_from_round,
                    FlageloRound.round_number <= last.round_number,
                    FlageloAction.character_id == character.id,
                )
            ):
                last = None
            group = await self._group(
                session, event, open_round, fallen_id=character.id if fallen else None
            )
            mine = next((m for m in group if m.character_id == character.id), None)
            if mine is None:  # saiu da luta entre as duas leituras
                raise FlageloError("not_in_combat")
            return CombatScreen(
                event.id,
                fl.region(event.region_id).flagelo.name,
                number,
                _seconds(open_round.decision_deadline, now) if open_round else 0,
                event.hp_current,
                event.max_hp,
                mine.name,
                mine.hp,
                mine.max_hp,
                slots,
                acted,
                not fallen and number < participant.acts_from_round,
                telegraph,
                tuple(last.result.get("history", ())) if last is not None else (),
                participant.participation_points,
                event.abandonment_steps,
                _metrics(participant),
                self_class=character.character_class,
                group=group,
                self_id=character.id,
                personal_turn=max(1, number - participant.acts_from_round + 1),
                revive_seconds=(
                    _wait_seconds(participant.reentry_available_at, now) if fallen else None
                ),
                fallen_xp=fallen_from(character, f"flagelo:{event.id}") if fallen else 0,
                recharge=(
                    {}
                    if fallen
                    else await self._recharge(session, event, character, participant, number)
                ),
                boss_status=_boss_status(event.enemy_state),
            )

    @staticmethod
    async def _group(
        session, event, open_round, *, fallen_id: UUID | None = None
    ) -> tuple[GroupMember, ...]:
        """Combatentes presentes, do menor para o maior percentual de vida.

        ``fallen_id`` inclui quem caiu e olha a própria tela de espera.
        """
        shown = FlageloParticipant.in_combat.is_(True)
        if fallen_id is not None:
            shown = or_(shown, FlageloParticipant.character_id == fallen_id)
        rows = (
            await session.execute(
                select(
                    Character.id,
                    Character.name,
                    Character.character_class,
                    Character.max_hp,
                    FlageloParticipant.hp,
                    FlageloParticipant.combat_state,
                )
                .join(FlageloParticipant, FlageloParticipant.character_id == Character.id)
                .where(FlageloParticipant.flagelo_id == event.id, shown)
            )
        ).all()
        acted: set[UUID] = set()
        if open_round is not None:
            acted = set(
                (
                    await session.scalars(
                        select(FlageloAction.character_id).where(
                            FlageloAction.round_id == open_round.id,
                            FlageloAction.action_type != "consumable",
                        )
                    )
                ).all()
            )
        tags = await guild_tags_of(session, [row.id for row in rows])
        members = []
        for row in rows:
            top = Decimal((row.combat_state or {}).get("max_hp") or row.max_hp)
            hp = top if row.hp is None else Decimal(row.hp)
            members.append(
                GroupMember(
                    row.id,
                    tagged_label(tags.get(row.id), row.name),
                    row.character_class,
                    int(hp),
                    int(top),
                    row.id in acted,
                    _player_status(row.combat_state),
                )
            )
        members.sort(key=lambda m: (Decimal(m.hp) / max(1, m.max_hp), m.name))
        return tuple(members)

    async def outcome(
        self, actor: int, event_id: UUID | None = None, *, now: datetime | None = None
    ) -> OutcomeView | None:
        """Como a luta acabou para o jogador; ``None`` se ele ainda luta ou saiu por vontade.

        Sem ``event_id`` vale o último Flagelo que ele enfrentou, desde que a queda seja recente:
        um botão antigo não pode reabrir a vitória de outro Despertar. A recompensa é liquidada aqui
        se o job ainda não passou por ele (``_settle_one`` paga uma única vez).
        """
        now = _utc(now)
        async with self.sessions() as session:
            character = await self._character(session, actor)
            query = (
                select(FlageloParticipant, FlageloEvent)
                .join(FlageloEvent, FlageloEvent.id == FlageloParticipant.flagelo_id)
                .where(
                    FlageloParticipant.character_id == character.id,
                    FlageloEvent.server_id == self.server_id,
                )
                .order_by(FlageloEvent.spawned_at.desc())
                .limit(1)
            )
            if event_id is not None:
                query = query.where(FlageloEvent.id == event_id)
            found = (await session.execute(query)).first()
            if found is None:
                return None
            participant, event = found
            over = event.status != "active"
            character_id = character.id
            if over and event_id is None:
                fallen = event.defeated_at
                if fallen is None or now - _utc(fallen) > OUTCOME_VISIBLE:
                    return None
                if await self.active_event(session) is not None:
                    return None
            if not over:
                if participant.in_combat:
                    return None
                if participant.hp is not None and participant.hp <= 0:
                    kind = "defeat"
                elif participant.idle_rounds >= fl.INACTIVE_ROUNDS:
                    kind = "idle"
                else:
                    return None
                return OutcomeView(
                    kind, event.id, event.region_id, event.hp_current, event.max_hp
                )
            settled = participant.settled_at is not None
        if not settled:
            await self._settle_one(event.id, character_id, now)
        async with self.sessions() as session:
            event = await session.get(FlageloEvent, event.id)
            participant = await session.get(FlageloParticipant, (event.id, character_id))
            return OutcomeView(
                "victory",
                event.id,
                event.region_id,
                0,
                event.max_hp,
                await self._ranking_lines(session, event),
                dict(participant.reward or {}) if participant.eligible else None,
                character_id,
                await SocialService(self.sessions, self.server_id).friend_ids(actor),
            )

    async def art_target_mode(self, actor: int, slot: int) -> str | None:
        """Modo de alvo da Arte no slot, pelo catálogo do motor (o mesmo usado pelo Véu)."""
        from asterion.application.equipment_configuration import load_equipment_configuration
        from asterion.domain.class_trials import class_player_actions

        async with self.sessions() as session:
            character = await self._character(session, actor)
            arts = await load_active_art_configuration(session, character, lock_rows=False)
            ids = list(arts.art_ids)
            if not 0 < slot <= len(ids):
                return None
            equipment = await load_equipment_configuration(session, character)
            actions = class_player_actions(
                character.character_class, tuple(ids), selected_path=equipment.selected_path
            )
            action = actions.get(ids[slot - 1])
            return action.target_mode if action is not None else None

    async def consumable_options(self, actor: int) -> list[tuple[str, str, int]]:
        """Consumíveis do cinto que o combate do Flagelo aceita: (id, nome, quantidade)."""
        async with self.sessions() as session:
            character = await self._character(session, actor)
            rows = await session.execute(
                select(ConsumableStack.consumable_id, ConsumableStack.belt_quantity).where(
                    ConsumableStack.character_id == character.id, ConsumableStack.belt_quantity > 0
                )
            )
            options = []
            for item_id, quantity in rows.all():
                item = cons.definition(item_id)
                if (
                    item is not None
                    and item.use_context is cons.UseContext.COMBAT_PVE
                    and item.family in CONSUMABLE_FAMILIES
                ):
                    options.append((item.id, item.name, int(quantity)))
            return sorted(options, key=lambda option: (option[1], option[0]))

    async def allies(self, actor: int, limit: int = 8) -> list[GroupMember]:
        """Outros combatentes presentes (alvo de Arte aliada): menos vida primeiro."""
        async with self.sessions() as session:
            event = await self.active_event(session)
            if event is None:
                return []
            me = await self._character(session, actor)
            group = await self._group(session, event, None)
            return [member for member in group if member.character_id != me.id][:limit]

    async def names(self, character_ids: Sequence[str]) -> dict[str, str]:
        ids = []
        for value in character_ids:
            try:
                ids.append(UUID(value))
            except (TypeError, ValueError):
                continue
        if not ids:
            return {}
        async with self.sessions() as session:
            rows = await session.execute(
                select(Character.id, Character.name).where(Character.id.in_(ids))
            )
            tags = await guild_tags_of(session, ids)
            return {str(row[0]): tagged_label(tags.get(row[0]), row[1]) for row in rows.all()}

    # ------------------------------------------------------------ upkeep

    async def unsettled(self) -> list[UUID]:
        async with self.sessions() as session:
            rows = await session.scalars(
                select(FlageloEvent.id)
                .where(FlageloEvent.server_id == self.server_id, FlageloEvent.status == "defeated")
                .order_by(FlageloEvent.defeated_at)
            )
            return list(rows.all())

    async def tick(self, *, now: datetime | None = None) -> UpkeepReport:
        """Ciclo do job: contribuições/spawn, rodadas vencidas, morte, números atuais, nova
        rodada e liquidação. Cada passo é idempotente; um restart retoma do estado salvo."""
        now = _utc(now)
        applied, spawned = await self.apply_contributions(now=now)
        async with self.sessions.begin() as session:
            await self._release_orphans(session)  # nenhum lock fantasma depois de um restart
        resolved = 0
        defeated: list[UUID] = []
        for round_id in await self.due_rounds(now):
            if await self.resolve_round(round_id, now=now):
                resolved += 1
        async with self.sessions() as session:
            just_defeated = list(
                (
                    await session.scalars(
                        select(FlageloEvent.id).where(
                            FlageloEvent.server_id == self.server_id,
                            FlageloEvent.status == "defeated",
                        )
                    )
                ).all()
            )
        defeated.extend(just_defeated)
        if just_defeated:
            # Novo ciclo imediato: outra região já em 500/500 desperta agora.
            more_applied, more = await self.apply_contributions(now=now)
            applied += more_applied
            spawned = (*spawned, *more)
        await self.align_active(now=now)
        opened = 1 if await self.open_round(now=now) is not None else 0
        settled = 0
        for event_id in await self.unsettled():
            settled += await self.settle(event_id, now=now)
        return UpkeepReport(
            applied, tuple(spawned), resolved, opened, tuple(defeated), settled
        )

    async def notice_view(self, event_id: UUID) -> NoticeView | None:
        """Região, quantos lutaram e ranking, para o aviso da comunidade.

        Calculado do evento, sem esperar a liquidação: o aviso pode sair antes dela.
        """
        async with self.sessions() as session:
            event = await session.get(FlageloEvent, event_id)
            if event is None:
                return None
            fighters = await session.scalar(
                select(func.count())
                .select_from(FlageloParticipant)
                .where(FlageloParticipant.flagelo_id == event.id)
            )
            rankings = await self._ranking_lines(session, event)
            return NoticeView(event.region_id, int(fighters or 0), rankings)
