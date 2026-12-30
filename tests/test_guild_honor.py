"""Honra da Guilda: níveis, limites semanais, ranking, telas e benefícios."""

from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta

import pytest

from asterion.application.cosmetics import CosmeticService
from asterion.application.guild_honor import grant_to_guild, grant_to_members, honor_total
from asterion.application.guilds import GuildError
from asterion.application.ranking import RankingService
from asterion.bot.guilds_ui import render_guild_menu, render_honor, render_mural
from asterion.domain.guild_honor import (
    GUILD_HONOR_COSMETICS,
    HonorSource,
    dungeon_counts,
    dungeon_crown_percent,
    dungeon_xp_percent,
    level_for,
    next_threshold,
    rename_cost,
)
from tests.test_guilds import _character_id, _invite_in, _seed, _service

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


def test_level_benefits():
    assert (rename_cost(4499, 500), rename_cost(4500, 500)) == (500, 250)
    assert (dungeon_crown_percent(6299), dungeon_crown_percent(6300)) == (0, 2)
    assert (dungeon_xp_percent(8499), dungeon_xp_percent(8500)) == (0, 2)


@pytest.mark.asyncio
async def test_cosmetics_follow_guild_level_and_membership(database):
    a = await _seed(database)
    service = _service(database)
    guild = await service.create_guild(a["Alpha"], "Vigilia", "VGL", now=NOW)
    await _invite_in(service, a["Alpha"], a["Bravo"], "Bravo", now=NOW)
    cosmetics = CosmeticService(database[1], service.server_id)
    ids = [cosmetic_id for cosmetic_id, *_ in GUILD_HONOR_COSMETICS]

    async def owned():
        view = await cosmetics.view(a["Bravo"])
        found = {
            item.cosmetic_id
            for category in view.categories
            for item in (*category.items, category.selected)
            if item
        }
        return [cosmetic_id for cosmetic_id in ids if cosmetic_id in found]

    assert await owned() == []
    async with database[1].begin() as session:
        await grant_to_guild(session, guild.guild_id, HonorSource.OATH, "seed", 3000, NOW)
    assert await owned() == ids[:2]
    async with database[1].begin() as session:
        await grant_to_guild(session, guild.guild_id, HonorSource.OATH, "top", 11500, NOW)
    assert await owned() == ids
    await cosmetics.select(a["Bravo"], ids[0], None)
    await service.leave(a["Bravo"], now=NOW)
    assert await owned() == []


@pytest.mark.asyncio
async def test_crest_note_and_mural_follow_level_and_leader(database):
    a = await _seed(database)
    service = _service(database)
    guild = await service.create_guild(a["Alpha"], "Vigilia", "VGL", now=NOW)
    sessions = database[1]

    async def honor(key, source, points, now=NOW):
        async with sessions.begin() as session:
            await grant_to_guild(session, guild.guild_id, source, key, points, now)

    async def fails(code, call):
        with pytest.raises(GuildError) as error:
            await call
        assert error.value.code == code

    await fails("honor_level", service.set_note(a["Alpha"], "Cinzas", now=NOW))
    assert await service.mural(a["Alpha"], now=NOW) is None

    old = NOW - timedelta(days=8)
    await honor("0" * 32, HonorSource.EXPEDITION, 50, old)
    for day in range(5):
        await honor(f"e{day}", HonorSource.EXPEDITION, 50, NOW - timedelta(hours=day + 1))
    await honor("fail", HonorSource.EXPEDITION, 20)
    await honor("o", HonorSource.OATH, 50)
    await honor("seed", HonorSource.DUNGEON, 8500)

    await fails("invalid_note", service.set_note(a["Alpha"], "x" * 301, now=NOW))
    await fails("text_has_link", service.set_note(a["Alpha"], "veja t.me/abc", now=NOW))
    await service.set_note(a["Alpha"], "x" * 300, now=NOW)
    view = await service.change_symbol(a["Alpha"], "🕷️", now=NOW)
    assert view.symbol == "🕷️"

    menu = render_guild_menu(view).text
    assert "Recado do Líder" in menu and len(re.sub(r"<[^>]+>", "", menu)) <= 1024

    mural = await service.mural(a["Alpha"], now=NOW)
    assert (mural.pages, len(mural.feats), mural.feats[0].mark) == (2, 4, 4)
    assert len((await service.mural(a["Alpha"], page=1, now=NOW)).feats) == 2
    text = render_mural(mural).text
    assert "30/12/2026" in text and "Marco 4" in text and "1/2" in text

    await _invite_in(service, a["Alpha"], a["Bravo"], "Bravo")
    await fails("no_permission", service.set_note(a["Bravo"], "Outro", now=NOW))
    assert await service.mural(999999, now=NOW) is None
