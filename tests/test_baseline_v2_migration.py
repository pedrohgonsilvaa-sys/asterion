"""Migration 20261205_0071: conversão dos dados para a Baseline v2.0 (CA23-CA27)."""

import json
from decimal import Decimal
from uuid import uuid4

import pytest
from alembic.config import Config
from sqlalchemy import text

from alembic import command
from asterion.domain.combat_math import resolve_combat_stats
from tests.test_road_integration import _seed_road


def _run_alembic(sync_connection, action, revision):
    config = Config("alembic.ini")
    config.attributes["connection"] = sync_connection
    getattr(command, action)(config, revision)


async def _state(connection, actor):
    row = (
        await connection.execute(
            text("SELECT id, hp, max_hp, xp, crowns FROM characters WHERE telegram_id = :a"),
            {"a": actor},
        )
    ).one()
    return row


@pytest.mark.asyncio
async def test_0071_converts_characters_items_and_crowns_once(database):
    actor = 773101
    await _seed_road(database, actor=actor)
    engine, _ = database
    item_id = uuid4()

    async with engine.begin() as connection:
        await connection.run_sync(_run_alembic, "downgrade", "20261204_0070")
        # A marca foi gravada no upgrade da fixture (banco vazio); some para simular
        # um banco anterior à Baseline v2.0.
        await connection.execute(text("DELETE FROM numeric_baselines"))
        character_id = (await _state(connection, actor)).id
        await connection.execute(
            text(
                "UPDATE characters SET character_class = 'errante', race = 'velado', "
                "level = 10, xp = 7900, crowns = 12345, hp = 300, max_hp = 600 "
                "WHERE telegram_id = :a"
            ),
            {"a": actor},
        )
        payload = {
            "item_name": "Couraça de Fuligem",
            "slot": "Torso",
            "item_level": 10,
            "rarity": "Raro",
            "core": {"HP": 35, "DEF": 4},
            "secondaries": [{"attribute": "HP", "value": "17"}],
            "enhancement": 0,
            "rune": None,
            "enchantment": None,
            "bound": False,
        }
        await connection.execute(
            text(
                "INSERT INTO equipment_items (id, character_id, source_key, item_name, rarity, "
                "slot, item_level, payload) VALUES (:id, :c, :k, 'Couraça de Fuligem', "
                "'Raro', 'Torso', 10, CAST(:p AS JSONB))"
            ),
            {"id": item_id, "c": character_id, "k": f"test:{item_id}", "p": json.dumps(payload)},
        )
        await connection.run_sync(_run_alembic, "upgrade", "head")
        first = await _state(connection, actor)
        item = await connection.scalar(
            text("SELECT payload FROM equipment_items WHERE id = :id"), {"id": item_id}
        )

    new_max = resolve_combat_stats("errante", 10, "velado").hp
    assert first.max_hp == new_max
    # CA25: 300/600 vira 50% do novo máximo, com ceil.
    assert new_max == 586
    assert first.hp == 293
    # CA23: ceil(7.900 × 250 / 15.800) = 125.
    assert first.xp == 125
    # CA24: 12.345 Coroas viram 1.235.
    assert first.crowns == 1235
    # Itens: núcleo Torso Nv.10 = 7/1; secundária HP ceil(17 × 5,5 / 8,5) = 11.
    assert item["core"] == {"HP": 7, "DEF": 1}
    assert item["secondaries"] == [{"attribute": "HP", "value": "11"}]

    # CA26 e CA27: descer e subir de novo não converte outra vez.
    async with engine.begin() as connection:
        await connection.run_sync(_run_alembic, "downgrade", "20261204_0070")
        await connection.run_sync(_run_alembic, "upgrade", "head")
        second = await _state(connection, actor)
    assert (second.hp, second.max_hp, second.xp, second.crowns) == (
        first.hp,
        first.max_hp,
        first.xp,
        first.crowns,
    )
    assert isinstance(second.hp, Decimal)
