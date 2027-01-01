"""Ato 4, covil da Matriz: grupo pela tela 3.3, derrota, saída, tempo esgotado e prêmio único."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from asterion.application import story as story_app
from asterion.application.dungeons import DungeonService
from asterion.application.road import VARZEAS_PORTO
from asterion.application.story import StoryService
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.story_lair_texts import LAIR_TEXTS
from asterion.bot.story_ui import render_story
from asterion.domain.combat import action_target_ids
from asterion.domain.story_lair import MATRIZ_LAIR_ID
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Character,
    CombatRecord,
    DungeonRun,
    MaterialStack,
    RewardComponent,
    RewardEvent,
    SocialGroup,
    SocialGroupMember,
)
from tests.test_dungeon_multiplayer import _seed_party
from tests.test_masmorras_v1 import _win_current_encounter, _wipe_solo
from tests.test_party_dungeon_lobby import _make_party
from tests.test_story_act1 import ACTOR
from tests.test_story_act2 import _progress, _row
from tests.test_story_lair import _win_together
from tests.test_tdo_crypt import _seed

CORE = "material.varzeas.nucleo_matriz_rubra"
ACTORS = (ACTOR, ACTOR + 1)


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


async def _heal(sessions, *ids):
    async with sessions.begin() as session:
        for character_id in ids:
            character = await session.get(Character, character_id)
            character.hp = character.max_hp


async def _group_fight(service, actors):
    roster = await service.party_roster(actors[0], MATRIZ_LAIR_ID)
    lobby = await service.open_party_lobby(
        actors[0], MATRIZ_LAIR_ID, roster.roster_mask, roster.roster_revision
    )
    pending = await service.pending_invite(actors[1])
    latest = await service.respond_invite(actors[1], pending.invite_id, accept=True)
    for actor in actors:
        latest = await service.confirm_entry(actor, lobby.lobby_id, latest.lobby_version)
    fight = await service.resume(actors[0])
    assert fight.kind == "combat" and fight.group_size == 2
    return fight


async def _group_seed(database):
    sessions, ids = await _seed_party(database, ACTORS)
    await _make_party(sessions, ACTORS)
    # O seed cria Nv. 4: o chefe Nv. 40 derrubaria alguém já na abertura.
    async with sessions.begin() as session:
        for character_id in ids:
            character = await session.get(Character, character_id)
            character.level = 40
            character.max_hp = character.hp = Decimal(20000)
    await _progress(sessions, ids[0], 4, "lair:3.2", ["a4_triagem"], location=VARZEAS_PORTO)
    return sessions, ids


async def _wipe_group(service, sessions, view):
    async with sessions.begin() as session:
        record = await session.get(CombatRecord, view.encounter_id)
        state = decode(record.snapshot, record.id, view.combat.ruleset, view.combat.version)
        for key, fighter in state.fighters.items():
            if key.startswith("member_"):
                fighter.hp = Decimal(1)
            elif key == "enemy":
                fighter.stats = replace(
                    fighter.stats, hp=Decimal(100000), attack=Decimal(100000),
                    agility=Decimal(10000),
                )
                fighter.hp = fighter.stats.hp
        record.snapshot = encode(state)
    for turn in range(40):
        actor = ACTORS[turn % 2]
        current = await service.resume(actor)
        if current is None:
            continue
        if current.kind != "combat":
            return current
        if current.combat_actor_key is None:
            continue
        targets = action_target_ids(current.combat, "attack", actor_key=current.combat_actor_key)
        if not targets:
            continue
        result = await service.action(
            actor, current.run_id, current.activity_id, current.combat.version, "attack", targets[0]
        )
        if result.kind != "combat":
            return result
    raise AssertionError("a derrota não ocorreu")


async def _age_run(sessions, run_id):
    async with sessions.begin() as session:
        run = await session.get(DungeonRun, run_id)
        run.last_activity_at = datetime.now(UTC) - timedelta(hours=5)


async def _cores(sessions, character_id):
    async with sessions() as session:
        return await session.scalar(
            select(MaterialStack.quantity).where(
                MaterialStack.character_id == character_id, MaterialStack.material_id == CORE
            )
        )


def _has_text(screen, key, mode):
    text = LAIR_TEXTS[MATRIZ_LAIR_ID][key][mode]
    return text and text in screen.text


@pytest.mark.asyncio
async def test_group_choice_in_scene_3_3_marks_and_opens_group(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=40)
    await _progress(sessions, character_id, 4, "lair:3.2", location=VARZEAS_PORTO)
    story = StoryService(sessions, "ocaso")
    scene = await story.enter_lair(ACTOR, group=True)
    assert scene.screen == "3.3"
    answer = await story.choose(ACTOR, scene.version, 0)
    party = render_story(answer).keyboard.inline_keyboard
    assert [row[0].callback_data for row in party[:2]] == ["dungeon:solo:4", "dungeon:group:4"]
    marks = (await _row(sessions, character_id)).marks
    assert {"a4_em_grupo", "a4_triagem"} <= set(marks), marks
    lair = render_story(await story.lair(ACTOR)).keyboard.inline_keyboard
    assert [row[0].callback_data for row in lair[:2]] == ["dungeon:solo:4", "dungeon:group:4"]


@pytest.mark.asyncio
@pytest.mark.parametrize("way", ["derrota", "saida", "tempo"])
async def test_solo_loses_then_tries_again(database, way):
    character_id, sessions = await _seed(database, actor=ACTOR, level=40)
    await _progress(sessions, character_id, 4, "lair:3.2", ["a4_triagem"], location=VARZEAS_PORTO)
    service = DungeonService(sessions, "ocaso")
    fight = await service.start_solo(ACTOR, MATRIZ_LAIR_ID)
    assert fight.kind == "combat"

    if way == "derrota":
        out = await _wipe_solo(service, sessions, ACTOR, fight)
        assert out.kind == "failed" and _has_text(render_dungeons(out), "defeat_final", "solo")
    elif way == "saida":
        confirm = render_dungeons(replace(fight, kind="confirm_abandon"))
        assert _has_text(confirm, "abandon", "solo"), confirm.text
        out = await service.abandon(ACTOR, fight.run_id, fight.state_version)
        assert out.kind == "failed"
        # Toque repetido no mesmo botão não faz nada.
        again = await service.abandon(ACTOR, fight.run_id, fight.state_version)
        assert again.kind == "stale"
    else:
        await _age_run(sessions, fight.run_id)
        out = await service.resume(ACTOR)
        assert out.kind == "expired" and _has_text(render_dungeons(out), "expired", "solo")

    assert (await _row(sessions, character_id)).node == "lair:3.2"
    assert await _cores(sessions, character_id) is None
    await _heal(sessions, character_id)
    fight = await service.start_solo(ACTOR, MATRIZ_LAIR_ID)
    assert fight.kind == "combat"
    won = await _win_current_encounter(service, sessions, ACTOR, fight)
    assert won.kind == "completed" and won.first_clear
    assert (await _row(sessions, character_id)).node == "screen:3.4"
    assert await _cores(sessions, character_id) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("way", ["derrota", "saida", "tempo"])
async def test_group_loses_then_tries_again(database, way):
    sessions, ids = await _group_seed(database)
    service = DungeonService(sessions, "ocaso")
    fight = await _group_fight(service, ACTORS)

    if way == "derrota":
        out = await _wipe_group(service, sessions, fight)
        assert out.kind == "failed" and _has_text(render_dungeons(out), "defeat_final", "group")
    elif way == "saida":
        left = await service.abandon(ACTORS[1], fight.run_id, fight.state_version)
        assert left.kind == "left"
        other = await service.resume(ACTORS[0])
        assert other.kind == "combat"
        out = await service.abandon(ACTORS[0], other.run_id, other.state_version)
        assert out.kind == "failed"
    else:
        await _age_run(sessions, fight.run_id)
        out = await service.resume(ACTORS[0])
        assert out.kind == "expired" and _has_text(render_dungeons(out), "expired", "group")

    assert (await _row(sessions, ids[0])).node == "lair:3.2"
    assert await _cores(sessions, ids[0]) is None
    await _heal(sessions, *ids)
    for actor in ACTORS:
        assert await service.resume(actor) is None
    fight = await _group_fight(service, ACTORS)
    won = await _win_together(service, sessions, ACTORS, fight)
    assert won.kind == "completed"
    assert (await _row(sessions, ids[0])).node == "screen:3.4"
    assert [await _cores(sessions, i) for i in ids] == [1, 1]


@pytest.mark.asyncio
async def test_helping_a_friend_after_winning_does_not_pay_again(database):
    sessions, ids = await _group_seed(database)
    await _progress_other(sessions, ids[1])
    service = DungeonService(sessions, "ocaso")

    # O primeiro vence sozinho e recebe o prêmio.
    fight = await service.start_solo(ACTORS[0], MATRIZ_LAIR_ID)
    assert (await _win_current_encounter(service, sessions, ACTORS[0], fight)).kind == "completed"
    await _heal(sessions, *ids)
    before = await _paid(sessions, ids[0])
    async with sessions() as session:
        xp = (await session.get(Character, ids[0])).xp

    # Agora ajuda o amigo que ainda está no covil (o amigo lidera).
    helpers = (ACTORS[1], ACTORS[0])
    await _make_leader(sessions, ACTORS[1])
    fight = await _group_fight(service, helpers)
    won = await _win_together(service, sessions, helpers, fight)
    assert won.kind == "completed"
    assert await _paid(sessions, ids[0]) == before
    async with sessions() as session:
        assert (await session.get(Character, ids[0])).xp == xp
    assert [await _cores(sessions, i) for i in ids] == [1, 1]
    assert (await _row(sessions, ids[1])).node == "screen:3.4"


async def _progress_other(sessions, character_id):
    await _progress(sessions, character_id, 4, "lair:3.2", ["a4_triagem"], location=VARZEAS_PORTO)


async def _make_leader(sessions, actor):
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        member = await session.get(SocialGroupMember, character.id)
        group = await session.get(SocialGroup, member.group_id)
        group.leader_character_id = character.id


async def _paid(sessions, character_id):
    async with sessions() as session:
        return (
            await session.scalar(
                select(func.count(RewardEvent.id)).where(RewardEvent.character_id == character_id)
            ),
            await session.scalar(
                select(func.count(RewardComponent.id))
                .join(RewardEvent, RewardEvent.id == RewardComponent.reward_event_id)
                .where(RewardEvent.character_id == character_id)
            ),
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("act", "node", "marks", "after"),
    [
        # Ajudante de outro ato: a história dele não anda.
        (3, "lair:3.2", ["a3_medida"], "lair:3.2"),
        # Quem só ajudou e venceu sem ver a 3.3 vai direto para a placa.
        (4, "lair:3.2", [], "screen:3.4"),
    ],
    ids=["outro_ato", "sem_ver_a_cena"],
)
async def test_the_helper_keeps_or_advances_the_own_story(database, act, node, marks, after):
    sessions, ids = await _group_seed(database)
    await _progress(sessions, ids[1], act, node, marks, location=VARZEAS_PORTO)
    service = DungeonService(sessions, "ocaso")
    fight = await _group_fight(service, ACTORS)
    assert (await _win_together(service, sessions, ACTORS, fight)).kind == "completed"
    row = await _row(sessions, ids[1])
    assert (row.act, row.node) == (act, after)
    assert [await _cores(sessions, i) for i in ids] == [1, 1]


@pytest.mark.asyncio
async def test_old_done_3_of_act_three_meets_ansel_without_touching_the_row(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=37)
    await _progress(sessions, character_id, 3, "done:3", ["verdade_praca"], VARZEAS_PORTO)
    old = await _row(sessions, character_id)
    before = (old.act, old.node, list(old.marks), old.state_version, old.updated_at)
    story = StoryService(sessions, "ocaso")
    assert await story.visitor_button(ACTOR, "varzeas") == ("🍞 Ansel", 4)
    assert await story.visitor_button(ACTOR, "nareth") is None
    assert await story.mission_button(ACTOR, "varzeas") is None
    assert [page.act for page in await story.diary(ACTOR)] == [1, 2, 3, 4]
    assert await story.current(ACTOR) is None
    assert await story.desbravar(ACTOR) is None
    now = await _row(sessions, character_id)
    assert (now.act, now.node, list(now.marks), now.state_version, now.updated_at) == before
