"""Feitos e cosméticos ganhos com as Missões Principais e Secundárias."""

from unittest.mock import AsyncMock

import pytest
from sqlalchemy import func, select

from asterion.application.achievement_rewards import NOTICE_TOPIC, claim_achievement
from asterion.application.cosmetic_catalog import COSMETICS, COSMETICS_BY_ID
from asterion.application.cosmetics import CosmeticService
from asterion.application.knowledge_catalog import ACHIEVEMENT_BY_ID
from asterion.application.mission_feats import MISSION_FEATS, reconcile_mission_feats
from asterion.bot.achievement_notice import register_achievement_notices
from asterion.domain import side_missions, story
from asterion.infrastructure.db.models import (
    Achievement,
    Character,
    CharacterCosmetic,
    OutboxMessage,
    RewardEvent,
    Unlock,
)
from tests.test_road_integration import _seed_road


def test_every_mission_feat_points_to_a_real_mission():
    real = {f"story:{act}:{m}" for act in story.ACTS for m in (1, 2, 3)}
    real |= {f"side:{key}" for key in side_missions.catalog()}
    for feat in MISSION_FEATS.values():
        assert feat.missions and set(feat.missions) <= real


def test_every_mission_feat_gives_a_cosmetic_and_no_text_cites_removed_missions():
    linked = {item.achievement_id for item in COSMETICS}
    assert set(MISSION_FEATS) <= linked
    for achievement_id in MISSION_FEATS:
        shown = ACHIEVEMENT_BY_ID.get(achievement_id)
        if shown is not None:
            assert not any(f"{letter}{n}" in shown.description
                           for letter in "PS" for n in range(1, 37))


async def _character(database, actor):
    await _seed_road(database, actor=actor)
    async with database[1]() as session:
        return await session.scalar(select(Character.id).where(Character.telegram_id == actor))


async def _pay(session, character_id, *sources):
    session.add_all(RewardEvent(character_id=character_id, source_id=s) for s in sources)
    await session.flush()


@pytest.mark.asyncio
async def test_missions_grant_once(database):
    character_id = await _character(database, 771201)
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        assert "feat.varzeas.matriz_silenciada" not in await reconcile_mission_feats(
            session, character
        )
        await _pay(session, character_id, "story:4:3", "story:6:2", "side:S5.1", "side:S5.2")
        earned = await reconcile_mission_feats(session, character)
        assert set(earned) == {
            "feat.varzeas.matriz_silenciada", "achievement.confins.cadeia_ruptura",
        }
        for achievement_id in earned:
            assert await claim_achievement(session, character_id, achievement_id)
            assert not await claim_achievement(session, character_id, achievement_id)
        await session.refresh(character)
        xp = character.xp
        assert await reconcile_mission_feats(session, character) == ()
        assert character.xp == xp
        owned = set(await session.scalars(
            select(CharacterCosmetic.cosmetic_id).where(
                CharacterCosmetic.character_id == character_id
            )
        ))
    # Um Feito com duas Molduras entrega as duas.
    assert {
        "cosmetic.appearance.varzeas.sobrevivente",
        "cosmetic.frame.confins.arquivo_duplo",
        "cosmetic.frame.confins.marcos_do_veu",
    } <= owned


@pytest.mark.asyncio
async def test_feat_with_dungeon_waits_for_the_dungeon(database):
    character_id = await _character(database, 771202)
    feat = "feat.vde.a_rede_nao_dorme"
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        await _pay(session, character_id, "story:2:3")
        assert feat not in await reconcile_mission_feats(session, character)
        session.add(Unlock(character_id=character_id, unlock_id=MISSION_FEATS[feat].unlock))
        await session.flush()
        assert await reconcile_mission_feats(session, character) == (feat,)


@pytest.mark.asyncio
async def test_opening_cosmetics_delivers_what_was_missing(database):
    actor = 771203
    character_id = await _character(database, actor)
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        server = character.server_id
        every = {source for feat in MISSION_FEATS.values() for source in feat.missions}
        await _pay(session, character_id, *every)
        session.add_all(
            Unlock(character_id=character_id, unlock_id=feat.unlock)
            for feat in MISSION_FEATS.values() if feat.unlock
        )
    cosmetics = CosmeticService(database[1], server)
    await cosmetics.view(actor)  # registra os Feitos que faltavam
    async with database[1].begin() as session:
        for achievement_id in MISSION_FEATS:
            assert await claim_achievement(session, character_id, achievement_id)
    view = await cosmetics.view(actor)
    shown = {
        item.cosmetic_id
        for category in view.categories
        for item in (*category.items, *([category.selected] if category.selected else ()))
    }
    expected = {
        item.cosmetic_id for item in COSMETICS_BY_ID.values()
        if item.achievement_id in MISSION_FEATS
    }
    assert expected <= shown
    async with database[1]() as session:
        total = await session.scalar(
            select(func.count()).select_from(Achievement).where(
                Achievement.character_id == character_id,
                Achievement.achievement_id.in_(MISSION_FEATS),
            )
        )
    assert total == len(MISSION_FEATS)


@pytest.mark.asyncio
async def test_claim_queues_one_group_notice_with_the_player_name(database):
    character_id = await _character(database, 771209)
    feat = "feat.varzeas.matriz_silenciada"
    async with database[1].begin() as session:
        session.add(Achievement(character_id=character_id, achievement_id=feat))
        await session.flush()
        assert await claim_achievement(session, character_id, feat)
        assert not await claim_achievement(session, character_id, feat)
    bot = AsyncMock()
    deliver = register_achievement_notices(database[1], -100, 441)
    async with database[1]() as session:
        payload = await session.scalar(
            select(OutboxMessage.payload).where(OutboxMessage.topic == NOTICE_TOPIC)
        )
        total = await session.scalar(
            select(func.count()).select_from(OutboxMessage).where(
                OutboxMessage.topic == NOTICE_TOPIC
            )
        )
    assert total == 1
    await deliver(payload, bot=bot)
    sent = bot.send_message.await_args.kwargs
    assert sent["message_thread_id"] == 441 and "Conquista Desbloqueada" in sent["text"]
