"""A Ruptura do Véu: orquestração (camada Application, Etapa 4).

Liga o domínio (``domain/world_event_veu.py``, ``domain/veu_bestiary.py``) às tabelas
``veu_event_*``. Não toca o modelo regional antigo (``application/world_events.py``), a
Crônica, o motor de combate, o scheduler, a UI nem os handlers.

O que este módulo NÃO decide (``BLOCKED_RULES`` do domínio e lacunas da fonte):

- O que torna um Núcleo RESOLVIDA (objetivo/combate) e a aresta de estado de Núcleo que
  isso exige. Aqui só se *lê* RESOLVIDA (``reevaluate_progress``); quem escreve é a
  integração de combate. ``nucleus_state_transitions``.
- Destino dos Núcleos remanescentes ao trocar de fase: ficam como estão.
- Troca de Núcleo: sem bloqueio (exceção autoral de 2026-12-11, spec do Véu §4).
- Barreira (``barrier_duration``): decisão de inimigo com Barreira é recusada.
- Escolha da ação do inimigo: o chamador informa; o serviço valida contra o kit e grava
  junto da semente determinística.
- O que é ação "significativa"/"contribuição maior": nada é marcado, e elegibilidade e
  recompensa não são calculadas aqui.
- Custo de Vigor e reentrada após derrota: fora desta etapa.
"""

from __future__ import annotations

import zlib
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from decimal import ROUND_CEILING, Decimal
from hashlib import sha256
from math import ceil
from typing import Protocol
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.battle_recharge import (
    action_key,
    blocked_turns,
    hastened_actions,
    recharge_from_rows,
)
from asterion.application.belt import give_back, ready_belt, refill_belts
from asterion.application.bestiary import BestiaryRecorder
from asterion.application.engagement import grant_bundle
from asterion.application.equipment import equipment_instance_payload
from asterion.application.fallen_xp import SCOPE_EVENT, drop_event_xp, recover_fallen_xp
from asterion.application.guild_honor import grant_to_members
from asterion.application.item_escrow import return_to_owner
from asterion.application.progression import consolidate_character_level, level_xp
from asterion.application.recipe_items import (
    drop_recipe,
    grant_recipe_item,
)
from asterion.application.vigor import reconcile_character_vigor
from asterion.application.vigor_drops import drop_vigor_items, vigor_drop_title
from asterion.domain import conquest_shop
from asterion.domain import consumables as cons
from asterion.domain import veu_combat as vc
from asterion.domain import world_event_veu as ev
from asterion.domain.combat_math import CombatStats
from asterion.domain.content_sets import SET_RECIPE_CHANCE
from asterion.domain.guild_honor import RUPTURE_HONOR, HonorSource
from asterion.domain.item_names import rune_title
from asterion.domain.npc_shop import REGION_ORDER, region_name_of_level, region_of_level
from asterion.domain.professions import VEU_RECIPES, profession_grade_of_item
from asterion.domain.recipe_items import recipe_item_payload, recipe_item_title
from asterion.domain.regional_equipment import CONTENT_TEMPLATES
from asterion.domain.road import materialize_regional_equipment
from asterion.domain.rune_drops import event_rune
from asterion.domain.veu_bestiary import ActionKind, creature, creature_stats
from asterion.domain.vigor import vigor_keep_drop, vigor_scaled, vigor_units, vigor_xp
from asterion.infrastructure.db.models import (
    BestiaryEntry,
    Character,
    CodexEntry,
    ConsumableStack,
    OutboxMessage,
    VeuEventAction,
    VeuEventEnemyDecision,
    VeuEventNucleus,
    VeuEventOccurrence,
    VeuEventParticipant,
    VeuEventPhaseSnapshot,
    VeuEventRound,
)

# Avisos do grupo da comunidade: abertura, Fase 2, Chefe, vitória e fenda colapsada.
NOTICE_TOPIC = "veu.community_notice"
ACTION_TYPES = ("attack", "defend", "art", "consumable")
# Mesmas famílias de combate do Flagelo (spec do Véu §8); o limite fica no domínio.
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


def _has_consumable_target(item, enemy_state: dict, participant) -> bool:
    """O Consumível tem o que fazer? (Cura é checada à parte; Proteção e Resguardo sempre.)

    Purificação: debuff ou DoT no jogador. Antídoto: um DoT. Dissipador: algum inimigo do
    Núcleo com buff de ATQ ativo. Lê o estado salvo no início da rodada.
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
        return any(
            int(unit.get("buff_turns", 0)) > 0
            and Decimal(unit.get("buff_attack", "0")) != 0
            and Decimal(unit.get("hp", "0")) > 0
            for unit in (enemy_state or {}).values()
        )
    return True


class VeuEventError(ValueError):
    """Ação inválida para o estado revalidado."""

    def __init__(self, code: str, seconds: int = 0):
        self.code = code
        self.seconds = seconds
        super().__init__(code)


class BlockedRuleError(VeuEventError):
    """A fonte não define a regra que esta operação exigiria (ver ``BLOCKED_RULES``)."""


@dataclass(frozen=True, slots=True)
class OccurrenceView:
    id: UUID
    server_id: str
    occurrence_key: str
    state: str
    phase: int
    state_version: int
    nuclei: dict[str, str]  # chave -> estado
    snapshots: dict[int, int]  # fase -> N congelado
    scheduled_at: datetime | None = None
    deadline_at: datetime | None = None


@dataclass(frozen=True, slots=True)
class ParticipantView:
    character_id: UUID
    current_nucleus: str | None
    afk_streak: int
    afk_label: str | None
    nucleus_removed: bool
    voluntary_exit: bool
    phases: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class RoundView:
    id: UUID
    nucleus_key: str
    round_number: int
    state: str
    opened_at: datetime
    decision_deadline: datetime
    resolved_at: datetime | None


@dataclass(frozen=True, slots=True)
class ActionView:
    id: UUID
    round_id: UUID
    character_id: UUID
    action_type: str
    art_slot: int | None
    target_ref: str | None
    valid: bool | None
    created: bool


@dataclass(frozen=True, slots=True)
class DecisionView:
    round_id: UUID
    enemy_key: str
    action_key: str
    target_ids: tuple[str, ...]
    telegraph_key: str | None
    seed: int
    created: bool


@dataclass(frozen=True, slots=True)
class SettlementView:
    occurrence_id: UUID
    state: str
    participants: int
    rewarded: int


@dataclass(frozen=True, slots=True)
class ResolutionView:
    round_id: UUID
    resolved_now: bool  # False: já estava resolvida; nada foi refeito
    afk_streaks: dict[UUID, int]
    removed: tuple[UUID, ...]


def _utc(now: datetime | None) -> datetime:
    current = now or datetime.now(UTC)
    if current.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    return current.astimezone(UTC)


def _event_move(current: str, target: ev.EventState) -> str:
    try:
        return ev.transition_event(ev.EventState(current), target).value
    except ev.InvalidTransition as error:
        raise VeuEventError("invalid_transition") from error


@dataclass(frozen=True, slots=True)
class RoundInputs:
    """O que o motor mediu sobre o estado inicial da rodada."""

    intents: list[vc.PlayerIntent]
    players: dict[UUID, vc.PlayerUnit]


class RoundSimulator(Protocol):
    async def prepare(
        self,
        session: AsyncSession,
        participants: Sequence[VeuEventParticipant],
        actions: Sequence[VeuEventAction],
        enemies: dict[str, vc.EnemyUnit],
        combat_key: str,
    ) -> RoundInputs: ...


class VeuEventService:
    def __init__(
        self,
        sessions: async_sessionmaker[AsyncSession],
        server_id: str,
        simulator: RoundSimulator | None = None,
    ):
        if not server_id or len(server_id) > 64:
            raise ValueError("server_id must contain 1..64 characters")
        self.sessions = sessions
        self.server_id = server_id
        # Sem simulador só o AFK é aplicado; com ele a rodada vira combate de verdade.
        self.simulator = simulator

    # ------------------------------------------------------------------ ocorrência

    async def get_or_create_occurrence(self, slot: datetime) -> OccurrenceView:
        """Uma ocorrência global por horário da agenda; chamadas repetidas devolvem a mesma."""
        if slot.tzinfo is None:
            raise ValueError("slot must be timezone-aware")
        if not ev.is_scheduled_slot(slot):
            raise VeuEventError("not_a_scheduled_slot")
        slot = slot.astimezone(UTC)
        async with self.sessions.begin() as session:
            await session.execute(
                insert(VeuEventOccurrence)
                .values(
                    id=uuid4(),
                    server_id=self.server_id,
                    event_id=ev.EVENT_ID,
                    occurrence_key=ev.occurrence_key(slot),
                    state=ev.EventState.AGENDADO.value,
                    phase=1,
                    scheduled_at=slot,
                    entry_closes_at=slot + ev.ENTRY_WINDOW,
                    deadline_at=slot + ev.DEADLINE,
                    state_version=0,
                    ruleset_version=ev.RULESET,
                )
                .on_conflict_do_nothing(constraint="uq_veu_occurrence")
            )
            occurrence = await session.scalar(
                select(VeuEventOccurrence).where(
                    VeuEventOccurrence.server_id == self.server_id,
                    VeuEventOccurrence.occurrence_key == ev.occurrence_key(slot),
                )
            )
            return await self._occurrence_view(session, occurrence)

    async def get_occurrence(self, occurrence_id: UUID) -> OccurrenceView:
        async with self.sessions() as session:
            occurrence = await self._load_occurrence(session, occurrence_id, lock=False)
            return await self._occurrence_view(session, occurrence)

    async def open_occurrence(
        self, occurrence_id: UUID, *, now: datetime | None = None
    ) -> OccurrenceView:
        """AGENDADO -> ABERTO a partir do horário agendado. Idempotente em ABERTO."""
        now = _utc(now)
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            if occurrence.state != ev.EventState.ABERTO.value:
                if now < occurrence.scheduled_at:
                    raise VeuEventError("before_scheduled_time")
                occurrence.state = _event_move(occurrence.state, ev.EventState.ABERTO)
                occurrence.opened_at = now
                occurrence.state_version += 1
            return await self._occurrence_view(session, occurrence)

    async def start_occurrence(
        self, occurrence_id: UUID, *, now: datetime | None = None
    ) -> OccurrenceView:
        """ABERTO -> EM_ANDAMENTO: abre o primeiro Núcleo sorteado da Fase I.

        A fonte não define o gatilho do início; quem chama decide quando.
        """
        now = _utc(now)
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            if occurrence.state != ev.EventState.EM_ANDAMENTO.value:
                occurrence.state = _event_move(occurrence.state, ev.EventState.EM_ANDAMENTO)
                occurrence.started_at = now
                occurrence.phase = 1
                occurrence.state_version += 1
                await self._open_next_nucleus(session, occurrence, now, freeze_now=False)
                self._community_notice(session, occurrence, "open")
            return await self._occurrence_view(session, occurrence)

    async def reevaluate_progress(
        self, occurrence_id: UUID, *, now: datetime | None = None
    ) -> OccurrenceView:
        """Lê os Núcleos RESOLVIDA e aplica o domínio.

        Núcleo I resolvido conclui a ocorrência; senão abre o próximo Núcleo sorteado e, com
        2 resolvidos, a próxima fase. Luta única (decisão do autor, 2026-12-23): quem estava no
        Núcleo vencido segue junto para o que abriu.
        """
        now = _utc(now)
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            if occurrence.state != ev.EventState.EM_ANDAMENTO.value:
                return await self._occurrence_view(session, occurrence)
            nuclei = await self._nuclei(session, occurrence.id)
            freed: list[VeuEventParticipant] = []
            for nucleus in nuclei.values():
                if ev.nucleus_removes_participants(ev.NucleusState(nucleus.state)):
                    freed += await self._remove_from_nucleus(session, occurrence.id, nucleus.id)
            resolved = {
                key for key, row in nuclei.items() if row.state == ev.NucleusState.RESOLVIDA.value
            }
            if ev.event_completed(resolved):
                occurrence.state = _event_move(occurrence.state, ev.EventState.CONCLUIDO)
                occurrence.state_version += 1
                self._community_notice(session, occurrence, "victory")
                await refill_belts(session, [row.character_id for row in freed])
            else:
                if ev.phase_should_advance(occurrence.phase, resolved):
                    occurrence.phase += 1
                    occurrence.phase_started_at = now
                    occurrence.state_version += 1
                    self._community_notice(session, occurrence, f"phase{occurrence.phase}")
                opened = await self._open_next_nucleus(session, occurrence, now)
                if opened is not None:
                    for participant in freed:
                        participant.current_nucleus_id = opened.id
                        participant.nucleus_entered_at = now
                        participant.acts_from_round = 1
            return await self._occurrence_view(session, occurrence)

    # --------------------------------------------------------------- participantes

    async def join(
        self, occurrence_id: UUID, character_id: UUID, *, now: datetime | None = None
    ) -> ParticipantView:
        now = _utc(now)
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            character = await session.get(Character, character_id)
            if character is None or character.server_id != self.server_id:
                raise VeuEventError("character_not_found")
            participant = await session.get(VeuEventParticipant, (occurrence.id, character_id))
            if participant is not None:
                if participant.voluntary_exit:
                    raise VeuEventError("participant_left")
                return await self._participant_view(session, participant)
            if occurrence.state not in (
                ev.EventState.ABERTO.value,
                ev.EventState.EM_ANDAMENTO.value,
            ):
                raise VeuEventError("event_not_open")
            if now > occurrence.entry_closes_at:
                raise VeuEventError("entry_window_closed")
            participant = VeuEventParticipant(
                occurrence_id=occurrence.id,
                character_id=character_id,
                joined_at=now,
                voluntary_exit=False,
                afk_streak=0,
                significant_actions=0,
                major_contributions=0,
                phases=[occurrence.phase],
            )
            session.add(participant)
            await session.flush()
            await ready_belt(session, character_id)
            return await self._participant_view(session, participant)

    async def leave_event(
        self, occurrence_id: UUID, character_id: UUID, *, now: datetime | None = None
    ) -> ParticipantView:
        """Saída voluntária do Evento (diferente de sair de um Núcleo). Idempotente."""
        now = _utc(now)
        reopened: UUID | None = None
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            participant = await self._participant(session, occurrence.id, character_id)
            if not participant.voluntary_exit:
                reopened = await self._withdraw_open_action(session, participant)
                participant.voluntary_exit = True
                participant.left_at = now
                participant.current_nucleus_id = None
                await refill_belts(session, (character_id,))  # não há volta: a luta acabou
            view = await self._participant_view(session, participant)
        if reopened is not None:
            await self._close_early_if_done(reopened, now)
        return view

    async def list_participants(self, occurrence_id: UUID) -> list[ParticipantView]:
        async with self.sessions() as session:
            rows = (
                await session.scalars(
                    select(VeuEventParticipant)
                    .where(VeuEventParticipant.occurrence_id == occurrence_id)
                    .order_by(VeuEventParticipant.joined_at, VeuEventParticipant.character_id)
                )
            ).all()
            return [await self._participant_view(session, row) for row in rows]

    async def enter_nucleus(
        self,
        occurrence_id: UUID,
        character_id: UUID,
        nucleus_key: str,
        *,
        now: datetime | None = None,
    ) -> ParticipantView:
        """Entra ou troca de Núcleo ATIVA. Idempotente no mesmo Núcleo.

        Exceção autoral de 2026-12-11 (spec do Véu §4): age já na rodada aberta (se a janela
        ainda não fechou), sem bloqueio ao trocar; sem rodada aberta, a rodada abre na hora.
        Quem volta de uma derrota entra com HP cheio e estado limpo.
        """
        now = _utc(now)
        withdrawn: UUID | None = None
        needs_round = False
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            if occurrence.state != ev.EventState.EM_ANDAMENTO.value:
                raise VeuEventError("event_not_running")
            nucleus = (await self._nuclei(session, occurrence.id)).get(nucleus_key)
            if nucleus is None:
                raise VeuEventError("nucleus_not_available")
            if not ev.nucleus_accepts_players(ev.NucleusState(nucleus.state)):
                raise VeuEventError("nucleus_not_active")
            participant = await self._participant(session, occurrence.id, character_id)
            if participant.voluntary_exit:
                raise VeuEventError("participant_left")
            await self._ensure_phase_frozen(session, occurrence, now)
            if participant.current_nucleus_id == nucleus.id:
                return await self._participant_view(session, participant)
            if (
                participant.reentry_available_at is not None
                and participant.reentry_available_at > now
            ):
                raise VeuEventError(
                    "reentry_pending",
                    ceil((participant.reentry_available_at - now).total_seconds()),
                )
            switching = participant.current_nucleus_id is not None
            if switching:
                # Trocar de Núcleo é sair do anterior: a ação aberta lá é apagada.
                withdrawn = await self._withdraw_open_action(session, participant)
            unresolved = await session.scalar(
                select(VeuEventRound).where(
                    VeuEventRound.nucleus_id == nucleus.id,
                    VeuEventRound.state != ev.RoundState.RESOLVED.value,
                )
            )
            last = await session.scalar(
                select(func.max(VeuEventRound.round_number)).where(
                    VeuEventRound.nucleus_id == nucleus.id
                )
            )
            # Só age na rodada aberta se a janela ainda não fechou; senão, na próxima.
            open_number = (
                unresolved.round_number
                if unresolved is not None
                and unresolved.state == ev.RoundState.OPEN.value
                and now <= unresolved.decision_deadline
                else None
            )
            needs_round = unresolved is None
            participant.acts_from_round = ev.first_action_round(
                open_number, (last or 0) + 1, switching=switching
            )
            if participant.hp is not None and participant.hp <= 0:
                # Reentrada após derrota: HP cheio (``None`` = máximo) e estado limpo.
                participant.hp = None
                participant.combat_state = {}
            participant.current_nucleus_id = nucleus.id
            participant.nucleus_entered_at = now
            participant.nucleus_removed_at = None
            participant.afk_streak = 0
            await session.flush()
            await self._grow_enemies(session, occurrence, now)
            view = await self._participant_view(session, participant)
        if withdrawn is not None:
            await self._close_early_if_done(withdrawn, now)
        if needs_round:
            # Sem rodada aberta: ela abre agora, já com quem entrou entre os presentes.
            opened = await self.open_round(occurrence_id, nucleus_key, now=now)
            if opened.opened_at == now:
                await self.commit_enemy_decisions(opened.id, now=now)
        return view

    async def leave_nucleus(
        self,
        occurrence_id: UUID,
        character_id: UUID,
        *,
        now: datetime | None = None,
        fled: bool = False,
    ) -> ParticipantView:
        """Volta ao painel de Núcleos sem punição e sem sair do Evento.

        Spec do Véu §9: a ação da rodada aberta é apagada (Consumível devolvido) e o
        fechamento antecipado é reavaliado para quem ficou. ``fled``: fugiu da luta, então
        não perde XP, mas espera a mesma recarga de quem caiu.
        """
        now = _utc(now)
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            participant = await self._participant(session, occurrence.id, character_id)
            reopened = await self._withdraw_open_action(session, participant)
            if fled and participant.current_nucleus_id is not None:
                participant.reentry_available_at = now + ev.REENTRY_DELAY
            participant.current_nucleus_id = None
            participant.afk_streak = 0
            view = await self._participant_view(session, participant)
        if reopened is not None:
            await self._close_early_if_done(reopened, now)
        return view

    # --------------------------------------------------------------------- rodadas

    async def open_round(
        self, occurrence_id: UUID, nucleus_key: str, *, now: datetime | None = None
    ) -> RoundView:
        """Abre a próxima rodada do Núcleo; se já há uma aberta, devolve essa."""
        now = _utc(now)
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            if occurrence.state != ev.EventState.EM_ANDAMENTO.value:
                raise VeuEventError("event_not_running")
            nucleus = (await self._nuclei(session, occurrence.id)).get(nucleus_key)
            if nucleus is None:
                raise VeuEventError("nucleus_not_available")
            if not ev.nucleus_accepts_rounds(ev.NucleusState(nucleus.state)):
                raise VeuEventError("nucleus_not_active")
            await self._ensure_phase_frozen(session, occurrence, now)
            unresolved = await session.scalar(
                select(VeuEventRound).where(
                    VeuEventRound.nucleus_id == nucleus.id,
                    VeuEventRound.state != ev.RoundState.RESOLVED.value,
                )
            )
            if unresolved is not None:
                return self._round_view(unresolved, nucleus_key)
            last = await session.scalar(
                select(func.max(VeuEventRound.round_number)).where(
                    VeuEventRound.nucleus_id == nucleus.id
                )
            )
            round_ = VeuEventRound(
                occurrence_id=occurrence.id,
                nucleus_id=nucleus.id,
                round_number=(last or 0) + 1,
                state=ev.RoundState.OPEN.value,
                opened_at=now,
                decision_deadline=ev.decision_deadline(now),
            )
            session.add(round_)
            await session.flush()
            return self._round_view(round_, nucleus_key)

    async def get_round(self, round_id: UUID) -> RoundView:
        async with self.sessions() as session:
            round_ = await session.get(VeuEventRound, round_id)
            if round_ is None:
                raise VeuEventError("round_not_found")
            nucleus = await session.get(VeuEventNucleus, round_.nucleus_id)
            return self._round_view(round_, nucleus.nucleus_key)

    async def register_action(
        self,
        round_id: UUID,
        character_id: UUID,
        action_type: str,
        *,
        art_slot: int | None = None,
        target_ref: str | None = None,
        now: datetime | None = None,
    ) -> ActionView:
        """Registra a ação do participante. Mesma rodada + mesmo personagem = mesmo ID."""
        now = _utc(now)
        if action_type not in ACTION_TYPES:
            raise VeuEventError("invalid_action_type")
        if (action_type == "art") != (art_slot is not None) or (
            art_slot is not None and not 1 <= art_slot <= 3
        ):
            raise VeuEventError("invalid_art_slot")
        if target_ref is not None and len(target_ref) > 64:
            raise VeuEventError("invalid_target_ref")
        if action_type == "consumable" and not target_ref:
            raise VeuEventError("invalid_action_type")
        resolve_now: datetime | None = None
        async with self.sessions.begin() as session:
            occurrence, round_, nucleus = await self._lock_round(session, round_id)
            if occurrence.state != ev.EventState.EM_ANDAMENTO.value:
                raise VeuEventError("event_not_running")
            if round_.state != ev.RoundState.OPEN.value or now > round_.decision_deadline:
                raise VeuEventError("decision_window_closed")
            participant = await self._participant(session, occurrence.id, character_id)
            if participant.voluntary_exit or participant.current_nucleus_id != nucleus.id:
                raise VeuEventError("not_in_nucleus")
            if round_.round_number < participant.acts_from_round:
                raise VeuEventError("waiting_next_round")
            action_id = ev.action_id(
                occurrence.occurrence_key, nucleus.nucleus_key, round_.round_number, character_id
            )
            existing = await session.get(VeuEventAction, action_id)
            flask_only = existing is not None and existing.action_type == "consumable"
            if existing is not None and action_type == "consumable":
                # O frasco não gasta o turno: vale antes ou depois da ação, um por rodada.
                used = existing.target_ref if flask_only else existing.flask_id
                if used == target_ref:
                    return self._action_view(existing, created=False)
                if used is not None:
                    raise VeuEventError("consumable_cooldown")
                await self._spend_consumable(
                    session, occurrence, round_, nucleus, participant, target_ref
                )
                existing.flask_id = target_ref
                return self._action_view(existing, created=True)
            same = (action_type, art_slot, target_ref)
            if existing is not None and not flask_only:
                if (existing.action_type, existing.art_slot, existing.target_ref) == same:
                    return self._action_view(existing, created=False)
            if action_type in {"art", "defend"}:
                character = await session.get(Character, character_id)
                recharge = await self.recharge(
                    session, nucleus.id, character, participant, round_.round_number
                )
                if recharge.get(action_key(action_type, art_slot)):
                    raise VeuEventError("recharging")
            if action_type == "consumable":
                await self._spend_consumable(
                    session, occurrence, round_, nucleus, participant, target_ref
                )
            if flask_only:
                existing.flask_id = existing.target_ref
            if existing is not None:
                # Troca de ação: vale a última escolha enquanto o turno está aberto.
                existing.action_type = action_type
                existing.art_slot = art_slot
                existing.target_ref = target_ref
                existing.registered_at = now
                action = existing
            else:
                action = VeuEventAction(
                    id=action_id,
                    occurrence_id=occurrence.id,
                    round_id=round_.id,
                    character_id=character_id,
                    action_type=action_type,
                    art_slot=art_slot,
                    target_ref=target_ref,
                    registered_at=now,
                    significant=False,
                    major_contribution=False,
                )
                session.add(action)
            participant.phases = sorted({*participant.phases, nucleus.phase})
            await session.flush()
            view = self._action_view(action, created=True)
            if await self._everyone_acted(session, occurrence, round_, nucleus):
                # Todos os presentes agiram: a rodada fecha já, sem esperar os 30 s.
                resolve_now = max(now, round_.opened_at)
                round_.decision_deadline = resolve_now
        if resolve_now is not None:
            await self.resolve_round(round_id, now=resolve_now)
        return view

    async def register_enemy_decision(
        self,
        round_id: UUID,
        enemy_key: str,
        action_key: str,
        *,
        target_ids: Sequence[UUID] = (),
        telegraph_key: str | None = None,
        now: datetime | None = None,
    ) -> DecisionView:
        """Grava a decisão do inimigo com a semente determinística da rodada (§17.2).

        O serviço não escolhe a ação: valida contra o kit do bestiário. Barreira é recusada
        (``barrier_duration``).
        """
        now = _utc(now)
        async with self.sessions.begin() as session:
            occurrence, round_, nucleus = await self._lock_round(session, round_id)
            if round_.state != ev.RoundState.OPEN.value:
                raise VeuEventError("round_not_open")
            definition = ev.NUCLEI_BY_KEY[nucleus.nucleus_key]
            if enemy_key not in definition.creature_codes:
                raise VeuEventError("enemy_not_in_nucleus")
            action = next((a for a in creature(enemy_key).actions if a.key == action_key), None)
            if action is None:
                raise VeuEventError("enemy_action_unknown")
            if (action.prepared or action.always_telegraphed) and not telegraph_key:
                raise VeuEventError("telegraph_required")
            if action.kind is ActionKind.MULTI_TARGET and len(target_ids) > (action.targets or 1):
                raise VeuEventError("too_many_targets")
            present = set(
                (
                    await session.scalars(
                        select(VeuEventParticipant.character_id).where(
                            VeuEventParticipant.occurrence_id == occurrence.id,
                            VeuEventParticipant.current_nucleus_id == nucleus.id,
                        )
                    )
                ).all()
            )
            if any(target not in present for target in target_ids):
                raise VeuEventError("target_not_in_nucleus")
            if action.not_consecutive and round_.round_number > 1:
                previous = await session.scalar(
                    select(VeuEventEnemyDecision.action_key)
                    .join(VeuEventRound, VeuEventRound.id == VeuEventEnemyDecision.round_id)
                    .where(
                        VeuEventRound.nucleus_id == nucleus.id,
                        VeuEventRound.round_number == round_.round_number - 1,
                        VeuEventEnemyDecision.enemy_key == enemy_key,
                    )
                )
                if previous == action_key:
                    raise VeuEventError("action_not_consecutive")
            targets = tuple(sorted(str(target) for target in target_ids))
            existing = await session.get(VeuEventEnemyDecision, (round_.id, enemy_key))
            if existing is not None:
                if (existing.action_key, tuple(existing.target_ids), existing.telegraph_key) != (
                    action_key,
                    targets,
                    telegraph_key,
                ):
                    raise VeuEventError("decision_already_committed")
                return self._decision_view(existing, created=False)
            decision = VeuEventEnemyDecision(
                round_id=round_.id,
                enemy_key=enemy_key,
                action_key=action_key,
                target_ids=list(targets),
                telegraph_key=telegraph_key,
                seed=ev.enemy_seed(
                    occurrence.occurrence_key, nucleus.nucleus_key, round_.round_number
                ),
                committed_at=now,
            )
            session.add(decision)
            await session.flush()
            return self._decision_view(decision, created=True)

    async def resolve_round(
        self, round_id: UUID, *, now: datetime | None = None
    ) -> ResolutionView:
        """OPEN -> RESOLVING -> RESOLVED uma única vez, depois dos 30 s de decisão (ou antes,
        se o fechamento antecipado levou o prazo para agora).

        Aplica o AFK (1/3, 2/3, remoção do Núcleo na 3ª) e, com simulador, o combate em lote.
        Idempotente: a segunda chamada só devolve ``resolved_now=False``.
        """
        now = _utc(now)
        async with self.sessions.begin() as session:
            occurrence, round_, nucleus = await self._lock_round(session, round_id)
            if round_.state == ev.RoundState.OPEN.value and now < round_.decision_deadline:
                raise VeuEventError("decision_window_open")
            state, first = ev.begin_round_resolution(ev.RoundState(round_.state))
            if not first:
                return ResolutionView(round_.id, False, {}, ())
            round_.state = state.value
            round_.resolution_started_at = now
            nucleus_state = ev.NucleusState(nucleus.state)
            if nucleus_state is ev.NucleusState.ATIVA:
                nucleus.state = ev.transition_nucleus(
                    nucleus_state, ev.NucleusState.RESOLVENDO
                ).value
            actions = (
                await session.scalars(
                    select(VeuEventAction).where(VeuEventAction.round_id == round_.id)
                )
            ).all()
            for action in actions:
                action.valid = True
                action.validated_at = now
            acted = {action.character_id for action in actions}
            await self._record_observations(session, nucleus, acted)
            present = (
                await session.scalars(
                    select(VeuEventParticipant)
                    .where(
                        VeuEventParticipant.occurrence_id == occurrence.id,
                        VeuEventParticipant.current_nucleus_id == nucleus.id,
                        VeuEventParticipant.voluntary_exit.is_(False),
                    )
                    .order_by(VeuEventParticipant.character_id)
                )
            ).all()
            streaks: dict[UUID, int] = {}
            removed: list[UUID] = []
            for participant in present:
                # Quem ainda espera o próximo ciclo (entrada/troca) não estava lá para agir.
                if round_.round_number < participant.acts_from_round:
                    continue
                afk = ev.afk_after_round(
                    participant.afk_streak, participant.character_id in acted
                )
                participant.afk_streak = afk.streak
                streaks[participant.character_id] = afk.streak
                if afk.removed:
                    removed.append(participant.character_id)
            history: list[dict] = []
            metrics: dict[str, list[int]] = {}
            if self.simulator is not None:
                # Ação de quem já saiu do Núcleo (ou do Evento) não entra no lote.
                present_ids = {participant.character_id for participant in present}
                history, metrics = await self._resolve_combat(
                    session,
                    occurrence,
                    round_,
                    nucleus,
                    list(present),
                    [action for action in actions if action.character_id in present_ids],
                    now,
                )
            # A remoção por AFK vale depois do lote: o jogador ainda estava no Núcleo.
            for participant in present:
                if participant.character_id in removed and participant.current_nucleus_id:
                    participant.current_nucleus_id = None
                    participant.nucleus_removed_at = now
            # ``metrics``: [dano, defesa, cura] de cada um na rodada; o ranking soma as rodadas.
            round_.result = {"history": history, "metrics": metrics}
            if nucleus.state == ev.NucleusState.RESOLVENDO.value:
                resolved = ev.nucleus_resolved(
                    nucleus.nucleus_key,
                    [
                        code
                        for code, data in nucleus.enemy_state.items()
                        if Decimal(data["hp"]) <= 0
                    ],
                )
                nucleus.state = ev.transition_nucleus(
                    ev.NucleusState.RESOLVENDO,
                    ev.NucleusState.RESOLVIDA if resolved else ev.NucleusState.ATIVA,
                ).value
                nucleus.state_version += 1
                if resolved:
                    nucleus.resolved_at = now
            round_.state = ev.transition_round(state, ev.RoundState.RESOLVED).value
            round_.resolved_at = now
            await session.flush()
            view = ResolutionView(round_.id, True, streaks, tuple(removed))
            fallen = [p.character_id for p in present if p.defeated_at == now]
            source = f"veu:{occurrence.id}"
        await drop_event_xp(self.sessions, fallen, SCOPE_EVENT, ev.CODEX_KEY, source)
        return view

    @staticmethod
    async def _everyone_acted(
        session: AsyncSession,
        occurrence: VeuEventOccurrence,
        round_: VeuEventRound,
        nucleus: VeuEventNucleus,
    ) -> bool:
        """Todos os presentes que agem nesta rodada já registraram ação (spec do Véu §5)."""
        acting = (
            await session.scalars(
                select(VeuEventParticipant.character_id).where(
                    VeuEventParticipant.occurrence_id == occurrence.id,
                    VeuEventParticipant.current_nucleus_id == nucleus.id,
                    VeuEventParticipant.voluntary_exit.is_(False),
                    VeuEventParticipant.nucleus_removed_at.is_(None),
                    VeuEventParticipant.acts_from_round <= round_.round_number,
                )
            )
        ).all()
        acted = (
            await session.scalars(
                select(VeuEventAction.character_id).where(
                    VeuEventAction.round_id == round_.id,
                    VeuEventAction.action_type != "consumable",
                )
            )
        ).all()
        return ev.round_can_close_early(acting, acted)

    async def _close_early_if_done(self, round_id: UUID, now: datetime) -> bool:
        """Reavalia o fechamento antecipado (ex.: alguém saiu e os que ficaram já agiram)."""
        close_at: datetime | None = None
        async with self.sessions.begin() as session:
            occurrence, round_, nucleus = await self._lock_round(session, round_id)
            if (
                occurrence.state == ev.EventState.EM_ANDAMENTO.value
                and round_.state == ev.RoundState.OPEN.value
                and await self._everyone_acted(session, occurrence, round_, nucleus)
            ):
                close_at = max(now, round_.opened_at)
                if close_at < round_.decision_deadline:
                    round_.decision_deadline = close_at
                else:
                    close_at = round_.decision_deadline
        if close_at is None:
            return False
        return (await self.resolve_round(round_id, now=close_at)).resolved_now

    @staticmethod
    async def _withdraw_open_action(
        session: AsyncSession, participant: VeuEventParticipant
    ) -> UUID | None:
        """Sair do Núcleo apaga a ação da rodada aberta e devolve o Consumível (spec §9).

        Devolve o id da rodada aberta do Núcleo que o jogador deixa (ou ``None``), para o
        chamador reavaliar o fechamento antecipado depois do commit.
        """
        nucleus_id = participant.current_nucleus_id
        if nucleus_id is None:
            return None
        round_ = await session.scalar(
            select(VeuEventRound)
            .where(
                VeuEventRound.nucleus_id == nucleus_id,
                VeuEventRound.state == ev.RoundState.OPEN.value,
            )
            .with_for_update()
        )
        if round_ is None:
            return None
        action = await session.scalar(
            select(VeuEventAction)
            .where(
                VeuEventAction.round_id == round_.id,
                VeuEventAction.character_id == participant.character_id,
            )
            .with_for_update()
        )
        if action is not None:
            flask = action.target_ref if action.action_type == "consumable" else action.flask_id
            if flask:
                await give_back(session, participant.character_id, flask)
            await session.delete(action)
            await session.flush()
        return round_.id

    @staticmethod
    async def recharge(
        session, nucleus_id: UUID, character, participant, round_number: int
    ) -> dict[str, int]:
        """Recarga na rodada ``round_number`` do Núcleo (regra em ``battle_recharge``).

        Vale por Núcleo, como a recarga do Consumível. Sair e entrar de novo não zera (a volta é
        imediata); voltar de uma derrota começa com tudo pronto.
        """
        blocked = await blocked_turns(session, character)
        used = (
            select(
                VeuEventAction.id,
                VeuEventAction.action_type,
                VeuEventAction.art_slot,
                VeuEventRound.round_number,
            )
            .join(VeuEventRound, VeuEventRound.id == VeuEventAction.round_id)
            .where(
                VeuEventRound.nucleus_id == nucleus_id,
                VeuEventRound.round_number < round_number,
                VeuEventRound.round_number >= round_number - max(blocked.values()),
                VeuEventAction.character_id == character.id,
                or_(
                    VeuEventAction.action_type.in_(("art", "defend")),
                    VeuEventAction.id.in_(tuple(hastened_actions(participant))),
                ),
            )
        )
        if participant.defeated_at is not None:
            used = used.where(VeuEventAction.registered_at > participant.defeated_at)
        rows = (await session.execute(used)).all()
        return recharge_from_rows(participant, blocked, rows, round_number)

    @staticmethod
    async def _spend_consumable(
        session: AsyncSession,
        occurrence: VeuEventOccurrence,
        round_: VeuEventRound,
        nucleus: VeuEventNucleus,
        participant: VeuEventParticipant,
        item_id: str | None,
    ) -> None:
        """Valida e gasta 1 unidade do Consumível ao registrar a ação (spec do Véu §8).

        Mesmas regras do Flagelo: só vale o que está no cinto. Recarga CD2: não pode na rodada
        seguinte ao uso (mesmo Núcleo).
        """
        item = cons.definition(item_id or "")
        if (
            item is None
            or item.use_context is not cons.UseContext.COMBAT_PVE
            or item.family not in CONSUMABLE_FAMILIES
        ):
            raise VeuEventError("invalid_action_type")
        used_before = await session.scalar(
            select(VeuEventAction.id)
            .join(VeuEventRound, VeuEventRound.id == VeuEventAction.round_id)
            .where(
                VeuEventRound.nucleus_id == nucleus.id,
                VeuEventRound.round_number == round_.round_number - 1,
                VeuEventAction.character_id == participant.character_id,
                or_(
                    VeuEventAction.action_type == "consumable",
                    VeuEventAction.flask_id.is_not(None),
                ),
            )
        )
        if used_before is not None:
            raise VeuEventError("consumable_cooldown")
        if item.has(cons.ConsumableFamily.HEALING, cons.ConsumableFamily.LAST_BREATH):
            character = await session.get(Character, participant.character_id)
            top = Decimal(
                (participant.combat_state or {}).get("max_hp")
                or (character.max_hp if character is not None else 0)
            )
            if item.has(cons.ConsumableFamily.LAST_BREATH):
                top *= cons.LAST_BREATH_BELOW
            if participant.hp is None or character is None or participant.hp >= top:
                raise VeuEventError("consumable_useless")
        if not _has_consumable_target(item, nucleus.enemy_state, participant):
            raise VeuEventError("consumable_no_target")
        stack = await session.scalar(
            select(ConsumableStack)
            .where(
                ConsumableStack.character_id == participant.character_id,
                ConsumableStack.consumable_id == item.id,
                ConsumableStack.belt_quantity > 0,
            )
            .with_for_update()
        )
        if stack is None:
            raise VeuEventError("no_consumable")
        stack.belt_quantity -= 1

    async def _record_observations(
        self, session: AsyncSession, nucleus: VeuEventNucleus, character_ids: set[UUID]
    ) -> None:
        """§25.2: a primeira observação vale quando a criatura participa validamente do
        encontro. Usa o ``BestiaryRecorder`` normal, sem tabela própria."""
        if not character_ids:
            return
        keys = [
            creature(code).bestiary_key
            for code in ev.NUCLEI_BY_KEY[nucleus.nucleus_key].creature_codes
        ]
        known = {
            (row.character_id, row.creature_id)
            for row in (
                await session.scalars(
                    select(BestiaryEntry).where(
                        BestiaryEntry.character_id.in_(character_ids),
                        BestiaryEntry.creature_id.in_(keys),
                    )
                )
            ).all()
        }
        recorder = BestiaryRecorder()
        for character_id in sorted(character_ids, key=str):
            for key in keys:
                if (character_id, key) not in known:
                    await recorder.record(session, character_id, key)

    async def _resolve_combat(
        self,
        session: AsyncSession,
        occurrence: VeuEventOccurrence,
        round_: VeuEventRound,
        nucleus: VeuEventNucleus,
        present: list[VeuEventParticipant],
        actions: list[VeuEventAction],
        now: datetime,
    ) -> tuple[list[dict], dict[str, list[int]]]:
        enemies = {
            code: vc.EnemyUnit.from_data(code, data) for code, data in nucleus.enemy_state.items()
        }
        inputs = await self.simulator.prepare(
            session,
            present,
            [action for action in actions if action.valid],
            enemies,
            f"{occurrence.occurrence_key}|{nucleus.nucleus_key}|{round_.round_number}",
        )
        rows = (
            await session.scalars(
                select(VeuEventEnemyDecision).where(VeuEventEnemyDecision.round_id == round_.id)
            )
        ).all()
        decisions = [
            vc.EnemyDecisionData(
                row.enemy_key,
                row.action_key,
                tuple(UUID(value) for value in row.target_ids),
                row.telegraph_key is not None,
            )
            for row in sorted(rows, key=lambda row: row.enemy_key)
        ]
        outcome = vc.resolve_batch(
            enemies, inputs.players, inputs.intents, decisions, set_seed=str(round_.id)
        )
        nucleus.enemy_state = {code: unit.to_data() for code, unit in enemies.items()}
        by_id = {participant.character_id: participant for participant in present}
        counted: set[UUID] = set()
        for action in actions:
            participant = by_id.get(action.character_id)
            damage = outcome.damage_by_character.get(action.character_id, 0)
            absorbed = outcome.absorbed_by_character.get(action.character_id, 0)
            healed = outcome.heal_by_character.get(action.character_id, 0)
            objective = bool(outcome.kills_by_character.get(action.character_id))
            action.significant = ev.significant_action(
                effective_damage=damage,
                effective_heal=healed,
                absorbed=absorbed,
                objective=objective,
            )
            action.major_contribution = objective
            if participant is not None and action.significant:
                participant.significant_actions += 1
                counted.add(action.character_id)
                if action.major_contribution:
                    participant.major_contributions += 1
        # Barreira efetivamente absorvida e proteção que reduziu dano real (§23.3) contam
        # para quem apoiou, uma vez por rodada, mesmo que a ação desta rodada tenha sido outra.
        for supporter in sorted(
            (set(outcome.barrier_absorbed_for) | outcome.protection_credit) - counted, key=str
        ):
            participant = by_id.get(supporter)
            if participant is not None:
                participant.significant_actions += 1
        fallen: list[UUID] = []
        for character_id, unit in inputs.players.items():
            participant = by_id.get(character_id)
            if participant is None:
                continue
            participant.hp = unit.hp
            # A vida máxima do motor conta o equipamento; a tela mostra essa.
            participant.combat_state = {**unit.state_data(), "max_hp": str(unit.max_hp)}
            if unit.hp <= 0:
                participant.defeated_at = now
                participant.reentry_available_at = now + ev.REENTRY_DELAY
                participant.current_nucleus_id = None
                participant.afk_streak = 0
                fallen.append(character_id)
        await refill_belts(session, fallen)
        # Mesmas medidas do ranking dos Flagelos: dano efetivo; dano impedido pelo Defender e
        # Barreira absorvida; cura efetiva em aliados.
        metrics = {}
        for character_id in inputs.players:
            values = [
                outcome.damage_by_character.get(character_id, 0),
                outcome.prevented_by_character.get(character_id, 0)
                + outcome.barrier_absorbed_for.get(character_id, 0),
                outcome.heal_by_character.get(character_id, 0),
            ]
            if any(values):
                metrics[str(character_id)] = values
        return outcome.history, metrics

    async def commit_enemy_decisions(
        self, round_id: UUID, *, now: datetime | None = None
    ) -> list[DecisionView]:
        """IA determinística: escolhe e grava ação/alvo de cada inimigo ao abrir a rodada (§17)."""
        now = _utc(now)
        async with self.sessions() as session:
            round_ = await session.get(VeuEventRound, round_id)
            if round_ is None:
                raise VeuEventError("round_not_found")
            nucleus = await session.get(VeuEventNucleus, round_.nucleus_id)
            occurrence = await session.get(VeuEventOccurrence, round_.occurrence_id)
            present = list(
                (
                    await session.scalars(
                        select(VeuEventParticipant.character_id).where(
                            VeuEventParticipant.occurrence_id == occurrence.id,
                            VeuEventParticipant.current_nucleus_id == nucleus.id,
                            VeuEventParticipant.voluntary_exit.is_(False),
                        )
                    )
                ).all()
            )
            enemies = {
                code: vc.EnemyUnit.from_data(code, data)
                for code, data in nucleus.enemy_state.items()
            }
            base = ev.enemy_seed(
                occurrence.occurrence_key, nucleus.nucleus_key, round_.round_number
            )
            number = round_.round_number
        views: list[DecisionView] = []
        for code in sorted(enemies):
            decision = vc.decide_enemy(
                enemies[code], present, number, base ^ zlib.crc32(code.encode())
            )
            if decision is None:
                continue
            views.append(
                await self.register_enemy_decision(
                    round_id,
                    code,
                    decision.action_key,
                    target_ids=decision.target_ids,
                    telegraph_key=(
                        f"telegraph.{decision.action_key}" if decision.telegraph else None
                    ),
                    now=now,
                )
            )
        return views

    async def settle_occurrence(
        self, occurrence_id: UUID, *, now: datetime | None = None
    ) -> SettlementView:
        """CONCLUIDO/FRACASSADO -> ENCERRADO, pagando cada participante uma única vez (§24).

        Elegível: ocorrência concluída + 2 fases + 8 pontos de contribuição. O Vigor (10) é
        cobrado só aqui, até o que o personagem tiver. Derrota global não paga conclusão.
        """
        now = _utc(now)
        async with self.sessions() as session:
            occurrence = await self._load_occurrence(session, occurrence_id, lock=False)
            if occurrence.state == ev.EventState.ENCERRADO.value:
                return SettlementView(occurrence.id, occurrence.state, 0, 0)
            if occurrence.state not in (
                ev.EventState.CONCLUIDO.value,
                ev.EventState.FRACASSADO.value,
            ):
                raise VeuEventError("occurrence_not_final")
            ids = list(
                (
                    await session.scalars(
                        select(VeuEventParticipant.character_id).where(
                            VeuEventParticipant.occurrence_id == occurrence_id,
                            VeuEventParticipant.settled_at.is_(None),
                        )
                    )
                ).all()
            )
        paid = 0
        for character_id in sorted(ids, key=str):
            paid += await self._settle_participant(occurrence_id, character_id, now)
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            if occurrence.state != ev.EventState.ENCERRADO.value:
                occurrence.state = _event_move(occurrence.state, ev.EventState.ENCERRADO)
                occurrence.closed_at = now
                occurrence.settled_at = now
                occurrence.state_version += 1
            return SettlementView(occurrence.id, occurrence.state, len(ids), paid)

    async def _settle_participant(
        self, occurrence_id: UUID, character_id: UUID, now: datetime
    ) -> int:
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            participant = await session.scalar(
                select(VeuEventParticipant)
                .where(
                    VeuEventParticipant.occurrence_id == occurrence_id,
                    VeuEventParticipant.character_id == character_id,
                )
                .with_for_update()
            )
            if participant is None or participant.settled_at is not None:
                return 0
            character = await session.scalar(
                select(Character).where(Character.id == character_id).with_for_update()
            )
            eligible = (
                occurrence.state == ev.EventState.CONCLUIDO.value
                and character is not None
                and ev.is_eligible(
                    len(participant.phases),
                    participant.significant_actions,
                    participant.major_contributions,
                )
            )
            reward: dict = {}
            if eligible:
                await reconcile_character_vigor(session, character, now=now)
                spent = min(character.vigor, ev.VIGOR_COST)
                character.vigor -= spent
                # Vigor insuficiente não bloqueia: Coroas, XP e chance de materiais ×0,5.
                penalized = spent < ev.VIGOR_COST
                reward_seed = f"veu_event:{occurrence.id.hex}:{character.id.hex}"
                # Recompensa pelo nível de quem lutou, com material da Região desse nível.
                level = character.level
                base_bundle = ev.reward_bundle(level)
                granted = await grant_bundle(
                    session,
                    character,
                    replace(
                        base_bundle,
                        crowns=vigor_scaled(base_bundle.crowns, penalized),
                        basics=vigor_units(base_bundle.basics, f"{reward_seed}:basics", penalized),
                        fragments=vigor_units(
                            base_bundle.fragments, f"{reward_seed}:fragments", penalized
                        ),
                    ),
                    reward_seed,
                    region=region_name_of_level(level),
                )
                recover_fallen_xp(character, SCOPE_EVENT, ev.CODEX_KEY)
                xp = vigor_xp(ev.reward_xp(level_xp(level)), penalized)
                character.xp += xp
                await consolidate_character_level(session, character)
                # §24.3/§25.1: a primeira conclusão só abre a entrada do Códice, sem bônus.
                known = await session.scalar(
                    select(CodexEntry.id).where(
                        CodexEntry.character_id == character.id,
                        CodexEntry.entry_id == ev.CODEX_KEY,
                    )
                )
                if known is None:
                    session.add(CodexEntry(character_id=character.id, entry_id=ev.CODEX_KEY))
                piece = await self._veu_equipment(session, character, reward_seed, penalized)
                honor = await grant_to_members(
                    session,
                    [character.id],
                    HonorSource.RUPTURE,
                    occurrence.id.hex,
                    RUPTURE_HONOR,
                    now,
                )
                reward = {
                    "crowns": granted.crowns,
                    "xp": xp,
                    "vigor": spent,
                    "items": [
                        {"name": item.name, "quantity": item.quantity} for item in granted.items
                    ]
                    + ([{**piece, "quantity": 1}] if piece else []),
                }
                if vigor_keep_drop(reward_seed, "recipe.tier", penalized):
                    draws = sha256(f"{reward_seed}:recipe".encode()).digest()
                    found = await drop_recipe(
                        session,
                        character.id,
                        "ruptura",
                        region_of_level(level),
                        int.from_bytes(draws[:8], "big") % 10_000,
                        int.from_bytes(draws[8:16], "big"),
                        f"{reward_seed}:recipe",
                    )
                    if found:
                        family = recipe_item_payload(found)["family"]
                        reward["items"].append(
                            {"name": recipe_item_title(family), "quantity": 1}
                        )
                rune = event_rune("ruptura", region_of_level(level), reward_seed)
                if rune and vigor_keep_drop(reward_seed, "rune", penalized):
                    await return_to_owner(
                        session, character, "rune", rune, 1, f"{reward_seed}:rune"
                    )
                    reward["items"].append(
                        {"name": rune_title(rune["family"], rune["grade"]), "quantity": 1}
                    )
                reward["items"].extend(
                    {"name": vigor_drop_title(kind, item_id), "quantity": 1}
                    for kind, item_id in await drop_vigor_items(
                        session,
                        character,
                        "ruptura",
                        REGION_ORDER.index(region_of_level(level)) + 1,
                        reward_seed,
                        penalized,
                        f"{reward_seed}:vigor",
                    )
                )
                if character.id in honor:
                    reward["honor"] = honor[character.id].amount
            participant.eligible = eligible
            participant.reward = reward
            participant.settled_at = now
            return 1 if eligible else 0

    @staticmethod
    async def _veu_equipment(session, character, seed: str, penalized: bool) -> dict | None:
        """Um sorteio: a peça Épica do set do Véu, a Receita de uma peça, ou nada."""
        chance = conquest_shop.NUMBERS.veu_equipment_chance
        if not chance:
            return None
        draw = int.from_bytes(sha256(f"{seed}:equipment".encode()).digest()[:8], "big")
        roll = draw % 100
        if roll >= chance + SET_RECIPE_CHANCE or not vigor_keep_drop(
            seed, "equipment", penalized
        ):
            return None
        if roll >= chance:
            options = VEU_RECIPES[profession_grade_of_item(character.level)]
            unlock = options[(draw // 100) % len(options)]
            await grant_recipe_item(session, character.id, unlock, f"{seed}:set.recipe")
            return {"name": recipe_item_title(recipe_item_payload(unlock)["family"])}
        templates = CONTENT_TEMPLATES["veu"]
        template = templates[(draw // 100) % len(templates)]
        source_key = f"{seed}:equipment"
        item_id, payload = equipment_instance_payload(
            materialize_regional_equipment(
                source_key,
                conquest_shop.EQUIPMENT_RARITY,
                character.level,
                template.template_id,
                bound=True,
            ),
            instance_id=uuid5(NAMESPACE_URL, source_key),
        )
        await return_to_owner(
            session,
            character,
            "equipment",
            {
                "id": str(item_id),
                "source_key": source_key,
                "item_name": payload["item_name"],
                "rarity": payload["rarity"],
                "slot": payload["slot"],
                "item_level": payload["item_level"],
                "bound": True,
                "payload": payload,
            },
            1,
            source_key,
        )
        return {"name": payload["item_name"], "item_level": payload["item_level"]}

    async def fail_at_deadline(self, occurrence_id: UUID, *, now: datetime | None = None) -> bool:
        """EM_ANDAMENTO -> FRACASSADO quando o prazo (``DEADLINE``) esgota. Idempotente."""
        now = _utc(now)
        async with self.sessions.begin() as session:
            occurrence = await self._load_occurrence(session, occurrence_id)
            if occurrence.state != ev.EventState.EM_ANDAMENTO.value or now < occurrence.deadline_at:
                return False
            occurrence.state = _event_move(occurrence.state, ev.EventState.FRACASSADO)
            await refill_belts(
                session,
                (
                    await session.scalars(
                        select(VeuEventParticipant.character_id).where(
                            VeuEventParticipant.occurrence_id == occurrence.id,
                            VeuEventParticipant.current_nucleus_id.is_not(None),
                        )
                    )
                ).all(),
            )
            occurrence.state_version += 1
            self._community_notice(session, occurrence, "collapse")
            return True

    async def unfinished_occurrences(self, now: datetime) -> list[OccurrenceView]:
        """EM_ANDAMENTO (qualquer idade) e AGENDADO/ABERTO ainda dentro do prazo."""
        now = _utc(now)
        async with self.sessions() as session:
            rows = (
                await session.scalars(
                    select(VeuEventOccurrence)
                    .where(
                        VeuEventOccurrence.server_id == self.server_id,
                        (VeuEventOccurrence.state == ev.EventState.EM_ANDAMENTO.value)
                        | (
                            VeuEventOccurrence.state.in_(
                                (ev.EventState.AGENDADO.value, ev.EventState.ABERTO.value)
                            )
                            & (VeuEventOccurrence.deadline_at > now)
                        ),
                    )
                    .order_by(VeuEventOccurrence.scheduled_at)
                )
            ).all()
            return [await self._occurrence_view(session, row) for row in rows]

    async def nucleus_enemy_state(self, occurrence_id: UUID, nucleus_key: str) -> dict:
        async with self.sessions() as session:
            nucleus = (await self._nuclei(session, occurrence_id)).get(nucleus_key)
            if nucleus is None:
                raise VeuEventError("nucleus_not_available")
            return dict(nucleus.enemy_state)

    async def unsettled_final_occurrences(self) -> list[UUID]:
        async with self.sessions() as session:
            rows = await session.scalars(
                select(VeuEventOccurrence.id).where(
                    VeuEventOccurrence.server_id == self.server_id,
                    VeuEventOccurrence.state.in_(
                        (ev.EventState.CONCLUIDO.value, ev.EventState.FRACASSADO.value)
                    ),
                )
            )
            return list(rows.all())

    async def enemy_stats(self, occurrence_id: UUID, nucleus_key: str) -> dict[str, CombatStats]:
        """Atributos das criaturas do Núcleo com o N congelado da fase (§8.1–§8.4).

        Criatura sem perfil de motor na fonte levanta ``UnresolvedArchetypeError``
        (``archetype_engine_profile``); nenhum perfil é inventado.
        """
        definition = ev.NUCLEI_BY_KEY.get(nucleus_key)
        if definition is None:
            raise VeuEventError("nucleus_not_available")
        async with self.sessions() as session:
            snapshot = await session.get(VeuEventPhaseSnapshot, (occurrence_id, definition.phase))
        if snapshot is None:
            raise VeuEventError("phase_not_started")
        return {
            code: creature_stats(creature(code), snapshot.n)
            for code in definition.creature_codes
        }

    async def due_round_ids(self, occurrence_id: UUID, now: datetime) -> list[UUID]:
        """Rodadas abertas cujo prazo de decisão (30 s, ou o fechamento antecipado) passou."""
        async with self.sessions() as session:
            rows = await session.scalars(
                select(VeuEventRound.id).where(
                    VeuEventRound.occurrence_id == occurrence_id,
                    VeuEventRound.state == ev.RoundState.OPEN.value,
                    VeuEventRound.decision_deadline <= now,
                )
            )
            return list(rows.all())

    async def nuclei_with_players(self, occurrence_id: UUID) -> list[str]:
        """Núcleos ATIVA com ao menos um participante presente."""
        async with self.sessions() as session:
            rows = await session.scalars(
                select(VeuEventNucleus.nucleus_key)
                .join(
                    VeuEventParticipant,
                    VeuEventParticipant.current_nucleus_id == VeuEventNucleus.id,
                )
                .where(
                    VeuEventNucleus.occurrence_id == occurrence_id,
                    VeuEventNucleus.state == ev.NucleusState.ATIVA.value,
                )
                .distinct()
                .order_by(VeuEventNucleus.nucleus_key)
            )
            return list(rows.all())

    # ------------------------------------------------------------------ internals

    def _community_notice(
        self, session: AsyncSession, occurrence: VeuEventOccurrence, kind: str
    ) -> None:
        """Um aviso por fato e ocorrência, na mesma transação do fato (Outbox)."""
        session.add(
            OutboxMessage(
                topic=NOTICE_TOPIC,
                dedup_key=f"veu:{kind}:{occurrence.id}",
                aggregate_key=f"veu:{self.server_id}",
                payload={"kind": kind, "occurrence_id": str(occurrence.id)},
            )
        )

    async def _load_occurrence(
        self, session: AsyncSession, occurrence_id: UUID, *, lock: bool = True
    ) -> VeuEventOccurrence:
        query = select(VeuEventOccurrence).where(VeuEventOccurrence.id == occurrence_id)
        occurrence = await session.scalar(query.with_for_update() if lock else query)
        if occurrence is None or occurrence.server_id != self.server_id:
            raise VeuEventError("occurrence_not_found")
        return occurrence

    async def _lock_round(
        self, session: AsyncSession, round_id: UUID
    ) -> tuple[VeuEventOccurrence, VeuEventRound, VeuEventNucleus]:
        # Mesma ordem de trava em tudo: ocorrência primeiro, depois a rodada.
        probe = await session.get(VeuEventRound, round_id)
        if probe is None:
            raise VeuEventError("round_not_found")
        occurrence = await self._load_occurrence(session, probe.occurrence_id)
        round_ = await session.scalar(
            select(VeuEventRound)
            .where(VeuEventRound.id == round_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        nucleus = await session.get(VeuEventNucleus, round_.nucleus_id)
        return occurrence, round_, nucleus

    async def _nuclei(self, session: AsyncSession, occurrence_id: UUID):
        rows = (
            await session.scalars(
                select(VeuEventNucleus).where(VeuEventNucleus.occurrence_id == occurrence_id)
            )
        ).all()
        return {row.nucleus_key: row for row in rows}

    async def _participant(
        self, session: AsyncSession, occurrence_id: UUID, character_id: UUID
    ) -> VeuEventParticipant:
        participant = await session.get(VeuEventParticipant, (occurrence_id, character_id))
        if participant is None:
            raise VeuEventError("not_a_participant")
        return participant

    async def _open_next_nucleus(
        self,
        session: AsyncSession,
        occurrence: VeuEventOccurrence,
        now: datetime,
        *,
        freeze_now: bool = True,
    ) -> VeuEventNucleus | None:
        """Abre o próximo Núcleo sorteado da fase, se nenhum está aberto (luta única).

        A escala é contada já, ou só na primeira entrada quando a ocorrência acabou de começar
        (``_ensure_phase_frozen``): na abertura ninguém entrou ainda e N seria 0. Ocorrência
        iniciada antes desta regra (3 Núcleos abertos juntos) termina como começou.
        """
        existing = await self._nuclei(session, occurrence.id)
        open_states = {ev.NucleusState.ATIVA.value, ev.NucleusState.RESOLVENDO.value}
        if any(
            row.phase == occurrence.phase and row.state in open_states
            for row in existing.values()
        ):
            return None
        key = next(
            (
                key
                for key in ev.drawn_nuclei(occurrence.occurrence_key, occurrence.phase)
                if key not in existing
            ),
            None,
        )
        if key is None:
            return None
        nucleus = VeuEventNucleus(
            occurrence_id=occurrence.id,
            nucleus_key=key,
            phase=occurrence.phase,
            state=ev.NucleusState.ATIVA.value,
            enemy_state={},
            state_version=0,
        )
        session.add(nucleus)
        await session.flush()
        if freeze_now:
            await self._freeze_phase(session, occurrence, now)
        return nucleus

    async def _ensure_phase_frozen(
        self, session: AsyncSession, occurrence: VeuEventOccurrence, now: datetime
    ) -> None:
        frozen = await session.get(VeuEventPhaseSnapshot, (occurrence.id, occurrence.phase))
        if frozen is None:
            await self._freeze_phase(session, occurrence, now)

    async def _valid_count(
        self, session: AsyncSession, occurrence: VeuEventOccurrence, now: datetime
    ) -> int:
        """§12.2: quantos participantes válidos o Evento tem agora."""
        records = [
            ev.ParticipantRecord(row.character_id, row.voluntary_exit, row.reentry_available_at)
            for row in (
                await session.scalars(
                    select(VeuEventParticipant).where(
                        VeuEventParticipant.occurrence_id == occurrence.id
                    )
                )
            ).all()
        ]
        return ev.freeze_phase_snapshot(occurrence.phase, records, now).n

    async def _freeze_phase(
        self, session: AsyncSession, occurrence: VeuEventOccurrence, now: datetime
    ) -> None:
        """Conta os válidos e cria os inimigos dos Núcleos abertos que ainda não os têm."""
        n = await self._valid_count(session, occurrence, now)
        snapshot = await session.get(VeuEventPhaseSnapshot, (occurrence.id, occurrence.phase))
        if snapshot is None:
            session.add(
                VeuEventPhaseSnapshot(
                    occurrence_id=occurrence.id, phase=occurrence.phase, n=n, frozen_at=now
                )
            )
        else:
            # Segundo Núcleo da fase: a escala é recontada para quem está no Evento agora.
            snapshot.n = n
            snapshot.frozen_at = now
        for nucleus in (await self._nuclei(session, occurrence.id)).values():
            if nucleus.phase != occurrence.phase or nucleus.enemy_state:
                continue
            enemy_state = {}
            for code in ev.NUCLEI_BY_KEY[nucleus.nucleus_key].creature_codes:
                stats = creature_stats(creature(code), max(1, n))
                hp = stats.hp.to_integral_value()
                enemy_state[code] = vc.EnemyUnit(
                    code, hp, hp, stats.attack, stats.defense, agility=stats.agility
                ).to_data()
            nucleus.enemy_state = enemy_state
        await session.flush()

    async def _grow_enemies(
        self, session: AsyncSession, occurrence: VeuEventOccurrence, now: datetime
    ) -> None:
        """Quem entra aumenta a escala do Núcleo aberto (decisão do autor, 2026-12-23).

        A fórmula é a de sempre (``creature_stats``) com o N maior; a porcentagem de vida já
        tirada é mantida e quem caiu continua caído. Sair não diminui os inimigos.
        """
        snapshot = await session.get(VeuEventPhaseSnapshot, (occurrence.id, occurrence.phase))
        n = await self._valid_count(session, occurrence, now)
        if snapshot is None or n <= snapshot.n:
            return
        snapshot.n = n
        for nucleus in (await self._nuclei(session, occurrence.id)).values():
            if (
                nucleus.phase != occurrence.phase
                or nucleus.state != ev.NucleusState.ATIVA.value
                or not nucleus.enemy_state
            ):
                continue
            enemy_state = {}
            for code, data in nucleus.enemy_state.items():
                unit = vc.EnemyUnit.from_data(code, data)
                stats = creature_stats(creature(code), n)
                max_hp = stats.hp.to_integral_value()
                if not unit.defeated:
                    grown = (unit.hp * max_hp / unit.max_hp).to_integral_value(ROUND_CEILING)
                    unit.hp = min(max_hp, grown)
                unit.max_hp = max_hp
                unit.attack = stats.attack
                enemy_state[code] = unit.to_data()
            nucleus.enemy_state = enemy_state
            nucleus.state_version += 1
        await session.flush()

    async def _remove_from_nucleus(
        self, session: AsyncSession, occurrence_id: UUID, nucleus_id: UUID
    ) -> Sequence[VeuEventParticipant]:
        """§14.6: sem punição; não marca remoção nem mexe no AFK. Devolve quem saiu."""
        rows = (
            await session.scalars(
                select(VeuEventParticipant).where(
                    VeuEventParticipant.occurrence_id == occurrence_id,
                    VeuEventParticipant.current_nucleus_id == nucleus_id,
                )
            )
        ).all()
        for row in rows:
            row.current_nucleus_id = None
        return rows

    async def _occurrence_view(
        self, session: AsyncSession, occurrence: VeuEventOccurrence
    ) -> OccurrenceView:
        nuclei = await self._nuclei(session, occurrence.id)
        snapshots = (
            await session.scalars(
                select(VeuEventPhaseSnapshot).where(
                    VeuEventPhaseSnapshot.occurrence_id == occurrence.id
                )
            )
        ).all()
        return OccurrenceView(
            id=occurrence.id,
            server_id=occurrence.server_id,
            occurrence_key=occurrence.occurrence_key,
            state=occurrence.state,
            phase=occurrence.phase,
            state_version=occurrence.state_version,
            nuclei={key: row.state for key, row in sorted(nuclei.items())},
            snapshots={row.phase: row.n for row in snapshots},
            scheduled_at=occurrence.scheduled_at,
            deadline_at=occurrence.deadline_at,
        )

    async def _participant_view(
        self, session: AsyncSession, participant: VeuEventParticipant
    ) -> ParticipantView:
        key = None
        if participant.current_nucleus_id is not None:
            nucleus = await session.get(VeuEventNucleus, participant.current_nucleus_id)
            key = nucleus.nucleus_key
        label = ev.AfkState(participant.afk_streak, False).label
        return ParticipantView(
            character_id=participant.character_id,
            current_nucleus=key,
            afk_streak=participant.afk_streak,
            afk_label=label,
            nucleus_removed=participant.nucleus_removed_at is not None,
            voluntary_exit=participant.voluntary_exit,
            phases=tuple(participant.phases),
        )

    @staticmethod
    def _round_view(round_: VeuEventRound, nucleus_key: str) -> RoundView:
        return RoundView(
            id=round_.id,
            nucleus_key=nucleus_key,
            round_number=round_.round_number,
            state=round_.state,
            opened_at=round_.opened_at,
            decision_deadline=round_.decision_deadline,
            resolved_at=round_.resolved_at,
        )

    @staticmethod
    def _action_view(action: VeuEventAction, *, created: bool) -> ActionView:
        return ActionView(
            id=action.id,
            round_id=action.round_id,
            character_id=action.character_id,
            action_type=action.action_type,
            art_slot=action.art_slot,
            target_ref=action.target_ref,
            valid=action.valid,
            created=created,
        )

    @staticmethod
    def _decision_view(decision: VeuEventEnemyDecision, *, created: bool) -> DecisionView:
        return DecisionView(
            round_id=decision.round_id,
            enemy_key=decision.enemy_key,
            action_key=decision.action_key,
            target_ids=tuple(decision.target_ids),
            telegraph_key=decision.telegraph_key,
            seed=int(decision.seed),
            created=created,
        )


@dataclass(frozen=True, slots=True)
class UpkeepReport:
    opened: tuple[UUID, ...]
    failed: tuple[UUID, ...]
    rounds_resolved: int
    rounds_opened: int


class VeuEventUpkeep:
    """Ciclo automático: ocorrências, abertura, rodadas e prazo.

    Início: o evento começa no horário da agenda (§3.3: os 15 min iniciais não são lobby), isto
    é, ``start_after`` = 0 depois da abertura. Fim: ao ficar CONCLUIDO/FRACASSADO a ocorrência
    é acertada e vira ENCERRADO.
    """

    def __init__(
        self,
        service: VeuEventService,
        *,
        start_after: timedelta | None = timedelta(0),
        horizon: timedelta = timedelta(minutes=10),
    ):
        self.service = service
        self.start_after = start_after
        self.horizon = horizon

    async def tick(self, now: datetime | None = None) -> UpkeepReport:
        now = _utc(now)
        service = self.service
        slots = ev.slots_in_range(now - ev.DEADLINE, now + self.horizon)
        views = {}
        for slot in slots:
            view = await service.get_or_create_occurrence(slot)
            views[view.id] = view
        # EM_ANDAMENTO velho (queda do scheduler) ainda precisa do prazo.
        for view in await service.unfinished_occurrences(now):
            views.setdefault(view.id, view)
        opened: list[UUID] = []
        failed: list[UUID] = []
        resolved = opened_rounds = 0
        for view in sorted(views.values(), key=lambda item: item.scheduled_at):
            slot = view.scheduled_at
            state = view.state
            if state == ev.EventState.AGENDADO.value and now >= slot:
                state = (await service.open_occurrence(view.id, now=now)).state
                opened.append(view.id)
            if (
                state == ev.EventState.ABERTO.value
                and self.start_after is not None
                and now >= slot + self.start_after
            ):
                state = (await service.start_occurrence(view.id, now=now)).state
            if state != ev.EventState.EM_ANDAMENTO.value:
                continue
            resolved += await self._resolve_due_rounds(view.id, now)
            current = await service.reevaluate_progress(view.id, now=now)
            if current.state != ev.EventState.EM_ANDAMENTO.value:
                continue
            if now >= view.deadline_at:
                if await service.fail_at_deadline(view.id, now=now):
                    failed.append(view.id)
                continue
            opened_rounds += await self._open_rounds(current, now)
        for occurrence_id in await service.unsettled_final_occurrences():
            await service.settle_occurrence(occurrence_id, now=now)
        return UpkeepReport(tuple(opened), tuple(failed), resolved, opened_rounds)

    async def _resolve_due_rounds(self, occurrence_id: UUID, now: datetime) -> int:
        count = 0
        for round_id in await self.service.due_round_ids(occurrence_id, now):
            if (await self.service.resolve_round(round_id, now=now)).resolved_now:
                count += 1
        return count

    async def _open_rounds(self, occurrence: OccurrenceView, now: datetime) -> int:
        count = 0
        for key in await self.service.nuclei_with_players(occurrence.id):
            opened = await self.service.open_round(occurrence.id, key, now=now)
            if opened.opened_at == now:
                await self.service.commit_enemy_decisions(opened.id, now=now)
                count += 1
        return count
