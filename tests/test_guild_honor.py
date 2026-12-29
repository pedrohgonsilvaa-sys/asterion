"""Honra da Guilda, etapa 1: níveis, limites semanais, ranking e telas."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from asterion.application.guild_honor import grant_to_guild, grant_to_members, honor_total
from asterion.application.ranking import RankingService
from asterion.bot.guilds_ui import render_honor
from asterion.domain.guild_honor import HonorSource, dungeon_counts, level_for, next_threshold
from tests.test_guilds import _character_id, _seed, _service

NOW = datetime(2026, 12, 30, 15, 0, tzinfo=UTC)  # quarta
NEXT_WEEK = NOW + timedelta(days=7)


def test_levels_and_dungeon_band():
    assert (level_for(0), level_for(299), level_for(300), level_for(14500)) == (1, 1, 2, 10)
    assert (next_threshold(0), next_threshold(14500)) == (300, None)
    assert dungeon_counts(9, 10) and dungeon_counts(16, 11) and dungeon_counts(16, 10)
    assert not dungeon_counts(9, 11) and not dungeon_counts(6, 60)


@pytest.mark.asyncio
async def test_member_cap_repeat_and_guild_sources(database):
    a = await _seed(database)
    service = _service(database)
    guild = await service.create_guild(a["Alpha"], "Vigilia", "VGL", now=NOW)
    member = await _character_id(database, "Alpha")
    sessions = database[1]

    async def dungeon(key, points=30, now=NOW):
        async with sessions.begin() as session:
            found = await grant_to_members(
                session, [member], HonorSource.DUNGEON, key, points, now
            )
        return found[member].amount if member in found else 0

    assert [await dungeon(k) for k in ("a", "a", "b", "c", "d", "e")] == [30, 0, 30, 30, 10, 0]
    assert await dungeon("f", now=NEXT_WEEK) == 30

    async def battle(key):
        async with sessions.begin() as session:
            return await grant_to_guild(
                session, guild.guild_id, HonorSource.BATTLE, key, 30, NOW, per_week=2
            )

    # Fora do limite de 100/500: só o teto de 2 Batalhas por semana.
    assert [await battle(k) for k in ("x", "x", "y", "z")] == [30, 0, 30, 0]
    async with sessions() as session:
        assert await honor_total(session, guild.guild_id) == 190

    view = await service.honor(a["Alpha"], now=NOW)
    assert (view.total, view.guild_week, view.member_week) == (190, 100, 100)
    text = render_honor(view).text
    assert "✅ 1." in text and "🔒 2." in text and "faltam 110" in text

    board = await RankingService(sessions, service.server_id).guild_board(a["Alpha"])
    assert [(row.name, row.honor) for row in board.rows] == [("Vigilia", 190)]


@pytest.mark.asyncio
async def test_guild_weekly_cap_and_no_guild(database):
    a = await _seed(database)
    service = _service(database)
    guild = await service.create_guild(a["Alpha"], "Vigilia", "VGL", now=NOW)
    member = await _character_id(database, "Alpha")
    outsider = await _character_id(database, "Bravo")
    async with database[1].begin() as session:
        await grant_to_guild(session, guild.guild_id, HonorSource.DUNGEON, "seed", 495, NOW)
        found = await grant_to_members(
            session, [member, outsider], HonorSource.FLAGELO, "boss", 20, NOW
        )
    assert {key: value.amount for key, value in found.items()} == {member: 5}
