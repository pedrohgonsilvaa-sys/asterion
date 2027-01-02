"""Elixires: tempo soma, Grau maior substitui, frasco é gasto (decisões de 2027-01-01)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from asterion.application.character_surfaces import CharacterSurfacesService
from asterion.application.elixir_state import active_elixirs
from asterion.application.elixirs import ElixirError, ElixirService
from asterion.application.equipment_configuration import (
    load_equipment_configuration,
    reconcile_character_hp,
)
from asterion.application.npc_shop import NpcShopService
from asterion.bot.character_ui import render_character
from asterion.domain.elixirs import ELIXIRS
from asterion.domain.equipment_stats import equipment_configuration_from_data
from asterion.domain.npc_shop import shop_elixirs
from asterion.infrastructure.db.models import Character, ConsumableStack
from tests.test_equipment_modifications_integration import _seed

WEAK, STRONG = "consumable.elixir_attack.1", "consumable.elixir_attack.2"
NOW = datetime(2027, 1, 1, 12, tzinfo=UTC)


def test_values_follow_the_approved_table():
    assert len(ELIXIRS) == 48
    top = ELIXIRS["consumable.elixir_crit.6"]
    assert (top.value, top.price, top.coins, top.required_level) == (5, 260, 26, 51)


@pytest.mark.asyncio
async def test_same_elixir_adds_time_and_a_higher_grade_replaces_it(database):
    character_id = await _seed(database, 874001)
    async with database[1].begin() as session:
        session.add_all(
            ConsumableStack(character_id=character_id, consumable_id=item, quantity=3)
            for item in (WEAK, STRONG, "consumable.elixir_attack.3")
        )
    service = ElixirService(database[1], "ocaso")

    _, first = await service.drink(874001, WEAK, now=NOW)
    assert first == NOW + timedelta(hours=1)
    _, second = await service.drink(874001, WEAK, now=NOW)
    assert second == NOW + timedelta(hours=2)
    # O personagem do teste é Nv. 10: o Grau II pede 11.
    with pytest.raises(ElixirError, match="level"):
        await service.drink(874001, STRONG, now=NOW)
    async with database[1]() as session:
        ((elixir, expires),) = await active_elixirs(session, character_id, now=NOW)
        assert (elixir.id, expires) == (WEAK, second)
        assert await active_elixirs(session, character_id, now=second) == ()


@pytest.mark.asyncio
async def test_elixir_raises_the_stat_halves_versus_players_and_leaves_on_expiry(database):
    character_id = await _seed(database, 874002)
    async with database[1].begin() as session:
        session.add_all(
            ConsumableStack(character_id=character_id, consumable_id=item, quantity=1)
            for item in ("consumable.elixir_hp.1", "consumable.elixir_crit.1")
        )
        before = await session.get(Character, character_id)
        reconcile_character_hp(before, await load_equipment_configuration(session, before))
        base_max = before.max_hp
    service = ElixirService(database[1], "ocaso")
    await service.drink(874002, "consumable.elixir_hp.1")
    await service.drink(874002, "consumable.elixir_crit.1")

    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        assert character.max_hp > base_max
        full = await load_equipment_configuration(session, character)
        half = await load_equipment_configuration(session, character, versus_players=True)
    assert full.contribution().buff_points[5] == 2
    assert half.contribution().buff_points[5] == 1
    restored = equipment_configuration_from_data(full.to_data("x"))
    assert restored.elixirs == full.elixirs

    assert await service.run_maintenance(now=datetime.now(UTC) + timedelta(hours=2)) == 1
    async with database[1]() as session:
        assert (await session.get(Character, character_id)).max_hp == base_max


@pytest.mark.asyncio
async def test_shop_sells_the_regions_grade_and_the_character_screen_lists_it(database):
    character_id = await _seed(database, 874003)
    async with database[1].begin() as session:
        (await session.get(Character, character_id)).crowns = 100
    shop = NpcShopService(database[1], "ocaso")
    assert not (await shop.buy_elixir(874003, "consumable.elixir_attack.2", 1)).ok
    outcome = await shop.buy_elixir(874003, "consumable.elixir_attack.1", 2)
    assert outcome.ok and outcome.crowns == 30
    await ElixirService(database[1], "ocaso").drink(874003, "consumable.elixir_attack.1")

    stats = await CharacterSurfacesService(database[1], "ocaso").attributes(874003)
    screen = render_character(None, stats)
    assert "🧪 <b>Buffs Ativos</b>\n\n⚔️ <b>ATQ I</b> · <code>+5%</code> (" in screen.text
    assert shop_elixirs("tdo")[0].price == 35
