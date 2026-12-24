"""Lojas da Guilda e da Arena, conjuntos de conteúdo, Lendários de masmorra e nomes gravados.

Os testes de banco usam números de teste; os aprovados pelo autor têm um teste próprio.
"""

import json
import os
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
import pytest_asyncio
from aiogram.types import Chat, Message
from alembic.config import Config
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import create_async_engine

from alembic import command
from asterion.application import conquest_shop as app
from asterion.application.conquest_shop import ConquestShopService
from asterion.application.dungeons import DUNGEON_FAMILIES
from asterion.bot import conquest_shop_ui as ui
from asterion.bot.conquest_shop_handlers import conquest_shop_router
from asterion.domain import conquest_shop as rules
from asterion.domain.arena import ELO_THRESHOLDS
from asterion.domain.equipment_special import (
    DUNGEON_LEGENDARIES,
    dungeon_legendary_payload,
    special_label,
)
from asterion.domain.item_descriptions import equipment_description
from asterion.domain.legendary_effects import EFFECT_TEXT
from asterion.domain.professions import SLOT_ECONOMY_SW, equipment_profession
from asterion.domain.regional_equipment import (
    ARMOR_SLOTS,
    CONTENT_TEMPLATES,
    armor_class_of,
)
from asterion.domain.road import materialize_regional_equipment
from asterion.infrastructure.db.models import (
    ArenaProfile,
    Character,
    ConquestLedger,
    ConquestWallet,
    ConsumableStack,
    EquipmentItem,
    Guild,
    PvpMatch,
    PvpMatchMember,
)
from tests.test_npc_shop_integration import _seed

SLOTS = ("Principal", "2H", "Secundária", *ARMOR_SLOTS, "Acessório", "Artefato")
PRICES = {slot: 10 for slot in SLOTS}
TEST_NUMBERS = rules.ConquestNumbers(
    crowns_per_insignia=10,
    battle_insignias={"win": 5, "draw": 3, "loss": 2},
    guild_weekly_cap=12,
    match_marks={"win": 4, "draw": 2, "loss": 1},
    arena_daily_paid_matches=2,
    season_marks={"Arauto III": 50},
    equipment_prices={"guild": PRICES, "arena": PRICES},
    consumable_prices={"guild": {"healing": 3}, "arena": {"healing": 3}},
    equipment_weekly_limit={"guild": 1, "arena": 1},
    veu_equipment_chance=100,
)
NOW = datetime(2026, 12, 23, 15, 0, tzinfo=UTC)


@pytest.fixture
def open_shops(monkeypatch):
    monkeypatch.setattr(rules, "NUMBERS", TEST_NUMBERS)


# ---------------------------------------------------------------------- regras


def test_shops_stay_closed_until_every_number_exists(monkeypatch):
    monkeypatch.setattr(rules, "NUMBERS", rules.ConquestNumbers())
    assert not any(rules.shop_open(shop) for shop in rules.SHOPS)
    monkeypatch.setattr(rules, "NUMBERS", TEST_NUMBERS)
    assert all(rules.shop_open(shop) for shop in rules.SHOPS)
    for missing in ("guild_weekly_cap", "crowns_per_insignia"):
        monkeypatch.setattr(rules, "NUMBERS", replace(TEST_NUMBERS, **{missing: None}))
        assert not rules.shop_open("guild") and rules.shop_open("arena")
    monkeypatch.setattr(rules, "NUMBERS", replace(TEST_NUMBERS, season_marks={}))
    assert rules.shop_open("guild") and not rules.shop_open("arena")


def test_approved_numbers_open_both_shops_and_keep_the_eight_week_goal():
    numbers = rules.NUMBERS
    assert all(rules.shop_open(shop) for shop in rules.SHOPS)
    for shop in rules.SHOPS:
        prices = numbers.equipment_prices[shop]
        assert prices == {slot: 20 * SLOT_ECONOMY_SW[slot] for slot in SLOTS}
        body = sum(prices[slot] for slot in SLOTS if slot not in {"Principal", "2H", "Secundária"})
        assert body + prices["2H"] == 240
        assert body + prices["Principal"] + prices["Secundária"] == 240
    assert 240 / numbers.guild_weekly_cap == 8
    assert 2 * numbers.battle_insignias["win"] <= numbers.guild_weekly_cap
    average = (numbers.match_marks["win"] + numbers.match_marks["loss"]) / 2
    assert 240 / (5 * numbers.arena_daily_paid_matches * average) == 8
    elos = [name for _, name in reversed(ELO_THRESHOLDS)]
    marks = [numbers.season_marks[elo] for elo in elos]
    assert len(numbers.season_marks) == 16 and marks == sorted(marks)
    assert marks[-1] == numbers.equipment_prices["arena"]["2H"]
    assert numbers.veu_equipment_chance == 15


def test_donating_in_parts_pays_the_same_as_at_once(open_shops):
    parts, before = 0, 0
    for applied in (3, 9, 1, 14, 8):
        parts += rules.contribution_insignias(before, applied)
        before += applied
    assert parts == rules.contribution_insignias(0, before) == 3


def test_week_and_day_start_at_six_in_brasilia():
    assert rules.day_start(NOW) == datetime(2026, 12, 23, 9, tzinfo=UTC)
    assert rules.day_start(NOW.replace(hour=8)) == datetime(2026, 12, 22, 9, tzinfo=UTC)
    assert rules.week_start(NOW) == datetime(2026, 12, 21, 9, tzinfo=UTC)


def test_content_sets_are_complete_and_say_where_they_come_from():
    names = set()
    for key, origin in (
        ("veu", "Ruptura do Véu"),
        ("vigilia", "loja da Arena"),
        ("estandarte", "loja da Guilda"),
    ):
        assert len(CONTENT_TEMPLATES[key]) == 42
        for template in CONTENT_TEMPLATES[key]:
            names.add(template.display_name)
            payload = materialize_regional_equipment(
                "t", "Épico", 25, template.template_id, bound=True
            )
            assert payload["item_name"] == template.display_name
            assert payload["template_id"] == template.template_id
            assert payload["bound"] is True
            assert origin in equipment_description(template.display_name, template.template_id)
            assert equipment_profession(template.display_name, template.template_id)
            if payload["slot"] in ARMOR_SLOTS:
                assert armor_class_of(
                    slot=payload["slot"], template_id=template.template_id
                )
    assert len(names) == 126


def test_each_dungeon_has_its_own_short_legendary():
    families = DUNGEON_FAMILIES
    assert set(DUNGEON_LEGENDARIES) == set(families)
    assert len({item.name for item in DUNGEON_LEGENDARIES.values()}) == 12
    for family_id, item in DUNGEON_LEGENDARIES.items():
        assert len(item.name.split()) <= 2
        assert item.dungeon_name == families[family_id].name
        region = family_id.split(".")[1]
        for seed in ("a", "b", "c", "d"):
            payload = dungeon_legendary_payload(seed, family_id, region, 30)
            assert (payload["item_name"], payload["slot"]) == (item.name, item.slot)
            assert payload["rarity"] == "Lendário"
            assert payload["template_id"].startswith(f"equipment.{region}.")
            effect = EFFECT_TEXT[f"especial:{family_id}"]
            assert special_label(payload) == f"Especial: {effect}"
            assert item.dungeon_name in equipment_description(item.name, payload["template_id"])


# ---------------------------------------------------------------------- telas


def _view(shop="arena", **changes):
    values = dict(
        shop=shop,
        balance=100,
        revision=3,
        level=25,
        offers=rules.offers(shop, 3),
        equipment_left=1,
    )
    values.update(changes)
    return app.ConquestShopView(**values)


def _callbacks(screen):
    return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


@pytest.mark.parametrize("shop", rules.SHOPS)
def test_every_screen_fits_telegram(open_shops, shop):
    view = _view(shop)
    assert len(view.offers) == 43  # 42 peças e a Poção de Cura da Região
    screens = [ui.render_root(view)]
    for category in range(len(rules.CATEGORIES)):
        screens += [ui.render_list(view, category, page) for page in range(4)]
    screens += [ui.render_detail(view, index) for index in range(len(view.offers))]
    for screen in screens:
        assert len(screen.text) <= 1024
        assert all(len(c.encode()) <= 64 for c in _callbacks(screen))
        assert "None" not in screen.text


def test_buttons_only_show_when_the_shop_is_open(monkeypatch):
    from asterion.application.pvp import PvpHubView
    from asterion.bot.pvp_ui import render_vigil

    hub = PvpHubView("Alfa", 1, 0, None, 2, 1, 1, 0, False, None)
    monkeypatch.setattr(rules, "NUMBERS", rules.ConquestNumbers())
    assert "cshop:a" not in _callbacks(render_vigil(hub))
    monkeypatch.setattr(rules, "NUMBERS", TEST_NUMBERS)
    assert "cshop:a" in _callbacks(render_vigil(hub))


# ---------------------------------------------------------------------- banco


async def _balance(sessions, character_id, shop):
    async with sessions() as session:
        wallet = await session.get(ConquestWallet, (character_id, shop))
        return wallet.balance if wallet else 0


@pytest.mark.asyncio
async def test_arena_marks_daily_limit_repeat_opponent_and_season(database, open_shops):
    sessions = database[1]
    me = await _seed(database, 930001, crowns=0)
    rivals = [uuid4() for _ in range(3)]

    async def fight(rival, result, now=NOW, match=None):
        async with sessions.begin() as session:
            return await app.earn_arena_match(session, me, rival, match or uuid4(), result, now)

    assert await fight(rivals[0], "win") == 4
    assert await fight(rivals[0], "win") == 0  # mesmo adversário no mesmo dia
    assert await fight(rivals[1], "loss") == 1
    assert await fight(rivals[2], "win") == 0  # limite de 2 partidas pagas no dia
    assert await fight(rivals[0], "draw", NOW + timedelta(days=1)) == 2
    for expected in (50, 0):  # a temporada paga uma vez só
        async with sessions.begin() as session:
            earned = await app.earn_arena_season(session, me, "c1", "Arauto III", NOW)
            assert earned == expected
    assert await _balance(sessions, me, "arena") == 57


@pytest.mark.asyncio
async def test_guild_weekly_cap_and_idempotency(database, open_shops):
    sessions = database[1]
    me = await _seed(database, 930002, crowns=0)
    donation, battle = uuid4(), uuid4()
    async with sessions.begin() as session:
        assert await app.earn_guild_contribution(session, me, donation, 0, 95, NOW) == 9
        assert await app.earn_guild_contribution(session, me, donation, 0, 20, NOW) == 0
        await app.earn_guild_battle(session, battle, {me: "win"}, NOW)
        await app.earn_guild_battle(session, battle, {me: "win"}, NOW)
    assert await _balance(sessions, me, "guild") == 12  # teto da semana
    async with sessions.begin() as session:
        later = NOW + timedelta(days=7)
        await app.earn_guild_battle(session, uuid4(), {me: "loss"}, later)
    assert await _balance(sessions, me, "guild") == 14


@pytest.mark.asyncio
async def test_closed_shop_pays_and_sells_nothing(database, monkeypatch):
    monkeypatch.setattr(rules, "NUMBERS", rules.ConquestNumbers())
    sessions = database[1]
    me = await _seed(database, 930003, crowns=0)
    async with sessions.begin() as session:
        assert await app.earn_arena_match(session, me, uuid4(), uuid4(), "win", NOW) == 0
        assert await app.earn_guild_contribution(session, me, uuid4(), 0, 500, NOW) == 0
    service = ConquestShopService(sessions, "ocaso")
    assert await service.view(930003, "arena") == "closed"
    outcome = await service.buy(930003, "arena", "equipment.vigilia.weapon.espada", 0)
    assert (outcome.ok, outcome.reason) == (False, "closed")
    async with sessions() as session:
        assert await session.scalar(select(func.count(ConquestLedger.id))) == 0


@pytest.mark.asyncio
async def test_buying_charges_once_and_respects_the_limits(database, open_shops):
    sessions = database[1]
    me = await _seed(database, 930004, crowns=0)
    service = ConquestShopService(sessions, "ocaso")
    sword = "equipment.vigilia.weapon.espada"
    assert (await service.buy(930004, "arena", sword, 0, now=NOW)).reason == "not_enough"
    async with sessions.begin() as session:
        wallet = await session.get(ConquestWallet, (me, "arena"))
        wallet.balance, wallet.revision = 40, 1
    outcome = await service.buy(930004, "arena", sword, 1, now=NOW)
    assert (outcome.ok, outcome.name) == (True, "Espada da Vigília")
    assert (await service.buy(930004, "arena", sword, 1, now=NOW)).reason == "stale"
    assert (await service.buy(930004, "arena", sword, 2, now=NOW)).reason == "weekly_limit"
    view = await service.view(930004, "arena", now=NOW)
    assert (view.balance, view.revision, view.equipment_left) == (30, 2, 0)
    potion = next(offer for offer in view.offers if offer.kind == "consumable")
    assert (await service.buy(930004, "arena", potion.key, 2, now=NOW)).ok
    assert (await service.buy(930004, "arena", "nada", 3, now=NOW)).reason == "unknown_item"
    async with sessions() as session:
        item = await session.scalar(select(EquipmentItem).where(EquipmentItem.character_id == me))
        assert (item.item_name, item.rarity, item.bound) == ("Espada da Vigília", "Épico", True)
        assert item.payload["template_id"] == sword and item.item_level == 10
        stack = await session.scalar(
            select(ConsumableStack.quantity).where(ConsumableStack.character_id == me)
        )
        assert stack == 1
        ledger = await session.scalar(select(func.sum(ConquestLedger.amount)))
        assert ledger == -13
    assert await _balance(sessions, me, "arena") == 27
    # Na semana seguinte o limite de equipamento volta.
    assert (await service.buy(930004, "arena", sword, 3, now=NOW + timedelta(days=7))).ok


@pytest.mark.asyncio
async def test_guild_shop_is_only_for_members(database, open_shops):
    await _seed(database, 930005, crowns=0)
    service = ConquestShopService(database[1], "ocaso")
    assert await service.view(930005, "guild") == "no_guild"


@pytest.mark.asyncio
async def test_handler_buys_and_shows_the_new_balance(database, open_shops, monkeypatch):
    sessions = database[1]
    me = await _seed(database, 930006, crowns=0)
    async with sessions.begin() as session:
        session.add(ConquestWallet(character_id=me, shop="arena", balance=40, revision=1))
    shown = AsyncMock()
    monkeypatch.setattr("asterion.bot.conquest_shop_handlers.present", shown)
    router = conquest_shop_router(ConquestShopService(sessions, "ocaso"), {})
    handler = router.callback_query.handlers[0].callback
    message = Message(message_id=1, date=NOW, chat=Chat(id=930006, type="private"))

    async def tap(data):
        query = SimpleNamespace(
            data=data, message=message, from_user=SimpleNamespace(id=930006), answer=AsyncMock()
        )
        await handler(query)
        return query.answer

    await tap("cshop:a")
    assert "40" in shown.call_args.args[1].text
    await tap("cshop:a:l:0:0")
    await tap("cshop:a:i:0")
    assert "cshop:a:b:0:1" in _callbacks(shown.call_args.args[1])
    await tap("cshop:a:b:0:1")
    assert "foi para o Inventário" in shown.call_args.args[1].text
    # O toque repetido na tela antiga só avisa.
    answer = await tap("cshop:a:b:0:1")
    assert answer.call_args.kwargs["show_alert"] is True
    assert await _balance(sessions, me, "arena") == 30


# ---------------------------------------------------------------------- ganchos


@pytest.mark.asyncio
async def test_real_donation_pays_insignias_only_from_the_wallet(database, open_shops):
    from asterion.application.guilds import GuildService
    from asterion.domain.guilds import ProjectKind
    from tests import test_guild_upkeep as upkeep

    actors = await upkeep._seed(database)
    service = GuildService(database[1], "ocaso")
    _, ids = await upkeep._guild_with(service, actors)
    await service.deposit(actors["Alpha"], 1000, now=upkeep.NOW)
    view = await service.start_project(actors["Alpha"], ProjectKind.LODGING, now=upkeep.NOW)
    project = view.active_projects[0].project_id
    await service.contribute(actors["Cedar"], project, 55, now=upkeep.NOW)
    await service.contribute(actors["Alpha"], project, 50, from_treasury=True, now=upkeep.NOW)
    await service.contribute(actors["Cedar"], project, 5, now=upkeep.NOW)
    assert await _balance(database[1], ids["Cedar"], "guild") == 6
    assert await _balance(database[1], ids["Alpha"], "guild") == 0


@pytest.mark.asyncio
async def test_real_guild_battle_pays_both_sides(database, open_shops):
    from tests import test_guild_battle as battle

    await battle.test_war_hall_pays_each_combatant_of_its_guild(database)
    async with database[1]() as session:
        assert await session.scalar(select(func.count(Guild.id))) >= 2
        rows = (
            await session.execute(
                select(Character.telegram_id, ConquestWallet.balance).join(
                    ConquestWallet, ConquestWallet.character_id == Character.id
                )
            )
        ).all()
    paid = dict(tuple(row) for row in rows)
    winners = {battle._actor("Aurora", i) for i in range(1, 6)}
    losers = {battle._actor("Brasas", i) for i in range(1, 6)}
    assert set(paid) == winners | losers  # os reservas não lutaram
    assert {paid[a] for a in winners} == {5} and {paid[a] for a in losers} == {2}


def test_trio_pays_half_of_each_battle():
    expected = {  # vitória 10, empate 7, derrota 5
        ("win", "win"): 10,
        ("win", "loss"): 8,
        ("loss", "win"): 8,
        ("draw", "loss"): 6,
        ("draw", "draw"): 7,
        ("loss", "loss"): 5,
    }
    for (first, second), total in expected.items():
        paid = rules.battle_insignias(first, trio=True)
        paid += rules.battle_insignias(second, trio=True, previous=first)
        assert paid == total
    assert [rules.battle_insignias(r) for r in ("win", "draw", "loss")] == [10, 7, 5]


@pytest.mark.asyncio
async def test_real_trio_pays_each_fighter_half_per_battle(database, open_shops):
    from tests import test_guild_battle as battle

    await battle.test_trio_plays_three_battles_in_sequence_and_dissolution_waits(database)
    async with database[1]() as session:
        rows = (
            await session.execute(
                select(ConquestLedger.character_id, func.count(), func.sum(ConquestLedger.amount))
                .where(ConquestLedger.shop == "guild")
                .group_by(ConquestLedger.character_id)
            )
        ).all()
    # Uma vitória (5) e uma derrota (2): metade de 7, arredondada para cima, em dois pagamentos.
    assert len(rows) == 15
    assert {(row[1], int(row[2])) for row in rows} == {(2, 4)}


@pytest.mark.asyncio
async def test_real_arena_match_pays_winner_and_loser(database, open_shops):
    from tests import test_pvp as pvp

    await pvp.test_a_real_knockout_settles_the_match_for_the_survivor(database)
    async with database[1]() as session:
        balances = (await session.scalars(select(ConquestWallet.balance))).all()
    assert sorted(balances) == [1, 4]


@pytest.mark.asyncio
async def test_who_abandons_by_inactivity_gets_no_marks(database, open_shops):
    from tests import test_pvp as pvp

    await pvp.test_two_consecutive_timeouts_are_afk_and_settle_placement(database)
    async with database[1]() as session:
        balances = (await session.scalars(select(ConquestWallet.balance))).all()
    assert [value for value in balances if value] == [4]  # só quem ficou


@pytest.mark.asyncio
@pytest.mark.parametrize(("rivals", "expected"), [(4, 0), (5, 50)])
async def test_season_prize_needs_five_different_opponents(
    database, open_shops, rivals, expected
):
    from tests import test_chronicle as chronicle

    sessions = database[1]
    await chronicle._schedule(database)
    me = await chronicle._make(database, 941000, "Ana", level=30)
    others = [
        await chronicle._make(database, 941001 + n, "Rival" + "abcde"[n], level=30)
        for n in range(rivals)
    ]
    during = chronicle.CAL.end_at - timedelta(days=1)
    async with sessions.begin() as session:
        session.add(
            ArenaProfile(
                character_id=me, server_id=chronicle.SERVER, renome=2500, placement_played=5,
                matches_played=25, cycle_matches=25,
            )
        )  # fmt: skip
        for n in range(25):  # muitas partidas, mas só ``rivals`` adversários diferentes
            match = PvpMatch(
                server_id=chronicle.SERVER, kind="arena", status="finished", created_at=during,
                finished_at=during, winner_side="a",
            )  # fmt: skip
            session.add(match)
            await session.flush()
            for side, who, account in (("a", me, 941000), ("b", others[n % rivals], 941001)):
                session.add(
                    PvpMatchMember(
                        match_id=match.id, character_id=who, account_id=account, side=side,
                        actor_key=side,
                    )
                )  # fmt: skip
    service = chronicle.ChronicleService(sessions, chronicle.SERVER)
    await service.run_maintenance(now=chronicle.CAL.finalization_at)
    assert await _balance(sessions, me, "arena") == expected


@pytest.mark.asyncio
async def test_duel_pays_no_marks(database, open_shops):
    from tests import test_pvp as pvp

    await pvp.test_room_1x1_needs_a_full_room_and_fights_without_rating(database)
    async with database[1]() as session:
        assert await session.scalar(select(func.count(ConquestLedger.id))) == 0


@pytest.mark.asyncio
async def test_real_veu_victory_gives_a_veu_piece(database, open_shops, monkeypatch):
    from tests import test_world_event_veu_combat_flow as veu
    from tests.test_world_event_veu_application import FIXED_DRAW

    monkeypatch.setattr(veu.ev, "drawn_nuclei", lambda _key, phase: FIXED_DRAW[phase])

    service = veu.VeuEventService(database[1], veu.SERVER, veu.FakeSimulator())
    await veu.test_full_victory_settles_rewards_once_and_closes(service, database)
    async with database[1]() as session:
        items = (await session.scalars(select(EquipmentItem))).all()
        reward = await session.scalar(select(veu.VeuEventParticipant.reward))
    pieces = [item for item in items if item.payload.get("template_id", "").startswith(
        "equipment.veu."
    )]
    assert len(pieces) == 1  # a segunda liquidação não entrega de novo
    assert (pieces[0].rarity, pieces[0].bound) == ("Épico", True)
    assert {"name": pieces[0].item_name, "quantity": 1} in reward["items"]


@pytest.mark.asyncio
async def test_real_dungeon_legendary_is_the_one_of_that_dungeon(database, monkeypatch):
    from tests import test_dungeon_multiplayer as dungeon

    monkeypatch.setattr(
        "asterion.application.dungeons.rarity_with_pity", lambda *args: ("Lendário", 0, 0)
    )
    await dungeon.test_member_who_entered_without_vigor_gets_half_xp_and_crowns(database)
    async with database[1]() as session:
        items = (
            await session.scalars(select(EquipmentItem).where(EquipmentItem.rarity == "Lendário"))
        ).all()
    assert [(item.item_name, item.slot) for item in items] == [("Sudário Final", "Torso")] * 2


# ---------------------------------------------------------------------- migration 0082


def _migrate(connection, revision, direction="upgrade"):
    config = Config("alembic.ini")
    config.attributes["connection"] = connection
    getattr(command, direction)(config, revision)


@pytest_asyncio.fixture
async def schema_at_0081():
    url = os.environ.get("ASTERION_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set ASTERION_TEST_DATABASE_URL to run real PostgreSQL migration tests")
    schema = "test_names_" + uuid4().hex
    admin = create_async_engine(url)
    async with admin.begin() as connection:
        await connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    engine = create_async_engine(url, connect_args={"server_settings": {"search_path": schema}})
    try:
        async with engine.begin() as connection:
            await connection.run_sync(lambda sync: _migrate(sync, "20261221_0081"))
        yield engine
    finally:
        await engine.dispose()
        async with admin.begin() as connection:
            await connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        await admin.dispose()


@pytest.mark.asyncio
async def test_0082_renames_stored_equipment_and_only_the_name(schema_at_0081):
    engine = schema_at_0081
    me = uuid4()
    mace = "equipment.tdo.weapon.maca"
    old = {
        "item_name": "Martelo do Posto",
        "template_id": mace,
        "slot": "Principal",
        "enhancement": 7,
    }
    custom = {"item_name": "Martelo do Posto", "slot": "Principal", "weapon_type_id": "x"}
    snapshot = {
        "id": "1",
        "item_name": "Martelo do Posto",
        "slot": "Principal",
        "payload": old,
    }
    async with engine.begin() as connection:
        await connection.execute(text("INSERT INTO accounts (telegram_id) VALUES (930100)"))
        await connection.execute(
            text(
                "INSERT INTO characters (id, telegram_id, server_id, name, race, "
                "character_class, stage, ruleset_version, level, xp, hp, max_hp, vigor, "
                "max_vigor, crowns, combat_configuration_version) VALUES "
                "(:id, 930100, 'ocaso', 'Nomes', 'remanescente', 'sentinela', 'menu:ready', "
                "'gdd-1.4.7-baseline-1.0', 10, 0, 1000, 1000, 100, 100, 0, 0)"
            ),
            {"id": me},
        )
        for key, payload in (("known", old), ("custom", custom)):
            await connection.execute(
                text(
                    "INSERT INTO equipment_items (id, character_id, source_key, item_name, "
                    "rarity, slot, item_level, payload) VALUES (:id, :me, :key, :name, 'Raro', "
                    "'Principal', 10, CAST(:payload AS jsonb))"
                ),
                {
                    "id": uuid4(),
                    "me": me,
                    "key": key,
                    "name": payload["item_name"],
                    "payload": json.dumps(payload),
                },
            )
        for table in ("pending_items", "blocked_deliveries"):
            await connection.execute(
                text(
                    f"INSERT INTO {table} (id, character_id, source_key, kind, payload) "
                    "VALUES (:id, :me, 'p', 'equipment', CAST(:payload AS jsonb))"
                ),
                {"id": uuid4(), "me": me, "payload": json.dumps(snapshot)},
            )
        await connection.run_sync(lambda sync: _migrate(sync, "20261223_0082"))
        rows = {
            row.source_key: row
            for row in await connection.execute(
                text("SELECT source_key, item_name, payload, rarity FROM equipment_items")
            )
        }
        assert rows["known"].item_name == "Martelo do Ocaso"
        assert rows["known"].payload == {**old, "item_name": "Martelo do Ocaso"}
        assert rows["custom"].item_name == "Martelo do Posto"
        assert rows["custom"].payload == custom
        for table in ("pending_items", "blocked_deliveries"):
            stored = await connection.scalar(text(f"SELECT payload FROM {table}"))
            assert stored["payload"]["item_name"] == "Martelo do Ocaso", table
        await connection.run_sync(lambda sync: _migrate(sync, "20261221_0081", "downgrade"))
        back = await connection.scalar(
            text("SELECT item_name FROM equipment_items WHERE source_key = 'known'")
        )
        assert back == "Martelo do Posto"
