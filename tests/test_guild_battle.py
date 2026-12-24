"""PostgreSQL integration tests for the Batalha de Guildas (GDD v1.6.0 §15, §36, §49.14)."""

from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import select

from asterion.application.combat_configuration_guard import find_combat_configuration_blocker
from asterion.application.guild_battle import (
    COMMUNITY_TOPIC,
    GuildBattleError,
    GuildBattleFightOverView,
    GuildBattleFightView,
    GuildBattleResultView,
    GuildBattleRewardView,
    GuildBattleService,
    individual_participations,
)
from asterion.application.guild_battle_locks import character_roster_locked
from asterion.application.guild_upkeep import has_cooperative_commitment
from asterion.application.guilds import GuildError, GuildService
from asterion.domain.combat import withdraw_fighter
from asterion.domain.guild_battle import TURN_TTL
from asterion.infrastructure.db.models import (
    Account,
    AccountLink,
    AccountRiskFlag,
    Character,
    GameActivity,
    Guild,
    GuildBattle,
    GuildBattleFight,
    GuildBattleFightMember,
    GuildBattleProfile,
    GuildBattleRegistration,
    GuildMember,
    GuildProject,
    OutboxMessage,
)

D = Decimal
# Wednesday 2026-11-11, 21:00 in Sao Paulo.
START = datetime(2026, 11, 12, 0, 0, tzinfo=UTC)
# Inscrição: 20:30 a 21:00. O pareamento e o início acontecem às 21:00, sem confirmação.
REGISTER = START - timedelta(minutes=20)
PAIR = START

# Seven members per Guild: actor ids n01..n07, the first one is the Leader.
GUILDS = {"Aurora": ("AUR", 910000), "Brasas": ("BRA", 920000), "Cinzas": ("CIN", 930000)}


def _actor(guild: str, index: int) -> int:
    return GUILDS[guild][1] + index


async def _seed(database, guilds=("Aurora", "Brasas"), level: int = 30) -> None:
    async with database[1].begin() as session:
        for name in guilds:
            tag, _base = GUILDS[name]
            guild = Guild(server_id="ocaso", name=name, tag=tag)
            session.add(guild)
            await session.flush()
            for index in range(1, 8):
                actor = _actor(name, index)
                session.add(Account(telegram_id=actor))
                character = Character(
                    telegram_id=actor,
                    server_id="ocaso",
                    name=f"{tag.title()}{chr(96 + index)}",
                    race="remanescente",
                    character_class="sentinela",
                    stage="menu",
                    ruleset_version="tdo-1.0.15",
                    level=level,
                    hp=D("7"),
                    max_hp=D("100"),
                    vigor=100,
                    max_vigor=100,
                )
                session.add(character)
                await session.flush()
                when = START - timedelta(days=30)
                session.add(
                    GuildMember(
                        character_id=character.id,
                        guild_id=guild.id,
                        role="leader" if index == 1 else "member",
                        joined_at=when,
                        role_since=when,
                    )
                )


def _service(database) -> GuildBattleService:
    return GuildBattleService(database[1], "ocaso")


async def _code(awaitable) -> str:
    with pytest.raises((GuildBattleError, GuildError)) as error:
        await awaitable
    return error.value.code


async def _ids(database, guild: str) -> list:
    async with database[1]() as session:
        rows = []
        for index in range(1, 8):
            rows.append(
                await session.scalar(
                    select(Character.id).where(Character.telegram_id == _actor(guild, index))
                )
            )
        return rows


async def _register(database, service, guild: str, *, champion: int = 0):
    """Front I: members 1-2, Front II: members 3-5, reserves 6-7."""
    ids = await _ids(database, guild)
    return await service.register(
        _actor(guild, 1),
        front_1=tuple(ids[0:2]),
        front_2=tuple(ids[2:5]),
        champion=ids[champion],
        reserves=tuple(ids[5:7]),
        now=REGISTER,
    )


async def _fights(database) -> dict[str, GuildBattleFight]:
    async with database[1]() as session:
        return {row.kind: row for row in (await session.scalars(select(GuildBattleFight))).all()}


async def _finish(database, service, kind: str, losing_side: str | None, now) -> list:
    """Drive one active fight to a result through the service's own settlement."""
    fight = (await _fights(database))[kind]
    return await _finish_fight(database, service, fight.id, losing_side, now)


async def _finish_fight(database, service, fight_id, losing_side: str | None, now) -> list:
    async with database[1].begin() as session:
        fight = await session.get(GuildBattleFight, fight_id, with_for_update=True)
        members = await service._fight_members(session, fight.id)
        combat = service._decode(fight)
        if losing_side is None:
            combat = deepcopy(combat)
            for fighter in combat.fighters.values():
                fighter.hp = D(0)
            combat.result = "defeat"
            combat.version += 1
        else:
            for member in members:
                if member.side == losing_side:
                    combat = withdraw_fighter(combat, member.actor_key)
        assert combat.result
        return await service._advance(session, fight, members, combat, now)


async def _active_activities(database) -> set[int]:
    async with database[1]() as session:
        rows = (
            await session.execute(
                select(Character.telegram_id)
                .join(GameActivity, GameActivity.character_id == Character.id)
                .where(GameActivity.status == "active")
            )
        ).all()
        return {row[0] for row in rows}


@pytest.mark.asyncio
async def test_registration_rules(database):
    await _seed(database)
    service = _service(database)
    ids = await _ids(database, "Aurora")
    assert await _code(
        service.register(
            _actor("Aurora", 2), front_1=tuple(ids[0:2]), front_2=tuple(ids[2:5]),
            champion=ids[0], now=REGISTER,
        )
    ) == "no_permission"  # fmt: skip
    assert await _code(
        service.register(
            _actor("Aurora", 1), front_1=tuple(ids[0:3]), front_2=tuple(ids[3:5]),
            champion=ids[0], now=REGISTER,
        )
    ) == "invalid_roster"  # fmt: skip
    assert await _code(
        service.register(
            _actor("Aurora", 1), front_1=tuple(ids[0:2]), front_2=tuple(ids[2:5]),
            champion=ids[5], reserves=(ids[5],), now=REGISTER,
        )
    ) == "invalid_roster"  # fmt: skip
    brasas = await _ids(database, "Brasas")
    assert await _code(
        service.register(
            _actor("Aurora", 1), front_1=(ids[0], brasas[0]), front_2=tuple(ids[2:5]),
            champion=ids[0], now=REGISTER,
        )
    ) == "member_ineligible"  # fmt: skip
    # Decisão do autor 2026-11-26 §34.1: sem requisito de nível; Nv.1 pode lutar.
    async with database[1].begin() as session:
        (await session.get(Character, ids[4])).level = 1
    assert await _code(
        service.register(
            _actor("Aurora", 1), front_1=tuple(ids[0:2]), front_2=tuple(ids[2:5]),
            champion=ids[0], now=PAIR,
        )
    ) == "registration_closed"  # fmt: skip
    assert await _code(
        service.register(
            _actor("Aurora", 1), front_1=tuple(ids[0:2]), front_2=tuple(ids[2:5]),
            champion=ids[0], now=START - timedelta(minutes=31),
        )
    ) == "registration_closed"  # Opens only at 20:30.  # fmt: skip

    view = await _register(database, service, "Aurora")
    assert view.status == "registered" and len(view.roster) == 7
    assert [row.is_champion for row in view.roster].count(True) == 1
    # Replacing the roster keeps one registration; cancel frees the Guild.
    view = await _register(database, service, "Aurora", champion=3)
    assert next(row for row in view.roster if row.is_champion).character_id == ids[3]
    async with database[1]() as session:
        guild_id = (await session.get(GuildMember, ids[0])).guild_id
        assert await has_cooperative_commitment(session, guild_id)
    await service.cancel_registration(_actor("Aurora", 1), now=REGISTER)
    assert await service.registration(_actor("Aurora", 1)) is None
    async with database[1]() as session:
        assert not await has_cooperative_commitment(session, guild_id)


@pytest.mark.asyncio
async def test_tie_goes_to_champion_and_settles_ratings(database):
    await _seed(database)
    service = _service(database)
    guilds = GuildService(database[1], "ocaso")
    await _register(database, service, "Aurora", champion=2)  # Champion in Front II.
    await _register(database, service, "Brasas", champion=0)  # Champion in Front I.
    aurora = await _ids(database, "Aurora")
    # Before pairing the roster may still change Guild. Aurora loses its second Front I
    # combatant, Brasas its second Front II one, and both lose the reserves: those two
    # Fronts have nobody to field, so they are 1-1 and the Champions decide.
    for index in (2, 6, 7):
        await guilds.leave(_actor("Aurora", index), now=REGISTER)
    for index in (5, 6, 7):
        await guilds.leave(_actor("Brasas", index), now=REGISTER)
    async with database[1].begin() as session:
        session.add(
            AccountLink(
                account_a=min(_actor("Aurora", 3), _actor("Brasas", 1)),
                account_b=max(_actor("Aurora", 3), _actor("Brasas", 1)),
            )
        )
    assert await service.run_maintenance(now=PAIR - timedelta(seconds=1)) == []
    notices = await service.run_maintenance(now=PAIR)
    view = await service.registration(_actor("Aurora", 1))
    assert view.status == "paired" and view.opponent_name == "Brasas"

    async with database[1]() as session:
        assert await character_roster_locked(session, aurora[0])
    assert await _code(guilds.leave(_actor("Aurora", 3), now=PAIR)) == (
        "guild_battle_roster_locked"
    )
    assert await _code(guilds.remove_member(_actor("Aurora", 1), aurora[3], now=PAIR)) == (
        "guild_battle_roster_locked"
    )

    async with database[1]() as session:
        blocker = await find_combat_configuration_blocker(session, aurora[2])
        assert blocker is not None and blocker.content_id == "guild_battle"

    async with database[1]() as session:
        battle = await session.scalar(select(GuildBattle))
        aurora_guild = (await session.get(GuildMember, aurora[0])).guild_id
    aurora_side = "a" if battle.guild_a_id == aurora_guild else "b"
    brasas_side = "b" if aurora_side == "a" else "a"
    fights = await _fights(database)
    assert fights["front_1"].end_reason == "no_show"
    assert fights["front_1"].winner_side == brasas_side
    assert fights["front_2"].end_reason == "no_show"
    assert fights["front_2"].winner_side == aurora_side
    champion = fights["champion"]
    assert champion.status == "active"
    assert any(isinstance(item.view, GuildBattleFightView) for item in notices)
    # Only the two Champions keep the configuration lock now.
    assert await _active_activities(database) == {_actor("Aurora", 3), _actor("Brasas", 1)}
    async with database[1]() as session:
        flags = (await session.scalars(select(AccountRiskFlag))).all()
        assert [flag.activity_kind for flag in flags] == ["guild_battle"]
        assert flags[0].activity_reference == f"guild_battle:{champion.id.hex}"
        battle = await session.scalar(select(GuildBattle))
        assert battle.status == "champion" and battle.points_a == battle.points_b == 1

    async with database[1]() as session:
        champion_side = await session.scalar(
            select(GuildBattleFightMember.side).where(
                GuildBattleFightMember.character_id == aurora[2]
            )
        )
    losing = "b" if champion_side == "a" else "a"
    notices = await _finish(database, service, "champion", losing, START + timedelta(minutes=5))
    results = [item.view for item in notices if isinstance(item.view, GuildBattleResultView)]
    aurora_view = next(v for v in results if v.guild_name == "Aurora")
    assert aurora_view.outcome == "win" and aurora_view.opponent_name == "Brasas"
    assert (aurora_view.rating_before, aurora_view.rating_after) == (1500, 1524)
    assert await _active_activities(database) == set()
    async with database[1]() as session:
        profiles = {
            row.guild_id: row for row in (await session.scalars(select(GuildBattleProfile))).all()
        }
        battle = await session.scalar(select(GuildBattle))
        assert battle.status == "finished"
        winner = profiles[battle.guild_a_id if champion_side == "a" else battle.guild_b_id]
        loser = profiles[battle.guild_b_id if champion_side == "a" else battle.guild_a_id]
        assert (winner.points, winner.wins, winner.rating, winner.real_battles) == (3, 1, 1524, 1)
        assert (loser.points, loser.losses, loser.rating) == (0, 1, 1476)
        statuses = set((await session.scalars(select(GuildBattleRegistration.status))).all())
        assert statuses == {"finished"}
        assert not await character_roster_locked(session, aurora[1])
        assert await individual_participations(session, aurora[2], "ocaso") == 1
        assert await individual_participations(session, aurora[1], "ocaso") == 0
    standings = await service.standings()
    assert [row.guild_name for row in standings] == ["Aurora", "Brasas"]
    assert not standings[0].reward_eligible
    # The roster is free again.
    await guilds.leave(_actor("Aurora", 4), now=START + timedelta(minutes=6))


@pytest.mark.asyncio
async def test_real_fronts_with_afk_withdrawal_and_draw(database):
    await _seed(database)
    service = _service(database)
    await _register(database, service, "Aurora", champion=0)
    await _register(database, service, "Brasas", champion=0)
    await service.run_maintenance(now=PAIR)
    fights = await _fights(database)
    assert fights["front_1"].status == fights["front_2"].status == "active"
    assert "champion" not in fights
    async with database[1]() as session:
        sizes = {
            kind: len(
                (
                    await session.scalars(
                        select(GuildBattleFightMember).where(
                            GuildBattleFightMember.fight_id == fight.id
                        )
                    )
                ).all()
            )
            for kind, fight in fights.items()
        }
    assert sizes == {"front_1": 4, "front_2": 6}

    # Nobody chose in time. Only the player who already had one absence is withdrawn;
    # the others lose the action, and the round resolves once for everybody.
    front = fights["front_2"]
    async with database[1].begin() as session:
        key = "a1"
        member = await session.scalar(
            select(GuildBattleFightMember).where(
                GuildBattleFightMember.fight_id == front.id,
                GuildBattleFightMember.actor_key == key,
            )
        )
        member.consecutive_timeouts = 1
        member.total_timeouts = 1
    await service.run_maintenance(now=front.deadline_at)
    async with database[1]() as session:
        member = await session.scalar(
            select(GuildBattleFightMember).where(
                GuildBattleFightMember.fight_id == front.id,
                GuildBattleFightMember.actor_key == key,
            )
        )
        front = await session.get(GuildBattleFight, front.id)
        assert member.withdrawn_at is not None
        assert front.status == "active"
        assert service._decode(front).fighters[key].hp == 0
        assert front.deadline_at == member.withdrawn_at + TURN_TTL
        assert service._decode(front).round == 2
        others = (
            await session.scalars(
                select(GuildBattleFightMember).where(
                    GuildBattleFightMember.fight_id == front.id,
                    GuildBattleFightMember.actor_key != key,
                )
            )
        ).all()
        assert {(row.total_timeouts, row.withdrawn_at) for row in others} == {(1, None)}

    later = START + timedelta(minutes=3)
    await _finish(database, service, "front_1", "b", later)
    active = await _active_activities(database)
    # Front I ended: its non-Champion members are free, both Champions stay locked.
    assert _actor("Aurora", 2) not in active and _actor("Brasas", 2) not in active
    assert {_actor("Aurora", 1), _actor("Brasas", 1)} <= active
    notices = await _finish(database, service, "front_2", None, later)
    async with database[1]() as session:
        battle = await session.scalar(select(GuildBattle))
        assert battle.status == "finished"
        assert (battle.points_a, battle.points_b) == (D("1.5"), D("0.5"))
        assert battle.winner_side == "a"
    assert "champion" not in await _fights(database)
    assert any(isinstance(item.view, GuildBattleResultView) for item in notices)
    assert await _active_activities(database) == set()


@pytest.mark.asyncio
async def test_reserve_replaces_a_departed_combatant_and_champion_draw(database):
    await _seed(database)
    service = _service(database)
    guilds = GuildService(database[1], "ocaso")
    await _register(database, service, "Aurora", champion=1)
    await _register(database, service, "Brasas", champion=0)
    aurora = await _ids(database, "Aurora")
    # The Champion of Front I leaves before pairing: a reserve takes the slot
    # and inherits the Champion role, with no confirmation step.
    await guilds.leave(_actor("Aurora", 2), now=REGISTER)
    await service.run_maintenance(now=PAIR)
    view = await service.registration(_actor("Aurora", 1))
    champion = next(row for row in view.roster if row.is_champion and not row.replaced)
    assert champion.character_id in (aurora[5], aurora[6]) and champion.slot == "front_1"
    reserve_id = champion.character_id
    later = START + timedelta(minutes=2)
    await _finish(database, service, "front_1", "b", later)
    await _finish(database, service, "front_2", "a", later)
    assert (await _fights(database))["champion"].status == "active"
    # Simultaneous death of the Champions: the whole battle is a draw.
    await _finish(database, service, "champion", None, later)
    async with database[1]() as session:
        battle = await session.scalar(select(GuildBattle))
        assert battle.status == "finished" and battle.winner_side is None
        profiles = (await session.scalars(select(GuildBattleProfile))).all()
        assert {(p.points, p.draws, p.rating) for p in profiles} == {(1, 1, 1500)}
        assert await individual_participations(session, reserve_id, "ocaso") == 1


@pytest.mark.asyncio
async def test_trio_plays_three_battles_in_sequence_and_dissolution_waits(database):
    guilds = ("Aurora", "Brasas", "Cinzas")
    await _seed(database, guilds=guilds)
    service = _service(database)
    for name in guilds:
        await _register(database, service, name)
    async with database[1].begin() as session:
        ids = {}
        for position, name in enumerate(guilds):
            guild = await session.scalar(select(Guild).where(Guild.name == name))
            ids[name] = guild.id
            session.add(
                GuildBattleProfile(guild_id=guild.id, server_id="ocaso", rating=1700 - position)
            )
        for level in (1, 2):  # Salão de Guerra II: 11 Coroas per combatant.
            session.add(
                GuildProject(
                    guild_id=ids["Aurora"], kind="war_hall", level=level, status="completed",
                    cost=1, funded=1, started_at=REGISTER,
                )  # fmt: skip
            )
        guild = await session.get(Guild, ids["Cinzas"])
        guild.dissolution_requested_at = guild.dissolution_due_at = REGISTER
    before = await _crowns(database)
    started = await service.run_maintenance(now=PAIR)
    order = [("Aurora", "Brasas"), ("Brasas", "Cinzas"), ("Cinzas", "Aurora")]
    trio = [n for n in started if getattr(n.view, "code", None) == "trio"]
    assert {n.telegram_id // 100 for n in trio} == {_actor(name, 1) // 100 for name in guilds}
    assert [tuple(name for _, name in match) for match in trio[0].view.matches] == order

    for index, (first, second) in enumerate(order):
        now = PAIR + timedelta(minutes=5 * index)
        notices = started if index == 0 else await service.run_maintenance(now=now)
        async with database[1]() as session:
            rows = (await session.scalars(select(GuildBattle))).all()
            running = [row for row in rows if row.status == "fronts"]
            # Never two at once: nobody can be in two fights.
            assert len(rows) == 3 and len(running) == 1
            battle = running[0]
            assert (battle.guild_a_id, battle.guild_b_id) == (ids[first], ids[second])
            assert await has_cooperative_commitment(session, ids["Cinzas"])
            fights = (
                await session.scalars(
                    select(GuildBattleFight).where(GuildBattleFight.battle_id == battle.id)
                )
            ).all()
            assert not any(row.absent_a or row.absent_b for row in fights)
        opened = {n.telegram_id for n in notices if isinstance(n.view, GuildBattleFightView)}
        fighting = {_actor(name, number) for name in (first, second) for number in range(1, 6)}
        assert opened == fighting
        # The configuration lock is taken again for the second battle.
        assert fighting <= await _active_activities(database)
        await GuildService(database[1], "ocaso").run_maintenance(now=now)
        ended = []
        for fight in fights:
            ended += await _finish_fight(database, service, fight.id, "b", now)
        rewards = [n.view for n in ended if isinstance(n.view, GuildBattleRewardView)]
        assert {view.points for view in rewards if view.guild_name == first} == {D("1.5")}

    async with database[1]() as session:
        for name in guilds:
            profile = await session.get(GuildBattleProfile, ids[name])
            # One victory and one defeat: the average of 3 and 0, and one real battle.
            assert (profile.points, profile.real_battles, profile.byes) == (D("1.5"), 1, 0)
            assert (profile.wins, profile.losses, profile.career_real_battles) == (1, 1, 2)
        registrations = (await session.scalars(select(GuildBattleRegistration))).all()
        assert {row.status for row in registrations} == {"finished"}
        character = (await _ids(database, "Aurora"))[0]
        assert await individual_participations(session, character, "ocaso") == 1
    assert await _active_activities(database) == set()
    # Salão de Guerra: two battles in the night, paid once to each combatant.
    after = await _crowns(database)
    gained = {key: after[key] - before[key] for key in after if after[key] != before[key]}
    assert gained == {_actor("Aurora", number): 11 for number in range(1, 6)}


async def _crowns(database) -> dict[int, int]:
    async with database[1]() as session:
        return dict(
            (await session.execute(select(Character.telegram_id, Character.crowns))).all()
        )


@pytest.mark.asyncio
async def test_a_guild_alone_has_no_battle(database):
    await _seed(database, guilds=("Aurora",))
    service = _service(database)
    await _register(database, service, "Aurora")
    notices = await service.run_maintenance(now=PAIR)
    assert {n.view.code for n in notices} == {"bye"}
    async with database[1]() as session:
        assert (await session.scalars(select(GuildBattle))).all() == []


@pytest.mark.asyncio
async def test_front_plays_simultaneously_and_resolves_when_all_have_chosen(database):
    await _seed(database)
    service = _service(database)
    await _register(database, service, "Aurora")
    await _register(database, service, "Brasas")
    await service.run_maintenance(now=PAIR)
    front = (await _fights(database))["front_1"]
    assert front.deadline_at == PAIR + timedelta(seconds=30)
    async with database[1]() as session:
        members = {
            row.actor_key: row.account_id
            for row in (
                await session.scalars(
                    select(GuildBattleFightMember).where(
                        GuildBattleFightMember.fight_id == front.id
                    )
                )
            ).all()
        }
    # Everybody may act at once, from the first second.
    for account in members.values():
        view = await service.foreground(account, now=START)
        assert isinstance(view, GuildBattleFightView) and view.my_turn and not view.ready
    version = front.state_version
    first, *others = members
    await service.action(members[first], front.id, version + 9, 0, "d0", now=START)
    assert not (await service.foreground(members[first], now=START)).ready
    outcome = await service.action(members[first], front.id, version, 0, "d0", now=START)
    # Choosing changes only the own screen: no round, no message to anybody.
    assert not outcome.notices and not outcome.view.my_turn
    assert outcome.view.choice[0] == "attack" and outcome.view.ready == {first}
    # A second pick in the same round is ignored.
    again = await service.action(members[first], front.id, version, 1, "x", now=START)
    assert again.view.choice == outcome.view.choice
    waiting = await service.foreground(members[others[0]], now=START)
    # The others see who has chosen, never what.
    assert waiting.my_turn and waiting.choice is None and waiting.ready == {first}
    for key in others[:-1]:
        await service.action(members[key], front.id, version, 0, "d0", now=START)
    assert (await _fights(database))["front_1"].state_version == version
    late = START + timedelta(seconds=12)
    outcome = await service.action(members[others[-1]], front.id, version, 0, "d0", now=late)
    after = (await _fights(database))["front_1"]
    combat = service._decode(after)
    assert combat.round == 2 and after.state_version == version + 1
    assert after.deadline_at == late + timedelta(seconds=30)
    assert {e.actor for e in combat.events if e.action == "attack"} == set(members)
    # Round over: the new round opens for the others, already without choices.
    assert {item.telegram_id for item in outcome.notices} == {members[k] for k in members} - {
        members[others[-1]]
    }
    assert outcome.view.my_turn and not outcome.view.ready
    assert (
        await _code(service.action(_actor("Aurora", 6), front.id, version, 0, "d0", now=START))
        == "not_found"
    )


@pytest.mark.asyncio
async def test_timeout_keeps_the_choices_already_made(database):
    await _seed(database)
    service = _service(database)
    await _register(database, service, "Aurora")
    await _register(database, service, "Brasas")
    await service.run_maintenance(now=PAIR)
    front = (await _fights(database))["front_1"]
    view = await service.foreground(_actor("Aurora", 1), now=START)
    key = view.battle.combat_actor_key
    await service.action(_actor("Aurora", 1), front.id, front.state_version, 0, "d0", now=START)
    await service.run_maintenance(now=PAIR + timedelta(seconds=29))
    assert (await _fights(database))["front_1"].state_version == front.state_version
    await service.run_maintenance(now=PAIR + timedelta(seconds=30))
    combat = service._decode((await _fights(database))["front_1"])
    assert combat.round == 2
    assert [e.actor for e in combat.events if e.action == "attack"] == [key]
    assert len([e for e in combat.events if e.action == "hold"]) == 3


@pytest.mark.asyncio
async def test_surrender_leaves_with_the_round_and_a_whole_team_ends_the_fight(database):
    await _seed(database)
    service = _service(database)
    await _register(database, service, "Aurora")
    await _register(database, service, "Brasas")
    await service.run_maintenance(now=PAIR)
    front = (await _fights(database))["front_1"]
    first, second = _actor("Aurora", 1), _actor("Aurora", 2)
    key = (await service.foreground(first, now=START)).battle.combat_actor_key
    outcome = await service.surrender(first, front.id, now=START)
    # The round is still open: the others only see that this fighter has chosen.
    assert not outcome.view.my_turn and outcome.view.ready == {key}
    assert service._decode((await _fights(database))["front_1"]).fighters[key].hp > 0
    # It cannot be taken back, neither by acting nor by surrendering again.
    await service.action(first, front.id, front.state_version, 0, "d0", now=START)
    await service.surrender(first, front.id, now=START)
    assert (await service.foreground(first, now=START)).ready == {key}
    late = PAIR + timedelta(seconds=30)
    await service.run_maintenance(now=late)
    fight = (await _fights(database))["front_1"]
    assert fight.status == "active" and service._decode(fight).fighters[key].hp == 0
    # Nobody left on this side: the fight ends at once, without waiting for the rivals.
    outcome = await service.surrender(second, front.id, now=late)
    assert isinstance(outcome.view, GuildBattleFightOverView) and outcome.view.outcome == "loss"
    assert (outcome.view.guild_name, outcome.view.opponent_name) == ("Aurora", "Brasas")
    assert (await _fights(database))["front_1"].status == "finished"
    assert (await service.fight_over(second, front.id)).outcome == "loss"
    assert await _code(service.surrender(second, front.id, now=late)) == "not_found"


@pytest.mark.asyncio
async def test_last_blow_delivers_every_final_screen_to_who_gave_it(database):
    await _seed(database)
    service = _service(database)
    await _register(database, service, "Aurora")
    await _register(database, service, "Brasas")
    await service.run_maintenance(now=PAIR)
    async with database[1]() as session:
        battle = await session.scalar(select(GuildBattle))
        aurora_id = (await session.get(GuildMember, (await _ids(database, "Aurora"))[0])).guild_id
    side = "a" if battle.guild_a_id == aurora_id else "b"
    rival = "b" if side == "a" else "a"
    await _finish(database, service, "front_2", rival, START)
    # Front I: one Brasas left, about to fall and unable to dodge.
    async with database[1].begin() as session:
        fight = await session.scalar(
            select(GuildBattleFight).where(GuildBattleFight.kind == "front_1").with_for_update()
        )
        combat = withdraw_fighter(service._decode(fight), f"{rival}2")
        combat.fighters[f"{rival}1"].hp = D(1)
        combat.turn_index = 0
        service._store_combat(fight, combat, START)
        account = next(
            row.account_id
            for row in await service._fight_members(session, fight.id)
            if row.actor_key == f"{rival}1"
        )
    outcome = None
    now = START
    for _ in range(20):
        fight = (await _fights(database))["front_1"]
        if fight.status == "finished":
            break
        for index in (1, 2):
            outcome = await service.action(
                _actor("Aurora", index), fight.id, fight.state_version, 0, "d0", now=now
            )
        now += timedelta(seconds=1)
        outcome = await service.action(
            account, fight.id, fight.state_version, 0, "d0", now=now
        )
        if not isinstance(outcome.view, GuildBattleFightView):
            break
    assert (await _fights(database))["front_1"].status == "finished"
    assert isinstance(outcome.view, GuildBattleFightOverView) and outcome.view.outcome == "loss"
    mine = [i.view for i in outcome.notices if i.telegram_id == account]
    assert [type(view) for view in mine] == [GuildBattleResultView]
    winner = [i.view for i in outcome.notices if i.telegram_id == _actor("Aurora", 1)]
    assert [type(view) for view in winner] == [
        GuildBattleFightOverView, GuildBattleResultView, GuildBattleRewardView,
    ]  # fmt: skip
    assert winner[1].fights == (("front_1", "win"), ("front_2", "win"))
    assert winner[2].points == 3


@pytest.mark.asyncio
async def test_group_notices_once_per_fact(database):
    await _seed(database, guilds=("Aurora", "Brasas", "Cinzas"))
    service = _service(database)

    async def notices() -> list[dict]:
        async with database[1]() as session:
            rows = await session.scalars(
                select(OutboxMessage)
                .where(OutboxMessage.topic == COMMUNITY_TOPIC)
                .order_by(OutboxMessage.created_at)
            )
            return [row.payload for row in rows]

    await service.run_maintenance(now=START - timedelta(minutes=31))
    assert await notices() == []
    await service.run_maintenance(now=REGISTER)
    await service.run_maintenance(now=REGISTER + timedelta(seconds=2))
    assert [row["kind"] for row in await notices()] == ["open"]
    for name in ("Aurora", "Brasas", "Cinzas"):
        await _register(database, service, name)
    await service.run_maintenance(now=PAIR)
    await service.run_maintenance(now=PAIR + timedelta(seconds=2))
    rows = await notices()
    assert [row["kind"] for row in rows] == ["open", "pairing"]
    assert rows[1]["pairs"] == [] and len(rows[1]["trio"]) == 3
    await _finish(database, service, "front_1", "b", START)
    await _finish(database, service, "front_2", "b", START)
    rows = await notices()
    assert [row["kind"] for row in rows] == ["open", "pairing", "result"]
    assert rows[2]["winner"] == "a"
    assert rows[2]["fights"] == [["front_1", "a"], ["front_2", "a"]]


async def test_war_hall_pays_each_combatant_of_its_guild(database):
    await _seed(database)
    service = _service(database)
    async with database[1].begin() as session:
        aurora_id = await session.scalar(select(Guild.id).where(Guild.name == "Aurora"))
        for level in (1, 2):  # Salão de Guerra II: 11 Coroas per combatant.
            session.add(
                GuildProject(
                    guild_id=aurora_id,
                    kind="war_hall",
                    level=level,
                    status="completed",
                    cost=1,
                    funded=1,
                    started_at=REGISTER,
                )
            )
    await _register(database, service, "Aurora")
    await _register(database, service, "Brasas")
    await service.run_maintenance(now=PAIR)
    async with database[1]() as session:
        battle = await session.scalar(select(GuildBattle))
    brasas_side = "b" if battle.guild_a_id == aurora_id else "a"
    await _finish(database, service, "front_1", brasas_side, START + timedelta(minutes=3))
    notices = await _finish(database, service, "front_2", brasas_side, START + timedelta(minutes=4))
    results = {
        item.view.guild_name: item.view
        for item in notices
        if isinstance(item.view, GuildBattleResultView)
    }
    assert results["Aurora"].outcome == "win"
    assert (results["Aurora"].war_hall_crowns, results["Brasas"].war_hall_crowns) == (11, 0)
    async with database[1]() as session:
        crowns = {
            row.telegram_id: row.crowns
            for row in (await session.scalars(select(Character))).all()
        }
    assert [crowns[_actor("Aurora", i)] for i in range(1, 8)] == [11] * 5 + [0, 0]
    assert {crowns[_actor("Brasas", i)] for i in range(1, 8)} == {0}
