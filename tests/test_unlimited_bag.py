"""Bolsa sem limite da personagem de teste do bot beta."""

from uuid import uuid4

from asterion.application.inventory_capacity import (
    UNLIMITED_BAG_CHARACTERS,
    UNLIMITED_CAPACITY,
    capacity_label,
    inventory_capacity,
)


class _NoMarks:
    async def scalar(self, _statement):
        return None


async def test_only_listed_characters_have_unlimited_bag() -> None:
    for character_id in UNLIMITED_BAG_CHARACTERS:
        assert await inventory_capacity(_NoMarks(), character_id) == UNLIMITED_CAPACITY
    assert await inventory_capacity(_NoMarks(), uuid4()) == 60


def test_capacity_label() -> None:
    assert capacity_label(60) == "60"
    assert capacity_label(UNLIMITED_CAPACITY) == "\u221e"
