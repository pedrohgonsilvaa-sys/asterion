"""História em 6 atos: o covil da Câmara do Poente, solo, em grupo e pelos botões."""

from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application import story as story_app
from asterion.application.dungeons import DungeonService
from asterion.application.road import REFUGE, RoadService
from asterion.application.story import StoryService
from asterion.application.world import BRAZIER_ID, WorldService
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.story_handlers import story_router
from asterion.bot.story_ui import render_story
from asterion.bot.world_handlers import world_router
from asterion.domain.combat import action_target_ids
from asterion.domain.road import VIGIA_PARTIDO, road_enemy_stats
from asterion.domain.story_lair import CAMARA_LAIR_ID, lair_encounter_specs
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    CombatRecord,
    MaterialStack,
    RewardComponent,
    StoryProgress,
    WorldState,
)
from tests.test_creation_ui import callback_update
from tests.test_dungeon_multiplayer import _seed_party
from tests.test_masmorras_v1 import _win_current_encounter, _wipe_solo
from tests.test_party_dungeon_lobby import _make_party
from tests.test_tdo_crypt import _seed

ACTOR = 775100


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


async def _at(sessions, character_id, node, marks=()):
    async with sessions.begin() as session:
        world = await session.get(WorldState, character_id)
        world.location = REFUGE
        session.add(
            StoryProgress(
                character_id=character_id, act=1, node=node, marks=list(marks),
                updated_at=datetime.now(UTC),
            )
        )


async def _win_together(service, sessions, actors, view):
    """Chefe com 1 de HP; cada jogador ataca na sua vez até acabar."""
    async with sessions.begin() as session:
        record = await session.get(CombatRecord, view.encounter_id)
        state = decode(record.snapshot, record.id, view.combat.ruleset, view.combat.version)
        state.fighters["enemy"].hp = Decimal(1)
        record.snapshot = encode(state)
    for turn in range(24):
        actor = actors[turn % len(actors)]
        current = await service.resume(actor)
        if current.kind != "combat" or current.combat_actor_key is None:
            continue
        targets = action_target_ids(current.combat, "attack", actor_key=current.combat_actor_key)
        if not targets:
            continue
        result = await service.action(
            actor, current.run_id, current.activity_id, current.combat.version, "attack", targets[0]
        )
        if result.kind != "combat":
            return result
    raise AssertionError("a luta não terminou")


async def _node(sessions, character_id):
    async with sessions() as session:
        row = await session.get(StoryProgress, character_id)
        return row.node if row is not None else None


@pytest.mark.asyncio
async def test_lair_is_found_half_of_the_time_and_keeps_its_button(database):
    character_id, sessions = await _seed(database, actor=ACTOR)
    await _at(sessions, character_id, "find:3.2")
    rolls = iter((50, 99, 49))
    story = StoryService(sessions, "ocaso", roll=lambda: next(rolls))

    assert await story.desbravar(ACTOR) is None
    assert await story.desbravar(ACTOR) is None
    assert await story.lair_button(ACTOR) is None
    assert (await story.desbravar(ACTOR)).screen == "3.2"
    assert await story.lair_button(ACTOR) == "🚪 Câmara do Poente"
    # Achado o covil, o Desbravar volta ao normal: dá para treinar antes do chefe.
    assert await story.desbravar(ACTOR) is None


@pytest.mark.asyncio
async def test_solo_defeat_keeps_the_lair_and_victory_pays_the_core_once(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=10)
    await _at(sessions, character_id, "lair:3.2", ["linha"])
    service = DungeonService(sessions, "ocaso")

    fight = await service.start_solo(ACTOR, CAMARA_LAIR_ID)
    assert fight.kind == "combat" and fight.dungeon_name == "Câmara do Poente"
    lost = await _wipe_solo(service, sessions, ACTOR, fight)
    assert lost.kind == "failed" and "Masmorra" not in render_dungeons(lost).text
    assert await _node(sessions, character_id) == "lair:3.2"

    async with sessions.begin() as session:
        character = await session.get(Character, character_id)
        character.hp = character.max_hp
        before = (character.crowns, character.level)
    fight = await service.start_solo(ACTOR, CAMARA_LAIR_ID)
    won = await _win_current_encounter(service, sessions, ACTOR, fight)
    assert won.kind == "completed" and won.first_clear
    screen = render_dungeons(won)
    assert "Vitória" in screen.text and "Olho Partido" in screen.text
    assert "Eco do Vigia Partido" in screen.text and "Masmorra" not in screen.text
    assert await _node(sessions, character_id) == "screen:3.4"
    async with sessions() as session:
        character = await session.get(Character, character_id)
        assert (character.crowns, character.level) == before  # o chefe não paga Coroas
        stack = await session.scalar(
            select(MaterialStack).where(
                MaterialStack.character_id == character_id,
                MaterialStack.material_id == "material.tdo.nucleo_vigia_partido",
            )
        )
        assert stack.quantity == 1
    # O chefe caiu: não há nova luta para repetir.
    again = await service.start_solo(ACTOR, CAMARA_LAIR_ID)
    assert again.kind == "detail" and again.reason == "gate"


@pytest.mark.asyncio
async def test_friend_without_the_mission_can_help_and_both_leave(database):
    actors = (ACTOR, ACTOR + 1)
    sessions, ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    await _at(sessions, ids[0], "lair:3.2", ["linha"])
    service = DungeonService(sessions, "ocaso")

    # Quem não está neste ponto da história não abre o covil.
    helper = await service.party_roster(actors[1], CAMARA_LAIR_ID)
    assert helper.lobby_leader is False
    roster = await service.party_roster(actors[0], CAMARA_LAIR_ID)
    assert all(blocker is None for _n, _l, blocker, _c in roster.roster)
    lobby = await service.open_party_lobby(
        actors[0], CAMARA_LAIR_ID, roster.roster_mask, roster.roster_revision
    )
    pending = await service.pending_invite(actors[1])
    latest = await service.respond_invite(actors[1], pending.invite_id, accept=True)
    for actor in actors:
        latest = await service.confirm_entry(actor, lobby.lobby_id, latest.lobby_version)
    fight = await service.resume(actors[0])
    assert fight.kind == "combat" and fight.group_size == 2
    # Escala de Chefe de Campanha para 2 jogadores (GDD v1.8.0) vezes o reforço do covil.
    boss = fight.combat.fighters["enemy"]
    factors = lair_encounter_specs(CAMARA_LAIR_ID, 2)[0].stat_multipliers
    expected = road_enemy_stats(VIGIA_PARTIDO, 10, None, factors)
    assert boss.stats.hp == expected.hp > road_enemy_stats(VIGIA_PARTIDO, 10).hp

    won = await _win_together(service, sessions, actors, fight)
    assert won.kind == "completed"
    assert await _node(sessions, ids[0]) == "screen:3.4"
    assert await _node(sessions, ids[1]) is None  # o aliado não ganha progresso
    async with sessions() as session:
        cores = (
            await session.scalars(
                select(RewardComponent).where(
                    RewardComponent.item_id == "material.tdo.nucleo_vigia_partido"
                )
            )
        ).all()
        assert len(cores) == 2  # primeira vitória de cada um


@pytest.mark.asyncio
async def test_group_choice_goes_through_the_scene_to_the_group_call(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=10)
    await _at(sessions, character_id, "lair:3.2")
    story = StoryService(sessions, "ocaso")

    scene = await story.enter_lair(ACTOR, group=True)
    assert scene.screen == "3.3"
    answer = await story.choose(ACTOR, scene.version, 0)
    party = render_story(answer).keyboard.inline_keyboard
    assert [row[0].callback_data for row in party[:2]] == ["dungeon:solo:1", "dungeon:group:1"]
    # Daqui em diante a cena não volta, e os dois botões abrem a luta direto.
    lair = render_story(await story.lair(ACTOR)).keyboard.inline_keyboard
    assert [row[0].callback_data for row in lair[:2]] == ["dungeon:solo:1", "dungeon:group:1"]
    alone = await DungeonService(sessions, "ocaso").party_roster(ACTOR, CAMARA_LAIR_ID)
    screen = render_dungeons(alone)
    assert alone.reason == "no_party" and "Câmara do Poente" in screen.text
    assert "story:lair" in [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


@pytest.mark.asyncio
async def test_leader_without_the_lair_cannot_open_the_fight(database):
    actors = (ACTOR, ACTOR + 1)
    sessions, ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    await _at(sessions, ids[1], "lair:3.2", ["linha"])
    service = DungeonService(sessions, "ocaso")
    roster = await service.party_roster(actors[0], CAMARA_LAIR_ID)
    view = await service.open_party_lobby(
        actors[0], CAMARA_LAIR_ID, roster.roster_mask, roster.roster_revision
    )
    assert view.kind == "detail" and view.reason == "gate"


@pytest.mark.asyncio
async def test_buttons_from_the_adventure_menu_to_the_big_choice(database, monkeypatch):
    character_id, sessions = await _seed(database, actor=ACTOR, level=10)
    await _at(sessions, character_id, "lair:3.2")
    async with sessions.begin() as session:
        session.add(Brazier(character_id=character_id, brazier_id=BRAZIER_ID))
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
    updates = iter(range(1, 99))

    async def tap(label=None, data=None):
        data = data or next(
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

    await tap(data="adv:hub")
    assert "Um sulco dá a volta" in await tap("🚪 Câmara do Poente")
    assert "A Linha" in await tap("👣 Continuar")
    assert "O Nome" in await tap("🧣 Dizer um Nome")
    await tap("👤 Solo")
    fight = await dungeons.resume(ACTOR)
    assert fight.kind == "combat"
    shown.append(render_dungeons(await _win_current_encounter(dungeons, sessions, ACTOR, fight)))
    assert "Guardem a porta" in await tap("👣 Continuar")
    assert "A Decisão" in await tap("👣 Continuar")
    assert "O Túmulo" in await tap("🏮 Ouvir Tessa")
    assert "Aventura" in await tap("👣 Continuar")
    assert "Alda, a Guardiã" in await tap(data="refuge:alda")
    assert "Conte" in (await tap("🌇 Câmara do Poente")).replace("conte", "Conte")
    # Sem o chefe, o botão do covil some da Aventura.
    await tap(data="adv:hub")
    assert "🚪 Câmara do Poente" not in [
        b.text for row in shown[-1].keyboard.inline_keyboard for b in row
    ]
