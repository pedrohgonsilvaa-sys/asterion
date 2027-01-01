"""História em 6 atos, Ato 6 contra PostgreSQL: duas escolhas, covil, epílogo e fim."""

import re
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import func, select

from asterion.application import story as story_app
from asterion.application.dungeons import DungeonService
from asterion.application.road import RoadService
from asterion.application.story import StoryService
from asterion.application.world import BRAZIER_ID, WorldService
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.road_ui import render_road
from asterion.bot.story_handlers import story_router
from asterion.bot.story_ui import FINISHED
from asterion.bot.world_handlers import world_router
from asterion.domain import story as domain
from asterion.domain.leveling import boss_milestone_xp
from asterion.domain.road import CONFINS_ULTIMO_REFUGIO
from asterion.domain.story import StoryError
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    CodexEntry,
    EquipmentItem,
    MaterialStack,
    RewardComponent,
    RewardEvent,
)
from tests.test_creation_ui import callback_update
from tests.test_story_act1 import ACTOR, _finish
from tests.test_story_act2 import _progress, _row
from tests.test_story_lair import _win_together
from tests.test_tdo_crypt import _seed

CORE = "material.special.confins.core.regente_fraturado"
RECIPE = "recipe.confins.regente.eco_encerramento"
ACT = domain.ACTS[6]
# Uma rota sem marca nenhuma e sem luta nas cenas; outra cheia de marcas e de lutas.
CALM = {"1.2": 0, "1.3": 0, "1.4": 0, "2.0": 0, "2.3": 0, "2.4": 0, "3.3": 0, "3.0": 1,
        "3.5": 0}
FIGHTING = {"1.2": 1, "1.3": 2, "1.4": 1, "2.0": 1, "2.3": 2, "2.4": 1, "3.3": 2, "3.0": 2,
            "3.5": 1}
MARKS = ("mao_fechada", "tessa", "lenco", "orsk_livre", "brisa_ajuda", "despedida",
         "hald_vivo", "porta_aberta", "nomes_copiados", "verdade_lacrada", "hemaris_casas",
         "pao", "casa", "suspeita", "pagina")


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("choices", "level", "old"),
    [(CALM, 47, ()), (FIGHTING, 60, MARKS)],
    ids=["sem_marcas_calmo", "com_marcas_lutando"],
)
async def test_whole_act_by_the_buttons(database, monkeypatch, choices, level, old):
    character_id, sessions = await _seed(database, actor=ACTOR, level=level)
    await _progress(sessions, character_id, 5, "done:3", old, location=CONFINS_ULTIMO_REFUGIO)
    async with sessions.begin() as session:
        for brazier in (BRAZIER_ID, "bonfire.confins.limiar_firme"):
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

    def alerts():
        return [
            call.args[1].text
            for call in bot.session.make_request.await_args_list
            if call.args[1].__class__.__name__ == "AnswerCallbackQuery" and call.args[1].show_alert
        ]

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

    intro = domain.screens(6)["0.1B" if old else "0.1"]["title"]
    await tap(data="refuge:local")
    await tap(intro)
    row = await _row(sessions, character_id)
    assert (row.act, row.node) == (6, "offer:1") and set(old) <= set(row.marks)
    await tap(data="refuge:local")
    assert intro not in labels()

    for mission in ("🧱 A Casa que Não Chegou", "🌌 A Noite da Convergência"):
        await tap(data="refuge:alda")
        assert "Sera" in shown[-1].text
        await tap(mission)
        await tap("✍️ Aceitar Missão")
        diary = await tap(data="story:diary:main")
        assert re.search(r"(\d+)/\1<", diary) and mission.partition(" ")[2] in diary
        await tap(data="tdo:explore")
        await scenes()
        assert "Aventura" in shown[-1].text
        await tap(data="refuge:alda")
        await tap(mission)
        assert "Recompensas" in await tap("✅ Concluir Missão")

    await tap("↩️ Retornar")
    await tap("⌛ Câmara da Regência")
    await tap("✍️ Aceitar Missão")
    await tap(data="tdo:explore")
    await tap(data="adv:hub")
    await tap("⌛ Câmara da Regência")
    await tap("👣 Continuar")
    await scenes()
    assert "Aventura" in shown[-1].text
    await tap(data="refuge:alda")
    await tap("⌛ Câmara da Regência")
    text = await tap("✅ Concluir Missão")
    assert "🟣" not in text and "Equipa no Nv." not in text
    weapon, _armor, jewel, _menu = labels()
    assert jewel.startswith("🔮 ")
    version = (await _row(sessions, character_id)).state_version
    await tap(weapon)
    paid = await tap("✅ Escolher Item")
    assert "900 XP" in paid and "200 Coroas" in paid
    assert labels()[0] == "👣 Continuar"
    with pytest.raises(StoryError):
        await story.take(ACTOR, version, 0)

    await tap("👣 Continuar")
    await scenes()
    assert "Aventura" in shown[-1].text
    assert (await _row(sessions, character_id)).node == "done:3"
    epilogue = [s for s in seen if s.startswith("4.")]
    assert sorted(s[:3] for s in epilogue) == [f"4.{n}" for n in range(1, 9)], epilogue
    if old:
        assert {"4.1B", "4.2B", "4.3B", "4.4C", "4.5B", "4.6C", "4.7B"} <= seen, seen
        assert {"2.2B", "2.2C", "2.2D", "2.2F", "2.2H", "2.2L", "2.2N", "1.2E"} <= seen, seen
    else:
        assert {"4.1", "4.2", "4.3", "4.4", "4.5", "4.6", "4.7", "4.8", "3.5F"} <= seen, seen
        assert not {s for s in seen if s.startswith("2.2") and s != "2.2"}, seen
    assert fights == (5 if choices is FIGHTING else 0)

    # Depois do fim: nada de história no Desbravar, na Sera, no refúgio nem na Aventura.
    assert await story.desbravar(ACTOR) is None
    assert await story.mission_button(ACTOR, "confins") is None
    assert not await story.mission_offered(ACTOR, "confins")
    assert await story.visitor_button(ACTOR, "confins") is None
    assert await story.lair_button(ACTOR) is None
    await tap(data="refuge:alda")
    assert not [t for t in labels() if "Epílogo" in t or "Regência" in t or "Casa que" in t]
    await tap(data="adv:hub")
    assert "⌛ Câmara da Regência" not in labels()
    diary = await tap(data="story:diary:main")
    assert re.search(r"(\d+)/\1<", diary) and "Missão Atual" not in diary
    cover = await tap(data="story:diary")
    assert domain.diary(6)["intro_done"]["act"] in cover
    drawn = len(shown)
    for index, stale in enumerate(("story:talk", "story:go:1", "story:pick:1:0"), 900):
        update = callback_update(stale, update_id=index, actor=ACTOR)
        await dispatcher.feed_raw_update(bot, update)
        assert alerts()[-1] == FINISHED, stale
    assert len(shown) == drawn

    async with sessions() as session:
        items = (
            await session.scalars(
                select(EquipmentItem).where(
                    EquipmentItem.character_id == character_id,
                    EquipmentItem.source_key.like("story:6:%:item"),
                )
            )
        ).all()
        assert [(i.rarity, i.item_level, i.bound) for i in items] == [("Épico", 60, True)]
        assert await session.scalar(
            select(func.count(RewardEvent.id)).where(RewardEvent.source_id.like("story:6:%"))
        ) == 3
        milestones = (
            await session.scalars(
                select(RewardComponent.quantity)
                .join(RewardEvent, RewardEvent.id == RewardComponent.reward_event_id)
                .where(
                    RewardEvent.source_id.like("bestiary%regente_fraturado"),
                    RewardComponent.kind.in_(("xp", "bestiary_first_victory_xp")),
                )
            )
        ).all()
        assert milestones == [boss_milestone_xp(60)] == [30]
        assert await session.scalar(
            select(MaterialStack.quantity).where(
                MaterialStack.character_id == character_id, MaterialStack.material_id == CORE
            )
        ) == 1
        assert await session.scalar(
            select(func.count(RewardComponent.id)).where(RewardComponent.item_id == RECIPE)
        ) == 1
        assert await session.scalar(
            select(CodexEntry.id).where(
                CodexEntry.character_id == character_id,
                CodexEntry.entry_id == "codex.location.camara_da_regencia",
            )
        )
