"""Mapa, HUD, refúgio, loja, Desbravar e PvPvE nas Regiões 2 a 6, pelos botões do bot."""

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application.npc_shop import NpcShopService, ShopRejected
from asterion.application.road import HUB_DESBRAVAR_DELEGATES
from asterion.application.world import BRAZIER_ID, WorldService, actor_region_key
from asterion.bot.map_ui import LOCKED_NOTICE
from asterion.bot.road_ui import render_road
from asterion.bot.world_handlers import world_router
from asterion.domain.npc_shop import shop_equipment
from asterion.domain.region_hubs import REGION_HUBS
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    ExplorationAttempt,
    RegionPassage,
    WorldState,
)
from tests.test_creation_ui import callback_update
from tests.test_pvpve_integration import ACTORS, _seed_hunters

ACTOR = ACTORS[0]
OTHERS = ("vde", "nareth", "varzeas", "altos", "confins")


async def _finish_prologue(database, character_id):
    async with database[1].begin() as session:
        (await session.get(Character, character_id)).stage = "menu:ready"
        session.add(Brazier(character_id=character_id, brazier_id=BRAZIER_ID))


async def _open_region(database, character_id, key):
    """O mesmo que o Desbravar grava ao achar a Passagem."""
    async with database[1].begin() as session:
        session.add(RegionPassage(character_id=character_id, region_key=key))
        session.add(Brazier(character_id=character_id, brazier_id=REGION_HUBS[key].brazier_id))


class _Player:
    def __init__(self, database, road, actor=ACTOR):
        self.actor, self.count = actor, 0
        self.bot = Bot("123456:local-test-token")
        self.bot.session.make_request = AsyncMock(return_value=True)
        self.dispatcher = Dispatcher(disable_fsm=True)
        self.dispatcher.include_router(
            world_router(WorldService(database[1], "ocaso"), {}, road=road)
        )

    async def tap(self, data):
        """Toca o botão; devolve (texto da tela, botões, aviso)."""
        self.count += 1
        self.bot.session.make_request.reset_mock()
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, update_id=self.actor + self.count, actor=self.actor)
        )
        methods = [call.args[1] for call in self.bot.session.make_request.call_args_list]
        screens = [m for m in methods if getattr(m, "reply_markup", None) is not None]
        alerts = [m.text for m in methods if getattr(m, "show_alert", None)]
        if not screens:
            return None, {}, alerts
        last = screens[-1]
        text = getattr(last, "text", None) or getattr(last, "caption", None)
        buttons = {
            b.text: b.callback_data for row in last.reply_markup.inline_keyboard for b in row
        }
        return text, buttons, alerts


@pytest.mark.asyncio
async def test_locked_region_only_warns_and_current_region_opens_its_hud(database):
    characters, road = await _seed_hunters(database, 1)
    await _finish_prologue(database, characters[ACTOR])
    player = _Player(database, road)
    _, buttons, _ = await player.tap("world:map")
    assert buttons["🌘 Terras do Ocaso"] == "world:map:go:tdo"
    assert [t for t in buttons if t.startswith("🔒")] == [
        f"🔒{REGION_HUBS[key].emoji} {REGION_HUBS[key].region}" for key in OTHERS
    ]

    text, _, alerts = await player.tap("world:map:go:vde")
    assert text is None and alerts == [LOCKED_NOTICE]
    text, buttons, _ = await player.tap("world:map:go:tdo")
    assert "Terras do Ocaso" in text and buttons["⛰️ Aventura"] == "adv:hub"
    async with database[1]() as session:
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == characters[ACTOR])
        )
        assert world.region == "Terras do Ocaso"


@pytest.mark.parametrize("key", OTHERS)
@pytest.mark.asyncio
async def test_region_works_like_ocaso_from_map_to_rest(database, key):
    hub = REGION_HUBS[key]
    characters, road = await _seed_hunters(database, 1)
    await _finish_prologue(database, characters[ACTOR])
    await _open_region(database, characters[ACTOR], key)
    player = _Player(database, road)
    _, buttons, _ = await player.tap("world:map")
    assert f"{hub.emoji} {hub.region}" in buttons

    text, buttons, alerts = await player.tap(f"world:map:go:{key}")
    assert not alerts and f"{hub.emoji} {hub.region}" in text
    assert buttons["👤 Personagem"] == "character:root" and buttons["🏪 Mercado"] == "mkt:root"
    assert await actor_region_key(database[1], "ocaso", ACTOR) == key
    # Tocar de novo na Região atual abre o mesmo HUD.
    assert (await player.tap(f"world:map:go:{key}"))[0] == text

    _, buttons, _ = await player.tap("adv:hub")
    assert buttons[f"{hub.emoji} {hub.hub}"] == "refuge:local"
    text, buttons, _ = await player.tap("refuge:local")
    assert "refuge:brazier" in buttons.values()
    assert hub.hub in text
    for callback in [c for c in buttons.values() if c.startswith("refuge:")]:
        if callback != "refuge:darian":
            assert (await player.tap(callback))[0], callback

    async with database[1].begin() as session:
        (await session.get(Character, characters[ACTOR])).hp = 1
    await player.tap("refuge:brazier")
    _, _, alerts = await player.tap("refuge:rest")
    assert not alerts
    async with database[1]() as session:
        character = await session.get(Character, characters[ACTOR])
        assert character.hp == character.max_hp


@pytest.mark.parametrize("key", OTHERS)
@pytest.mark.asyncio
async def test_shop_of_the_region_sells_only_its_own_items(database, key):
    characters, road = await _seed_hunters(database, 1)
    await _open_region(database, characters[ACTOR], key)
    assert await road.travel_map_region(ACTOR, key)
    async with database[1].begin() as session:
        character = await session.get(Character, characters[ACTOR])
        character.crowns, character.level = 100_000, 60
    shop = NpcShopService(database[1], "ocaso")
    view = await shop.view(ACTOR)
    assert view.at_shop and view.region_key == key
    foreign = await shop.buy_equipment(ACTOR, shop_equipment("tdo")[0].template_id)
    assert foreign.reason is ShopRejected.UNKNOWN_ITEM
    entry = shop_equipment(key)[0]
    bought = await shop.buy_equipment(ACTOR, entry.template_id)
    assert bought.ok and bought.crowns_delta == -entry.price


async def _travel(database, road, characters, actor, key):
    await _open_region(database, characters[actor], key)
    assert await road.travel_map_region(actor, key)


@pytest.mark.parametrize("key", OTHERS)
@pytest.mark.asyncio
async def test_two_players_of_the_region_meet_in_desbravar(database, monkeypatch, key):
    import asterion.application.road as road_module

    def always_a_fight(seed, level, recent, excluded, profile):
        fight = next(item for item in profile.results if item.category == "combat")
        return fight.category, fight.result_id, fight.text

    monkeypatch.setattr(road_module, "DESBRAVAR_ENCOUNTER_PERCENT", 100)
    monkeypatch.setattr(road_module, "_explore_result", always_a_fight)
    monkeypatch.setattr(road_module, "brazier_find_percent", lambda known: 0)
    monkeypatch.setattr(road_module, "dungeon_find_percent", lambda known: 0)
    characters, road = await _seed_hunters(database)
    for actor in ACTORS[:2]:
        await _travel(database, road, characters, actor, key)
    async with database[1].begin() as session:
        session.add(
            ExplorationAttempt(
                character_id=characters[ACTORS[1]],
                local_id=HUB_DESBRAVAR_DELEGATES[REGION_HUBS[key].hub][0][0],
                ruleset_version="test",
                seed="nearby",
                category="resource",
                result_id="test.nearby",
                status="completed",
                result_acknowledged=True,
                created_at=datetime.now(UTC) - timedelta(seconds=30),
            )
        )
    waiting = await road.explore(ACTORS[0])
    assert waiting.kind == "pvpve_search"
    assert "Ocaso" not in render_road(waiting).text
    met = await road.explore(ACTORS[1])
    assert met.kind == "combat" and met.combat_context == "pvpve"


@pytest.mark.parametrize("key", OTHERS)
@pytest.mark.asyncio
async def test_level_one_explores_and_loses_inside_the_region(database, monkeypatch, key):
    """Qualquer nível desbrava em qualquer Região; a queda termina no Braseiro do refúgio."""
    import asterion.application.road as road_module

    # Braseiro achado no sorteio mudaria o lugar da volta depois da queda.
    monkeypatch.setattr(road_module, "brazier_find_percent", lambda known: 0)
    hub = REGION_HUBS[key]
    characters, road = await _seed_hunters(database, 1)
    await _travel(database, road, characters, ACTOR, key)
    fight = None
    for _ in range(25):
        view = await road.explore(ACTOR)
        assert view is not None, await road.explore_diagnosis(ACTOR)
        assert "Ocaso" not in render_road(view).text
        if view.kind == "combat":
            fight = view
            break
        await road.acknowledge_result(ACTOR, view.attempt_id)
        async with database[1].begin() as session:
            character = await session.get(Character, characters[ACTOR])
            character.vigor = character.max_vigor
            for attempt in await session.scalars(select(ExplorationAttempt)):
                attempt.created_at = datetime.now(UTC) - timedelta(hours=2)
    assert fight is not None
    for _ in range(60):
        state = fight.combat
        fight = await road.action(ACTOR, fight.activity_id, state.version, "attack")
        if fight.kind != "combat":
            break
    assert fight.recovery_location == hub.hub
    screen = render_road(fight)
    assert "Derrota" in screen.text and "Ocaso" not in screen.text
    assert screen.image_key == hub.brazier_id
