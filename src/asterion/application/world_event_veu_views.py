"""Leituras de A Ruptura do Véu para a UI (somente leitura, sem texto de interface)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select

from asterion.application.active_arts import load_active_art_configuration
from asterion.application.combat_names import (
    character_classes_of,
    guild_tags_of,
    tagged_label,
)
from asterion.application.equipment_configuration import load_equipment_configuration
from asterion.application.fallen_xp import fallen_from
from asterion.application.flagelos import GroupMember, RankingLine
from asterion.application.social import SocialService
from asterion.application.world_event_veu import (
    CONSUMABLE_FAMILIES,
    VeuEventError,
    VeuEventService,
)
from asterion.domain import consumables as cons
from asterion.domain import world_event_veu as ev
from asterion.domain.class_trials import class_player_actions
from asterion.domain.veu_bestiary import creature
from asterion.infrastructure.db.models import (
    Character,
    ConsumableStack,
    VeuEventAction,
    VeuEventEnemyDecision,
    VeuEventNucleus,
    VeuEventOccurrence,
    VeuEventParticipant,
    VeuEventRound,
)

RANKING_CATEGORIES = ("offensive", "defensive", "support")
RANKING_TOP = 3


@dataclass(frozen=True, slots=True)
class NucleusLine:
    key: str
    name: str
    objective: str
    participants: int
    state: str


@dataclass(frozen=True, slots=True)
class PanelView:
    kind: str  # none | scheduled | active | final
    next_slot: datetime | None = None
    occurrence_id: UUID | None = None
    state: str | None = None
    phase: int = 0
    seconds_left: int = 0
    joined: bool = False
    current_nucleus: str | None = None
    nuclei: tuple[NucleusLine, ...] = ()
    victory: bool = False
    reward: dict | None = None
    eligible: bool | None = None
    rankings: tuple[RankingLine, ...] = ()
    first_nucleus: bool = True  # nenhum Núcleo caiu ainda
    # Só para os botões de perfil do ranking: quem olha e os amigos dele.
    viewer_id: UUID | None = None
    friends: frozenset[UUID] = frozenset()


@dataclass(frozen=True, slots=True)
class EnemyBar:
    code: str
    name: str
    hp: int
    max_hp: int
    defeated: bool
    barrier: int = 0


@dataclass(frozen=True, slots=True)
class NucleusScreen:
    """A luta vista por um jogador. ``group`` tem todos os presentes, menos vida primeiro."""

    event_id: UUID
    key: str
    phase: int
    round_number: int
    seconds_left: int
    enemies: tuple[EnemyBar, ...]  # o mais forte primeiro
    self_id: UUID
    self_name: str
    self_class: str
    self_hp: int
    self_max_hp: int
    art_slots: tuple[tuple[int, str], ...]  # (slot, nome da Arte)
    acted: bool
    waiting: bool
    telegraphs: tuple[str, ...]
    history: tuple[dict, ...]  # linhas estruturadas da última rodada
    group: tuple[GroupMember, ...] = ()
    # Primeiro turno depois de vencer um Núcleo: (Fase atual, mudou de Fase?).
    advanced: tuple[int, bool] | None = None
    # Turnos que faltam para usar de novo: "defend" e "art1".."art3" (só o que está em recarga).
    recharge: dict[str, int] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class FallView:
    """Fora da luta com o evento aberto: derrotado ou removido por ficar parado."""

    kind: str  # defeat | idle
    event_id: UUID
    enemies: tuple[EnemyBar, ...]
    round_number: int
    reentry_seconds: int = 0
    # Caído continua assistindo (como no Flagelo): quem segue lutando e o último turno.
    self_id: UUID | None = None
    group: tuple[GroupMember, ...] = ()
    history: tuple[dict, ...] = ()
    fallen_xp: int = 0  # XP que caiu com a derrota e volta com a vitória do evento


@dataclass(frozen=True, slots=True)
class CommunityNoticeView:
    fighters: int
    rankings: tuple[RankingLine, ...]
    enemies: tuple[EnemyBar, ...]


def _seconds(deadline: datetime, now: datetime) -> int:
    return max(0, int((deadline - now).total_seconds()))


class VeuEventViews:
    def __init__(self, service: VeuEventService):
        self.service = service
        self.sessions = service.sessions

    async def _character(self, session, actor: int) -> Character:
        character = await session.scalar(
            select(Character).where(
                Character.telegram_id == actor, Character.server_id == self.service.server_id
            )
        )
        if character is None:
            raise VeuEventError("no_character")
        return character

    async def character_id(self, actor: int) -> UUID:
        async with self.sessions() as session:
            return (await self._character(session, actor)).id

    async def panel(self, actor: int, *, now: datetime | None = None) -> PanelView:
        now = (now or datetime.now(UTC)).astimezone(UTC)
        async with self.sessions() as session:
            character = await self._character(session, actor)
            occurrence = await session.scalar(
                select(VeuEventOccurrence)
                .where(
                    VeuEventOccurrence.server_id == self.service.server_id,
                    VeuEventOccurrence.state.in_(
                        (ev.EventState.ABERTO.value, ev.EventState.EM_ANDAMENTO.value)
                    ),
                )
                .order_by(VeuEventOccurrence.scheduled_at.desc())
            )
            if occurrence is None:
                last = await self._last_final(session, character)
                if last is not None:
                    return last
                return PanelView("scheduled", ev.next_slot(now))
            participant = await session.get(
                VeuEventParticipant, (occurrence.id, character.id)
            )
            nuclei = await self._nuclei_lines(session, occurrence)
            current = None
            if participant is not None and participant.current_nucleus_id is not None:
                nucleus = await session.get(VeuEventNucleus, participant.current_nucleus_id)
                current = nucleus.nucleus_key
            return PanelView(
                "active",
                occurrence.scheduled_at,
                occurrence.id,
                occurrence.state,
                occurrence.phase,
                _seconds(occurrence.deadline_at, now),
                participant is not None and not participant.voluntary_exit,
                current,
                nuclei,
                first_nucleus=await session.scalar(
                    select(VeuEventNucleus.id)
                    .where(
                        VeuEventNucleus.occurrence_id == occurrence.id,
                        VeuEventNucleus.state == ev.NucleusState.RESOLVIDA.value,
                    )
                    .limit(1)
                )
                is None,
            )

    async def _last_final(self, session, character) -> PanelView | None:
        occurrence = await session.scalar(
            select(VeuEventOccurrence)
            .join(
                VeuEventParticipant,
                VeuEventParticipant.occurrence_id == VeuEventOccurrence.id,
            )
            .where(
                VeuEventOccurrence.server_id == self.service.server_id,
                VeuEventParticipant.character_id == character.id,
                VeuEventParticipant.settled_at.is_not(None),
                VeuEventOccurrence.state.in_(
                    (
                        ev.EventState.CONCLUIDO.value,
                        ev.EventState.FRACASSADO.value,
                        ev.EventState.ENCERRADO.value,
                    )
                ),
            )
            .order_by(VeuEventOccurrence.scheduled_at.desc())
        )
        if occurrence is None:
            return None
        return await self._final_view(session, character, occurrence)

    async def _final_view(self, session, character, occurrence) -> PanelView:
        participant = await session.get(VeuEventParticipant, (occurrence.id, character.id))
        nuclei = await session.scalars(
            select(VeuEventNucleus.nucleus_key).where(
                VeuEventNucleus.occurrence_id == occurrence.id,
                VeuEventNucleus.nucleus_key == ev.FINAL_NUCLEUS_KEY,
                VeuEventNucleus.state == ev.NucleusState.RESOLVIDA.value,
            )
        )
        victory = nuclei.first() is not None
        return PanelView(
            "final",
            occurrence.scheduled_at,
            occurrence.id,
            occurrence.state,
            occurrence.phase,
            0,
            True,
            None,
            (),
            victory=victory,
            reward=dict(participant.reward) if participant else None,
            eligible=participant.eligible if participant else None,
            rankings=await self._rankings(session, occurrence.id) if victory else (),
            viewer_id=character.id,
            friends=await SocialService(self.sessions, self.service.server_id).friend_ids(
                character.telegram_id
            ),
        )

    async def _nuclei_lines(self, session, occurrence) -> tuple[NucleusLine, ...]:
        rows = (
            await session.scalars(
                select(VeuEventNucleus)
                .where(
                    VeuEventNucleus.occurrence_id == occurrence.id,
                    VeuEventNucleus.phase == occurrence.phase,
                    VeuEventNucleus.state == ev.NucleusState.ATIVA.value,
                )
                .order_by(VeuEventNucleus.nucleus_key)
            )
        ).all()
        lines = []
        for row in rows:
            count = await session.scalar(
                select(func.count())
                .select_from(VeuEventParticipant)
                .where(
                    VeuEventParticipant.occurrence_id == occurrence.id,
                    VeuEventParticipant.current_nucleus_id == row.id,
                )
            )
            definition = ev.NUCLEI_BY_KEY[row.nucleus_key]
            lines.append(
                NucleusLine(
                    row.nucleus_key, definition.name, definition.objective, count or 0, row.state
                )
            )
        return tuple(lines)

    async def _running(self, session) -> VeuEventOccurrence:
        occurrence = await session.scalar(
            select(VeuEventOccurrence).where(
                VeuEventOccurrence.server_id == self.service.server_id,
                VeuEventOccurrence.state == ev.EventState.EM_ANDAMENTO.value,
            )
        )
        if occurrence is None:
            raise VeuEventError("event_not_running")
        return occurrence

    @staticmethod
    def _enemies(nucleus: VeuEventNucleus | None) -> tuple[EnemyBar, ...]:
        """Sempre na mesma ordem: o Chefe ou o mais forte primeiro."""
        if nucleus is None:
            return ()
        rows = sorted(
            nucleus.enemy_state.items(),
            key=lambda item: (
                -Decimal(item[1]["max_hp"]),
                -Decimal(item[1].get("attack", "0")),
                item[0],
            ),
        )
        return tuple(
            EnemyBar(
                code,
                creature(code).name,
                int(Decimal(data["hp"])),
                int(Decimal(data["max_hp"])),
                Decimal(data["hp"]) <= 0,
                int(Decimal(data.get("barrier", "0"))),
            )
            for code, data in rows
        )

    async def _open_nucleus(self, session, occurrence) -> VeuEventNucleus | None:
        return await session.scalar(
            select(VeuEventNucleus)
            .where(
                VeuEventNucleus.occurrence_id == occurrence.id,
                VeuEventNucleus.phase == occurrence.phase,
                VeuEventNucleus.state == ev.NucleusState.ATIVA.value,
            )
            .order_by(VeuEventNucleus.nucleus_key)
        )

    async def open_nucleus_key(self) -> str:
        """O Núcleo aberto agora (luta única: um por vez)."""
        async with self.sessions() as session:
            nucleus = await self._open_nucleus(session, await self._running(session))
            if nucleus is None:
                raise VeuEventError("nucleus_not_active")
            return nucleus.nucleus_key

    async def _group(self, session, nucleus, open_round) -> tuple[GroupMember, ...]:
        """Quem está na luta, do menor para o maior percentual de vida."""
        rows = (
            await session.execute(
                select(Character, VeuEventParticipant)
                .join(VeuEventParticipant, VeuEventParticipant.character_id == Character.id)
                .where(
                    VeuEventParticipant.occurrence_id == nucleus.occurrence_id,
                    VeuEventParticipant.current_nucleus_id == nucleus.id,
                    VeuEventParticipant.voluntary_exit.is_(False),
                )
            )
        ).all()
        acted: set[UUID] = set()
        if open_round is not None:
            acted = set(
                await session.scalars(
                    select(VeuEventAction.character_id).where(
                        VeuEventAction.round_id == open_round.id,
                        VeuEventAction.action_type != "consumable",
                    )
                )
            )
        tags = await guild_tags_of(session, [row[0].id for row in rows])
        members = []
        for character, participant in rows:
            top = Decimal((participant.combat_state or {}).get("max_hp") or character.max_hp)
            hp = top if participant.hp is None else Decimal(participant.hp)
            members.append(
                GroupMember(
                    character.id,
                    tagged_label(tags.get(character.id), character.name),
                    character.character_class,
                    int(hp),
                    int(top),
                    character.id in acted,
                )
            )
        members.sort(key=lambda m: (Decimal(m.hp) / max(1, m.max_hp), m.name))
        return tuple(members)

    async def _advanced(self, session, nucleus, number: int) -> tuple[int, bool] | None:
        """No primeiro turno depois de um Núcleo vencido: a Fase e se ela acabou de mudar."""
        if number > 1:
            return None
        beaten = (
            await session.scalars(
                select(VeuEventNucleus.phase).where(
                    VeuEventNucleus.occurrence_id == nucleus.occurrence_id,
                    VeuEventNucleus.id != nucleus.id,
                    VeuEventNucleus.state == ev.NucleusState.RESOLVIDA.value,
                )
            )
        ).all()
        if not beaten:
            return None
        return nucleus.phase, nucleus.phase not in beaten

    async def fight_screen(self, actor: int, *, now: datetime | None = None) -> NucleusScreen:
        """A luta em que o jogador está; ``not_in_nucleus`` se ele não está em nenhuma."""
        now = (now or datetime.now(UTC)).astimezone(UTC)
        async with self.sessions() as session:
            character = await self._character(session, actor)
            occurrence = await self._running(session)
            participant = await session.get(VeuEventParticipant, (occurrence.id, character.id))
            if (
                participant is None
                or participant.voluntary_exit
                or participant.current_nucleus_id is None
            ):
                raise VeuEventError("not_in_nucleus")
            nucleus = await session.get(VeuEventNucleus, participant.current_nucleus_id)
            round_ = await session.scalar(
                select(VeuEventRound)
                .where(VeuEventRound.nucleus_id == nucleus.id)
                .order_by(VeuEventRound.round_number.desc())
                .limit(1)
            )
            open_round = (
                round_
                if round_ is not None and round_.state == ev.RoundState.OPEN.value
                else None
            )
            group = await self._group(session, nucleus, open_round)
            mine = next((m for m in group if m.character_id == character.id), None)
            if mine is None:  # saiu da luta entre as duas leituras
                raise VeuEventError("not_in_nucleus")
            telegraphs: set[str] = set()
            if open_round is not None:
                telegraphs = set(
                    await session.scalars(
                        select(VeuEventEnemyDecision.enemy_key).where(
                            VeuEventEnemyDecision.round_id == open_round.id,
                            VeuEventEnemyDecision.telegraph_key.is_not(None),
                        )
                    )
                )
            last = await session.scalar(
                select(VeuEventRound)
                .where(
                    VeuEventRound.nucleus_id == nucleus.id,
                    VeuEventRound.state == ev.RoundState.RESOLVED.value,
                )
                .order_by(VeuEventRound.round_number.desc())
                .limit(1)
            )
            enemies = self._enemies(nucleus)
            number = round_.round_number if round_ is not None else 1
            return NucleusScreen(
                occurrence.id,
                nucleus.nucleus_key,
                nucleus.phase,
                number,
                _seconds(open_round.decision_deadline, now) if open_round else 0,
                enemies,
                character.id,
                mine.name,
                character.character_class,
                mine.hp,
                mine.max_hp,
                await self._art_slots(session, character),
                mine.acted,
                number < participant.acts_from_round,
                tuple(enemy.code for enemy in enemies if enemy.code in telegraphs),
                tuple(last.result.get("history", ())) if last is not None else (),
                group,
                await self._advanced(session, nucleus, number),
                await self.service.recharge(session, nucleus.id, character, participant, number),
            )

    async def _art_slots(self, session, character) -> tuple[tuple[int, str], ...]:
        arts = await load_active_art_configuration(session, character, lock_rows=False)
        equipment = await load_equipment_configuration(session, character)
        ids = tuple(arts.art_ids)
        actions = class_player_actions(
            character.character_class, ids, selected_path=equipment.selected_path
        )
        return tuple(
            (slot, actions[art_id].name if art_id in actions else f"Arte {slot}")
            for slot, art_id in enumerate(ids, start=1)
        )

    async def outcome(
        self, actor: int, occurrence_id: UUID | None = None, *, now: datetime | None = None
    ) -> PanelView | FallView | None:
        """Como a luta acabou para o jogador; ``None`` se ele luta ou saiu por vontade.

        Evento encerrado: a mesma visão ``final`` do painel, só depois do acerto da recompensa
        (antes disso, ``PanelView("settling")``). Sem ``occurrence_id``: o evento em andamento.
        """
        now = (now or datetime.now(UTC)).astimezone(UTC)
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if occurrence_id is None:
                occurrence = await self._running(session)
            else:
                occurrence = await session.get(VeuEventOccurrence, occurrence_id)
            if occurrence is None:
                return None
            participant = await session.get(VeuEventParticipant, (occurrence.id, character.id))
            if participant is None:
                return None
            if occurrence.state != ev.EventState.EM_ANDAMENTO.value:
                if participant.settled_at is None:
                    return PanelView("settling")
                return await self._final_view(session, character, occurrence)
            if participant.voluntary_exit or participant.current_nucleus_id is not None:
                return None
            if participant.hp is not None and participant.hp <= 0:
                kind = "defeat"
            elif participant.nucleus_removed_at is not None:
                kind = "idle"
            else:
                return None
            nucleus = await self._open_nucleus(session, occurrence)
            number = None
            group: tuple[GroupMember, ...] = ()
            history: tuple[dict, ...] = ()
            if nucleus is not None:
                rounds = (
                    await session.scalars(
                        select(VeuEventRound)
                        .where(VeuEventRound.nucleus_id == nucleus.id)
                        .order_by(VeuEventRound.round_number.desc())
                        .limit(2)
                    )
                ).all()
                open_round = next(
                    (r for r in rounds if r.state == ev.RoundState.OPEN.value), None
                )
                last = next(
                    (r for r in rounds if r.state == ev.RoundState.RESOLVED.value), None
                )
                number = rounds[0].round_number if rounds else None
                group = await self._group(session, nucleus, open_round)
                if last is not None:
                    history = tuple(last.result.get("history", ()))
            wait = participant.reentry_available_at
            return FallView(
                kind,
                occurrence.id,
                self._enemies(nucleus),
                number or 1,
                _seconds(wait, now) if kind == "defeat" and wait is not None else 0,
                character.id,
                group,
                history,
                fallen_from(character, f"veu:{occurrence.id}") if kind == "defeat" else 0,
            )

    async def _rankings(self, session, occurrence_id: UUID) -> tuple[RankingLine, ...]:
        """Top 3 por categoria: soma as medidas de cada rodada. Empate: quem chegou antes."""
        rounds = (
            await session.scalars(
                select(VeuEventRound.result)
                .where(
                    VeuEventRound.occurrence_id == occurrence_id,
                    VeuEventRound.state == ev.RoundState.RESOLVED.value,
                )
                .order_by(VeuEventRound.resolved_at, VeuEventRound.id)
            )
        ).all()
        totals: dict[str, list[int]] = {}
        reached: dict[tuple[str, int], int] = {}
        for index, result in enumerate(rounds):
            for key, values in (result or {}).get("metrics", {}).items():
                mine = totals.setdefault(key, [0, 0, 0])
                for position, value in enumerate(values):
                    if value > 0:
                        mine[position] += int(value)
                        reached[(key, position)] = index
        names = await self._names(session, totals)
        classes = await character_classes_of(session, [UUID(key) for key in names])
        lines = []
        for position, category in enumerate(RANKING_CATEGORIES):
            ranked = sorted(
                (key for key, values in totals.items() if values[position] > 0 and key in names),
                key=lambda key: (-totals[key][position], reached[(key, position)], names[key]),
            )
            lines.extend(
                RankingLine(
                    category,
                    place,
                    names[key][1],
                    totals[key][position],
                    names[key][0] or None,
                    classes.get(UUID(key)),
                    UUID(key),
                )
                for place, key in enumerate(ranked[:RANKING_TOP], start=1)
            )
        return tuple(lines)

    @staticmethod
    async def _names(session, keys) -> dict[str, tuple[str, str]]:
        """id -> (tag da Guilda ou "", nome)."""
        ids = []
        for key in keys:
            try:
                ids.append(UUID(str(key)))
            except ValueError:
                continue
        if not ids:
            return {}
        rows = (
            await session.execute(select(Character.id, Character.name).where(Character.id.in_(ids)))
        ).all()
        tags = await guild_tags_of(session, ids)
        return {str(row[0]): (tags.get(row[0]) or "", row[1]) for row in rows}

    async def names(self, keys) -> dict[str, str]:
        async with self.sessions() as session:
            found = await self._names(session, keys)
        return {key: tagged_label(tag or None, name) for key, (tag, name) in found.items()}

    async def community_notice(self, occurrence_id: UUID) -> CommunityNoticeView | None:
        """O que os avisos do grupo mostram: quantos lutaram, ranking e o Núcleo aberto."""
        async with self.sessions() as session:
            occurrence = await session.get(VeuEventOccurrence, occurrence_id)
            if occurrence is None:
                return None
            fighters = await session.scalar(
                select(func.count())
                .select_from(VeuEventParticipant)
                .where(VeuEventParticipant.occurrence_id == occurrence_id)
            )
            return CommunityNoticeView(
                int(fighters or 0),
                await self._rankings(session, occurrence_id),
                self._enemies(await self._open_nucleus(session, occurrence)),
            )

    async def consumable_options(self, actor: int) -> list[tuple[str, str, int]]:
        """Consumíveis do cinto que o Véu aceita: (id, nome, quantidade)."""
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

    async def _art_mode(self, session, character, slot: int):
        """Modo de alvo da Arte no slot, pelo motor existente (``None`` sem Arte)."""
        arts = await load_active_art_configuration(session, character, lock_rows=False)
        ids = list(arts.art_ids)
        if not 0 < slot <= len(ids):
            return None
        equipment = await load_equipment_configuration(session, character)
        actions = class_player_actions(
            character.character_class, tuple(ids), selected_path=equipment.selected_path
        )
        action = actions.get(ids[slot - 1])
        if action is None:
            return None
        return action.target_mode

    async def art_mode(self, actor: int, slot: int):
        async with self.sessions() as session:
            character = await self._character(session, actor)
            return await self._art_mode(session, character, slot)

    async def allies(self, actor: int, limit: int = 8) -> list[GroupMember]:
        """Alvos de Arte aliada: os outros na mesma luta, menos vida primeiro."""
        view = await self.fight_screen(actor)
        return [m for m in view.group if m.character_id != view.self_id][:limit]

    async def current_round(self, nucleus_key: str):
        """Rodada em aberto do Núcleo da ocorrência em andamento (ou ``None``)."""
        async with self.sessions() as session:
            occurrence = await session.scalar(
                select(VeuEventOccurrence).where(
                    VeuEventOccurrence.server_id == self.service.server_id,
                    VeuEventOccurrence.state == ev.EventState.EM_ANDAMENTO.value,
                )
            )
            if occurrence is None:
                return None
            nucleus = await session.scalar(
                select(VeuEventNucleus).where(
                    VeuEventNucleus.occurrence_id == occurrence.id,
                    VeuEventNucleus.nucleus_key == nucleus_key,
                )
            )
            if nucleus is None:
                return None
            row = await session.scalar(
                select(VeuEventRound).where(
                    VeuEventRound.nucleus_id == nucleus.id,
                    VeuEventRound.state == ev.RoundState.OPEN.value,
                )
            )
            return None if row is None else (occurrence.id, row)
