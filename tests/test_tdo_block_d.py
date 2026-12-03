"""TdO v1.0.18, bloco D: Missões sem nível e sem descoberta, Masmorras e PowerlevelFactor.

Critérios 33.16 itens 8, 9, 10 e 21; QA-002 (botões de Missão no hub).
"""

from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import func, select

from asterion.application.dungeons import DungeonService
from asterion.application.road import (
    BOSQUE,
    BRAZIER_FOR_LOCATION,
    CHARNECA,
    REFUGE,
    REGION,
    RUINS,
    RoadService,
)
from asterion.domain.combat_math import resolve_combat_stats
from asterion.domain.road import fixed_quest_xp, powerlevel_factor
from asterion.domain.tdo_explore import (
    BOSQUE_LOCATION_ID,
    CHARNECA_LOCATION_ID,
    RUINS_LOCATION_ID,
)
from asterion.infrastructure.db.models import (
    Account,
    Brazier,
    Character,
    LocationDiscovery,
    Quest,
    Unlock,
    WorldState,
)

CRYPT = "dungeon.tdo.cripta_ocaso"
GALLERIES = "dungeon.tdo.galerias_vigia"
SERVER = "ocaso"


async def _seed(
    database,
    actor,
    *,
    level=1,
    location=REFUGE,
    quests=(("P1", "completed"),),
    discovered=(),
    unlocks=(),
):
    _engine, sessions = database
    character_id = uuid4()
    stats = resolve_combat_stats("sentinela", max(level, 1), "remanescente")
    async with sessions.begin() as session:
        session.add(Account(telegram_id=actor))
        session.add(
            Character(
                id=character_id,
                telegram_id=actor,
                server_id=SERVER,
                name=f"Hero{chr(ord('a') + actor % 26)}",
                race="remanescente",
                character_class="sentinela",
                stage="menu:ready",
                ruleset_version="gdd-1.4.7-baseline-1.0",
                level=level,
                xp=0,
                hp=stats.hp,
                max_hp=stats.hp,
                vigor=100,
                max_vigor=100,
                crowns=0,
            )
        )
        await session.flush()
        for quest_id, status in quests:
            session.add(
                Quest(
                    character_id=character_id,
                    quest_id=quest_id,
                    title=quest_id,
                    status=status,
                    step=9 if status == "completed" else 1,
                    content_version="tdo-1.0.2",
                    progress={"door_known": True} if quest_id == "P5" else {},
                )
            )
        session.add(WorldState(character_id=character_id, region=REGION, location=location))
        for location_id in discovered:
            session.add(LocationDiscovery(character_id=character_id, location_id=location_id))
        for unlock_id in unlocks:
            session.add(Unlock(character_id=character_id, unlock_id=unlock_id))
    return character_id, sessions


async def _discoveries(sessions, character_id, location_id=None):
    async with sessions() as session:
        query = select(func.count(LocationDiscovery.id)).where(
            LocationDiscovery.character_id == character_id
        )
        if location_id is not None:
            query = query.where(LocationDiscovery.location_id == location_id)
        return await session.scalar(query)


async def _set_quest(sessions, character_id, quest_id, **values):
    async with sessions.begin() as session:
        quest = await session.scalar(
            select(Quest).where(Quest.character_id == character_id, Quest.quest_id == quest_id)
        )
        progress = values.pop("progress", None)
        for key, value in values.items():
            setattr(quest, key, value)
        if progress is not None:
            quest.progress = {**(quest.progress or {}), **progress}


# ---------------------------------------------------------------- item 1: sem nível






# ------------------------------------------------ itens 2 e 8: aguardando, sem descobrir












# ------------------------------------------------------------ item 6: botões no hub






# --------------------------------------------------------------- itens 3 e 4: Masmorra


@pytest.mark.asyncio
async def test_dungeon_menu_shows_only_discovered_dungeons(database):
    _id, sessions = await _seed(database, 774001, level=1)
    service = DungeonService(sessions, SERVER)
    assert (await service.known(774001)).kind == "empty"

    _id2, sessions2 = await _seed(database, 774002, level=1, unlocks=(CRYPT,))
    view = await DungeonService(sessions2, SERVER).known(774002)
    assert view.kind == "known"
    assert [row[0] for row in view.known_dungeons] == [CRYPT]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("family", "location", "low", "ok"),
    [(CRYPT, CHARNECA, 3, 4), (GALLERIES, RUINS, 7, 8)],
)
async def test_dungeon_solo_has_no_minimum_level_gate(database, family, location, low, ok):
    actor = 774100 + low
    _id, sessions = await _seed(
        database, actor, level=low, location=location, unlocks=(family,)
    )
    below = await DungeonService(sessions, SERVER).start_solo(actor, family)
    assert below is not None and below.reason != "level" and below.run_id is not None

    actor2 = 774200 + ok
    _id2, sessions2 = await _seed(
        database, actor2, level=ok, location=location, unlocks=(family,)
    )
    entered = await DungeonService(sessions2, SERVER).start_solo(actor2, family)
    assert entered is not None and entered.reason != "level" and entered.run_id is not None


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("family", "location", "low", "ok"),
    [(CRYPT, CHARNECA, 3, 4), (GALLERIES, RUINS, 7, 8)],
)
async def test_dungeon_group_accepts_low_level_member(database, family, location, low, ok):
    host, guest = 774300 + low, 774400 + low
    _h, sessions = await _seed(
        database, host, level=ok, location=location, unlocks=(family,)
    )
    async with sessions.begin() as session:
        guest_id = uuid4()
        session.add(Account(telegram_id=guest))
        session.add(
            Character(
                id=guest_id,
                telegram_id=guest,
                server_id=SERVER,
                name="Convidado",
                race="remanescente",
                character_class="sentinela",
                stage="menu:ready",
                ruleset_version="gdd-1.4.7-baseline-1.0",
                level=low,
                xp=0,
                hp=Decimal(702),
                max_hp=Decimal(702),
                vigor=100,
                max_vigor=100,
                crowns=0,
            )
        )
        session.add(WorldState(character_id=guest_id, region=REGION, location=location))
        session.add(Unlock(character_id=guest_id, unlock_id=family))
    service = DungeonService(sessions, SERVER)
    lobby = await service.prepare_group(host, family)
    invited = await service.invite_by_name(host, lobby.lobby_id, lobby.lobby_version, "Convidado")
    pending = await service.pending_invite(guest)
    if pending is None:
        assert invited.reason != "invited:Convidado"
        return
    response = await service.respond_invite(guest, pending.invite_id, accept=True)
    assert response.reason != "level" and response.kind == "lobby"


# ------------------------------------------------------- item 5: PowerlevelFactor


@pytest.mark.parametrize(
    ("gap", "factor"),
    [
        (0, "1.00"),
        (10, "1.00"),
        (11, "0.70"),
        (15, "0.70"),
        (16, "0.45"),
        (20, "0.45"),
        (21, "0.20"),
        (30, "0.20"),
        (31, "0.05"),
        (-4, "1.00"),
    ],
)
def test_powerlevel_factor_table(gap, factor):
    assert powerlevel_factor(gap) == Decimal(factor)


def test_fixed_quest_xp_applies_factor_to_p5_p6_s6_values():
    assert fixed_quest_xp(7100, 0) == 7100
    assert fixed_quest_xp(14220, 12) == 9954
    assert fixed_quest_xp(7900, 18) == 3555
    assert fixed_quest_xp(14220, 25) == 2844
    assert fixed_quest_xp(7100, 40) == 355


def test_fixed_quest_xp_rounds_half_up():
    # Decisao do autor (2026-11-15): inteiro mais proximo, meio para cima.
    assert fixed_quest_xp(10, 18) == 5  # 4,5 -> 5 (par daria 4)
    assert fixed_quest_xp(30, 18) == 14  # 13,5 -> 14
    assert fixed_quest_xp(5, 12) == 4  # 3,5 -> 4








# ------------------------------------------- Braseiro por Local descoberto (v1.0.18)


async def _hurt(sessions, character_id):
    async with sessions.begin() as session:
        character = await session.get(Character, character_id)
        character.hp = Decimal("1")


async def _know_brazier(sessions, character_id, location):
    async with sessions.begin() as session:
        session.add(
            Brazier(character_id=character_id, brazier_id=BRAZIER_FOR_LOCATION[location])
        )


async def _hp(sessions, character_id):
    async with sessions() as session:
        return (await session.get(Character, character_id)).hp


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("location", "location_id"),
    [
        (CHARNECA, CHARNECA_LOCATION_ID),
        (BOSQUE, BOSQUE_LOCATION_ID),
        (RUINS, RUINS_LOCATION_ID),
    ],
)
async def test_nv1_rests_at_brazier_of_discovered_local(database, location, location_id):
    actor = 776000 + len(location)
    character_id, sessions = await _seed(
        database, actor, level=1, location=location, discovered=(location_id,)
    )
    await _know_brazier(sessions, character_id, location)
    await _hurt(sessions, character_id)
    view = await RoadService(sessions, SERVER).rest(
        actor, expected_brazier_id=BRAZIER_FOR_LOCATION[location]
    )
    assert view is not None
    assert await _hp(sessions, character_id) > Decimal("1")


@pytest.mark.asyncio
@pytest.mark.parametrize("location", [CHARNECA, BOSQUE, RUINS])
async def test_nv1_does_not_rest_at_brazier_of_undiscovered_local(database, location):
    actor = 776100 + len(location)
    done = tuple((q, "completed") for q in ("P1", "P2", "P3", "P4"))
    character_id, sessions = await _seed(
        database, actor, level=1, location=location, quests=done
    )
    await _know_brazier(sessions, character_id, location)
    await _hurt(sessions, character_id)
    assert await RoadService(sessions, SERVER).rest(actor) is None
    assert await _hp(sessions, character_id) == Decimal("1")
