"""Party etapa 1: Seguir o Líder, Flagelo em grupo, HUD e avisos de confirmação."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramForbiddenError
from aiogram.methods import EditMessageText, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage
from sqlalchemy import select, update

from asterion.application.flagelos import FlageloService
from asterion.application.groups import (
    AWAY_AFTER,
    ActivityParticipantView,
    ActivityProposalView,
    GroupMemberView,
    GroupService,
    GroupView,
)
from asterion.bot.flagelo_handlers import flagelo_router
from asterion.bot.groups_handlers import groups_router
from asterion.bot.groups_ui import render_call_waiting, render_group
from asterion.bot.refuge_hud import RefugeHud
from asterion.domain import flagelos as fl
from asterion.infrastructure.db.models import (
    Character,
    FlageloParticipant,
    GameActivity,
    SocialGroupMember,
)
from tests.test_creation_ui import callback_update
from tests.test_flagelos_service import SERVER, T0, FakeSimulator, _characters, _fill
from tests.test_refuge_hud import _buttons, _screen


class _Client:
    def __init__(self, database, blocked=()):
        self.groups = GroupService(database[1], SERVER)
        self.flagelos = FlageloService(database[1], SERVER, FakeSimulator())
        self.dispatcher = Dispatcher(disable_fsm=True)
        self.dispatcher.include_router(flagelo_router(self.flagelos, {}, self.groups))
        self.dispatcher.include_router(groups_router(self.groups, {}))
        self.bot = Bot("123456:local-test-token")
        self.sent: list = []
        self.update_id = 0

        async def respond(_bot, method, **_kwargs):
            if isinstance(method, (SendMessage, EditMessageText)):
                if isinstance(method, SendMessage) and method.chat_id in blocked:
                    raise TelegramForbiddenError(method=method, message="blocked")
                self.sent.append(method)
                return TelegramMessage(
                    message_id=getattr(method, "message_id", None) or 900 + len(self.sent),
                    date=1,
                    chat=Chat(id=method.chat_id or 1, type="private"),
                    from_user=User(id=123456, is_bot=True, first_name="Asterion"),
                    text=method.text,
                )
            return True

        self.bot.session.make_request = AsyncMock(side_effect=respond)

    async def click(self, actor, data):
        self.update_id += 1
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, update_id=self.update_id, actor=actor)
        )

    def messages(self, actor):
        return [m for m in self.sent if isinstance(m, SendMessage) and m.chat_id == actor]


def _data(method):
    return [b.callback_data for row in method.reply_markup.inline_keyboard for b in row]


async def _party(database, client, size=3):
    """Líder primeiro; todos presentes e ninguém seguindo."""
    people = await _characters(database, size)
    actors = [actor for actor, _ in people]
    async with database[1]() as session:
        names = {
            c.telegram_id: c.name
            for c in (
                await session.scalars(select(Character).where(Character.telegram_id.in_(actors)))
            )
        }
    for actor in actors[1:]:
        group = await client.groups.open_group(actors[0])
        invite = await client.groups.invite(
            actors[0], names[actor], expected_group_revision=group.revision
        )
        await client.groups.respond_invite(
            actor, invite.invite_id, expected_revision=invite.revision, accept=True
        )
    return actors, dict(people)


async def _awake(database, client):
    await _fill(database, client.flagelos, "tdo", fl.THRESHOLD)
    _, spawned = await client.flagelos.apply_contributions(now=T0)
    assert len(spawned) == 1


async def test_follow_leader_starts_off_and_toggles_on_the_screen(database):
    client = _Client(database)
    (leader, member), _ = await _party(database, client, 2)
    before = await client.groups.group(leader)
    assert not any(m.follows_leader for m in before.members)

    await client.click(member, "group:root")
    assert "group:follow:on" in _data(client.sent[-1])
    await client.click(member, "group:follow:on")
    assert "group:follow:off" in _data(client.sent[-1])
    after = await client.groups.group(leader)
    assert [m.follows_leader for m in after.members] == [False, True]
    assert after.revision == before.revision  # os botões abertos dos outros seguem valendo

    await client.click(leader, "group:root")
    assert not any("group:follow" in data for data in _data(client.sent[-1]))


async def test_leader_pulls_follower_and_invites_the_other(database):
    client = _Client(database)
    (leader, follower, other), _ = await _party(database, client)
    await client.groups.set_follow_leader(follower, True)
    await _awake(database, client)

    await client.click(leader, "flg:enter")

    assert await client.flagelos.fighting(leader)
    assert await client.flagelos.fighting(follower)
    assert not await client.flagelos.fighting(other)
    (fight,) = client.messages(follower)
    assert any(data.startswith("flg:a:atk:") for data in _data(fight))
    (invite,) = client.messages(other)
    assert _data(invite) == ["flg:enter", "group:dismiss"]
    assert invite.text.startswith("🔥 ")
    assert "chamou você para enfrentar o Flagelo." in invite.text
    (summary,) = client.messages(leader)
    assert summary.text.startswith("👥 Grupo\n\n")
    assert "entrou com você." in summary.text and "recebeu o convite." in summary.text

    # Reabrir a luta não chama o Grupo de novo.
    sent = len(client.messages(follower)) + len(client.messages(other))
    await client.click(leader, "flg:enter")
    assert len(client.messages(follower)) + len(client.messages(other)) == sent

    # O convite funciona para quem não segue.
    await client.click(other, "flg:enter")
    assert await client.flagelos.fighting(other)


async def test_member_who_is_not_leader_pulls_nobody(database):
    client = _Client(database)
    (leader, member), _ = await _party(database, client, 2)
    await client.groups.set_follow_leader(member, True)
    await _awake(database, client)
    await client.click(member, "flg:enter")
    assert await client.flagelos.fighting(member)
    assert not await client.flagelos.fighting(leader)
    assert client.messages(leader) == []


async def test_busy_down_and_away_followers_are_never_pulled(database):
    client = _Client(database)
    (leader, busy, down, away), ids = await _party(database, client, 4)
    for actor in (busy, down, away):
        await client.groups.set_follow_leader(actor, True)
    async with database[1].begin() as session:
        session.add(
            GameActivity(
                character_id=ids[busy],
                content_id="road_manual_hunt",
                status="active",
                state_version=0,
                ruleset_version="tdo-1.0.15",
                last_valid_action_at=T0,
            )
        )
        await session.execute(update(Character).where(Character.id == ids[down]).values(hp=0))
        await session.execute(
            update(SocialGroupMember)
            .where(SocialGroupMember.character_id == ids[away])
            .values(last_seen_at=datetime.now(UTC) - AWAY_AFTER - timedelta(seconds=5))
        )
    await _awake(database, client)
    await client.click(leader, "flg:enter")

    for actor in (busy, down, away):
        async with database[1]() as session:
            assert (
                await session.scalar(
                    select(FlageloParticipant).where(FlageloParticipant.character_id == ids[actor])
                )
            ) is None
    assert client.messages(busy) == [] and client.messages(down) == []
    assert _data(client.messages(away)[0])[0] == "flg:enter"
    summary = client.messages(leader)[0].text
    assert "está em outra atividade" in summary
    assert "está caído" in summary
    assert "ausente" in summary


async def test_presence_clears_the_away_state(database):
    client = _Client(database)
    (leader, member), _ = await _party(database, client, 2)
    later = datetime.now(UTC) + AWAY_AFTER + timedelta(minutes=1)
    view = await client.groups.group(leader, now=later)
    assert [m.away for m in view.members] == [False, True]
    await client.groups.record_activity(member, now=later)
    view = await client.groups.group(leader, now=later)
    assert [m.away for m in view.members] == [False, False]


async def test_follower_who_blocked_the_bot_is_not_left_inside_the_fight(database):
    base = 880000
    client = _Client(database, blocked={base + 1})
    (leader, follower), _ = await _party(database, client, 2)
    await client.groups.set_follow_leader(follower, True)
    await _awake(database, client)
    await client.click(leader, "flg:enter")
    assert await client.flagelos.fighting(leader)
    assert not await client.flagelos.fighting(follower)
    assert "não entregou" in client.messages(leader)[0].text


async def test_failed_exit_of_one_follower_does_not_stop_the_others(database):
    base = 880000
    client = _Client(database, blocked={base + 1})
    (leader, blocked, other), _ = await _party(database, client)
    await client.groups.set_follow_leader(blocked, True)
    await client.groups.set_follow_leader(other, True)
    await _awake(database, client)

    async def broken(_actor):
        raise RuntimeError("no flagelo")

    from asterion.bot import group_pull

    await client.flagelos.enter(leader)

    async def join(actor):
        await client.flagelos.enter(actor)
        return render_group(None)

    await group_pull.pull_group(
        client.bot,
        client.groups,
        leader,
        emoji="🔥",
        title="o Flagelo",
        enter_callback="flg:enter",
        join=join,
        undo=broken,
        images={},
    )
    assert len(client.messages(other)) == 1
    assert "entrou com você" in client.messages(leader)[0].text


def _member(name, **overrides) -> GroupMemberView:
    data = dict(
        character_id=uuid4(),
        name=name,
        level=60,
        character_class="vigia",
        joined_at=datetime.now(UTC),
        is_leader=False,
        guild_tag="CINZA",
        hp=Decimal(50),
        max_hp=Decimal(100),
    )
    data.update(overrides)
    return GroupMemberView(**data)


def _view(members, viewer=0) -> GroupView:
    return GroupView(
        group_id=uuid4(),
        revision=2_147_483_647,
        leader_character_id=members[0].character_id,
        is_leader=viewer == 0,
        members=tuple(members),
        viewer_character_id=members[viewer].character_id,
    )


async def test_invites_list_who_is_in_each_group(database):
    client = _Client(database)
    people = [actor for actor, _ in await _characters(database, 3)]
    async with database[1]() as session:
        names = dict(
            (await session.execute(select(Character.telegram_id, Character.name))).tuples().all()
        )
    leader, member, guest = people
    group = await client.groups.open_group(leader)
    invite = await client.groups.invite(
        leader, names[member], expected_group_revision=group.revision
    )
    await client.groups.respond_invite(
        member, invite.invite_id, expected_revision=invite.revision, accept=True
    )
    group = await client.groups.group(member)
    await client.groups.invite(leader, names[guest], expected_group_revision=group.revision)
    await client.click(guest, "group:inbox")
    text = client.sent[-1].text
    assert text.endswith(f"\n\n#1 👑🛡️ <b>{names[leader]}</b>\n🛡️ <b>{names[member]}</b>")
    row = client.sent[-1].reply_markup.inline_keyboard[0]
    assert [b.text for b in row] == ["#1 👑🛡️", "✅", "❌"]


def test_waiting_screen_uses_the_activity_art_and_fits_the_caption():
    from asterion.bot.creation_handlers import _caption_too_long

    now = datetime.now(UTC)
    participants = tuple(
        ActivityParticipantView(
            uuid4(), f"Companheiro Longo {i}", "eligible", "pending", i, guild_tag="CINZA",
            character_class="vigia", hp=Decimal(12345), max_hp=Decimal(12345),
        )
        for i in range(4)
    )

    def waiting(kind, payload):
        return render_call_waiting(
            ActivityProposalView(
                uuid4(), uuid4(), kind, participants[0].character_id, None, payload,
                "pending", 1, None, None, now, now, participants,
            )
        )

    hunt = waiting("hunt_group", {"title": "Desbravar", "location": "Refúgio do Ocaso"})
    assert hunt.image_key == "region.tdo"  # a mesma arte de ⛰️ Aventura
    assert not _caption_too_long(hunt)
    oath = waiting("oath_trial", {"title": "Provação do Juramento"})
    assert oath.text.startswith("⚜️ <b>Provação do Juramento</b>")
    chronicle = waiting("chronicle_encounter", {"title": "Crônica · Mestre de Turno"})
    assert chronicle.text.startswith("🌌 ") and chronicle.image_key == "menu.cronica"


def test_hud_shows_life_and_fits_the_photo_caption():
    from asterion.bot.creation_handlers import _caption_too_long

    group = _view(
        [
            _member("Lideranca Eterna", is_leader=True),
            _member("Companheiro Dois", activity="flagelo"),
            _member("Companheiro Tres", activity="busy"),
            _member("Companheiro Quat", away=True),
        ]
    )
    screen = _screen(RefugeHud(guild_tag="CINZA", group=group))
    assert "👥 <b>Grupo</b> · <code>4/4</code>" in screen.text
    assert "</code>\n\n👑🏹 <b>[CINZA] Lideranca Eterna</b>\n" in screen.text
    assert "🟩🟩🟩🟩🟩" in screen.text and "50%" in screen.text
    # Só nome e vida; o botão do Grupo fica na Social (pedido do autor 2026-12-23).
    assert "💤" not in screen.text and "Nv. 60" not in screen.text
    assert not _caption_too_long(screen)
    assert "group:root" not in [b.callback_data for b in _buttons(screen)]


@pytest.mark.parametrize("viewer", [0, 1])
def test_group_screen_fits_the_photo_caption_with_four_members(viewer):
    from asterion.bot.creation_handlers import _caption_too_long

    members = [_member("Lideranca Eterna", is_leader=True)] + [
        _member(f"Companheiro {i}", follows_leader=True, activity="flagelo") for i in range(3)
    ]
    members = [replace(m, legacy_level=5, away=not m.is_leader) for m in members]
    screen = render_group(_view(members, viewer), frozenset({members[2].character_id}))
    assert not _caption_too_long(screen)


def test_group_screen_follows_the_approved_mold():
    leader = _member("Aldren", is_leader=True, guild_tag=None, level=12, legacy_level=1)
    lyra = _member(
        "Lyra", guild_tag=None, follows_leader=True, activity="flagelo",
        activity_content="flagelo_combat",
    )
    kael = _member("Kael", guild_tag=None, away=True)
    group = _view([leader, lyra, kael])
    text = render_group(group).text
    assert "#1 👑 🏹 <b>Aldren</b> · <code>Nv. 12</code>\n🏛️ <code>Legado I</code>\n🟩" in text
    assert "<code>50%</code>\n🔔 🔥\n\n#3" in text and text.endswith("<code>50%</code>\n💤")
    assert "Quando o líder inicia uma atividade, quem segue o líder entra junto" in text

    def rows(viewer, friends=frozenset()):
        screen = render_group(_view([leader, lyra, kael], viewer), friends)
        return [[b.text for b in row] for row in screen.keyboard.inline_keyboard]

    tail = [["👥 Convidar"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert rows(0) == [["#1 👑", "🚪"], ["#2 🏹", "👑", "❌"], ["#3 🏹", "👑", "❌"], *tail]
    assert rows(1) == [["#1 👑", "🔕"], ["#2 🏹", "🚪"], ["#3 🏹", "🤝"], *tail]
    assert rows(2, {lyra.character_id}) == [
        ["#1 👑", "🔔"], ["#2 🏹", "💔"], ["#3 🏹", "🚪"], *tail
    ]
