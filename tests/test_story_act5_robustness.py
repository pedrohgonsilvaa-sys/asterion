"""Ato 5 sob pressão: grupo grande, membro caído, cliques simultâneos e tela de alvo."""

import asyncio
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from asterion.application import story as story_app
from asterion.application.dungeons import LAIR_FAMILIES, DungeonService
from asterion.application.knowledge_catalog import CODEX_BY_ID
from asterion.application.road import ALTOS_ABRIGO
from asterion.application.story import StoryService, StoryView
from asterion.bot.combat_ui import DungeonCombatCallback, class_trial_action_ids
from asterion.bot.dungeon_ui import render_dungeon_targets
from asterion.domain.combat import (
    _resolve_phase_triggers,
    action_target_ids,
    active_player_key,
)
from asterion.domain.story_lair import COLOSSO_LAIR_ID
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Character,
    CombatRecord,
    EquipmentItem,
    MaterialStack,
    RewardComponent,
    RewardEvent,
)
from tests.test_dungeon_multiplayer import _seed_party
from tests.test_party_dungeon_lobby import _make_party
from tests.test_story_act1 import ACTOR
from tests.test_story_act2 import _progress
from tests.test_story_lair import _win_together
from tests.test_tdo_crypt import _seed

CORE = "material.special.altos.core.colosso_cinereo"


@pytest.fixture(autouse=True)
def _story_on():
    story_app.set_enabled(True)
    yield
    story_app.set_enabled(False)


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


def test_every_lair_has_a_visible_codex_entry():
    text = repr(LAIR_FAMILIES)
    lairs = [entry for entry in CODEX_BY_ID if entry in text]
    assert "codex.location.coracao_do_colosso" in lairs
    assert len(lairs) == len(LAIR_FAMILIES)


@pytest.mark.asyncio
async def test_boss_comes_first_and_each_button_hits_its_own_target(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=50)
    await _progress(sessions, character_id, 5, "lair:3.2", ["a5_carga"], location=ALTOS_ABRIGO)
    service = DungeonService(sessions, "ocaso")
    view = await service.start_solo(ACTOR, COLOSSO_LAIR_ID)

    def phase_two(state):
        boss = state.fighters["enemy"]
        boss.hp = boss.stats.hp * Decimal("0.45")
        _resolve_phase_triggers(state)

    await _mutate(sessions, view, phase_two)
    view = await service.resume(ACTOR)
    index = class_trial_action_ids(view.combat, actor_key=view.combat_actor_key).index("attack")
    rows = render_dungeon_targets(view, index).keyboard.inline_keyboard[:-1]
    targets = action_target_ids(
        view.combat, "attack", actor_key=view.combat_actor_key or "player"
    )
    names = {fighter.id: fighter.name for fighter in view.combat.fighters.values()}
    assert len(rows) == 4 and "Colosso" in rows[0][0].text
    for (button,) in rows:
        picked = DungeonCombatCallback.unpack(button.callback_data).target_index
        assert names[targets[picked]] in button.text


@pytest.mark.asyncio
async def test_two_final_blows_at_once_pay_once(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=50)
    await _progress(sessions, character_id, 5, "lair:3.2", ["a5_carga"], location=ALTOS_ABRIGO)
    service = DungeonService(sessions, "ocaso")
    view = await service.start_solo(ACTOR, COLOSSO_LAIR_ID)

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
    assert await _prizes(sessions, character_id) == (1, 26)


@pytest.mark.asyncio
@pytest.mark.parametrize("size", (3, 4))
async def test_big_group_pays_everyone_even_the_fallen(database, size):
    actors = tuple(ACTOR + seat for seat in range(size))
    sessions, ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    async with sessions.begin() as session:
        for character_id in ids:
            character = await session.get(Character, character_id)
            character.level = 50
            character.max_hp = character.hp = Decimal(20000)
    for character_id in ids:
        await _progress(sessions, character_id, 5, "lair:3.2", ["a5_carga"], location=ALTOS_ABRIGO)
    service = DungeonService(sessions, "ocaso")
    roster = await service.party_roster(actors[0], COLOSSO_LAIR_ID)
    lobby = await service.open_party_lobby(
        actors[0], COLOSSO_LAIR_ID, roster.roster_mask, roster.roster_revision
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
        assert await _prizes(sessions, character_id) == (1, 26)


@pytest.mark.asyncio
async def test_simultaneous_delivery_and_choice_give_one_item(database):
    character_id, sessions = await _seed(database, actor=ACTOR, level=4)
    await _progress(
        sessions, character_id, 5, "report:3", ["a5_carga", "mao_fechada"], location=ALTOS_ABRIGO
    )
    story = StoryService(sessions, "ocaso")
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
    async with sessions() as session:
        items = await session.scalar(
            select(func.count(EquipmentItem.id)).where(EquipmentItem.source_key.like("story:5:%:item"))
        )
        character = await session.get(Character, character_id)
        assert items == 1 and character.crowns == 170
