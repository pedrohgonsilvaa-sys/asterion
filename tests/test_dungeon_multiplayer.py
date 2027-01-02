from dataclasses import replace
from decimal import Decimal
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import func, select

from asterion.application.dungeons import DUNGEON_FAMILIES, DungeonService
from asterion.application.road import REGION, RUINS
from asterion.bot.combat_ui import DungeonCombatCallback
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.dungeon_ui import render_dungeons
from asterion.domain.balance import HARD_DUNGEON_SOLO, dungeon_scale
from asterion.domain.combat import active_player_key
from asterion.domain.dungeons import FIRST_CLEAR_SUFFIX, rarity_with_pity
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import PlayerCombatantSpec
from asterion.domain.tdo_crypt import create_crypt_combat
from asterion.domain.tdo_galleries import (
    GALLERIES_FAMILY_ID,
    create_galleries_combat,
    gallery_encounter_specs,
)
from asterion.domain.vigor import vigor_xp
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Account,
    Character,
    CombatRecord,
    DungeonInvite,
    DungeonLobby,
    DungeonLobbyMember,
    DungeonPityState,
    DungeonRun,
    DungeonRunMember,
    GameActivity,
    RewardComponent,
    RewardEvent,
    Unlock,
    WorldState,
)
from tests.helpers.belt import belted
from tests.test_creation_ui import callback_update

D = Decimal


async def _seed_party(database, actors, *, family_id="dungeon.tdo.cripta_ocaso"):
    _engine, sessions = database
    location = RUINS if family_id == GALLERIES_FAMILY_ID else "Charneca da Fuligem"
    character_ids = [uuid4() for _ in actors]
    async with sessions.begin() as session:
        for index, (actor, character_id) in enumerate(
            zip(actors, character_ids, strict=True), start=1
        ):
            session.add(Account(telegram_id=actor))
            session.add(
                Character(
                    id=character_id,
                    telegram_id=actor,
                    server_id="ocaso",
                    name=f"Hero{chr(96 + index)}",
                    race="remanescente",
                    character_class="sentinela",
                    stage="menu:ready",
                    ruleset_version="gdd-1.4.7-baseline-1.0",
                    level=8 if family_id == GALLERIES_FAMILY_ID else 4,
                    xp=0,
                    hp=D(702),
                    max_hp=D(702),
                    vigor=100,
                    max_vigor=100,
                    crowns=0,
                )
            )
            session.add(
                WorldState(character_id=character_id, region=REGION, location=location)
            )
            session.add(Unlock(character_id=character_id, unlock_id=family_id))
    return sessions, character_ids


async def _form_matchmade_party(service, actors, family_id):
    """Masmorras v1.0 §4: convite, ✅ Confirmar de cada membro, entrada direta."""
    lobby = await service.prepare_group(actors[0], family_id)
    assert lobby is not None and lobby.kind == "lobby"
    for index, actor in enumerate(actors[1:], start=2):
        sent = await service.invite_by_name(
            actors[0], lobby.lobby_id, lobby.lobby_version, f"Hero{chr(96 + index)}"
        )
        assert sent.reason.startswith("invited:")
        pending = await service.pending_invite(actor)
        lobby = await service.respond_invite(actor, pending.invite_id, accept=True)
        assert lobby.kind == "lobby"
    latest = lobby
    for actor in actors:
        latest = await service.confirm_entry(actor, lobby.lobby_id, latest.lobby_version)
    assert latest is not None and latest.run_id is not None
    return latest


@pytest.mark.asyncio
@pytest.mark.parametrize("group_size", (2, 3, 4))
async def test_group_lobby_forms_one_shared_run_and_one_shared_combat(
    database, group_size
):
    actors = tuple(781000 + index for index in range(group_size))
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    ready = await _form_matchmade_party(service, actors, "dungeon.tdo.cripta_ocaso")

    async with sessions() as session:
        run = await session.get(DungeonRun, ready.run_id)
        members = (
            await session.scalars(
                select(DungeonRunMember)
                .where(DungeonRunMember.run_id == ready.run_id)
                .order_by(DungeonRunMember.position)
            )
        ).all()
        active_shells = await session.scalar(
            select(func.count(GameActivity.id)).where(
                GameActivity.character_id.in_(character_ids),
                GameActivity.status == "active",
            )
        )
        assert run.initial_group_size == group_size
        assert len(members) == group_size
        assert active_shells == group_size
        assert all(member.vigor_short is False for member in members)

    first = await service.begin_encounter(actors[0], ready.run_id, ready.state_version)
    assert first is not None and first.kind == "combat"
    assert len([key for key in first.combat.fighters if key.startswith("member_")]) == group_size
    resumed = [await service.resume(actor) for actor in actors]
    assert all(view is not None and view.kind == "combat" for view in resumed)
    assert {view.combat.id for view in resumed} == {first.combat.id}
    assert {view.encounter_id for view in resumed} == {first.encounter_id}

    active_key = active_player_key(first.combat)
    assert active_key is not None and active_key.startswith("member_")
    active_position = int(active_key.removeprefix("member_"))
    actor_by_position = {position: actor for position, actor in enumerate(actors, start=1)}
    active_actor = actor_by_position[active_position]
    other_actor = next(actor for actor in actors if actor != active_actor)
    wrong_view = resumed[actors.index(other_actor)]
    rejected = await service.action(
        other_actor,
        first.run_id,
        wrong_view.activity_id,
        first.combat.version,
        "attack",
        "enemy",
    )
    assert rejected is not None and rejected.combat.version == first.combat.version

    active_view = resumed[active_position - 1]
    advanced = await service.action(
        active_actor,
        first.run_id,
        active_view.activity_id,
        first.combat.version,
        "attack",
        "enemy",
    )
    assert advanced is not None and advanced.combat.version == first.combat.version + 1


@pytest.mark.asyncio
async def test_group_lobby_last_confirmation_enters_and_consumes_vigor(database):
    actors = (781010, 781011)
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    lobby = await service.prepare_group(actors[0], "dungeon.tdo.cripta_ocaso")
    alone = await service.confirm_entry(actors[0], lobby.lobby_id, lobby.lobby_version)
    assert alone.kind == "lobby" and alone.run_id is None
    invite = await service.invite_by_name(
        actors[0], lobby.lobby_id, alone.lobby_version, "Herob"
    )
    assert invite.reason == "invited:Herob"
    pending = await service.pending_invite(actors[1])
    accepted = await service.respond_invite(actors[1], pending.invite_id, accept=True)
    assert accepted.kind == "lobby"
    assert all(member[5] == "joined" for member in accepted.party_members)
    waiting = await service.confirm_entry(actors[0], lobby.lobby_id, accepted.lobby_version)
    assert waiting.kind == "lobby" and waiting.run_id is None
    assert [member[5] for member in waiting.party_members] == ["confirmed", "joined"]
    async with sessions() as session:
        characters = (
            await session.scalars(select(Character).where(Character.id.in_(character_ids)))
        ).all()
        assert sorted(character.vigor for character in characters) == [100, 100]
    entered = await service.confirm_entry(actors[1], lobby.lobby_id, waiting.lobby_version)
    assert entered.run_id is not None and entered.kind in {"ready", "combat"}
    async with sessions() as session:
        characters = (
            await session.scalars(select(Character).where(Character.id.in_(character_ids)))
        ).all()
        assert sorted(character.vigor for character in characters) == [99, 99]
        lobby_row = await session.get(DungeonLobby, lobby.lobby_id)
        assert lobby_row.status == "started" and lobby_row.run_id == entered.run_id


@pytest.mark.asyncio
async def test_invitation_rechecks_eligibility_before_acceptance(database):
    actors = (781012, 781013)
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    lobby = await service.prepare_group(actors[0], "dungeon.tdo.cripta_ocaso")
    invited = await service.invite_by_name(
        actors[0], lobby.lobby_id, lobby.lobby_version, "Herob"
    )
    assert invited.reason == "invited:Herob"
    pending = await service.pending_invite(actors[1])

    async with sessions.begin() as session:
        unlock = await session.scalar(
            select(Unlock).where(
                Unlock.character_id == character_ids[1],
                Unlock.unlock_id == "dungeon.tdo.cripta_ocaso",
            )
        )
        await session.delete(unlock)

    response = await service.respond_invite(actors[1], pending.invite_id, accept=True)
    assert response.kind == "invite" and response.reason == "discovery"
    async with sessions() as session:
        invitation = await session.get(DungeonInvite, pending.invite_id)
        member = await session.scalar(
            select(DungeonLobbyMember).where(
                DungeonLobbyMember.lobby_id == lobby.lobby_id,
                DungeonLobbyMember.character_id == character_ids[1],
            )
        )
        characters = (
            await session.scalars(
                select(Character).where(Character.id.in_(character_ids))
            )
        ).all()
        assert invitation.status == "expired"
        assert member is None
        assert all(character.vigor == 100 for character in characters)


@pytest.mark.asyncio
async def test_member_entry_and_exit_reset_lobby_confirmations(database):
    actors = (781014, 781015, 781016)
    sessions, _character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    lobby = await service.prepare_group(actors[0], "dungeon.tdo.cripta_ocaso")
    sent = await service.invite_by_name(actors[0], lobby.lobby_id, lobby.lobby_version, "Herob")
    pending = await service.pending_invite(actors[1])
    joined = await service.respond_invite(actors[1], pending.invite_id, accept=True)
    confirmed = await service.confirm_entry(actors[0], lobby.lobby_id, joined.lobby_version)
    assert [member[5] for member in confirmed.party_members] == ["confirmed", "joined"]

    sent = await service.invite_by_name(
        actors[0], lobby.lobby_id, confirmed.lobby_version, "Heroc"
    )
    assert sent.reason == "invited:Heroc"
    pending = await service.pending_invite(actors[2])
    third = await service.respond_invite(actors[2], pending.invite_id, accept=True)
    assert [member[5] for member in third.party_members] == ["joined"] * 3

    again = await service.confirm_entry(actors[0], lobby.lobby_id, third.lobby_version)
    left = await service.leave_lobby(actors[2], lobby.lobby_id, again.lobby_version)
    assert left.kind == "cancelled"
    remaining = await service.resume(actors[0])
    assert remaining.kind == "lobby"
    assert [member[5] for member in remaining.party_members] == ["joined", "joined"]
    assert await service.resume(actors[2]) is None


def test_gallery_has_five_canonical_encounters_and_group_scaled_boss():
    assert len(gallery_encounter_specs(1, 1, 9)) == 1
    assert len(gallery_encounter_specs(2, 1, 9)) == 2
    assert len(gallery_encounter_specs(3, 1, 9)) == 1
    conductors = gallery_encounter_specs(4, 1, 9)
    assert [spec.creature.creature_id for spec in conductors] == [
        "preceptor_rachado",
        "condutor_guarda",
        "condutor_guarda",
    ]
    assert all(
        not spec.variant
        for ordinal in range(1, 6)
        for spec in gallery_encounter_specs(ordinal, 1, 9)
    )

    solo = create_galleries_combat(
        uuid4(),
        name="Solo",
        character_class="sentinela",
        race="remanescente",
        hp=D(702),
        level=8,
        reference_level=9,
        equipment=EquipmentConfigurationSnapshot(0),
        active_art_ids=(),
        ordinal=5,
        run_seed="gallery-group-scaling",
        initial_group_size=1,
    )
    four = create_galleries_combat(
        uuid4(),
        name="Party",
        character_class="sentinela",
        race="remanescente",
        hp=D(702),
        level=8,
        reference_level=9,
        equipment=EquipmentConfigurationSnapshot(0),
        active_art_ids=(),
        ordinal=5,
        run_seed="gallery-group-scaling",
        initial_group_size=4,
    )
    solo_boss = solo.fighters["enemy"]
    group_boss = four.fighters["enemy"]
    # Escala de Grupo comum (3,34 e 2,20) vezes a da Masmorra, de 1 para 4 jogadores.
    one, party_of_four = dungeon_scale(1, boss=True), dungeon_scale(4, boss=True)
    hp_ratio = 3.34 * float(party_of_four.hp / (one.hp * HARD_DUNGEON_SOLO[0]))
    attack_ratio = 2.20 * float(party_of_four.attack / (one.attack * HARD_DUNGEON_SOLO[1]))
    assert float(group_boss.stats.hp / solo_boss.stats.hp) == pytest.approx(hp_ratio, rel=0.02)
    assert float(group_boss.stats.attack / solo_boss.stats.attack) == pytest.approx(
        attack_ratio, rel=0.07
    )


@pytest.mark.parametrize("ordinal", range(1, 6))
def test_crypt_encounters_use_one_shared_multiplayer_combat(ordinal):
    equipment = EquipmentConfigurationSnapshot(0)
    party = tuple(
        PlayerCombatantSpec(
            f"member_{position}",
            f"character-{position}",
            f"Hero{chr(96 + position)}",
            "sentinela",
            "remanescente",
            8,
            D(702),
            equipment,
            (),
        )
        for position in range(1, 5)
    )
    combat = create_crypt_combat(
        uuid4(),
        name="Heroa",
        character_class="sentinela",
        race="remanescente",
        hp=D(702),
        level=8,
        equipment=equipment,
        active_art_ids=(),
        ordinal=ordinal,
        run_seed=f"crypt-party-{ordinal}",
        initial_group_size=4,
        party=party,
    )
    assert combat.party_mode
    assert all(f"member_{position}" in combat.fighters for position in range(1, 5))
    assert combat.configuration_snapshot["dungeon"]["initial_group_size"] == 4
    assert combat.variant is None
    if ordinal == 4:
        assert all(
            not combat.fighters[f"tomb_{index}"].takes_turn for index in range(1, 4)
        )
        assert len(combat.stat_auras) == 1
    if ordinal == 5:
        assert combat.pressure_start_opportunity == 12
        assert combat.pressure_cap == 5


@pytest.mark.asyncio
async def test_brazier_revives_every_member_and_abandon_is_individual(database):
    actors = (781020, 781021)
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    ready = await _form_matchmade_party(service, actors, "dungeon.tdo.cripta_ocaso")

    async with sessions.begin() as session:
        run = await session.get(DungeonRun, ready.run_id)
        run.has_brazier = True
        run.current_encounter_ordinal = 4
        run.progress = {**run.progress, "awaiting_brazier": True}
        members = (
            await session.scalars(
                select(DungeonRunMember)
                .where(DungeonRunMember.run_id == ready.run_id)
                .order_by(DungeonRunMember.position)
            )
        ).all()
        member = members[-1]
        member.status = "defeated"
        member.hp = D(0)
        character = await session.get(Character, member.character_id)
        character.hp = D(0)
    # Só o líder decide o Braseiro.
    ignored = await service.activate_brazier(actors[1], ready.run_id, ready.state_version)
    assert ignored.kind == "brazier" and ignored.run_leader is False
    brazier = await service.activate_brazier(actors[0], ready.run_id, ready.state_version)
    assert brazier.kind in {"ready", "combat"} and brazier.run_leader is True
    async with sessions() as session:
        members = (
            await session.scalars(
                select(DungeonRunMember).where(DungeonRunMember.run_id == ready.run_id)
            )
        ).all()
        characters = (
            await session.scalars(select(Character).where(Character.id.in_(character_ids)))
        ).all()
        assert all(member.status == "active" and member.hp == member.max_hp for member in members)
        assert all(character.hp == character.max_hp for character in characters)

    # Líder sai sozinho: a run continua e a liderança passa ao próximo ativo.
    left = await service.abandon(actors[0], ready.run_id, brazier.state_version)
    assert left.kind == "left" and left.run_id is None
    assert await service.resume(actors[0]) is None
    successor = await service.resume(actors[1])
    # A run segue com quem ficou; quem saiu deixa de ser membro ativo.
    assert successor.kind in {"ready", "combat"}
    async with sessions() as session:
        rows = (
            await session.scalars(
                select(DungeonRunMember).where(DungeonRunMember.run_id == ready.run_id)
            )
        ).all()
        assert sorted(row.status for row in rows) == ["active", "left"]
    failed = await service.abandon(actors[1], ready.run_id, successor.state_version)
    assert failed.kind == "failed"
    async with sessions() as session:
        run = await session.get(DungeonRun, ready.run_id)
        members = (
            await session.scalars(
                select(DungeonRunMember).where(DungeonRunMember.run_id == ready.run_id)
            )
        ).all()
        characters = (
            await session.scalars(select(Character).where(Character.id.in_(character_ids)))
        ).all()
        assert run.status == "failed"
        assert "abandon_votes" not in run.progress
        assert all(member.status == "left" for member in members)
        # Masmorras v1.0 §5: abandono não devolve o Vigor da entrada.
        assert all(member.vigor_short is False for member in members)
        assert all(character.vigor == 99 for character in characters)


@pytest.mark.asyncio
async def test_brazier_pass_continues_without_healing(database):
    actors = (781022, 781023)
    sessions, _character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    ready = await _form_matchmade_party(service, actors, "dungeon.tdo.cripta_ocaso")
    async with sessions.begin() as session:
        run = await session.get(DungeonRun, ready.run_id)
        run.has_brazier = True
        run.current_encounter_ordinal = 4
        run.progress = {**run.progress, "awaiting_brazier": True}
        member = await session.scalar(
            select(DungeonRunMember).where(
                DungeonRunMember.run_id == ready.run_id, DungeonRunMember.position == 1
            )
        )
        member.hp = D(10)
    ignored = await service.pass_brazier(actors[1], ready.run_id, ready.state_version)
    assert ignored.kind == "brazier"
    passed = await service.pass_brazier(actors[0], ready.run_id, ready.state_version)
    assert passed.kind in {"ready", "combat"}
    async with sessions() as session:
        run = await session.get(DungeonRun, ready.run_id)
        member = await session.scalar(
            select(DungeonRunMember).where(
                DungeonRunMember.run_id == ready.run_id, DungeonRunMember.position == 1
            )
        )
        assert run.brazier_activated is False
        assert run.progress["awaiting_brazier"] is False
        assert member.hp == D(10)


async def _force_party_wipe(sessions, run_id, fight):
    async with sessions.begin() as session:
        record = await session.get(CombatRecord, fight.encounter_id)
        state = decode(record.snapshot, record.id, fight.combat.ruleset, fight.combat.version)
        enemy = state.fighters["enemy"]
        enemy.stats = replace(enemy.stats, hp=D(100000), attack=D(100000))
        enemy.hp = enemy.stats.hp
        for key in ("member_1", "member_2"):
            state.fighters[key].hp = D(1)
        record.snapshot = encode(state)


@pytest.mark.asyncio
async def test_individually_defeated_member_stays_without_actions_while_other_continues(database):
    actors = (781030, 781031)
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    ready = await _form_matchmade_party(service, actors, "dungeon.tdo.cripta_ocaso")
    fight = await service.begin_encounter(actors[0], ready.run_id, ready.state_version)
    await _force_party_wipe(sessions, ready.run_id, fight)

    views = [await service.resume(actor) for actor in actors]
    for _ in range(4):
        combat = next(view.combat for view in views if view is not None)
        active_key = active_player_key(combat)
        assert active_key is not None
        active_position = int(active_key.removeprefix("member_"))
        active_actor = actors[active_position - 1]
        active_view = views[active_position - 1]
        next_view = await service.action(
            active_actor,
            ready.run_id,
            active_view.activity_id,
            combat.version,
            "attack",
            "enemy",
        )
        views = [await service.resume(actor) for actor in actors]
        if any(view.member_status == "defeated" for view in views if view is not None):
            break
        assert next_view is not None

    defeated_position = next(
        index for index, view in enumerate(views) if view.member_status == "defeated"
    )
    defeated_actor = actors[defeated_position]
    defeated_view = views[defeated_position]
    assert defeated_view.kind == "combat"
    assert defeated_view.combat_actor_key is None
    rejected = await service.action(
        defeated_actor,
        ready.run_id,
        defeated_view.activity_id,
        defeated_view.combat.version,
        "attack",
        "enemy",
    )
    assert rejected is not None and rejected.kind == "stale"
    active_view = views[1 - defeated_position]
    assert active_view.combat.version == defeated_view.combat.version
    async with sessions() as session:
        members = (
            await session.scalars(
                select(DungeonRunMember)
                .where(DungeonRunMember.run_id == ready.run_id)
                .order_by(DungeonRunMember.position)
            )
        ).all()
        assert members[defeated_position].status == "defeated"
        assert members[1 - defeated_position].status == "active"


@pytest.mark.asyncio
@pytest.mark.parametrize("brazier_active", (False, True))
async def test_party_wipe_refunds_or_retries_as_a_unit(database, brazier_active):
    actors = (781040, 781041)
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    ready = await _form_matchmade_party(service, actors, "dungeon.tdo.cripta_ocaso")
    async with sessions.begin() as session:
        run = await session.get(DungeonRun, ready.run_id)
        run.has_brazier = brazier_active
        run.brazier_activated = brazier_active
        run.active_checkpoint_encounter = 1 if brazier_active else None
    fight = await service.begin_encounter(actors[0], ready.run_id, ready.state_version)
    await _force_party_wipe(sessions, ready.run_id, fight)

    views = [await service.resume(actor) for actor in actors]
    result = None
    for _ in range(8):
        combat = next(view.combat for view in views if view is not None)
        active_key = active_player_key(combat)
        assert active_key is not None
        active_position = int(active_key.removeprefix("member_"))
        active_actor = actors[active_position - 1]
        active_view = views[active_position - 1]
        result = await service.action(
            active_actor,
            ready.run_id,
            active_view.activity_id,
            combat.version,
            "attack",
            "enemy",
        )
        if result.kind in {"failed", "ready", "retry"}:
            break
        views = [await service.resume(actor) for actor in actors]

    assert result is not None
    async with sessions() as session:
        run = await session.get(DungeonRun, ready.run_id)
        members = (
            await session.scalars(
                select(DungeonRunMember)
                .where(DungeonRunMember.run_id == ready.run_id)
                .order_by(DungeonRunMember.position)
            )
        ).all()
        characters = (
            await session.scalars(select(Character).where(Character.id.in_(character_ids)))
        ).all()
        if brazier_active:
            assert run.status == "active"
            assert result.kind == "retry"
            assert run.progress["retry_available"] is True
            assert all(
                member.status == "active" and member.hp == member.max_hp
                for member in members
            )
            assert all(member.vigor_short is False for member in members)
        else:
            assert run.status == "failed"
            assert result.kind == "failed"
            assert all(member.status == "left" for member in members)
            # Masmorras v1.0 §5: derrota não devolve o Vigor da entrada.
            assert all(character.vigor == 99 for character in characters)
    if brazier_active:
        retried = await service.retry(actors[0], ready.run_id, result.state_version)
        assert retried.kind in {"ready", "combat"}
        assert retried.run_id == ready.run_id


@pytest.mark.asyncio
async def test_group_galleries_attack_callback_routes_to_shared_combat(database):
    actors = (781050, 781051)
    sessions, _character_ids = await _seed_party(
        database, actors, family_id=GALLERIES_FAMILY_ID
    )
    service = DungeonService(sessions, "ocaso")
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(dungeon_router(service, {}))

    async def click(actor, callback, update_id):
        await dispatcher.feed_raw_update(
            bot,
            callback_update(callback, update_id=update_id, actor=actor),
        )

    # Masmorras v1.0 §4: o lobby se forma pelo serviço; a UI do lobby é a parte 3.
    await _form_matchmade_party(service, actors, GALLERIES_FAMILY_ID)
    ready = await service.resume(actors[0])
    assert ready.kind in {"ready", "combat"} and ready.run_id is not None
    assert ready.vigor == 99
    # O combate começa sozinho; um callback dungeon:e:* antigo só retoma o estado.
    old_enter = f"dungeon:e:{ready.run_id.hex}:{ready.state_version}"
    await click(actors[0], old_enter, 781057)
    fight = await service.resume(actors[0])
    assert fight.kind == "combat"
    actor_key = active_player_key(fight.combat)
    active_position = int(actor_key.removeprefix("member_"))
    active_actor = actors[active_position - 1]
    active_view = await service.resume(active_actor)
    attack = next(
        button
        for row in render_dungeons(active_view).keyboard.inline_keyboard
        for button in row
        if button.text == "⚔️ Atacar"
    )
    assert len(attack.callback_data.encode("utf-8")) <= 64
    callback = DungeonCombatCallback.unpack(attack.callback_data)
    assert callback.run == ready.run_id.hex[:16]
    assert callback.activity_id == active_view.activity_id

    await click(active_actor, attack.callback_data, 781058)

    resumed = await service.resume(active_actor)
    other = await service.resume(actors[1 - (active_position - 1)])
    assert resumed.kind == "combat" and other.kind == "combat"
    assert resumed.combat.id == other.combat.id == fight.combat.id
    assert resumed.combat.version == other.combat.version == fight.combat.version + 1


@pytest.mark.asyncio
async def test_group_settlement_has_individual_contribution_first_clear_and_pity(database):
    actors = (781060, 781061)
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    ready = await _form_matchmade_party(service, actors, "dungeon.tdo.cripta_ocaso")
    async with sessions.begin() as session:
        run = await session.get(DungeonRun, ready.run_id)
        members = (
            await session.scalars(
                select(DungeonRunMember)
                .where(DungeonRunMember.run_id == ready.run_id)
                .order_by(DungeonRunMember.position)
            )
        ).all()
        characters = (
            await session.scalars(
                select(Character)
                .where(Character.id.in_(character_ids))
                .order_by(Character.id)
            )
        ).all()
        members[0].contribution = {"points": "100", "actions": 4}
        members[1].contribution = {"points": "50", "actions": 2}
        run.progress = {
            **run.progress,
            "internal_rewards": [[4, "common"], [5, "uncommon"]],
        }
        first_clear = "dungeon.tdo.cripta_ocaso.first_clear.stable"
        session.add(Unlock(character_id=characters[0].id, unlock_id=first_clear))
        by_id = {character.id: character for character in characters}
        await service._settle_run(session, characters[0], run, members, by_id)
        saved_reward_lines = dict(run.progress["reward_lines_by_character"])
        await service._settle_run(session, characters[0], run, members, by_id)
        assert run.progress["reward_lines_by_character"] == saved_reward_lines

    async with sessions() as session:
        events = (
            await session.scalars(
                select(RewardEvent).where(
                    RewardEvent.character_id.in_(character_ids),
                    # Feitos da Masmorra pagam num evento próprio (Fase C1).
                    RewardEvent.source_id.not_like("achievement:%"),
                )
            )
        ).all()
        assert len(events) == 2
        assert len({event.source_id for event in events}) == 2
        components = (
            await session.scalars(
                select(RewardComponent).where(
                    RewardComponent.reward_event_id.in_([event.id for event in events]),
                    RewardComponent.kind == "xp",
                )
            )
        ).all()
        assert sorted(component.payload["participation_factor"] for component in components) == [
            "0.70",
            "1",
        ]
        pity = (
            await session.scalars(
                select(DungeonPityState).where(
                    DungeonPityState.character_id.in_(character_ids)
                )
            )
        ).all()
        assert len(pity) == 2
        expected_pity = {
            member.character_id: rarity_with_pity(
                f"{run.seed}:member:{member.character_id.hex}",
                0,
                0,
            )[1:]
            for member in members
        }
        assert {
            state.character_id: (state.legendary_plus_points, state.mythic_points)
            for state in pity
        } == expected_pity
        clear_unlocks = (
            await session.scalars(
                select(Unlock).where(
                    Unlock.character_id.in_(character_ids),
                    Unlock.unlock_id == "dungeon.tdo.cripta_ocaso.first_clear.stable",
                )
            )
        ).all()
        assert len(clear_unlocks) == 2


@pytest.mark.asyncio
async def test_ready_check_revalidates_every_group_member_before_confirmation(database):
    actors = (781071, 781072)
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")

    lobby = await service.prepare_group(
        actors[0], "dungeon.tdo.cripta_ocaso"
    )
    sent = await service.invite_by_name(
        actors[0], lobby.lobby_id, lobby.lobby_version, "Herob"
    )
    assert sent is not None and sent.reason == "invited:Herob"
    pending = await service.pending_invite(actors[1])
    accepted = await service.respond_invite(
        actors[1], pending.invite_id, accept=True
    )
    assert accepted is not None and accepted.kind == "lobby"

    async with sessions.begin() as session:
        unlock = await session.scalar(
            select(Unlock).where(
                Unlock.character_id == character_ids[1],
                Unlock.unlock_id == "dungeon.tdo.cripta_ocaso",
            )
        )
        await session.delete(unlock)

    first = await service.confirm_entry(actors[0], lobby.lobby_id, accepted.lobby_version)
    blocked = await service.confirm_entry(actors[1], lobby.lobby_id, first.lobby_version)
    assert blocked is not None
    assert blocked.kind == "lobby" and blocked.run_id is None
    assert blocked.reason == "discovery"
    assert [member[5] for member in blocked.party_members] == ["joined", "joined"]
    async with sessions() as session:
        characters = (
            await session.scalars(
                select(Character).where(Character.id.in_(character_ids))
            )
        ).all()
        assert all(character.vigor == 100 for character in characters)


@pytest.mark.asyncio
async def test_member_who_entered_without_vigor_gets_half_xp_and_crowns(database, cleared=False):
    actors = (781070, 781071)
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    ready = await _form_matchmade_party(service, actors, "dungeon.tdo.cripta_ocaso")
    async with sessions.begin() as session:
        run = await session.get(DungeonRun, ready.run_id)
        members = (
            await session.scalars(
                select(DungeonRunMember)
                .where(DungeonRunMember.run_id == ready.run_id)
                .order_by(DungeonRunMember.position)
            )
        ).all()
        characters = (
            await session.scalars(select(Character).where(Character.id.in_(character_ids)))
        ).all()
        for member in members:
            member.contribution = {"points": "100", "actions": 4}
        # O segundo membro entrou sem Vigor: nada foi reservado para ele.
        members[1].vigor_short = True
        by_id = {character.id: character for character in characters}
        if cleared:
            prefix = DUNGEON_FAMILIES["dungeon.tdo.cripta_ocaso"].first_clear_prefix
            for cid in character_ids:
                session.add(Unlock(character_id=cid, unlock_id=prefix + FIRST_CLEAR_SUFFIX))
            await session.flush()
        await service._settle_run(session, characters[0], run, members, by_id)
        full_id, penalized_id = members[0].character_id, members[1].character_id

    async with sessions() as session:
        async def component(character_id, kind):
            event = await session.scalar(
                select(RewardEvent).where(RewardEvent.character_id == character_id)
            )
            return await session.scalar(
                select(RewardComponent).where(
                    RewardComponent.reward_event_id == event.id, RewardComponent.kind == kind
                )
            )

        full_crowns = (await component(full_id, "crowns")).quantity
        half_crowns = (await component(penalized_id, "crowns")).quantity
        assert half_crowns == (full_crowns + 1) // 2
        full_xp = (await component(full_id, "xp")).quantity
        half_xp = (await component(penalized_id, "xp")).quantity
        # Primeira conclusão é XP único (sem corte); repetida vale 15%.
        assert half_xp == vigor_xp(full_xp, cleared)
        # D-PEND-10: o item garantido da masmorra ignora o Vigor.
        assert await component(full_id, "equipment") is not None
        assert await component(penalized_id, "equipment") is not None


@pytest.mark.asyncio
async def test_member_without_vigor_repeating_a_dungeon_gets_15_percent_xp(database):
    await test_member_who_entered_without_vigor_gets_half_xp_and_crowns(database, cleared=True)


@pytest.mark.asyncio
async def test_every_dungeon_group_member_can_use_healing_potion(database):
    actors = (781090, 781091)
    sessions, character_ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    ready = await _form_matchmade_party(service, actors, "dungeon.tdo.cripta_ocaso")
    fight = await service.begin_encounter(actors[0], ready.run_id, ready.state_version)
    async with sessions.begin() as session:
        for character_id in character_ids:
            session.add(belted(character_id, "consumable.heal", 1))
        record = await session.get(CombatRecord, fight.combat.id)
        shell = await session.get(GameActivity, fight.activity_id)
        combat = decode(record.snapshot, record.id, shell.ruleset_version, fight.combat.version)
        for key, member in combat.fighters.items():
            if key.startswith("member_"):
                member.hp = member.stats.hp // 2
        record.snapshot = encode(combat)

    used = set()
    for _ in range(2):
        view = await service.resume(actors[0])
        key = active_player_key(view.combat)
        actor = actors[int(key.removeprefix("member_")) - 1]
        view = await service.resume(actor)
        chosen = await service.consumable_selection(
            actor, view.activity_id, view.combat.version,
            screen="choose_item", item_id="consumable.heal",
        )
        assert chosen.consumable_notice is None
        option = chosen.ready_consumable_option
        assert option.target_id == key
        healed = await service.consume_for_activity(
            actor, view.activity_id, view.combat.version,
            item_id=option.item_id, target_id=option.target_id, effect_id=None,
        )
        assert healed.combat.fighters[key].hp > view.combat.fighters[key].hp
        used.add(key)
        # O frasco não gasta o turno: ataca para passar a vez.
        await service.action(
            actor, ready.run_id, view.activity_id, healed.combat.version, "attack", "enemy"
        )
    assert used == {"member_1", "member_2"}
