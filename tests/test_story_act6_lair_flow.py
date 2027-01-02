"""Ato 6, Câmara da Regência: derrota, saída, tempo esgotado, grupo e prêmio pago uma vez."""

import asyncio
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from asterion.application import story as story_app
from asterion.application.achievement_rewards import claim_achievement
from asterion.application.confins_feats import REGENT_FEAT
from asterion.application.dungeons import DungeonService
from asterion.application.story import StoryService
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.story_lair_texts import LAIR_TEXTS
from asterion.bot.story_ui import render_story
from asterion.domain.combat import action_target_ids, active_player_key
from asterion.domain.confins_regent import REGENT_ID
from asterion.domain.leveling import boss_milestone_xp
from asterion.domain.road import CONFINS_ULTIMO_REFUGIO
from asterion.domain.story_lair import REGENCIA_LAIR_ID
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Achievement,
    BestiaryEntry,
    BestiaryEvidence,
    Character,
    CharacterCosmetic,
    CombatRecord,
    DungeonRun,
    MaterialStack,
    RewardComponent,
    RewardEvent,
    SocialGroup,
    SocialGroupMember,
    StoryProgress,
)
from tests.test_dungeon_multiplayer import _seed_party
from tests.test_masmorras_v1 import _wipe_solo
from tests.test_party_dungeon_lobby import _make_party
from tests.test_story_act1 import ACTOR
from tests.test_story_act2 import _progress, _row
from tests.test_story_lair import _win_together
from tests.test_tdo_crypt import _seed

CORE = "material.special.confins.core.regente_fraturado"
HUB = CONFINS_ULTIMO_REFUGIO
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
    roster = await service.party_roster(actors[0], REGENCIA_LAIR_ID)
    lobby = await service.open_party_lobby(
        actors[0], REGENCIA_LAIR_ID, roster.roster_mask, roster.roster_revision
    )
    latest = None
    for actor in actors[1:]:
        invite = await service.pending_invite(actor)
        latest = await service.respond_invite(actor, invite.invite_id, accept=True)
    for actor in actors:
        latest = await service.confirm_entry(actor, lobby.lobby_id, latest.lobby_version)
    fight = await service.resume(actors[0])
    assert fight.kind == "combat" and fight.group_size == len(actors)
    return fight


async def _group_seed(database, actors=ACTORS):
    sessions, ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    # O seed cria Nv. 4: o chefe Nv. 60 derrubaria alguém já na abertura.
    async with sessions.begin() as session:
        for character_id in ids:
            character = await session.get(Character, character_id)
            character.level = 60
            character.max_hp = character.hp = Decimal(20000)
    await _progress(sessions, ids[0], 6, "lair:3.2", ["a6_ordem"], location=HUB)
    return sessions, ids


async def _wipe_group(service, sessions, view, actors=ACTORS):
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
        actor = actors[turn % len(actors)]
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
    text = LAIR_TEXTS[REGENCIA_LAIR_ID][key][mode]
    return text and text in screen.text


@pytest.mark.asyncio
async def test_group_choice_in_scene_3_3_marks_and_opens_group(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=60)
    await _progress(sessions, character_id, 6, "lair:3.2", location=HUB)
    story = StoryService(sessions, "ocaso")
    scene = await story.enter_lair(ACTOR, group=True)
    assert scene.screen == "3.3"
    answer = await story.choose(ACTOR, scene.version, 0)
    party = render_story(answer).keyboard.inline_keyboard
    assert [row[0].callback_data for row in party[:2]] == ["dungeon:solo:6", "dungeon:group:6"]
    marks = (await _row(sessions, character_id)).marks
    assert {"a6_em_grupo", "a6_ordem"} <= set(marks), marks
    lair = render_story(await story.lair(ACTOR)).keyboard.inline_keyboard
    assert [row[0].callback_data for row in lair[:2]] == ["dungeon:solo:6", "dungeon:group:6"]


@pytest.mark.asyncio
@pytest.mark.parametrize("way", ["derrota", "saida", "tempo"])
async def test_solo_loses_then_tries_again(database, way):
    character_id, sessions = await _seed(database, actor=ACTOR, level=60)
    await _progress(sessions, character_id, 6, "lair:3.2", ["a6_ordem"], location=HUB)
    service = DungeonService(sessions, "ocaso")
    fight = await service.start_solo(ACTOR, REGENCIA_LAIR_ID)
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
    fight = await service.start_solo(ACTOR, REGENCIA_LAIR_ID)
    assert fight.kind == "combat"
    won = await _win_together(service, sessions, (ACTOR,), fight)
    assert won.kind == "completed" and won.first_clear
    assert (await _row(sessions, character_id)).node == "screen:3.4"
    assert await _cores(sessions, character_id) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("way", ["derrota", "saida", "tempo"])
@pytest.mark.parametrize("size", (2, 3, 4))
async def test_group_loses_then_tries_again(database, way, size):
    actors = tuple(ACTOR + seat for seat in range(size))
    sessions, ids = await _group_seed(database, actors)
    service = DungeonService(sessions, "ocaso")
    fight = await _group_fight(service, actors)

    if way == "derrota":
        out = await _wipe_group(service, sessions, fight, actors)
        assert out.kind == "failed" and _has_text(render_dungeons(out), "defeat_final", "group")
    elif way == "saida":
        for actor in actors[1:]:
            here = await service.resume(actor)
            left = await service.abandon(actor, here.run_id, here.state_version)
            assert left.kind == "left"
        other = await service.resume(actors[0])
        assert other.kind == "combat"
        out = await service.abandon(actors[0], other.run_id, other.state_version)
        assert out.kind == "failed"
    else:
        await _age_run(sessions, fight.run_id)
        out = await service.resume(actors[0])
        assert out.kind == "expired" and _has_text(render_dungeons(out), "expired", "group")

    assert (await _row(sessions, ids[0])).node == "lair:3.2"
    assert await _cores(sessions, ids[0]) is None
    await _heal(sessions, *ids)
    for actor in actors:
        assert await service.resume(actor) is None
    fight = await _group_fight(service, actors)
    won = await _win_together(service, sessions, actors, fight)
    assert won.kind == "completed"
    assert (await _row(sessions, ids[0])).node == "screen:3.4"
    assert [await _cores(sessions, i) for i in ids] == [1] * size


@pytest.mark.asyncio
async def test_helping_a_friend_after_winning_does_not_pay_again(database):
    sessions, ids = await _group_seed(database)
    await _progress_other(sessions, ids[1])
    service = DungeonService(sessions, "ocaso")

    # O primeiro vence sozinho e recebe o prêmio.
    fight = await service.start_solo(ACTORS[0], REGENCIA_LAIR_ID)
    assert (await _win_together(service, sessions, (ACTORS[0],), fight)).kind == "completed"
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
    await _progress(sessions, character_id, 6, "lair:3.2", ["a6_ordem"], location=HUB)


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
        (6, "lair:3.2", [], "screen:3.4"),
    ],
    ids=["outro_ato", "sem_ver_a_cena"],
)
async def test_the_helper_keeps_or_advances_the_own_story(database, act, node, marks, after):
    sessions, ids = await _group_seed(database)
    await _progress(sessions, ids[1], act, node, marks, location=HUB)
    service = DungeonService(sessions, "ocaso")
    fight = await _group_fight(service, ACTORS)
    assert (await _win_together(service, sessions, ACTORS, fight)).kind == "completed"
    row = await _row(sessions, ids[1])
    assert (row.act, row.node) == (act, after)
    assert [await _cores(sessions, i) for i in ids] == [1, 1]


@pytest.mark.asyncio
async def test_old_done_3_of_act_five_sees_the_hub_button_without_touching_the_row(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=47)
    await _progress(sessions, character_id, 5, "done:3", ["mao_fechada"], HUB)
    old = await _row(sessions, character_id)
    before = (old.act, old.node, list(old.marks), old.state_version, old.updated_at)
    story = StoryService(sessions, "ocaso")
    assert await story.visitor_button(ACTOR, "confins") == ("🧣 Tessa", 6)
    assert await story.visitor_button(ACTOR, "altos") is None
    assert await story.mission_button(ACTOR, "confins") is None
    assert [page.act for page in await story.diary(ACTOR)] == [1, 2, 3, 4, 5, 6]
    assert await story.current(ACTOR) is None
    assert await story.desbravar(ACTOR) is None
    now = await _row(sessions, character_id)
    assert (now.act, now.node, list(now.marks), now.state_version, now.updated_at) == before


async def _mutate(sessions, view, change):
    async with sessions.begin() as session:
        record = await session.get(CombatRecord, view.encounter_id)
        state = decode(record.snapshot, record.id, view.combat.ruleset, view.combat.version)
        change(state)
        record.snapshot = encode(state)


async def _prizes(sessions, character_id):
    async with sessions() as session:
        core = await session.scalar(
            select(MaterialStack.quantity).where(
                MaterialStack.character_id == character_id, MaterialStack.material_id == CORE
            )
        )
        xp = await session.scalar(
            select(func.sum(RewardComponent.quantity))
            .join(RewardEvent, RewardEvent.id == RewardComponent.reward_event_id)
            .where(
                RewardEvent.character_id == character_id,
                RewardComponent.kind == "bestiary_first_victory_xp",
            )
        )
    return core, xp


@pytest.mark.asyncio
async def test_two_final_blows_at_once_pay_once(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=60)
    await _progress(sessions, character_id, 6, "lair:3.2", ["a6_ordem"], location=HUB)
    service = DungeonService(sessions, "ocaso")
    view = await service.start_solo(ACTOR, REGENCIA_LAIR_ID)

    def almost(state):
        state.fighters["enemy"].hp = Decimal(1)

    results = []
    for _ in range(6):  # o golpe pode errar; repete até a vitória
        await _mutate(sessions, view, almost)
        view = await service.resume(ACTOR)
        target = action_target_ids(
            view.combat, "attack", actor_key=view.combat_actor_key or "player"
        )[0]
        args = (ACTOR, view.run_id, view.activity_id, view.combat.version, "attack", target)
        results = await asyncio.gather(service.action(*args), service.action(*args))
        if any(result.kind == "completed" for result in results):
            break
        view = await service.resume(ACTOR)
    assert [result.kind for result in results].count("completed") == 1
    assert await _prizes(sessions, character_id) == (1, 30)


@pytest.mark.asyncio
async def test_two_members_strike_the_final_blow_at_once(database):
    sessions, ids = await _group_seed(database)
    await _progress(sessions, ids[1], 6, "lair:3.2", ["a6_ordem"], location=HUB)
    service = DungeonService(sessions, "ocaso")
    view = await _group_fight(service, ACTORS)

    def almost(state):
        state.fighters["enemy"].hp = Decimal(1)

    results = []
    for _ in range(12):  # o golpe pode errar; repete até a vitória
        await _mutate(sessions, view, almost)
        calls = []
        for actor in ACTORS:
            mine = await service.resume(actor)
            key = mine.combat_actor_key
            targets = action_target_ids(mine.combat, "attack", actor_key=key) if key else ()
            calls.append(
                service.action(
                    actor, mine.run_id, mine.activity_id, mine.combat.version, "attack",
                    targets[0] if targets else "enemy",
                )
            )
        results = await asyncio.gather(*calls)
        if any(result.kind == "completed" for result in results):
            break
        view = await service.resume(ACTORS[0])
    assert any(result.kind == "completed" for result in results)
    assert [await _prizes(sessions, i) for i in ids] == [(1, 30), (1, 30)]


@pytest.mark.asyncio
@pytest.mark.parametrize("size", (2, 3, 4))
async def test_big_group_pays_everyone_even_the_fallen(database, size):
    actors = tuple(ACTOR + seat for seat in range(size))
    sessions, ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    async with sessions.begin() as session:
        for character_id in ids:
            character = await session.get(Character, character_id)
            character.level = 60
            character.max_hp = character.hp = Decimal(20000)
    for character_id in ids:
        await _progress(sessions, character_id, 6, "lair:3.2", ["a6_ordem"], location=HUB)
    service = DungeonService(sessions, "ocaso")
    roster = await service.party_roster(actors[0], REGENCIA_LAIR_ID)
    lobby = await service.open_party_lobby(
        actors[0], REGENCIA_LAIR_ID, roster.roster_mask, roster.roster_revision
    )
    latest = None
    for actor in actors[1:]:
        invite = await service.pending_invite(actor)
        latest = await service.respond_invite(actor, invite.invite_id, accept=True)
    for actor in actors:
        latest = await service.confirm_entry(actor, lobby.lobby_id, latest.lobby_version)
    fight = await service.resume(actors[0])
    assert fight.kind == "combat" and fight.group_size == size

    def fell(state):
        # Nunca quem está na vez: fora do motor da luta, ninguém passaria a vez dele.
        waiting = [
            key
            for key in state.fighters
            if key.startswith("member_") and key != active_player_key(state)
        ]
        state.fighters[waiting[-1]].hp = Decimal(0)

    await _mutate(sessions, fight, fell)
    won = await _win_together(service, sessions, actors, fight)
    assert won.kind == "completed"
    for character_id in ids:
        assert await _prizes(sessions, character_id) == (1, 30)


@pytest.mark.asyncio
async def test_milestone_already_paid_by_the_bestiary_is_not_paid_again(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=60)
    await _progress(sessions, character_id, 6, "lair:3.2", ["a6_ordem"], HUB)
    service = DungeonService(sessions, "ocaso")
    async with sessions.begin() as session:
        await service.bestiary._grant_regional_victory_xp(
            session,
            character_id,
            "boss.confins.regente_fraturado",
            reference_level=60,
            configured_xp=boss_milestone_xp(60),
        )
    fight = await service.start_solo(ACTOR, REGENCIA_LAIR_ID)
    assert (await _win_together(service, sessions, (ACTOR,), fight)).kind == "completed"
    assert await _prizes(sessions, character_id) == (1, 30)
    async with sessions() as session:
        assert await session.scalar(
            select(func.count(RewardComponent.id)).where(
                RewardComponent.item_id == "recipe.confins.regente.eco_encerramento"
            )
        ) == 1


async def _regent_records(sessions, character_id):
    async with sessions() as session:
        stage = await session.scalar(
            select(BestiaryEntry.stage).where(
                BestiaryEntry.character_id == character_id, BestiaryEntry.creature_id == REGENT_ID
            )
        )
        feats = await session.scalar(
            select(func.count()).where(
                Achievement.character_id == character_id, Achievement.achievement_id == REGENT_FEAT
            )
        )
        frames = await session.scalar(
            select(func.count()).where(
                CharacterCosmetic.character_id == character_id,
                CharacterCosmetic.cosmetic_id == "cosmetic.frame.confins.ultima_referencia",
            )
        )
        xp = await session.scalar(
            select(func.count()).where(
                RewardComponent.kind == "achievement_xp", RewardComponent.item_id == REGENT_FEAT,
                RewardComponent.reward_event_id == RewardEvent.id,
                RewardEvent.character_id == character_id,
            )
        )
    return stage, feats, frames, xp


@pytest.mark.asyncio
async def test_seeing_the_whole_fight_dominates_the_regent_and_grants_the_feat(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=60)
    async with sessions.begin() as session:
        character = await session.get(Character, character_id)
        character.max_hp = character.hp = Decimal(20000)
    await _progress(sessions, character_id, 6, "lair:3.2", ["a6_ordem"], location=HUB)
    service = DungeonService(sessions, "ocaso")
    view = await service.start_solo(ACTOR, REGENCIA_LAIR_ID)
    seen = set()

    def keep_going(state):
        boss = state.fighters["enemy"]
        boss.hp = boss.stats.hp * Decimal("0.40")
        for key, fighter in state.fighters.items():
            if key != "enemy" and fighter.side != "enemy":
                fighter.hp = fighter.stats.hp

    for _ in range(40):
        await _mutate(sessions, view, keep_going)
        view = await service.resume(ACTOR)
        view = await service.action(
            ACTOR, view.run_id, view.activity_id, view.combat.version, "attack", "enemy"
        )
        assert view.kind == "combat"
        async with sessions() as session:
            seen = set(
                await session.scalars(
                    select(BestiaryEvidence.evidence_id).where(
                        BestiaryEvidence.character_id == character_id,
                        BestiaryEvidence.creature_id == REGENT_ID,
                    )
                )
            )
        if {"action:ancoragem_conflito", "action:desfecho_ultima_ordem"} <= seen:
            break
    assert {
        "phase:manter", "phase:referencias_incompativeis", "phase:protocolo_que_nao_pode_concluir",
        "mechanic:anchor_registry_observed", "action:ancoragem_conflito",
        "action:desfecho_ultima_ordem",
    } <= seen
    stage, feats, frames, xp = await _regent_records(sessions, character_id)
    assert stage != "dominated" and (feats, frames, xp) == (0, 0, 0)

    won = await _win_together(service, sessions, (ACTOR,), view)
    assert won.kind == "completed"
    assert await _regent_records(sessions, character_id) == ("dominated", 1, 0, 0)
    async with sessions.begin() as session:
        assert await claim_achievement(session, character_id, REGENT_FEAT)
    assert await _regent_records(sessions, character_id) == ("dominated", 1, 1, 1)


@pytest.mark.asyncio
async def test_the_regent_feat_is_paid_once_to_everyone_even_when_helping_again(database):
    sessions, ids = await _group_seed(database)
    service = DungeonService(sessions, "ocaso")
    for turn in range(2):
        if turn:  # volta o líder ao covil: a segunda vitória não paga de novo
            async with sessions.begin() as session:
                row = await session.get(StoryProgress, ids[0])
                row.node = "lair:3.2"
        await _heal(sessions, *ids)
        fight = await _group_fight(service, ACTORS)
        won = await _win_together(service, sessions, ACTORS, fight)
        assert won.kind == "completed"
        for character_id in ids:
            async with sessions.begin() as session:
                claimed = await claim_achievement(session, character_id, REGENT_FEAT)
                assert claimed is (turn == 0)
            assert (await _regent_records(sessions, character_id))[1:] == (1, 1, 1)
