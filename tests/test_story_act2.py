"""História em 6 atos, Ato 2 contra PostgreSQL: passagem de ato, missões, covil e item."""

import re
from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import func, select

from asterion.application import story as story_app
from asterion.application.dungeons import DungeonService
from asterion.application.road import REFUGE, VDE_VIGILIA, RoadService
from asterion.application.story import StoryService
from asterion.application.world import BRAZIER_ID, WorldService
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.road_ui import render_road
from asterion.bot.story_handlers import story_router
from asterion.bot.world_handlers import world_router
from asterion.domain.leveling import boss_milestone_xp
from asterion.domain.story import StoryError
from asterion.domain.story_lair import BERCO_LAIR_ID, CAMARA_LAIR_ID
from asterion.infrastructure.db.models import (
    Achievement,
    Brazier,
    Character,
    CodexEntry,
    EquipmentItem,
    MaterialStack,
    RewardComponent,
    RewardEvent,
    StoryProgress,
    WorldState,
)
from tests.test_creation_ui import callback_update
from tests.test_dungeon_multiplayer import _seed_party
from tests.test_masmorras_v1 import _win_current_encounter
from tests.test_party_dungeon_lobby import _make_party
from tests.test_story_act1 import ACTOR, _finish
from tests.test_story_lair import _win_together
from tests.test_tdo_crypt import _seed

# Uma rota sem luta nas cenas (só o chefe) e outra lutando em todas as que têm luta.
CALM = {
    "As Cordas": "🔎 Examinar as Pontas",
    "A Batedora": "👃 Perguntar do Cheiro",
    "O Cordoeiro": "🪢 Pedir um Nó",
    "Os Nomes": "🔎 Procurar Ilse",
    "O Selo": "🧗 Buscar Outra Entrada",
    "O Acampamento": "📓 Levar o Caderno",
    "A Velha": "🗣️ Falar de Ilse",
    "As Raízes": "🧭 Contornar o Berço",
}
FIGHTING = {
    "As Cordas": "🪢 Puxar a Corda",
    "A Batedora": "🧥 Deixar o Casaco",
    "O Cordoeiro": "⛓️ Levar até Dara",
    "Os Nomes": "🗣️ Ler os Nomes",
    "O Selo": "✋ Encostar a Placa",
    "O Acampamento": "🔥 Queimar a Palha",
    "A Velha": "🌿 Pousar a Arma",
    "As Raízes": "🪓 Abrir a Estrada",
}


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


async def _progress(sessions, character_id, act, node, marks=(), location=VDE_VIGILIA):
    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = location
        session.add(
            StoryProgress(
                character_id=character_id, act=act, node=node, marks=list(marks),
                updated_at=datetime.now(UTC),
            )
        )


async def _row(sessions, character_id):
    async with sessions() as session:
        return await session.get(StoryProgress, character_id)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("choices", "level", "door"),
    [(CALM, 12, ("porta_tessa", "folha", "no")), (FIGHTING, 20, ("porta_fechada",))],
    ids=["calmo", "lutando"],
)
async def test_whole_act_by_the_buttons(database, monkeypatch, choices, level, door):
    character_id, sessions = await _seed(database, actor=ACTOR, level=level)
    old = ("linha", "em_grupo", *door)  # marcas do Ato 1 já salvas
    await _progress(sessions, character_id, 1, "done:3", old)
    async with sessions.begin() as session:
        for brazier in (BRAZIER_ID, "vde.brazier.vigilia_do_vale"):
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
            title = re.search(r"<b>\S+ (.+?)</b>", shown[-1].text)
            if title and title[1] in choices and choices[title[1]] in labels():
                await tap(choices[title[1]])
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
                won = await _win_current_encounter(dungeons, sessions, ACTOR, view)
                shown.append(render_dungeons(won))

    # Passagem de ato: o Diário avisa, o botão aparece no hub, Dara ainda não tem missão.
    diary = await tap(data="story:diary:main")
    assert re.search(r"(\d+)/\1<", diary) and "Ansel falou em outra placa" in diary
    assert "🌫️ Cordas na Névoa" not in (await tap(data="refuge:alda") and labels())
    await tap(data="refuge:local")
    assert "Guardei um lugar" in await tap("🍞 Ansel")
    row = await _row(sessions, character_id)
    assert (row.act, row.node) == (2, "offer:1") and set(old) <= set(row.marks)
    # Clique repetido no botão antigo: só um aviso, sem tela nova nem mudança.
    repeated = callback_update("story:begin:2", update_id=next(updates), actor=ACTOR)
    before = len(shown)
    await dispatcher.feed_raw_update(bot, repeated)
    assert len(shown) == before
    assert (await _row(sessions, character_id)).state_version == row.state_version
    await tap(data="refuge:local")
    assert "🍞 Ansel" not in labels()

    for mission in ("🌫️ Cordas na Névoa", "💤 Quem Dorme Embaixo"):
        await tap(data="refuge:alda")
        assert "Dara" in shown[-1].text
        await tap(mission)
        await tap("✍️ Aceitar Missão")
        assert "Dara" in shown[-1].text and "Alda" not in shown[-1].text
        diary = await tap(data="story:diary:main")
        assert re.search(r"(\d+)/\1<", diary) and mission.partition(" ")[2] in diary
        await tap(data="tdo:explore")
        await scenes()
        assert "Aventura" in shown[-1].text
        await tap(data="refuge:alda")
        assert "Dara" in shown[-1].text
        await tap(mission)
        assert "Recompensas" in await tap("✅ Concluir Missão")

    await tap("↩️ Retornar")
    await tap("🌳 Berço da Matriarca")
    await tap("✍️ Aceitar Missão")
    await tap(data="tdo:explore")
    await tap(data="adv:hub")
    await tap("🌳 Berço da Matriarca")
    # A cena de antes da luta aparece, apesar de "linha" e "em_grupo" do Ato 1.
    assert "A Velha" in await tap("👣 Continuar")
    await scenes()
    assert "Aventura" in shown[-1].text
    await tap(data="refuge:alda")
    assert "Dara" in shown[-1].text
    await tap("🌳 Berço da Matriarca")
    text = await tap("✅ Concluir Missão")
    assert "🟣" not in text and "Equipa no Nv." not in text
    weapon, armor, jewel, menu = labels()
    assert jewel.startswith("🔮 ")
    detail = await tap(armor)
    assert "Equipa no Nv." not in detail and "20" in detail
    await tap("↩️ Retornar")
    version = (await _row(sessions, character_id)).state_version
    paid = await tap(weapon) and await tap("✅ Escolher Item")
    assert "360 XP" in paid and "80 Coroas" in paid
    with pytest.raises(StoryError):
        await story.take(ACTOR, version, 0)

    assert "Pão Dormido" in await tap(data="tdo:explore")
    assert (await _row(sessions, character_id)).node == "done:3"
    diary = await tap(data="story:diary:main")
    # Com o Ato 3 programado, a última página é o "antes" dele; o fim do Ato 2 é a anterior.
    assert re.search(r"(\d+)/\1<", diary) and "Ato 3" in diary and "Missão Atual" not in diary
    diary = await tap("◀️ Anterior")
    assert "Ato 2" in diary and "Missão Atual" not in diary and "Não cortem" in diary
    assert "Página" in await tap("◀️ Anterior")
    await tap(data="refuge:local")
    assert "🍞 Ansel" not in labels()

    assert fights == (0 if choices is CALM else 5)
    async with sessions() as session:
        items = (
            await session.scalars(
                select(EquipmentItem).where(
                    EquipmentItem.character_id == character_id,
                    EquipmentItem.source_key.like("story:2:%:item"),
                )
            )
        ).all()
        assert [(i.rarity, i.item_level, i.bound) for i in items] == [("Épico", 20, True)]
        assert await session.scalar(
            select(func.count(RewardEvent.id)).where(RewardEvent.source_id.like("story:2:%"))
        ) == 3
        # XP do chefe: 12, uma vez só, somando Bestiário e covil.
        milestones = (
            await session.scalars(
                select(RewardComponent.quantity)
                .join(RewardEvent, RewardEvent.id == RewardComponent.reward_event_id)
                .where(
                    RewardEvent.source_id.like("bestiary%matriarca_raizes"),
                    RewardComponent.kind.in_(("xp", "bestiary_first_victory_xp")),
                )
            )
        ).all()
        assert milestones == [boss_milestone_xp(20)] == [12]
        core = await session.scalar(
            select(MaterialStack.quantity).where(
                MaterialStack.character_id == character_id,
                MaterialStack.material_id == "material.vde.nucleo_matriarca_das_raizes",
            )
        )
        assert core == 1
        assert await session.scalar(
            select(CodexEntry.id).where(
                CodexEntry.character_id == character_id,
                CodexEntry.entry_id == "codex.location.berco_da_matriarca",
            )
        )
        assert await session.scalar(
            select(Achievement.id).where(
                Achievement.character_id == character_id,
                Achievement.achievement_id == "feat.vde.o_berco_silencia",
            )
        )


@pytest.mark.asyncio
async def test_meet_of_act_one_comes_first_and_disabled_story_shows_nothing(database):
    character_id, sessions = await _seed(database, actor=ACTOR)
    await _progress(sessions, character_id, 1, "meet:3", location=REFUGE)
    story = StoryService(sessions, "ocaso")
    assert await story.visitor_button(ACTOR, "vde") is None
    meet = await story.desbravar(ACTOR)
    assert (meet.act, meet.screen) == (1, "3.9")
    assert await story.visitor_button(ACTOR, "tdo") is None
    assert await story.visitor_button(ACTOR, "vde") == ("🍞 Ansel", 2)
    with pytest.raises(StoryError, match="far_away"):
        await story.begin_act(ACTOR, 2)
    assert [page.act for page in await story.diary(ACTOR)] == [1, 2]
    story_app.set_enabled(False)
    assert await story.visitor_button(ACTOR, "vde") is None
    assert await story.mission_button(ACTOR, "vde") is None
    assert await story.lair_button(ACTOR) is None


@pytest.mark.asyncio
async def test_each_npc_only_shows_the_mission_of_the_current_act(database):
    character_id, sessions = await _seed(database, actor=ACTOR)
    await _progress(sessions, character_id, 2, "offer:1", ["porta_aberta"])
    story = StoryService(sessions, "ocaso")
    assert await story.mission_button(ACTOR, "tdo") is None
    assert await story.mission_button(ACTOR, "vde") == "🌫️ Cordas na Névoa"
    assert (await story.talk(ACTOR)).screen == "1.1B"


@pytest.mark.asyncio
@pytest.mark.parametrize("helper_node", [None, "lair:3.2"], ids=["sem-historia", "outro-ato"])
async def test_helper_does_not_advance_but_gets_the_first_clear(database, helper_node):
    actors = (ACTOR, ACTOR + 1)
    sessions, ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    await _progress(sessions, ids[0], 2, "lair:3.2", ["a2_velha"])
    if helper_node:
        await _progress(sessions, ids[1], 1, helper_node, ["linha"], location=REFUGE)
    service = DungeonService(sessions, "ocaso")
    roster = await service.party_roster(actors[0], BERCO_LAIR_ID)
    lobby = await service.open_party_lobby(
        actors[0], BERCO_LAIR_ID, roster.roster_mask, roster.roster_revision
    )
    pending = await service.pending_invite(actors[1])
    latest = await service.respond_invite(actors[1], pending.invite_id, accept=True)
    for actor in actors:
        latest = await service.confirm_entry(actor, lobby.lobby_id, latest.lobby_version)
    fight = await service.resume(actors[0])
    assert fight.kind == "combat" and fight.dungeon_name == "Berço da Matriarca"
    won = await _win_together(service, sessions, actors, fight)
    assert won.kind == "completed"
    assert (await _row(sessions, ids[0])).node == "screen:3.4"
    helper = await _row(sessions, ids[1])
    assert (helper.node if helper else None) == helper_node
    async with sessions() as session:
        cores = (
            await session.scalars(
                select(RewardComponent).where(
                    RewardComponent.item_id == "material.vde.nucleo_matriarca_das_raizes"
                )
            )
        ).all()
        assert len(cores) == 2
    if helper_node:  # o covil do Ato 1 continua esperando o aliado
        again = await service.start_solo(actors[1], CAMARA_LAIR_ID)
        assert again.kind == "combat"
