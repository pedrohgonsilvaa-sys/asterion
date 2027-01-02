"""Background jobs: PvPvE and Group turns, Guild and Market upkeep, PvP."""

from functools import partial

from aiogram.exceptions import TelegramAPIError
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from asterion.application.account import filter_private_notices
from asterion.application.chronicle import ChronicleService
from asterion.application.craft_orders import CraftOrderService
from asterion.application.craft_services import CraftServiceService
from asterion.application.elixirs import ElixirService
from asterion.application.expeditions import ExpeditionService
from asterion.application.flagelos import FlageloService
from asterion.application.guild_battle import GuildBattleService
from asterion.application.guilds import GuildService
from asterion.application.market import MarketService
from asterion.application.oaths import OathService
from asterion.application.outbox import OutboxDispatcher
from asterion.application.payments import (
    PaymentService,
    build_provider,
    payment_config,
    register_outbox_handler,
)
from asterion.application.pvp import PvpCombatView, PvpResultView, PvpService
from asterion.application.road import RoadService
from asterion.application.trades import TradeService
from asterion.application.world_event_veu import VeuEventService, VeuEventUpkeep
from asterion.application.world_event_veu_combat import EngineRoundSimulator
from asterion.application.world_event_veu_views import VeuEventViews
from asterion.bot.achievement_notice import achievement_target, register_achievement_notices
from asterion.bot.chronicle_handlers import (
    chronicle_notice_target,
    send_chronicle_notices,
)
from asterion.bot.craft_order_ui import expired_notice
from asterion.bot.expedition_handlers import (
    deliver_expedition_notices,
    expedition_notice_target,
    register_expedition_notices,
)
from asterion.bot.flagelo_handlers import (
    notice_target,
    register_flagelo_notices,
)
from asterion.bot.guild_battle_handlers import (
    guild_battle_notice_target,
    register_guild_battle_notices,
    without_live,
)
from asterion.bot.guild_battle_ui import render_guild_battle
from asterion.bot.legacy_mark_notices import enqueue_legacy_mark_notices
from asterion.bot.oath_handlers import oath_notice_target, register_oath_notices
from asterion.bot.oath_ui import render_oath
from asterion.bot.ops_alerts import AlertThresholds, OpsAlerter, check_and_alert
from asterion.bot.pvp_handlers import allowed_notices, deliver_notices
from asterion.bot.pvp_ui import render_pvp
from asterion.bot.runtime import get_bot_runtime
from asterion.bot.telegram_outbox import TelegramOutbox, enqueue_notices
from asterion.bot.world_event_veu_handlers import (
    register_veu_community_notices,
    veu_notice_target,
)
from asterion.config import get_settings
from asterion.infrastructure.db.job_lock import run_exclusive
from asterion.infrastructure.db.session import SessionFactory, engine
from asterion.infrastructure.metrics import instrument_job

OPS_ALERTS_JOB = "ops-alerts"


LIVE_VIEWS = (PvpCombatView, PvpResultView)


def build_round_scheduler() -> AsyncIOScheduler:
    settings = get_settings()
    road = RoadService(SessionFactory, settings.server_id)
    guilds = GuildService(SessionFactory, settings.server_id)
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        # Buscas e rodadas do PvPvE do Desbravar que ninguém está olhando.
        road.pvpve.run_maintenance,
        "interval",
        seconds=5,
        id="pvpve-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    # Group Hunt turns have their own 180s timer: the shared turn is passed ("hold")
    # when the active player does not act. Not the Road activity grace.
    group_hunts = road.group_hunts
    scheduler.add_job(
        group_hunts.run_maintenance,
        "interval",
        seconds=5,
        id="group-hunt-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    # Finished Obras, Leader succession and due dissolutions also run lazily on
    # every Guild action; this sweep covers Guilds nobody opens.
    scheduler.add_job(
        guilds.run_maintenance,
        "interval",
        seconds=60,
        id="guild-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    # Listings and trades also settle lazily; this covers the ones nobody opens.
    for job_id, job in (
        ("market-upkeep", MarketService(SessionFactory, settings.server_id).run_maintenance),
        ("trade-upkeep", TradeService(SessionFactory, settings.server_id).run_maintenance),
        ("elixir-upkeep", ElixirService(SessionFactory, settings.server_id).run_maintenance),
        (
            "craft-service-upkeep",
            CraftServiceService(SessionFactory, settings.server_id).run_maintenance,
        ),
    ):
        scheduler.add_job(
            job,
            "interval",
            seconds=60,
            id=job_id,
            max_instances=1,
            coalesce=True,
            replace_existing=True,
        )
    craft_orders = CraftOrderService(SessionFactory, settings.server_id)

    async def run_order_expiry() -> None:
        expired = await craft_orders.run_maintenance()
        if not (expired and settings.telegram_bot_enabled and settings.telegram_bot_token):
            return
        bot = get_bot_runtime().bot
        for notice in expired:
            try:
                await bot.send_message(notice.telegram_id, expired_notice(notice.title))
            except TelegramAPIError:
                continue  # O que estava guardado já voltou.

    scheduler.add_job(
        run_order_expiry,
        "interval",
        seconds=60,
        id="craft-order-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    # Notices go through the Outbox; importing telegram_outbox registers its handler.
    outbox = TelegramOutbox(SessionFactory)
    pvp = PvpService(SessionFactory, settings.server_id)

    async def run_pvp_maintenance() -> None:
        notices = await pvp.run_maintenance()
        if notices and settings.telegram_bot_enabled and settings.telegram_bot_token:
            allowed = await allowed_notices(SessionFactory, settings.server_id, notices)
            # A rodada dura 30s: a luta é redesenhada na hora; o resto segue pelo
            # Outbox, que despacha a cada minuto.
            live = [item for item in allowed if isinstance(item.view, LIVE_VIEWS)]
            await deliver_notices(get_bot_runtime().bot, live)
            rest = [item for item in allowed if item not in live]
            await enqueue_notices(outbox, "pvp", rest, render_pvp)

    # Turn timers, Entry Confirmations, pairing, the Arena windows and decay.
    scheduler.add_job(
        run_pvp_maintenance,
        "interval",
        # Curto: a rodada de 30s precisa resolver e redesenhar logo que o tempo acaba.
        seconds=2,
        id="pvp-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    guild_battle = GuildBattleService(SessionFactory, settings.server_id)
    register_guild_battle_notices(*guild_battle_notice_target(settings))

    async def run_guild_battle_maintenance() -> None:
        notices = await guild_battle.run_maintenance()
        if notices and settings.telegram_bot_enabled and settings.telegram_bot_token:
            allowed = await guild_battle.deliverable(without_live(notices))
            await enqueue_notices(outbox, "guild_battle", allowed, render_guild_battle)

    # Group notices, pairing and both Fronts at 21:00, the Champion and the shared 30 s
    # rounds; the interval is short so an overdue round does not wait long.
    # Each notice follows its notification category (Essenciais or PvP/Batalha).
    scheduler.add_job(
        run_guild_battle_maintenance,
        "interval",
        seconds=2,
        id="guild-battle-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    veu_service = VeuEventService(SessionFactory, settings.server_id, EngineRoundSimulator())
    veu_upkeep = VeuEventUpkeep(veu_service)
    veu_views = VeuEventViews(veu_service)
    register_veu_community_notices(
        veu_views,
        *veu_notice_target(settings),
        lambda: get_settings().creation_images,
    )

    # Openings, 30 s rounds (closed early when everyone present has acted), the deadline and
    # paying finished occurrences. The interval is short so early closes and openings are
    # picked up quickly.
    scheduler.add_job(
        veu_upkeep.tick,
        "interval",
        seconds=2,
        id="veu-event-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    # O Despertar dos Flagelos: contribuições/spawn, oportunidades de 10 s, escalonamento por
    # abandono, morte e liquidação. Intervalo curto pela janela de 10 s; cada passo é
    # idempotente e a trava exclusiva dos jobs (abaixo) impede duas instâncias juntas.
    flagelos = FlageloService(SessionFactory, settings.server_id)
    register_flagelo_notices(
        flagelos,
        *notice_target(settings),
        lambda: get_settings().creation_images,
    )

    scheduler.add_job(
        flagelos.tick,
        "interval",
        seconds=2,
        id="flagelo-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    register_achievement_notices(
        SessionFactory,
        *achievement_target(settings),
        lambda: get_settings().creation_images,
    )
    # Crônica: vote close and snapshot, runoff, finalization (Renome soft reset,
    # Salão da Vigília, new Batalha de Guildas standings) and the T+14d liquidation.
    scheduler.add_job(
        ChronicleService(SessionFactory, settings.server_id).run_maintenance,
        "interval",
        seconds=60,
        id="chronicle-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    scheduler.add_job(
        partial(
            send_chronicle_notices,
            ChronicleService(SessionFactory, settings.server_id),
            outbox,
            *chronicle_notice_target(settings),
        ),
        "interval",
        seconds=300,
        id="chronicle-notices",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    # §35.2 payments: the Outbox confirms each notice with the provider; this job
    # expires unpaid orders and removes the temporary Patrono cosmetics when due.
    payments = PaymentService(
        SessionFactory, settings.server_id, payment_config(settings), build_provider(settings)
    )
    register_outbox_handler(payments)
    scheduler.add_job(
        payments.run_maintenance,
        "interval",
        seconds=60,
        id="payments-upkeep",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    # Transactional Outbox: claims with SKIP LOCKED, so several instances are safe.
    scheduler.add_job(
        OutboxDispatcher(SessionFactory).run_maintenance,
        "interval",
        seconds=5,
        id="outbox-dispatch",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    oaths = OathService(SessionFactory, settings.server_id)
    expeditions = ExpeditionService(SessionFactory, settings.server_id)

    register_oath_notices(oaths, *oath_notice_target(settings))

    async def deliver_oath(notices) -> None:
        if notices and settings.telegram_bot_enabled and settings.telegram_bot_token:
            allowed = await filter_private_notices(
                SessionFactory, settings.server_id, notices, "guild"
            )
            await enqueue_notices(outbox, "oath", allowed, render_oath)

    async def run_oath_maintenance() -> None:
        await deliver_oath(await oaths.run_maintenance())

    async def run_oath_rounds() -> None:
        await deliver_oath(await oaths.resolve_due())

    # Provação simultânea: fecha a rodada de 30 s de quem não escolheu.
    scheduler.add_job(
        run_oath_rounds,
        "interval",
        seconds=2,
        id="oath-rounds",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )

    register_expedition_notices(
        expeditions,
        *expedition_notice_target(settings),
        lambda: get_settings().creation_images,
    )

    async def deliver_expedition(notices) -> None:
        if notices and settings.telegram_bot_enabled and settings.telegram_bot_token:
            allowed = await filter_private_notices(
                SessionFactory, settings.server_id, notices, "guild"
            )
            await deliver_expedition_notices(outbox, allowed)

    async def run_expedition_maintenance() -> None:
        await deliver_expedition(await expeditions.run_maintenance())

    async def run_expedition_fights() -> None:
        await deliver_expedition(await expeditions.run_fights())

    # Chefe da Expedição: começa a luta na hora, fecha a rodada de 30 s e conclui.
    scheduler.add_job(
        run_expedition_fights,
        "interval",
        seconds=2,
        id="expedition-rounds",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )

    async def run_legacy_mark_notices() -> None:
        if settings.telegram_bot_enabled and settings.telegram_bot_token:
            await enqueue_legacy_mark_notices(outbox, SessionFactory, settings.server_id)

    # Marcas de Legado: Vigia do Vigor, Lembrete de Recargas e Mensageiro (via Outbox).
    scheduler.add_job(
        run_legacy_mark_notices,
        "interval",
        seconds=60,
        id="legacy-mark-notices",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )

    # Cycle openings, idle Provações, the grace period and paying finished cycles.
    # Frozen rosters, closed stages and paying finished Expedições.
    for job_id, job in (
        ("oath-upkeep", run_oath_maintenance),
        ("expedition-upkeep", run_expedition_maintenance),
    ):
        scheduler.add_job(
            job,
            "interval",
            seconds=15,
            id=job_id,
            max_instances=1,
            coalesce=True,
            replace_existing=True,
        )
    # Operator alerts (B6): direct Telegram message, never the Outbox.
    if settings.alert_chat_id is not None and settings.telegram_bot_enabled:
        alerter = OpsAlerter(
            send=_alert_sender(settings.alert_chat_id),
            thresholds=AlertThresholds(
                job_failures=settings.alert_job_failures,
                outbox_backlog=settings.alert_outbox_backlog,
                outbox_age_seconds=settings.alert_outbox_age_seconds,
                cooldown_seconds=settings.alert_cooldown_seconds,
            ),
        )

        async def run_ops_alerts() -> None:
            await check_and_alert(alerter, engine, SessionFactory)

        scheduler.add_job(
            run_ops_alerts,
            "interval",
            seconds=60,
            id=OPS_ALERTS_JOB,
            max_instances=1,
            coalesce=True,
            replace_existing=True,
        )
    # Metrics (B6): runs, failures in a row and duration of every job.
    for job in scheduler.get_jobs():
        job.modify(func=instrument_job(job.id, job.func))
    # One execution per tick across all instances (the Outbox claims rows itself).
    # Each lock holds a connection while its job runs, so the locks get their own
    # pool: one connection per job (max_instances=1), never the game's pool.
    # The alerts skip the lock: they must still run when the database is down.
    unlocked = {"outbox-dispatch", OPS_ALERTS_JOB}
    locked = [job for job in scheduler.get_jobs() if job.id not in unlocked]
    lock_engine = create_async_engine(
        settings.database_url, pool_pre_ping=True, pool_size=len(locked), max_overflow=0
    )
    for job in locked:
        job.modify(func=_exclusive(lock_engine, job.id, job.func))
    return scheduler


def _alert_sender(chat_id: int):
    async def send(text: str) -> None:
        from asterion.bot.runtime import get_bot_runtime

        await get_bot_runtime().bot.send_message(chat_id, text)

    return send


def _exclusive(lock_engine: AsyncEngine, job_id, job):
    async def run() -> None:
        await run_exclusive(lock_engine, job_id, job)

    return run
