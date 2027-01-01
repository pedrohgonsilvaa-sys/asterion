"""XP perdido na derrota do Desbravar, e a volta dele com a vitória na mesma Região."""

import pytest

from asterion.application import road as road_application
from asterion.application.fallen_xp import SCOPE_FLAGELO, drop_event_xp
from asterion.bot.road_ui import render_road
from asterion.infrastructure.db.models import Character
from tests.test_story_act1 import ACTOR, _finish, _start


async def _fight(database_sessions, road, *, win):
    for _ in range(80):
        view = await road.explore(ACTOR)
        if view.kind == "combat":
            return await _finish(database_sessions, road, win=win)
        if view.kind.startswith("pvpve"):
            pytest.fail("busca de rival não deveria abrir sem outro jogador")
        await road.acknowledge_result(ACTOR, view.attempt_id)
    raise AssertionError("nenhuma luta")


@pytest.mark.asyncio
async def test_defeat_warns_and_victory_in_the_same_region_returns_the_xp(database, monkeypatch):
    # O Refúgio sorteia o Local do Desbravar; numa queda fora da Estrada o personagem pode
    # parar num Local ainda não descoberto, onde o Desbravar não responde.
    monkeypatch.setitem(
        road_application.HUB_DESBRAVAR_DELEGATES,
        road_application.REFUGE,
        ((road_application.ROAD_LOCATION, 0),),
    )
    character_id, sessions, _story, road = await _start(database, level=8)
    async with sessions.begin() as session:
        (await session.get(Character, character_id)).xp = 95
    lost = await _fight(sessions, road, win=False)
    text = render_road(lost).text
    assert "Você perdeu" in text and "Terras do Ocaso" in text
    async with sessions.begin() as session:
        character = await session.get(Character, character_id)
        # O Bestiário e os achados podem somar um pouco de XP antes ou depois da queda.
        fallen = character.fallen_xp
        assert character.level == 8 and character.xp >= 85
        assert 10 <= fallen <= (character.xp + fallen) // 5  # cai só uma parte pequena
        assert f"{fallen} XP" in text
        character.hp = character.max_hp
        character.xp = 0
    await road.acknowledge_defeat(ACTOR)
    won = await _fight(sessions, road, win=True)
    assert f"Recuperou {fallen} XP" in render_road(won).text
    async with sessions() as session:
        character = await session.get(Character, character_id)
        assert character.fallen_xp == 0 and character.xp >= fallen


@pytest.mark.asyncio
async def test_event_takes_xp_only_on_the_first_fall(database):
    character_id, sessions, _story, _road = await _start(database, level=8)
    async with sessions.begin() as session:
        (await session.get(Character, character_id)).xp = 100
    for _ in range(3):
        await drop_event_xp(sessions, [character_id], SCOPE_FLAGELO, "varkhenn", "flagelo:1")
    async with sessions() as session:
        character = await session.get(Character, character_id)
        assert (character.xp, character.fallen_xp) == (90, 10)
