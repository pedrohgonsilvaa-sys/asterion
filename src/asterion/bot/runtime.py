from dataclasses import dataclass
from functools import lru_cache, partial

from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application.account import AccountService, filter_private_notices
from asterion.application.active_arts import ActiveArtService
from asterion.application.armor_proficiency import ArmorTrainerService
from asterion.application.belt import BeltService
from asterion.application.character_surfaces import CharacterSurfacesService
from asterion.application.chronicle import ChronicleService
from asterion.application.chronicle_activities import ChronicleActivityService
from asterion.application.chronicle_encounters import ChronicleEncounterService
from asterion.application.class_trials import ClassTrialService
from asterion.application.conquest_shop import ConquestShopService
from asterion.application.consumables import ConsumableService
from asterion.application.contracts import ContractService
from asterion.application.contracts import set_enabled as set_contracts_enabled
from asterion.application.contracts import set_types_enabled as set_contract_types_enabled
from asterion.application.cosmetics import CosmeticService
from asterion.application.craft_orders import CraftOrderService
from asterion.application.craft_services import CraftServiceService
from asterion.application.crafting import CraftingService
from asterion.application.creation import CreationService
from asterion.application.doctrines import DoctrineService
from asterion.application.dungeons import DungeonService
from asterion.application.encounters import EncounterService
from asterion.application.engagement import DailyGiftService
from asterion.application.equipment import EquipmentService
from asterion.application.equipment_modifications import EquipmentModificationService
from asterion.application.equipment_view import EquipmentViewService
from asterion.application.expeditions import ExpeditionService
from asterion.application.flagelos import FlageloService
from asterion.application.foreground import fight_kind
from asterion.application.groups import GroupService
from asterion.application.guild_battle import GuildBattleService
from asterion.application.guilds import GuildService
from asterion.application.inventory import InventoryService
from asterion.application.item_discard import DiscardService
from asterion.application.legacy import LegacyService
from asterion.application.legacy_marks import LegacyMarksService
from asterion.application.market import MarketService
from asterion.application.npc_shop import NpcShopService
from asterion.application.oaths import OathService
from asterion.application.path_selection import PathSelectionService
from asterion.application.payments import PaymentService, build_provider, payment_config
from asterion.application.professions import ProfessionService
from asterion.application.prologue import PrologueService
from asterion.application.promo_codes import PromoCodeService
from asterion.application.pvp import PvpService
from asterion.application.ranking import RankingService
from asterion.application.recruitment import RecruitmentService
from asterion.application.road import BRAZIER_DETAILS, RoadService
from asterion.application.sanctions import SanctionService
from asterion.application.side_missions import SideMissionService
from asterion.application.side_missions import set_enabled as set_side_missions_enabled
from asterion.application.social import SocialService
from asterion.application.story import StoryService
from asterion.application.story import set_enabled as set_story_enabled
from asterion.application.talents import TalentService
from asterion.application.tdo_explore import TdoExploreService
from asterion.application.trades import TradeService
from asterion.application.ttk_telemetry import configure as configure_ttk_telemetry
from asterion.application.warehouse import WarehouseService
from asterion.application.weapon_proficiency import WeaponTrainerService
from asterion.application.world import WorldService
from asterion.application.world_event_veu import VeuEventService
from asterion.application.world_event_veu_combat import EngineRoundSimulator
from asterion.application.world_event_veu_views import VeuEventViews
from asterion.application.world_events import WorldEventService
from asterion.bot.armor_trainer_handlers import armor_trainer_router
from asterion.bot.asset_catalog import build_asset_images
from asterion.bot.belt_handlers import belt_router
from asterion.bot.benefits_handlers import benefits_router
from asterion.bot.character_progression_handlers import character_progression_router
from asterion.bot.character_surfaces_handlers import character_surfaces_router
from asterion.bot.chronicle_handlers import chronicle_router
from asterion.bot.class_trial_handlers import class_trial_router
from asterion.bot.combat_handlers import combat_router
from asterion.bot.conquest_shop_handlers import conquest_shop_router
from asterion.bot.contracts_handlers import ContractFind, contracts_router
from asterion.bot.cosmetics_handlers import cosmetics_router
from asterion.bot.craft_order_handlers import craft_order_router
from asterion.bot.craft_service_handlers import craft_service_router
from asterion.bot.creation_handlers import (
    creation_router,
    set_character_art_lookup,
    set_cosmetic_choice_lookup,
)
from asterion.bot.desbravar_finds import SideFind
from asterion.bot.doctrines_handlers import doctrines_router
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.encounter_handlers import EncounterFind, encounter_router
from asterion.bot.equipment_handlers import equipment_router
from asterion.bot.equipment_modification_handlers import equipment_modification_router
from asterion.bot.expedition_handlers import expedition_router, runtime_expedition_notifier
from asterion.bot.flagelo_handlers import flagelo_router
from asterion.bot.group_pull import GroupStarter
from asterion.bot.groups_handlers import GROUP_CHAT_ID, GROUP_TOPIC_ID, groups_router
from asterion.bot.guards import FloodGuardMiddleware, SuspensionMiddleware
from asterion.bot.guild_activity import GuildActivityMiddleware
from asterion.bot.guild_battle_handlers import guild_battle_router
from asterion.bot.guilds_handlers import guilds_router
from asterion.bot.legacy_marks_handlers import legacy_marks_router
from asterion.bot.market_handlers import market_router
from asterion.bot.metrics_middleware import MetricsMiddleware
from asterion.bot.npc_shop_handlers import npc_shop_router
from asterion.bot.oath_handlers import oath_group_router, oath_router, runtime_oath_notifier
from asterion.bot.path_handlers import path_router
from asterion.bot.popup_text import PopupEmojiMiddleware
from asterion.bot.profession_handlers import profession_router
from asterion.bot.proximo_evento_handlers import proximo_evento_router
from asterion.bot.pvp_handlers import pvp_router
from asterion.bot.pvpve_handlers import pvpve_router
from asterion.bot.ranking_handlers import ranking_router
from asterion.bot.refresh import (
    CommandTapMiddleware,
    LastViewMiddleware,
    refresh_router,
)
from asterion.bot.refuge_hud import RefugeHudLoader
from asterion.bot.settings_handlers import settings_router
from asterion.bot.shop_handlers import shop_router
from asterion.bot.side_handlers import side_router
from asterion.bot.social_handlers import social_router
from asterion.bot.story_handlers import story_router
from asterion.bot.tdo_navigation_labels import TdoReturnLabelMiddleware
from asterion.bot.text_prompt import PromptResetMiddleware
from asterion.bot.weapon_trainer_handlers import weapon_trainer_router
from asterion.bot.world_event_veu_handlers import veu_event_router
from asterion.bot.world_handlers import world_router
from asterion.config import get_settings
from asterion.domain.creation import NamePolicy
from asterion.domain.prologue import PROFILE
from asterion.infrastructure.db.models import Character, CharacterCosmeticSelection, WorldState
from asterion.infrastructure.db.session import SessionFactory


@dataclass(frozen=True, slots=True)
class BotRuntime:
    bot: Bot
    dispatcher: Dispatcher


@lru_cache
def get_bot_runtime() -> BotRuntime:
    settings = get_settings()
    if not settings.telegram_bot_enabled or not settings.telegram_bot_token:
        raise RuntimeError("Telegram bot is disabled or has no token configured")
    # Art found in assets/ is the default; ASTERION_CREATION_IMAGES overrides per key.
    settings.creation_images = {
        **build_asset_images(tuple(BRAZIER_DETAILS)),
        **settings.creation_images,
    }

    async def _character_art(telegram_id: int) -> tuple[str, str | None, str] | None:
        async with SessionFactory() as session:
            row = (
                await session.execute(
                    select(Character.race, Character.gender, Character.character_class).where(
                        Character.telegram_id == telegram_id,
                        Character.server_id == settings.server_id,
                    )
                )
            ).first()
        return (row[0], row[1], row[2]) if row else None

    set_character_art_lookup(_character_art)

    async def _cosmetic_choices(telegram_id: int) -> dict[str, str]:
        async with SessionFactory() as session:
            rows = (
                await session.execute(
                    select(
                        CharacterCosmeticSelection.cosmetic_type,
                        CharacterCosmeticSelection.cosmetic_id,
                    )
                    .join(Character, Character.id == CharacterCosmeticSelection.character_id)
                    .where(
                        Character.telegram_id == telegram_id,
                        Character.server_id == settings.server_id,
                    )
                )
            ).all()
        return {cosmetic_type: cosmetic_id for cosmetic_type, cosmetic_id in rows}

    set_cosmetic_choice_lookup(_cosmetic_choices)

    async def _character_region(telegram_id: int) -> str | None:
        async with SessionFactory() as session:
            return await session.scalar(
                select(WorldState.region)
                .join(Character, Character.id == WorldState.character_id)
                .where(
                    Character.telegram_id == telegram_id,
                    Character.server_id == settings.server_id,
                )
            )

    dispatcher = Dispatcher(disable_fsm=True)
    # Registered first, so they run before every other update middleware and handler.
    # Metrics come first of all, so dropped and failed updates are counted too.
    dispatcher.update.outer_middleware(MetricsMiddleware())
    dispatcher.update.outer_middleware(
        FloodGuardMiddleware(
            burst=settings.rate_limit_burst, per_second=settings.rate_limit_per_second
        )
    )
    dispatcher.update.outer_middleware(SuspensionMiddleware(SanctionService(SessionFactory)))
    # Prompts de texto temporários: qualquer botão encerra o pedido aberto (2026-11-26 §2).
    dispatcher.callback_query.outer_middleware(PromptResetMiddleware())
    last_views = LastViewMiddleware()
    dispatcher.callback_query.outer_middleware(last_views)
    prologue = PrologueService(SessionFactory, settings.server_id, PROFILE)
    world = WorldService(SessionFactory, settings.server_id)
    legacy = LegacyService(SessionFactory, settings.server_id)
    legacy_marks = LegacyMarksService(SessionFactory, settings.server_id)
    weapon_trainer = WeaponTrainerService(SessionFactory, settings.server_id)
    armor_trainer = ArmorTrainerService(SessionFactory, settings.server_id)
    groups = GroupService(SessionFactory, settings.server_id)
    road = RoadService(SessionFactory, settings.server_id)
    tdo_explore = TdoExploreService(SessionFactory, settings.server_id)
    refuge_hud = RefugeHudLoader(
        DailyGiftService(SessionFactory, settings.server_id),
        ChronicleService(SessionFactory, settings.server_id),
        guild_tag=GuildService(SessionFactory, settings.server_id).tag_of,
        flagelos=FlageloService(SessionFactory, settings.server_id),
        groups=groups,
        story=StoryService(SessionFactory, settings.server_id),
        side=SideMissionService(SessionFactory, settings.server_id),
        contracts=ContractService(SessionFactory, settings.server_id, road),
    )
    inventory = InventoryService(SessionFactory, settings.server_id)
    warehouse = WarehouseService(SessionFactory, settings.server_id)
    discard = DiscardService(SessionFactory, settings.server_id)
    equipment = EquipmentService(SessionFactory, settings.server_id)
    equipment_views = EquipmentViewService(SessionFactory, settings.server_id)
    equipment_modifications = EquipmentModificationService(SessionFactory, settings.server_id)
    consumables = ConsumableService(SessionFactory, settings.server_id)
    class_trials = ClassTrialService(SessionFactory, settings.server_id)
    paths = PathSelectionService(SessionFactory, settings.server_id)
    active_arts = ActiveArtService(SessionFactory, settings.server_id)
    talents = TalentService(SessionFactory, settings.server_id)
    professions = ProfessionService(SessionFactory, settings.server_id)
    crafting = CraftingService(SessionFactory, settings.server_id)
    dungeons = DungeonService(SessionFactory, settings.server_id)
    character_surfaces = CharacterSurfacesService(SessionFactory, settings.server_id)
    cosmetics = CosmeticService(SessionFactory, settings.server_id)
    doctrines = DoctrineService(SessionFactory, settings.server_id)
    account = AccountService(
        SessionFactory,
        settings.server_id,
        NamePolicy(settings.blocked_character_names),
    )
    # First on purpose: /start and /menu must resume a PvP activity (39.4).
    pvp_service = PvpService(SessionFactory, settings.server_id)
    dispatcher.include_router(
        refresh_router(
            dispatcher,
            last_views,
            road,
            settings.creation_images,
            partial(fight_kind, SessionFactory, server_id=settings.server_id),
        )
    )
    dispatcher.include_router(proximo_evento_router())
    dispatcher.include_router(pvp_router(pvp_service, settings.creation_images))
    dispatcher.include_router(
        belt_router(BeltService(SessionFactory, settings.server_id), settings.creation_images)
    )
    dispatcher.include_router(
        ranking_router(
            RankingService(SessionFactory, settings.server_id),
            pvp_service,
            settings.creation_images,
        )
    )
    # Also before the world routers: /start must resume a Batalha de Guildas fight.
    dispatcher.include_router(
        guild_battle_router(
            GuildBattleService(SessionFactory, settings.server_id), settings.creation_images
        )
    )
    chronicle_activities = ChronicleActivityService(
        SessionFactory, settings.server_id, road.latest_explorable_local
    )
    chronicle_encounters = ChronicleEncounterService(
        SessionFactory,
        settings.server_id,
        road.latest_explorable_local,
        road.recover_normal_pve_defeat,
        groups,
    )
    # O Líder inicia e o Grupo inteiro entra (Desbravar, Provação e Crônica).
    starter = GroupStarter(
        groups, settings.creation_images, road=road, chronicle=chronicle_encounters
    )
    # Also before the world routers: /start must resume an Encontro da Crônica.
    dispatcher.include_router(
        chronicle_router(
            ChronicleService(SessionFactory, settings.server_id),
            settings.creation_images,
            chronicle_activities,
            chronicle_encounters,
            starter,
        )
    )
    world_events = WorldEventService(
        SessionFactory, settings.server_id, latest_local=road.latest_explorable_local
    )
    # A Ruptura do Véu replaces the regional World Event flow (Eventos Mundiais).
    # Com o motor: a rodada em que todos agiram é resolvida aqui, no clique do último jogador.
    veu_service = VeuEventService(SessionFactory, settings.server_id, EngineRoundSimulator())
    veu_views = VeuEventViews(veu_service)
    dispatcher.include_router(
        veu_event_router(veu_service, veu_views, settings.creation_images, groups)
    )
    # O Despertar dos Flagelos: antes do creation_router (deep link ``/start flagelo``).
    flagelos = FlageloService(SessionFactory, settings.server_id)
    dispatcher.include_router(flagelo_router(flagelos, settings.creation_images, groups))
    async def oath_notifier(notices):
        allowed = await filter_private_notices(
            SessionFactory, settings.server_id, list(notices), "guild"
        )
        await runtime_oath_notifier(allowed)

    oaths = OathService(SessionFactory, settings.server_id, notifier=oath_notifier)
    starter.oaths = oaths
    # Also before the world routers: /start must resume a Provação.
    dispatcher.include_router(oath_router(oaths, settings.creation_images, groups))
    dispatcher.include_router(oath_group_router(oaths))

    async def expedition_notifier(notices):
        allowed = await filter_private_notices(
            SessionFactory, settings.server_id, list(notices), "guild"
        )
        await runtime_expedition_notifier(allowed)

    expeditions = ExpeditionService(
        SessionFactory, settings.server_id, notifier=expedition_notifier
    )
    # Também antes dos routers do mundo: /start volta para a luta contra o chefe.
    dispatcher.include_router(expedition_router(expeditions, settings.creation_images))
    dispatcher.include_router(
        settings_router(account, character_surfaces, settings.creation_images)
    )
    dispatcher.include_router(
        character_surfaces_router(
            character_surfaces,
            settings.creation_images,
            social=SocialService(SessionFactory, settings.server_id),
            community_chat_id=settings.community_chat_id,
            global_topic_id=settings.community_global_topic_id,
            stories_topic_id=settings.community_stories_topic_id,
            history_test_names=settings.history_share_test_names,
            guild_tag_of=GuildService(SessionFactory, settings.server_id).tag_of,
        )
    )
    dispatcher.include_router(cosmetics_router(cosmetics, settings.creation_images))
    dispatcher.include_router(doctrines_router(doctrines, settings.creation_images))
    dispatcher.include_router(legacy_marks_router(legacy_marks, settings.creation_images))
    dispatcher.include_router(
        weapon_trainer_router(weapon_trainer, settings.creation_images)
    )
    dispatcher.include_router(armor_trainer_router(armor_trainer, settings.creation_images))
    dispatcher.include_router(
        npc_shop_router(
            NpcShopService(SessionFactory, settings.server_id), settings.creation_images
        )
    )
    dispatcher.include_router(
        conquest_shop_router(
            ConquestShopService(SessionFactory, settings.server_id), settings.creation_images
        )
    )
    # P7 is deliberately placed before the shared Group/Combat/World routers so
    # its self-contained regional callbacks can fall through safely when they
    # do not belong to P7.
    guilds = GuildService(SessionFactory, settings.server_id)
    # Every authenticated update counts as activity for the Leader succession.
    dispatcher.update.outer_middleware(GuildActivityMiddleware(guilds))
    # Presença do Grupo (Ausente no HUD): no máximo uma gravação por minuto por jogador.
    dispatcher.update.outer_middleware(GuildActivityMiddleware(groups))
    dispatcher.include_router(guilds_router(guilds, settings.creation_images))
    # Before creation_router: its /start would swallow Shop deep links.
    craft_services = CraftServiceService(SessionFactory, settings.server_id)
    dispatcher.include_router(
        market_router(
            MarketService(SessionFactory, settings.server_id),
            TradeService(SessionFactory, settings.server_id),
            settings.creation_images,
            community_chat_id=settings.community_chat_id,
            community_topic_id=settings.community_market_topic_id,
            services=craft_services,
        )
    )
    dispatcher.include_router(craft_service_router(craft_services, settings.creation_images))
    craft_orders = CraftOrderService(SessionFactory, settings.server_id)
    dispatcher.include_router(craft_order_router(craft_orders, settings.creation_images))
    # Contratos Regionais: dormant unless ASTERION_CONTRACTS_ENABLED
    # (see docs/CONTRATOS_REGIONAIS_CONFLITOS.md).
    set_contracts_enabled(settings.contracts_enabled)
    set_contract_types_enabled(settings.contract_types_enabled)
    configure_ttk_telemetry(
        enabled=settings.ttk_telemetry, build_version=settings.build_version
    )
    dispatcher.include_router(
        contracts_router(
            ContractService(SessionFactory, settings.server_id, road),
            settings.creation_images,
            StoryService(SessionFactory, settings.server_id),
        )
    )
    # Also before creation_router, for the same deep-link reason.
    dispatcher.include_router(
        social_router(
            SocialService(SessionFactory, settings.server_id),
            settings.creation_images,
            groups=groups,
            community_chat_id=settings.community_chat_id,
            relatos_topic_id=settings.community_relatos_topic_id,
        )
    )
    dispatcher.include_router(
        shop_router(
            PaymentService(
                SessionFactory,
                settings.server_id,
                payment_config(settings),
                build_provider(settings),
            ),
            settings.creation_images,
        )
    )
    dispatcher.include_router(
        benefits_router(
            DailyGiftService(SessionFactory, settings.server_id),
            RecruitmentService(SessionFactory, settings.server_id),
            PromoCodeService(SessionFactory, settings.server_id),
            settings.creation_images,
            community_url=settings.community_url,
            community_links={
                "instagram": settings.community_instagram_url,
            },
            shop_open=bool(getattr(settings, "payments_enabled", False)),
        )
    )
    dispatcher.include_router(
        groups_router(
            groups,
            settings.creation_images,
            community_chat_id=settings.community_chat_id or GROUP_CHAT_ID,
            group_topic_id=settings.community_group_topic_id or GROUP_TOPIC_ID,
            road=road,
            oaths=oaths,
            chronicle=chronicle_encounters,
            social=SocialService(SessionFactory, settings.server_id),
            starter=starter,
        )
    )
    dispatcher.include_router(path_router(paths, class_trials, settings.creation_images))
    dispatcher.include_router(
        character_progression_router(talents, active_arts, settings.creation_images)
    )
    dispatcher.include_router(
        profession_router(
            professions, crafting, character_surfaces, settings.creation_images
        )
    )
    dispatcher.include_router(class_trial_router(class_trials, settings.creation_images))
    dispatcher.include_router(dungeon_router(dungeons, settings.creation_images, groups))
    dispatcher.include_router(
        combat_router(
            prologue,
            settings.creation_images,
            world,
            road,
            dungeons=dungeons,
            world_events=world_events,
            oaths=oaths,
            expeditions=expeditions,
            chronicle=chronicle_encounters,
        )
    )
    dispatcher.include_router(
        equipment_router(
            equipment_views,
            equipment,
            inventory,
            settings.creation_images,
            road=road,
        )
    )
    dispatcher.include_router(
        equipment_modification_router(
            equipment_modifications,
            equipment_views,
            inventory,
            settings.creation_images,
            equipment,
        )
    )
    # História em 6 atos: desligada até ASTERION_STORY_ENABLED=true.
    set_story_enabled(settings.story_enabled)
    story = StoryService(SessionFactory, settings.server_id)
    set_side_missions_enabled(settings.side_missions_enabled)
    side = SideMissionService(SessionFactory, settings.server_id)
    encounters = EncounterService(SessionFactory, settings.server_id)
    dispatcher.include_router(encounter_router(encounters, road, settings.creation_images))
    dispatcher.include_router(
        side_router(
            side,
            road,
            settings.creation_images,
            story,
            trainers=(weapon_trainer, armor_trainer),
            professions=professions,
        )
    )
    dispatcher.include_router(story_router(
            story,
            road,
            settings.creation_images,
            dungeons,
            ContractService(SessionFactory, settings.server_id, road),
            side,
        ))
    dispatcher.include_router(pvpve_router(road, settings.creation_images))
    dispatcher.include_router(
        world_router(
            world,
            settings.creation_images,
            road,
            inventory,
            consumables,
            prologue=prologue,
            community_url=settings.community_url,
            community_chat_id=settings.community_chat_id,
            class_trials=class_trials,
            dungeons=dungeons,
            legacy=legacy,
            warehouse=warehouse,
            discard=discard,
            trainers=(weapon_trainer, armor_trainer),
            professions=professions,
            chronicle_activities=chronicle_activities,
            chronicle_encounters=chronicle_encounters,
            tdo_explore=tdo_explore,
            refuge_hud=refuge_hud,
            guilds=guilds,
            story=story,
            starter=starter,
            side=side,
            finds=(
                SideFind(side),
                ContractFind(ContractService(SessionFactory, settings.server_id, road)),
                EncounterFind(encounters),
            ),
        )
    )
    dispatcher.include_router(
        creation_router(
            CreationService(
                SessionFactory,
                settings.server_id,
                NamePolicy(settings.blocked_character_names),
            ),
            settings.creation_images,
            prologue,
            world,
            road,
            class_trials=class_trials,
            dungeons=dungeons,
            tdo_explore=tdo_explore,
            refuge_hud=refuge_hud,
            community_url=settings.community_url,
            instagram_url=settings.community_instagram_url,
        )
    )
    bot = Bot(token=settings.telegram_bot_token)
    # UI v1.6.2, 66.1 item 6: nas Terras do Ocaso o retorno se chama Voltar ao Refúgio.
    bot.session.middleware(TdoReturnLabelMiddleware(_character_region))
    # v3.0: nenhum pop-up do Telegram leva emoji.
    bot.session.middleware(PopupEmojiMiddleware())
    # Atalhos do botão azul "Menu" do Telegram.
    bot.session.middleware(CommandTapMiddleware(last_views))
    return BotRuntime(bot=bot, dispatcher=dispatcher)
