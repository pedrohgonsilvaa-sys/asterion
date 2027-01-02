"""Elixires: tempo soma, Grau maior substitui, frasco é gasto (decisões de 2027-01-01)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from asterion.application.elixirs import ElixirError, ElixirService, active_elixirs
from asterion.domain.elixirs import ELIXIRS
from asterion.infrastructure.db.models import ConsumableStack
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
