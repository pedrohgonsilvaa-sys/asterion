"""O Líder inicia e o Grupo entra junto: Desbravar, Crônica, Masmorra e Ruptura do Véu."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from aiogram.methods import DeleteMessage, EditMessageText, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage
from sqlalchemy import select, update

from asterion.application import groups as groups_module
from asterion.application.dungeons import DungeonService
from asterion.application.groups import GroupService
from asterion.application.road import MAP_REGION_HUBS, RoadService
from asterion.application.world import WorldService
from asterion.application.world_event_veu import VeuEventError
from asterion.bot import combat_timer, group_pull
from asterion.bot.chronicle_handlers import chronicle_router
from asterion.bot.combat_handlers import GROUP_POLL_SECONDS, combat_router
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.group_pull import GroupStarter
from asterion.bot.groups_handlers import groups_router
from asterion.bot.oath_handlers import oath_router
from asterion.bot.world_event_veu_handlers import veu_event_router
from asterion.bot.world_handlers import world_router
from asterion.domain.combat import active_player_key
from asterion.infrastructure.db.models import (
    Character,
    DungeonRunMember,
    GameActivity,
    GroupHuntEncounter,
    Guild,
    GuildMember,
    SocialGroupMember,
    WorldState,
)
from tests import test_chronicle_bosses as cr
from tests import test_oaths as oath
from tests.test_creation_ui import callback_update
from tests.test_dungeon_multiplayer import _seed_party
from tests.test_group_hunt_integration import ACTORS, _join_group, _seed_hunters
from tests.test_party_dungeon_lobby import _make_party
from tests.test_world_event_veu_ui import _screen as nucleus_screen

HUB = "Refúgio do Ocaso"


async def _everybody_present(database):
    """Os grupos de apoio nascem com data antiga; aqui todos acabaram de tocar no bot."""
    async with database[1].begin() as session:
        await session.execute(
            update(SocialGroupMember).values(last_seen_at=datetime.now(UTC) + timedelta(days=1))
        )


class _Telegram:
    """Bot falso: guarda o que cada jogador recebeu, na ordem."""

    def __init__(self, *routers):
        self.dispatcher = Dispatcher(disable_fsm=True)
        for router in routers:
            self.dispatcher.include_router(router)
        self.bot = Bot("123456:local-test-token")
        self.sent: list = []
        self.deleted: list = []
        self.update_id = 0

        async def respond(_bot, method, **_kwargs):
            if isinstance(method, DeleteMessage):
                self.deleted.append(method)
            if isinstance(method, (SendMessage, EditMessageText)):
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

    def to(self, actor):
        return [m for m in self.sent if m.chat_id == actor]


def _data(method):
    if method.reply_markup is None:
        return []
    return [b.callback_data for row in method.reply_markup.inline_keyboard for b in row]


def _button(telegram, actor, prefix):
    """Último botão com esse começo que o jogador recebeu."""
    return next(
        data
        for method in reversed(telegram.to(actor))
        for data in _data(method)
        if data and data.startswith(prefix)
    )


# --------------------------------------------------------------------------- Desbravar


async def _hunt(database, count=3, *, location=None):
    actors, ids = await _seed_hunters(database, count=count)
    sessions = database[1]
    if location is not None:
        async with sessions.begin() as session:
            await session.execute(update(WorldState).values(location=location))
    groups = GroupService(sessions, "ocaso")
    await _join_group(groups, actors, count)
    await _everybody_present(database)
    road = RoadService(sessions, "ocaso")
    starter = GroupStarter(groups, {}, road=road)
    telegram = _Telegram(
        groups_router(groups, {}, road=road, starter=starter),
        world_router(WorldService(sessions, "ocaso"), {}, road, starter=starter),
    )
    return telegram, groups, road, list(ids.values())


async def _fight_size(database):
    async with database[1]() as session:
        rows = (await session.scalars(select(GroupHuntEncounter))).all()
    return [row.roster_size for row in rows]


@pytest.mark.parametrize(("location", "button"), [(HUB, "tdo:explore"), (None, "road:explore")])
async def test_desbravar_pulls_every_follower_into_one_fight(database, location, button):
    telegram, groups, road, _ids = await _hunt(database, location=location)
    leader, second, third, _ = ACTORS
    for actor in (second, third):
        await groups.set_follow_leader(actor, True)

    await telegram.click(leader, button)

    assert await _fight_size(database) == [3]
    encounters = set()
    for actor in (leader, second, third):
        view = await road.resume(actor)
        assert view.kind == "combat" and view.combat_context == "group_hunt"
        encounters.add(view.encounter_id)
        # A luta chegou no chat de cada um (só quem está na vez tem botões de ação).
        assert any("❤️" in method.text for method in telegram.to(actor))
    assert len(encounters) == 1
    assert "✅ Bravo entrou com você.\n✅ Cedar entrou com você." in telegram.to(leader)[-1].text


async def test_desbravar_waits_for_who_does_not_follow_and_starts_when_accepted(database):
    telegram, groups, road, _ids = await _hunt(database, 2, location=HUB)
    leader, guest = ACTORS[:2]
    await telegram.click(leader, "tdo:explore")

    assert await _fight_size(database) == []
    (call,) = telegram.to(guest)
    assert call.text == (
        "⚔️ Alpha chamou você para Desbravar em Terras do Ocaso. "
        "Responda em até 60 segundos."
    )
    waiting = telegram.to(leader)[-1].text
    assert waiting.startswith("⚔️ <b>Desbravar em Grupo</b>\n\n<i>")
    assert "\n\n✅🛡️ <b>Alpha</b>\n❤️ <code>" in waiting
    assert "\n\n⏳🛡️ <b>Bravo</b>\n❤️ <code>" in waiting

    await telegram.click(guest, _button(telegram, guest, "group:proposal:yes:"))
    assert await _fight_size(database) == [2]
    assert telegram.deleted  # o aviso some; a luta é outra mensagem
    assert (await road.resume(guest)).kind == "combat"
    # Tocar de novo no aviso antigo não abre outra luta.
    await telegram.click(guest, _button(telegram, guest, "group:proposal:yes:"))
    assert await _fight_size(database) == [2]


async def test_refusal_does_not_stop_the_others(database):
    telegram, groups, _road, _ids = await _hunt(database, location=HUB)
    leader, follower, guest, _ = ACTORS
    await groups.set_follow_leader(follower, True)
    await telegram.click(leader, "tdo:explore")
    assert await _fight_size(database) == []
    await telegram.click(guest, _button(telegram, guest, "group:proposal:no:"))
    assert await _fight_size(database) == [2]
    assert "❌ Cedar recusou." in telegram.to(leader)[-1].text


async def test_nobody_accepts_and_the_leader_goes_alone(database):
    telegram, _groups, road, _ids = await _hunt(database, 2, location=HUB)
    leader, guest = ACTORS[:2]
    await telegram.click(leader, "tdo:explore")
    await telegram.click(guest, _button(telegram, guest, "group:proposal:no:"))
    assert "Ninguém do grupo entrou desta vez." in telegram.to(leader)[-1].text
    await telegram.click(leader, _button(telegram, leader, "tdo:explore:solo"))
    assert await _fight_size(database) == []
    assert (await road.resume(leader)).combat_context != "group_hunt"


async def test_start_now_and_timeout_go_with_who_accepted(database, monkeypatch):
    telegram, groups, _road, _ids = await _hunt(database, location=HUB)
    leader, follower, _guest, _ = ACTORS
    await groups.set_follow_leader(follower, True)
    await telegram.click(leader, "tdo:explore")
    # Só o Líder pode apressar.
    now = _button(telegram, leader, "group:go:")
    await telegram.click(follower, now)
    assert await _fight_size(database) == []
    await telegram.click(leader, now)
    assert await _fight_size(database) == [2]


async def test_call_starts_by_itself_when_time_is_over(database, monkeypatch):
    monkeypatch.setattr(group_pull, "CALL_SECONDS", 0.2)
    telegram, groups, _road, _ids = await _hunt(database, location=HUB)
    leader, follower, _guest, _ = ACTORS
    await groups.set_follow_leader(follower, True)
    await telegram.click(leader, "tdo:explore")
    for _ in range(100):
        if await _fight_size(database):
            break
        await asyncio.sleep(0.1)
    assert await _fight_size(database) == [2]


async def test_two_answers_at_once_open_a_single_fight(database):
    telegram, _groups, _road, _ids = await _hunt(database, location=HUB)
    leader, second, third, _ = ACTORS
    await telegram.click(leader, "tdo:explore")
    await asyncio.gather(
        telegram.click(second, _button(telegram, second, "group:proposal:yes:")),
        telegram.click(third, _button(telegram, third, "group:proposal:yes:")),
    )
    assert await _fight_size(database) in ([3], [])
    if not await _fight_size(database):
        await telegram.click(leader, _button(telegram, leader, "group:go:"))
    assert len(await _fight_size(database)) == 1


async def test_cancel_frees_everybody(database):
    telegram, _groups, road, _ids = await _hunt(database, 2, location=HUB)
    leader, guest = ACTORS[:2]
    await telegram.click(leader, "tdo:explore")
    accept = _button(telegram, guest, "group:proposal:yes:")
    await telegram.click(leader, _button(telegram, leader, "group:stop:"))
    await telegram.click(guest, accept)
    assert await _fight_size(database) == []


async def test_member_in_another_place_or_down_stays_out_and_leader_fights(database):
    telegram, groups, road, ids = await _hunt(database, location=HUB)
    leader, far, down, _ = ACTORS
    for actor in (far, down):
        await groups.set_follow_leader(actor, True)
    other_hub = next(hub for hub in MAP_REGION_HUBS.values() if hub != HUB)
    async with database[1].begin() as session:
        await session.execute(
            update(WorldState)
            .where(WorldState.character_id == ids[1])
            .values(location=other_hub)
        )
        await session.execute(update(Character).where(Character.id == ids[2]).values(hp=0))
    await telegram.click(leader, "tdo:explore")
    assert await _fight_size(database) == []
    texts = "\n".join(method.text or "" for method in telegram.to(leader))
    assert "Bravo não está no mesmo lugar" in texts and "Cedar está caído" in texts
    # Sem ninguém livre, o Desbravar do Líder segue solo no mesmo toque.
    view = await road.resume(leader)
    assert view.combat_context != "group_hunt"
    assert len(telegram.to(leader)) >= 2


async def test_member_who_is_not_leader_explores_alone(database):
    telegram, groups, _road, _ids = await _hunt(database, 2, location=HUB)
    leader, member = ACTORS[:2]
    await groups.set_follow_leader(member, True)
    await telegram.click(member, "tdo:explore")
    assert await _fight_size(database) == []
    assert telegram.to(leader) == []


# ----------------------------------------------------------------------------- Crônica


async def test_chronicle_fight_opens_for_the_whole_group(database, monkeypatch):
    monkeypatch.setattr(groups_module, "_utcnow", lambda value: value or cr.WEEK4)
    ana = await cr._make(database, cr.ANA, "Ana")
    bea = await cr._make(database, cr.BEA, "Bea")
    await cr._group(database, ana, bea)
    await cr._schedule(database)
    await _everybody_present(database)
    groups = GroupService(database[1], cr.SERVER)
    await groups.set_follow_leader(cr.BEA, True)
    chronicle = cr._service(database, groups)
    chronicle.clock = lambda: cr.WEEK4
    starter = GroupStarter(groups, {}, chronicle=chronicle)
    telegram = _Telegram(
        chronicle_router(None, {}, encounters=chronicle, starter=starter)
    )
    await telegram.click(cr.ANA, "cr:gfight:4:4")
    for actor in (cr.ANA, cr.BEA):
        view = await chronicle.foreground(actor)
        assert view is not None and view.campaign_shared
        assert telegram.to(actor)
    assert "✅ Bea entrou com você." in telegram.to(cr.ANA)[-1].text
    combat_router(None, {}, chronicle=chronicle)
    ticks = []
    for actor in (cr.ANA, cr.BEA):
        view = await chronicle.foreground(actor)
        tick = await _watch("chronicle", actor, view.activity_id)
        assert tick.screen.timer == f"chronicle:{view.activity_id.hex}"
        ticks.append(tick.seconds)
    assert sorted(ticks, key=str) == [GROUP_POLL_SECONDS, None]


# --------------------------------------------------------------------------- Provação


async def test_oath_trial_opens_for_the_whole_group(database):
    await oath._seed(database)
    service = oath._service(database)
    await oath._open_cycle_now(database, service)
    groups = GroupService(database[1], "ocaso")
    group = await groups.create_group(oath.A)
    invite = await groups.invite(oath.A, "Beta", expected_group_revision=group.revision)
    await groups.respond_invite(
        oath.B, invite.invite_id, expected_revision=invite.revision, accept=True
    )
    await groups.set_follow_leader(oath.B, True)
    starter = GroupStarter(groups, {}, oaths=service)
    telegram = _Telegram(groups_router(groups, {}, oaths=service, starter=starter))

    await telegram.click(oath.B, "group:oath:p")  # quem não é Líder não chama
    assert await service.foreground(oath.B) is None
    await telegram.click(oath.A, "group:oath:p")
    for actor in (oath.A, oath.B):
        view = await service.foreground(actor)
        assert view is not None and view.combat.party_mode
        assert telegram.to(actor)
    assert "✅ [AUR] Beta entrou com você." in telegram.to(oath.A)[-1].text


async def test_oath_room_opened_by_the_leader_brings_followers_and_invites_the_others(database):
    await oath._seed(database)
    service = oath._service(database)
    await oath._open_cycle_now(database, service)
    async with database[1].begin() as session:
        gama = await session.scalar(select(Character).where(Character.telegram_id == oath.C))
        await session.execute(
            update(GuildMember)
            .where(GuildMember.character_id == gama.id)
            .values(
                role="member",
                guild_id=select(Guild.id).where(Guild.tag == "AUR").scalar_subquery(),
            )
        )
    groups = GroupService(database[1], "ocaso")
    for actor, name in ((oath.B, "Beta"), (oath.C, "Gama")):
        group = await groups.group(oath.A) or await groups.create_group(oath.A)
        invite = await groups.invite(oath.A, name, expected_group_revision=group.revision)
        await groups.respond_invite(
            actor, invite.invite_id, expected_revision=invite.revision, accept=True
        )
    await groups.set_follow_leader(oath.B, True)
    await _everybody_present(database)
    telegram = _Telegram(oath_router(service, {}, groups))

    await telegram.click(oath.A, "oath:room")
    assert len((await service.hub(oath.B)).members) == 2
    assert "✅ [AUR] Beta entrou com você." in telegram.to(oath.A)[-1].text
    assert "chamou você para o Juramento" in telegram.to(oath.C)[-1].text
    invites = len(telegram.to(oath.C))
    await telegram.click(oath.A, "oath:room")  # a mesma sala não chama de novo
    assert len(telegram.to(oath.C)) == invites

    await telegram.click(oath.C, _button(telegram, oath.C, "oath:j:"))
    assert len((await service.hub(oath.A)).members) == 3
    await telegram.click(oath.A, "oath:begin")
    for actor in (oath.A, oath.B, oath.C):
        assert await service.foreground(actor) is not None


# ------------------------------------------------------------------ espera pela vez


async def _watch(kind, actor, activity_id):
    message = group_pull.private_message(Bot("123456:local-test-token"), actor)
    refresh, _expire = combat_timer._FACTORIES[kind](message, activity_id)
    return await refresh()


async def test_who_waits_is_refreshed_and_who_plays_is_not(database):
    telegram, groups, road, _ids = await _hunt(database, 2, location=HUB)
    leader, follower = ACTORS[:2]
    await groups.set_follow_leader(follower, True)
    await telegram.click(leader, "tdo:explore")
    combat_router(None, {}, road=road)
    seconds = {}
    for actor in (leader, follower):
        view = await road.resume(actor)
        tick = await _watch("group_hunt", actor, view.activity_id)
        assert tick.screen.timer == f"group_hunt:{view.activity_id.hex}"
        mine = active_player_key(view.combat) == view.combat_actor_key
        seconds[mine] = tick.seconds
    assert seconds == {True: None, False: GROUP_POLL_SECONDS}


# ---------------------------------------------------------------------------- Masmorra


async def _dungeon(database, size):
    actors = tuple(784000 + index for index in range(size))
    sessions, ids = await _seed_party(database, actors)
    groups = await _make_party(sessions, actors)
    telegram = _Telegram(dungeon_router(DungeonService(sessions, "ocaso"), {}, groups=groups))
    return telegram, groups, actors, ids


async def _inside(database):
    async with database[1]() as session:
        rows = (await session.scalars(select(DungeonRunMember))).all()
    return {row.character_id for row in rows}


async def test_dungeon_pulls_followers_straight_in(database):
    telegram, groups, actors, ids = await _dungeon(database, 3)
    for actor in actors[1:]:
        await groups.set_follow_leader(actor, True)
    await telegram.click(actors[0], "dungeon:group:c")
    assert await _inside(database) == set(ids)
    assert all(telegram.to(actor) for actor in actors)
    assert "entrou com você." in telegram.to(actors[0])[-1].text


async def test_dungeon_waits_for_the_invited_and_enters_on_the_last_answer(database):
    telegram, groups, actors, ids = await _dungeon(database, 3)
    await groups.set_follow_leader(actors[1], True)
    await telegram.click(actors[0], "dungeon:group:c")
    assert await _inside(database) == set()
    invite = telegram.to(actors[2])[0]
    assert "chamou você para Cripta do Ocaso" in invite.text
    waiting = telegram.to(actors[0])[-1].text
    assert waiting.startswith("⛓️ <b>Cripta do Ocaso</b>") and "<code>2/4</code>" in waiting
    assert "\n\n👑🛡️ <b>Heroa</b>" in waiting and "\n\n✅🛡️ <b>Herob</b>" in waiting
    await telegram.click(actors[2], _button(telegram, actors[2], "dungeon:inv:"))
    assert await _inside(database) == set(ids)


async def test_dungeon_refusal_and_start_now(database):
    telegram, groups, actors, ids = await _dungeon(database, 3)
    await groups.set_follow_leader(actors[1], True)
    await telegram.click(actors[0], "dungeon:group:c")
    refuse = next(d for d in _data(telegram.to(actors[2])[0]) if d.endswith(":n"))
    await telegram.click(actors[2], refuse)
    assert await _inside(database) == set(ids[:2])


async def test_dungeon_start_now_skips_who_did_not_answer(database):
    telegram, groups, actors, ids = await _dungeon(database, 3)
    await groups.set_follow_leader(actors[1], True)
    await telegram.click(actors[0], "dungeon:group:c")
    now = _button(telegram, actors[0], "dungeon:now:")
    await telegram.click(actors[1], now)  # quem não é Líder não apressa
    assert await _inside(database) == set()
    await telegram.click(actors[0], now)
    assert await _inside(database) == set(ids[:2])


async def test_dungeon_start_now_without_answers_offers_solo(database):
    telegram, _groups, actors, _ids = await _dungeon(database, 2)
    await telegram.click(actors[0], "dungeon:group:c")
    await telegram.click(actors[0], _button(telegram, actors[0], "dungeon:now:"))
    assert await _inside(database) == set()
    assert "Ninguém do grupo entrou" in telegram.to(actors[0])[-1].text
    async with database[1]() as session:
        assert (
            await session.scalar(select(GameActivity).where(GameActivity.status == "active"))
        ) is None
    await telegram.click(actors[0], _button(telegram, actors[0], "dungeon:solo:"))
    assert len(await _inside(database)) == 1


async def test_dungeon_with_nobody_free_shows_blocked_and_tells_why(database):
    telegram, _groups, actors, ids = await _dungeon(database, 2)
    async with database[1].begin() as session:
        await session.execute(update(Character).where(Character.id == ids[1]).values(hp=0))
    await telegram.click(actors[0], "dungeon:group:c")
    screen, reason = telegram.to(actors[0])[-2:]
    assert screen.text.endswith("🛡️ <b>Herob</b> · <code>Nv. 4</code>\n🔒 <code>Bloqueado.</code>")
    assert screen.text.count("Bloqueado.") == 1
    assert "Herob está caído." in reason.text


# ---------------------------------------------------------------------- Ruptura do Véu


async def test_veu_nucleus_pulls_follower_invites_other_and_only_once(database):
    actors = (785000, 785001, 785002, 785003)
    sessions, _ids = await _seed_party(database, actors)
    groups = await _make_party(sessions, actors)
    for actor in (actors[1], actors[3]):
        await groups.set_follow_leader(actor, True)
    inside: dict[int, str] = {}

    class Views:
        async def panel(self, actor):
            return SimpleNamespace(
                kind="active", occurrence_id=1, current_nucleus=inside.get(actor)
            )

        async def character_id(self, actor):
            return actor

        async def open_nucleus_key(self):
            return "A"

        async def fight_screen(self, _actor):
            return nucleus_screen()

        async def names(self, _ids):
            return {}

    class Service:
        async def join(self, _occurrence, _character):
            return None

        async def enter_nucleus(self, _occurrence, character, key):
            if character == actors[3]:
                raise VeuEventError("nucleus_not_available")
            inside[character] = key

    telegram = _Telegram(veu_event_router(Service(), Views(), {}, groups))
    await telegram.click(actors[0], "veu:enter")
    assert inside == {actors[0]: "A", actors[1]: "A"}
    assert _data(telegram.to(actors[2])[0]) == ["veu:enter", "group:dismiss"]
    assert "não pode entrar na Ruptura do Véu agora" in telegram.to(actors[0])[-1].text
    total = len(telegram.to(actors[1])) + len(telegram.to(actors[2]))
    await telegram.click(actors[0], "veu:enter")
    assert len(telegram.to(actors[1])) + len(telegram.to(actors[2])) == total
