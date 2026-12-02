from dataclasses import replace
from decimal import Decimal

from sqlalchemy import select

from asterion.domain.combat import active_player_key
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Account,
    CampaignSharedEncounter,
    Character,
    Quest,
    WorldState,
)


async def _seed_party(database, actors):
    sessions = database[1]
    names = {actor: f"Hero{chr(ord('a') + index)}" for index, actor in enumerate(actors)}
    async with sessions.begin() as session:
        for actor in actors:
            session.add(Account(telegram_id=actor))
            session.add(
                Character(
                    telegram_id=actor,
                    server_id="ocaso",
                    name=names[actor],
                    race="remanescente",
                    character_class="sentinela",
                    stage="road_active",
                    ruleset_version="gdd-1.4.3-baseline-1.0",
                    level=1,
                    xp=320,
                    hp=Decimal("702"),
                    max_hp=Decimal("702"),
                    vigor=77,
                    max_vigor=100,
                    crowns=0,
                )
            )
        await session.flush()
        characters = list(
            (
                await session.scalars(
                    select(Character).where(Character.telegram_id.in_(actors))
                )
            ).all()
        )
        for character in characters:
            session.add(
                Quest(
                    character_id=character.id,
                    quest_id="P1",
                    title="Vozes na Estrada",
                    status="active",
                    step=1,
                    content_version="tdo-1.0.2",
                )
            )
            session.add(
                WorldState(
                    character_id=character.id,
                    region="Terras do Ocaso",
                    location="Estrada das Cinzas",
                )
            )
    return names


async def _create_group(groups, leader, other_actors, names):
    group = await groups.create_group(leader)
    for actor in other_actors:
        invite = await groups.invite(
            leader,
            names[actor],
            expected_group_revision=group.revision,
        )
        group = await groups.respond_invite(
            actor,
            invite.invite_id,
            expected_revision=invite.revision,
            accept=True,
        )
    return group


async def _confirm_and_start(groups, service, proposer, proposal_id, actors):
    proposal = await groups.activity_proposal(proposer, proposal_id)
    for actor in actors:
        if actor == proposer:
            continue
        proposal = await groups.respond_activity(
            actor,
            proposal_id,
            expected_revision=proposal.revision,
            accept=True,
        )
    return await service.start_group_combat(
        proposer,
        proposal_id,
        expected_revision=proposal.revision,
    )


async def _finish_p1_group_fight(service, actors, database, encounter_id):
    result = None
    for _ in range(100):
        views = [await service.resume(actor) for actor in actors]
        combat = next(
            (view.combat for view in views if view and view.combat is not None), None
        )
        if combat is None:
            break
        if combat.result:
            result = combat.result
            break
        turn_owner = active_player_key(combat)
        assert turn_owner is not None
        view = next(
            view
            for view in views
            if view is not None and view.combat_actor_key == turn_owner
        )
        updated = await service.action(
            actors[views.index(view)],
            view.activity_id,
            combat.version,
            "attack",
            target_id="enemy",
        )
        if updated.combat is None:
            async with database[1]() as session:
                encounter = await session.get(CampaignSharedEncounter, encounter_id)
                result = "victory" if encounter.status == "completed" else "defeat"
            break
    assert result == "victory"


async def _finish_p1_solo_fight(service, actor, database):
    """Fight the Solo P1 combat to the end; the hero must win it."""
    for _ in range(100):
        view = await service.resume(actor)
        if view.combat is None or view.combat.result:
            break
        await service.action(
            actor, view.activity_id, view.combat.version, "attack", target_id="enemy"
        )
    final = await service.resume(actor)
    assert final.step == 4


async def _seed_enemy_at_one_hp(database, encounter_id):
    """Make settlement assertions deterministic without simulating balance."""
    async with database[1].begin() as session:
        encounter = await session.get(CampaignSharedEncounter, encounter_id)
        combat = decode(
            encounter.combat_snapshot,
            encounter.id,
            encounter.ruleset_version,
            encounter.state_version,
        )
        enemy = combat.fighters["enemy"]
        enemy.hp = Decimal("1")
        enemy.stats = replace(enemy.stats, hp=Decimal("1"))
        enemy.takes_turn = False
        combat.order = tuple(key for key in combat.order if key != "enemy")
        combat.turn_index = 0
        encounter.combat_snapshot = encode(combat)
        await session.flush()
        stored = decode(
            encounter.combat_snapshot,
            encounter.id,
            encounter.ruleset_version,
            encounter.state_version,
        )
        assert stored.fighters["enemy"].hp == Decimal("1")


async def _complete_shared_boss_fight(service, actors, database, encounter_id):
    for _ in range(12):
        views = [await service.resume(actor) for actor in actors]
        combat_view = next(
            (view for view in views if view and view.combat is not None), None
        )
        if combat_view is None:
            break
        actor_key = active_player_key(combat_view.combat)
        assert actor_key is not None
        current = next(
            view
            for view in views
            if view and view.combat_actor_key == actor_key
        )
        actor = actors[views.index(current)]
        await service.action_combat(
            actor,
            current.activity_id,
            current.combat.version,
            "attack",
            target_id="enemy",
        )
        async with database[1]() as session:
            encounter = await session.get(CampaignSharedEncounter, encounter_id)
            if encounter.status == "completed":
                return
    raise AssertionError("The deterministic shared boss fight did not complete.")


async def _start_group_boss(groups, service, actor, helper, activity_type, version):
    await service.propose_group_combat(actor, version)
    proposals = await groups.activity_proposals(actor)
    proposal = next(row for row in proposals if row.activity_type == activity_type)
    accepted = await groups.respond_activity(
        helper,
        proposal.proposal_id,
        expected_revision=proposal.revision,
        accept=True,
    )
    started = await service.start_group_combat(
        actor, proposal.proposal_id, expected_revision=accepted.revision
    )
    assert started is not None and started.combat is not None
    return started










