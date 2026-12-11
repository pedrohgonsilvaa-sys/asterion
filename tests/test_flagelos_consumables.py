"""Consumíveis no combate do Flagelo: Cura e Proteção do Desbravar, no lote simultâneo."""

from __future__ import annotations

from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import func, select

from asterion.application.flagelos import (
    CONSUMABLE_FAMILIES,
    CombatScreen,
    FlageloError,
    FlageloService,
)
from asterion.bot.flagelo_ui import render_combat, render_consumables
from asterion.domain import consumables as cons
from asterion.infrastructure.db.models import (
    ConsumableStack,
    FlageloAction,
    FlageloParticipant,
    FlageloRound,
)
from tests.test_flagelos_service import SERVER, T0, _characters, _spawn

HEAL = "consumable.heal"
PROTECTION = next(
    item.id for item in cons.CONSUMABLE_CATALOG.values()
    if item.family is cons.ConsumableFamily.PROTECTION
)


async def _give(database, character_id, item_id=HEAL, quantity=3):
    async with database[1].begin() as session:
        session.add(
            ConsumableStack(character_id=character_id, consumable_id=item_id, quantity=quantity)
        )


async def _quantity(database, character_id, item_id=HEAL) -> int:
    async with database[1]() as session:
        return int(
            await session.scalar(
                select(ConsumableStack.quantity).where(
                    ConsumableStack.character_id == character_id,
                    ConsumableStack.consumable_id == item_id,
                )
            )
            or 0
        )


async def _hurt(database, character_id, hp=100):
    async with database[1].begin() as session:
        row = (
            await session.scalars(
                select(FlageloParticipant).where(FlageloParticipant.character_id == character_id)
            )
        ).one()
        row.hp = Decimal(hp)


async def _participant(database, character_id) -> FlageloParticipant:
    async with database[1]() as session:
        return (
            await session.scalars(
                select(FlageloParticipant).where(FlageloParticipant.character_id == character_id)
            )
        ).one()


async def _setup(database):
    """Dois combatentes no Flagelo real; o golpe do Flagelo mira só o segundo."""
    service = FlageloService(database[1], SERVER)
    (a, a_id), (b, b_id) = await _characters(database, 2, base=885000)
    await _spawn(database, service)
    for actor in (a, b):
        await service.enter(actor, now=T0)
    return service, (a, a_id), (b, b_id)


async def _open(database, service, target_id):
    round_ = await service.open_round(now=T0)
    async with database[1].begin() as session:
        row = await session.get(FlageloRound, round_.id)
        row.decision = {"action_key": "golpe_de_cinza", "targets": [str(target_id)], "seed": 0}
    return round_


async def test_heal_consumes_one_item_and_heals_without_counting_as_healing_metric(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id)
    await _hurt(database, a_id, 10)
    round_ = await _open(database, service, b_id)
    await service.register_action(a, round_.round_number, "consumable", target_ref=HEAL, now=T0)
    await service.register_action(b, round_.round_number, "attack", now=T0)
    assert await _quantity(database, a_id) == 2
    mine = await _participant(database, a_id)
    # Cura de 22% do HP Máximo (o mesmo efeito do Desbravar); só o suporte do jogador.
    assert mine.hp > Decimal(10)
    assert mine.effective_healing == 0 and mine.barrier_absorbed == 0
    async with database[1]() as session:
        assert (await session.get(FlageloRound, round_.id)).state == "RESOLVED"


async def test_protection_gives_a_barrier_that_carries_to_the_next_round(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, PROTECTION, 1)
    round_ = await _open(database, service, b_id)
    await service.register_action(
        a, round_.round_number, "consumable", target_ref=PROTECTION, now=T0
    )
    await service.register_action(b, round_.round_number, "defend", now=T0)
    assert await _quantity(database, a_id, PROTECTION) == 0
    mine = await _participant(database, a_id)
    assert Decimal(mine.combat_state["barrier"]) > 0
    assert mine.combat_state["barrier_source"] is None


async def test_missing_item_is_refused_and_registers_nothing(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _hurt(database, a_id, 100)
    round_ = await _open(database, service, b_id)
    with pytest.raises(FlageloError) as error:
        await service.register_action(
            a, round_.round_number, "consumable", target_ref=HEAL, now=T0
        )
    assert error.value.code == "no_consumable"
    async with database[1]() as session:
        assert await session.scalar(select(func.count()).select_from(FlageloAction)) == 0


async def test_unsupported_or_missing_item_id_is_invalid(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    round_ = await _open(database, service, b_id)
    refs = (None, "consumable.nao_existe", "consumable.vigor.tdo.i", "consumable.purification")
    for ref in refs:
        with pytest.raises(FlageloError) as error:
            await service.register_action(
                a, round_.round_number, "consumable", target_ref=ref, now=T0
            )
        assert error.value.code == "invalid_action"
    with pytest.raises(FlageloError):
        await service.register_action(
            a, round_.round_number, "consumable", art_slot=1, target_ref=HEAL, now=T0
        )


async def test_heal_with_full_hp_is_refused_and_keeps_the_item(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id)
    round_ = await _open(database, service, b_id)
    with pytest.raises(FlageloError) as error:
        await service.register_action(
            a, round_.round_number, "consumable", target_ref=HEAL, now=T0
        )
    assert error.value.code == "consumable_useless"
    assert await _quantity(database, a_id) == 3


async def test_repeating_the_same_click_does_not_spend_twice(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id)
    await _hurt(database, a_id, 100)
    round_ = await _open(database, service, b_id)
    assert await service.register_action(
        a, round_.round_number, "consumable", target_ref=HEAL, now=T0
    )
    assert not await service.register_action(
        a, round_.round_number, "consumable", target_ref=HEAL, now=T0
    )
    assert await _quantity(database, a_id) == 2
    with pytest.raises(FlageloError) as error:
        await service.register_action(a, round_.round_number, "attack", now=T0)
    assert error.value.code == "already_registered"


async def test_round_closes_when_everyone_acts_including_a_consumable(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id)
    await _hurt(database, a_id, 100)
    round_ = await _open(database, service, b_id)
    await service.register_action(b, round_.round_number, "attack", now=T0)
    async with database[1]() as session:
        assert (await session.get(FlageloRound, round_.id)).state == "OPEN"
    # O último a agir é o do Consumível: a rodada fecha sem esperar os 30 s.
    await service.register_action(a, round_.round_number, "consumable", target_ref=HEAL, now=T0)
    async with database[1]() as session:
        assert (await session.get(FlageloRound, round_.id)).state == "RESOLVED"


async def test_consumable_cooldown_blocks_the_next_round_only(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id)
    await _hurt(database, a_id, 100)
    first = await _open(database, service, b_id)
    await service.register_action(a, first.round_number, "consumable", target_ref=HEAL, now=T0)
    await service.register_action(b, first.round_number, "defend", now=T0)
    await _hurt(database, a_id, 100)
    second = await _open(database, service, b_id)
    with pytest.raises(FlageloError) as error:
        await service.register_action(
            a, second.round_number, "consumable", target_ref=HEAL, now=T0
        )
    assert error.value.code == "consumable_cooldown"
    await service.register_action(a, second.round_number, "defend", now=T0)
    await service.register_action(b, second.round_number, "defend", now=T0)
    await _hurt(database, a_id, 100)
    third = await _open(database, service, b_id)
    assert await service.register_action(
        a, third.round_number, "consumable", target_ref=HEAL, now=T0
    )
    assert await _quantity(database, a_id) == 1


async def test_leaving_before_the_round_closes_refunds_the_item(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id)
    await _hurt(database, a_id, 100)
    round_ = await _open(database, service, b_id)
    await service.register_action(a, round_.round_number, "consumable", target_ref=HEAL, now=T0)
    assert await _quantity(database, a_id) == 2
    await service.leave(a, now=T0)
    assert await _quantity(database, a_id) == 3
    async with database[1]() as session:
        assert await session.scalar(select(func.count()).select_from(FlageloAction)) == 0


async def test_options_list_only_what_the_flagelo_accepts(database):
    service, (a, a_id), _ = await _setup(database)
    await _give(database, a_id, HEAL, 2)
    await _give(database, a_id, PROTECTION, 1)
    await _give(database, a_id, "consumable.purification", 1)
    await _give(database, a_id, "consumable.vigor.tdo.i", 1)
    options = await service.consumable_options(a)
    assert {item_id for item_id, _, _ in options} == {HEAL, PROTECTION}
    assert dict((item_id, quantity) for item_id, _, quantity in options) == {
        HEAL: 2,
        PROTECTION: 1,
    }


def test_supported_item_ids_fit_in_callback_and_target_ref():
    for item in cons.CONSUMABLE_CATALOG.values():
        if item.family in CONSUMABLE_FAMILIES:
            assert len(f"flg:c:99:{item.id}") <= 64
            assert len(item.id) <= 64


def test_combat_screen_offers_consumables_and_the_picker_lists_items():
    view = CombatScreen(
        uuid4(), "x", 7, 8, 1, 2, "Ana", 1, 2, (1,), False, False, None, (), 0
    )
    callbacks = [
        b.callback_data for row in render_combat(view).keyboard.inline_keyboard for b in row
    ]
    assert callbacks[:3] == ["flg:a:atk:7", "flg:a:def:7", "flg:a:art1:7"]
    assert "flg:a:con:7" in callbacks
    picker = render_consumables([(HEAL, "Poção de Cura", 3)], 7)
    buttons = [(b.text, b.callback_data) for row in picker.keyboard.inline_keyboard for b in row]
    assert buttons == [
        ("🧪 Poção de Cura × 3", f"flg:c:7:{HEAL}"),
        ("↩️ Retornar", "flg:fight"),
    ]
    assert "Nenhum" not in picker.text
    assert "não tem" in render_consumables([], 7).text
