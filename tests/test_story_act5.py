"""História em 6 atos, Ato 5 contra PostgreSQL: passagem de ato, missões, covil e item."""

import re
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import func, select

from asterion.application import story as story_app
from asterion.application.dungeons import DungeonService
from asterion.application.road import ALTOS_ABRIGO, RoadService
from asterion.application.story import StoryService
from asterion.application.world import BRAZIER_ID, WorldService
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.road_ui import render_road
from asterion.bot.story_handlers import story_router
from asterion.bot.world_handlers import world_router
from asterion.domain import story as domain
from asterion.domain.leveling import boss_milestone_xp
from asterion.domain.story import StoryError
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    CodexEntry,
    EquipmentItem,
    MaterialStack,
    RewardComponent,
    RewardEvent,
    Unlock,
)
from tests.test_creation_ui import callback_update
from tests.test_story_act1 import ACTOR, _finish
from tests.test_story_act2 import _progress, _row

# Só o chefe fica com 1 de HP: as Escoras escondidas continuam fora da luta.
from tests.test_story_lair import _win_together
from tests.test_tdo_crypt import _seed

CORE = "material.special.altos.core.colosso_cinereo"
RECIPE = "recipe.altos.colosso.continuidade"
ACT = domain.ACTS[5]
# Opção de cada cena: uma rota sem luta nas cenas (só o chefe) e outra com todas as lutas.
CALM = {"1.2": 0, "1.3": 0, "1.4": 1, "2.2": 0, "2.3": 0, "2.4": 0, "3.3": 1, "3.5": 2}
FIGHTING = {"1.2": 1, "1.3": 2, "1.4": 0, "2.2": 1, "2.3": 2, "2.4": 2, "3.3": 0, "3.5": 0}


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("choices", "level"), [(CALM, 47), (FIGHTING, 50)], ids=["calmo", "lutando"]
)
async def test_whole_act_by_the_buttons(database, monkeypatch, choices, level):
    character_id, sessions = await _seed(database, actor=ACTOR, level=level)
    old = ("linha", "a2_velha", "a3_medida", "a4_triagem", "folha", "verdade_praca",
           "hemaris_porto")
    await _progress(sessions, character_id, 4, "done:3", old, location=ALTOS_ABRIGO)
    async with sessions.begin() as session:
        for brazier in (BRAZIER_ID, "bonfire.altos.abrigo"):
            session.add(Brazier(character_id=character_id, brazier_id=brazier))
    story = StoryService(sessions, "ocaso", roll=lambda: 0)
    road, dungeons = RoadService(sessions, "ocaso"), DungeonService(sessions, "ocaso")
    shown = []

    async def capture(_message, screen, _images, **_kwargs):
        shown.append(screen)

    for module in ("world_handlers", "story_handlers", "dungeon_handlers"):
        monkeypatch.setattr(f"asterion.bot.{module}.present", capture)
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    dispatcher = Dispatcher()
    dispatcher.include_router(dungeon_router(dungeons, {}))
    dispatcher.include_router(story_router(story, road, {}, dungeons))
    dispatcher.include_router(
        world_router(WorldService(sessions, "ocaso"), {}, road, dungeons=dungeons, story=story)
    )
    updates = iter(range(1, 999))
    fights = 0
    seen: set[str] = set()

    def labels():
        return [b.text for row in shown[-1].keyboard.inline_keyboard for b in row]

    async def tap(label=None, data=None):
        data = data or next(
            b.callback_data
            for row in shown[-1].keyboard.inline_keyboard
            for b in row
            if b.text == label
        )
        before = len(shown)
        update = callback_update(data, update_id=next(updates), actor=ACTOR)
        await dispatcher.feed_raw_update(bot, update)
        assert len(shown) == before + 1, data
        text = shown[-1].text
        assert len(re.sub(r"<[^>]+>", "", text)) <= 1024, text
        return text

    async def scenes():
        nonlocal fights
        while True:
            node = (await _row(sessions, character_id)).node.removeprefix("screen:")
            seen.add(node)
            option = ACT.scenes[node][choices[node[:3]]] if node in ACT.scenes else None
            if option and option.label in labels():
                await tap(option.label)
            elif "👤 Solo" in labels():
                await tap("👤 Solo")
            elif "👣 Continuar" in labels():
                await tap("👣 Continuar")
            else:
                return
            view = await road.resume(ACTOR)
            if view is not None and view.kind == "combat":
                fights += 1
                await _finish(sessions, road)
                async with sessions.begin() as session:
                    character = await session.get(Character, character_id)
                    character.hp = character.max_hp
                shown.append(render_road(await road.resume(ACTOR)))
            elif (view := await dungeons.resume(ACTOR)) is not None and view.kind == "combat":
                won = await _win_together(dungeons, sessions, (ACTOR,), view)
                shown.append(render_dungeons(won))

    await tap(data="refuge:local")
    await tap("🍞 Ansel")
    row = await _row(sessions, character_id)
    assert (row.act, row.node) == (5, "offer:1") and set(old) <= set(row.marks)
    await tap(data="refuge:local")
    assert "🍞 Ansel" not in labels()

    for mission in ("🌉 O Turno de Hald", "🗃️ Os Desvelados"):
        await tap(data="refuge:alda")
        assert "Maro" in shown[-1].text
        await tap(mission)
        await tap("✍️ Aceitar Missão")
        assert "Maro" in shown[-1].text
        diary = await tap(data="story:diary:main")
        assert re.search(r"(\d+)/\1<", diary) and mission.partition(" ")[2] in diary
        await tap(data="tdo:explore")
        await scenes()
        assert "Aventura" in shown[-1].text
        await tap(data="refuge:alda")
        assert "Maro" in shown[-1].text
        await tap(mission)
        assert "Recompensas" in await tap("✅ Concluir Missão")

    await tap("↩️ Retornar")
    await tap("🏔️ Coração do Colosso")
    await tap("✍️ Aceitar Missão")
    await tap(data="tdo:explore")
    await tap(data="adv:hub")
    await tap("🏔️ Coração do Colosso")
    await tap("👣 Continuar")
    await scenes()
    assert "Aventura" in shown[-1].text
    await tap(data="refuge:alda")
    assert "Maro" in shown[-1].text
    await tap("🏔️ Coração do Colosso")
    text = await tap("✅ Concluir Missão")
    assert "🟣" not in text and "Equipa no Nv." not in text
    weapon, armor, jewel, _menu = labels()
    assert jewel.startswith("💍 ")
    version = (await _row(sessions, character_id)).state_version
    await tap(weapon)
    paid = await tap("✅ Escolher Item")
    assert "765 XP" in paid and "170 Coroas" in paid
    with pytest.raises(StoryError):
        await story.take(ACTOR, version, 0)

    meet = domain.screens(5)["3.9C" if choices is CALM else "3.9"]["title"].partition(" ")[2]
    assert meet in await tap(data="tdo:explore")
    assert (await _row(sessions, character_id)).node == "done:3"
    diary = await tap(data="story:diary:main")
    assert re.search(r"(\d+)/\1<", diary) and "Missão Atual" not in diary
    assert any(node.startswith("3.0") for node in seen), seen

    assert fights == (0 if choices is CALM else 3)
    async with sessions() as session:
        items = (
            await session.scalars(
                select(EquipmentItem).where(
                    EquipmentItem.character_id == character_id,
                    EquipmentItem.source_key.like("story:5:%:item"),
                )
            )
        ).all()
        assert [(i.rarity, i.item_level, i.bound) for i in items] == [("Épico", 50, True)]
        assert await session.scalar(
            select(func.count(RewardEvent.id)).where(RewardEvent.source_id.like("story:5:%"))
        ) == 3
        milestones = (
            await session.scalars(
                select(RewardComponent.quantity)
                .join(RewardEvent, RewardEvent.id == RewardComponent.reward_event_id)
                .where(
                    RewardEvent.source_id.like("bestiary%colosso_cinereo"),
                    RewardComponent.kind.in_(("xp", "bestiary_first_victory_xp")),
                )
            )
        ).all()
        assert milestones == [boss_milestone_xp(50)] == [26]
        assert await session.scalar(
            select(MaterialStack.quantity).where(
                MaterialStack.character_id == character_id, MaterialStack.material_id == CORE
            )
        ) == 1
        assert await session.scalar(
            select(Unlock.id).where(
                Unlock.character_id == character_id,
                Unlock.unlock_id == RECIPE,
            )
        ) or await session.scalar(
            select(RewardComponent.id).where(
                RewardComponent.item_id == RECIPE
            )
        )
        assert await session.scalar(
            select(CodexEntry.id).where(
                CodexEntry.character_id == character_id,
                CodexEntry.entry_id == "codex.location.coracao_do_colosso",
            )
        )
