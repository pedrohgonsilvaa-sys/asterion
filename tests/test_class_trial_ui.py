from dataclasses import replace
from decimal import Decimal
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Bot, Dispatcher

from asterion.application.class_trials import ClassTrialService, ClassTrialView
from asterion.application.creation import CreationService
from asterion.application.path_selection import PathSelectionService
from asterion.application.world import WorldService
from asterion.bot.class_trial_handlers import class_trial_router
from asterion.bot.class_trial_ui import (
    CLASS_STAGES,
    ClassTrialPageCallback,
    arts_to_equip,
    render_class_path,
    render_class_trial,
    render_trial_combat,
    render_trial_targets,
    trial_consumable_fields,
)
from asterion.bot.combat_duel_hud import history_lines
from asterion.bot.combat_ui import (
    ClassTrialActionCallback,
    CombatConsumableFlowCallback,
    class_trial_action_ids,
    class_trial_target_ids,
)
from asterion.bot.creation_handlers import creation_router
from asterion.bot.path_handlers import path_router
from asterion.bot.world_handlers import world_router
from asterion.domain.arts import LUMINAR_ART_IDS, TECELAO_ART_IDS
from asterion.domain.class_trials import (
    LUMINAR_ALLY_ENTITY_ID,
    create_luminar_trial_combat,
    create_oraculo_trial_combat,
    create_tecelao_trial_combat,
    luminar_stage_definition,
    oraculo_stage_definition,
    tecelao_stage_definition,
)
from asterion.domain.combat import Fighter, act, start_combat
from asterion.domain.combat_math import CombatStats, resolve_combat_stats
from asterion.infrastructure.db.models import (
    Account,
    Character,
    ClassTrialState,
    ConsumableStack,
    GameActivity,
    WorldState,
)
from tests.test_creation_ui import callback_update, message_update

D = Decimal
REFUGE = "Refúgio do Ocaso"
REGION = "Terras do Ocaso"


def _view(
    *,
    character_class="sentinela",
    kind="available",
    status="unstarted",
    level=10,
    stage=1,
    completed=(),
    context="refuge",
    version=0,
    retry=False,
    active=False,
):
    return ClassTrialView(
        character_id=uuid4(),
        kind=kind,
        status=status,
        character_class=character_class,
        trial_id=f"trial.{character_class}.test",
        level=level,
        state_version=version,
        current_stage=stage,
        completed_stages=tuple(completed),
        context=context,
        attempt_id=uuid4() if active else None,
        encounter_id=uuid4() if active else None,
        combat_version=8 if active else None,
        retry_available=retry,
    )


def _player(character_class: str) -> Fighter:
    stats = CombatStats(D("1800"), D("250"), D("100"), D("999"))
    return Fighter(
        "player", "Aster", 10, stats, stats.hp, character_class=character_class
    )


def _buttons(screen):
    return [button for row in screen.keyboard.inline_keyboard for button in row]


def test_path_hub_renders_locked_available_active_and_completed_states():
    locked = render_class_path(_view(kind="unavailable", level=9, version=4))
    assert "🔒 Provação de Classe · Nv.10" in locked.text
    assert [button.text for button in _buttons(locked)] == ["← Personagem"]

    available = render_class_path(_view(kind="available", version=7))
    assert "✨ Provação de Classe · Disponível" in available.text
    assert [button.text for button in _buttons(available)] == [
        "Iniciar Provação",
        "← Personagem",
    ]
    assert ClassTrialPageCallback.unpack(_buttons(available)[0].callback_data).state_version == 7

    active = render_class_path(
        _view(kind="active", status="active", stage=2, version=9, active=True)
    )
    assert "🔄 Provação · Em Andamento" in active.text
    assert "Etapa II/III" in active.text
    assert [button.text for button in _buttons(active)] == [
        "Retomar Provação",
        "← Personagem",
    ]

    completed = render_class_path(
        _view(
            kind="completed",
            status="completed",
            stage=3,
            completed=(1, 2, 3),
            version=11,
        )
    )
    assert "✅ Provação · Concluída" in completed.text
    assert "✨ Escolha de Caminho · Pendente" in completed.text
    assert "Nv.12" in completed.text
    assert "Escolher Caminho" not in completed.text
    assert [button.text for button in _buttons(completed)] == ["← Personagem"]


@pytest.mark.parametrize(
    ("character_class", "stage", "name"),
    [
        (character_class, stage, row[0])
        for character_class, rows in CLASS_STAGES.items()
        for stage, row in enumerate(rows, start=1)
    ],
)
def test_all_six_trials_render_the_eighteen_official_stage_names(
    character_class, stage, name
):
    screen = render_class_trial(
        _view(
            character_class=character_class,
            kind="ready",
            status="ready",
            stage=stage,
            completed=tuple(range(1, stage)),
            context="circle",
        )
    )
    assert name in screen.text
    assert "trial_entity." not in screen.text
    assert "Consumível" not in screen.text
    assert all(len(button.callback_data.encode()) <= 64 for button in _buttons(screen))


def test_stage_transition_retry_and_path_return_have_contextual_actions():
    transition = render_class_trial(
        _view(
            kind="ready",
            status="ready",
            stage=3,
            completed=(1, 2),
            context="circle",
        )
    )
    assert "Guardar e Revidar" in transition.text
    assert [button.text for button in _buttons(transition)] == [
        "⚔️ Lutar",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]

    failed = render_class_trial(
        _view(
            kind="between_attempts",
            status="ready",
            stage=2,
            completed=(1,),
            context="circle",
            retry=True,
        )
    )
    assert "Caiu no Círculo" in failed.text
    assert [button.text for button in _buttons(failed)] == [
        "⚔️ Lutar Novamente",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]
    stalled = render_class_trial(
        replace(
            _view(kind="ready", status="ready", stage=2, context="circle", retry=True),
            stalled=True,
        )
    )
    assert "Círculo Estagnado" in stalled.text and "Quebra-Postura" in stalled.text
    assert not any(word in failed.text for word in ("XP", "Coroas", "Vigor", "Saque"))

    refuge = render_class_trial(
        _view(
            kind="between_attempts",
            status="ready",
            stage=2,
            completed=(1,),
            context="refuge",
        )
    )
    assert [button.text for button in _buttons(refuge)] == [
        "⚔️ Lutar",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]


def test_tecelao_hud_supports_three_targets_passives_and_single_commit_aoe():
    art_ids = tuple(TECELAO_ART_IDS.values())[:3]
    definition = tecelao_stage_definition(2, allowed_art_ids=art_ids)
    combat = start_combat(create_tecelao_trial_combat(_player("tecelao"), definition))
    view = _view(
        character_class="tecelao",
        kind="active",
        status="active",
        stage=2,
        active=True,
    )
    screen = render_trial_combat(view, combat)
    assert "Ruptura da Trama" in screen.text
    assert len(class_trial_target_ids(combat, "attack")) == 3
    assert "Consumível" not in screen.text

    action_ids = class_trial_action_ids(combat)
    attack_index = action_ids.index("attack")
    targets = render_trial_targets(view, combat, attack_index)
    target_buttons = _buttons(targets)[:-1]
    assert [button.text for button in target_buttons] == [f"👻 Eco Menor ({n})" for n in (1, 2, 3)]
    target_names = ("Eco Menor",)
    assert all(name in targets.text for name in target_names)
    for index, button in enumerate(target_buttons):
        assert len(button.callback_data.encode()) <= 64
        callback = ClassTrialActionCallback.unpack(button.callback_data)
        assert callback.attempt_id == view.attempt_id
        assert callback.combat_version == combat.version
        assert callback.action_index == attack_index
        assert callback.target_index == index

    rupture = TECELAO_ART_IDS["ruptura_da_trama"]
    aoe_button = next(
        button
        for button in _buttons(screen)
        if ClassTrialActionCallback.unpack(button.callback_data).action_index
        == action_ids.index(rupture)
    )
    aoe_callback = ClassTrialActionCallback.unpack(aoe_button.callback_data)
    assert aoe_callback.target == "x"
    assert class_trial_target_ids(combat, rupture) == ()


def test_luminar_hud_and_target_selection_include_only_live_friendly_targets():
    art_ids = (
        LUMINAR_ART_IDS["fulgor"],
        LUMINAR_ART_IDS["renovacao"],
        LUMINAR_ART_IDS["egide_solar"],
    )
    definition = luminar_stage_definition(1, allowed_art_ids=art_ids)
    combat = start_combat(create_luminar_trial_combat(_player("luminar"), definition))
    combat.fighters[LUMINAR_ALLY_ENTITY_ID].hp = D(20)
    combat.fighters[LUMINAR_ALLY_ENTITY_ID].barrier = D(45)
    combat.fighters[LUMINAR_ALLY_ENTITY_ID].barrier_remaining = 2
    view = _view(
        character_class="luminar",
        kind="active",
        status="active",
        active=True,
    )
    screen = render_trial_combat(view, combat)
    assert "✨ <b>Eco Aliado</b>" in screen.text
    assert "20/74" in screen.text
    assert "🔰 45 (2)" in screen.text  # barreira no formato curto do Desbravar
    assert "Atq" not in screen.text and "Consumível" not in screen.text

    assert set(class_trial_target_ids(combat, LUMINAR_ART_IDS["renovacao"])) == {
        "player",
        LUMINAR_ALLY_ENTITY_ID,
    }
    action_ids = class_trial_action_ids(combat)
    healing_index = action_ids.index(LUMINAR_ART_IDS["renovacao"])
    targets = render_trial_targets(view, combat, healing_index)
    assert "Eco Aliado" in targets.text
    assert "Aster" in targets.text
    assert [button.text for button in _buttons(targets)[:-1]] == ["✨ Aster", "✨ Eco Aliado"]
    assert all(len(button.callback_data.encode()) <= 64 for button in _buttons(targets))


def test_prepared_action_is_visible_and_trial_actions_are_only_equipped_arts():
    from asterion.domain.arts import ORACULO_ART_IDS

    equipped = (ORACULO_ART_IDS["vislumbre"],)
    definition = oraculo_stage_definition(2, allowed_art_ids=equipped)
    combat = start_combat(create_oraculo_trial_combat(_player("oraculo"), definition))
    hostile = definition.entities[0].entity_id
    prepared_id = next(
        key for key, action in combat.enemy_actions.items() if action.prepared
    )
    combat = replace(
        combat,
        prepared_action=prepared_id,
        prepared_source=hostile,
        prepared_target="player",
        prepared_action_instance_id="prepared-instance-1",
    )
    view = _view(
        character_class="oraculo",
        kind="active",
        status="active",
        stage=2,
        active=True,
    )
    screen = render_trial_combat(view, combat)
    # Estado preparado visível, sem expor o nome da Arte.
    assert "☄️ <b>Eco da Antevisão</b> prepara um golpe pesado." in screen.text
    assert "Impacto Anunciado" not in screen.text
    assert set(class_trial_action_ids(combat)) == {
        "attack",
        "defend",
        equipped[0],
    }
    assert "Consumível" not in screen.text


async def _seed_trial(database, actor: int):
    _, sessions = database
    character_id = uuid4()
    stats = resolve_combat_stats("sentinela", 10, "remanescente")
    async with sessions.begin() as session:
        session.add(Account(telegram_id=actor))
        session.add(
            Character(
                id=character_id,
                telegram_id=actor,
                server_id="ocaso",
                name="Heroa",
                race="remanescente",
                character_class="sentinela",
                stage="menu:ready",
                ruleset_version="gdd-1.4.7-baseline-1.0",
                level=10,
                xp=0,
                hp=stats.hp,
                max_hp=stats.hp,
                vigor=37,
                max_vigor=100,
                crowns=23,
            )
        )
        session.add(
            WorldState(character_id=character_id, region=REGION, location=REFUGE)
        )
    return character_id, ClassTrialService(sessions, "ocaso")


@pytest.fixture
def telegram():
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    return bot


async def test_dispatch_start_menu_stale_callback_and_reconnect_keep_same_attempt(
    database, telegram
):
    actor = 982731
    _character_id, service = await _seed_trial(database, actor)
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(
        path_router(PathSelectionService(database[1], "ocaso"), service, {})
    )
    dispatcher.include_router(class_trial_router(service, {}))
    dispatcher.include_router(
        creation_router(CreationService(database[1], "ocaso"), {}, class_trials=service)
    )
    dispatcher.include_router(
        world_router(WorldService(database[1], "ocaso"), {}, class_trials=service)
    )

    available = await service.resume(actor)
    await dispatcher.feed_raw_update(
        telegram, callback_update("character:path", update_id=1, actor=actor)
    )
    shown = telegram.session.make_request.call_args.args[1].text
    assert "Provações de Classe" in shown and "três consumíveis" in shown

    begin = ClassTrialPageCallback.for_action("begin", available.state_version).pack()
    await dispatcher.feed_raw_update(
        telegram, callback_update(begin, update_id=2, actor=actor)
    )
    ready = await service.resume(actor)
    begin_screen = telegram.session.make_request.call_args.args[1]
    assert [
        button.text
        for row in begin_screen.reply_markup.inline_keyboard
        for button in row
    ] == ["⚔️ Lutar", "↩️ Retornar", "🏠 Menu Principal"]

    start = ClassTrialPageCallback.for_action("start", ready.state_version).pack()
    await dispatcher.feed_raw_update(
        telegram, callback_update(start, update_id=3, actor=actor)
    )
    active = await service.resume(actor)
    combat = await service.combat(actor, active.attempt_id)
    assert active.kind == "active" and combat is not None
    attempt_id = active.attempt_id
    initial_screen = render_trial_combat(active, combat)

    await dispatcher.feed_raw_update(
        telegram, message_update("/start", update_id=4, actor=actor)
    )
    assert telegram.session.make_request.call_args.args[1].text == initial_screen.text
    menu_update = message_update("/menu", update_id=5, actor=actor)
    menu_update["message"]["entities"] = [
        {"type": "bot_command", "offset": 0, "length": 5}
    ]
    await dispatcher.feed_raw_update(telegram, menu_update)
    assert telegram.session.make_request.call_args.args[1].text == initial_screen.text

    attack = next(
        button
        for button in _buttons(initial_screen)
        if button.text == "⚔️ Atacar"
    )
    stale = ClassTrialActionCallback.unpack(attack.callback_data)
    assert stale.attempt_id == attempt_id
    await dispatcher.feed_raw_update(
        telegram, callback_update(attack.callback_data, update_id=6, actor=actor)
    )
    after = await service.resume(actor)
    assert after.kind == "active" and after.attempt_id == attempt_id
    after_combat = await service.combat(actor, attempt_id)
    assert after_combat.version > combat.version

    await dispatcher.feed_raw_update(
        telegram, callback_update(attack.callback_data, update_id=7, actor=actor)
    )
    after_stale = await service.combat(actor, attempt_id)
    assert after_stale.version == after_combat.version
    methods = [call.args[1] for call in telegram.session.make_request.call_args_list]
    assert any(
        getattr(method, "text", None) == "A Provação foi atualizada."
        for method in methods
    )
    assert "Turno 2" in telegram.session.make_request.call_args.args[1].text


async def test_failed_attempt_is_rebuilt_as_retry_and_reuses_same_stage(database, telegram):
    actor = 982732
    character_id, service = await _seed_trial(database, actor)
    initial = await service.resume(actor)
    begun = await service.begin(actor, initial.state_version)
    active = await service.start_attempt(actor, begun.state_version)
    attempt_id = active.attempt_id

    async with service.sessions.begin() as session:
        activity = await session.get(GameActivity, attempt_id)
        state = await session.get(ClassTrialState, character_id)
        activity.status = "failed"
        state.status = "ready"
        state.current_attempt_id = None
        state.attempt_state = None
        state.context = "circle"
        state.state_version += 1

    failed = await service.resume(actor)
    assert failed.current_stage == 1
    assert failed.completed_stages == ()
    assert failed.retry_available
    retry_screen = render_class_trial(failed)
    assert "Caiu no Círculo" in retry_screen.text
    assert [button.text for button in _buttons(retry_screen)] == [
        "⚔️ Lutar Novamente",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]

    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(class_trial_router(service, {}))
    retry_callback = ClassTrialPageCallback.for_action(
        "retry", failed.state_version
    ).pack()
    await dispatcher.feed_raw_update(
        telegram, callback_update(retry_callback, update_id=12, actor=actor)
    )
    retried = await service.resume(actor)
    assert retried.kind == "active"
    assert retried.current_stage == 1
    assert retried.attempt_id != attempt_id


async def test_start_without_required_art_shows_missing_arts(database, telegram):
    actor = 982733
    character_id, service = await _seed_trial(database, actor)
    begun = await service.begin(actor, 0)
    # A Etapa II da Sentinela exige Quebra-Postura, que este personagem não equipou.
    async with service.sessions.begin() as session:
        state = await session.get(ClassTrialState, character_id)
        state.current_stage = 2
        state.completed_stages = [1]
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(class_trial_router(service, {}))
    start = ClassTrialPageCallback.for_action("start", begun.state_version).pack()
    await dispatcher.feed_raw_update(
        telegram, callback_update(start, update_id=20, actor=actor)
    )
    shown = telegram.session.make_request.call_args.args[1]
    assert "Provação de Classe" in shown.text and "habilidades específicas" in shown.text
    assert (await service.resume(actor)).attempt_id is None

    equip = ClassTrialPageCallback.for_action("equip", begun.state_version).pack()
    await dispatcher.feed_raw_update(
        telegram, callback_update(equip, update_id=21, actor=actor)
    )
    shown = telegram.session.make_request.call_args.args[1]
    assert "arma da sua Classe" in shown.text


async def test_update_arts_button_equips_the_trial_arts(database, telegram):
    actor = 982734
    character_id, service = await _seed_trial(database, actor)
    begun = await service.begin(actor, 0)
    async with service.sessions.begin() as session:
        character = await session.get(Character, character_id)
        character.character_class = "tecelao"
        state = await session.get(ClassTrialState, character_id)
        state.character_class = "tecelao"
        state.trial_id = "trial.tecelao.fios"
        state.current_stage = 2
        state.completed_stages = [1]
        state.stage_definition = None
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(class_trial_router(service, {}))
    equip = ClassTrialPageCallback.for_action("equip", begun.state_version).pack()
    await dispatcher.feed_raw_update(
        telegram, callback_update(equip, update_id=22, actor=actor)
    )
    shown = telegram.session.make_request.call_args.args[1]
    assert "Atualizar Artes" not in shown.text and "<i>" in shown.text
    equipped = await service.equipped_arts(actor)
    assert set(arts_to_equip("tecelao", ())) <= set(equipped)


def test_area_art_history_lists_every_target():
    names = ("chama_tecida", "ruptura_da_trama", "veu_entrelacado")
    arts = tuple(TECELAO_ART_IDS[name] for name in names)
    definition = tecelao_stage_definition(2, allowed_art_ids=arts)
    player = _player("tecelao")
    combat = start_combat(create_tecelao_trial_combat(player, definition))
    after = act(combat, TECELAO_ART_IDS["ruptura_da_trama"])
    view = _view(character_class="tecelao", kind="active", status="active", active=True)
    text = render_trial_combat(replace(view, current_stage=2), after).text
    history = text.split("Histórico")[1]
    for number in (1, 2, 3):
        assert f"em Eco Menor ({number})" in history


def test_echo_art_is_fixed_for_the_whole_fight():
    from asterion.bot.asset_catalog import build_asset_images

    images = build_asset_images(())
    for character_class in CLASS_STAGES:
        for stage in (1, 2, 3):
            assert f"class_trial_echo.{character_class}.{stage}" in images

    definition = tecelao_stage_definition(1)
    combat = start_combat(create_tecelao_trial_combat(_player("tecelao"), definition))
    view = _view(character_class="tecelao", kind="active", status="active", active=True)
    first = render_trial_combat(view, combat)
    later = render_trial_combat(replace(view, combat_version=9), combat)
    assert first.image_key == "class_trial_echo.tecelao.1"
    assert first.media_seed == later.media_seed == f"encounter:{view.encounter_id}"


async def test_consumable_can_be_used_during_a_trial(database, telegram):
    actor = 982735
    character_id, service = await _seed_trial(database, actor)
    begun = await service.begin(actor, 0)
    async with service.sessions.begin() as session:
        session.add(
            ConsumableStack(
                character_id=character_id, consumable_id="consumable.heal", quantity=5
            )
        )
    started = await service.start_attempt(actor, begun.state_version)
    combat = await service.combat(actor, started.attempt_id)
    await service.action(actor, started.attempt_id, combat.version, "attack")
    combat = await service.combat(actor, started.attempt_id)
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(class_trial_router(service, {}))
    assert "🧪 Consumível" in [
        button.text
        for row in render_trial_combat(
            await service.resume(actor),
            combat,
            await trial_consumable_fields(service, actor, combat),
        ).keyboard.inline_keyboard
        for button in row
    ]
    use = CombatConsumableFlowCallback.for_step(
        started.attempt_id, combat.version, "i", item_id="consumable.heal"
    ).pack()
    await dispatcher.feed_raw_update(telegram, callback_update(use, update_id=30, actor=actor))
    after = await service.combat(actor, started.attempt_id)
    assert after.consumable_uses == 1
    _, stock = await service.consumables(actor, after)
    assert dict(stock)["consumable.heal"] == 4


def test_tecelao_first_stage_ends_when_the_principal_falls():
    arts = (TECELAO_ART_IDS["chama_tecida"],)
    definition = tecelao_stage_definition(1, allowed_art_ids=arts)
    combat = start_combat(create_tecelao_trial_combat(_player("tecelao"), definition))
    principal = definition.entities[0].entity_id
    next(f for f in combat.fighters.values() if f.id == principal).hp = Decimal(1)
    after = act(combat, TECELAO_ART_IDS["chama_tecida"], target_id=principal)
    assert after.result == "victory"


def _level_ten_weaver() -> Fighter:
    stats = resolve_combat_stats("tecelao", 10, "remanescente")
    return Fighter(
        "player", "Aster", 10, stats, D(stats.hp), race="remanescente", character_class="tecelao"
    )


def test_trial_history_shows_trama_like_desbravar():
    arts = (TECELAO_ART_IDS["chama_tecida"], TECELAO_ART_IDS["fio_cortante"])
    definition = tecelao_stage_definition(1, allowed_art_ids=arts)
    combat = start_combat(create_tecelao_trial_combat(_level_ten_weaver(), definition))
    target = definition.entities[0].entity_id
    first = act(combat, arts[0], target_id=target)
    lines = history_lines(first, "player")
    assert any("recebeu <b>Trama</b> (2)." in line for line in lines), lines
    second = act(first, arts[1], target_id=target)
    assert not any("Trama" in line for line in history_lines(second, "player"))
