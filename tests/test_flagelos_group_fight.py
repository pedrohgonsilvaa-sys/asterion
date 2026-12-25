"""Luta em grupo contra o Flagelo sobre PostgreSQL real: tela viva e fim da luta."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy import select, update

from asterion.application.flagelos import REWARD_TOPIC, FlageloService
from asterion.application.outbox import OUTBOX_HANDLERS
from asterion.bot.flagelo_handlers import _combat_timer, register_flagelo_rewards
from asterion.domain import flagelos as fl
from asterion.infrastructure.db.models import (
    CharacterNotificationPreference,
    FlageloEvent,
    FlageloParticipant,
    OutboxMessage,
)
from tests.flagelo_open_round import open_or_current
from tests.test_flagelos_service import SERVER, T0, FakeSimulator, _characters, _spawn


@pytest.fixture
def service(database) -> FlageloService:
    return FlageloService(database[1], SERVER, FakeSimulator())


async def _set(database, model, **values):
    async with database[1].begin() as session:
        await session.execute(update(model).values(**values))


async def _tick(service, actor, event_id):
    refresh, _ = _combat_timer(service)(SimpleNamespace(chat=SimpleNamespace(id=actor)), event_id)
    return await refresh()


async def test_everyone_fights_in_the_same_round_and_sees_each_other(service, database):
    players = await _characters(database, 3)
    event = await _spawn(database, service)
    for actor, _ in players:
        await service.enter(actor, now=T0)
    (ana, ana_id), (bia, _), (caio, _) = players
    view = await service.combat_screen(ana, now=T0)
    assert (len(view.group), view.self_id) == (3, ana_id)
    assert not any(member.acted for member in view.group)

    await service.register_action(ana, view.round_number, "attack", now=T0)
    seen = await service.combat_screen(caio, now=T0)
    assert [m.acted for m in seen.group if m.character_id == ana_id] == [True]
    assert seen.round_number == view.round_number and not seen.acted

    await service.register_action(bia, view.round_number, "defend", now=T0)
    await service.register_action(caio, view.round_number, "attack", now=T0)
    # Todos agiram: os golpes caem juntos e o próximo turno já está aberto para todos.
    after = await service.combat_screen(ana, now=T0)
    assert after.round_number == view.round_number + 1 and after.seconds_left > 0
    assert after.boss_hp == event.hp_current - 200
    actions = [item for item in after.history if item["kind"] == "player_action"]
    assert len(actions) == 3


async def test_who_does_not_act_loses_the_opportunity(service, database):
    (ana, _), (_bia, bia_id) = players = await _characters(database, 2)
    await _spawn(database, service)
    for actor, _ in players:
        await service.enter(actor, now=T0)
    round_ = await open_or_current(service, T0)
    await service.register_action(ana, round_.round_number, "attack", now=T0)
    assert await service.resolve_round(round_.id, now=T0 + fl.DECISION_WINDOW)
    view = await service.combat_screen(ana, now=T0 + fl.DECISION_WINDOW)
    idle = [item["character"] for item in view.history if item["kind"] == "player_idle"]
    assert idle == [str(bia_id)]


async def test_the_group_is_ordered_by_the_lowest_life(service, database):
    players = await _characters(database, 3)
    await _spawn(database, service)
    for actor, _ in players:
        await service.enter(actor, now=T0)
    async with database[1].begin() as session:
        for (_, character_id), hp in zip(players, (400, 90, 250), strict=True):
            await session.execute(
                update(FlageloParticipant)
                .where(FlageloParticipant.character_id == character_id)
                .values(hp=Decimal(hp))
            )
    view = await service.combat_screen(players[0][0], now=T0)
    assert [member.hp for member in view.group] == [90, 250, 400]
    allies = await service.allies(players[0][0])
    assert [ally.hp for ally in allies] == [90, 250]


async def test_the_watched_screen_turns_into_the_victory_with_the_reward(service, database):
    (ana, ana_id), (bia, _) = players = await _characters(database, 2)
    event = await _spawn(database, service)
    for actor, _ in players:
        await service.enter(actor, now=T0)
    now = T0
    # Um resultado basta (autor, 2026-12-25): Ana só ataca; Bia entra e não faz nada.
    await _set(database, FlageloEvent, hp_current=1)
    round_ = await open_or_current(service, now)
    await service.register_action(ana, round_.round_number, "attack", now=now)
    now += fl.DECISION_WINDOW
    assert await service.resolve_round(round_.id, now=now)

    won = await _tick(service, ana, event.id)
    assert "<b>Flagelo Derrotado</b>" in won.screen.text and won.seconds is None
    assert "🏆 <b>Ranking</b>" in won.screen.text and "🎁 <b>Recompensas:</b>" in won.screen.text
    # Quem participou pouco vê o porquê, sem Recompensas.
    little = await _tick(service, bia, event.id)
    assert "outras mãos" in little.screen.text and "Recompensas" not in little.screen.text
    # A tela liquidou a recompensa; o job não paga de novo.
    assert await service.settle(event.id, now=now) == 0
    again = await service.outcome(ana, event.id, now=now)
    assert again.reward and again.reward["xp"] == (await service.outcome(ana, now=now)).reward["xp"]
    # Um botão antigo, horas depois, não reabre a vitória.
    assert await service.outcome(ana, now=now + timedelta(hours=2)) is None

    notice = await service.notice_view(event.id)
    assert (notice.region_id, notice.fighters) == ("tdo", 2) and notice.rankings
    # O aviso do grupo mostra a recompensa-base e quem levou a peça do set, igual ao que foi pago.
    assert notice.reward["xp"] == again.reward["xp"]
    assert notice.reward["crowns"] == again.reward["crowns"]
    base = {(item["name"], item["quantity"]) for item in notice.reward["items"]}
    assert len(base) == 4  # 3 materiais da Região, com o nome de cada um, e o Fragmento
    assert {name for name, _ in base} <= {item["name"] for item in again.reward["items"]}
    piece = again.reward["equipment"]
    assert notice.equipment[2:] == (piece["name"], piece["rarity"])


class _Bot:
    def __init__(self):
        self.sent = []

    async def send_message(self, **kwargs):
        self.sent.append(kwargs)


async def test_each_rewarded_participant_gets_one_private_message(service, database):
    (ana, ana_id), (bia, _) = players = await _characters(database, 2)
    event = await _spawn(database, service)
    for actor, _ in players:
        await service.enter(actor, now=T0)
    await _set(database, FlageloEvent, hp_current=1)
    round_ = await open_or_current(service, T0)
    await service.register_action(ana, round_.round_number, "attack", now=T0)
    now = T0 + fl.DECISION_WINDOW
    assert await service.resolve_round(round_.id, now=now)
    await service.settle(event.id, now=now)
    await service.settle(event.id, now=now)

    async with database[1]() as session:
        payloads = (
            await session.scalars(
                select(OutboxMessage.payload).where(OutboxMessage.topic == REWARD_TOPIC)
            )
        ).all()
    # Só Ana teve resultado; liquidar de novo não repete a mensagem.
    assert payloads == [{"event_id": str(event.id), "telegram_id": ana}]

    deliver = register_flagelo_rewards(service)
    assert OUTBOX_HANDLERS[REWARD_TOPIC] is deliver
    bot = _Bot()
    await deliver(payloads[0], bot=bot)
    (sent,) = bot.sent
    assert sent["chat_id"] == ana and "🎁 <b>Recompensas:</b>" in sent["text"]
    assert "XP" in sent["text"] and sent["parse_mode"] == "HTML" and sent["reply_markup"]

    # Quem desligou os avisos de Eventos não recebe a mensagem.
    async with database[1].begin() as session:
        session.add(
            CharacterNotificationPreference(
                character_id=ana_id, category="events", enabled=False
            )
        )
    await deliver(payloads[0], bot=bot)
    assert len(bot.sent) == 1


async def test_defeat_waits_for_the_end_and_becomes_the_victory(service, database):
    (ana, ana_id), (bia, _) = players = await _characters(database, 2)
    event = await _spawn(database, service)
    for actor, _ in players:
        await service.enter(actor, now=T0)
    async with database[1].begin() as session:
        await session.execute(
            update(FlageloParticipant)
            .where(FlageloParticipant.character_id == ana_id)
            .values(hp=Decimal(1))
        )
    now = T0
    for _ in range(12):  # até o Flagelo acertar a Ana
        if await service.outcome(ana, event.id, now=now) is not None:
            break
        round_ = await open_or_current(service, now)
        await service.register_action(bia, round_.round_number, "defend", now=now)
        await service.register_action(ana, round_.round_number, "attack", now=now)
        now += timedelta(seconds=1)
        async with database[1].begin() as session:
            await session.execute(
                update(FlageloParticipant)
                .where(
                    FlageloParticipant.character_id == ana_id,
                    FlageloParticipant.in_combat.is_(True),
                )
                .values(hp=Decimal(1))
            )
    lost = await _tick(service, ana, event.id)
    assert "Reerguer" in lost.screen.keyboard.inline_keyboard[0][0].text and lost.seconds
    # Quem segue de pé continua na luta e lê no Histórico que a Ana caiu.
    fighting = (await _tick(service, bia, event.id)).screen
    assert " caiu!" in fighting.text
    assert "Reerguer" not in fighting.keyboard.inline_keyboard[0][0].text

    await _set(database, FlageloEvent, hp_current=1)
    round_ = await open_or_current(service, now)
    await service.register_action(bia, round_.round_number, "attack", now=now)
    assert "<b>Flagelo Derrotado</b>" in (await _tick(service, ana, event.id)).screen.text


async def test_idle_exit_has_its_own_screen_and_leaving_does_not(service, database):
    (ana, _), (bia, _) = players = await _characters(database, 2)
    event = await _spawn(database, service)
    for actor, _ in players:
        await service.enter(actor, now=T0)
    now = T0
    for _ in range(fl.INACTIVE_ROUNDS):
        round_ = await open_or_current(service, now)
        await service.register_action(ana, round_.round_number, "attack", now=now)
        now += fl.DECISION_WINDOW
        await service.resolve_round(round_.id, now=now)
    assert "Combate Abandonado" in (await _tick(service, bia, event.id)).screen.text
    await service.leave(ana, now=now)
    assert await _tick(service, ana, event.id) is None
    # Voltou à luta: a tela de saída deixa de valer.
    await service.enter(bia, now=now + fl.REENTRY_DELAY)
    assert await service.outcome(bia, event.id) is None
