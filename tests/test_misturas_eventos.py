"""Misturas, óleos e arremessáveis no Flagelo e na Ruptura (turnos simultâneos)."""

from decimal import Decimal
from uuid import uuid4

import pytest

from asterion.application.flagelos import CONSUMABLE_FAMILIES as FLAGELO_FAMILIES
from asterion.application.flagelos import FlageloError
from asterion.application.world_event_veu import CONSUMABLE_FAMILIES as VEU_FAMILIES
from asterion.domain import veu_combat as vc
from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.infrastructure.db.models import FlageloEvent
from tests.test_flagelos_consumables import (
    _give,
    _hurt,
    _participant,
    _quantity,
    _set_state,
    _setup,
    _use_in_round,
)

D = Decimal


def test_events_accept_every_belt_flask():
    families = {item.family for item in CONSUMABLE_CATALOG.values() if item.belt_item}
    # Fase 4b: os frascos novos ficam fora do Flagelo e da Ruptura.
    families -= {ConsumableFamily.HUNT_OIL, ConsumableFamily.DUEL, ConsumableFamily.GAG}
    assert set(FLAGELO_FAMILIES) == set(VEU_FAMILIES) == families


def _unit(**extra):
    return vc.PlayerUnit(uuid4(), D(500), D(1000), D(100), **extra)


def _batch(player, *results, enemies=None):
    who = player.character_id
    intent = vc.PlayerIntent(who, "consumable", None, 0, tuple(results))
    return vc.resolve_batch(enemies or {}, {who: player}, [intent] if results else [], [])


def test_dew_heals_three_rounds_and_expires():
    player = _unit()
    who = player.character_id
    dew = vc.PlayerEffect("consumable.orvalho", "regeneration", D("0.10"), 2, "buff")
    _batch(
        player,
        vc.SupportResult(who, who, "protection", credited=False, effects=(dew,)),
        vc.SupportResult(who, who, "heal", 100, credited=False),
    )
    assert player.hp == 600
    seen = []
    for _ in range(3):
        _batch(player)
        seen.append(player.hp)
    assert seen == [700, 800, 800]


def test_oil_and_immunity_survive_the_saved_state():
    player = _unit()
    who = player.character_id
    _batch(
        player,
        vc.SupportResult(who, who, "oil", 3, credited=False, removed="dot:burn"),
        vc.SupportResult(who, who, "immunity", 0, 3, credited=False, removed="dot:bleed"),
    )
    loaded = _unit()
    loaded.load_state(player.state_data())
    assert (loaded.oil_kind, loaded.oil_hits) == ("burn", 3)
    assert (loaded.immunity, loaded.immunity_remaining) == ("dot:bleed", 3)
    for left in (2, 1, 0):
        _batch(loaded)
        assert loaded.immunity_remaining == left


def test_weakened_enemy_recovers_after_three_rounds():
    enemy = vc.EnemyUnit("VEU-01", D(1000), D(1000), D(100), D(100))
    player = _unit()
    who = player.character_id
    effects = (
        vc.PlayerEffect("consumable.cinza_cegante", "attack", D("0.12"), 3),
        vc.PlayerEffect("consumable.quebra_guarda", "defense", D("0.15"), 3),
    )
    weaken = vc.SupportResult(who, who, "weaken", effects=effects, enemy="VEU-01")
    _batch(player, weaken, enemies={"VEU-01": enemy})
    assert enemy.effective_defense == D("85.00")
    assert enemy.effective_attack == D("88.00")
    enemy = vc.EnemyUnit.from_data("VEU-01", enemy.to_data())
    for _ in range(3):
        _batch(player, enemies={"VEU-01": enemy})
    assert (enemy.effective_attack, enemy.effective_defense) == (100, 100)


async def _flagelo(database, item_id):
    """``a`` usa o frasco; ``b`` se defende e recebe o golpe do Flagelo."""
    service, (a, a_id), (b, b_id) = await _setup(database)
    await _give(database, a_id, item_id, 1)
    return service, a_id, (a, b, b_id)


@pytest.mark.parametrize("code", ["bomb_bleed", "guard_break", "blinding_ash"])
async def test_thrown_flasks_reach_the_flagelo(database, code):
    item_id = f"consumable.{code}.tdo.i"
    service, a_id, group = await _flagelo(database, item_id)
    await _use_in_round(database, service, *group, item_id)
    assert await _quantity(database, a_id, item_id) == 0
    async with database[1]() as session:
        from sqlalchemy import select

        event = await session.scalar(select(FlageloEvent))
        saved = str(event.enemy_state)
    expected = {
        "bomb_bleed": "bleed", "guard_break": "quebra_guarda", "blinding_ash": "cinza_cegante"
    }[code]
    assert expected in saved


async def test_oil_and_war_are_kept_on_the_participant(database):
    service, a_id, group = await _flagelo(database, "consumable.oil_burn.tdo.i")
    await _use_in_round(database, service, *group, "consumable.oil_burn.tdo.i")
    state = (await _participant(database, a_id)).combat_state
    assert (state["oil_kind"], state["oil_hits"]) == ("burn", 3)


async def test_fury_replaces_war_on_the_participant(database):
    service, a_id, group = await _flagelo(database, "consumable.fury.tdo.i")
    war = [
        vc.PlayerEffect(f"consumable.mistura.{stat}", stat, D("0.10"), 3, "buff").to_data()
        for stat in ("attack", "defense")
    ]
    await _set_state(database, a_id, {"effects": war})
    await _use_in_round(database, service, *group, "consumable.fury.tdo.i")
    effects = (await _participant(database, a_id)).combat_state["effects"]
    found = {e["stat"]: (e["kind"], D(e["magnitude"])) for e in effects}
    assert found == {"attack": ("buff", D("0.20")), "defense": ("debuff", D("0.15"))}


async def test_last_breath_is_refused_above_thirty_percent(database):
    item_id = "consumable.last_breath.tdo.i"
    service, a_id, group = await _flagelo(database, item_id)
    with pytest.raises(FlageloError, match="consumable_useless"):
        await _use_in_round(database, service, *group, item_id)
    assert await _quantity(database, a_id, item_id) == 1
    await _hurt(database, a_id, 50)
    await _use_in_round(database, service, *group, item_id)
    assert await _quantity(database, a_id, item_id) == 0
