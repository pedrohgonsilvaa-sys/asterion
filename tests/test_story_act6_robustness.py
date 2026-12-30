"""Ato 6 sob pressão: clique duplo, tela antiga e epílogo interrompido."""

import asyncio

import pytest
from sqlalchemy import func, select

from asterion.application import story as story_app
from asterion.application.dungeons import LAIR_FAMILIES
from asterion.application.knowledge_catalog import CODEX_BY_ID
from asterion.application.story import EPILOGUE_BUTTON, StoryService, StoryView
from asterion.domain.road import CONFINS_ULTIMO_REFUGIO
from asterion.domain.story import StoryError
from asterion.infrastructure.db.models import Character, EquipmentItem
from tests.test_story_act1 import ACTOR
from tests.test_story_act2 import _progress, _row
from tests.test_tdo_crypt import _seed


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


def test_every_lair_has_a_visible_codex_entry():
    text = repr(LAIR_FAMILIES)
    lairs = [entry for entry in CODEX_BY_ID if entry in text]
    assert "codex.location.camara_da_regencia" in lairs
    assert len(lairs) == len(LAIR_FAMILIES)


async def _at(database, node, marks=("a6_ordem",), level=4):
    character_id, sessions = await _seed(database, actor=ACTOR, level=level)
    await _progress(sessions, character_id, 6, node, marks, location=CONFINS_ULTIMO_REFUGIO)
    return character_id, sessions, StoryService(sessions, "ocaso", roll=lambda: 0)


@pytest.mark.asyncio
async def test_simultaneous_delivery_and_choice_give_one_item(database):
    character_id, sessions, story = await _at(database, "report:3")
    version = (await story.talk(ACTOR)).version
    delivered = await asyncio.gather(
        story.deliver(ACTOR, version), story.deliver(ACTOR, version), return_exceptions=True
    )
    views = [result for result in delivered if isinstance(result, StoryView)]
    assert len(views) == 1, delivered
    taken = await asyncio.gather(
        *(story.take(ACTOR, views[0].version, index) for index in (0, 1, 0)),
        return_exceptions=True,
    )
    assert sum(isinstance(result, StoryView) for result in taken) == 1, taken
    assert (await _row(sessions, character_id)).node == "screen:4.1"
    async with sessions() as session:
        items = await session.scalar(
            select(func.count(EquipmentItem.id)).where(EquipmentItem.source_key.like("story:6:%:item"))
        )
        character = await session.get(Character, character_id)
        assert items == 1 and character.crowns == 200


@pytest.mark.asyncio
async def test_double_click_in_each_big_choice_counts_once(database):
    character_id, sessions, story = await _at(database, "screen:3.0")
    for screen in ("3.0", "3.5"):
        view = await story.current(ACTOR)
        assert view.screen == screen
        results = await asyncio.gather(
            story.choose(ACTOR, view.version, 0),
            story.choose(ACTOR, view.version, 1),
            return_exceptions=True,
        )
        answers = [result for result in results if isinstance(result, StoryView)]
        assert len(answers) == 1, results
        if screen == "3.0":
            next_view = await story.proceed(ACTOR, answers[0].version)
            assert next_view.screen == "3.5"
    marks = set((await _row(sessions, character_id)).marks)
    assert len(marks & {"ansel_puxado", "ansel_solto"}) == 1
    assert len(marks & {"ordem_parar", "ordem_nossa"}) == 1


@pytest.mark.asyncio
async def test_leaving_the_epilogue_and_coming_back(database):
    character_id, sessions, story = await _at(database, "screen:4.1", ("porta_tessa",))
    # O nó gravado direto é a tela base; o jogo grava a versão certa ao avançar.
    first = await story.current(ACTOR)
    second = await story.proceed(ACTOR, first.version)
    assert second.screen == "4.2"
    with pytest.raises(StoryError):  # tela antiga não avança duas vezes
        await story.proceed(ACTOR, first.version)
    assert await story.mission_button(ACTOR, "confins") == EPILOGUE_BUTTON
    assert await story.mission_button(ACTOR, "altos") is None
    assert not await story.mission_offered(ACTOR, "confins")
    assert (await story.talk(ACTOR)).screen == "4.2"
    assert (await story.desbravar(ACTOR)).screen == "4.2"
    page = (await story.diary(ACTOR))[-1]
    assert page.mission == "Câmara da Regência" and "Falta ver" in page.objective

    results = await asyncio.gather(
        story.proceed(ACTOR, second.version),
        story.proceed(ACTOR, second.version),
        return_exceptions=True,
    )
    assert sum(isinstance(result, StoryView) for result in results) == 1, results
    view = await story.current(ACTOR)
    while view is not None:
        view = await story.proceed(ACTOR, view.version)
    assert (await _row(sessions, character_id)).node == "done:3"
    assert await story.finished(ACTOR)
    assert await story.mission_button(ACTOR, "confins") is None
    assert await story.desbravar(ACTOR) is None
    with pytest.raises(StoryError):
        await story.talk(ACTOR)
