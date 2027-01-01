"""Classificação: Abates do Desbravar, Guildas e os botões de cada jogador."""

import importlib.util
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import select, text

from asterion.application.contracts import count_defeated
from asterion.application.pvp import RankingView
from asterion.application.ranking import GuildBoardView, LevelBoardView, RankingService
from asterion.bot.ranking_ui import (
    render_craft_board,
    render_craft_picker,
    render_elo_board,
    render_flagelo_board,
    render_guild_board,
    render_kills_board,
    render_level_board,
)
from asterion.bot.social_ui import _ORIGINS
from asterion.domain import flagelos as fl
from asterion.domain.flagelo_lore import FLAGELO_EMOJI
from asterion.infrastructure.db.models import (
    Character,
    CharacterProfession,
    FlageloEvent,
    FlageloParticipant,
    Guild,
    GuildApplication,
    GuildBattleProfile,
    GuildMember,
)
from tests.test_social import ANA, BEA, CAI, SERVER, _seed

NOW = datetime(2026, 12, 24, 12, tzinfo=UTC)


def _callbacks(screen):
    return [[b.callback_data for b in row] for row in screen.keyboard.inline_keyboard]


def test_empty_boards_are_italic_without_emoji():
    elo = render_elo_board(RankingView((), None, 0))
    empty = LevelBoardView((), 0, 1, None)
    for screen in (elo, render_level_board(empty), render_kills_board(empty)):
        assert "🚫" not in screen.text and screen.text.endswith(".</i>")
    assert "5 partidas de Colocação" in elo.text
    assert render_guild_board(GuildBoardView((), 0, 1, None)).text.endswith("lista.</i>")


def test_every_board_origin_returns_to_a_ranking_screen():
    assert _ORIGINS["l"] == "rk:lv" and _ORIGINS["a"] == "rk:a" and _ORIGINS["e"] == "rk:e"
    assert _ORIGINS["c0"].startswith("rk:c:") and _ORIGINS["r0"].startswith("rk:r:")


def test_group_kills_do_not_count_fallen_allies():
    class F:
        def __init__(self, hp):
            self.hp = hp

    fighters = {"player": F(0), "player_2": F(3), "enemy": F(0), "enemy_2": F(0), "x": F(1)}
    assert count_defeated(fighters, {"player", "player_2"}) == 2


@pytest.mark.asyncio
async def test_kills_board_orders_and_has_player_buttons(database):
    ids = await _seed(database)
    async with database[1].begin() as session:
        (await session.get(Character, ids[ANA])).road_kills = 4
        (await session.get(Character, ids[BEA])).road_kills = 1204
    view = await RankingService(database[1], SERVER).kills_board(ANA)
    assert [(row.name, row.kills) for row in view.rows] == [("Bea", 1204), ("Ana", 4)]
    assert view.own_position == 2
    screen = render_kills_board(view)
    assert "<b>Bea</b>\n✨ <code>Nv. 30</code>\n🐾 <code>1.204 Abates</code>" in screen.text
    bea = ids[BEA].hex
    # A própria pessoa não recebe botões.
    assert _callbacks(screen)[:2] == [
        [f"so:p:{bea}:a", f"so:grp:{bea}", f"so:sr:{bea}"],
        ["rk:root"],
    ]
    level = await RankingService(database[1], SERVER).level_board(ANA)
    assert len(render_level_board(level).keyboard.inline_keyboard) == 4


def test_craft_picker_has_one_button_per_line():
    rows = _callbacks(render_craft_picker())
    assert [row[0] for row in rows[:5]] == [
        "rk:o:blacksmith",
        "rk:o:artificer",
        "rk:o:alchemist",
        "rk:o:leatherworker",
        "rk:o:jeweler",
    ]
    assert all(len(row) == 1 for row in rows[:5])


@pytest.mark.asyncio
async def test_craft_board_orders_by_craft_level_and_puts_level_after_legacy(database):
    ids = await _seed(database)
    async with database[1].begin() as session:
        (await session.get(Character, ids[BEA])).legacy_level = 1
        for actor, level, pxp in ((ANA, 7, 0), (BEA, 7, 3)):
            session.add(
                CharacterProfession(
                    character_id=ids[actor],
                    slot="primary",
                    profession_id="blacksmith",
                    level=level,
                    pxp=pxp,
                )
            )
    service = RankingService(database[1], SERVER)
    view = await service.craft_board(ANA, "blacksmith")
    assert [(row.name, row.craft_level) for row in view.rows] == [("Bea", 7), ("Ana", 7)]
    assert view.own_position == 2
    screen = render_craft_board(view, "blacksmith")
    assert (
        "<b>Bea</b>\n🏛️ Legado I · <code>Nv. 30</code>\n⚒️ <code>Ferreiro Nv. 7</code>"
        in screen.text
    )
    assert _callbacks(screen)[0][0] == f"so:p:{ids[BEA].hex}:o0"
    assert _ORIGINS["o0"] == "rk:o:blacksmith"
    empty = await service.craft_board(ANA, "alchemist")
    assert render_craft_board(empty, "alchemist").text.endswith("lista.</i>")


@pytest.mark.asyncio
async def test_guild_board_order_and_buttons(database):
    ids = await _seed(database)
    winner, crowd, closed = uuid4(), uuid4(), uuid4()
    async with database[1].begin() as session:
        for guild_id, name, tag, state in (
            (winner, "Rosas", "RSN", "open"),
            (crowd, "Bruma", "BRM", "open"),
            (closed, "Cinzas", "CNZ", "closed"),
        ):
            session.add(
                Guild(id=guild_id, server_id=SERVER, name=name, tag=tag, recruitment=state)
            )
        await session.flush()
        session.add(
            GuildBattleProfile(
                guild_id=winner, server_id=SERVER, real_battles=1, wins=1, points=3
            )
        )
        session.add(
            GuildMember(
                character_id=ids[ANA], guild_id=crowd, role="leader", joined_at=NOW, role_since=NOW
            )
        )
        application = GuildApplication(
            guild_id=winner, character_id=ids[CAI], server_id=SERVER, created_at=NOW
        )
        session.add(application)
        await session.flush()
        application_id = application.id
    service = RankingService(database[1], SERVER)

    view = await service.guild_board(BEA)
    assert [row.name for row in view.rows] == ["Rosas", "Bruma", "Cinzas"]
    screen = render_guild_board(view)
    assert "🎖️ <b>Nível 1</b> · <code>0 Honra</code>" in screen.text
    assert "Vitória" not in screen.text and "Coroa" not in screen.text
    assert "#1 🥇🏰 <b>[RSN] Rosas</b>\n" in screen.text
    assert screen.keyboard.inline_keyboard[0][1].text == "📨"
    rows = _callbacks(screen)
    assert all(len(data) <= 64 for row in rows for data in row)
    assert [row[1].rsplit(":", 1)[0] for row in rows[:2]] == ["guild:apply", "guild:apply"]
    # Recrutamento fechado também tem o botão: o toque explica o motivo.
    assert rows[2][1].startswith("guild:apply:")

    member = await service.guild_board(ANA)
    assert member.own_position == 2
    rows = _callbacks(render_guild_board(member))
    assert rows[0][1].startswith("guild:apply:") and rows[1][1].startswith("guild:leave:")

    waiting = await service.guild_board(CAI)
    assert waiting.rows[0].pending_application == application_id
    assert _callbacks(render_guild_board(waiting))[0][1].startswith("guild:cancelapp:")


@pytest.mark.asyncio
async def test_migration_counts_the_fights_already_won(database):
    ids = await _seed(database)
    path = next(Path("alembic/versions").glob("*_0088_road_kills.py"))
    spec = importlib.util.spec_from_file_location("road_kills_migration", path)
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)
    snapshot = (
        '{"result": "%s", "fighters": {"player": {"hp": "0"}, "enemy": {"hp": "0.0"},'
        ' "enemy_2": {"hp": "-3"}, "enemy_3": {"hp": "9"}}}'
    )
    async with database[1].begin() as session:
        for content, result in (
            ("road_exploration", "victory"),
            ("road_manual_hunt", "victory"),
            ("road_exploration", "defeat"),
            ("dungeon", "victory"),
        ):
            activity, encounter = uuid4(), uuid4()
            await session.execute(
                text(
                    "INSERT INTO game_activities (id, character_id, content_id, status,"
                    " state_version, ruleset_version)"
                    " VALUES (:a, :c, :k, 'completed', 0, 'test')"
                ),
                {"a": activity, "c": ids[ANA], "k": content},
            )
            await session.execute(
                text("INSERT INTO encounters (id, game_activity_id) VALUES (:e, :a)"),
                {"e": encounter, "a": activity},
            )
            await session.execute(
                text(
                    "INSERT INTO combats (id, encounter_id, snapshot)"
                    " VALUES (:i, :e, CAST(:s AS jsonb))"
                ),
                {"i": uuid4(), "e": encounter, "s": snapshot % result},
            )
        await session.execute(text(migration._BACKFILL))
    async with database[1]() as session:
        assert (await session.get(Character, ids[ANA])).road_kills == 4
        assert (await session.get(Character, ids[BEA])).road_kills == 0


@pytest.mark.asyncio
async def test_flagelo_board_lists_the_last_defeated_participants(database):
    ids = await _seed(database)
    service = RankingService(database[1], SERVER)
    assert "ainda chegou" in render_flagelo_board(await service.flagelo_board(ANA)).text
    region = fl.REGIONS[0]
    async with database[1].begin() as session:
        session.add(
            FlageloEvent(
                server_id=SERVER,
                region_id=region.region_id,
                flagelo_id=region.flagelo.flagelo_id,
                cycle=1,
                status="defeated",
                spawned_at=NOW,
                defeated_at=NOW,
                base_hp=1,
                base_atq=1,
                base_def=1,
                base_agi=1,
                max_hp=1,
                attack=1,
                hp_current=0,
                hp_scaling_bonus=0,
                atq_scaling_bonus=0,
                rankings={
                    "offensive": [
                        {"position": 1, "character_id": str(ids[BEA]), "name": "Bea", "value": 90}
                    ]
                },
            )
        )
        await session.flush()
        event = await session.scalar(
            select(FlageloEvent).order_by(FlageloEvent.defeated_at.desc())
        )
        session.add(
            FlageloParticipant(
                flagelo_id=event.id,
                character_id=ids[BEA],
                joined_at=NOW,
                effective_damage=90,
            )
        )
    screen = render_flagelo_board(await service.flagelo_board(ANA))
    assert region.flagelo.name in screen.text and "<b>Bea</b> · <code>90</code>" in screen.text
    assert _callbacks(screen)[0][0] == f"so:p:{ids[BEA].hex}:f2"
    assert _ORIGINS["f2"] == "rk:f"
    assert screen.keyboard.inline_keyboard[0][0].text.startswith("#1 ")
    other = fl.REGIONS[1]
    async with database[1].begin() as session:
        session.add(
            FlageloEvent(
                server_id=SERVER,
                region_id=other.region_id,
                flagelo_id=other.flagelo.flagelo_id,
                cycle=1,
                status="defeated",
                spawned_at=NOW,
                defeated_at=NOW + timedelta(hours=1),
                base_hp=1,
                base_atq=1,
                base_def=1,
                base_agi=1,
                max_hp=1,
                attack=1,
                hp_current=0,
                hp_scaling_bonus=0,
                atq_scaling_bonus=0,
                rankings={
                    "offensive": [
                        {"position": 1, "character_id": str(ids[CAI]), "name": "Cai", "value": 7}
                    ]
                },
            )
        )
        await session.flush()
        event = await session.scalar(
            select(FlageloEvent).order_by(FlageloEvent.defeated_at.desc())
        )
        session.add(
            FlageloParticipant(
                flagelo_id=event.id,
                character_id=ids[CAI],
                joined_at=NOW,
                effective_damage=7,
            )
        )
    first = render_flagelo_board(await service.flagelo_board(ANA))
    assert "<code>1/2</code>" in first.text and other.flagelo.name in first.text
    assert ["rk:f:1"] in _callbacks(first)
    assert f"{FLAGELO_EMOJI[other.flagelo.flagelo_id]} <b>{other.flagelo.name}" in first.text
    second = render_flagelo_board(await service.flagelo_board(ANA, page=1))
    assert "<code>2/2</code>" in second.text and region.flagelo.name in second.text
    # Outra derrota do mesmo Flagelo não vira outra página.
    async with database[1].begin() as session:
        old = await session.scalar(
            select(FlageloEvent).where(FlageloEvent.flagelo_id == region.flagelo.flagelo_id)
        )
        values = {c.key: getattr(old, c.key) for c in FlageloEvent.__table__.columns}
        values |= {"id": uuid4(), "cycle": 2, "defeated_at": NOW - timedelta(days=1)}
        session.add(FlageloEvent(**values))
    again = await service.flagelo_board(ANA)
    assert again.pages == 2


def test_flagelo_board_shows_five_while_rewards_stay_top_three():
    entries = [
        fl.RankingEntry(number, fl.ParticipationMetrics(effective_damage=number), None)
        for number in range(1, 8)
    ]
    assert len(fl.rank("offensive", entries)) == 3
    assert len(fl.rank("offensive", entries, fl.BOARD_SIZE)) == 5
