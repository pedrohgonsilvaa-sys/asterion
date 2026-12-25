"""Item 6 (decisão 2026-12-10): lobby da masmorra vem da party, party de 1 a 4, Social no HUD."""

from dataclasses import replace
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import delete, func, select, update

from asterion.application.dungeons import (
    PARTY_MAX_SIZE,
    PARTY_MIN_SIZE,
    DungeonService,
    DungeonView,
)
from asterion.application.groups import MAX_GROUP_SIZE, GroupService
from asterion.application.world import WorldView
from asterion.bot.dungeon_ui import FAMILY_KEYS, render_dungeons
from asterion.bot.social_ui import render_links_hub
from asterion.bot.world_ui import render_refuge_dashboard
from asterion.domain.guilds import GUILD_MAX_MEMBERS
from asterion.infrastructure.db.models import (
    DungeonLobby,
    DungeonLobbyMember,
    SocialGroup,
    SocialGroupMember,
    Unlock,
)
from tests.test_dungeon_multiplayer import _seed_party

FAMILY = "dungeon.tdo.cripta_ocaso"


def _callbacks(screen):
    return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


def _labels(screen):
    return [b.text for row in screen.keyboard.inline_keyboard for b in row]


def _roster_view(roster, mask, *, leader=True, blocked=(), reason=None):
    return DungeonView(
        kind="party_roster",
        character_id=uuid4(),
        character_name="Aster",
        level=5,
        location="Refúgio do Ocaso",
        hp=Decimal(100),
        max_hp=Decimal(100),
        vigor=100,
        max_vigor=100,
        family_id=FAMILY,
        dungeon_name="Cripta do Ocaso",
        roster=tuple(roster),
        roster_mask=mask,
        roster_revision=2_147_483_647,
        lobby_leader=leader,
        blocked=tuple(blocked),
        reason=reason,
    )


async def _make_party(sessions, actors):
    groups = GroupService(sessions, "ocaso")
    await groups.create_group(actors[0])
    for index, actor in enumerate(actors[1:], start=2):
        group = await groups.group(actors[0])
        invite = await groups.invite(
            actors[0], f"Hero{chr(96 + index)}", expected_group_revision=group.revision
        )
        await groups.respond_invite(
            actor, invite.invite_id, expected_revision=invite.revision, accept=True
        )
    return groups


# ---- limites: party de 1 a 4, Guilda separada ------------------------------------------


def test_party_size_is_one_to_four_and_guild_is_separate():
    assert (PARTY_MIN_SIZE, PARTY_MAX_SIZE) == (1, 4)
    assert MAX_GROUP_SIZE == PARTY_MAX_SIZE
    assert GUILD_MAX_MEMBERS == 12  # Guilda não é a party: 12 não cabe em 4.


# ---- telas (sem banco) -------------------------------------------------------------------


def test_roster_screen_shows_blocked_name_and_reason_and_solo_button():
    view = _roster_view(
        [("Aster", 5, None, True), ("Berta", 4, "foreground", False)],
        mask=0b11,
        blocked=[("Berta", "foreground")],
        reason="blocked",
    )
    screen = render_dungeons(view)
    assert "👤 <b>Berta</b> · <code>Nv. 4</code>\n🔒 <code>Bloqueado.</code>" in screen.text
    callbacks = _callbacks(screen)
    key = FAMILY_KEYS[FAMILY]
    # O Líder não escolhe mais numa lista: ele inicia e o Grupo é puxado (2026-12-23).
    assert callbacks == [f"dungeon:solo:{key}", f"dungeon:m:{key}", "menu:back"]
    assert all(len(item.encode("utf-8")) <= 64 for item in callbacks)


def test_roster_screen_for_non_leader_has_no_start_button():
    view = _roster_view([("Aster", 5, None, True), ("Berta", 4, None, False)], 0b11, leader=False)
    callbacks = _callbacks(render_dungeons(view))
    assert callbacks == ["dungeon:m:c", "menu:back"]


def test_detail_without_party_offers_to_invite_and_see_invites():
    view = replace(_roster_view([], 0), kind="detail", reason="no_party")
    screen = render_dungeons(view)
    callbacks = _callbacks(screen)
    assert "group:root" not in callbacks
    assert "group:pick" in callbacks and "group:inbox" in callbacks


# ---- Social no HUD, com as cinco abas ---------------------------------------------------


def test_hud_has_social_and_social_has_five_tabs():
    view = WorldView(
        kind="menu",
        character_id=uuid4(),
        name="Aster",
        race="remanescente",
        character_class="sentinela",
        hp=100,
        max_hp=100,
        vigor=100,
        max_vigor=100,
        xp=0,
        region="Terras do Ocaso",
        location="Refúgio do Ocaso",
    )
    hud = render_refuge_dashboard(view)
    assert "links:root" in _callbacks(hud)
    assert "🤝 Social" in _labels(hud)
    hub = render_links_hub()
    assert _labels(hub)[:5] == [
        "👥 Amigos", "🛡️ Grupo", "📩 Pedidos", "🕯️ Recentes", "🔎 Buscar Jogador",
    ]
    assert _callbacks(hub)[:5] == [
        "so:friends", "group:root", "so:requests", "so:recents", "so:search"
    ]


# ---- lobby alimentado pela party (banco) ------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("size", (2, 3, 4))
async def test_party_lobby_enters_together_and_party_survives(database, size):
    actors = tuple(783000 + index for index in range(size))
    sessions, _ids = await _seed_party(database, actors)
    groups = await _make_party(sessions, actors)
    service = DungeonService(sessions, "ocaso")

    roster = await service.party_roster(actors[0], FAMILY)
    assert roster.kind == "party_roster" and len(roster.roster) == size
    assert all(blocker is None for _n, _l, blocker, _c in roster.roster)
    assert roster.roster_mask == (1 << size) - 1

    lobby = await service.open_party_lobby(
        actors[0], FAMILY, roster.roster_mask, roster.roster_revision
    )
    assert lobby.kind == "lobby" and len(lobby.invited) == size - 1
    latest = lobby
    for actor in actors[1:]:
        pending = await service.pending_invite(actor)
        latest = await service.respond_invite(actor, pending.invite_id, accept=True)
        assert latest.kind == "lobby"
    for actor in actors:
        latest = await service.confirm_entry(actor, lobby.lobby_id, latest.lobby_version)
    assert latest is not None and latest.run_id is not None

    group = await groups.group(actors[0])
    assert group is not None and len(group.members) == size


async def _enter_together(service, actors):
    roster = await service.party_roster(actors[0], FAMILY)
    assert all(blocker is None for _n, _l, blocker, _c in roster.roster)
    lobby = await service.open_party_lobby(
        actors[0], FAMILY, roster.roster_mask, roster.roster_revision
    )
    assert lobby.kind == "lobby"
    latest = lobby
    for actor in actors[1:]:
        pending = await service.pending_invite(actor)
        latest = await service.respond_invite(actor, pending.invite_id, accept=True)
    for actor in actors:
        latest = await service.confirm_entry(actor, lobby.lobby_id, latest.lobby_version)
    assert latest is not None and latest.run_id is not None
    return latest


@pytest.mark.asyncio
@pytest.mark.parametrize("old_room", (False, True))
async def test_party_can_enter_again_after_the_first_run_ends(database, old_room):
    """O lobby da primeira entrada fica "started" e não pode travar a segunda."""
    actors = (783150, 783151)
    sessions, _ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    service = DungeonService(sessions, "ocaso")
    first = await _enter_together(service, actors)

    running = await service.party_roster(actors[0], FAMILY)
    assert [blocker for _n, _l, blocker, _c in running.roster] == ["foreground", "foreground"]
    for actor in actors:
        view = await service.resume(actor)
        out = await service.abandon(actor, view.run_id, view.state_version)
        assert out.kind in {"left", "failed"}  # o último a sair encerra a Masmorra

    if old_room:
        # Como as salas anteriores à correção ficaram gravadas no banco.
        async with sessions.begin() as session:
            await session.execute(update(DungeonLobbyMember).values(status="confirmed"))

    second = await _enter_together(service, actors)
    assert second.run_id != first.run_id


@pytest.mark.asyncio
async def test_party_of_one_leader_alone_enters_solo(database):
    actors = (783100, 783101)
    sessions, _ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    service = DungeonService(sessions, "ocaso")
    roster = await service.party_roster(actors[0], FAMILY)

    view = await service.open_party_lobby(actors[0], FAMILY, 0b1, roster.roster_revision)

    assert view is not None and view.run_id is not None
    async with sessions() as session:
        assert await session.scalar(select(func.count(DungeonLobby.id))) == 0
        assert await session.scalar(select(func.count(SocialGroupMember.character_id))) == 2
        assert await session.scalar(
            select(func.count(SocialGroup.id)).where(SocialGroup.status == "active")
        ) == 1


@pytest.mark.asyncio
async def test_blocked_member_is_named_with_reason_and_no_lobby_is_created(database):
    actors = (783200, 783201, 783202)
    sessions, ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    async with sessions.begin() as session:
        await session.execute(
            delete(Unlock).where(Unlock.character_id == ids[1], Unlock.unlock_id == FAMILY)
        )
    service = DungeonService(sessions, "ocaso")
    roster = await service.party_roster(actors[0], FAMILY)
    assert [blocker for _n, _l, blocker, _c in roster.roster] == [None, "discovery", None]

    view = await service.open_party_lobby(
        actors[0], FAMILY, roster.roster_mask, roster.roster_revision
    )

    assert view.kind == "party_roster" and view.reason == "blocked"
    assert view.blocked == (("Herob", "discovery"),)
    async with sessions() as session:
        assert await session.scalar(select(func.count(DungeonLobby.id))) == 0
    # Sem remoção silenciosa: o Líder desmarca o bloqueado e segue com os outros.
    view = await service.open_party_lobby(actors[0], FAMILY, 0b101, roster.roster_revision)
    assert view.kind == "lobby" and len(view.invited) == 1


@pytest.mark.asyncio
async def test_without_party_or_without_leadership_the_lobby_does_not_open(database):
    actors = (783300, 783301)
    sessions, _ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    alone = await service.party_roster(actors[0], FAMILY)
    assert alone.kind == "detail" and alone.reason == "no_party"

    await _make_party(sessions, actors)
    roster = await service.party_roster(actors[1], FAMILY)
    view = await service.open_party_lobby(actors[1], FAMILY, 0b11, roster.roster_revision)
    assert view.kind == "party_roster" and view.reason == "party_leader"
    async with sessions() as session:
        assert await session.scalar(select(func.count(DungeonLobby.id))) == 0


@pytest.mark.asyncio
async def test_entry_waits_for_pending_party_invites(database):
    actors = (783400, 783401, 783402)
    sessions, _ids = await _seed_party(database, actors)
    await _make_party(sessions, actors)
    service = DungeonService(sessions, "ocaso")
    roster = await service.party_roster(actors[0], FAMILY)
    lobby = await service.open_party_lobby(
        actors[0], FAMILY, roster.roster_mask, roster.roster_revision
    )
    pending = await service.pending_invite(actors[1])
    joined = await service.respond_invite(actors[1], pending.invite_id, accept=True)
    latest = await service.confirm_entry(actors[0], lobby.lobby_id, joined.lobby_version)
    latest = await service.confirm_entry(actors[1], lobby.lobby_id, latest.lobby_version)

    assert latest.kind == "lobby" and latest.reason == "pending_invites"
    assert latest.run_id is None
