"""O chefe no fim da Expedição: sala, luta simultânea, desfecho e telas (autor, 2026-12-24)."""

from __future__ import annotations

import asyncio
import html
import re
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID

import pytest
from sqlalchemy import func, select

from asterion.application.combat_configuration_guard import find_combat_configuration_blocker
from asterion.application.expedition_views import (
    ExpeditionCancelledNotice,
    ExpeditionRoomView,
    ExpeditionRosterEntry,
)
from asterion.application.expeditions import (
    ExpeditionBossNotice,
    ExpeditionHubView,
    ExpeditionResultView,
    ExpeditionService,
)
from asterion.application.guild_upkeep import has_cooperative_commitment
from asterion.application.oaths import OathCombatView
from asterion.bot.combat_ui import ExpeditionCombatCallback, class_trial_action_ids
from asterion.bot.expedition_handlers import (
    expedition_notice_target,
    expedition_router,
    register_expedition_notices,
)
from asterion.bot.expedition_ui import render_community_notice, render_expedition
from asterion.domain.consumables import CONSUMABLE_CATALOG, consumable_limit
from asterion.domain.expedition_catalog import EXPEDITION_ROUTE_CATALOG
from asterion.domain.expeditions import (
    IDLE_ROUNDS,
    ExpeditionResult,
    boss_starts_at,
    boss_stats,
    outcome_after_boss,
    reward_bundle,
    reward_xp,
)
from asterion.domain.oath_rounds import ROUND_WINDOW
from asterion.domain.oaths import encounter_stats
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Character,
    ConsumableStack,
    Expedition,
    ExpeditionFight,
    ExpeditionFightMember,
    GameActivity,
    GuildMember,
    GuildTreasuryEntry,
    OutboxMessage,
)
from tests.test_expeditions import (
    END,
    FAVORABLE,
    LEADER,
    MEMBER_A,
    MEMBER_B,
    MEMBER_C,
    NEUTRAL,
    POOR,
    START,
    _character_id,
    _code,
    _full_run,
    _launch,
    _pick,
    _seed,
    _status,
)

BOSS_ROUTE = next(r for r in EXPEDITION_ROUTE_CATALOG if r.name == "O Que se Enreda")
ROSTER = (LEADER, MEMBER_A, MEMBER_B)
FIGHT = END + timedelta(hours=2)
BAR = re.compile("<[^>]+>")


def _length(text: str) -> int:
    return len(html.unescape(BAR.sub("", text)).encode("utf-16-le")) // 2


# As opções da rota real mudam de ordem por estágio; as de teste são sempre iguais.
def _route():
    order = ("FAVORABLE", "NEUTRAL", "POOR")
    options = sorted(BOSS_ROUTE.stages[0].options, key=lambda row: order.index(row.quality.name))
    stage = replace(BOSS_ROUTE.stages[0], options=tuple(options))
    return replace(BOSS_ROUTE, stages=(stage, stage, stage))


def _service(database) -> ExpeditionService:
    return ExpeditionService(database[1], "ocaso", (_route(),))


async def _travel(database, option=FAVORABLE, roster=ROSTER):
    await _seed(database, level=20)
    service = _service(database)
    expedition = await _launch(database, service, roster)
    await _full_run(service, expedition, roster, option)
    return service, expedition


async def _fight(database) -> ExpeditionFight:
    async with database[1]() as session:
        return await session.scalar(select(ExpeditionFight))


async def _edit(database, change) -> None:
    """Altera a luta gravada: só para levar o teste direto à situação que interessa."""
    async with database[1].begin() as session:
        fight = await session.scalar(select(ExpeditionFight))
        combat = decode(
            fight.combat_snapshot, fight.combat_id, fight.ruleset_version, fight.state_version
        )
        change(combat)
        fight.combat_snapshot = encode(combat)


async def _attack(service, actor, now):
    view = await service.foreground(actor, now=now)
    index = class_trial_action_ids(view.combat, actor_key=view.combat_actor_key).index("attack")
    return await service.action(actor, view.activity_id, view.combat.version, index, "d0", now=now)


async def _all_in(service, now, roster=ROSTER):
    view = None
    for actor in roster:
        view = await service.enter_boss(actor, now=now)
    return view


# ----------------------------------------------------------------------- domínio


def test_every_route_has_boss_lore_and_buttons():
    assert [route.boss.name for route in EXPEDITION_ROUTE_CATALOG] == [
        "Guardião do Limiar",
        "Arquivista do Vale",
        "Cartógrafo Invertido",
        "Matriz de Sangria",
        "Sustentador Cinéreo",
    ]
    for route in EXPEDITION_ROUTE_CATALOG:
        assert route.lore and "{" not in route.lore + route.boss.room + route.boss.combat
        # Sem spoiler do chefe antes da hora.
        assert route.boss.name not in route.lore
        for stage in route.stages:
            assert sorted(option.quality.name for option in stage.options) == [
                "FAVORABLE",
                "NEUTRAL",
                "POOR",
            ]
            for option in stage.options:
                assert 2 <= len(option.label.split()) <= 3 and option.emoji


def test_boss_is_one_fight_with_less_hp_and_more_attack_than_the_oath():
    creature = BOSS_ROUTE.boss.creature
    for size in (1, 2, 3, 4):
        boss, oath = boss_stats(creature, 20, size), encounter_stats(creature, 20, size)
        assert boss.hp < oath.hp and boss.attack > oath.attack
    health = [boss_stats(creature, 20, size).hp for size in range(1, 7)]
    assert health == sorted(health) and len(set(health)) == 6
    with pytest.raises(ValueError):
        boss_stats(creature, 20, 7)


@pytest.mark.parametrize(
    ("travel", "won", "expected"),
    [
        ("failed", True, "completed"),
        ("completed", True, "completed"),
        ("exceptional", True, "exceptional"),
        ("exceptional", False, "deep"),
        ("deep", False, "completed"),
        ("completed", False, "failed"),
        ("failed", False, "failed"),
    ],
)
def test_outcome_after_the_boss(travel, won, expected):
    assert outcome_after_boss(ExpeditionResult(travel), won=won).value == expected


def test_boss_clock_waits_two_hours_and_restarts_after_an_outage():
    assert boss_starts_at(END) == FIGHT
    assert boss_starts_at(END, END + timedelta(seconds=15)) == FIGHT
    late = END + timedelta(hours=5)
    assert boss_starts_at(END, late) == late + timedelta(hours=2)
    assert consumable_limit("expedition") == 3
    assert reward_xp(20) == 32


# ------------------------------------------------------------------------- banco


async def test_the_boss_room_opens_when_the_travel_ends(database):
    await _seed(database, level=20)
    service = _service(database)
    expedition = await _launch(database, service)
    notices = await service.run_maintenance(now=END)
    boss = [row for row in notices if isinstance(row.view, ExpeditionBossNotice)]
    assert {row.telegram_id for row in boss} == set(ROSTER)
    assert "Arquivista do Vale" in render_expedition(boss[0].view).text
    assert (await _status(database)).status == "boss"
    async with database[1]() as session:
        assert await has_cooperative_commitment(session, expedition.guild_id)
        assert await session.scalar(select(func.count()).select_from(OutboxMessage)) == 1
    room = await service.hub(LEADER, now=END)
    assert isinstance(room, ExpeditionRoomView) and room.in_roster and not room.ready
    outsider = await service.hub(MEMBER_C, now=END)
    assert isinstance(outsider, ExpeditionRoomView) and not outsider.in_roster
    assert await _code(service.enter_boss(MEMBER_C, now=END)) == "boss_gone"
    # Nada começa antes da hora enquanto faltar alguém.
    await service.enter_boss(LEADER, now=END)
    assert await service.run_fights(now=FIGHT - timedelta(seconds=1)) == []
    assert await _fight(database) is None


async def test_the_fight_starts_early_when_everyone_enters(database):
    service, _ = await _travel(database)
    sent = []

    async def notifier(notices):
        sent.extend(notices)

    service.notifier = notifier
    room = await service.enter_boss(LEADER, now=END)
    assert isinstance(room, ExpeditionRoomView) and room.ready
    assert not (await service.leave_boss(LEADER)).ready
    view = await _all_in(service, END)
    assert isinstance(view, OathCombatView) and view.context == "expedition"
    assert {row.telegram_id for row in sent} == {LEADER, MEMBER_A}
    fight = await _fight(database)
    assert (fight.roster_size, fight.reference_level) == (3, 20)
    # Vida cheia para todos, sem mexer na vida do personagem nem travar a configuração.
    assert all(row.hp == row.stats.hp for row in view.combat.fighters.values())
    character = await _character_id(database, LEADER)
    async with database[1]() as session:
        assert (await session.get(Character, character)).hp == Decimal("50")
        assert await find_combat_configuration_blocker(session, character) is None
        assert await session.scalar(select(func.count()).select_from(GameActivity)) == 0
    assert await _code(service.leave_boss(LEADER)) == "fight_started"


async def test_everyone_acts_in_the_same_round(database):
    service, _ = await _travel(database)
    await _all_in(service, END)
    before = (await _fight(database)).state_version
    # Qualquer ordem vale: não existe vez de ninguém.
    for actor in (MEMBER_B, LEADER):
        view = await _attack(service, actor, END)
        assert view.round.acted
        assert (await _fight(database)).state_version == before
    view = await _attack(service, MEMBER_A, END)
    fight = await _fight(database)
    assert fight.state_version > before and not view.round.acted
    async with database[1]() as session:
        rows = (await session.scalars(select(ExpeditionFightMember))).all()
    assert all(row.pending_action is None for row in rows)
    assert sum(row.stats["damage"] for row in rows) > 0
    # Um botão da rodada antiga não vale na nova.
    mine = await service.foreground(LEADER, now=END)
    stale = await service.action(LEADER, mine.activity_id, before, 0, "d0", now=END)
    assert not stale.round.acted


async def test_clicks_at_the_same_instant_open_one_fight_and_close_one_round(database):
    service, _ = await _travel(database)
    # Todos entram, atacam e dão o último golpe juntos, com o agendador rodando ao mesmo tempo.
    await asyncio.gather(
        *(service.enter_boss(actor, now=END) for actor in ROSTER), service.run_fights(now=END)
    )
    before = (await _fight(database)).state_version
    await asyncio.gather(
        *(_attack(service, actor, END) for actor in ROSTER), service.run_fights(now=END)
    )
    async with database[1]() as session:
        assert await session.scalar(select(func.count()).select_from(ExpeditionFight)) == 1
        rows = (await session.scalars(select(ExpeditionFightMember))).all()
    assert len(rows) == 3 and all(row.pending_action is None for row in rows)
    assert (await _fight(database)).state_version > before

    def nearly_won(combat):
        # Sem a barreira do chefe: aqui o golpe final precisa mesmo derrubá-lo.
        combat.fighters["enemy"].hp = Decimal(1)
        combat.fighters["enemy"].barrier = Decimal(0)
        combat.fighters["enemy"].barrier_layers.clear()

    await _edit(database, nearly_won)
    await asyncio.gather(
        *(_attack(service, actor, END) for actor in ROSTER), service.run_fights(now=END)
    )
    await asyncio.gather(service.run_fights(now=END), service.run_maintenance(now=END))
    expected = reward_bundle(20, ExpeditionResult.EXCEPTIONAL).crowns
    async with database[1]() as session:
        paid = (
            await session.scalars(select(Character).where(Character.telegram_id.in_(ROSTER)))
        ).all()
        assert {(row.crowns, row.xp) for row in paid} == {(expected, 32)}
        assert await session.scalar(select(func.count()).select_from(GuildTreasuryEntry)) == 1


async def test_the_round_closes_at_the_deadline_without_the_absent(database):
    service, _ = await _travel(database)
    await _all_in(service, END)
    await _attack(service, LEADER, END)
    before = (await _fight(database)).state_version
    await service.run_fights(now=END + ROUND_WINDOW - timedelta(seconds=1))
    assert (await _fight(database)).state_version == before
    await service.run_fights(now=END + ROUND_WINDOW)
    assert (await _fight(database)).state_version > before


async def test_late_start_uses_only_who_is_in_the_room(database):
    service, _ = await _travel(database)
    await service.enter_boss(MEMBER_A, now=END)
    notices = await service.run_fights(now=FIGHT)
    assert [(row.telegram_id, row.view.started) for row in notices] == [(MEMBER_A, True)]
    assert (await _fight(database)).roster_size == 1
    assert await _code(service.enter_boss(LEADER, now=FIGHT)) == "fight_started"
    room = await service.hub(LEADER, now=FIGHT)
    assert room.fighting and "Entrar" not in str(render_expedition(room).keyboard)
    view = await _attack(service, MEMBER_A, FIGHT)
    assert isinstance(view, OathCombatView | ExpeditionResultView)


async def test_victory_pays_the_travel_result_with_xp_to_who_fell_and_who_missed(database):
    service, _ = await _travel(database)
    for actor in (LEADER, MEMBER_A):
        await service.enter_boss(actor, now=END)
    await service.run_fights(now=FIGHT)

    def nearly_won(combat):
        combat.fighters["enemy"].hp = Decimal(1)
        combat.fighters["p2"].hp = Decimal(0)

    await _edit(database, nearly_won)
    assert "Abandonar" in str(render_expedition(await service.foreground(MEMBER_A)).keyboard)
    result = await _attack(service, LEADER, FIGHT)
    assert isinstance(result, ExpeditionResultView) and result.won
    assert result.result is ExpeditionResult.EXCEPTIONAL and result.xp == 32
    assert result.damage and result.damage[0].name == "Alfa"
    finished = await _status(database)
    assert (finished.status, finished.boss_won, finished.treasury_crowns) == ("completed", True, 50)
    expected = reward_bundle(20, ExpeditionResult.EXCEPTIONAL).crowns
    async with database[1]() as session:
        for actor in ROSTER:
            row = await session.scalar(select(Character).where(Character.telegram_id == actor))
            assert (row.crowns, row.xp) == (expected, 32)
        assert await session.scalar(select(func.count()).select_from(GuildTreasuryEntry)) == 1
        payloads = (await session.scalars(select(OutboxMessage.payload))).all()
        assert sorted(row["kind"] for row in payloads) == ["found", "won"]
        assert not await has_cooperative_commitment(session, finished.guild_id)
    # Sem recompensa pessoal: só o resultado, a Tesouraria e o motivo.
    text = render_expedition(replace(result, eligible=False, active_stages=1)).text
    assert "1 dos 3 dias" in text and "Tesouraria" in text
    assert "Pontos" not in text and "Dano" not in text and "Recompensas" not in text
    # Repetir a manutenção não paga de novo.
    assert await service.run_fights(now=FIGHT + timedelta(minutes=1)) == []
    await service.run_maintenance(now=FIGHT + timedelta(minutes=1))
    async with database[1]() as session:
        row = await session.scalar(select(Character).where(Character.telegram_id == LEADER))
        assert row.crowns == expected


async def test_victory_raises_a_failed_travel_to_completed(database):
    service, _ = await _travel(database, option=POOR)
    await _all_in(service, END)
    await _edit(database, lambda c: setattr(c.fighters["enemy"], "hp", Decimal(1)))
    for actor in ROSTER:
        view = await _attack(service, actor, END)
    assert view.result is ExpeditionResult.COMPLETED and view.crowns > 0


async def test_defeat_drops_one_level_and_gives_no_xp(database):
    service, _ = await _travel(database)
    await _all_in(service, END)

    def wiped(combat):
        for key, fighter in combat.fighters.items():
            if key != "enemy":
                fighter.hp = Decimal(0)

    await _edit(database, wiped)
    notices = await service.run_fights(now=END + ROUND_WINDOW)
    assert len(notices) == 3
    view = notices[0].view
    assert (view.won, view.result, view.xp) == (False, ExpeditionResult.DEEP, 0)
    assert view.crowns == reward_bundle(20, ExpeditionResult.DEEP).crowns
    text = render_expedition(view).text
    assert text.startswith("💀 <b>Expedição Fracassada</b>") and "📉" in text and "XP" not in text


async def test_nobody_in_the_room_is_a_defeat(database):
    service, expedition = await _travel(database, option=NEUTRAL)
    notices = await service.run_fights(now=FIGHT)
    assert {row.view.result for row in notices} == {ExpeditionResult.FAILED}
    assert all(not row.view.eligible and row.view.active_stages == 3 for row in notices)
    assert "mãos vazias" in render_expedition(notices[0].view).text
    notice = await service.community_payload("absent", expedition.id)
    text = render_community_notice(notice)
    assert "ninguém apareceu" in text and "0/" not in text


async def test_three_idle_rounds_remove_the_player_and_all_idle_is_a_defeat(database):
    service, _ = await _travel(database)
    await _all_in(service, END)
    now = END
    for _ in range(IDLE_ROUNDS):
        # Vida alta: aqui só importa quem fica parado.
        await _edit(
            database,
            lambda c: [setattr(f, "hp", f.stats.hp) for f in c.fighters.values()],
        )
        await _attack(service, LEADER, now)
        now += ROUND_WINDOW
        await service.run_fights(now=now)
    assert (await _fight(database)).status == "active"
    assert await service.foreground(MEMBER_A, now=now) is None
    assert (await service.hub(MEMBER_A, now=now)).fighting
    assert await service.foreground(LEADER, now=now) is not None
    for _ in range(IDLE_ROUNDS):
        now += ROUND_WINDOW
        await service.run_fights(now=now)
    assert (await _status(database)).boss_won is False


async def test_only_the_fallen_may_abandon(database):
    service, _ = await _travel(database)
    await _all_in(service, END)
    assert await _code(service.abandon(LEADER, now=END)) == "not_down"
    await _edit(database, lambda c: setattr(c.fighters["p1"], "hp", Decimal(0)))
    assert (await service.abandon(LEADER, now=END)).fighting
    assert await service.foreground(LEADER, now=END) is None
    assert await service.foreground(MEMBER_A, now=END) is not None


async def test_consumables_are_spent_with_the_limit_of_three(database):
    service, _ = await _travel(database)
    character = await _character_id(database, LEADER)
    async with database[1].begin() as session:
        for item in CONSUMABLE_CATALOG:
            session.add(
                ConsumableStack(character_id=character, consumable_id=item, quantity=5)
            )
    await _all_in(service, END)
    await _edit(database, lambda c: setattr(c.fighters["p1"], "hp", Decimal(10)))
    view = await service.foreground(LEADER, now=END)
    assert view.consumable_budget_limit == 3
    option = next(row for row in view.consumable_options if row.effect_id is None)
    target, item = option.target_id, option.item_id
    used = await service.consume_for_activity(
        LEADER, view.activity_id, view.combat.version, item_id=item, target_id=target,
        effect_id=None, now=END,
    )
    assert used.round.acted
    for actor in (MEMBER_A, MEMBER_B):
        await _attack(service, actor, END)
    async with database[1]() as session:
        member = await session.scalar(
            select(ExpeditionFightMember).where(ExpeditionFightMember.character_id == character)
        )
        stack = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character, ConsumableStack.consumable_id == item
            )
        )
        assert (member.consumable_uses, stack.quantity) == (1, 4)


async def test_who_left_the_guild_still_fights(database):
    service, _ = await _travel(database)
    gone = await _character_id(database, MEMBER_B)
    async with database[1].begin() as session:
        await session.delete(await session.get(GuildMember, gone))
    assert isinstance(await service.hub(MEMBER_B, now=END), ExpeditionRoomView)
    assert isinstance(await _all_in(service, END), OathCombatView)


async def test_cancelled_expedition_tells_who_signed_up(database):
    await _seed(database)
    service = _service(database)
    await _pick(database, service, LEADER, MEMBER_A)
    notices = await service.run_maintenance(now=START)
    assert {row.telegram_id for row in notices} == {LEADER, MEMBER_A}
    assert isinstance(notices[0].view, ExpeditionCancelledNotice)
    screen = render_expedition(notices[0].view)
    assert "faltou gente" in screen.text and screen.keyboard is None


# ------------------------------------------------------------------------- telas


async def test_travel_screens(database):
    await _seed(database)
    service = _service(database)
    view = await _pick(database, service, *ROSTER)
    text = render_expedition(view).text
    assert "Partida</b> · <code>16/11 às 18:00" in text
    assert "Final</b> · <code>19/11 às 20:00" in text
    assert BOSS_ROUTE.boss.name not in text and "chefe" not in text.lower()
    expedition = await _launch(database, service, ())
    hub = await service.hub(LEADER, now=START)
    assert isinstance(hub, ExpeditionHubView)
    screen = render_expedition(hub)
    assert "👥 <b>Grupo</b> · <code>0/3</code>" in screen.text and screen.text.count("⏳") == 4
    assert "🌉 Seguir Ponte" in str(screen.keyboard)
    chosen = render_expedition(await service.choose(LEADER, expedition.id, 1, 0, now=START))
    assert "✅" in chosen.text and "Seguir Ponte" not in str(chosen.keyboard) + chosen.text


async def test_fight_and_group_screens(database):
    service, expedition = await _travel(database)
    await _all_in(service, END)
    screen = render_expedition(await service.foreground(LEADER, now=END))
    assert screen.text.startswith("🪵 <i>") and "🪵 <b>Arquivista do Vale</b>" in screen.text
    assert screen.timer.startswith("expedition_fight:")
    assert '"xa:' in str(screen.keyboard) or "'xa:" in str(screen.keyboard)
    for banned in ("já agiu", "Ação registrada", "sua vez", "☄️"):
        assert banned not in screen.text
    def heavy_blow(combat):
        combat.prepared_action = "golpe"

    await _edit(database, heavy_blow)
    text = render_expedition(await service.foreground(LEADER, now=END)).text
    assert "🪵 Arquivista do Vale prepara" in text and "☄️" not in text
    found = render_community_notice(await service.community_payload("found", expedition.id))
    assert "Expedição da Guilda Aurora" in found and "20:00" not in found and "{" not in found
    assert found.startswith("🚩 <b>Expedição</b>\n\n<i>") and found.count("<i>") == 2
    assert "<code>" not in found
    lost = render_community_notice(await service.community_payload("lost", expedition.id))
    assert lost.count("💀 <code>0/") == 3
    assert lost.startswith("🚩 <b>Expedição Fracassada</b>\n\n<i>A Guilda Aurora chegou")
    absent = render_community_notice(await service.community_payload("absent", expedition.id))
    assert absent.startswith("🚩 <b>Expedição Fracassada</b>\n\n<i>A Guilda Aurora abriu")
    assert absent.count("<b>") == 1


@pytest.mark.parametrize("route", EXPEDITION_ROUTE_CATALOG, ids=lambda row: row.route_id)
def test_found_notice_variants_name_the_guild_once(route):
    for text in route.boss.crowd_found:
        assert text.count("Expedição da Guilda {guild}") == 1 and text.count("\n\n") == 1


@pytest.mark.parametrize("route", EXPEDITION_ROUTE_CATALOG, ids=lambda row: row.route_id)
def test_screens_fit_a_photo_caption_with_six_long_names(route):
    entries = tuple(
        ExpeditionRosterEntry(
            LEADER, "Nome Comprido 16", 60, True, "vigia", Decimal(9999), Decimal(9999)
        )
        for _ in range(6)
    )
    forming = ExpeditionHubView(
        status="forming", route_name=route.name, route_lore=route.lore, starts_at=START,
        final_at=FIGHT, roster=entries, roster_count=6, guild_tag="CINZA",
    )
    screens = [forming]
    for stage in route.stages:
        screens.append(
            ExpeditionHubView(
                status="active", route_name=route.name, roster=entries, guild_tag="CINZA",
                stage=1, stage_ends=END, stage_flavor=stage.flavor,
            )
        )
    screens.append(
        ExpeditionRoomView(
            UUID(int=7), route.route_id, route.boss.name, route.boss.emoji, route.boss.room, FIGHT,
            "CINZA", entries,
        )
    )
    for view in screens:
        assert _length(render_expedition(view).text) <= 1024


async def test_community_notice_goes_to_the_chosen_topic(database):
    service, expedition = await _travel(database)
    calls = []

    class Bot:
        async def send_message(self, **kwargs):
            calls.append(("text", kwargs))

        async def send_photo(self, **kwargs):
            calls.append(("photo", kwargs))

    payload = {"kind": "found", "expedition_id": str(expedition.id)}
    deliver = register_expedition_notices(service, -100, 299)
    await deliver(payload, bot=Bot())
    key = "expedition.chefe.o_que_se_enreda"
    deliver = register_expedition_notices(service, -100, 299, lambda: {key: "file-id"})
    await deliver(payload, bot=Bot())
    assert [kind for kind, _ in calls] == ["text", "photo"]
    assert all(row["message_thread_id"] == 299 for _, row in calls)
    settings = SimpleNamespace(
        app_env="production", community_chat_id=None, community_expedition_topic_id=None
    )
    assert expedition_notice_target(settings) == (-1003918371529, 299)
    settings.app_env = "development"
    assert expedition_notice_target(settings)[0] is None


async def test_room_and_fight_through_the_buttons(database):
    from tests.test_oaths_expeditions_telegram import _buttons, _Client

    service, _ = await _travel(database)
    # O relógio dos botões é o real; a luta de teste só precisa estar aberta.
    async with database[1].begin() as session:
        row = await session.scalar(select(Expedition))
        row.boss_starts_at = func.now() + timedelta(hours=2)
    client = _Client(expedition_router(service, {}))
    for actor in ROSTER:
        shown = await client.click(actor, "exp:boss")
    data = _buttons(shown)
    attack = next(row for row in data if row.startswith("xa:"))
    assert ExpeditionCombatCallback.unpack(attack).target
    await client.click(MEMBER_B, attack)
    assert (await service.foreground(MEMBER_B)).round.acted
