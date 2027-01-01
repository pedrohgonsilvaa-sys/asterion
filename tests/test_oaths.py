"""PostgreSQL integration tests for the Juramento (GDD v1.6.0 §22.1, §49.15)."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import func, select, update

from asterion.application.combat_configuration_guard import (
    CombatConfigurationLocked,
    lock_for_combat_configuration_mutation,
)
from asterion.application.groups import GroupService
from asterion.application.guild_upkeep import has_cooperative_commitment
from asterion.application.oaths import (
    NOTICE_TOPIC,
    OATH_ACTIVITY_TYPE,
    OathAttemptResultView,
    OathCycleResultView,
    OathError,
    OathHubView,
    OathRoomView,
    OathService,
    OathTurnNotice,
)
from asterion.application.prologue import CombatView
from asterion.bot.combat_ui import class_trial_action_ids
from asterion.bot.oath_ui import render_community_notice, render_oath
from asterion.domain.combat import active_player_key
from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.domain.gear_threat import base_toughness
from asterion.domain.oaths import OathEncounter, OathTrialDefinition, encounter_stats, reward_bundle
from asterion.domain.road import Creature
from asterion.domain.rounding import game_ceil
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Account,
    Character,
    ConsumableStack,
    GameActivity,
    Guild,
    GuildMember,
    GuildTreasuryEntry,
    OathAttempt,
    OathAttemptMember,
    OathCycle,
    OathGuildProgress,
    OathMember,
    OathMilestone,
    OathRoom,
    OathRoomMember,
    OutboxMessage,
)
from tests.helpers.belt import belted

D = Decimal
# Friday 2026-11-13, 18:00 in Sao Paulo.
OPENING = datetime(2026, 11, 13, 21, 0, tzinfo=UTC)
PLAYING = OPENING + timedelta(hours=1)
DEADLINE = OPENING + timedelta(hours=48)
GRACE_END = DEADLINE + timedelta(minutes=30)
A, B, C = 880001, 880002, 880003


def _tough(stats):
    """O reforço fixo do Juramento (``gear_threat.base_toughness``)."""
    hp, attack = base_toughness(30)
    return replace(stats, hp=game_ceil(stats.hp * hp), attack=stats.attack * attack)


def _creature(category: str) -> Creature:
    return Creature(
        f"teste_{category}",
        f"Teste {category}",
        category,
        "balanced",
        1,
        60,
        0,
        ("golpe",),
        (("golpe", "Golpe Pesado", D("1.00"), 0, D(0), 0),),
    )


TRIAL = OathTrialDefinition(
    "provacao_teste",
    "Provação de Teste",
    (
        OathEncounter(_creature("elite"), "Primeiro."),
        OathEncounter(_creature("elite"), "Segundo."),
        OathEncounter(_creature("boss"), "Terceiro."),
    ),
    "O Juramento se cumpre.",
)


async def _seed(database, level: int = 30) -> None:
    async with database[1].begin() as session:
        rows = {}
        for actor, name in ((A, "Alfa"), (B, "Beta"), (C, "Gama")):
            session.add(Account(telegram_id=actor))
            rows[actor] = Character(
                telegram_id=actor,
                server_id="ocaso",
                name=name,
                race="remanescente",
                character_class="sentinela",
                stage="menu",
                ruleset_version="tdo-1.0.15",
                level=level,
                hp=D("50"),
                max_hp=D("500"),
                vigor=100,
                max_vigor=100,
            )
            session.add(rows[actor])
        first = Guild(server_id="ocaso", name="Aurora", tag="AUR")
        second = Guild(server_id="ocaso", name="Brasa", tag="BRA")
        session.add_all((first, second))
        await session.flush()
        when = OPENING - timedelta(days=30)
        for actor, guild, role in (
            (A, first, "leader"),
            (B, first, "member"),
            (C, second, "leader"),
        ):
            session.add(
                GuildMember(
                    character_id=rows[actor].id,
                    guild_id=guild.id,
                    role=role,
                    joined_at=when,
                    role_since=when,
                )
            )


def _service(database, notifier=None, catalog=(TRIAL,)) -> OathService:
    return OathService(database[1], "ocaso", catalog, notifier)


async def _code(awaitable) -> str:
    with pytest.raises(OathError) as error:
        await awaitable
    return error.value.code


async def _char(session, actor: int) -> Character:
    return await session.scalar(select(Character).where(Character.telegram_id == actor))


async def _attempt(database) -> OathAttempt:
    async with database[1]() as session:
        return await session.scalar(select(OathAttempt).order_by(OathAttempt.started_at.desc()))


async def _binding(database, actor: int) -> OathMember | None:
    async with database[1]() as session:
        character = await _char(session, actor)
        return await session.scalar(
            select(OathMember).where(OathMember.character_id == character.id)
        )


async def _weaken(database) -> None:
    """Leaves the current enemy one hit from falling."""
    async with database[1].begin() as session:
        attempt = await session.scalar(select(OathAttempt).where(OathAttempt.status == "active"))
        combat = decode(
            attempt.combat_snapshot,
            attempt.combat_id,
            attempt.ruleset_version,
            attempt.state_version,
        )
        combat.fighters["enemy"].hp = D(1)
        attempt.combat_snapshot = encode(combat)


async def _endanger(database) -> None:
    """Leaves the roster one hit from falling and the enemy hard to kill."""
    async with database[1].begin() as session:
        attempt = await session.scalar(select(OathAttempt).where(OathAttempt.status == "active"))
        combat = decode(
            attempt.combat_snapshot,
            attempt.combat_id,
            attempt.ruleset_version,
            attempt.state_version,
        )
        for key, fighter in combat.fighters.items():
            fighter.hp = D(1) if key != "enemy" else D(999_999)
        attempt.combat_snapshot = encode(combat)


async def _press(service, view: CombatView, action: str, *, now=PLAYING, actor=A):
    index = list(class_trial_action_ids(view.combat, actor_key=view.combat_actor_key)).index(action)
    return await service.action(actor, view.activity_id, view.combat.version, index, "x", now=now)


async def _win_stage(service, database, *, now=PLAYING):
    await _weaken(database)
    view = await service.foreground(A)
    return await _press(service, view, "attack", now=now)


async def _start(service, now=PLAYING) -> CombatView:
    await service.hub(A, now=OPENING)
    return await service.start_solo(A, now=now)


async def test_empty_catalog_creates_no_cycle(database):
    await _seed(database)
    service = _service(database, catalog=())
    view = await service.hub(A, now=PLAYING)
    assert view.catalog_empty
    await service.run_maintenance(now=PLAYING)
    assert await _code(service.start_solo(A, now=PLAYING)) == "closed"
    async with database[1]() as session:
        assert await session.scalar(select(func.count()).select_from(OathCycle)) == 0


async def test_cycle_row_is_unique_per_opening(database):
    await _seed(database)
    service = _service(database)
    await service.run_maintenance(now=OPENING)
    await service.run_maintenance(now=PLAYING)
    async with database[1]() as session:
        assert await session.scalar(select(func.count()).select_from(OathCycle)) == 1


async def test_character_without_guild_cannot_start(database):
    await _seed(database)
    async with database[1].begin() as session:
        character = await _char(session, A)
        await session.delete(await session.get(GuildMember, character.id))
    service = _service(database)
    await service.hub(A, now=PLAYING)
    assert await _code(service.start_solo(A, now=PLAYING)) == "no_guild"


async def test_start_is_clean_consumes_one_provacao_and_never_touches_character_hp(database):
    await _seed(database)
    service = _service(database)
    view = await _start(service)
    assert isinstance(view, CombatView) and view.context == "oath_trial"
    assert view.combat.fighters["player"].hp == view.combat.fighters["player"].stats.hp
    assert (await _binding(database, A)).provacoes_used == 1
    async with database[1]() as session:
        assert (await _char(session, A)).hp == D("50")
    assert view.combat.fighters["enemy"].stats == _tough(encounter_stats(
        TRIAL.encounter(1).creature, 30, 1
    ))


async def test_configuration_is_locked_through_the_whole_provacao(database):
    await _seed(database)
    service = _service(database)
    await _start(service)
    await _win_stage(service, database)
    async with database[1].begin() as session:
        character = await _char(session, A)
        with pytest.raises(CombatConfigurationLocked):
            await lock_for_combat_configuration_mutation(session, character.id)


async def test_resume_returns_the_same_provacao(database):
    await _seed(database)
    service = _service(database)
    view = await _start(service)
    again = await service.foreground(A)
    assert again.activity_id == view.activity_id
    assert await _code(service.start_solo(A, now=PLAYING)) == "busy"
    assert (await _binding(database, A)).provacoes_used == 1


async def test_full_provacao_scores_sixty_and_keeps_counting_up(database):
    await _seed(database)
    service = _service(database)
    await _start(service)
    first = await _win_stage(service, database)
    assert isinstance(first, CombatView) and "Combate 2/3" in first.stage
    assert (await _binding(database, A)).contribution == 10
    second = await _win_stage(service, database)
    assert isinstance(second, CombatView) and "Combate 3/3" in second.stage
    assert (await _binding(database, A)).contribution == 25
    result = await _win_stage(service, database)
    assert isinstance(result, OathAttemptResultView)
    assert result.outcome == "completed"
    assert (result.points, result.cycle_total) == (60, 60)
    attempt = await _attempt(database)
    async with database[1]() as session:
        progress = await session.get(OathGuildProgress, (attempt.cycle_id, attempt.guild_id))
        assert progress.contribution == 60
        milestones = await session.scalar(select(func.count()).select_from(OathMilestone))
        assert milestones == 4
        activity = await session.scalar(select(GameActivity))
        assert activity.status == "completed"


async def test_next_combat_keeps_hp_and_a_growing_version(database):
    await _seed(database)
    service = _service(database)
    await _start(service)
    await _weaken(database)
    before = await service.foreground(A)
    hurt = before.combat.fighters["player"].stats.hp - D(40)
    async with database[1].begin() as session:
        attempt = await session.scalar(select(OathAttempt))
        combat = decode(
            attempt.combat_snapshot,
            attempt.combat_id,
            attempt.ruleset_version,
            attempt.state_version,
        )
        combat.fighters["player"].hp = hurt
        attempt.combat_snapshot = encode(combat)
    before = await service.foreground(A)
    after = await _press(service, before, "attack")
    assert after.combat.fighters["player"].hp == hurt
    assert after.combat.version > before.combat.version
    assert after.combat.fighters["enemy"].stats == _tough(encounter_stats(
        TRIAL.encounter(2).creature, 30, 1
    ))
    # A button from the previous combat cannot act on the new one.
    index = list(class_trial_action_ids(before.combat, actor_key="player")).index("attack")
    stale = await service.action(
        A, before.activity_id, before.combat.version, index, "x", now=PLAYING
    )
    assert stale.combat.version == after.combat.version


async def test_defeat_keeps_earned_contribution_and_consumes_the_provacao(database):
    await _seed(database)
    service = _service(database)
    await _start(service)
    await _win_stage(service, database)
    await _endanger(database)
    view = await service.foreground(A)
    result = await _press(service, view, "defend")
    if isinstance(result, CombatView):
        result = await _press(service, result, "defend")
    assert isinstance(result, OathAttemptResultView)
    assert result.outcome == "failed" and result.points == 10
    binding = await _binding(database, A)
    assert binding.contribution == 10 and binding.provacoes_used == 1


async def test_three_provacoes_per_cycle(database):
    await _seed(database)
    service = _service(database)
    await _start(service)
    for number in range(1, 4):
        assert (await _binding(database, A)).provacoes_used == number
        await service.abandon(A, now=PLAYING)
        if number < 3:
            await service.start_solo(A, now=PLAYING)
    assert await _code(service.start_solo(A, now=PLAYING)) == "no_provacoes"
    hub = await service.hub(A, now=PLAYING)
    assert hub.provacoes_left == 0 and not hub.can_start


async def test_abandon_keeps_contribution_and_frees_the_character(database):
    await _seed(database)
    service = _service(database)
    await _start(service)
    await _win_stage(service, database)
    result = await service.abandon(A, now=PLAYING)
    assert isinstance(result, OathAttemptResultView) and result.outcome == "abandoned"
    assert (await _binding(database, A)).contribution == 10
    assert await service.foreground(A) is None
    assert await _code(service.abandon(A, now=PLAYING)) == "no_active"


async def test_guild_hopping_is_blocked_within_the_cycle(database):
    await _seed(database)
    service = _service(database)
    await _start(service)
    await _win_stage(service, database)
    await service.abandon(A, now=PLAYING)
    async with database[1].begin() as session:
        character = await _char(session, A)
        other = await session.scalar(select(Guild).where(Guild.name == "Brasa"))
        membership = await session.get(GuildMember, character.id)
        membership.guild_id = other.id
        membership.role = "member"
    hub = await service.hub(A, now=PLAYING)
    assert hub.bound_elsewhere and not hub.can_start
    assert await _code(service.start_solo(A, now=PLAYING)) == "bound_elsewhere"
    attempt = await _attempt(database)
    async with database[1]() as session:
        # The contribution stays with the Guild it was earned for.
        assert (
            await session.get(OathGuildProgress, (attempt.cycle_id, attempt.guild_id))
        ).contribution == 10


async def test_no_new_provacao_after_the_deadline(database):
    await _seed(database)
    service = _service(database)
    await service.hub(A, now=OPENING)
    assert await _code(service.start_solo(A, now=DEADLINE)) == "closed"
    hub = await service.hub(A, now=DEADLINE)
    assert hub.window == "grace" and not hub.can_start


async def test_open_provacao_ends_at_the_grace_period_keeping_only_what_was_committed(database):
    await _seed(database)
    service = _service(database)
    await _start(service, now=DEADLINE - timedelta(minutes=1))
    await _win_stage(service, database, now=DEADLINE - timedelta(seconds=30))
    async with database[1].begin() as session:
        await session.execute(update(OathAttempt).values(last_action_at=GRACE_END))
    await service.run_maintenance(now=GRACE_END)
    attempt = await _attempt(database)
    assert attempt.status == "expired" and attempt.points == 10


async def test_action_after_the_grace_period_earns_nothing(database):
    await _seed(database)
    service = _service(database)
    view = await _start(service, now=DEADLINE - timedelta(minutes=1))
    await _weaken(database)
    index = list(class_trial_action_ids(view.combat, actor_key="player")).index("attack")
    result = await service.action(
        A, view.activity_id, view.combat.version, index, "x", now=GRACE_END
    )
    assert isinstance(result, OathAttemptResultView) and result.outcome == "expired"
    assert (await _binding(database, A)).contribution == 0


async def test_idle_provacao_is_closed_by_maintenance(database):
    await _seed(database)
    service = _service(database)
    await _start(service)
    await service.run_maintenance(now=PLAYING + timedelta(minutes=29))
    assert (await _attempt(database)).status == "active"
    await service.run_maintenance(now=PLAYING + timedelta(minutes=31))
    assert (await _attempt(database)).status == "abandoned"
    assert await service.foreground(A) is None


async def _set_scores(database, collective: int, individual: dict[int, int]) -> None:
    async with database[1].begin() as session:
        await session.execute(update(OathGuildProgress).values(contribution=collective))
        for actor, value in individual.items():
            character = await _char(session, actor)
            await session.execute(
                update(OathMember)
                .where(OathMember.character_id == character.id)
                .values(contribution=value, provacoes_used=1)
            )


async def _bind(service, database, actor) -> None:
    await service.hub(actor, now=OPENING)
    await service.start_solo(actor, now=PLAYING)
    await service.abandon(actor, now=PLAYING)


async def test_finalization_pays_once_and_separates_collective_from_individual(database):
    await _seed(database)
    service = _service(database)
    await _bind(service, database, A)
    await _bind(service, database, B)
    await _set_scores(database, 300, {A: 60, B: 59})
    notices = await service.run_maintenance(now=GRACE_END)
    await service.run_maintenance(now=GRACE_END + timedelta(minutes=1))
    assert notices == []  # a recompensa não vai mais para o privado
    expected = reward_bundle(30, 2)
    async with database[1]() as session:
        first = await _char(session, A)
        second = await _char(session, B)
        assert first.crowns == expected.crowns
        assert second.crowns == 0
        guild = await session.scalar(select(Guild).where(Guild.name == "Aurora"))
        assert guild.treasury_crowns == 40
        assert await session.scalar(select(func.count()).select_from(GuildTreasuryEntry)) == 1
        cycle = await session.scalar(select(OathCycle))
        assert cycle.status == "closed"
    result = await service.last_result(A)
    assert isinstance(result, OathCycleResultView)
    assert result.tier == 2 and result.eligible and result.treasury == 40
    assert any("Pó de Têmpera" in item.name for item in result.items)
    other = await service.last_result(B)
    assert other.participated and not other.eligible and other.crowns == 0


async def test_reward_screen_opens_once_when_entering_the_oath(database):
    await _seed(database)
    service = _service(database)
    await _bind(service, database, A)
    assert isinstance(await service.enter(A, now=PLAYING), OathHubView)
    await _set_scores(database, 300, {A: 60})
    await service.run_maintenance(now=GRACE_END)
    # Os vigias de tela leem o hub: isso não gasta a primeira visita.
    assert isinstance(await service.hub(A, now=GRACE_END), OathHubView)
    first = await service.enter(A, now=GRACE_END)
    assert isinstance(first, OathCycleResultView) and first.eligible
    buttons = [
        button.callback_data
        for row in render_oath(first).keyboard.inline_keyboard
        for button in row
    ]
    assert buttons == ["oath:hub", "menu:back"]
    again = await service.enter(A, now=GRACE_END)
    assert isinstance(again, OathHubView) and again.has_last_result
    assert await service.last_result(A) == first
    # Quem não lutou não recebe a tela.
    assert isinstance(await service.enter(B, now=GRACE_END), OathHubView)


async def test_no_tier_means_no_reward(database):
    await _seed(database)
    service = _service(database)
    await _bind(service, database, A)
    await _set_scores(database, 119, {A: 119})
    await service.run_maintenance(now=GRACE_END)
    async with database[1]() as session:
        assert (await _char(session, A)).crowns == 0
    result = await service.last_result(A)
    assert result.tier == 0 and not result.eligible


async def test_member_who_did_not_play_only_sees_the_collective_result(database):
    await _seed(database)
    service = _service(database)
    await _bind(service, database, A)
    await _set_scores(database, 120, {A: 60})
    await service.run_maintenance(now=GRACE_END)
    result = await service.last_result(B)
    assert isinstance(result, OathCycleResultView)
    assert result.tier == 1 and not result.participated and not result.eligible
    assert "🎁" not in render_oath(result).text


async def test_reward_survives_leaving_the_guild_after_the_snapshot(database):
    await _seed(database)
    service = _service(database)
    await _bind(service, database, A)
    await _set_scores(database, 120, {A: 60})
    async with database[1].begin() as session:
        character = await _char(session, A)
        await session.delete(await session.get(GuildMember, character.id))
    await service.run_maintenance(now=GRACE_END)
    async with database[1]() as session:
        assert (await _char(session, A)).crowns == reward_bundle(30, 1).crowns


async def test_finalization_blocks_guild_dissolution_until_done(database):
    await _seed(database)
    service = _service(database)
    await _bind(service, database, A)
    attempt = await _attempt(database)
    async with database[1]() as session:
        assert await has_cooperative_commitment(session, attempt.guild_id)
    await service.run_maintenance(now=GRACE_END)
    async with database[1]() as session:
        assert not await has_cooperative_commitment(session, attempt.guild_id)


async def _open_cycle_now(database, service) -> None:
    """Group confirmation uses the real clock, so the cycle must be open today."""
    now = datetime.now(UTC)
    async with database[1].begin() as session:
        session.add(
            OathCycle(
                server_id="ocaso",
                cycle_key="teste",
                trial_id=TRIAL.trial_id,
                status="open",
                opens_at=now - timedelta(minutes=1),
                deadline_at=now + timedelta(hours=1),
                grace_ends_at=now + timedelta(hours=2),
                ruleset_version="oath_v1",
            )
        )


async def _start_group(database, service) -> str:
    groups = GroupService(database[1], "ocaso")
    group = await groups.create_group(A)
    invite = await groups.invite(A, "Beta", expected_group_revision=group.revision)
    joined = await groups.respond_invite(
        B, invite.invite_id, expected_revision=invite.revision, accept=True
    )
    payload = await service.group_proposal(A)
    proposal = await groups.propose_activity(
        A,
        activity_type=OATH_ACTIVITY_TYPE,
        participant_character_ids=tuple(member.character_id for member in joined.members),
        eligibility_resolver=service.eligibility,
        context_payload=payload,
    )
    ready = await groups.respond_activity(
        B, proposal.proposal_id, expected_revision=proposal.revision, accept=True
    )
    result = await groups.start_activity(
        A,
        proposal.proposal_id,
        expected_revision=ready.revision,
        eligibility_resolver=service.eligibility,
        create_activity=service.create_activity,
    )
    assert result.started
    return result.activity_reference


async def _choose(service, database, actor, action, *, now) -> object:
    return await _press(service, await service.foreground(actor), action, now=now, actor=actor)


async def test_group_provacao_scales_and_counts_collective_once(database):
    await _seed(database)
    sent = []

    async def record(notices):
        sent.extend(notices)

    service = _service(database, record)
    await _open_cycle_now(database, service)
    reference = await _start_group(database, service)
    await service.announce_start(reference, A)
    assert [notice.telegram_id for notice in sent] == [B]
    assert sent[0].view == OathTurnNotice(TRIAL.name)
    sent.clear()
    views = {actor: await service.foreground(actor) for actor in (A, B)}
    assert views[A].combat.party_mode
    assert views[A].combat.fighters["enemy"].stats == _tough(encounter_stats(
        TRIAL.encounter(1).creature, 30, 2
    ))
    # Simultâneo: os dois podem escolher ao mesmo tempo.
    for view in views.values():
        assert active_player_key(view.combat) == view.combat_actor_key
        assert any(
            (button.callback_data or "").startswith("oa:")
            for row in render_oath(view).keyboard.inline_keyboard
            for button in row
        )
    now = datetime.now(UTC)
    await _weaken(database)
    waiting = await _choose(service, database, A, "attack", now=now)
    assert waiting.round.acted and "Combate 1/3" in waiting.stage
    result = await _choose(service, database, B, "defend", now=now)
    assert isinstance(result, CombatView) and "Combate 2/3" in result.stage
    assert result.round.fell == "Teste elite"
    attempt = await _attempt(database)
    async with database[1]() as session:
        assert (
            await session.get(OathGuildProgress, (attempt.cycle_id, attempt.guild_id))
        ).contribution == 10
    # §22.1: presence alone earns no individual contribution.
    assert (await _binding(database, A)).contribution == 10
    assert (await _binding(database, B)).contribution == 0


async def test_both_attackers_earn_even_if_one_blow_is_enough(database):
    """Escolheram juntos: quem o motor deixaria por último não perde os pontos."""
    await _seed(database)
    service = _service(database)
    await _open_cycle_now(database, service)
    await _start_group(database, service)
    await _weaken(database)
    now = datetime.now(UTC)
    await _choose(service, database, A, "attack", now=now)
    await _choose(service, database, B, "attack", now=now)
    assert (await _binding(database, A)).contribution == 10
    assert (await _binding(database, B)).contribution == 10


async def test_round_waits_for_everyone_and_resolves_once(database):
    await _seed(database)
    service = _service(database)
    await _open_cycle_now(database, service)
    await _start_group(database, service)
    before = await service.foreground(A)
    now = datetime.now(UTC)
    first = await _choose(service, database, A, "attack", now=now)
    assert first.combat.version == before.combat.version
    assert first.round.acted and first.combat.fighters["enemy"].hp == (
        before.combat.fighters["enemy"].hp
    )
    assert not any(
        (button.callback_data or "").startswith("oa:")
        for row in (render_oath(first).keyboard or _Empty).inline_keyboard
        for button in row
    )
    # Segundo toque de quem já escolheu não muda a escolha nem fecha a rodada.
    again = await _press(service, before, "defend", now=now)
    assert again.combat.version == before.combat.version
    seen = await service.foreground(B)
    assert seen.round.acted_keys == {before.combat_actor_key} and not seen.round.acted
    after = await _choose(service, database, B, "attack", now=now)
    assert after.combat.version > before.combat.version and not after.round.acted
    acted = {
        event.actor for event in after.combat.events[after.round.events_from :]
    }
    assert {before.combat_actor_key, seen.combat_actor_key, "enemy"} <= acted
    text = render_oath(after).text
    assert text.count("Alfa") >= 2 and text.count("Beta") >= 2
    assert "[AUR] [AUR]" not in text and "[AUR] Beta" in text


class _Empty:
    inline_keyboard = ()


async def test_deadline_closes_the_round_and_who_did_not_choose_loses_the_turn(database):
    await _seed(database)
    service = _service(database)
    await _open_cycle_now(database, service)
    await _start_group(database, service)
    before = await service.foreground(A)
    other = (await service.foreground(B)).combat_actor_key
    now = datetime.now(UTC)
    await _choose(service, database, A, "attack", now=now)
    await service.resolve_due(now=now + timedelta(seconds=20))
    assert (await service.foreground(A)).combat.version == before.combat.version
    await service.resolve_due(now=now + timedelta(seconds=31))
    after = await service.foreground(A)
    assert after.combat.version > before.combat.version
    events = after.combat.events[after.round.events_from :]
    assert any(e.actor == before.combat_actor_key and e.action == "attack" for e in events)
    assert all(e.damage == 0 for e in events if e.actor == other)
    version = after.combat.version
    await service.resolve_due(now=now + timedelta(seconds=32))
    assert (await service.foreground(A)).combat.version == version


async def test_choice_after_the_deadline_is_discarded(database):
    await _seed(database)
    service = _service(database)
    view = await _start(service)
    after = await _press(service, view, "attack", now=PLAYING + timedelta(seconds=31))
    assert after.combat.version > view.combat.version
    assert after.combat.fighters["enemy"].hp == view.combat.fighters["enemy"].hp


async def test_consumable_is_spent_at_once_and_keeps_the_choice(database):
    await _seed(database)
    service = _service(database)
    await _open_cycle_now(database, service)
    await _start_group(database, service)

    def hurt(combat):
        for key, fighter in combat.fighters.items():
            if key != "enemy":
                fighter.hp = fighter.stats.hp / 2

    await _edit_combat(database, hurt)
    item = next(
        entry.id
        for entry in CONSUMABLE_CATALOG.values()
        if entry.family == ConsumableFamily.PROTECTION
    )
    async with database[1].begin() as session:
        character = await _char(session, A)
        session.add(belted(character.id, item, 2))

    async def left() -> int:
        async with database[1]() as session:
            return await session.scalar(select(ConsumableStack.belt_quantity))

    now = datetime.now(UTC)
    view = await service.foreground(A)
    assert view.consumable_options
    used = await service.consume_for_activity(
        A,
        view.activity_id,
        view.combat.version,
        item_id=item,
        target_id=view.combat_actor_key,
        effect_id=None,
        now=now,
    )
    # O frasco vale na hora e não fecha a escolha.
    assert not used.round.acted and await left() == 1
    await _choose(service, database, A, "defend", now=now)
    await _choose(service, database, B, "defend", now=now)
    assert await left() == 1
    # Depois de escolher a ação, o frasco continua na tela (outra rodada, sem recarga).
    for _ in range(2):
        await _choose(service, database, A, "attack", now=now)
        await _choose(service, database, B, "attack", now=now)
    await _edit_combat(database, hurt)
    await _choose(service, database, A, "attack", now=now)
    chosen = await service.foreground(A)
    assert chosen.round.acted and chosen.consumable_options
    labels = [b.text for row in render_oath(chosen).keyboard.inline_keyboard for b in row]
    assert any("Consumível" in label for label in labels), labels
    async with database[1]() as session:
        uses = (await session.scalars(select(OathAttemptMember.consumable_uses))).all()
    assert sorted(uses) == [0, 1]


async def test_provacao_open_before_the_update_gets_a_full_round(database):
    await _seed(database)
    service = _service(database)
    view = await _start(service)
    async with database[1].begin() as session:
        await session.execute(update(OathAttempt).values(round_deadline=None, round_state=None))
    later = PLAYING + timedelta(minutes=5)
    await service.resolve_due(now=later)
    same = await service.foreground(A, now=later)
    assert same.combat.version == view.combat.version and same.round.seconds_left == 30


async def _rooms_ready(database, notifier=None) -> OathService:
    await _seed(database)
    async with database[1].begin() as session:
        character = await _char(session, C)
        guild = await session.scalar(select(Guild).where(Guild.name == "Aurora"))
        membership = await session.get(GuildMember, character.id)
        membership.guild_id, membership.role = guild.id, "member"
    service = _service(database, notifier)
    await service.hub(A, now=OPENING)
    return service


async def test_room_gathers_the_guild_and_starts_one_shared_fight(database):
    sent = []

    async def record(notices):
        sent.extend(notices)

    service = await _rooms_ready(database, record)
    room = await service.open_room(A, now=PLAYING)
    assert isinstance(room, OathRoomView) and room.is_opener
    listed = await service.hub(B, now=PLAYING)
    assert [(row.opener_name, row.size) for row in listed.rooms] == [("Alfa", 1)]
    for second, actor in enumerate((B, C), start=1):
        joined = await service.join_room(
            actor, room.room_id, now=PLAYING + timedelta(seconds=second)
        )
        assert not joined.is_opener
    assert [entry.name for entry in joined.members] == ["Alfa", "Beta", "Gama"]
    # Esperar na sala não gasta a Provação.
    assert await _binding(database, B) is None
    assert await _code(service.start_room(B, now=PLAYING)) == "not_room_opener"
    fight = await service.start_room(A, now=PLAYING)
    assert isinstance(fight, CombatView)
    assert fight.combat.fighters["enemy"].stats == _tough(encounter_stats(
        TRIAL.encounter(1).creature, 30, 3
    ))
    # A sala vira a luta sozinha: ninguém recebe aviso no privado (decisão do autor).
    assert sent == []
    for actor in (A, B, C):
        assert (await _binding(database, actor)).provacoes_used == 1
        assert (await service.foreground(actor)).encounter_id == fight.encounter_id
    async with database[1]() as session:
        assert await session.scalar(select(func.count()).select_from(OathRoom)) == 0


async def test_room_rules(database):
    service = await _rooms_ready(database)
    room = await service.open_room(A, now=PLAYING)
    assert (await service.open_room(A, now=PLAYING)).room_id == room.room_id
    other = await service.open_room(B, now=PLAYING)
    assert await _code(service.join_room(B, room.room_id, now=PLAYING)) == "in_room"
    assert isinstance(await service.leave_room(B, now=PLAYING), OathHubView)
    assert await _code(service.join_room(C, other.room_id, now=PLAYING)) == "room_gone"
    # Ninguém entra depois do fim da janela, nem em sala parada há meia hora.
    assert await _code(service.join_room(B, room.room_id, now=DEADLINE)) == "closed"
    late = PLAYING + timedelta(minutes=31)
    assert await _code(service.join_room(B, room.room_id, now=late)) == "room_gone"
    # Quem ficou ocupado sai da sala, e a luta não começa menor sem o líder saber.
    await service.join_room(B, room.room_id, now=PLAYING)
    async with database[1].begin() as session:
        character = await _char(session, B)
        session.add(
            GameActivity(
                character_id=character.id,
                content_id="oath_trial:outra",
                status="active",
                state_version=0,
                ruleset_version="x",
                last_valid_action_at=PLAYING,
            )
        )
    view = await service.start_room(A, now=PLAYING)
    assert isinstance(view, OathRoomView) and "Beta" in view.notice and len(view.members) == 1
    assert isinstance(await service.start_room(A, now=PLAYING), CombatView)


async def test_room_holds_four_at_most(database):
    service = await _rooms_ready(database)
    room = await service.open_room(A, now=PLAYING)
    async with database[1].begin() as session:
        for index in range(3):
            session.add(Account(telegram_id=990000 + index))
            extra = Character(
                telegram_id=990000 + index,
                server_id="ocaso",
                name=("Delta", "Sigma", "Omega")[index],
                race="remanescente",
                character_class="vigia",
                stage="menu",
                ruleset_version="tdo-1.0.15",
                level=30,
                hp=D("50"),
                max_hp=D("500"),
                vigor=100,
                max_vigor=100,
            )
            session.add(extra)
            await session.flush()
            session.add(
                OathRoomMember(character_id=extra.id, room_id=room.room_id, joined_at=PLAYING)
            )
    assert (await service.hub(B, now=PLAYING)).rooms == ()
    assert await _code(service.join_room(B, room.room_id, now=PLAYING)) == "room_full"


async def test_fallen_player_leaves_alone_and_the_allies_go_on(database):
    await _seed(database)
    service = _service(database)
    await _open_cycle_now(database, service)
    await _start_group(database, service)
    key = (await service.foreground(B)).combat_actor_key

    def frail(combat):
        for name, fighter in combat.fighters.items():
            fighter.hp = D("1") if name == key else fighter.stats.hp

    now = datetime.now(UTC)
    for _ in range(40):
        await _edit_combat(database, frail)
        await _choose(service, database, A, "attack", now=now)
        await _choose(service, database, B, "attack", now=now)
        seen = await service.foreground(B)
        if seen.round.down:
            break
    assert seen.round.down and seen.round.downed == (key,)
    screen = render_oath(seen)
    assert "💀 [AUR] Beta caiu." in screen.text and "Você caiu" not in screen.text
    buttons = [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]
    assert buttons == ["oath:out", "menu:back"]
    assert isinstance(await service.abandon(B, now=now), OathHubView)
    assert await service.foreground(B) is None
    # A luta segue, e a rodada não espera quem saiu.
    before = await service.foreground(A)
    after = await _choose(service, database, A, "attack", now=now)
    assert after.combat.version > before.combat.version
    async with database[1]() as session:
        character = await _char(session, B)
        states = (
            await session.scalars(
                select(GameActivity.status).where(GameActivity.character_id == character.id)
            )
        ).all()
    assert states == ["failed"]
    assert (await _attempt(database)).status == "active"


async def test_rooms_show_leader_life_and_profile(database):
    service = await _rooms_ready(database)
    room = await service.open_room(A, now=PLAYING)
    listed = await service.hub(B, now=PLAYING)
    row = listed.rooms[0]
    assert (row.level, row.character_class) == (30, "sentinela") and row.hp > 0
    screen = render_oath(listed)
    data = [[b.callback_data for b in line] for line in screen.keyboard.inline_keyboard]
    assert data[0] == [f"so:p:{row.opener_id.hex}:j", f"oath:j:{room.room_id.hex}"]
    assert "#1 🛡️ <b>[AUR] Alfa</b>" in screen.text and "🟩" in screen.text
    text = render_oath(room).text
    assert "👑🛡️ <b>[AUR] Alfa</b>" in text


async def test_result_shows_what_each_one_did(database):
    await _seed(database)
    service = _service(database)
    await _start(service)
    for _ in range(3):
        result = await _win_stage(service, database)
    assert [row.name for row in result.fighters] == ["Alfa"]
    assert result.fighters[0].damage > 0
    assert "Participantes" in render_oath(result).text


async def test_community_hears_the_opening_and_the_result_once(database):
    await _seed(database)
    service = _service(database)
    await service.run_maintenance(now=OPENING)
    await _bind(service, database, A)
    await _set_scores(database, 300, {A: 60})
    await service.run_maintenance(now=GRACE_END)
    await service.run_maintenance(now=GRACE_END + timedelta(minutes=1))
    async with database[1]() as session:
        rows = (
            await session.scalars(
                select(OutboxMessage)
                .where(OutboxMessage.topic == NOTICE_TOPIC)
                .order_by(OutboxMessage.dedup_key)
            )
        ).all()
        cycle = await session.scalar(select(OathCycle))
    assert [row.payload["kind"] for row in rows] == ["open", "result"]
    opening = render_community_notice(await service.notice_payload("open", cycle.id))
    assert "Juramento das Guildas" in opening and TRIAL.name in opening
    ended = render_community_notice(await service.notice_payload("result", cycle.id))
    assert "🥇 <b>[AUR] Aurora</b>\n🎖️ <b>Faixa II</b> · <code>300 Pontos</code>" in ended


async def test_only_the_opener_abandons_and_it_ends_for_the_whole_roster(database):
    await _seed(database)
    service = _service(database)
    await _open_cycle_now(database, service)
    await _start_group(database, service)
    assert await _code(service.abandon(B)) == "not_opener"
    result = await service.abandon(A)
    assert isinstance(result, OathAttemptResultView)
    assert await service.foreground(B) is None
    async with database[1]() as session:
        count = await session.scalar(
            select(func.count()).select_from(GameActivity).where(GameActivity.status == "active")
        )
        assert count == 0
        members = await session.scalar(select(func.count()).select_from(OathAttemptMember))
        assert members == 2


async def _edit_combat(database, change) -> None:
    async with database[1].begin() as session:
        attempt = await session.scalar(select(OathAttempt).where(OathAttempt.status == "active"))
        combat = decode(
            attempt.combat_snapshot,
            attempt.combat_id,
            attempt.ruleset_version,
            attempt.state_version,
        )
        change(combat)
        attempt.combat_snapshot = encode(combat)


async def test_fallen_member_stays_down_and_defeat_needs_the_whole_roster(database):
    await _seed(database)
    service = _service(database)
    await _open_cycle_now(database, service)
    await _start_group(database, service)
    actor, other = A, B
    other_key = (await service.foreground(other)).combat_actor_key

    def fell(combat):
        combat.fighters[other_key].hp = D(0)
        combat.fighters["enemy"].hp = D(1)

    await _edit_combat(database, fell)
    now = datetime.now(UTC)
    following = await _press(
        service, await service.foreground(actor), "attack", now=now, actor=actor
    )
    assert isinstance(following, CombatView) and "Combate 2/3" in following.stage
    fallen = following.combat.fighters[other_key]
    assert fallen.hp == 0 and not fallen.takes_turn
    assert active_player_key(following.combat) == following.combat_actor_key

    def last_stand(combat):
        combat.fighters[following.combat_actor_key].hp = D(1)
        combat.fighters["enemy"].hp = D(999_999)

    await _edit_combat(database, last_stand)
    result = await _press(service, await service.foreground(actor), "defend", now=now, actor=actor)
    if isinstance(result, CombatView):
        result = await _press(service, result, "defend", now=now, actor=actor)
    assert isinstance(result, OathAttemptResultView) and result.outcome == "failed"
    assert (await _binding(database, actor)).contribution == 10


async def test_hub_outside_a_cycle_shows_the_next_opening(database):
    await _seed(database)
    service = _service(database)
    view = await service.hub(A, now=OPENING - timedelta(days=1))
    assert isinstance(view, OathHubView)
    assert view.deadline is None and view.next_opening == OPENING


async def test_belt_is_not_refilled_between_the_stages_of_the_provacao(database):
    await _seed(database)
    service = _service(database)
    async with database[1].begin() as session:
        character_id = await session.scalar(
            select(Character.id).where(Character.telegram_id == A)
        )
        session.add(belted(character_id, "consumable.heal", 3, 5))
    await _start(service)
    async with database[1].begin() as session:
        await session.execute(
            update(ConsumableStack)
            .where(ConsumableStack.character_id == character_id)
            .values(belt_quantity=0)
        )
    await _win_stage(service, database)
    resumed = await service.foreground(A)
    assert resumed.consumable_options == ()
    unchanged = await service.consume_for_activity(
        A,
        resumed.activity_id,
        resumed.combat.version,
        item_id="consumable.heal",
        target_id="player",
        effect_id=None,
        now=PLAYING,
    )
    assert unchanged.combat.version == resumed.combat.version
    async with database[1]() as session:
        stack = await session.scalar(
            select(ConsumableStack).where(ConsumableStack.character_id == character_id)
        )
        assert (stack.belt_quantity, stack.quantity) == (0, 5)
