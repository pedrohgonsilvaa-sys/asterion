"""História em 6 atos, Ato 1: missões 1 e 2 jogadas contra PostgreSQL e pelos botões."""

from decimal import Decimal
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application import story as story_app
from asterion.application.road import REFUGE, VDE_VIGILIA, RoadService
from asterion.application.story import StoryService
from asterion.application.world import BRAZIER_ID, WorldService
from asterion.bot.story_handlers import story_router
from asterion.bot.world_handlers import world_router
from asterion.domain.story import StoryError
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    CombatRecord,
    ExplorationAttempt,
    RewardEvent,
    StoryProgress,
    WorldState,
)
from tests.test_creation_ui import callback_update
from tests.test_tdo_crypt import _seed

ACTOR = 774900


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


async def _start(database, *, level=20, rolls=None):
    character_id, sessions = await _seed(database, actor=ACTOR, level=level)
    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = REFUGE
        session.add(Brazier(character_id=character_id, brazier_id=BRAZIER_ID))
    story = StoryService(sessions, "ocaso", roll=rolls or (lambda: 0))
    return character_id, sessions, story, RoadService(sessions, "ocaso")


async def _finish(sessions, road, *, win=True):
    """Encerra a luta aberta com um golpe: vitória (inimigos com 1 de HP) ou derrota."""
    for _ in range(30):
        view = await road.resume(ACTOR)
        if view.kind != "combat":
            return view
        async with sessions.begin() as session:
            record = await session.get(CombatRecord, view.combat_id)
            state = decode(record.snapshot, record.id, view.combat.ruleset, view.combat.version)
            for key, fighter in state.fighters.items():
                if (key == "player") != win:
                    fighter.hp = Decimal(1)
                elif not win:
                    # Um golpe forte não pode matar o inimigo antes da derrota.
                    fighter.max_hp = fighter.hp = Decimal(100_000)
                else:
                    fighter.hp = fighter.stats.hp  # vitória certa: esquivas seguidas não derrotam
            record.snapshot = encode(state)
        view = await road.action(ACTOR, view.activity_id, view.combat.version, "attack")
        if view is not None and view.kind != "combat":
            return view
    raise AssertionError("a luta não terminou")


async def _pick(story, label):
    view = await story.current(ACTOR)
    index = next(index for index, text in view.options if text == label)
    return await story.choose(ACTOR, view.version, index)


@pytest.mark.asyncio
async def test_full_missions_1_and_2_pay_once(database):
    character_id, sessions, story, road = await _start(database)
    assert await story.mission_button(ACTOR) == "🖐️ Mãos na Fuligem"
    talk = await story.talk(ACTOR)
    assert talk.screen == "1.1"
    await story.accept(ACTOR, talk.version)
    assert await story.mission_button(ACTOR) is None

    assert (await story.desbravar(ACTOR)).screen == "1.2"
    # A cena parada reabre sem novo sorteio.
    assert (await story.desbravar(ACTOR)).screen == "1.2"
    view = await _pick(story, "🔎 Contar as Marcas")
    view = await story.proceed(ACTOR, view.version)
    assert view.screen == "1.3"
    view = await _pick(story, "💧 Dar Água")
    view = await story.proceed(ACTOR, view.version)
    assert view.screen == "1.3D"
    await story.proceed(ACTOR, view.version)
    view = await _pick(story, "🏮 Acender o Lampião")
    assert await story.proceed(ACTOR, view.version) is None

    report = await story.talk(ACTOR)
    assert report.screen == "1.5"
    paid = await story.deliver(ACTOR, report.version)
    assert (paid.screen, paid.rewards) == ("1.6", (60, 12))
    with pytest.raises(StoryError):
        await story.deliver(ACTOR, report.version)

    talk = await story.talk(ACTOR)
    assert talk.screen == "2.1"
    await story.accept(ACTOR, talk.version)
    await story.desbravar(ACTOR)
    view = await _pick(story, "🦶 Entrar no Sulco")
    assert view.screen == "2.2A" and not view.fight  # aprendeu o passo com Vael
    await story.proceed(ACTOR, view.version)
    view = await _pick(story, "🪢 Desfazer o Nó")
    await story.proceed(ACTOR, view.version)
    view = await _pick(story, "🕯️ Cobrir o Rosto")
    view = await story.proceed(ACTOR, view.version)
    assert view.screen == "2.4D"
    await story.proceed(ACTOR, view.version)
    report = await story.talk(ACTOR)
    assert report.screen == "2.5C"
    paid = await story.deliver(ACTOR, report.version)
    assert (paid.screen, paid.rewards) == ("2.6", (105, 26))

    async with sessions() as session:
        character = await session.get(Character, character_id)
        assert character.crowns == 38
        assert (character.level, character.xp) == (20, 165)
        sources = set((await session.scalars(select(RewardEvent.source_id))).all())
        assert {"story:1:1", "story:1:2"} <= sources
        row = await session.get(StoryProgress, character_id)
        assert row.node == "offer:3"


@pytest.mark.asyncio
@pytest.mark.parametrize("win", [True, False])
async def test_scene_fight_advances_only_with_the_victory(database, win):
    _id, sessions, story, road = await _start(database)
    await story.accept(ACTOR, 0)
    await story.desbravar(ACTOR)
    view = await _pick(story, "🖐️ Tocar a Marca")
    assert view.screen == "1.2A" and view.fight
    assert (await story.proceed(ACTOR, view.version)).screen == "1.2A"

    fight = await road.explore(ACTOR, story_screen="1.2A")
    assert fight.kind == "combat"
    # Segundo toque não abre outra luta.
    assert (await road.explore(ACTOR, story_screen="1.2A")).activity_id == fight.activity_id
    done = await _finish(sessions, road, win=win)

    assert done.kind == "exploration" and done.story_fight is True
    current = await story.current(ACTOR)
    assert current.screen == ("1.3" if win else "1.2A")
    async with sessions() as session:
        assert len((await session.scalars(select(ExplorationAttempt))).all()) == 1
    if win:
        await road.acknowledge_result(ACTOR, done.attempt_id)
        assert await road.explore(ACTOR, story_screen="1.2A") is None  # clique antigo


@pytest.mark.asyncio
async def test_story_waits_in_its_region_and_stale_clicks_change_nothing(database):
    character_id, sessions, story, _road = await _start(database, rolls=lambda: 99)
    await story.accept(ACTOR, 0)
    with pytest.raises(StoryError):
        await story.accept(ACTOR, 0)
    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = VDE_VIGILIA
    for _ in range(9):
        assert await story.desbravar(ACTOR) is None
    async with sessions.begin() as session:
        assert (await session.get(StoryProgress, character_id)).misses == 0
        (await session.get(WorldState, character_id)).location = REFUGE
    found = [await story.desbravar(ACTOR) for _ in range(8)]
    assert [view is not None for view in found] == [False] * 7 + [True]


@pytest.mark.asyncio
async def test_disabled_story_never_appears(database):
    _id, _sessions, story, _road = await _start(database)
    story_app.set_enabled(False)
    assert await story.mission_button(ACTOR) is None
    assert await story.desbravar(ACTOR) is None


@pytest.mark.asyncio
async def test_buttons_from_alda_to_the_first_scene(database, monkeypatch):
    _id, sessions, story, road = await _start(database)
    shown = []

    async def capture(_message, screen, _images, **_kwargs):
        shown.append(screen)

    monkeypatch.setattr("asterion.bot.world_handlers.present", capture)
    monkeypatch.setattr("asterion.bot.story_handlers.present", capture)
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    dispatcher = Dispatcher()
    dispatcher.include_router(story_router(story, road, {}))
    dispatcher.include_router(world_router(WorldService(sessions, "ocaso"), {}, road, story=story))
    updates = iter(range(1, 99))

    async def tap(label=None, data=None):
        if data is None:
            data = next(
                b.callback_data
                for row in shown[-1].keyboard.inline_keyboard
                for b in row
                if b.text == label
            )
        count = len(shown)
        await dispatcher.feed_raw_update(
            bot, callback_update(data, update_id=next(updates), actor=ACTOR)
        )
        assert len(shown) == count + 1, data
        return shown[-1].text

    assert "Alda, a Guardiã" in await tap(data="refuge:alda")
    assert "Mãos na Fuligem" in await tap("🖐️ Mãos na Fuligem")
    await tap("✍️ Aceitar Missão")
    assert "As Pedras" in await tap(data="tdo:explore")
    assert "A Marca" in await tap("🖐️ Tocar a Marca")
    await tap("👣 Continuar")
    assert (await road.resume(ACTOR)).kind == "combat"
    await _finish(sessions, road)
    from asterion.bot.road_ui import render_road

    shown.append(render_road(await road.resume(ACTOR)))
    assert "O Sobrevivente" in await tap("👣 Continuar")
