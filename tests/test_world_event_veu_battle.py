"""A Ruptura do Véu, nova batalha (spec v0.1.0, exceção autoral de 2026-12-11).

Rodada de 30 s com fechamento antecipado, entrada que age na rodada aberta, troca de Núcleo sem
bloqueio, Consumíveis (limite 3 por luta) e reentrada com HP cheio. PostgreSQL real.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from uuid import UUID

import pytest
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from asterion.application.belt import BeltService
from asterion.application.world_event_veu import VeuEventError, VeuEventService
from asterion.domain import consumables as cons
from asterion.domain import world_event_veu as ev
from asterion.infrastructure.db.models import (
    ConsumableStack,
    VeuEventAction,
    VeuEventEnemyDecision,
    VeuEventNucleus,
    VeuEventParticipant,
    VeuEventRound,
)
from tests.helpers.belt import OWNED, belted
from tests.test_world_event_veu_application import (  # noqa: F401  (fixture automática)
    SERVER,
    SLOT,
    _running,
    fixed_draw,
)

T = SLOT + timedelta(minutes=2)
HEAL = "consumable.heal"
PROTECTION = next(
    item.id
    for item in cons.CONSUMABLE_CATALOG.values()
    if item.family is cons.ConsumableFamily.PROTECTION
)
PURIFICATION = "consumable.purification"
ANTIDOTE = "consumable.antidote.tdo.i"
DISPELLER = "consumable.dispeller.vde.ii"
WARDING = "consumable.warding.nareth.iii"


@pytest.fixture
def svc(database) -> VeuEventService:
    return VeuEventService(database[1], SERVER)


async def _give(database, character_id: UUID, item_id: str, quantity: int = 3) -> None:
    async with database[1].begin() as session:
        session.add(
            belted(character_id, item_id, min(quantity, 3), max(0, quantity - 3))
        )


async def _quantity(database, character_id: UUID, item_id: str) -> int:
    async with database[1]() as session:
        return int(
            await session.scalar(
                select(OWNED).where(
                    ConsumableStack.character_id == character_id,
                    ConsumableStack.consumable_id == item_id,
                )
            )
            or 0
        )


async def _row(database, occurrence_id: UUID, character_id: UUID) -> VeuEventParticipant:
    async with database[1]() as session:
        return await session.get(VeuEventParticipant, (occurrence_id, character_id))


async def _set_participant(database, occurrence_id: UUID, character_id: UUID, **values) -> None:
    async with database[1].begin() as session:
        await session.execute(
            update(VeuEventParticipant)
            .where(
                VeuEventParticipant.occurrence_id == occurrence_id,
                VeuEventParticipant.character_id == character_id,
            )
            .values(**values)
        )


async def _action_count(database, character_id: UUID, action_type: str | None = None) -> int:
    query = (
        select(func.count())
        .select_from(VeuEventAction)
        .where(VeuEventAction.character_id == character_id)
    )
    if action_type is not None:
        query = query.where(VeuEventAction.action_type == action_type)
    async with database[1]() as session:
        return int(await session.scalar(query))


# --------------------------------------------------------------- entrada e rodada


@pytest.mark.asyncio
async def test_entering_without_an_open_round_opens_it_and_the_player_acts_at_once(svc, database):
    occurrence_id, (alfa, _beta) = await _running(svc, database)
    await svc.enter_nucleus(occurrence_id, alfa, "A", now=T)
    round_ = await svc.open_round(occurrence_id, "A", now=T + timedelta(seconds=1))
    assert round_.round_number == 1 and round_.state == "OPEN" and round_.opened_at == T
    assert round_.decision_deadline - round_.opened_at == ev.DECISION_WINDOW
    async with database[1]() as session:
        decisions = await session.scalar(select(func.count()).select_from(VeuEventEnemyDecision))
    assert decisions > 0  # a IA decidiu na abertura, com quem entrou presente
    action = await svc.register_action(round_.id, alfa, "attack", now=T + timedelta(seconds=1))
    assert action.created


@pytest.mark.asyncio
async def test_entering_with_an_open_round_acts_in_it_and_switching_does_not_block(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database, extra="B")
    await svc.enter_nucleus(occurrence_id, alfa, "A", now=T)
    await svc.enter_nucleus(occurrence_id, beta, "A", now=T + timedelta(seconds=5))
    assert (await _row(database, occurrence_id, beta)).acts_from_round == 1
    round_ = await svc.open_round(occurrence_id, "A", now=T + timedelta(seconds=6))
    at = T + timedelta(seconds=6)
    assert (await svc.register_action(round_.id, beta, "defend", now=at)).created
    # Quem entrou no meio da rodada não estava entre os alvos gravados na abertura.
    async with database[1]() as session:
        rows = (await session.scalars(select(VeuEventEnemyDecision))).all()
    assert rows and all(str(beta) not in row.target_ids for row in rows)
    # Troca de Núcleo: age já na rodada que abriu no destino.
    await svc.enter_nucleus(occurrence_id, beta, "B", now=T + timedelta(seconds=7))
    assert (await _row(database, occurrence_id, beta)).acts_from_round == 1
    other = await svc.open_round(occurrence_id, "B", now=T + timedelta(seconds=7))
    at = T + timedelta(seconds=8)
    assert (await svc.register_action(other.id, beta, "attack", now=at)).created


@pytest.mark.asyncio
async def test_entering_after_the_window_closed_waits_for_the_next_round(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    await svc.enter_nucleus(occurrence_id, alfa, "A", now=T)
    late = T + timedelta(seconds=31)  # a janela passou, o scheduler ainda não resolveu
    await svc.enter_nucleus(occurrence_id, beta, "A", now=late)
    assert (await _row(database, occurrence_id, beta)).acts_from_round == 2
    round_ = await svc.open_round(occurrence_id, "A", now=late)
    with pytest.raises(VeuEventError) as error:
        await svc.register_action(round_.id, beta, "attack", now=T + timedelta(seconds=20))
    assert error.value.code in {"waiting_next_round", "decision_window_closed"}


@pytest.mark.asyncio
async def test_round_closes_as_soon_as_everyone_present_acted(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    first_at = T + timedelta(seconds=3)
    await svc.register_action(round_.id, alfa, "attack", now=first_at)
    assert (await svc.get_round(round_.id)).state == "OPEN"
    second_at = T + timedelta(seconds=5)
    await svc.register_action(round_.id, beta, "defend", now=second_at)
    closed = await svc.get_round(round_.id)
    assert closed.state == "RESOLVED" and closed.resolved_at == second_at
    assert closed.decision_deadline == second_at < round_.decision_deadline
    # O banco aceita o prazo antecipado (ck_veu_round_window) e a próxima rodada abre normal.
    assert (await svc.open_round(occurrence_id, "A", now=second_at)).round_number == 2


@pytest.mark.asyncio
async def test_a_late_entrant_keeps_the_round_open_until_acting(svc, database):
    occurrence_id, (alfa, beta, gama) = await _running(svc, database, players=3)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    await svc.register_action(round_.id, alfa, "attack", now=T + timedelta(seconds=2))
    await svc.enter_nucleus(occurrence_id, gama, "A", now=T + timedelta(seconds=3))
    await svc.register_action(round_.id, beta, "attack", now=T + timedelta(seconds=4))
    assert (await svc.get_round(round_.id)).state == "OPEN"  # falta o recém-chegado
    await svc.register_action(round_.id, gama, "defend", now=T + timedelta(seconds=5))
    assert (await svc.get_round(round_.id)).state == "RESOLVED"


@pytest.mark.asyncio
async def test_no_action_in_30_seconds_loses_the_turn_without_auto_defend(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    await svc.register_action(round_.id, alfa, "attack", now=T + timedelta(seconds=2))
    result = await svc.resolve_round(round_.id, now=round_.decision_deadline)
    assert result.afk_streaks == {alfa: 0, beta: 1}
    assert await _action_count(database, beta) == 0
    assert (await _row(database, occurrence_id, beta)).afk_streak == 1


# ------------------------------------------------------------------- consumíveis


@pytest.mark.asyncio
async def test_consumable_needs_a_valid_combat_item_and_stock(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    for ref in (None, "consumable.nao_existe", "consumable.vigor.tdo.i"):
        with pytest.raises(VeuEventError) as error:
            await svc.register_action(round_.id, alfa, "consumable", target_ref=ref, now=T)
        assert error.value.code == "invalid_action_type"
    with pytest.raises(VeuEventError) as error:
        await svc.register_action(
            round_.id, alfa, "consumable", art_slot=1, target_ref=PROTECTION, now=T
        )
    assert error.value.code == "invalid_art_slot"
    with pytest.raises(VeuEventError) as error:
        await svc.register_action(round_.id, alfa, "consumable", target_ref=PROTECTION, now=T)
    assert error.value.code == "no_consumable"
    assert await _action_count(database, alfa) == 0


async def _prepare(database, occurrence_id, character_id, item_id: str) -> None:
    """Deixa o Consumível com algo a fazer (Cura com vida faltando, remoções com alvo)."""
    if item_id == HEAL:
        await _set_participant(database, occurrence_id, character_id, hp=Decimal("100"))
    elif item_id == PURIFICATION:
        debuff = {
            "id": "veu:x:y", "stat": "attack", "magnitude": "0.10",
            "remaining": 3, "kind": "debuff", "source": "x",
        }
        state = {"effects": [debuff]}
        await _set_participant(database, occurrence_id, character_id, combat_state=state)
    elif item_id == ANTIDOTE:
        dot = {"kind": "poison", "snapshots": ["100", "100"], "remaining": 3, "source": "x"}
        await _set_participant(database, occurrence_id, character_id, combat_state={"dots": [dot]})
    elif item_id == DISPELLER:
        async with database[1].begin() as session:
            nucleus = await session.scalar(
                select(VeuEventNucleus).where(
                    VeuEventNucleus.occurrence_id == occurrence_id,
                    VeuEventNucleus.nucleus_key == "A",
                )
            )
            data = {code: dict(unit) for code, unit in nucleus.enemy_state.items()}
            first = sorted(data)[0]
            data[first]["buff_attack"] = "0.10"
            data[first]["buff_turns"] = 2
            nucleus.enemy_state = data


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "item_id",
    [HEAL, PROTECTION, PURIFICATION, ANTIDOTE, DISPELLER, WARDING],
    ids=["heal", "protection", "purification", "antidote", "dispeller", "warding"],
)
async def test_each_of_the_six_families_is_accepted_and_spends_one_unit(svc, database, item_id):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    await _give(database, alfa, item_id, 2)
    await _prepare(database, occurrence_id, alfa, item_id)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    action = await svc.register_action(
        round_.id, alfa, "consumable", target_ref=item_id, now=T + timedelta(seconds=1)
    )
    assert action.created and action.action_type == "consumable"
    assert action.target_ref == item_id
    assert await _quantity(database, alfa, item_id) == 1


@pytest.mark.asyncio
async def test_heal_without_missing_life_and_removals_without_target_are_refused(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    for item_id, code in (
        (HEAL, "consumable_useless"),
        (PURIFICATION, "consumable_no_target"),
        (ANTIDOTE, "consumable_no_target"),
        (DISPELLER, "consumable_no_target"),
    ):
        await _give(database, alfa, item_id, 1)
        with pytest.raises(VeuEventError) as error:
            await svc.register_action(round_.id, alfa, "consumable", target_ref=item_id, now=T)
        assert error.value.code == code
        assert await _quantity(database, alfa, item_id) == 1  # recusado não gasta


async def _round_with_action(svc, occurrence_id, key, now, character, action_type, **kwargs):
    round_ = await svc.open_round(occurrence_id, key, now=now)
    await svc.register_action(round_.id, character, action_type, now=now, **kwargs)
    if action_type == "consumable":  # o frasco não gasta o turno: a ação fecha a rodada
        await svc.register_action(round_.id, character, "attack", now=now)
    return round_


@pytest.mark.asyncio
async def test_cooldown_blocks_the_next_round_and_then_the_belt_runs_out(svc, database):
    occurrence_id, (alfa, _beta) = await _running(svc, database)
    await svc.enter_nucleus(occurrence_id, alfa, "A", now=T)
    await _give(database, alfa, PROTECTION, 4)
    use = {"target_ref": PROTECTION}
    now = T
    await _round_with_action(svc, occurrence_id, "A", now, alfa, "consumable", **use)  # 1: uso 1
    now += timedelta(seconds=1)
    round_ = await svc.open_round(occurrence_id, "A", now=now)
    with pytest.raises(VeuEventError) as error:
        await svc.register_action(round_.id, alfa, "consumable", now=now, **use)
    assert error.value.code == "consumable_cooldown"
    await svc.register_action(round_.id, alfa, "defend", now=now)  # 2: defende
    for expected_round, action in ((3, "consumable"), (4, "defend"), (5, "consumable")):
        now += timedelta(seconds=1)
        extra = use if action == "consumable" else {}
        round_ = await _round_with_action(svc, occurrence_id, "A", now, alfa, action, **extra)
        assert round_.round_number == expected_round
    now += timedelta(seconds=1)
    round_ = await _round_with_action(svc, occurrence_id, "A", now, alfa, "defend")  # 6
    now += timedelta(seconds=1)
    round_ = await svc.open_round(occurrence_id, "A", now=now)  # 7: o 4º uso
    with pytest.raises(VeuEventError) as error:
        await svc.register_action(round_.id, alfa, "consumable", now=now, **use)
    assert error.value.code == "no_consumable"
    assert await _quantity(database, alfa, PROTECTION) == 1  # só os 3 usos gastaram
    async with database[1]() as session:
        flasks = await session.scalar(
            select(func.count())
            .select_from(VeuEventAction)
            .where(VeuEventAction.flask_id.is_not(None))
        )
    assert flasks == 3


@pytest.mark.asyncio
async def test_leaving_the_nucleus_refunds_the_open_consumable_and_drops_the_action(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    await _give(database, alfa, PROTECTION, 1)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    await svc.register_action(round_.id, alfa, "consumable", target_ref=PROTECTION, now=T)
    assert await _quantity(database, alfa, PROTECTION) == 0
    left = await svc.leave_nucleus(occurrence_id, alfa, now=T + timedelta(seconds=2))
    assert left.current_nucleus is None
    assert await _quantity(database, alfa, PROTECTION) == 1
    assert await _action_count(database, alfa) == 0
    assert (await svc.get_round(round_.id)).state == "OPEN"  # beta ainda não agiu


@pytest.mark.asyncio
async def test_leaving_reevaluates_the_early_close_for_who_stayed(svc, database):
    occurrence_id, (alfa, beta) = await _running(svc, database)
    for character in (alfa, beta):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    await svc.register_action(round_.id, beta, "attack", now=T + timedelta(seconds=1))
    assert (await svc.get_round(round_.id)).state == "OPEN"  # alfa ainda não agiu
    leave_at = T + timedelta(seconds=4)
    await svc.leave_nucleus(occurrence_id, alfa, now=leave_at)
    closed = await svc.get_round(round_.id)
    assert closed.state == "RESOLVED" and closed.resolved_at == leave_at


@pytest.mark.asyncio
async def test_leaving_the_event_or_switching_also_drops_the_open_action(svc, database):
    occurrence_id, (alfa, beta, gama) = await _running(svc, database, players=3, extra="B")
    for character in (alfa, beta, gama):
        await svc.enter_nucleus(occurrence_id, character, "A", now=T)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    await svc.register_action(round_.id, alfa, "attack", now=T + timedelta(seconds=1))
    await svc.register_action(round_.id, beta, "attack", now=T + timedelta(seconds=1))
    await svc.enter_nucleus(occurrence_id, alfa, "B", now=T + timedelta(seconds=2))
    assert await _action_count(database, alfa) == 0  # trocar de Núcleo é sair do anterior
    await svc.leave_event(occurrence_id, beta, now=T + timedelta(seconds=3))
    assert await _action_count(database, beta) == 0
    assert (await svc.get_round(round_.id)).state == "OPEN"  # gama (idle) ainda é esperada


@pytest.mark.asyncio
async def test_leaving_the_nucleus_keeps_the_belt_empty(svc, database):
    occurrence_id, (alfa, _beta) = await _running(svc, database)
    await svc.enter_nucleus(occurrence_id, alfa, "A", now=T)
    await _give(database, alfa, PROTECTION, 6)
    use = {"target_ref": PROTECTION}
    now = T
    for index in range(6):
        now += timedelta(seconds=1)
        action = "consumable" if index in (0, 2, 4) else "defend"
        await _round_with_action(
            svc, occurrence_id, "A", now, alfa, action, **(use if action == "consumable" else {})
        )
        await svc.leave_nucleus(occurrence_id, alfa, now=now)
        async with database[1]() as session:
            assert await BeltService.locked(session, alfa)  # nem encher à mão entre Núcleos
        await svc.enter_nucleus(occurrence_id, alfa, "A", now=now)
    now += timedelta(seconds=1)
    round_ = await svc.open_round(occurrence_id, "A", now=now)
    with pytest.raises(VeuEventError) as error:
        await svc.register_action(round_.id, alfa, "consumable", now=now, **use)
    assert error.value.code == "no_consumable"
    # Derrota: fora do Núcleo com HP 0; antes de 1 min a reentrada não abre.
    await svc.register_action(round_.id, alfa, "attack", now=now)
    await _set_participant(
        database,
        occurrence_id,
        alfa,
        hp=Decimal(0),
        defeated_at=now,
        reentry_available_at=now + ev.REENTRY_DELAY,
        current_nucleus_id=None,
        combat_state={"ward_charges": 1},
    )
    with pytest.raises(VeuEventError) as error:
        await svc.enter_nucleus(
            occurrence_id, alfa, "A", now=now + ev.REENTRY_DELAY - timedelta(seconds=1)
        )
    assert error.value.code == "reentry_pending"
    back_at = now + ev.REENTRY_DELAY
    back = await svc.enter_nucleus(occurrence_id, alfa, "A", now=back_at)
    assert back.current_nucleus == "A"
    row = await _row(database, occurrence_id, alfa)
    assert row.hp is None and row.combat_state == {}  # HP cheio e estado limpo
    round_ = await svc.open_round(occurrence_id, "A", now=back_at)
    assert (
        await svc.register_action(
            round_.id, alfa, "defend", now=back_at + timedelta(seconds=1)
        )
    ).created
    assert await _quantity(database, alfa, PROTECTION) == 3


@pytest.mark.asyncio
async def test_round_window_check_accepts_up_to_30s_and_rejects_more(svc, database):
    occurrence_id, _ = await _running(svc, database)
    round_ = await svc.open_round(occurrence_id, "A", now=T)
    async with database[1]() as session:
        row = await session.get(VeuEventRound, round_.id)
        row.decision_deadline = row.opened_at + timedelta(seconds=31)
        with pytest.raises(IntegrityError):
            await session.flush()
        await session.rollback()
    async with database[1].begin() as session:
        row = await session.get(VeuEventRound, round_.id)
        row.decision_deadline = row.opened_at + timedelta(seconds=7)  # antecipado: aceito
