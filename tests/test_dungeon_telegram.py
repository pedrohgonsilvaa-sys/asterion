from dataclasses import replace
from decimal import Decimal
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application.dungeons import DungeonService, DungeonView
from asterion.bot.combat_ui import DungeonCombatCallback, class_trial_action_ids
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.dungeon_ui import render_dungeon_targets, render_dungeons
from asterion.domain.combat import action_target_ids
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import (
    VDE_VINE_SPIDER,
    CreatureCombatantSpec,
    create_creature_party_combat,
)
from asterion.infrastructure.db.models import (
    CombatRecord,
    GameActivity,
)
from tests.test_creation_ui import callback_update
from tests.test_tdo_crypt import _seed


def _telegram():
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    return bot


def _button(screen, label):
    return next(
        button for row in screen.keyboard.inline_keyboard for button in row if button.text == label
    )


def _button_containing(screen, fragment):
    return next(
        button
        for row in screen.keyboard.inline_keyboard
        for button in row
        if fragment in button.text
    )


@pytest.mark.asyncio
async def test_clicking_attack_in_crypt_routes_through_the_live_dungeon_service(database):
    actor = 774405
    character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")
    lobby = await service.start_solo(actor)
    fight = await service.begin_encounter(actor, lobby.run_id, lobby.state_version)
    # Dungeon encounters use party-style turn rendering, but are not campaign
    # shared encounters. Encounter five covers the Enfermaria screen that
    # exposed the missing campaign_shared field on DungeonView.
    fight = replace(fight, ordinal=5, dungeon_name="Enfermaria Afundada")
    screen = render_dungeons(fight)
    attack = _button(screen, "⚔️ Atacar")
    assert "Masmorra ·" not in screen.text and "🛡️ Câmara" not in screen.text
    assert attack.callback_data.startswith("df:")
    assert len(attack.callback_data.encode("utf-8")) <= 64
    callback = DungeonCombatCallback.unpack(attack.callback_data)
    assert callback.run == fight.run_id.hex[:16]
    assert callback.activity_id == fight.activity_id

    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(dungeon_router(service, {}))
    bot = _telegram()

    # A different Telegram actor cannot use the visible character's callback.
    await dispatcher.feed_raw_update(
        bot,
        callback_update(attack.callback_data, update_id=774405, actor=actor + 1),
    )
    unauthorized = await service.resume(actor)
    assert unauthorized is not None
    assert unauthorized.combat.version == fight.combat.version

    await dispatcher.feed_raw_update(
        bot,
        callback_update(attack.callback_data, update_id=774406, actor=actor),
    )

    resumed = await service.resume(actor)
    assert resumed is not None and resumed.kind == "combat"
    assert resumed.combat.version == fight.combat.version + 1
    async with sessions() as session:
        activity = await session.scalar(
            select(GameActivity).where(GameActivity.id == fight.activity_id)
        )
        record = await session.get(CombatRecord, fight.encounter_id)
        assert activity.state_version == resumed.combat.version
        assert record is not None
        assert record.snapshot["rng_cursor"] == resumed.combat.rng_cursor

    # The already-processed callback is stale and cannot apply the action twice.
    await dispatcher.feed_raw_update(
        bot,
        callback_update(attack.callback_data, update_id=774409, actor=actor),
    )
    replayed = await service.resume(actor)
    assert replayed is not None
    assert replayed.combat.version == resumed.combat.version

    current_attack = _button(render_dungeons(resumed), "⚔️ Atacar")
    current = DungeonCombatCallback.unpack(current_attack.callback_data)
    forged_indices = DungeonCombatCallback(
        run=current.run,
        activity=current.activity,
        version=current.version,
        action="-1",
        target="d0",
    ).pack()
    forged_target = DungeonCombatCallback(
        run=current.run,
        activity=current.activity,
        version=current.version,
        action=current.action,
        target="z",
    ).pack()
    await dispatcher.feed_raw_update(
        bot, callback_update(forged_indices, update_id=774407, actor=actor)
    )
    await dispatcher.feed_raw_update(
        bot, callback_update(forged_target, update_id=774408, actor=actor)
    )
    after_forgery = await service.resume(actor)
    assert after_forgery is not None
    assert after_forgery.combat.version == resumed.combat.version


@pytest.mark.asyncio
async def test_explicit_unknown_dungeon_family_resumes_without_falling_back_to_crypt():
    actor = 774410
    service = AsyncMock()
    service.resume.return_value = None
    service.known.return_value = None
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(dungeon_router(service, {}))
    bot = _telegram()

    await dispatcher.feed_raw_update(
        bot,
        callback_update("dungeon:solo:x", update_id=774411, actor=actor),
    )

    service.resume.assert_awaited_once_with(actor)
    service.start_solo.assert_not_awaited()
    service.detail.assert_not_awaited()


@pytest.mark.parametrize(
    "data",
    (
        "dungeon:start:s",
        "dungeon:start:c:s",
        "dungeon:queue:c:s",
        "dungeon:ready:00:1",
        "dungeon:d:c:s",
        "dungeon:enter:c",
        "dungeon:crypt",
        "dungeon:group:c:s",
        "dungeon:noop",
    ),
)
@pytest.mark.asyncio
async def test_legacy_dungeon_callbacks_only_resume(data):
    actor = 774412
    service = AsyncMock()
    service.resume.return_value = None
    service.known.return_value = None
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(dungeon_router(service, {}))
    bot = _telegram()

    await dispatcher.feed_raw_update(
        bot,
        callback_update(data, update_id=774413, actor=actor),
    )

    service.resume.assert_awaited_once_with(actor)
    service.start_solo.assert_not_awaited()
    service.prepare_group.assert_not_awaited()


@pytest.mark.parametrize(
    ("family_key", "family_id"),
    (
        ("c", "dungeon.tdo.cripta_ocaso"),
        ("i", "dungeon.varzeas.enfermaria_afundada"),
        ("t", "dungeon.varzeas.cisterna_transferencia"),
    ),
)
@pytest.mark.asyncio
async def test_solo_callback_resolves_family_without_difficulty(family_key, family_id):
    actor = 774414
    service = AsyncMock()
    service.start_solo.return_value = None
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(dungeon_router(service, {}))
    bot = _telegram()

    await dispatcher.feed_raw_update(
        bot,
        callback_update(f"dungeon:solo:{family_key}", update_id=774415, actor=actor),
    )

    service.start_solo.assert_awaited_once_with(actor, family_id)





def test_dungeon_target_picker_keeps_same_species_instances_distinct():
    combat = create_creature_party_combat(
        uuid4(),
        "Testador",
        "sentinela",
        "remanescente",
        Decimal("1000"),
        (
            CreatureCombatantSpec(VDE_VINE_SPIDER, 15, "spider_one"),
            CreatureCombatantSpec(VDE_VINE_SPIDER, 15, "spider_two"),
        ),
        player_level=16,
        equipment_configuration=EquipmentConfigurationSnapshot(0),
        active_art_ids=(),
        flavor="Emaranhado Inferior",
    )
    run_id = uuid4()
    activity_id = uuid4()
    view = DungeonView(
        kind="combat",
        character_id=uuid4(),
        character_name="Testador",
        level=16,
        location="Fosso das Raízes",
        hp=combat.fighters["player"].hp,
        max_hp=combat.fighters["player"].stats.hp,
        vigor=50,
        max_vigor=100,
        run_id=run_id,
        activity_id=activity_id,
        combat=combat,
        context="dungeon",
        combat_actor_key="player",
    )
    actions = class_trial_action_ids(combat)
    screen = render_dungeon_targets(view, actions.index("attack"))
    target_buttons = [
        button
        for row in screen.keyboard.inline_keyboard
        for button in row
        if button.callback_data != "dungeon:noop"
        and "Aranha de Cipó" in button.text
    ]
    assert len(target_buttons) == 2
    callbacks = [DungeonCombatCallback.unpack(button.callback_data) for button in target_buttons]
    assert [callback.target_index for callback in callbacks] == [0, 1]
    assert len({callback.pack() for callback in callbacks}) == 2

    combat.fighters["spider_one"].hp = Decimal(0)
    live_targets = action_target_ids(combat, "attack")
    assert live_targets == (combat.fighters["spider_two"].id,)
    dead_target_screen = render_dungeon_targets(view, actions.index("attack"))
    live_buttons = [
        button
        for row in dead_target_screen.keyboard.inline_keyboard
        for button in row
        if "Aranha de Cipó" in button.text
    ]
    assert len(live_buttons) == 1
    assert DungeonCombatCallback.unpack(live_buttons[0].callback_data).target_index == 0
