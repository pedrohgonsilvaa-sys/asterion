"""O Líder puxa o Grupo: quem segue entra direto, os outros recebem um convite.

``pull_group`` serve às atividades em que cada integrante entra por conta própria (Flagelo
e Ruptura do Véu). ``GroupStarter`` serve às lutas de lista fechada (Caçada em Grupo pelo
Desbravar, Provação do Juramento e Crônica), em que todos precisam começar juntos.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable, Iterable
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, Chat, Message

from asterion.application.chronicle import ChronicleError
from asterion.application.group_hunts import GroupHuntUnlockBlocked
from asterion.application.groups import (
    ACTIVITY_CONFIRMATION_TTL,
    ActivityProposalView,
    GroupError,
    GroupService,
    PullTarget,
)
from asterion.application.oaths import OATH_ACTIVITY_TYPE, OathError
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.groups_ui import (
    answer_keyboard,
    call_emoji,
    call_place,
    call_title,
    render_call_empty,
    render_call_waiting,
    revision36,
)
from asterion.bot.invite_notices import send_answer_notice

logger = logging.getLogger(__name__)

HUNT_ACTIVITY = "hunt_group"
CHRONICLE_ACTIVITY = "chronicle_encounter"
# A luta começa um pouco antes de a confirmação vencer no banco (60 s).
CALL_SECONDS = int(ACTIVITY_CONFIRMATION_TTL.total_seconds()) - 5

NOT_HERE = "não está no mesmo lugar ou não cumpre os requisitos"
STATUS_REASONS = {
    "flagelo": "está contra o Flagelo",
    "busy": "está em outra atividade",
    "down": "está caído",
    "away": "está ausente",
}


class PullRefused(Exception):
    """O integrante não pode entrar agora; ``reason`` aparece para o Líder."""

    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)


Join = Callable[[int], Awaitable[Screen]]
Undo = Callable[[int], Awaitable[object]]


def private_message(bot: Bot, telegram_id: int) -> Message:
    """Âncora para ``present`` enviar uma tela nova ao chat privado de outro jogador."""
    return Message(
        message_id=0, date=datetime.now(UTC), chat=Chat(id=telegram_id, type="private")
    ).as_(bot)


def left_out(targets: Iterable[PullTarget]) -> list[str]:
    """Quem ficou de fora e o motivo, para o Líder."""
    return [
        f"⛔ {target.name} {STATUS_REASONS[target.status]}."
        for target in targets
        if target.status in STATUS_REASONS
    ]


async def send_summary(bot: Bot, actor: int, lines: list[str]) -> None:
    if lines:
        await send_answer_notice(bot, actor, "👥 Grupo\n\n" + "\n".join(lines))


async def pull_group(
    bot: Bot,
    groups: GroupService,
    actor: int,
    *,
    emoji: str,
    title: str,
    enter_callback: str,
    join: Join,
    undo: Undo,
    images: dict[str, str],
) -> None:
    """Chamar só depois de o Líder já estar na atividade. Quem não é Líder não puxa ninguém."""
    targets = await groups.pull_targets(actor)
    lines = []
    for target in targets:
        if target.status == "pull":
            try:
                screen = await join(target.telegram_id)
            except PullRefused as refused:
                lines.append(f"⛔ {target.name} {refused.reason}.")
                continue
            except Exception:  # noqa: BLE001 - um integrante nunca trava os outros
                logger.exception("group pull failed")
                lines.append(f"⛔ {target.name} não conseguiu entrar.")
                continue
            try:
                await present(private_message(bot, target.telegram_id), screen, images)
            except TelegramAPIError:
                # Sem a tela ele não pode jogar: sai da luta em vez de ficar parado nela.
                try:
                    await undo(target.telegram_id)
                except Exception:  # noqa: BLE001 - ex.: o Flagelo caiu neste instante
                    logger.exception("group pull undo failed")
                lines.append(f"⛔ {target.name} não recebeu a luta: o Telegram não entregou.")
                continue
            lines.append(f"✅ {target.name} entrou com você.")
        elif target.status in {"invite", "away"}:
            # Este aviso não some sozinho: ao aceitar, ele mesmo vira a tela da luta.
            with suppress(TelegramAPIError):
                await bot.send_message(
                    target.telegram_id,
                    f"{emoji} {target.leader_name} chamou você para {title}.",
                    reply_markup=answer_keyboard(enter_callback, "group:dismiss"),
                )
            absent = " ausente," if target.status == "away" else ""
            lines.append(f"📨 {target.name}{absent} recebeu o convite.")
        else:
            lines.extend(left_out([target]))
    await send_summary(bot, actor, lines)


async def notify_proposal(bot: Bot, groups: GroupService, proposal: ActivityProposalView) -> None:
    """Avisa quem ainda precisa responder à chamada do Líder, com Aceitar e Recusar."""
    waiting = [p for p in proposal.participants if p.response == "pending"]
    contacts = await groups.contacts([p.character_id for p in waiting])
    proposer = next(
        (
            f"[{p.guild_tag}] {p.name}" if p.guild_tag else p.name
            for p in proposal.participants
            if p.character_id == proposal.proposer_character_id
        ),
        "O líder",
    )
    place = call_place(proposal)
    seconds = int(ACTIVITY_CONFIRMATION_TTL.total_seconds())
    token = f"{proposal.proposal_id.hex}:{revision36(proposal.revision)}"
    for participant in waiting:
        await send_answer_notice(
            bot,
            contacts.get(participant.character_id),
            f"{call_emoji(proposal)} {proposer} chamou você para {call_title(proposal)}"
            + (f" em {place}" if place else "")
            + f". Responda em até {seconds} segundos.",
            answer_keyboard(f"group:proposal:yes:{token}", f"group:proposal:no:{token}"),
            seconds=seconds,
        )


@dataclass(slots=True)
class _Call:
    """O que a chamada precisa lembrar até começar: a tela do Líder e quem ficou de fora."""

    message: Message | None
    notes: list[str] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class Launch:
    """``handled`` False: ninguém pôde ser chamado e nada começou; ``notes`` diz o porquê."""

    handled: bool
    notes: tuple[str, ...] = ()
    is_leader: bool = True


async def acknowledge_road(road, actor: int):
    """Confirma os resultados pendentes (luta e Desbravar), que impediriam uma luta nova."""
    view = await road.resume(actor)
    for _ in range(4):
        if view is None:
            break
        if view.kind == "hunt_defeat":
            view = await road.acknowledge_defeat(actor)
        elif view.kind == "hunt_victory":
            view = await road.acknowledge_result(actor)
        elif view.kind == "exploration" and view.attempt_id is not None:
            view = await road.acknowledge_result(actor, view.attempt_id)
        else:
            break
    return view


class GroupStarter:
    """Chama o Grupo para uma luta de lista fechada e a abre no chat de cada um."""

    def __init__(
        self, groups: GroupService, images: dict[str, str], *, road=None, oaths=None, chronicle=None
    ):
        self.groups = groups
        self.images = images
        self.road = road
        self.oaths = oaths
        self.chronicle = chronicle
        self._calls: dict[UUID, _Call] = {}
        self._locks: dict[UUID, asyncio.Lock] = {}
        self._timers: set[asyncio.Task] = set()

    # ------------------------------------------------------------------- entradas

    async def desbravar(self, query: CallbackQuery) -> Launch:
        """Desbravar do Líder: o Grupo inteiro cai na mesma luta."""

        async def propose(actor: int, ids: tuple[UUID, ...]):
            return await self.groups.propose_activity(
                actor,
                activity_type=HUNT_ACTIVITY,
                participant_character_ids=ids,
                eligibility_resolver=self.road.group_hunts.eligibility,
                context_payload=await self.road.group_hunts.desbravar_payload(actor, ids),
            )

        return await self._launch(query, propose)

    async def oath(self, query: CallbackQuery) -> Launch:
        async def propose(actor: int, ids: tuple[UUID, ...]):
            return await self.groups.propose_activity(
                actor,
                activity_type=OATH_ACTIVITY_TYPE,
                participant_character_ids=ids,
                eligibility_resolver=self.oaths.eligibility,
                context_payload=await self.oaths.group_proposal(actor),
            )

        return await self._launch(query, propose)

    async def chronicle_fight(self, query: CallbackQuery, chapter: int, slot: int) -> Launch:
        async def propose(actor: int, ids: tuple[UUID, ...]):
            return await self.chronicle.propose_group(actor, chapter, slot, members=ids)

        return await self._launch(query, propose)

    # --------------------------------------------------------------------- chamada

    async def _launch(self, query: CallbackQuery, propose) -> Launch:
        actor, bot = query.from_user.id, query.bot
        group = await self.groups.group(actor)
        if group is None or not group.is_leader:
            return Launch(False, is_leader=False)
        targets = await self.groups.pull_targets(actor)
        # Ausente não entra em luta de lista fechada: todos esperariam a vez dele.
        called = [target for target in targets if target.status in {"pull", "invite"}]
        notes = left_out(targets)
        if not called:
            return Launch(False, tuple(notes))
        # Chamar de novo encerra a chamada anterior do próprio Líder.
        await self.groups.cancel_own_proposals(actor)
        if self.road is not None:
            # O Líder também: quem está num Local antigo volta ao hub, e todos precisam
            # estar no mesmo lugar.
            for telegram_id in (actor, *(target.telegram_id for target in called)):
                await acknowledge_road(self.road, telegram_id)
        ids = (group.viewer_character_id, *(target.character_id for target in called))
        try:
            proposal = await propose(actor, ids)
        except GroupHuntUnlockBlocked as blocked:
            reason = blocked.user_message.rsplit("\n", 1)[-1]
            return Launch(False, (*notes, f"⛔ {reason}"))
        except GroupError as error:
            if error.code not in {
                "group_roster_size_invalid", "hunt_unavailable", "participant_busy",
                "proposer_ineligible",
            }:
                raise
            return Launch(
                False, (*notes, *(f"⛔ {target.name} {NOT_HERE}." for target in called))
            )
        if not isinstance(proposal, ActivityProposalView):
            # Crônica arquivada: a luta já começou só com o Líder.
            screen = await self._screen(CHRONICLE_ACTIVITY, actor)
            await self._show_leader(bot, actor, query.message, screen)
            return Launch(True)
        names = {target.character_id: target for target in called}
        notes.extend(
            f"⛔ {names[p.character_id].name} {NOT_HERE}."
            for p in proposal.participants
            if p.eligibility == "ineligible" and p.character_id in names
        )
        if not any(p.response == "pending" for p in proposal.participants):
            await self.groups.cancel_own_proposals(actor)
            return Launch(False, tuple(notes))
        now = self._now(proposal.activity_type)
        for participant in proposal.participants:
            target = names.get(participant.character_id)
            if participant.response == "pending" and target.status == "pull":
                # Quem segue o Líder já consentiu ao ligar 🔔.
                proposal = await self.groups.respond_activity(
                    target.telegram_id,
                    proposal.proposal_id,
                    expected_revision=proposal.revision,
                    accept=True,
                    now=now,
                )
        message = query.message if isinstance(query.message, Message) else None
        self._calls[proposal.proposal_id] = _Call(message, notes)
        if proposal.status == "ready":
            await self._begin(bot, proposal)
            return Launch(True)
        await self._show_leader(bot, actor, message, render_call_waiting(proposal))
        await notify_proposal(bot, self.groups, proposal)
        timer = asyncio.create_task(self._time_out(bot, proposal.proposal_id))
        self._timers.add(timer)
        timer.add_done_callback(self._timers.discard)
        return Launch(True)

    async def _time_out(self, bot: Bot, proposal_id: UUID) -> None:
        await asyncio.sleep(CALL_SECONDS)
        try:
            await self._advance(bot, await self.groups.withdraw_participants(proposal_id))
        except Exception:  # noqa: BLE001 - tarefa solta: o erro não pode sumir em silêncio
            logger.exception("group call timeout failed")

    async def answer(self, query: CallbackQuery, proposal_id: UUID, accept: bool) -> str:
        """Resposta do convidado; devolve o texto curto para ele."""
        actor = query.from_user.id
        proposal = await self.groups.activity_proposal(actor, proposal_id)
        proposal = await self._current(actor, proposal)
        if proposal.status != "pending" or proposal.viewer_response != "pending":
            return "Essa chamada já terminou."
        if accept:
            if self.road is not None:
                await acknowledge_road(self.road, actor)
            proposal = await self.groups.respond_activity(
                actor,
                proposal_id,
                expected_revision=proposal.revision,
                accept=True,
                now=self._now(proposal.activity_type),
            )
        else:
            contacts = await self.groups.contacts([p.character_id for p in proposal.participants])
            mine = [character for character, telegram in contacts.items() if telegram == actor]
            name = next(
                (p.name for p in proposal.participants if p.character_id in mine), "Um integrante"
            )
            self._calls.setdefault(proposal_id, _Call(None)).notes.append(f"❌ {name} recusou.")
            proposal = await self.groups.withdraw_participants(proposal_id, mine)
        await self._advance(query.bot, proposal)
        return "Você aceitou." if accept else "Você recusou."

    async def start_now(self, query: CallbackQuery, proposal_id: UUID) -> bool:
        """⚔️ Começar Agora: segue com quem já aceitou."""
        proposal = await self.groups.activity_proposal(query.from_user.id, proposal_id)
        contacts = await self.groups.contacts([proposal.proposer_character_id])
        if (
            contacts.get(proposal.proposer_character_id) != query.from_user.id
            or proposal.status not in {"pending", "ready"}
        ):
            return False
        if isinstance(query.message, Message):
            self._calls.setdefault(proposal_id, _Call(None)).message = query.message
        if proposal.status == "pending":
            proposal = await self.groups.withdraw_participants(proposal_id)
        await self._advance(query.bot, proposal)
        return True

    async def cancel(self, query: CallbackQuery, proposal_id: UUID) -> None:
        proposal = await self.groups.activity_proposal(query.from_user.id, proposal_id)
        self._forget(proposal_id)
        await self.groups.cancel_own_proposals(query.from_user.id)
        await self._show_leader(
            query.bot,
            query.from_user.id,
            query.message if isinstance(query.message, Message) else None,
            render_call_empty("Você cancelou a chamada.", self._solo_callback(proposal)),
        )

    # ---------------------------------------------------------------------- início

    async def _advance(self, bot: Bot, proposal: ActivityProposalView) -> None:
        if proposal.status == "ready":
            await self._begin(bot, proposal)
            return
        contacts = await self.groups.contacts([proposal.proposer_character_id])
        leader = contacts.get(proposal.proposer_character_id)
        call = self._calls.get(proposal.proposal_id)
        if leader is None:
            return
        if proposal.status == "cancelled" and proposal.cancel_reason == "nobody_accepted":
            self._forget(proposal.proposal_id)
            await self._show_leader(
                bot,
                leader,
                call.message if call else None,
                render_call_empty(
                    "Ninguém do grupo entrou desta vez.",
                    self._solo_callback(proposal),
                    call.notes if call else (),
                ),
            )
        elif proposal.status == "pending" and call is not None and call.message is not None:
            await self._show_leader(bot, leader, call.message, render_call_waiting(proposal))

    async def _begin(self, bot: Bot, proposal: ActivityProposalView) -> None:
        roster = [p for p in proposal.participants if p.response == "accepted"]
        contacts = await self.groups.contacts([p.character_id for p in roster])
        leader = contacts.get(proposal.proposer_character_id)
        lock = self._locks.setdefault(proposal.proposal_id, asyncio.Lock())
        async with lock:
            if leader is None:
                return
            # Duas respostas no mesmo instante: só a primeira abre a luta.
            current = await self.groups.activity_proposal(leader, proposal.proposal_id)
            current = await self._current(leader, current)
            if current.status != "ready":
                return
            started, error = False, "A chamada venceu ou alguém mudou de lugar."
            try:
                started = await self._start(leader, current)
            except (GroupError, OathError, ChronicleError):
                logger.info("group activity did not start", exc_info=True)
        call = self._calls.get(proposal.proposal_id) or _Call(None)
        self._forget(proposal.proposal_id)
        kind = proposal.activity_type
        if not started:
            await self.groups.cancel_own_proposals(leader)
            for participant in roster:
                telegram = contacts.get(participant.character_id)
                if telegram is not None and telegram != leader:
                    await send_answer_notice(bot, telegram, "👥 A luta em grupo não começou.")
            await self._show_leader(
                bot,
                leader,
                call.message,
                render_call_empty(error, self._solo_callback(proposal), call.notes),
            )
            return
        await self._show_leader(bot, leader, call.message, await self._screen(kind, leader))
        lines = []
        for participant in roster:
            telegram = contacts.get(participant.character_id)
            if telegram is None or telegram == leader:
                continue
            name = (
                f"[{participant.guild_tag}] {participant.name}"
                if participant.guild_tag
                else participant.name
            )
            try:
                screen = await self._screen(kind, telegram)
                if screen is not None:
                    await present(private_message(bot, telegram), screen, self.images)
                lines.append(f"✅ {name} entrou com você.")
            except Exception:  # noqa: BLE001 - um integrante nunca trava os outros
                logger.exception("group fight delivery failed")
                lines.append(f"⚠️ {name} entrou, mas o Telegram não entregou a luta.")
        await send_summary(bot, leader, [*lines, *call.notes])

    async def _start(self, leader: int, proposal: ActivityProposalView) -> bool:
        if proposal.activity_type == HUNT_ACTIVITY:
            owner, create = self.road.group_hunts, self.road.group_hunts.create_activity
        elif proposal.activity_type == OATH_ACTIVITY_TYPE:
            owner, create = self.oaths, self.oaths.create_activity
        else:
            owner, create = self.chronicle, self.chronicle.create_group_activity
        result = await self.groups.start_activity(
            leader,
            proposal.proposal_id,
            expected_revision=proposal.revision,
            eligibility_resolver=owner.eligibility,
            create_activity=create,
            now=self._now(proposal.activity_type),
        )
        return result.started

    async def _screen(self, kind: str, actor: int) -> Screen | None:
        if kind == HUNT_ACTIVITY:
            from asterion.bot.road_ui import render_road

            view = await self.road.resume(actor)
            return None if view is None else render_road(view)
        if kind == OATH_ACTIVITY_TYPE:
            from asterion.bot.oath_ui import render_oath

            view = await self.oaths.foreground(actor)
            return None if view is None else render_oath(view)
        from asterion.bot.chronicle_ui import render_encounter

        view = await self.chronicle.foreground(actor)
        return None if view is None else render_encounter(view)

    # ------------------------------------------------------------------------ apoio

    async def _show_leader(
        self, bot: Bot, leader: int, message: Message | None, screen: Screen | None
    ) -> None:
        if screen is None:
            return
        try:
            await present(
                message or private_message(bot, leader),
                screen,
                self.images,
                edit=message is not None,
            )
        except TelegramAPIError:
            logger.info("group call screen not delivered to the leader", exc_info=True)

    async def _current(self, actor: int, proposal: ActivityProposalView) -> ActivityProposalView:
        """Relê no relógio da Crônica quando a proposta é dela (o serviço usa relógio próprio)."""
        now = self._now(proposal.activity_type)
        if now is None:
            return proposal
        return await self.groups.activity_proposal(actor, proposal.proposal_id, now=now)

    def _now(self, kind: str):
        return self.chronicle.clock() if kind == CHRONICLE_ACTIVITY and self.chronicle else None

    def _forget(self, proposal_id: UUID) -> None:
        self._calls.pop(proposal_id, None)
        self._locks.pop(proposal_id, None)

    @staticmethod
    def _solo_callback(proposal: ActivityProposalView) -> str | None:
        if proposal.activity_type == HUNT_ACTIVITY:
            return "tdo:explore:solo"
        if proposal.activity_type == OATH_ACTIVITY_TYPE:
            return "oath:solo"
        objective = str(proposal.context_payload.get("objective_id") or "")
        from asterion.domain.chronicle import OBJECTIVES_BY_ID

        known = OBJECTIVES_BY_ID.get(objective)
        if known is None:
            return None
        return f"cr:fight:{known.chapter}:{objective[-2:].lstrip('0')}"


__all__ = [
    "GroupStarter",
    "Launch",
    "PullRefused",
    "acknowledge_road",
    "left_out",
    "notify_proposal",
    "private_message",
    "pull_group",
    "send_summary",
]
