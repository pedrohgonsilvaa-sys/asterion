"""O Despertar dos Flagelos sobre PostgreSQL real: barras, spawn, combate, morte e prêmio."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from asterion.application.flagelo_contributions import record_contribution
from asterion.application.flagelos import FlageloService
from asterion.infrastructure.db.models import (
    Account,
    Character,
    FlageloContribution,
    FlageloEvent,
    FlageloRegionProgress,
    Quest,
    WorldState,
)

SERVER = "ocaso"
T0 = datetime(2026, 11, 25, 15, 0, tzinfo=UTC)


class FakeSimulator:
    """Dano fixo por ataque; Defender passa pelo lote real (prevenção medida lá)."""

    def __init__(self, damage: int = 100, player_hp: int = 10_000):
        self.damage = damage
        self.player_hp = player_hp

    def __call__(self, level, boss):
        return self



def _name(index: int, base: int) -> str:
    letters = "abcdefghijklmnopqrstuvwxyz"
    return "Fla" + letters[base // 1000 % 26] + letters[index // 26 % 26] + letters[index % 26]


async def _characters(database, count: int, base: int = 880000, region="Terras do Ocaso"):
    async with database[1].begin() as session:
        for index in range(count):
            session.add(Account(telegram_id=base + index))
            session.add(
                Character(
                    telegram_id=base + index,
                    server_id=SERVER,
                    name=_name(index, base),
                    race="remanescente",
                    character_class="sentinela",
                    stage="menu",
                    ruleset_version="tdo-1.0.15",
                    level=10,
                    hp=Decimal("500"),
                    max_hp=Decimal("500"),
                    vigor=100,
                    max_vigor=100,
                )
            )
        await session.flush()
        rows = (
            await session.scalars(
                select(Character)
                .where(Character.telegram_id >= base, Character.telegram_id < base + count)
                .order_by(Character.telegram_id)
            )
        ).all()
        for row in rows:
            session.add(WorldState(character_id=row.id, region=region, location="x"))
        return [(row.telegram_id, row.id) for row in rows]




async def _bar(database, region_id: str) -> FlageloRegionProgress:
    async with database[1]() as session:
        return await session.get(FlageloRegionProgress, (SERVER, region_id))


async def _active(database) -> FlageloEvent | None:
    async with database[1]() as session:
        return await session.scalar(
            select(FlageloEvent).where(
                FlageloEvent.server_id == SERVER, FlageloEvent.status == "active"
            )
        )


@pytest.fixture
def service(database) -> FlageloService:
    return FlageloService(database[1], SERVER, FakeSimulator())


# ------------------------------------------------------------------ contribuição e spawn


async def test_activity_contributes_once_and_bar_increments(service, database):
    ((_, character_id),) = await _characters(database, 1)
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        assert await record_contribution(session, character, "dungeon", "dungeon:run1")
        assert not await record_contribution(session, character, "dungeon", "dungeon:run1")
        assert await record_contribution(session, character, "contract", "contract:c1")
        assert not await record_contribution(session, character, "ronda", "ronda:1")
    await service.apply_contributions(now=T0)
    await service.apply_contributions(now=T0)
    assert (await _bar(database, "tdo")).current_points == 8


async def test_concurrent_duplicate_callbacks_count_once(service, database):
    ((_, character_id),) = await _characters(database, 1)

    async def callback():
        async with database[1].begin() as session:
            character = await session.get(Character, character_id)
            await record_contribution(session, character, "hunt", "activity:same")

    await asyncio.gather(*(callback() for _ in range(5)))
    async with database[1]() as session:
        assert await session.scalar(select(func.count()).select_from(FlageloContribution)) == 1






# ------------------------------------------------------------------ combate
















# ------------------------------------------------------------------ escalonamento






# ------------------------------------------------------------------ morte e prêmio










async def test_mission_completion_contributes_four_in_its_region(service, database):
    ((_, character_id),) = await _characters(database, 1)
    async with database[1].begin() as session:
        quest = Quest(character_id=character_id, quest_id="P13", title="x", status="active", step=1)
        session.add(quest)
    async with database[1].begin() as session:
        quest = (await session.scalars(select(Quest))).one()
        quest.status = "completed"
    async with database[1].begin() as session:
        quest = (await session.scalars(select(Quest))).one()
        quest.step = 2  # outra escrita depois de concluída não conta de novo
    await service.apply_contributions(now=T0)
    async with database[1]() as session:
        rows = (await session.scalars(select(FlageloContribution))).all()
    assert [(row.kind, row.region_id, row.points) for row in rows] == [("mission", "nareth", 4)]
    assert (await _bar(database, "nareth")).current_points == 4




