"""Consumíveis no combate do Flagelo: todas as famílias de combate do Desbravar (Cura, Proteção,
Purificação, Antídoto, Dissipador e Resguardo), no lote simultâneo, com limite de 3 por luta."""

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
    _metrics,
)
from asterion.bot.flagelo_ui import render_combat, render_consumables
from asterion.domain import consumables as cons
from asterion.domain import flagelos as fl
from asterion.domain import veu_combat as vc
from asterion.domain.veu_bestiary import ActionKind, VeuAction
from asterion.infrastructure.db.models import (
    Character,
    ConsumableStack,
    FlageloAction,
    FlageloEvent,
    FlageloParticipant,
    FlageloRound,
)
from tests.flagelo_open_round import open_or_current
from tests.helpers.belt import OWNED, belted
from tests.test_flagelos_service import SERVER, T0, _characters, _spawn

HEAL = "consumable.heal"
PROTECTION = next(
    item.id for item in cons.CONSUMABLE_CATALOG.values()
    if item.family is cons.ConsumableFamily.PROTECTION
)
PURIFICATION = "consumable.purification"
ANTIDOTE = "consumable.antidote.tdo.i"
DISPELLER = "consumable.dispeller.vde.ii"
WARDING = "consumable.warding.nareth.iii"


async def _give(database, character_id, item_id=HEAL, quantity=3):
    async with database[1].begin() as session:
        (await session.get(Character, character_id)).belt_configured = True
        session.add(
            belted(character_id, item_id, min(quantity, 3), max(0, quantity - 3))
        )


async def _quantity(database, character_id, item_id=HEAL) -> int:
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
    round_ = await open_or_current(service, T0)
    async with database[1].begin() as session:
        row = await session.get(FlageloRound, round_.id)
        row.decision = {"action_key": "golpe_de_cinza", "targets": [str(target_id)], "seed": 0}
    return round_


async def _close(service, round_, now=T0):
    """O frasco não conta como ação: a rodada fecha no prazo."""
    await service.resolve_round(round_.id, now=now + fl.DECISION_WINDOW)


async def test_heal_consumes_one_item_and_heals_without_counting_as_healing_metric(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id)
    await _hurt(database, a_id, 10)
    round_ = await _open(database, service, b_id)
    await service.register_action(a, round_.round_number, "consumable", target_ref=HEAL, now=T0)
    await service.register_action(b, round_.round_number, "attack", now=T0)
    await _close(service, round_)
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
    await _close(service, round_)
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
    refs = (None, "consumable.nao_existe", "consumable.vigor.tdo.i", "consumable.vigor.nareth.iii")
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
    # O frasco não gasta o turno: a ação ainda entra na mesma rodada.
    assert await service.register_action(a, round_.round_number, "attack", now=T0)


async def test_round_closes_when_everyone_acts_including_a_consumable(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id)
    await _hurt(database, a_id, 100)
    round_ = await _open(database, service, b_id)
    await service.register_action(b, round_.round_number, "attack", now=T0)
    async with database[1]() as session:
        assert (await session.get(FlageloRound, round_.id)).state == "OPEN"
    # O frasco não fecha a rodada; a ação dele, sim, sem esperar os 30 s.
    await service.register_action(a, round_.round_number, "consumable", target_ref=HEAL, now=T0)
    async with database[1]() as session:
        assert (await session.get(FlageloRound, round_.id)).state == "OPEN"
    await service.register_action(a, round_.round_number, "attack", now=T0)
    async with database[1]() as session:
        assert (await session.get(FlageloRound, round_.id)).state == "RESOLVED"


async def test_consumable_cooldown_blocks_the_next_round_only(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id)
    await _hurt(database, a_id, 100)
    first = await _open(database, service, b_id)
    await service.register_action(a, first.round_number, "consumable", target_ref=HEAL, now=T0)
    await service.register_action(b, first.round_number, "defend", now=T0)
    await _close(service, first)
    await _hurt(database, a_id, 100)
    second = await _open(database, service, b_id)
    with pytest.raises(FlageloError) as error:
        await service.register_action(
            a, second.round_number, "consumable", target_ref=HEAL, now=T0
        )
    assert error.value.code == "consumable_cooldown"
    await service.register_action(a, second.round_number, "defend", now=T0)
    await service.register_action(b, second.round_number, "attack", now=T0)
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
    await _give(database, a_id, PURIFICATION, 1)
    await _give(database, a_id, "consumable.vigor.tdo.i", 1)
    options = await service.consumable_options(a)
    # Vigor age fora do combate: fica de fora. As famílias de combate entram.
    assert {item_id for item_id, _, _ in options} == {HEAL, PROTECTION, PURIFICATION}
    assert dict((item_id, quantity) for item_id, _, quantity in options) == {
        HEAL: 2,
        PROTECTION: 1,
        PURIFICATION: 1,
    }


async def _set_state(database, character_id, state: dict):
    async with database[1].begin() as session:
        row = (
            await session.scalars(
                select(FlageloParticipant).where(FlageloParticipant.character_id == character_id)
            )
        ).one()
        row.combat_state = state


async def _set_boss_buff(database, buff_attack="0.20", buff_turns=2):
    async with database[1].begin() as session:
        event = (
            await session.scalars(select(FlageloEvent).where(FlageloEvent.status == "active"))
        ).one()
        data = dict(event.enemy_state or {})
        unit = {**data.get("unit", {}), "buff_attack": buff_attack, "buff_turns": buff_turns}
        event.enemy_state = {**data, "unit": unit}


async def _boss_buff(database) -> tuple[Decimal, int]:
    async with database[1]() as session:
        event = (
            await session.scalars(select(FlageloEvent).where(FlageloEvent.status == "active"))
        ).one()
        unit = (event.enemy_state or {}).get("unit", {})
        return Decimal(unit.get("buff_attack", "0")), int(unit.get("buff_turns", 0))


_DEBUFF = {
    "id": "veu:x:y",
    "stat": "attack",
    "magnitude": "0.10",
    "remaining": 3,
    "kind": "debuff",
    "source": "x",
}


async def _use_in_round(database, service, a, b, b_id, item_id):
    """Uma rodada completa: ``a`` usa o Consumível e ``b`` defende."""
    round_ = await _open(database, service, b_id)
    await service.register_action(a, round_.round_number, "consumable", target_ref=item_id, now=T0)
    await service.register_action(b, round_.round_number, "defend", now=T0)
    await _close(service, round_)
    return round_


async def test_the_belt_is_the_limit_and_the_bag_is_out_of_reach(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, PROTECTION, 4)
    for round_index in range(1, 8):
        await _hurt(database, a_id, 400)
        await _hurt(database, b_id, 400)
        if round_index in (1, 3, 5):
            await _use_in_round(database, service, a, b, b_id, PROTECTION)
        elif round_index == 7:
            round_ = await _open(database, service, b_id)
            with pytest.raises(FlageloError) as error:
                await service.register_action(
                    a, round_.round_number, "consumable", target_ref=PROTECTION, now=T0
                )
            assert error.value.code == "no_consumable"
        else:
            round_ = await _open(database, service, b_id)
            await service.register_action(a, round_.round_number, "defend", now=T0)
            await service.register_action(b, round_.round_number, "attack", now=T0)
    assert await _quantity(database, a_id, PROTECTION) == 1
    async with database[1]() as session:
        used = await session.scalar(
            select(func.count())
            .select_from(FlageloAction)
            .where(FlageloAction.character_id == a_id, FlageloAction.action_type == "consumable")
        )
    assert used == 3


async def test_leaving_and_reentering_starts_a_new_fight_with_a_fresh_count(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, PROTECTION, 5)
    for round_index in range(1, 7):
        await _hurt(database, a_id, 400)
        await _hurt(database, b_id, 400)
        if round_index in (1, 3, 5):
            await _use_in_round(database, service, a, b, b_id, PROTECTION)
        else:
            round_ = await _open(database, service, b_id)
            await service.register_action(a, round_.round_number, "defend", now=T0)
            await service.register_action(b, round_.round_number, "attack", now=T0)
    assert await _quantity(database, a_id, PROTECTION) == 2
    # Sai e reentra (depois da espera): a luta nova começa com o cinto cheio de novo.
    async with database[1].begin() as session:
        (await session.get(Character, a_id)).level = 60  # o Preparado exige nível 11
    await service.leave(a, now=T0)
    later = T0 + fl.REENTRY_DELAY
    # O job fecha a rodada que venceu durante a espera.
    await service.tick(now=later - fl.DECISION_WINDOW)
    await service.tick(now=later)
    await service.enter(a, now=later)
    round_ = await open_or_current(service, later)
    async with database[1].begin() as session:
        row = await session.get(FlageloRound, round_.id)
        row.decision = {"action_key": "golpe_de_cinza", "targets": [str(b_id)], "seed": 0}
    assert await service.register_action(
        a, round_.round_number, "consumable", target_ref=PROTECTION, now=later
    )
    assert await _quantity(database, a_id, PROTECTION) == 1


async def test_purification_removes_one_negative_effect_and_consumes_the_item(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, PURIFICATION, 1)
    await _set_state(database, a_id, {"effects": [_DEBUFF]})
    await _use_in_round(database, service, a, b, b_id, PURIFICATION)
    assert await _quantity(database, a_id, PURIFICATION) == 0
    mine = await _participant(database, a_id)
    assert mine.combat_state["effects"] == []
    assert mine.effective_healing == 0 and mine.meaningful_effects == 0


async def test_purification_removes_one_stack_of_a_dot(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, PURIFICATION, 1)
    dot = {"kind": "burn", "snapshots": ["100", "100"], "remaining": 3, "source": "x"}
    await _set_state(database, a_id, {"dots": [dot]})
    await _use_in_round(database, service, a, b, b_id, PURIFICATION)
    mine = await _participant(database, a_id)
    assert len(mine.combat_state["dots"]) == 1
    assert len(mine.combat_state["dots"][0]["snapshots"]) == 1


async def test_antidote_removes_every_stack_of_the_dot(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, ANTIDOTE, 1)
    dot = {"kind": "poison", "snapshots": ["100", "100", "100"], "remaining": 3, "source": "x"}
    await _set_state(database, a_id, {"dots": [dot]})
    await _use_in_round(database, service, a, b, b_id, ANTIDOTE)
    assert await _quantity(database, a_id, ANTIDOTE) == 0
    mine = await _participant(database, a_id)
    assert not mine.combat_state.get("dots")


async def test_dispeller_removes_the_boss_attack_buff(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, DISPELLER, 1)
    await _set_boss_buff(database)
    await _use_in_round(database, service, a, b, b_id, DISPELLER)
    assert await _quantity(database, a_id, DISPELLER) == 0
    assert await _boss_buff(database) == (Decimal(0), 0)


async def test_warding_sets_one_charge_that_ages_per_round(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, WARDING, 1)
    await _use_in_round(database, service, a, b, b_id, WARDING)
    assert await _quantity(database, a_id, WARDING) == 0
    mine = await _participant(database, a_id)
    assert (mine.combat_state["ward_charges"], mine.combat_state["ward_remaining"]) == (1, 2)
    round_ = await _open(database, service, b_id)
    await service.register_action(a, round_.round_number, "defend", now=T0)
    await service.register_action(b, round_.round_number, "attack", now=T0)
    mine = await _participant(database, a_id)
    assert (mine.combat_state["ward_charges"], mine.combat_state["ward_remaining"]) == (1, 1)


@pytest.mark.parametrize(
    "item_id", [PURIFICATION, ANTIDOTE, DISPELLER], ids=["purification", "antidote", "dispeller"]
)
async def test_removal_items_without_a_target_are_refused_and_keep_the_item(database, item_id):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, item_id, 1)
    round_ = await _open(database, service, b_id)
    with pytest.raises(FlageloError) as error:
        await service.register_action(
            a, round_.round_number, "consumable", target_ref=item_id, now=T0
        )
    assert error.value.code == "consumable_no_target"
    assert await _quantity(database, a_id, item_id) == 1
    async with database[1]() as session:
        assert await session.scalar(select(func.count()).select_from(FlageloAction)) == 0


def _burn_hit_batch(player: vc.PlayerUnit):
    enemy = vc.EnemyUnit("E", Decimal(1000), Decimal(1000), Decimal(100), Decimal(10))
    hit = VeuAction(
        "hit", "Brasa", ActionKind.DAMAGE, coefficient=Decimal("1"), dot_kind="burn", dot_stacks=1
    )
    decision = vc.EnemyDecisionData("E", "hit", (player.character_id,), False)
    players = {player.character_id: player}
    vc.resolve_batch({"E": enemy}, players, [], [decision], kit=lambda _: [hit])


def test_ward_blocks_the_next_dot_and_is_consumed():
    open_player = vc.PlayerUnit(uuid4(), Decimal(5000), Decimal(5000), Decimal(10))
    _burn_hit_batch(open_player)
    assert len(open_player.dots) == 1
    warded = vc.PlayerUnit(uuid4(), Decimal(5000), Decimal(5000), Decimal(10))
    warded.ward_charges, warded.ward_remaining = 1, 2
    _burn_hit_batch(warded)
    assert warded.dots == []
    assert (warded.ward_charges, warded.ward_remaining) == (0, 0)
    _burn_hit_batch(warded)
    assert len(warded.dots) == 1  # a carga já foi gasta


def test_potion_heal_never_enters_the_ranking_metrics():
    # Cura de Consumível é ``credited=False``: o lote não soma em ``heal_by_character``.
    who = uuid4()
    player = vc.PlayerUnit(who, Decimal(100), Decimal(1000), Decimal(10))
    intent = vc.PlayerIntent(
        who, "consumable", None, 0, (vc.SupportResult(who, who, "heal", 220, credited=False),)
    )
    enemy = vc.EnemyUnit("E", Decimal(1000), Decimal(1000), Decimal(100), Decimal(10))
    outcome = vc.resolve_batch({"E": enemy}, {who: player}, [intent], [])
    assert player.hp == Decimal(320)
    assert outcome.heal_by_character == {} and outcome.barrier_absorbed_for == {}


async def test_potion_heal_does_not_move_any_ranking_category(database):
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, HEAL, 1)
    await _hurt(database, a_id, 10)
    await _use_in_round(database, service, a, b, b_id, HEAL)
    mine = await _participant(database, a_id)
    assert mine.hp > Decimal(10)
    metrics = _metrics(mine)
    assert all(fl.ranking_metric(category, metrics) == 0 for category in fl.RANKING_CATEGORIES)


def test_supported_item_ids_fit_in_callback_and_target_ref():
    for item in cons.CONSUMABLE_CATALOG.values():
        if item.family in CONSUMABLE_FAMILIES:
            assert len(f"flg:c:99:{item.id}") <= 64
            assert len(item.id) <= 64


def test_combat_screen_offers_consumables_and_the_picker_lists_items():
    view = CombatScreen(
        uuid4(),
        "Varkhenn, o Flagelo das Cinzas",
        7,
        8,
        1,
        2,
        "Ana",
        1,
        2,
        ((1, "Impacto Resoluto"),),
        False,
        False,
        None,
        (),
        0,
    )
    callbacks = [
        b.callback_data for row in render_combat(view).keyboard.inline_keyboard for b in row
    ]
    assert callbacks[:3] == ["flg:a:atk:7", "flg:a:def:7", "flg:a:art1:7"]
    assert "flg:a:con:7" in callbacks
    picker = render_consumables([(HEAL, "Poção de Cura", 3)], 7)
    buttons = [(b.text, b.callback_data) for row in picker.keyboard.inline_keyboard for b in row]
    assert buttons == [
        ("❤️‍🩹 Poção de Cura", f"flg:c:7:{HEAL}"),
        ("↩️ Retornar", "flg:fight"),
    ]
    # Título, quantidade e a descrição de uma linha (como no Desbravar).
    assert "Escolha o Consumível" in picker.text
    assert "🎒 <b>Cinto</b> · <code>3</code>" in picker.text
    assert "❤️ Recupera 22% do HP Máximo" in picker.text
    assert "Nenhum" not in picker.text
    assert "não tem" in render_consumables([], 7).text


def test_consumables_are_paged_with_navigation():
    options = [(HEAL, f"Item {n}", 1) for n in range(7)]
    first = render_consumables(options, 7)
    assert "<code>1/2</code>" in first.text
    nav = [b.callback_data for row in first.keyboard.inline_keyboard for b in row]
    assert "flg:cp:7:1" in nav
    items = [b for row in first.keyboard.inline_keyboard for b in row]
    assert sum(b.callback_data.startswith("flg:c:7:") for b in items) == 5
    second = render_consumables(options, 7, page=1)
    assert "<code>2/2</code>" in second.text
    names = [b.text for row in second.keyboard.inline_keyboard for b in row]
    assert names == ["🧪 Item 5", "🧪 Item 6", "◀️ Anterior", "↩️ Retornar"]
