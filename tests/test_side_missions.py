"""Missões Secundárias jogadas contra PostgreSQL e pelos botões."""

import asyncio
from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application import side_missions as side_app
from asterion.application import story as story_app
from asterion.application.chronicle import ChronicleService
from asterion.application.contracts import ContractService
from asterion.application.engagement import DailyGiftService
from asterion.application.road import REFUGE, VDE_VIGILIA
from asterion.application.side_missions import SideMissionService
from asterion.application.world import WorldService
from asterion.bot.desbravar_finds import SideFind
from asterion.bot.refuge_hud import RefugeHudLoader
from asterion.bot.side_handlers import side_router
from asterion.bot.side_ui import add_mission_buttons, render_diary_side, render_side
from asterion.bot.story_handlers import story_router
from asterion.bot.world_handlers import world_router
from asterion.domain import side_missions as catalog
from asterion.domain.region_hubs import REGION_HUBS, NpcRole
from asterion.domain.side_missions import SideError
from asterion.infrastructure.db.models import (
    Character,
    ExplorationAttempt,
    HuntContext,
    RewardEvent,
    SideMissionProgress,
    StoryProgress,
    WorldState,
)
from tests.test_creation_ui import callback_update
from tests.test_story_act1 import ACTOR, _finish, _start


@pytest.fixture(autouse=True)
def _side_on():
    side_app.set_enabled(True)
    story_app.set_enabled(True)
    yield
    side_app.set_enabled(False)
    story_app.set_enabled(False)


async def _setup(database, *, roll=lambda: 0, level=20):
    character_id, sessions, story, road = await _start(database, level=level)
    return character_id, sessions, SideMissionService(sessions, "ocaso", roll=roll), story, road


async def _row(sessions, character_id, mission):
    async with sessions() as session:
        return await session.get(SideMissionProgress, (character_id, mission))


async def _move(sessions, character_id, location):
    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = location


async def _pick(side, label):
    view = await side.reopen(ACTOR)
    index = next(index for index, text in view.options if text == label)
    return await side.choose(ACTOR, view.mission, view.version, index)


@pytest.mark.asyncio
async def test_full_mission_pays_once_even_with_two_clicks(database):
    character_id, sessions, side, _story, _road = await _setup(database)
    assert await side.menu(ACTOR, "tdo") == ("S1.1", "S1.2")  # a 3ª pede o Ato 1
    async with sessions() as session:
        before = await session.get(Character, character_id)
        xp, crowns, vigor = before.xp, before.crowns, before.vigor
    offer = await side.talk(ACTOR, "S1.1")
    assert offer.kind == "offer"
    await side.accept(ACTOR, "S1.1", offer.version)
    with pytest.raises(SideError, match="stale"):
        await side.accept(ACTOR, "S1.1", offer.version)
    assert (await side.talk(ACTOR, "S1.1")).kind == "reminder"
    # Sem limite: a outra missão da Região também pode ser aceita.
    await side.accept(ACTOR, "S1.2", 0)
    await side.abandon(ACTOR, "S1.2", 1)

    assert await side.reopen(ACTOR) is None
    scene = await side.search(ACTOR)
    assert scene.kind == "scene"
    async with sessions() as session:
        assert (await session.get(Character, character_id)).vigor <= vigor
    assert await side.reopen(ACTOR) == scene  # parada, reabre igual
    answer = await _pick(side, "👣 Seguir o Rastro")
    assert answer.fight is None
    assert await side.proceed(ACTOR, "S1.1", answer.version) is None

    deliver = await side.talk(ACTOR, "S1.1")
    assert (deliver.kind, deliver.screen) == ("deliver", "4B")
    results = await asyncio.gather(
        side.deliver(ACTOR, "S1.1", deliver.version),
        side.deliver(ACTOR, "S1.1", deliver.version),
        return_exceptions=True,
    )
    assert sum(isinstance(item, SideError) for item in results) == 1
    async with sessions() as session:
        character = await session.get(Character, character_id)
        assert (character.xp - xp, character.crowns - crowns) == (30, 6)
        sources = (await session.scalars(select(RewardEvent.source_id))).all()
        assert sources.count("side:S1.1") == 1
    assert await side.menu(ACTOR, "tdo") == ("S1.2",)


@pytest.mark.asyncio
async def test_third_mission_appears_after_the_act(database):
    character_id, sessions, side, _story, _road = await _setup(database)
    assert "S1.3" not in await side.menu(ACTOR, "tdo")
    with pytest.raises(SideError):
        await side.talk(ACTOR, "S1.3")
    async with sessions.begin() as session:
        session.add(
            StoryProgress(
                character_id=character_id, act=1, node="done:3", updated_at=datetime.now(UTC)
            )
        )
    assert await side.menu(ACTOR, "tdo") == ("S1.1", "S1.2", "S1.3")


@pytest.mark.asyncio
async def test_abandon_frees_the_slot_and_resumes_later(database):
    character_id, sessions, side, _story, _road = await _setup(database)
    await side.accept(ACTOR, "S1.2", 0)
    await side.search(ACTOR)
    answer = await _pick(side, "✋ Aproximar a Mão")
    # A segunda cena vem logo depois, sem outro Desbravar.
    assert (await side.proceed(ACTOR, "S1.2", answer.version)).screen == "3"
    row = await _row(sessions, character_id, "S1.2")
    assert row.node == "screen:2"
    await side.abandon(ACTOR, "S1.2", row.state_version)
    assert await side.search(ACTOR) is None
    await side.accept(ACTOR, "S1.1", 0)  # a vaga ficou livre
    other = await _row(sessions, character_id, "S1.1")
    await side.abandon(ACTOR, "S1.1", other.state_version)
    await side.accept(ACTOR, "S1.2", (await _row(sessions, character_id, "S1.2")).state_version)
    row = await _row(sessions, character_id, "S1.2")
    assert (row.node, row.choices, row.abandoned) == ("screen:2", ["s12_mao"], False)


@pytest.mark.asyncio
@pytest.mark.parametrize("win", [True, False])
async def test_scene_fight_advances_only_with_the_victory(database, win):
    character_id, sessions, side, _story, road = await _setup(database)
    await side.accept(ACTOR, "S1.1", 0)
    await side.search(ACTOR)
    answer = await _pick(side, "🧺 Virar a Caixa")
    assert answer.fight is not None
    assert (await side.proceed(ACTOR, "S1.1", answer.version)).screen == "2A"

    first, second = await asyncio.gather(
        road.explore(ACTOR, scene=answer.fight), road.explore(ACTOR, scene=answer.fight)
    )
    assert first.kind == "combat" and second.activity_id == first.activity_id
    assert await side.reopen(ACTOR) is None  # luta aberta: o Desbravar não mostra a cena
    done = await _finish(sessions, road, win=win)
    assert not done.story_fight
    row = await _row(sessions, character_id, "S1.1")
    assert row.node == ("report" if win else "answer:1")
    async with sessions() as session:
        assert len((await session.scalars(select(ExplorationAttempt))).all()) == 1
    if win:
        await road.acknowledge_result(ACTOR, done.attempt_id)
        assert await road.explore(ACTOR, scene=answer.fight) is None  # clique antigo


@pytest.mark.asyncio
async def test_abandoned_during_the_fight_does_not_advance(database):
    character_id, sessions, side, _story, road = await _setup(database)
    await side.accept(ACTOR, "S1.1", 0)
    await side.search(ACTOR)
    answer = await _pick(side, "🧺 Virar a Caixa")
    await road.explore(ACTOR, scene=answer.fight)
    async with sessions.begin() as session:
        (await session.get(SideMissionProgress, (character_id, "S1.1"))).abandoned = True
    await _finish(sessions, road)
    assert (await _row(sessions, character_id, "S1.1")).node == "answer:1"


@pytest.mark.asyncio
async def test_rastro_vermelho_is_always_a_plain_portador_rubro(database):
    character_id, sessions, side, _story, road = await _setup(database, level=40)
    await _move(sessions, character_id, REGION_HUBS["varzeas"].hub)
    await side.accept(ACTOR, "S4.2", 0)
    await side.search(ACTOR)
    answer = await _pick(side, "🌿 Entrar nos Juncos")
    assert (await road.explore(ACTOR, scene=answer.fight)).kind == "combat"
    async with sessions() as session:
        context = (await session.scalars(select(HuntContext))).one()
        assert (context.creature_id, context.variant) == ("portador_rubro", None)


@pytest.mark.asyncio
async def test_outside_the_region_nothing_is_drawn_and_old_buttons_do_nothing(database):
    character_id, sessions, side, _story, _road = await _setup(database, roll=lambda: 99)
    await side.accept(ACTOR, "S1.1", 0)
    await _move(sessions, character_id, VDE_VIGILIA)
    assert await side.search(ACTOR) is None
    assert (await _row(sessions, character_id, "S1.1")).misses == 0
    await _move(sessions, character_id, REFUGE)
    found = [await side.search(ACTOR) for _ in range(8)]
    assert [view is not None for view in found] == [False] * 7 + [True]
    await _move(sessions, character_id, VDE_VIGILIA)
    with pytest.raises(SideError, match="far_away"):
        await side.choose(ACTOR, "S1.1", found[-1].version, 0)


@pytest.mark.asyncio
async def test_disabled_key_hides_everything_and_keeps_progress(database):
    character_id, sessions, side, _story, _road = await _setup(database)
    await side.accept(ACTOR, "S1.1", 0)
    side_app.set_enabled(False)
    assert await side.menu(ACTOR, "tdo") == ()
    assert await side.search(ACTOR) is None
    side_app.set_enabled(True)
    assert (await _row(sessions, character_id, "S1.1")).node == "find:1"


@pytest.mark.asyncio
async def test_buttons_from_the_npc_to_the_delivery_and_story_comes_first(database, monkeypatch):
    character_id, sessions, side, story, road = await _setup(database)
    shown = []

    async def capture(_message, screen, _images, **_kwargs):
        shown.append(screen)

    for module in ("world_handlers", "story_handlers", "side_handlers"):
        monkeypatch.setattr(f"asterion.bot.{module}.present", capture)
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    dispatcher = Dispatcher()
    dispatcher.include_router(side_router(side, road, {}, story))
    dispatcher.include_router(story_router(story, road, {}, side=side))
    dispatcher.include_router(
        world_router(
            WorldService(sessions, "ocaso"), {}, road,
            story=story, side=side, finds=(SideFind(side),),
        )
    )
    updates = iter(range(1, 99))

    async def tap(label=None, data=None):
        if data is None:
            data = next(
                item.callback_data
                for row in shown[-1].keyboard.inline_keyboard
                for item in row
                if item.text == label
            )
        await dispatcher.feed_raw_update(
            bot, callback_update(data, update_id=next(updates), actor=ACTOR)
        )

    await tap(data="refuge:sila")
    await tap("📦 Carga Perdida")
    await tap("✍️ Aceitar Missão")
    await tap("📦 Carga Perdida")  # agora é o lembrete
    assert "❌ Abandonar" in [
        item.text for row in shown[-1].keyboard.inline_keyboard for item in row
    ]
    # Com as duas cenas possíveis, sai a principal e o contador da Secundária não muda.
    await story.accept(ACTOR, 0)
    await tap(data="tdo:explore:solo")
    assert "A Alça" not in shown[-1].text
    assert (await _row(sessions, character_id, "S1.1")).misses == 0
    async with sessions.begin() as session:
        await session.delete(await session.get(StoryProgress, character_id))
    await tap(data="tdo:explore:solo")
    assert "A Alça" in shown[-1].text
    await tap("👣 Seguir o Rastro")
    await tap("👣 Continuar")
    await tap(data="refuge:sila")
    await tap("📦 Carga Perdida")
    await tap("✅ Concluir Missão")
    assert "Recompensas" in shown[-1].text
    await tap(data="story:diary:side")
    assert "Carga Perdida" in shown[-1].text


def test_screens_and_diary_render_every_mission():
    for mission, data in catalog.catalog().items():
        for screen in data["screens"]:
            view = side_app.SideView(mission, "answer", 1, screen)
            assert len(render_side(view).text) < 1100, (mission, screen)
    regions = tuple(
        (
            region,
            tuple(
                side_app.SideEntry(mission, "active")
                for mission in catalog.missions_of(region)
            ),
        )
        for region in ("tdo", "confins")
    )
    screen = render_diary_side(side_app.SideDiary(regions, "tdo"))
    assert "Missão Atual" not in screen.text and "<b>Carga Perdida</b>" in screen.text
    empty = render_diary_side(side_app.SideDiary((), None))
    assert "Nenhuma missão secundária" in empty.text
    assert add_mission_buttons(empty, NpcRole.LEADER, ()) is empty


@pytest.mark.asyncio
async def test_main_menu_loads_the_missions(database):
    _, sessions, side, story, road = await _setup(database)
    await side.accept(ACTOR, "S1.1", 0)
    hud = RefugeHudLoader(
        DailyGiftService(sessions, "ocaso"),
        ChronicleService(sessions, "ocaso"),
        story=story,
        side=side,
        contracts=ContractService(sessions, "ocaso", road),
    )
    assert (await hud(ACTOR)).missions == (
        "<b>🌟 Missão Principal</b>\n🌘 Mãos na Fuligem (Ato 1)\n\n"
        "<b>🪶 Missões Secundárias</b>\n🌘 Carga Perdida (Terras do Ocaso)"
    )
