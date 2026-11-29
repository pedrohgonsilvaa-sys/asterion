# ruff: noqa: E501
import random
from uuid import UUID

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from asterion.application.altos_missions import AltosMissionService, AltosMissionView
from asterion.application.chronicle_activities import ChronicleActivityService
from asterion.application.chronicle_encounters import ChronicleEncounterService
from asterion.application.class_trials import ClassTrialService
from asterion.application.consumables import ConsumableService
from asterion.application.dungeons import DungeonService
from asterion.application.foreground import has_foreground_for_actor
from asterion.application.guilds import GuildService
from asterion.application.inventory import InventoryService
from asterion.application.item_discard import DiscardService
from asterion.application.legacy import (
    LegacyActionRejected,
    LegacyService,
)
from asterion.application.nareth_missions import (
    S13_ID,
    NarethMissionService,
)
from asterion.application.p1 import P1Service
from asterion.application.p2 import CHARNECA, P2Service
from asterion.application.p3 import P3Service
from asterion.application.p4 import P4Service
from asterion.application.p5 import P5Service
from asterion.application.p6 import P6Service
from asterion.application.prologue import PrologueService
from asterion.application.road import (
    ALTOS_ABRIGO_LABEL,
    ALTOS_BASTILHA_LABEL,
    ALTOS_CORACAO_LABEL,
    ALTOS_ESCARPA_LABEL,
    ALTOS_PEDREIRAS_LABEL,
    ALTOS_PONTES_LABEL,
    ALTOS_REGION_LABEL,
    BOSQUE,
    CAMARA,
    CONFINS_CAMARA_REGENCIA_LABEL,
    CONFINS_ESTRADAS_AUSENTES_LABEL,
    CONFINS_FRATURAS_LIMIAR_LABEL,
    CONFINS_LOCATION_CATALOG,
    CONFINS_MARCHA_LABEL,
    CONFINS_NO_CENTRAL_LABEL,
    CONFINS_REGION_LABEL,
    CONFINS_ULTIMO_REFUGIO_LABEL,
    HUB_DESTINATION_LABELS,
    NARETH_CAMARA,
    NARETH_CAMPINAS,
    NARETH_CAMPOS,
    NARETH_CANAIS,
    NARETH_OBSERVATORIO,
    NARETH_POSTO,
    NARETH_REGION,
    REFUGE,
    ROAD,
    RUINS,
    VARZEAS_BREJOS,
    VARZEAS_CAMARA,
    VARZEAS_DIQUES,
    VARZEAS_GALERIAS,
    VARZEAS_HORTOS,
    VARZEAS_PORTO,
    VARZEAS_REGION,
    VDE_BAIXIOS,
    VDE_BERCO,
    VDE_CLAUSTRO,
    VDE_GARGANTA,
    VDE_MATA,
    VDE_VIGILIA,
    RoadService,
    region_key_of,
)
from asterion.application.round import HEAL_CONSUMABLE, PURIFY_CONSUMABLE
from asterion.application.s1 import S1Service
from asterion.application.s2 import S2Service
from asterion.application.s3 import S3Service
from asterion.application.s4 import S4Service
from asterion.application.s5 import S5Service
from asterion.application.s6 import S6Service
from asterion.application.s25 import S25Service
from asterion.application.s26 import S26Service
from asterion.application.s27 import S27Service
from asterion.application.s28 import S28Service
from asterion.application.s29 import S29Service
from asterion.application.s30 import S30Service
from asterion.application.s31 import S31Service
from asterion.application.s32 import S32Service
from asterion.application.s33 import S33Service
from asterion.application.s34 import S34Service
from asterion.application.s35 import S35Service
from asterion.application.s36 import S36Service
from asterion.application.tdo_explore import TdoExploreService
from asterion.application.varzeas_missions import (
    S19_ID,
    S20_ID,
    S22_ID,
    S23_ID,
    S24_ID,
    VarzeasMissionService,
)
from asterion.application.vde_missions import (
    P8_ID,
    P9_ID,
    P10_ID,
    P11_ID,
    P12_ID,
    S7_ID,
    S10_ID,
    S11_ID,
    S12_ID,
    VDEMissionService,
)
from asterion.application.warehouse import WarehouseRejected, WarehouseService
from asterion.application.world import WorldService
from asterion.bot.altos_missions_ui import render_altos_mission
from asterion.bot.asset_catalog import location_key
from asterion.bot.benefits_ui import community_invite_text, community_keyboard
from asterion.bot.class_trial_ui import render_class_trial_view
from asterion.bot.combat_ui import render_combat
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.flavor_ui import with_region_flavor
from asterion.bot.inventory_ui import (
    material_source,
    render_discard_confirm,
    render_inventory,
    render_material_detail,
    render_rune_detail,
)
from asterion.bot.map_ui import MAP_GO_PREFIX
from asterion.bot.map_ui import TDO_LOCAL_BY_KEY as TDO_MAP_LOCALS
from asterion.bot.map_ui import render_map as render_map_screen
from asterion.bot.map_ui import render_tdo_local as render_tdo_map_local
from asterion.bot.map_ui import render_tdo_region as render_tdo_map_region
from asterion.bot.missions_ui import MAIN as MISSIONS_MAIN
from asterion.bot.missions_ui import SECTIONS as MISSION_SECTIONS
from asterion.bot.missions_ui import SIDE as MISSIONS_SIDE
from asterion.bot.missions_ui import has_missions, split_board
from asterion.bot.missions_ui import render_entry as render_missions_entry
from asterion.bot.missions_ui import render_main as render_missions_main
from asterion.bot.missions_ui import render_side as render_missions_side
from asterion.bot.nareth_missions_ui import render_nareth_mission
from asterion.bot.p1_ui import render_p1
from asterion.bot.p2_ui import render_p2, render_p2_mission_detail
from asterion.bot.p3_ui import render_p3, render_p3_detail
from asterion.bot.p4_ui import render_p4, render_p4_detail
from asterion.bot.p5_ui import render_p5, render_p5_detail
from asterion.bot.p6_ui import render_p6
from asterion.bot.refuge_hud import RefugeHudLoader
from asterion.bot.refuge_ui import (
    REFUGE_BRAZIER_ID,
    render_alda,
    render_corvin,
    render_darian,
    render_oren,
    render_refuge_brazier,
    render_refuge_local,
    render_sila,
    render_torren,
    render_vael,
)
from asterion.bot.road_ui import (
    render_current_local,
    render_hunt_entry,
    render_invalid_location_menu,
    render_road,
    render_round_selection,
)
from asterion.bot.s2_ui import render_s2
from asterion.bot.s3_ui import render_s3
from asterion.bot.s4_ui import render_s4
from asterion.bot.s5_ui import render_s5
from asterion.bot.s6_ui import render_s6
from asterion.bot.s26_ui import render_s26
from asterion.bot.s28_ui import render_s28
from asterion.bot.s29_ui import render_s29
from asterion.bot.s30_ui import render_s30
from asterion.bot.s31_ui import render_s31
from asterion.bot.s32_ui import render_s32
from asterion.bot.s33_ui import render_s33
from asterion.bot.s34_ui import render_s34
from asterion.bot.s35_ui import render_s35
from asterion.bot.s36_ui import render_s36
from asterion.bot.tdo_hub_ui import render_explore_result
from asterion.bot.varzeas_missions_ui import render_varzeas_mission
from asterion.bot.vde_missions_ui import render_vde_mission
from asterion.bot.world_ui import (
    CLASS_EMOJI,
    DESBRAVAR_LOCAL_BY_KEY,
    DESBRAVAR_LOCAL_PREFIX,
    render_adventure,
    render_campaign,
    render_desbravar,
    render_legacy,
    render_refuge_dashboard,
    render_world,
)
from asterion.domain.tdo_hub import HUB_LOCATION_LABELS, HUNT_LABELS
from asterion.domain.weapon_proficiency import ProficiencyFamily, learnable_families

# Sorteio uniforme do Local das Caçadas (decisão do autor, 2026-11-24).
HUNT_RANDOM = random.SystemRandom()


def _discard_error(code: str) -> str:
    if code == "EQUIPPED":
        return "Desequipe o equipamento antes de descartá-lo."
    if code == "STALE_PREVIEW":
        return "A quantidade mudou. Abra o item novamente."
    return _warehouse_error(code)


def _warehouse_error(code: str) -> str:
    return {
        "SAFE_LOCATION_REQUIRED": "O Armazém exige um Braseiro permanente descoberto.",
        "FOREGROUND_LOCKED": "Encerre a atividade atual antes de transferir itens.",
        "WAREHOUSE_FULL": "O Armazém está cheio.",
        "INVENTORY_FULL": "Libere espaço no Inventário primeiro.",
        "STACK_FULL": "A pilha do Inventário não comporta essa quantidade. Escolha menos.",
        "INVALID_QUANTITY": "Quantidade indisponível. Escolha novamente.",
        "STACK_CONFLICT": "Já existe no Inventário uma pilha incompatível com esta.",
        "EQUIPPED": "Desequipe o equipamento antes de guardá-lo.",
        "ITEM_UNAVAILABLE": "O item não está mais disponível nessa origem.",
        "PENDING_UNAVAILABLE": "A Entrega Pendente não está mais disponível.",
        "UNSUPPORTED_PENDING_KIND": "Esta entrega exige o fluxo de origem correspondente.",
        "INVALID_KIND": "Categoria de transferência inválida.",
        "INVALID_OPERATION": "Transferência inválida.",
        "OPERATION_UNAVAILABLE": "A prévia não existe ou pertence a outra sessão.",
        "CHARACTER_UNAVAILABLE": "Personagem indisponível.",
    }.get(code, "A transferência não pôde ser concluída.")


def _callback_page(data: str | None) -> int:
    token = (data or "").rsplit(":", 1)[-1]
    return int(token) if token.isdecimal() else 0


def world_router(
    service: WorldService,
    images: dict[str, str],
    p1: P1Service | None = None,
    road: RoadService | None = None,
    inventory: InventoryService | None = None,
    s1: S1Service | None = None,
    consumables: ConsumableService | None = None,
    prologue: PrologueService | None = None,
    p2: P2Service | None = None,
    s2: S2Service | None = None,
    p3: P3Service | None = None,
    s3: S3Service | None = None,
    p4: P4Service | None = None,
    p5: P5Service | None = None,
    class_trials: ClassTrialService | None = None,
    s4: S4Service | None = None,
    s5: S5Service | None = None,
    s6: S6Service | None = None,
    p6: P6Service | None = None,
    dungeons: DungeonService | None = None,
    vde_missions: VDEMissionService | None = None,
    nareth_missions: NarethMissionService | None = None,
    varzeas_missions: VarzeasMissionService | None = None,
    altos_missions: AltosMissionService | None = None,
    s25: S25Service | None = None,
    s26: S26Service | None = None,
    s27: S27Service | None = None,
    s28: S28Service | None = None,
    s29: S29Service | None = None,
    s30: S30Service | None = None,
    s31: S31Service | None = None,
    s32: S32Service | None = None,
    s33: S33Service | None = None,
    s34: S34Service | None = None,
    s35: S35Service | None = None,
    s36: S36Service | None = None,
    legacy: LegacyService | None = None,
    warehouse: WarehouseService | None = None,
    discard: DiscardService | None = None,
    community_url: str | None = None,
    chronicle_activities: ChronicleActivityService | None = None,
    chronicle_encounters: ChronicleEncounterService | None = None,
    tdo_explore: TdoExploreService | None = None,
    refuge_hud: RefugeHudLoader | None = None,
    guilds: GuildService | None = None,
) -> Router:
    router = Router(name="world")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")

    async def refuge_home(actor: int, view=None, *, navigation_only: bool = False) -> Screen | None:
        view = view or await service.resume(actor)
        if view is None or view.region != "Terras do Ocaso":
            return None
        # navigation_only: mostra a tela do Refúgio sem exigir nem alterar o Local.
        if view.location != REFUGE and not navigation_only:
            return None
        road_view = await road.resume(actor) if road is not None else None
        routes = road_view.route_destinations if road_view is not None else ()
        p1_view = await p1.resume(actor) if p1 is not None else None
        if p1_view is not None and p1_view.status == "active" and p1_view.step == 1:
            routes = (ROAD,)
        remaining = await tdo_explore.remaining(actor) if tdo_explore is not None else None
        dungeon_view = await dungeons.known(actor) if dungeons is not None else None
        return render_refuge_dashboard(
            view,
            route_destinations=routes,
            explore_remaining=len(remaining) if remaining is not None else None,
            can_hunt=bool(routes) and not (p1_view is not None and p1_view.status == "active"),
            known_dungeons=bool(dungeon_view and dungeon_view.known_dungeons),
            hud=await refuge_hud(actor) if refuge_hud is not None else None,
        )

    async def open_region_home(query: CallbackQuery) -> bool:
        if not isinstance(query.message, Message):
            return False
        actor = query.from_user.id
        view = await service.resume(actor)
        if view is None or view.region != "Terras do Ocaso":
            return False
        # Voltar ao Refúgio é só navegação de UI: não move o personagem nem altera
        # Local, exploração ou progresso (docs/SOURCE_AUTHORITY.md, 2026-11-19, item 3).
        # Fora do Refúgio, com atividade em primeiro plano, a atividade responde.
        if view.location != REFUGE and await has_foreground_for_actor(
            service.sessions, actor, service.server_id
        ):
            return False
        screen = await refuge_home(actor, view, navigation_only=True)
        if screen is None:
            return False
        await query.answer()
        await present(query.message, screen, images, edit=True)
        return True

    async def region_return_button(actor: int, legacy_label: str) -> InlineKeyboardButton:
        view = await service.resume(actor)
        if view is not None and view.region == "Terras do Ocaso":
            return InlineKeyboardButton(text="Voltar ao Refúgio", callback_data="menu:back")
        return InlineKeyboardButton(text=legacy_label, callback_data="world:adventure")

    async def region_main_screen(actor: int, view) -> Screen:
        # Visual/UI v1.6.2, seção 66.1 item 1: em Terras do Ocaso, o Refúgio substitui o
        # Menu Principal. É só navegação (navigation_only): não move o personagem. Com atividade
        # em primeiro plano fora do Refúgio, mantém a regra existente (como em menu:back).
        if view.location != REFUGE and await has_foreground_for_actor(
            service.sessions, actor, service.server_id
        ):
            return render_world(view)
        return await refuge_home(actor, view, navigation_only=True) or render_world(view)

    async def resume_world_or_prologue(actor: int) -> Screen | None:
        view = await service.resume(actor)
        if view is not None:
            return await region_main_screen(actor, view)
        if prologue is None:
            return None
        combat_view = await prologue.resume(actor)
        view = await service.resume(actor)
        if view is not None:
            return await region_main_screen(actor, view)
        return render_combat(combat_view) if combat_view is not None else None

    async def resume_altos(message: Message, actor: int, *, edit: bool = False) -> bool:
        if s36 is not None:
            secondary = await s36.resume_active(actor)
            if secondary is not None:
                screen = (
                    render_altos_mission(secondary)
                    if isinstance(secondary, AltosMissionView)
                    else render_s36(secondary)
                )
                await present(message, screen, images, edit=edit)
                return True
        if s35 is not None:
            secondary = await s35.resume_active(actor)
            if secondary is not None:
                screen = (
                    render_altos_mission(secondary)
                    if isinstance(secondary, AltosMissionView)
                    else render_s35(secondary)
                )
                await present(message, screen, images, edit=edit)
                return True
        if s34 is not None:
            secondary = await s34.resume_active(actor)
            if secondary is not None:
                screen = (
                    render_altos_mission(secondary)
                    if isinstance(secondary, AltosMissionView)
                    else render_s34(secondary)
                )
                await present(message, screen, images, edit=edit)
                return True
        if s33 is not None:
            secondary = await s33.resume_active(actor)
            if secondary is not None:
                await present(message, render_s33(secondary), images, edit=edit)
                return True
        if s32 is not None:
            secondary = await s32.resume_active(actor)
            if secondary is not None:
                screen = (
                    render_altos_mission(secondary)
                    if hasattr(secondary, "quest_id")
                    else render_s32(secondary)
                )
                await present(message, screen, images, edit=edit)
                return True
        if s31 is not None:
            secondary = await s31.resume_active(actor)
            if secondary is not None:
                screen = (
                    render_altos_mission(secondary)
                    if hasattr(secondary, "quest_id")
                    else render_s31(secondary)
                )
                await present(message, screen, images, edit=edit)
                return True
        if altos_missions is not None:
            view = await altos_missions.resume_active(actor)
            if view is not None and view.status == "active":
                await present(message, render_altos_mission(view), images, edit=edit)
                return True
        if s26 is not None:
            secondary = await s26.resume_active(actor)
            if secondary is not None and secondary.status == "active":
                screen = (
                    render_altos_mission(secondary)
                    if hasattr(secondary, "quest_id")
                    else render_s26(secondary)
                )
                await present(message, screen, images, edit=edit)
                return True
        if s28 is not None:
            secondary = await s28.resume_active(actor)
            if secondary is not None:
                await present(message, render_s28(secondary), images, edit=edit)
                return True
        if s29 is not None:
            secondary = await s29.resume_active(actor)
            if secondary is not None:
                await present(message, render_s29(secondary), images, edit=edit)
                return True
        if s30 is not None:
            secondary = await s30.resume_active(actor)
            if secondary is not None:
                screen = (
                    render_altos_mission(secondary)
                    if hasattr(secondary, "quest_id")
                    else render_s30(secondary)
                )
                await present(message, screen, images, edit=edit)
                return True
        return False

    async def show(message: Message):
        dungeon_view = await dungeons.resume(message.from_user.id) if dungeons and message.from_user else None
        if dungeon_view is not None:
            await present(message, render_dungeons(dungeon_view), images)
            return
        p2_view = await p2.resume(message.from_user.id) if p2 and message.from_user else None
        if (
            p2_view is not None
            and p2_view.status == "active"
            and p2_view.kind == "combat"
        ):
            await present(message, render_p2(p2_view), images)
            return
        trial_view = (
            await class_trials.resume(message.from_user.id)
            if class_trials and message.from_user
            else None
        )
        if trial_view is not None and trial_view.kind == "active":
            await present(
                message,
                await render_class_trial_view(class_trials, message.from_user.id, trial_view),
                images,
            )
            return
        p6_view = await p6.resume(message.from_user.id) if p6 and message.from_user else None
        if p6_view is not None and p6_view.status == "active" and p6_view.kind == "combat":
            await present(message, render_p6(p6_view), images)
            return
        s6_view = await s6.resume(message.from_user.id) if s6 and message.from_user else None
        if s6_view is not None and s6_view.status == "active" and s6_view.kind == "combat":
            await present(message, render_s6(s6_view), images)
            return
        p4_view = await p4.resume(message.from_user.id) if p4 and message.from_user else None
        if p4_view is not None and p4_view.status == "active" and p4_view.kind == "combat":
            await present(message, render_p4(p4_view), images)
            return
        p5_view = await p5.resume(message.from_user.id) if p5 and message.from_user else None
        if p5_view is not None and p5_view.status == "active" and p5_view.kind == "combat":
            await present(message, render_p5(p5_view), images)
            return
        s4_view = await s4.resume(message.from_user.id) if s4 and message.from_user else None
        if s4_view is not None and s4_view.status == "active" and s4_view.kind == "combat":
            await present(message, render_s4(s4_view), images)
            return
        s5_view = await s5.resume(message.from_user.id) if s5 and message.from_user else None
        if s5_view is not None and s5_view.status == "active" and s5_view.kind == "combat":
            await present(message, render_s5(s5_view), images)
            return
        s3_view = await s3.resume(message.from_user.id) if s3 and message.from_user else None
        if s3_view is not None and s3_view.status == "active" and s3_view.kind == "combat":
            await present(message, render_s3(s3_view), images)
            return
        s2_view = await s2.resume(message.from_user.id) if s2 and message.from_user else None
        if s2_view is not None and s2_view.status == "active" and s2_view.kind == "combat":
            await present(message, render_s2(s2_view), images)
            return
        p3_view = await p3.resume(message.from_user.id) if p3 and message.from_user else None
        if p3_view is not None and p3_view.status == "active" and p3_view.kind == "combat":
            await present(message, render_p3(p3_view), images)
            return
        if message.from_user and await resume_altos(message, message.from_user.id):
            return
        road_view = await road.resume(message.from_user.id) if road and message.from_user else None
        if p6_view is not None and p6_view.status == "active" and p6_view.location == "Câmara do Poente":
            await present(message, render_p6(p6_view), images)
            return
        if road_view is not None:
            refuge_screen = await refuge_home(message.from_user.id)
            if refuge_screen is not None:
                await present(message, refuge_screen, images)
                return
            local_screen = await current_local_screen(message.from_user.id, road_view)
            await present(message, local_screen or render_road(road_view), images)
            return
        p1_view = await p1.resume(message.from_user.id) if p1 and message.from_user else None
        if p1_view is not None and p1_view.combat is not None:
            await present(message, render_p1(p1_view), images)
            return
        if (
            p2_view is not None
            and p2_view.status == "active"
            and p2_view.location == CHARNECA
        ):
            await present(message, render_p2(p2_view), images)
            return
        screen = (
            await resume_world_or_prologue(message.from_user.id)
            if message.from_user
            else None
        )
        if screen:
            await present(message, screen, images)

    async def show_menu(query: CallbackQuery):
        dungeon_view = await dungeons.resume(query.from_user.id) if dungeons else None
        if dungeon_view is not None and isinstance(query.message, Message):
            await present(query.message, render_dungeons(dungeon_view), images, edit=True)
            return
        p2_view = await p2.resume(query.from_user.id) if p2 else None
        if (
            p2_view is not None
            and p2_view.status == "active"
            and p2_view.kind == "combat"
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_p2(p2_view), images, edit=True)
            return
        trial_view = await class_trials.resume(query.from_user.id) if class_trials else None
        if (
            trial_view is not None
            and trial_view.kind == "active"
            and isinstance(query.message, Message)
        ):
            await present(
                query.message,
                await render_class_trial_view(class_trials, query.from_user.id, trial_view),
                images,
                edit=True,
            )
            return
        p6_view = await p6.resume(query.from_user.id) if p6 else None
        if (p6_view is not None and p6_view.status == "active" and p6_view.kind == "combat"
                and isinstance(query.message, Message)):
            await present(query.message, render_p6(p6_view), images, edit=True)
            return
        s6_view = await s6.resume(query.from_user.id) if s6 else None
        if (s6_view is not None and s6_view.status == "active" and s6_view.kind == "combat"
                and isinstance(query.message, Message)):
            await present(query.message, render_s6(s6_view), images, edit=True)
            return
        p4_view = await p4.resume(query.from_user.id) if p4 else None
        if (
            p4_view is not None and p4_view.status == "active"
            and p4_view.kind == "combat" and isinstance(query.message, Message)
        ):
            await present(query.message, render_p4(p4_view), images, edit=True)
            return
        p5_view = await p5.resume(query.from_user.id) if p5 else None
        if (
            p5_view is not None and p5_view.status == "active"
            and p5_view.kind == "combat" and isinstance(query.message, Message)
        ):
            await present(query.message, render_p5(p5_view), images, edit=True)
            return
        s4_view = await s4.resume(query.from_user.id) if s4 else None
        if (
            s4_view is not None and s4_view.status == "active"
            and s4_view.kind == "combat" and isinstance(query.message, Message)
        ):
            await present(query.message, render_s4(s4_view), images, edit=True)
            return
        s5_view = await s5.resume(query.from_user.id) if s5 else None
        if (
            s5_view is not None and s5_view.status == "active"
            and s5_view.kind == "combat" and isinstance(query.message, Message)
        ):
            await present(query.message, render_s5(s5_view), images, edit=True)
            return
        s3_view = await s3.resume(query.from_user.id) if s3 else None
        if (
            s3_view is not None and s3_view.status == "active"
            and s3_view.kind == "combat" and isinstance(query.message, Message)
        ):
            await present(query.message, render_s3(s3_view), images, edit=True)
            return
        s2_view = await s2.resume(query.from_user.id) if s2 else None
        if (
            s2_view is not None
            and s2_view.status == "active"
            and s2_view.kind == "combat"
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_s2(s2_view), images, edit=True)
            return
        p3_view = await p3.resume(query.from_user.id) if p3 else None
        if (
            p3_view is not None
            and p3_view.status == "active"
            and p3_view.kind == "combat"
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_p3(p3_view), images, edit=True)
            return
        road_view = await road.resume(query.from_user.id) if road else None
        if (
            road_view is not None
            and isinstance(query.message, Message)
            and (
                road_view.kind
                in {"combat", "exploration", "hunt_queue", "hunt_defeat", "hunt_victory"}
                or road_view.kind.startswith("round_")
            )
        ):
            await present(query.message, render_road(road_view), images, edit=True)
            return
        if (p6_view is not None and p6_view.status == "active"
                and p6_view.location == "Câmara do Poente"
                and isinstance(query.message, Message)):
            await present(query.message, render_p6(p6_view), images, edit=True)
            return
        p1_view = await p1.resume(query.from_user.id) if p1 else None
        if (
            p1_view is not None
            and p1_view.combat is not None
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_p1(p1_view), images, edit=True)
            return
        if (
            p2_view is not None
            and p2_view.status == "active"
            and p2_view.location == CHARNECA
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_p2(p2_view), images, edit=True)
            return
        screen = await resume_world_or_prologue(query.from_user.id)
        if screen is not None and isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def s2_combat_foreground(query: CallbackQuery) -> bool:
        p2_view = await p2.resume(query.from_user.id) if p2 is not None else None
        if (
            p2_view is not None
            and p2_view.status == "active"
            and p2_view.kind == "combat"
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_p2(p2_view), images, edit=True)
            return True
        p6_view = await p6.resume(query.from_user.id) if p6 else None
        if p6_view is not None and p6_view.status == "active" and p6_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_p6(p6_view), images, edit=True)
            return True
        s6_view = await s6.resume(query.from_user.id) if s6 else None
        if s6_view is not None and s6_view.status == "active" and s6_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_s6(s6_view), images, edit=True)
            return True
        view = await s2.resume(query.from_user.id) if s2 is not None else None
        if (
            view is not None
            and view.status == "active"
            and view.kind == "combat"
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_s2(view), images, edit=True)
            return True
        p3_view = await p3.resume(query.from_user.id) if p3 is not None else None
        if (
            p3_view is not None
            and p3_view.status == "active"
            and p3_view.kind == "combat"
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_p3(p3_view), images, edit=True)
            return True
        p4_view = await p4.resume(query.from_user.id) if p4 is not None else None
        if p4_view is not None and p4_view.status == "active" and p4_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_p4(p4_view), images, edit=True)
            return True
        p5_view = await p5.resume(query.from_user.id) if p5 is not None else None
        if p5_view is not None and p5_view.status == "active" and p5_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_p5(p5_view), images, edit=True)
            return True
        s4_view = await s4.resume(query.from_user.id) if s4 is not None else None
        if s4_view is not None and s4_view.status == "active" and s4_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_s4(s4_view), images, edit=True)
            return True
        s5_view = await s5.resume(query.from_user.id) if s5 is not None else None
        if s5_view is not None and s5_view.status == "active" and s5_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_s5(s5_view), images, edit=True)
            return True
        s3_view = await s3.resume(query.from_user.id) if s3 is not None else None
        if s3_view is not None and s3_view.status == "active" and s3_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_s3(s3_view), images, edit=True)
            return True
        return False

    def exploration_callback_attempt_id(query: CallbackQuery) -> UUID | None:
        data = query.data or ""
        parts = data.split(":")
        if len(parts) == 3 and tuple(parts[:2]) in {
            ("road", "local"),
            ("road", "explore"),
        }:
            raw_id = parts[2]
        elif len(parts) == 4 and parts[:2] == ["road", "route"]:
            raw_id = parts[3]
        else:
            return None
        try:
            return UUID(raw_id)
        except (TypeError, ValueError):
            return None

    def exploration_route_matches(view, query: CallbackQuery) -> bool:
        data = query.data or ""
        if data.startswith("road:local:") or data.startswith("road:explore:"):
            return True
        destination = data.rsplit(":", 2)[1] if data.count(":") == 3 else ""
        return bool(
            view.route_available
            and view.location in {CHARNECA, BOSQUE, RUINS}
            and view.recovery_location == REFUGE
            and destination == {CHARNECA: "charneca", BOSQUE: "bosque", RUINS: "ruinas"}[
                view.location
            ]
        )

    async def foreground(query: CallbackQuery) -> bool:
        # Most world actions have no foreground activity. Avoid probing every
        # campaign/combat service in that common case; the action itself still
        # performs its authoritative transactional validation.
        if not await has_foreground_for_actor(
            service.sessions, query.from_user.id, service.server_id
        ):
            return False
        dungeon_view = await dungeons.resume(query.from_user.id) if dungeons else None
        if dungeon_view is not None and isinstance(query.message, Message):
            await present(query.message, render_dungeons(dungeon_view), images, edit=True)
            return True
        p2_view = await p2.resume(query.from_user.id) if p2 else None
        if (
            p2_view is not None
            and p2_view.status == "active"
            and p2_view.kind == "combat"
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_p2(p2_view), images, edit=True)
            return True
        trial_view = await class_trials.resume(query.from_user.id) if class_trials else None
        if (
            trial_view is not None
            and trial_view.kind == "active"
            and isinstance(query.message, Message)
        ):
            await present(
                query.message,
                await render_class_trial_view(class_trials, query.from_user.id, trial_view),
                images,
                edit=True,
            )
            return True
        p6_view = await p6.resume(query.from_user.id) if p6 else None
        if p6_view is not None and p6_view.status == "active" and p6_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_p6(p6_view), images, edit=True)
            return True
        s6_view = await s6.resume(query.from_user.id) if s6 else None
        if s6_view is not None and s6_view.status == "active" and s6_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_s6(s6_view), images, edit=True)
            return True
        s2_view = await s2.resume(query.from_user.id) if s2 else None
        if (
            s2_view is not None
            and s2_view.status == "active"
            and s2_view.kind == "combat"
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_s2(s2_view), images, edit=True)
            return True
        p3_view = await p3.resume(query.from_user.id) if p3 else None
        if (
            p3_view is not None
            and p3_view.status == "active"
            and p3_view.kind == "combat"
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_p3(p3_view), images, edit=True)
            return True
        p4_view = await p4.resume(query.from_user.id) if p4 else None
        if p4_view is not None and p4_view.status == "active" and p4_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_p4(p4_view), images, edit=True)
            return True
        p5_view = await p5.resume(query.from_user.id) if p5 else None
        if p5_view is not None and p5_view.status == "active" and p5_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_p5(p5_view), images, edit=True)
            return True
        s3_view = await s3.resume(query.from_user.id) if s3 else None
        if s3_view is not None and s3_view.status == "active" and s3_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_s3(s3_view), images, edit=True)
            return True
        s4_view = await s4.resume(query.from_user.id) if s4 else None
        if s4_view is not None and s4_view.status == "active" and s4_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_s4(s4_view), images, edit=True)
            return True
        s5_view = await s5.resume(query.from_user.id) if s5 else None
        if s5_view is not None and s5_view.status == "active" and s5_view.kind == "combat" and isinstance(query.message, Message):
            await present(query.message, render_s5(s5_view), images, edit=True)
            return True
        road_view = await road.resume(query.from_user.id) if road else None
        if road_view is not None and road_view.kind == "invalid_location":
            if isinstance(query.message, Message):
                await present(query.message, render_road(road_view), images, edit=True)
            return True
        if road_view is not None and road_view.kind == "hunt_queue":
            if isinstance(query.message, Message):
                await present(query.message, render_road(road_view), images, edit=True)
            return True
        if road_view is not None and road_view.kind == "exploration":
            callback_attempt_id = exploration_callback_attempt_id(query)
            if (
                callback_attempt_id == road_view.attempt_id
                and exploration_route_matches(road_view, query)
                and isinstance(query.message, Message)
            ):
                return False
            if isinstance(query.message, Message):
                await present(query.message, render_road(road_view), images, edit=True)
                return True
        if (
            road_view is not None
            and (road_view.kind == "combat" or road_view.kind.startswith("round_"))
            and isinstance(query.message, Message)
        ):
            await present(query.message, render_road(road_view), images, edit=True)
            return True
        view = await p1.resume(query.from_user.id) if p1 else None
        if view is not None and view.combat is not None and isinstance(query.message, Message):
            await present(query.message, render_p1(view), images, edit=True)
            return True
        return False

    async def restore_context(query: CallbackQuery):
        if not isinstance(query.message, Message):
            return
        p2_view = await p2.resume(query.from_user.id) if p2 is not None else None
        if p2_view is not None and p2_view.status == "active":
            await present(query.message, render_p2(p2_view), images, edit=True)
            return
        s2_view = await s2.resume(query.from_user.id) if s2 is not None else None
        if s2_view is not None and s2_view.status == "active":
            await present(query.message, render_s2(s2_view), images, edit=True)
            return
        p6_view = await p6.resume(query.from_user.id) if p6 else None
        if p6_view is not None and p6_view.status == "active" and p6_view.kind == "combat":
            await present(query.message, render_p6(p6_view), images, edit=True)
            return
        s6_view = await s6.resume(query.from_user.id) if s6 else None
        if s6_view is not None and s6_view.status == "active" and s6_view.kind == "combat":
            await present(query.message, render_s6(s6_view), images, edit=True)
            return
        p3_view = await p3.resume(query.from_user.id) if p3 is not None else None
        if p3_view is not None and p3_view.status == "active" and p3_view.kind == "combat":
            await present(query.message, render_p3(p3_view), images, edit=True)
            return
        p4_view = await p4.resume(query.from_user.id) if p4 is not None else None
        if p4_view is not None and p4_view.status == "active" and p4_view.kind == "combat":
            await present(query.message, render_p4(p4_view), images, edit=True)
            return
        p5_view = await p5.resume(query.from_user.id) if p5 is not None else None
        if p5_view is not None and p5_view.status == "active" and p5_view.kind == "combat":
            await present(query.message, render_p5(p5_view), images, edit=True)
            return
        s4_view = await s4.resume(query.from_user.id) if s4 is not None else None
        if s4_view is not None and s4_view.status == "active" and s4_view.kind == "combat":
            await present(query.message, render_s4(s4_view), images, edit=True)
            return
        s5_view = await s5.resume(query.from_user.id) if s5 is not None else None
        if s5_view is not None and s5_view.status == "active" and s5_view.kind == "combat":
            await present(query.message, render_s5(s5_view), images, edit=True)
            return
        s3_view = await s3.resume(query.from_user.id) if s3 is not None else None
        if s3_view is not None and s3_view.status == "active" and s3_view.kind == "combat":
            await present(query.message, render_s3(s3_view), images, edit=True)
            return
        road_view = await road.resume(query.from_user.id) if road is not None else None
        if road_view is not None and (
            road_view.kind == "invalid_location"
            or road_view.kind in {"combat", "exploration", "hunt_victory", "hunt_defeat"}
            or road_view.kind.startswith("round_")
        ):
            await present(query.message, render_road(road_view), images, edit=True)
            return
        if p4 is not None:
            p4_view = await p4.resume(query.from_user.id)
            if p4_view is not None and p4_view.status == "active":
                await present(query.message, render_p4(p4_view), images, edit=True)
                return
        if s3 is not None:
            s3_view = await s3.resume(query.from_user.id)
            if s3_view is not None and s3_view.status == "active":
                await present(query.message, render_s3(s3_view), images, edit=True)
                return
        if p3_view is not None and p3_view.status == "active":
            await present(query.message, render_p3(p3_view), images, edit=True)
            return
        if road_view is not None:
            refuge_screen = await refuge_home(query.from_user.id)
            if refuge_screen is not None:
                await present(query.message, refuge_screen, images, edit=True)
                return
            local_screen = await current_local_screen(query.from_user.id, road_view)
            await present(query.message, local_screen or render_road(road_view), images, edit=True)
            return
        screen = await resume_world_or_prologue(query.from_user.id)
        if screen is not None:
            await present(query.message, screen, images, edit=True)

    @router.message(Command("menu"))
    async def menu(message: Message):
        await show(message)

    @router.callback_query(F.data == "world:rest")
    async def rest(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        current = await service.resume(query.from_user.id)
        if current is None or current.kind != "brazier":
            await query.answer(
                "Este botão de descanso não corresponde mais ao estado atual.",
                show_alert=True,
            )
            await restore_context(query)
            return
        view = await service.rest(query.from_user.id)
        if view and isinstance(query.message, Message):
            await query.answer()
            if view.first_menu:
                from asterion.bot.prologue_ui import render_prologue_ending

                screen = render_prologue_ending()
            else:
                screen = await region_main_screen(query.from_user.id, view)
            await present(query.message, screen, images, edit=True)
            if view.first_menu and community_url:
                await query.message.answer(
                    community_invite_text(),
                    reply_markup=community_keyboard(community_url, with_menu=False),
                )
            return
        await query.answer(
            "Este botão de descanso não corresponde mais ao estado atual.",
            show_alert=True,
        )
        await restore_context(query)

    @router.callback_query(F.data.regexp(r"^world:rest:[a-zA-Z0-9_.-]{1,64}$"))
    async def rest_at_permanent_brazier(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        brazier_id = (query.data or "").removeprefix("world:rest:")
        view = (
            await road.rest(query.from_user.id, expected_brazier_id=brazier_id)
            if road is not None
            else None
        )
        if view is not None and isinstance(query.message, Message):
            await query.answer()
            local_screen = await current_local_screen(query.from_user.id, view)
            await present(
                query.message,
                local_screen or render_road(view),
                images,
                edit=True,
            )
            return
        await query.answer(
            "O descanso não está disponível neste Braseiro neste momento.",
            show_alert=True,
        )
        await restore_context(query)

    # ---- Refúgio do Ocaso local (Bloco UI 1 §2) ---------------------------------

    async def refuge_world_view(query: CallbackQuery):
        view = await service.resume(query.from_user.id)
        if view is None or view.location != REFUGE or not isinstance(query.message, Message):
            return None
        return view

    async def refuge_brazier_screen(actor: int, view, *, recovered: bool = False):
        tag = await guilds.tag_of(actor) if guilds is not None else None
        return render_refuge_brazier(
            view.name,
            view.hp,
            view.max_hp,
            emoji=CLASS_EMOJI.get(view.character_class, "👤"),
            guild_tag=tag,
            recovered=recovered,
        )

    @router.callback_query(F.data.in_({"refuge:local", "refuge:brazier", "refuge:darian",
                                       "refuge:alda", "refuge:oren", "refuge:torren",
                                       "refuge:sila", "refuge:vael", "refuge:corvin"}))
    async def refuge_local(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        view = await refuge_world_view(query)
        if view is None:
            await restore_context(query)
            return
        data = query.data
        if data == "refuge:brazier":
            screen = await refuge_brazier_screen(query.from_user.id, view)
        elif data == "refuge:darian":
            screen = render_darian(
                shields=ProficiencyFamily.SHIELD in learnable_families(view.character_class)
            )
        elif data == "refuge:alda":
            screen = render_alda()
        elif data == "refuge:oren":
            screen = render_oren()
        elif data == "refuge:torren":
            screen = render_torren()
        elif data == "refuge:sila":
            screen = render_sila()
        elif data == "refuge:vael":
            screen = render_vael()
        elif data == "refuge:corvin":
            screen = render_corvin()
        else:
            screen = render_refuge_local()
        await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data == "refuge:rest")
    async def refuge_rest(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        rested = (
            await road.rest(query.from_user.id, expected_brazier_id=REFUGE_BRAZIER_ID)
            if road is not None
            else None
        )
        if rested is None:
            await query.answer(
                "O descanso não está disponível neste Braseiro neste momento.",
                show_alert=True,
            )
            return
        await query.answer()
        view = await refuge_world_view(query)
        if view is not None:
            screen = await refuge_brazier_screen(query.from_user.id, view, recovered=True)
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data == "tdo:explore")
    async def tdo_explore_entry(query: CallbackQuery):
        """Menu ⛰️ Desbravar (decisão do autor): Masmorras, Refúgio e os Locais.

        É navegação de interface: abrir o menu não move o personagem.
        """
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        view = await service.resume(query.from_user.id)
        if view is None or view.location not in HUB_LOCATION_LABELS:
            await restore_context(query)
            return
        await present(
            query.message,
            render_desbravar(region_key_of(view.location)),
            images,
            edit=True,
        )

    @router.callback_query(F.data.startswith(DESBRAVAR_LOCAL_PREFIX))
    async def tdo_desbravar_local(query: CallbackQuery):
        """Toque num Local do Desbravar: vai ao Local pelo hub e gera um evento dele.

        A ida segue o hub (TDO v1.0.18 §33.1): de outro Local, primeiro o Refúgio; ida e
        volta custam 0. O evento é o Desbravar canônico do Local (combate, missão,
        descoberta ou narrativa). A Câmara do Poente ainda não tem evento: abre a entrada.
        """
        if await foreground(query):
            await query.answer()
            return
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        destination = DESBRAVAR_LOCAL_BY_KEY.get(
            (query.data or "").removeprefix(DESBRAVAR_LOCAL_PREFIX)
        )
        view = await acknowledged_road_view(query.from_user.id)
        if destination is None or view is None or view.location not in HUB_LOCATION_LABELS:
            await query.answer()
            await restore_context(query)
            return
        if view.location != destination and view.location != REFUGE:
            view = await road.travel_route(query.from_user.id, REFUGE)
        if view is not None and view.location != destination:
            view = await road.travel_route(query.from_user.id, destination)
        if view is None or view.location != destination:
            await query.answer("Este Local não está disponível neste momento.", show_alert=True)
            return
        if destination == CAMARA:
            await query.answer()
            await present(query.message, render_current_local(view), images, edit=True)
            return
        event = await road.explore(query.from_user.id)
        if event is not None and event.kind == "explore_throttle":
            # 33.2 item 1 / UI 66.2: anti-spam de 3 s, recusado sem efeito.
            await query.answer("Aguarde um instante.")
            await present(query.message, render_road(view), images, edit=True)
            return
        await query.answer()
        await present(query.message, render_road(event or view), images, edit=True)

    @router.callback_query(F.data == "tdo:explore:go")
    async def tdo_explore_action(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        if tdo_explore is None or not isinstance(query.message, Message):
            await query.answer()
            return
        result = await tdo_explore.explore(query.from_user.id)
        if result.status in {"cooldown", "busy"}:
            # 66.2: clique antes de 3 s é recusado sem efeito, com aviso curto.
            await query.answer("Aguarde um instante.")
            return
        await query.answer()
        await present(query.message, render_explore_result(result), images, edit=True)

    @router.callback_query(F.data == "tdo:hunt")
    async def tdo_hunt_entry(query: CallbackQuery):
        """Entrada de Caçadas (Bloco UI 1 §4)."""
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        view = await acknowledged_road_view(query.from_user.id)
        if view is None or view.location not in HUB_LOCATION_LABELS:
            await restore_context(query)
            return
        await present(query.message, render_hunt_entry(), images, edit=True)

    async def acknowledged_road_view(actor: int):
        """Confirma um resultado de Caçada pendente, como ``road:local`` já faz."""
        view = await road.resume(actor)
        if view is not None and view.kind == "hunt_defeat":
            view = await road.acknowledge_defeat(actor)
        elif view is not None and view.kind == "hunt_victory":
            view = await road.acknowledge_result(actor)
        return view

    async def tdo_hunt_destination(query: CallbackQuery, *, round_only: bool):
        """Sorteia, com peso igual, um Local descoberto com Caçada e viaja até ele.

        Decisão do autor (2026-11-24): Manual e Ronda não escolhem Local; cada início
        sorteia de novo entre os Locais descobertos elegíveis. Ida e volta seguem o hub
        (TDO v1.0.18 §33.1): de outro Local, primeiro o Refúgio.
        """
        view = await acknowledged_road_view(query.from_user.id)
        if view is None or view.location not in HUB_LOCATION_LABELS:
            return None, "unavailable"
        if view.location != REFUGE:
            view = await road.travel_route(query.from_user.id, REFUGE)
            if view is None or view.location != REFUGE:
                return None, "unavailable"
        pool = tuple(label for label in view.route_destinations if label in HUNT_LABELS)
        if round_only:
            pool = await road.round_familiar_locations(query.from_user.id, pool)
        if not pool:
            return None, "empty"
        destination = HUNT_RANDOM.choice(pool)
        arrived = await road.travel_route(query.from_user.id, destination)
        if arrived is None or arrived.location != destination:
            return None, "unavailable"
        return arrived, None

    @router.callback_query(F.data == "tdo:hunt:manual")
    async def tdo_hunt_manual(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        arrived, problem = await tdo_hunt_destination(query, round_only=False)
        if arrived is None:
            await query.answer(
                "Nenhum Local descoberto com Caçada disponível."
                if problem == "empty"
                else "A Caçada não está disponível neste momento.",
                show_alert=True,
            )
            return
        await query.answer()
        view = await road.start_hunt(query.from_user.id)
        await present(query.message, render_road(view or arrived), images, edit=True)

    @router.callback_query(F.data == "tdo:hunt:round")
    async def tdo_hunt_round(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        arrived, problem = await tdo_hunt_destination(query, round_only=True)
        if arrived is None:
            await query.answer(
                "Vença uma Caçada Manual em um Local para liberar a Ronda."
                if problem == "empty"
                else "A Ronda não está disponível neste momento.",
                show_alert=True,
            )
            return
        await query.answer()
        settings = await road.last_round_settings(query.from_user.id)
        if settings is None:
            # Primeira Ronda: a configuração é escolhida uma vez e depois reaproveitada.
            await present(query.message, render_round_selection(arrived), images, edit=True)
            return
        batch_size, heal, purify = settings
        view = await road.prepare_round(query.from_user.id, batch_size)
        if view is None or getattr(view, "kind", None) != "round_prepare":
            await present(query.message, render_road(view or arrived), images, edit=True)
            return
        for wanted, current, item in (
            (heal, view.prepared_heal, HEAL_CONSUMABLE),
            (purify, view.prepared_purify, PURIFY_CONSUMABLE),
        ):
            if wanted != current:
                toggled = await road.toggle_round_consumable(
                    query.from_user.id, view.round_id, view.state_version, item
                )
                if toggled is not None and getattr(toggled, "round_id", None) == view.round_id:
                    view = toggled
        started = await road.start_round(query.from_user.id, view.round_id, view.state_version)
        await present(query.message, render_road(started or view), images, edit=True)

    @router.callback_query(F.data == "road:hunt")
    async def hunt(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is not None and isinstance(query.message, Message):
            view = await road.start_hunt(query.from_user.id)
            if view is not None:
                await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(
        F.data.regexp(r"^road:pvpve:refresh:(?:q:)?[0-9a-fA-F]{32}$")
    )
    async def refresh_pvpve_queue(query: CallbackQuery):
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            parts = (query.data or "").split(":")
            token_id = UUID(hex=parts[-1])
        except (IndexError, TypeError, ValueError):
            await query.answer()
            return
        if len(parts) == 5 and parts[-2] == "q":
            await road.pvpve.refresh_queue(query.from_user.id, queue_id=token_id)
        else:
            await road.pvpve.refresh_queue(query.from_user.id, token_id)
        view = await road.resume(query.from_user.id)
        await query.answer()
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(
        F.data.regexp(r"^road:pvpve:continue:q:[0-9a-fA-F]{32}$")
    )
    async def continue_pvpve_queue(query: CallbackQuery):
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            queue_id = UUID(hex=(query.data or "").rsplit(":", 1)[1])
        except (IndexError, TypeError, ValueError):
            await query.answer()
            return
        view = await road.pvpve.continue_queue(query.from_user.id, queue_id)
        await query.answer()
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(
        F.data.regexp(r"^road:pvpve:cancel:(?:q:)?[0-9a-fA-F]{32}$")
    )
    async def cancel_pvpve_queue(query: CallbackQuery):
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            parts = (query.data or "").split(":")
            token_id = UUID(hex=parts[-1])
        except (IndexError, TypeError, ValueError):
            await query.answer()
            return
        if len(parts) == 5 and parts[-2] == "q":
            view = await road.pvpve.cancel_queue(query.from_user.id, queue_id=token_id)
        else:
            view = await road.pvpve.cancel_queue(query.from_user.id, token_id)
        await query.answer()
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(
        F.data.regexp(r"^road:pvpve:takeover:[0-9a-fA-F]{32}$")
    )
    async def takeover_pvpve_round(query: CallbackQuery):
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            activity_id = UUID(hex=(query.data or "").rsplit(":", 1)[1])
        except (IndexError, TypeError, ValueError):
            await query.answer()
            return
        view = await road.pvpve.assume_round_control(query.from_user.id, activity_id)
        await query.answer("Você assumirá o combate na próxima oportunidade.")
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data == "road:prepare")
    async def hunt_prepare(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is not None and isinstance(query.message, Message):
            view = await road.start_hunt(query.from_user.id)
            if view is not None:
                await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.regexp(r"^road:repeat:[0-9a-fA-F]{32}$"))
    async def repeat_hunt(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            expected_activity = UUID(hex=(query.data or "").rsplit(":", 1)[1])
        except (TypeError, ValueError):
            await restore_context(query)
            return
        current = await road.resume(query.from_user.id)
        if (
            current is None
            or current.kind != "hunt_victory"
            or current.activity_id != expected_activity
        ):
            if current is not None:
                await present(query.message, render_road(current), images, edit=True)
            else:
                await restore_context(query)
            return
        await road.acknowledge_result(query.from_user.id)
        view = await road.start_hunt(query.from_user.id)
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.regexp(r"^road:hunt_screen:[0-9a-fA-F]{32}$"))
    async def hunt_screen_from_victory(query: CallbackQuery):
        """[← Caçada] da tela de Vitória: confirma o resultado e abre a tela de Caçada."""
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            expected_activity = UUID(hex=(query.data or "").rsplit(":", 1)[1])
        except (TypeError, ValueError):
            await restore_context(query)
            return
        current = await road.resume(query.from_user.id)
        if (
            current is None
            or current.kind != "hunt_victory"
            or current.activity_id != expected_activity
        ):
            if current is not None:
                await present(query.message, render_road(current), images, edit=True)
            else:
                await restore_context(query)
            return
        await road.acknowledge_result(query.from_user.id)
        view = await road.prepare_hunt(query.from_user.id)
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)
        else:
            await restore_context(query)

    @router.callback_query(F.data == "road:local")
    async def road_local(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is not None and isinstance(query.message, Message):
            view = await road.resume(query.from_user.id)
            if view is not None and view.kind == "hunt_defeat":
                view = await road.acknowledge_defeat(query.from_user.id)
            elif view is not None and view.kind == "hunt_victory":
                view = await road.acknowledge_result(query.from_user.id)
            if view is not None:
                local_screen = await current_local_screen(query.from_user.id, view)
                await present(query.message, local_screen or render_road(view), images, edit=True)

    @router.callback_query(F.data.regexp(r"^road:local:[0-9a-fA-F]{32}$"))
    async def road_local_after_exploration(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        attempt_id = exploration_callback_attempt_id(query)
        current = await road.resume(query.from_user.id)
        if (
            attempt_id is None
            or current is None
            or current.kind != "exploration"
            or current.attempt_id != attempt_id
        ):
            await restore_context(query)
            return
        view = await road.acknowledge_result(query.from_user.id, attempt_id)
        if view is not None:
            local_screen = await current_local_screen(query.from_user.id, view)
            await present(query.message, local_screen or render_road(view), images, edit=True)

    @router.callback_query(F.data == "road:explore")
    async def explore_prepare(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is not None and isinstance(query.message, Message):
            view = await road.explore(query.from_user.id)
            if view is not None:
                await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.regexp(r"^road:explore:[0-9a-fA-F]{32}$"))
    async def explore_retry(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        attempt_id = exploration_callback_attempt_id(query)
        current = await road.resume(query.from_user.id)
        if (
            attempt_id is not None
            and current is not None
            and current.kind == "exploration"
            and current.attempt_id == attempt_id
        ):
            await road.acknowledge_result(query.from_user.id, attempt_id)
        view = await road.prepare_explore(query.from_user.id)
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data == "road:explore:start")
    async def explore(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        view = await road.explore(query.from_user.id)
        if view is not None and view.kind == "explore_throttle":
            # 33.2 item 1 / UI 66.2: anti-spam de 3 s, recusado sem efeito.
            await query.answer("Aguarde um instante.")
            return
        await query.answer()
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.startswith("road:round:new:"))
    async def round_prepare(query: CallbackQuery):
        if await s2_combat_foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            batch_size = int((query.data or "").rsplit(":", 1)[1])
        except (TypeError, ValueError):
            return
        view = await road.prepare_round(query.from_user.id, batch_size)
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.startswith("road:round:prepare:view:"))
    async def round_prepare_view(query: CallbackQuery):
        if await s2_combat_foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            _, _, _, _, token, raw_version = (query.data or "").split(":")
            round_id, version = UUID(hex=token), int(raw_version)
        except (TypeError, ValueError):
            return
        view = await road.round_prepare_view(query.from_user.id, round_id, version)
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.startswith("road:round:cons:"))
    async def round_consumables(query: CallbackQuery):
        if await s2_combat_foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            _, _, _, token, raw_version = (query.data or "").split(":")
            round_id, version = UUID(hex=token), int(raw_version)
        except (TypeError, ValueError):
            return
        view = await road.round_consumables(query.from_user.id, round_id, version)
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.startswith("road:round:toggle:"))
    async def round_toggle_consumable(query: CallbackQuery):
        if await s2_combat_foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            _, _, _, raw_kind, token, raw_version = (query.data or "").split(":")
            round_id, version = UUID(hex=token), int(raw_version)
            consumable = (
                "consumable.heal" if raw_kind == "h"
                else "consumable.purification" if raw_kind == "p"
                else ""
            )
        except (TypeError, ValueError):
            return
        if not consumable:
            return
        view = await road.toggle_round_consumable(
            query.from_user.id, round_id, version, consumable
        )
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.startswith("road:round:start:"))
    async def round_start(query: CallbackQuery):
        if await s2_combat_foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            _, _, _, token, raw_version = (query.data or "").split(":")
            round_id, version = UUID(hex=token), int(raw_version)
        except (TypeError, ValueError):
            return
        view = await road.start_round(query.from_user.id, round_id, version)
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.startswith("road:round:cancel:"))
    async def round_cancel(query: CallbackQuery):
        if await s2_combat_foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            _, _, _, token, raw_version = (query.data or "").split(":")
            round_id, version = UUID(hex=token), int(raw_version)
        except (TypeError, ValueError):
            return
        view = await road.cancel_round(query.from_user.id, round_id, version)
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.startswith("road:round:elite:"))
    async def round_elite(query: CallbackQuery):
        if await s2_combat_foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            _, _, _, token, raw_version = (query.data or "").split(":")
            round_id, version = UUID(hex=token), int(raw_version)
        except (TypeError, ValueError):
            return
        view = await road.engage_round_elite(query.from_user.id, round_id, version)
        if view is not None:
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.startswith("road:round:back:"))
    async def round_back(query: CallbackQuery):
        if await s2_combat_foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        try:
            token = (query.data or "").rsplit(":", 1)[1]
            round_id = UUID(hex=token)
        except (TypeError, ValueError):
            return
        view = await road.round_back(query.from_user.id, round_id)
        if view is not None:
            if view.kind == "round_select":
                await present(query.message, render_road(view), images, edit=True)
                return
            local_screen = await current_local_screen(query.from_user.id, view)
            await present(query.message, local_screen or render_road(view), images, edit=True)

    # Origem do Armazém por usuário: aberto pelo Refúgio, Voltar retorna ao Refúgio;
    # abrir o Inventário devolve o Armazém ao retorno padrão (Inventário).
    warehouse_from_refuge: set[int] = set()
    # Guardar aberto pelo detalhe do item: usuário → id do Material (hex). Cancelar e
    # Retornar da confirmação voltam a esse detalhe (decisão do autor 2026-11-28).
    warehouse_item_origin: dict[int, str] = {}

    def warehouse_screen(actor: int, view, page: int = 0):
        from asterion.bot.warehouse_ui import render_warehouse

        return render_warehouse(
            view,
            page,
            back_to_refuge=actor in warehouse_from_refuge,
            from_item=actor in warehouse_item_origin,
        )

    def track_item_origin(actor: int, data: str, source: str) -> None:
        from asterion.bot.inventory_ui import FROM_ITEM_DETAIL

        if data.endswith(f":{FROM_ITEM_DETAIL}"):
            warehouse_item_origin[actor] = source
        else:
            warehouse_item_origin.pop(actor, None)

    @router.callback_query(F.data == "inventory:root")
    async def inventory_root(query: CallbackQuery):
        warehouse_from_refuge.discard(query.from_user.id)
        await query.answer()
        if inventory is None or not isinstance(query.message, Message):
            return
        # UI aprovada: o Inventário abre direto na listagem (filtro Todos).
        view = await inventory.category(query.from_user.id, "all")
        if view is not None:
            await present(query.message, render_inventory(view), images, edit=True)

    @router.callback_query(F.data == "inventory:noop")
    async def inventory_filter_selected(query: CallbackQuery):
        """Filtro já selecionado: botão visível, sem ação nem mudança de estado."""
        await query.answer()

    @router.callback_query(F.data.startswith("inventory:category:"))
    async def inventory_category(query: CallbackQuery):
        warehouse_from_refuge.discard(query.from_user.id)
        await query.answer()
        if inventory is None or not isinstance(query.message, Message):
            return
        parts = (query.data or "").split(":")
        category = parts[2] if len(parts) > 2 else ""
        view = await inventory.category(query.from_user.id, category)
        if view is not None:
            screen = render_inventory(view, _callback_page(query.data))
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("inventory:consumable:"))
    async def inventory_consumable(query: CallbackQuery):
        await query.answer()
        if inventory is None or not isinstance(query.message, Message):
            return
        item_id = (query.data or "").removeprefix("inventory:consumable:")
        view = await inventory.consumable_detail(query.from_user.id, item_id)
        if view is not None:
            await present(query.message, render_inventory(view), images, edit=True)

    @router.callback_query(F.data.startswith("inventory:material:"))
    async def inventory_material(query: CallbackQuery):
        """Detalhe do Material (especificação consolidada 2026-11-26, Parte I §6)."""
        await query.answer()
        if inventory is None or not isinstance(query.message, Message):
            return
        parts = (query.data or "").split(":")
        source = parts[2] if len(parts) > 2 else ""
        page = int(parts[3]) if len(parts) > 3 and parts[3].isdecimal() else 0
        view = await inventory.category(query.from_user.id, "materials")
        if view is None:
            return
        entry = next((item for item in view.entries if material_source(item) == source), None)
        screen = (
            render_material_detail(entry, page)
            if entry is not None
            else render_inventory(view, page)
        )
        await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("discard:ask:"))
    async def discard_ask(query: CallbackQuery):
        """Confirmação de descarte de Material ou Consumível (não vai para o Armazém)."""
        if discard is None or not isinstance(query.message, Message):
            await query.answer()
            return
        parts = (query.data or "").split(":")
        try:
            kind, item_id = parts[2], UUID(hex=parts[3])
            view = await discard.preview(query.from_user.id, kind, item_id)
        except (IndexError, ValueError, WarehouseRejected) as exc:
            message = (
                _discard_error(exc.code) if isinstance(exc, WarehouseRejected) else "Item indisponível."
            )
            await query.answer(message, show_alert=True)
            return
        await query.answer()
        if view is not None:
            await present(query.message, render_discard_confirm(view), images, edit=True)

    @router.callback_query(F.data.startswith("discard:ok:"))
    async def discard_confirm(query: CallbackQuery):
        if discard is None or not isinstance(query.message, Message):
            await query.answer()
            return
        parts = (query.data or "").split(":")
        try:
            kind, item_id, quantity = parts[2], UUID(hex=parts[3]), int(parts[4])
            result = await discard.confirm(query.from_user.id, kind, item_id, quantity)
        except (IndexError, ValueError, WarehouseRejected) as exc:
            message = (
                _discard_error(exc.code) if isinstance(exc, WarehouseRejected) else "Item indisponível."
            )
            await query.answer(message, show_alert=True)
            return
        await query.answer(f"{result.title} descartado.")
        category = {"material": "materials", "consumable": "consumables"}.get(kind, "all")
        if inventory is None:
            return
        view = await inventory.category(query.from_user.id, category)
        if view is not None:
            await present(query.message, render_inventory(view), images, edit=True)

    @router.callback_query(F.data.startswith("inventory:rune:"))
    async def inventory_rune(query: CallbackQuery):
        """Detalhe mínimo da Runa (sem ações de Forja)."""
        await query.answer()
        if inventory is None or not isinstance(query.message, Message):
            return
        source = (query.data or "").removeprefix("inventory:rune:")
        view = await inventory.category(query.from_user.id, "runes")
        if view is None:
            return
        entry = next((item for item in view.entries if material_source(item) == source), None)
        screen = render_rune_detail(entry) if entry is not None else render_inventory(view)
        await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data == "warehouse:root")
    @router.callback_query(F.data == "warehouse:root:refuge")
    @router.callback_query(F.data == "warehouse:root:market")
    @router.callback_query(F.data.startswith("warehouse:page:"))
    async def warehouse_root(query: CallbackQuery):
        # Decisão do autor 2026-11-26 §4.2/§8.1: o Armazém fica no Mercado.
        if query.data in {"warehouse:root:refuge", "warehouse:root:market"}:
            warehouse_from_refuge.add(query.from_user.id)
        await query.answer()
        if warehouse is None or not isinstance(query.message, Message):
            return
        view = await warehouse.root(query.from_user.id)
        if view is not None:
            screen = warehouse_screen(query.from_user.id, view, _callback_page(query.data))
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data == "warehouse:store")
    async def warehouse_store_menu(query: CallbackQuery):
        await query.answer()
        if not isinstance(query.message, Message):
            return
        from asterion.bot.warehouse_ui import render_warehouse_store_menu

        screen = render_warehouse_store_menu(
            back_to_refuge=query.from_user.id in warehouse_from_refuge
        )
        await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("warehouse:inventory:"))
    async def warehouse_inventory_list(query: CallbackQuery):
        if warehouse is None or not isinstance(query.message, Message):
            await query.answer()
            return
        parts = (query.data or "").split(":")
        kind = parts[2] if len(parts) > 2 else ""
        try:
            view = await warehouse.inventory_sources(query.from_user.id, kind)
        except WarehouseRejected as exc:
            await query.answer(_warehouse_error(exc.code), show_alert=True)
            return
        await query.answer()
        if view is not None:
            screen = warehouse_screen(query.from_user.id, view, _callback_page(query.data))
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("warehouse:deposit:"))
    @router.callback_query(F.data.startswith("warehouse:withdraw:"))
    async def warehouse_prepare_transfer(query: CallbackQuery):
        if warehouse is None or not isinstance(query.message, Message):
            await query.answer()
            return
        from asterion.bot.inventory_ui import FROM_ITEM_DETAIL

        parts = (query.data or "").split(":")
        if len(parts) == 5 and parts[1] == "deposit" and parts[4] == FROM_ITEM_DETAIL:
            parts = parts[:4]
        if len(parts) != 4:
            await query.answer("Transferência inválida.", show_alert=True)
            return
        direction, kind, item_token = parts[1], parts[2], parts[3]
        actor = query.from_user.id
        track_item_origin(actor, query.data or "", item_token)
        try:
            item_id = UUID(hex=item_token)
            choice = None
            if kind != "equipment":
                choice = await warehouse.transfer_quantity(
                    query.from_user.id, direction, kind, item_id
                )
            if choice is not None and choice.quantity > 1:
                from asterion.bot.warehouse_ui import render_warehouse_quantity

                await query.answer()
                screen = render_warehouse_quantity(
                    choice,
                    choice.quantity,
                    back_to_refuge=actor in warehouse_from_refuge,
                    from_item=actor in warehouse_item_origin,
                )
                await present(query.message, screen, images, edit=True)
                return
            view = await warehouse.prepare_transfer(query.from_user.id, direction, kind, item_id)
        except (ValueError, WarehouseRejected) as exc:
            message = _warehouse_error(exc.code) if isinstance(exc, WarehouseRejected) else "Item indisponível."
            await query.answer(message, show_alert=True)
            return
        await query.answer("Revise e confirme a transferência.")
        if view is not None:
            await present(query.message, warehouse_screen(query.from_user.id, view), images, edit=True)

    @router.callback_query(F.data.startswith("warehouse:qty:"))
    async def warehouse_choose_quantity(query: CallbackQuery):
        if warehouse is None or not isinstance(query.message, Message):
            await query.answer()
            return
        from asterion.bot.warehouse_ui import parse_quantity_callback, render_warehouse_quantity

        try:
            direction, kind, item_id, selected = parse_quantity_callback(query.data or "")
            view = await warehouse.transfer_quantity(query.from_user.id, direction, kind, item_id)
        except (ValueError, WarehouseRejected) as exc:
            message = (
                _warehouse_error(exc.code)
                if isinstance(exc, WarehouseRejected)
                else "Item indisponível."
            )
            await query.answer(message, show_alert=True)
            return
        actor = query.from_user.id
        track_item_origin(actor, query.data or "", item_id.hex)
        await query.answer()
        if view is not None:
            screen = render_warehouse_quantity(
                view,
                selected,
                back_to_refuge=actor in warehouse_from_refuge,
                from_item=actor in warehouse_item_origin,
            )
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("warehouse:go:"))
    async def warehouse_prepare_quantity(query: CallbackQuery):
        if warehouse is None or not isinstance(query.message, Message):
            await query.answer()
            return
        from asterion.bot.warehouse_ui import parse_quantity_callback

        try:
            direction, kind, item_id, selected = parse_quantity_callback(query.data or "")
            view = await warehouse.prepare_transfer(
                query.from_user.id, direction, kind, item_id, selected
            )
        except (ValueError, WarehouseRejected) as exc:
            message = (
                _warehouse_error(exc.code)
                if isinstance(exc, WarehouseRejected)
                else "Item indisponível."
            )
            await query.answer(message, show_alert=True)
            return
        track_item_origin(query.from_user.id, query.data or "", item_id.hex)
        await query.answer("Revise e confirme a transferência.")
        if view is not None:
            await present(query.message, warehouse_screen(query.from_user.id, view), images, edit=True)

    @router.callback_query(F.data.startswith("warehouse:confirm:"))
    async def warehouse_confirm(query: CallbackQuery):
        if warehouse is None or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            operation_id = UUID(hex=(query.data or "").rsplit(":", 1)[1])
            result = await warehouse.confirm(query.from_user.id, operation_id)
        except (ValueError, WarehouseRejected) as exc:
            message = _warehouse_error(exc.code) if isinstance(exc, WarehouseRejected) else "Confirmação inválida."
            await query.answer(message, show_alert=True)
            return
        messages = {
            "COMMITTED": "Transferência concluída.",
            "ALREADY_COMMITTED": "Esta transferência já foi concluída.",
            "STALE": "A prévia ficou desatualizada. Confira os itens novamente.",
            "EXPIRED": "A prévia expirou. Gere uma nova.",
            "SAFE_LOCATION_REQUIRED": "O Armazém só está disponível em Braseiro permanente descoberto.",
        }
        await query.answer(messages.get(result.status, "Transferência não concluída."), show_alert=result.status != "COMMITTED")
        warehouse_item_origin.pop(query.from_user.id, None)
        if result.direction == "claim_pending" and inventory is not None:
            view = await inventory.pending(query.from_user.id)
            if view is not None:
                await present(query.message, render_inventory(view), images, edit=True)
        else:
            view = await warehouse.root(query.from_user.id)
            if view is not None:
                await present(query.message, warehouse_screen(query.from_user.id, view), images, edit=True)

    @router.callback_query(F.data.startswith("warehouse:cancel:"))
    async def warehouse_cancel(query: CallbackQuery):
        if warehouse is None or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            operation_id = UUID(hex=(query.data or "").rsplit(":", 1)[1])
            status = await warehouse.cancel(query.from_user.id, operation_id)
        except ValueError:
            status = "NOT_FOUND"
        await query.answer("Prévia cancelada." if status == "CANCELLED" else "Prévia não está mais ativa.", show_alert=status != "CANCELLED")
        source = warehouse_item_origin.pop(query.from_user.id, None)
        if source is not None and inventory is not None:
            # Guardar aberto pelo detalhe do item: volta ao mesmo detalhe.
            materials = await inventory.category(query.from_user.id, "materials")
            entry = next(
                (
                    item
                    for item in (materials.entries if materials is not None else ())
                    if material_source(item) == source
                ),
                None,
            )
            if entry is not None:
                await present(query.message, render_material_detail(entry), images, edit=True)
                return
            if materials is not None:
                await present(query.message, render_inventory(materials), images, edit=True)
                return
        view = await warehouse.root(query.from_user.id)
        if view is not None:
            await present(query.message, warehouse_screen(query.from_user.id, view), images, edit=True)

    @router.callback_query(F.data.startswith("consumable:vigor:"))
    async def use_vigor(query: CallbackQuery):
        if (
            consumables is None
            or inventory is None
            or not isinstance(query.message, Message)
        ):
            await query.answer()
            return
        item_id = (query.data or "").split(":", maxsplit=2)[-1]
        value = await consumables.use_vigor_potion(query.from_user.id, item_id)
        view = await inventory.consumable_detail(query.from_user.id, item_id)
        if value is None:
            current = (
                f" Vigor · {view.vigor}/{view.max_vigor}."
                if view is not None and view.vigor is not None
                else ""
            )
            await query.answer(
                f"Poção de Vigor indisponível.{current}", show_alert=True
            )
        else:
            await query.answer(f"Vigor recuperado · {value}/100.")
        if view is not None:
            await present(query.message, render_inventory(view), images, edit=True)

    @router.callback_query(F.data.startswith("pending:root"))
    async def pending_root(query: CallbackQuery):
        await query.answer()
        if inventory is None or not isinstance(query.message, Message):
            return
        view = await inventory.pending(query.from_user.id)
        if view is not None:
            screen = render_inventory(view, _callback_page(query.data))
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("pending:claim:"))
    async def pending_claim(query: CallbackQuery):
        if warehouse is None or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            pending_id = UUID(hex=(query.data or "").rsplit(":", 1)[1])
            view = await warehouse.prepare_pending_claim(query.from_user.id, pending_id)
        except (ValueError, WarehouseRejected) as exc:
            message = _warehouse_error(exc.code) if isinstance(exc, WarehouseRejected) else "Entrega indisponível."
            await query.answer(message, show_alert=True)
            return
        await query.answer("Revise e confirme o resgate.")
        if view is not None:
            await present(query.message, warehouse_screen(query.from_user.id, view), images, edit=True)

    @router.callback_query(F.data == "pending:retry")
    async def retry_blocked_deliveries(query: CallbackQuery):
        if road is None or inventory is None or not isinstance(query.message, Message):
            await query.answer()
            return
        succeeded = await road.retry_blocked_deliveries(query.from_user.id)
        view = await inventory.pending(query.from_user.id)
        await query.answer(
            "Entregas reprocessadas." if succeeded else "Ainda há entregas aguardando espaço.",
            show_alert=not succeeded,
        )
        if view is not None:
            await present(query.message, render_inventory(view), images, edit=True)

    @router.callback_query(F.data.startswith("road:route:"))
    async def overland_route(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        route_parts = (query.data or "").split(":")
        route_key = ":".join(route_parts[:3])
        destination = {
            "road:route:road": ROAD,
            "road:route:camara": CAMARA,
            "road:route:charneca": CHARNECA,
            "road:route:refuge": REFUGE,
            "road:route:bosque": BOSQUE,
            "road:route:ruinas": RUINS,
            "road:route:vde_garganta": VDE_GARGANTA,
            "road:route:vde_vigilia": VDE_VIGILIA,
            "road:route:vde_mata": VDE_MATA,
            "road:route:vde_baixios": VDE_BAIXIOS,
            "road:route:vde_claustro": VDE_CLAUSTRO,
            "road:route:vde_berco": VDE_BERCO,
            "road:route:nareth_campinas": NARETH_CAMPINAS,
            "road:route:nareth_posto": NARETH_POSTO,
            "road:route:nareth_canais": NARETH_CANAIS,
            "road:route:nareth_campos": NARETH_CAMPOS,
            "road:route:nareth_observatorio": NARETH_OBSERVATORIO,
            "road:route:nareth_camara": NARETH_CAMARA,
            "road:route:varzeas_diques": VARZEAS_DIQUES,
            "road:route:varzeas_porto": VARZEAS_PORTO,
            "road:route:varzeas_brejos": VARZEAS_BREJOS,
            "road:route:varzeas_hortos": VARZEAS_HORTOS,
            "road:route:varzeas_galerias": VARZEAS_GALERIAS,
            "road:route:varzeas_camara": VARZEAS_CAMARA,
            "road:route:altos_escarpa": ALTOS_ESCARPA_LABEL,
            "road:route:altos_abrigo": ALTOS_ABRIGO_LABEL,
            "road:route:altos_pontes": ALTOS_PONTES_LABEL,
            "road:route:altos_pedreiras": ALTOS_PEDREIRAS_LABEL,
            "road:route:altos_bastilha": ALTOS_BASTILHA_LABEL,
            "road:route:altos_coracao": ALTOS_CORACAO_LABEL,
            "road:route:confins_marcha": CONFINS_MARCHA_LABEL,
            "road:route:confins_ultimo_refugio": CONFINS_ULTIMO_REFUGIO_LABEL,
            "road:route:confins_estradas_ausentes": CONFINS_ESTRADAS_AUSENTES_LABEL,
            "road:route:confins_fraturas_limiar": CONFINS_FRATURAS_LIMIAR_LABEL,
            "road:route:confins_no_central": CONFINS_NO_CENTRAL_LABEL,
            "road:route:confins_camara_regencia": CONFINS_CAMARA_REGENCIA_LABEL,
        }.get(route_key)
        route_attempt_id = exploration_callback_attempt_id(query)
        route_has_attempt_id = len(route_parts) == 4
        if len(route_parts) not in {3, 4}:
            await restore_context(query)
            return
        if route_has_attempt_id and route_attempt_id is None:
            await restore_context(query)
            return
        if destination is None:
            await restore_context(query)
            return
        current = await road.resume(query.from_user.id)
        if route_has_attempt_id and (
            current is None
            or current.kind != "exploration"
            or current.attempt_id != route_attempt_id
        ):
            await restore_context(query)
            return
        if current is not None:
            # v1.0.18 (33.1/33.4): recuperado no Refúgio, a volta ao Local é a aresta do hub.
            if (
                current.location in {CHARNECA, BOSQUE, RUINS}
                and current.recovery_location == REFUGE
                and destination == current.location
            ):
                if current.kind == "hunt_defeat":
                    await road.acknowledge_defeat(query.from_user.id)
                elif (
                    current.kind == "exploration"
                    and current.attempt_id == route_attempt_id
                ):
                    await road.acknowledge_result(query.from_user.id, route_attempt_id)
                elif current.kind == "round_defeated" and current.round_id is not None:
                    await road.round_back(query.from_user.id, current.round_id)
        view = await road.travel_route(query.from_user.id, destination)
        if view is not None:
            if destination == REFUGE:
                world_view = await service.resume(query.from_user.id)
                screen = await refuge_home(query.from_user.id, world_view)
                if screen is not None:
                    await present(query.message, screen, images, edit=True)
                    return
            if destination in {
                ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL,
                ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL,
                CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL,
                CONFINS_ESTRADAS_AUSENTES_LABEL,
                CONFINS_FRATURAS_LIMIAR_LABEL,
                CONFINS_NO_CENTRAL_LABEL,
                CONFINS_CAMARA_REGENCIA_LABEL,
            }:
                if altos_missions is not None:
                    await altos_missions.on_location(query.from_user.id)
                if await resume_altos(query.message, query.from_user.id, edit=True):
                    return
            if nareth_missions is not None and destination in {
                NARETH_CAMPINAS,
                NARETH_POSTO,
                NARETH_CANAIS,
                NARETH_CAMPOS,
                NARETH_OBSERVATORIO,
                NARETH_CAMARA,
            }:
                await nareth_missions.on_location(query.from_user.id)
                view = await road.resume(query.from_user.id) or view
                nareth_mission_view = await nareth_missions.resume_active(query.from_user.id)
                if nareth_mission_view is not None:
                    await present(
                        query.message,
                        render_nareth_mission(nareth_mission_view),
                        images,
                        edit=True,
                    )
                    return
            if varzeas_missions is not None and destination in {
                VARZEAS_DIQUES,
                VARZEAS_PORTO,
                VARZEAS_BREJOS,
                VARZEAS_HORTOS,
                VARZEAS_GALERIAS,
                VARZEAS_CAMARA,
            }:
                await varzeas_missions.on_location(query.from_user.id)
                view = await road.resume(query.from_user.id) or view
                varzeas_view = await varzeas_missions.resume_active(query.from_user.id)
                if varzeas_view is not None:
                    await present(query.message, render_varzeas_mission(varzeas_view), images, edit=True)
                    return
            s2_view = await s2.resume(query.from_user.id) if s2 is not None else None
            if s2_view is not None and s2_view.status == "active":
                await present(query.message, render_s2(s2_view), images, edit=True)
                return
            p4_view = await p4.resume(query.from_user.id) if p4 is not None else None
            if p4_view is not None and p4_view.status == "active":
                await present(query.message, render_p4(p4_view), images, edit=True)
                return
            s3_view = await s3.resume(query.from_user.id) if s3 is not None else None
            if s3_view is not None and s3_view.status == "active":
                await present(query.message, render_s3(s3_view), images, edit=True)
                return
            local_screen = await current_local_screen(query.from_user.id, view)
            await present(query.message, local_screen or render_road(view), images, edit=True)
        else:
            await restore_context(query)

    @router.callback_query(F.data.startswith("road:travel:"))
    async def travel(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        token = (query.data or "").removeprefix("road:travel:")
        if token.startswith("brazier:"):
            token = token.removeprefix("brazier:")
        destinations = {
            "estrada": "tdo.brazier.estrada",
            "refugio_do_ocaso": "tdo.brazier.refugio_do_ocaso",
            "vento_morto": "tdo.brazier.vento_morto",
            "galhos_mortos": "tdo.brazier.galhos_mortos",
            "dique_alto": "varzeas.brazier.dique_alto",
            "porto": "varzeas.brazier.porto",
            "escarpa": "bonfire.altos.escarpa",
            "abrigo": "bonfire.altos.abrigo",
            "marco_duplo": "bonfire.confins.marco_duplo",
            "testemunha": "bonfire.confins.testemunha",
            "bonfire.confins.marco_duplo": "bonfire.confins.marco_duplo",
            "bonfire.confins.testemunha": "bonfire.confins.testemunha",
            # Existing callbacks continue to mean a permanent-Brazier destination.
            "road": "tdo.brazier.estrada",
            "refuge": "tdo.brazier.refugio_do_ocaso",
        }
        brazier_id = destinations.get(token)
        if brazier_id is None:
            await restore_context(query)
            return
        view = await road.travel_brazier(query.from_user.id, brazier_id)
        if view is not None:
            if view.location in {
                ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL,
                ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL,
                CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL,
                CONFINS_ESTRADAS_AUSENTES_LABEL,
                CONFINS_FRATURAS_LIMIAR_LABEL,
                CONFINS_NO_CENTRAL_LABEL,
                CONFINS_CAMARA_REGENCIA_LABEL,
            }:
                if altos_missions is not None:
                    await altos_missions.on_location(query.from_user.id)
                if await resume_altos(query.message, query.from_user.id, edit=True):
                    return
            local_screen = await current_local_screen(query.from_user.id, view)
            await present(query.message, local_screen or render_road(view), images, edit=True)
        else:
            await restore_context(query)

    @router.callback_query(F.data.startswith("road:unavailable:"))
    async def road_unavailable(query: CallbackQuery):
        # Legacy keyboards may still deliver this callback; refresh the
        # authoritative parent instead of leaving the player on a dead action.
        await query.answer()
        await restore_context(query)

    @router.callback_query(F.data == "world:adventure")
    async def adventure(query: CallbackQuery):
        if await open_region_home(query):
            return
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if isinstance(query.message, Message):
            _, current, _, _, _, _ = await map_state(query.from_user.id)
            principal_quest_title = await service.principal_quest_title(query.from_user.id)
            await present(
                query.message,
                render_campaign(current, principal_quest_title),
                images,
                edit=True,
            )

    @router.callback_query(F.data == "adv:hub")
    async def adventure_hub(query: CallbackQuery):
        # Decisão do autor 2026-11-26 §3–§4: ⚔️ Aventura é entrada do Menu Principal e
        # abre o próprio submenu também nas Terras do Ocaso (só navegação).
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if isinstance(query.message, Message):
            # Decisão do autor 2026-11-29 §3: imagem = mapa da Região atual.
            view = await service.resume(query.from_user.id)
            location = getattr(view, "location", None)
            region_key = region_key_of(location) if location else None
            await present(query.message, render_adventure(region_key), images, edit=True)

    @router.callback_query(F.data == "legacy:root")
    async def legacy_root(query: CallbackQuery):
        await query.answer()
        if legacy is None or not isinstance(query.message, Message):
            await restore_context(query)
            return
        view = await legacy.view(query.from_user.id)
        if view is None:
            await restore_context(query)
            return
        await present(query.message, render_legacy(view), images, edit=True)

    @router.callback_query(F.data.startswith("legacy:prepare:"))
    async def legacy_prepare(query: CallbackQuery):
        await query.answer()
        if legacy is None or not isinstance(query.message, Message):
            await restore_context(query)
            return
        try:
            expected_version = int(query.data.rsplit(":", 1)[1])
            prepared = await legacy.prepare(
                query.from_user.id,
                expected_configuration_version=expected_version,
            )
        except (ValueError, LegacyActionRejected):
            view = await legacy.view(query.from_user.id)
            if view is not None:
                await present(query.message, render_legacy(view), images, edit=True)
            return
        if prepared is None:
            await restore_context(query)
            return
        if prepared.confirmation_key is None:
            await present(query.message, render_legacy(prepared.view), images, edit=True)
            return
        await present(
            query.message,
            render_legacy(prepared.view, confirmation_key=prepared.confirmation_key.hex),
            images,
            edit=True,
        )

    @router.callback_query(F.data.startswith("legacy:cancel:"))
    async def legacy_cancel(query: CallbackQuery):
        await query.answer()
        if legacy is None or not isinstance(query.message, Message):
            await restore_context(query)
            return
        try:
            confirmation_key = UUID(hex=query.data.rsplit(":", 1)[1])
            await legacy.cancel(query.from_user.id, confirmation_key)
        except ValueError:
            pass
        view = await legacy.view(query.from_user.id)
        if view is not None:
            await present(query.message, render_legacy(view), images, edit=True)

    @router.callback_query(F.data.startswith("legacy:confirm:"))
    async def legacy_confirm(query: CallbackQuery):
        if legacy is None or not isinstance(query.message, Message):
            await query.answer()
            await restore_context(query)
            return
        try:
            confirmation_key = UUID(hex=query.data.rsplit(":", 1)[1])
            result = await legacy.confirm(query.from_user.id, confirmation_key)
        except (ValueError, LegacyActionRejected):
            await query.answer("Confirmação expirada ou já utilizada.", show_alert=True)
            view = await legacy.view(query.from_user.id)
            if view is not None:
                await present(query.message, render_legacy(view), images, edit=True)
            return
        await query.answer("Ascensão concluída." if result and result.succeeded else "Ascensão não realizada.")
        view = await legacy.view(query.from_user.id)
        if view is not None:
            await present(
                query.message,
                render_legacy(view, succeeded=bool(result and result.succeeded)),
                images,
                edit=True,
            )

    @router.callback_query(F.data.in_(MISSION_SECTIONS))
    async def missions(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        p1_view = await p1.resume(query.from_user.id) if p1 else None
        p2_view = await p2.resume(query.from_user.id) if p2 else None
        p3_view = await p3.resume(query.from_user.id) if p3 else None
        s3_view = await s3.resume(query.from_user.id) if s3 else None
        p4_view = await p4.resume(query.from_user.id) if p4 else None
        p5_view = await p5.resume(query.from_user.id) if p5 else None
        p6_view = await p6.resume(query.from_user.id) if p6 else None
        altos_view = (
            await altos_missions.resume_active(query.from_user.id)
            if altos_missions
            else None
        )
        s25_view = await s25.summary(query.from_user.id) if s25 else None
        s26_view = await s26.summary(query.from_user.id) if s26 else None
        s27_view = await s27.summary(query.from_user.id) if s27 else None
        s28_view = await s28.summary(query.from_user.id) if s28 else None
        s29_view = await s29.summary(query.from_user.id) if s29 else None
        s30_view = await s30.summary(query.from_user.id) if s30 else None
        s31_view = await s31.summary(query.from_user.id) if s31 else None
        s32_view = await s32.summary(query.from_user.id) if s32 else None
        s33_view = await s33.summary(query.from_user.id) if s33 else None
        s34_view = await s34.summary(query.from_user.id) if s34 else None
        s35_view = await s35.summary(query.from_user.id) if s35 else None
        s36_view = await s36.summary(query.from_user.id) if s36 else None
        if altos_view is not None and altos_view.status == "active":
            mission_screen = render_altos_mission(altos_view)
            if s25_view is not None:
                secondary_action = None
                if s25_view.status == "active":
                    secondary_action = "s25:resume"
                    secondary_state = "Em Andamento"
                elif s25_view.status == "completed":
                    secondary_action = "s25:resume"
                    secondary_state = "Concluída"
                elif s25_view.reacceptable:
                    secondary_action = "s25:doren"
                    secondary_state = "Disponível para reaceite"
                elif s25_view.available:
                    secondary_action = "s25:doren"
                    secondary_state = "Disponível"
                else:
                    secondary_state = "Indisponível"
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                if secondary_action is not None:
                    rows.append([InlineKeyboardButton(text="A Ponte que Espera", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · A Ponte que Espera · {secondary_state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            if s26_view is not None and (
                s26_view.status in {"active", "completed"}
                or s26_view.available
                or s26_view.reacceptable
            ):
                secondary_action = (
                    "s26:resume"
                    if s26_view.status in {"active", "completed"}
                    else "s26:hesa"
                )
                secondary_state = (
                    "Em Andamento"
                    if s26_view.status == "active"
                    else "Concluída"
                    if s26_view.status == "completed"
                    else "Disponível para reaceite"
                    if s26_view.reacceptable
                    else "Disponível"
                )
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="Turno sem Fim", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · Turno sem Fim · {secondary_state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            if s27_view is not None and (
                s27_view.status in {"active", "completed"}
                or s27_view.available
                or s27_view.reacceptable
            ):
                secondary_action = (
                    "s27:resume"
                    if s27_view.status in {"active", "completed"}
                    else "s27:doren"
                )
                secondary_state = (
                    "Em Andamento"
                    if s27_view.status == "active"
                    else "Concluída"
                    if s27_view.status == "completed"
                    else "Disponível para reaceite"
                    if s27_view.reacceptable
                    else "Disponível"
                )
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="Cabo Partido", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · Cabo Partido · {secondary_state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            if s28_view is not None and (
                s28_view.status in {"active", "completed"}
                or s28_view.available
                or s28_view.reacceptable
            ):
                secondary_action = (
                    "s28:resume"
                    if s28_view.status in {"active", "completed"}
                    else "s28:maro"
                )
                secondary_state = (
                    "Em Andamento"
                    if s28_view.status == "active"
                    else "Concluída"
                    if s28_view.status == "completed"
                    else "Disponível para reaceite"
                    if s28_view.reacceptable
                    else "Disponível"
                )
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="Cartas de Emergência", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · Cartas de Emergência · {secondary_state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            if s29_view is not None and (
                s29_view.status in {"active", "completed"}
                or s29_view.available
                or s29_view.reacceptable
            ):
                secondary_action = (
                    "s29:resume"
                    if s29_view.status in {"active", "completed"}
                    else "s29:maro"
                )
                secondary_state = (
                    "Em Andamento"
                    if s29_view.status == "active"
                    else "Concluída"
                    if s29_view.status == "completed"
                    else "Disponível para reaceite"
                    if s29_view.reacceptable
                    else "Disponível"
                )
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="Os que Disseram Não", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · Os que Disseram Não · {secondary_state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            if s30_view is not None and (
                s30_view.status in {"active", "completed"}
                or s30_view.available
                or s30_view.reacceptable
            ):
                secondary_action = (
                    "s30:resume"
                    if s30_view.status in {"active", "completed"}
                    else "s30:sel"
                )
                secondary_state = (
                    "Em Andamento"
                    if s30_view.status == "active"
                    else "Concluída"
                    if s30_view.status == "completed"
                    else "Disponível para reaceite"
                    if s30_view.reacceptable
                    else "Disponível"
                )
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="A Ordem que Restou", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · A Ordem que Restou · {secondary_state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            if s31_view is not None:
                if s31_view.status in {"active", "completed"}:
                    state, secondary_action = (
                        ("Em Andamento", "s31:resume")
                        if s31_view.status == "active"
                        else ("Concluída", "s31:resume")
                    )
                elif s31_view.reacceptable:
                    state, secondary_action = "Disponível para reaceite", "s31:talen"
                elif s31_view.available:
                    state, secondary_action = "Disponível", "s31:talen"
                else:
                    state, secondary_action = "Bloqueada · requer P31 concluída + Nv.52", None
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                if secondary_action is not None:
                    rows.append([InlineKeyboardButton(text="Duas Vezes a Mesma Estrada", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · Duas Vezes a Mesma Estrada · {state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            if s33_view is not None:
                if s33_view.status in {"active", "completed"}:
                    state, secondary_action = (
                        ("Em Andamento", "s33:resume")
                        if s33_view.status == "active"
                        else ("Concluída", "s33:resume")
                    )
                elif s33_view.reacceptable:
                    state, secondary_action = "Disponível para reaceite", "s33:roven"
                elif s33_view.available:
                    state, secondary_action = "Disponível", "s33:roven"
                else:
                    state, secondary_action = "Bloqueada · requer P33 concluída + Nv.55", None
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                if secondary_action is not None:
                    rows.append([InlineKeyboardButton(text="Nomes em Ordem Errada", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · Nomes em Ordem Errada · {state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            if s34_view is not None:
                if s34_view.status in {"active", "completed"}:
                    state, secondary_action = (
                        ("Em Andamento", "s34:resume")
                        if s34_view.status == "active"
                        else ("Concluída", "s34:resume")
                    )
                elif s34_view.reacceptable:
                    state, secondary_action = "Disponível para reaceite", "s34:talen"
                elif s34_view.available:
                    state, secondary_action = "Disponível", "s34:talen"
                else:
                    state, secondary_action = "Bloqueada · requer P34 concluída + Nv.57", None
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                if secondary_action is not None:
                    rows.append([InlineKeyboardButton(text="A Testemunha de Ontem", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · A Testemunha de Ontem · {state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            if s35_view is not None:
                if s35_view.status in {"active", "completed"}:
                    state, secondary_action = (
                        ("Em Andamento", "s35:resume")
                        if s35_view.status == "active"
                        else ("Concluída", "s35:resume")
                    )
                elif s35_view.reacceptable:
                    state, secondary_action = "Disponível para reaceite", "s35:roven"
                elif s35_view.available:
                    state, secondary_action = "Disponível", "s35:roven"
                else:
                    state, secondary_action = "Bloqueada · requer P34 concluída + Nv.58", None
                rows = list(mission_screen.keyboard.inline_keyboard) if mission_screen.keyboard else []
                if secondary_action is not None:
                    rows.append([InlineKeyboardButton(text="O Registro que Discorda", callback_data=secondary_action)])
                mission_screen = Screen(
                    mission_screen.text + f"\n\n📜 Missão Secundária · O Registro que Discorda · {state}",
                    mission_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=mission_screen.parse_mode,
                )
            await present(query.message, mission_screen, images, edit=True)
            return
        s6_view = await s6.summary(query.from_user.id) if s6 else None
        if s3_view is None and s3 is not None:
            s3_view = await s3.offer(query.from_user.id)
        if p4_view is None and p4 is not None:
            p4_view = await p4.offer(query.from_user.id)
        if p5_view is None and p5 is not None:
            p5_view = await p5.offer(query.from_user.id)
        s4_view = await s4.summary(query.from_user.id) if s4 else None
        s5_view = await s5.summary(query.from_user.id) if s5 else None
        s1_view = await s1.resume(query.from_user.id) if s1 else None
        s2_view = await s2.resume(query.from_user.id) if s2 else None
        if s2_view is None and s2 is not None:
            s2_view = await s2.offer(query.from_user.id)
        vde_s7_view = vde_p8_view = vde_s8_view = vde_p9_view = vde_s9_view = None
        vde_p10_view = vde_s10_view = vde_s11_view = vde_p11_view = vde_p12_view = None
        vde_s12_view = None
        nareth_views = (None,) * 8
        varzeas_views = (None,) * 12
        if varzeas_missions is not None and await varzeas_missions.region_access(query.from_user.id):
            varzeas_views = await varzeas_missions.board(query.from_user.id)
        (
            varzeas_p19_view,
            varzeas_s19_view,
            varzeas_p20_view,
            varzeas_s20_view,
            varzeas_p21_view,
            varzeas_s21_view,
            varzeas_p22_view,
            varzeas_s22_view,
            varzeas_p23_view,
            varzeas_s23_view,
            varzeas_p24_view,
            varzeas_s24_view,
        ) = varzeas_views
        if vde_missions is not None and await vde_missions.region_access(query.from_user.id):
            (
                vde_s7_view,
                vde_p8_view,
                vde_s8_view,
                vde_p9_view,
                vde_s9_view,
                vde_p10_view,
                vde_s10_view,
                vde_s11_view,
                vde_p11_view,
                vde_p12_view,
                vde_s12_view,
            ) = await vde_missions.board(query.from_user.id)
        if nareth_missions is not None and await nareth_missions.region_access(query.from_user.id):
            nareth_views = await nareth_missions.board(query.from_user.id)
        (
            nareth_p13_view,
            nareth_s13_view,
            nareth_p14_view,
            nareth_s14_view,
            nareth_p15_view,
            nareth_s15_view,
            nareth_p16_view,
            nareth_s16_view,
        ) = nareth_views
        text = "📜 Missões\n\nAcompanhe sua Missão Principal e as Missões Secundárias conhecidas."
        keyboard = []
        if p1_view is not None and p1_view.status == "active":
            text += (
                "\n\n🔥 Missão Principal\n\n"
                "📜 Vozes na Estrada · Em Andamento\nTerras do Ocaso · Nv. 1–10"
            )
            keyboard.append(
                [InlineKeyboardButton(text="Principal", callback_data="world:principal")]
            )
        elif p2_view is not None and p2_view.status == "active":
            text += (
                "\n\n🔥 Missão Principal\n\n"
                "📜 Fuligem sem Fogo · Em Andamento\nTerras do Ocaso · Nv. recomendado 3"
            )
            keyboard.append(
                [InlineKeyboardButton(text="Principal", callback_data="world:principal")]
            )
        elif p6_view is not None and p6_view.status == "active":
            text += "\n\n🔥 Missão Principal\n\n📜 O Vigia Partido · Em Andamento\nTerras do Ocaso · Nv.10"
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="p6:resume")])
        elif varzeas_p24_view is not None and varzeas_p24_view.status == "active":
            text += (
                "\n\n🔥 Missão Principal\n\n📜 A Matriz Rubra · Em Andamento"
                "\nVárzeas Carmesins · Nv.40"
            )
            keyboard.append(
                [InlineKeyboardButton(text="Principal", callback_data="world:principal")]
            )
        elif varzeas_p24_view is not None and varzeas_p24_view.available:
            text += (
                "\n\n🔥 Missão Principal\n\n📜 A Matriz Rubra · Disponível"
                "\nVárzeas Carmesins · Nv.40"
            )
            keyboard.append(
                [InlineKeyboardButton(text="Principal", callback_data="world:principal")]
            )
        elif varzeas_p24_view is not None and varzeas_p24_view.status == "completed":
            text += "\n\n🔥 Missão Principal\n\n✅ Campanha das Várzeas · Concluída"
            keyboard.append(
                [InlineKeyboardButton(text="Principal", callback_data="world:principal")]
            )
        elif varzeas_p23_view is not None and varzeas_p23_view.status == "active":
            text += "\n\n🔥 Missão Principal\n\n📜 O Custo da Persistência · Em Andamento\nVárzeas Carmesins · Nv.39"
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif varzeas_p22_view is not None and varzeas_p22_view.status == "active":
            text += "\n\n🔥 Missão Principal\n\n📜 Transferência · Em Andamento\nVárzeas Carmesins · Nv.37"
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif varzeas_p21_view is not None and varzeas_p21_view.status == "active":
            text += "\n\n🔥 Missão Principal\n\n📜 Os Hortos Vazios · Em Andamento\nVárzeas Carmesins · Nv.35"
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif varzeas_p20_view is not None and varzeas_p20_view.status == "active":
            text += "\n\n🔥 Missão Principal\n\n📜 O Pulso sob a Lama · Em Andamento\nVárzeas Carmesins · Nv.33"
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif varzeas_p19_view is not None and varzeas_p19_view.status == "active":
            text += "\n\n🔥 Missão Principal\n\n📜 Águas de Ferro · Em Andamento\nVárzeas Carmesins · Nv.31"
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif any(
            view is not None and view.status == "active"
            for view in (nareth_p16_view, nareth_p15_view, nareth_p14_view, nareth_p13_view)
        ):
            active_nareth = next(
                view for view in (nareth_p16_view, nareth_p15_view, nareth_p14_view, nareth_p13_view)
                if view is not None and view.status == "active"
            )
            text += (
                "\n\n🔥 Missão Principal\n\n"
                f"📜 {active_nareth.title} · Em Andamento\nPlanícies de Nareth"
            )
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif any(
            view is not None and view.available
            for view in (nareth_p16_view, nareth_p15_view, nareth_p14_view)
        ):
            available_nareth = next(
                view for view in (nareth_p16_view, nareth_p15_view, nareth_p14_view)
                if view is not None and view.available
            )
            text += (
                "\n\n🔥 Missão Principal\n\n"
                f"📜 {available_nareth.title} · Disponível\nPlanícies de Nareth"
            )
            keyboard.append([
                InlineKeyboardButton(
                    text="Iniciar Missão",
                    callback_data=f"nareth:start:{available_nareth.quest_id}",
                )
            ])
        elif vde_p12_view is not None and vde_p12_view.status == "active":
            text += (
                "\n\n🔥 Missão Principal\n\n"
                "📜 A Matriarca das Raízes · Em Andamento\nVales dos Enforcados · Nv.20"
            )
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif vde_p12_view is not None and vde_p12_view.status == "completed":
            text += "\n\n🔥 Missão Principal\n\n✅ Campanha dos Vales · Concluída"
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif p4_view is not None and p4_view.status == "active":
            text += (
                "\n\n🔥 Missão Principal\n\n"
                "📜 Pedras que Ainda Vigiam · Em Andamento\nTerras do Ocaso · Nv. recomendado 7"
            )
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif p5_view is not None and p5_view.status == "active":
            text += (
                "\n\n🔥 Missão Principal\n\n"
                "📜 A Porta do Poente · Em Andamento\nTerras do Ocaso · Nv. recomendado 9"
            )
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
        elif p3_view is not None and p3_view.status == "active":
            text += (
                "\n\n🔥 Missão Principal\n\n"
                "🌿 Sob Galhos Calcinados · Em Andamento\nTerras do Ocaso · Nv. recomendado 5"
            )
            keyboard.append(
                [InlineKeyboardButton(text="Principal", callback_data="world:principal")]
            )
        elif p4_view is not None and p4_view.available:
            text += (
                "\n\n🔥 Missão Principal\n\n"
                "📜 Pedras que Ainda Vigiam · Disponível\nTerras do Ocaso · Nv. recomendado 7"
            )
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="p4:offer")])
        elif p5_view is not None and p5_view.available:
            text += (
                "\n\n🔥 Missão Principal\n\n"
                "📜 A Porta do Poente · Disponível\nTerras do Ocaso · Nv. recomendado 9"
            )
            keyboard.append([InlineKeyboardButton(text="Principal", callback_data="p5:offer")])
        secondary_entries: list[tuple[str, str | None]] = []
        if s1_view is not None and s1_view.status == "active":
            secondary_entries.append(("🕯️ Luzes sob as Cinzas · Em Andamento", "s1:detail"))
        if s2_view is not None:
            if s2_view.status == "active":
                secondary_entries.append(("📖 Os Nomes Esquecidos · Em Andamento", "s2:detail"))
            elif s2_view.status == "completed":
                secondary_entries.append(("✅ Os Nomes Esquecidos · Concluída", "s2:detail"))
            elif s2_view.reacceptable:
                secondary_entries.append(("📖 Os Nomes Esquecidos · Disponível para reaceite", "s2:offer"))
            elif s2_view.available:
                secondary_entries.append(("📖 Os Nomes Esquecidos · Disponível", "s2:offer"))
        if s3_view is not None:
            if s3_view.status == "active":
                secondary_entries.append(("📜 Rastros sob os Galhos · Em Andamento", "s3:detail"))
            elif s3_view.status == "completed":
                secondary_entries.append(("✅ Rastros sob os Galhos · Concluída", "s3:detail"))
            elif s3_view.reacceptable:
                secondary_entries.append(("📜 Rastros sob os Galhos · Disponível para reaceite", "s3:offer"))
            elif s3_view.available:
                secondary_entries.append(("📜 Rastros sob os Galhos · Disponível", "s3:offer"))
        for mission_view, title, callback, requirement in (
            (s4_view, "Vigília sem Voz", "s4", "Pedras que Ainda Vigiam concluída"),
            (s5_view, "A Luz que Não Aquece", "s5", "Pedras que Ainda Vigiam concluída"),
        ):
            if mission_view is None:
                continue
            if mission_view.status == "active":
                state, action = "Em Andamento", "detail"
            elif mission_view.status == "completed":
                state, action = "Concluída", "detail"
            elif mission_view.reacceptable:
                state, action = "Disponível para reaceite", "offer"
            elif mission_view.available:
                state, action = "Disponível", "offer"
            else:
                state, action = f"Bloqueada · Requer {requirement}", None
            secondary_entries.append(
                (f"📜 {title} · {state}", f"{callback}:{action}" if action else None)
            )
        if s6_view is not None:
            if s6_view.status == "active":
                state, action = "Em Andamento", "detail"
            elif s6_view.status == "completed":
                state, action = "Concluída", "detail"
            elif s6_view.reacceptable:
                state, action = "Disponível para reaceite", "offer"
            elif s6_view.available:
                state, action = "Disponível", "offer"
            else:
                state, action = "Bloqueada · Requer S2 + P5 concluídas", None
            secondary_entries.append(
                (f"📜 Onde os Nomes Terminaram · {state}", f"s6:{action}" if action else None)
            )
        if vde_s7_view is not None:
            if vde_s7_view.status == "active":
                state, action = "Em Andamento", f"vde:{S7_ID}:resume"
            elif vde_s7_view.status == "completed":
                state, action = "Concluída", f"vde:{S7_ID}:resume"
            elif vde_s7_view.available:
                state, action = "Disponível", f"vde:{S7_ID}:start"
            else:
                state, action = "Requer Nv.12 · Garganta dos Laços", None
            secondary_entries.append((f"📜 Cordas na Névoa · {state}", action))
        for mission_view in (vde_s8_view, vde_s9_view):
            if mission_view is None:
                continue
            if mission_view.status == "active":
                state, action = "Em Andamento", f"vde:{mission_view.quest_id}:resume"
            elif mission_view.status == "completed":
                state, action = "Concluída", f"vde:{mission_view.quest_id}:resume"
            elif mission_view.available:
                state, action = "Disponível", f"vde:{mission_view.quest_id}:start"
            else:
                state, action = "Bloqueada", None
            secondary_entries.append((f"📜 {mission_view.title} · {state}", action))
        if vde_s10_view is not None:
            if vde_s10_view.status == "active":
                state, action = "Em Andamento", f"vde:{S10_ID}:resume"
            elif vde_s10_view.status == "completed":
                state, action = "Concluída", f"vde:{S10_ID}:resume"
            elif vde_s10_view.available:
                state, action = "Disponível", f"vde:{S10_ID}:start"
            else:
                state, action = "Bloqueada · Requer P10 e Nv.17", None
            secondary_entries.append((f"📜 {vde_s10_view.title} · {state}", action))
        if vde_s11_view is not None:
            if vde_s11_view.status == "active":
                state, action = "Em Andamento", f"vde:{S11_ID}:resume"
            elif vde_s11_view.status == "completed":
                state, action = "Concluída", f"vde:{S11_ID}:resume"
            elif vde_s11_view.available:
                state, action = "Disponível", f"vde:{S11_ID}:start"
            else:
                state, action = "Bloqueada · Requer Claustro descoberto e Nv.18", None
            secondary_entries.append((f"📜 {vde_s11_view.title} · {state}", action))
        if vde_s12_view is not None:
            if vde_s12_view.status == "active":
                state, action = "Em Andamento", f"vde:{S12_ID}:resume"
            elif vde_s12_view.status == "completed":
                state, action = "Concluída", f"vde:{S12_ID}:resume"
            elif vde_s12_view.available:
                state, action = "Disponível", f"vde:{S12_ID}:start"
            else:
                state, action = "Bloqueada · Requer S10, P11 e Nv.20", None
            secondary_entries.append((f"📜 {vde_s12_view.title} · {state}", action))
        if nareth_s13_view is not None:
            if nareth_s13_view.status == "active":
                state, action = "Em Andamento", f"nareth:mission:{S13_ID}"
            elif nareth_s13_view.status == "completed":
                state, action = "Concluída", f"nareth:mission:{S13_ID}"
            elif nareth_s13_view.available:
                state, action = "Disponível", f"nareth:start:{S13_ID}"
            else:
                state, action = "Bloqueada · Requer P13 e Nv.22 no Posto", None
            secondary_entries.append((f"📜 {nareth_s13_view.title} · {state}", action))
        for mission_view in (nareth_s14_view, nareth_s15_view, nareth_s16_view):
            if mission_view is None:
                continue
            if mission_view.status == "active":
                state, action = "Em Andamento", f"nareth:mission:{mission_view.quest_id}"
            elif mission_view.status == "completed":
                state, action = "Concluída", f"nareth:mission:{mission_view.quest_id}"
            elif mission_view.available:
                state, action = "Disponível", f"nareth:start:{mission_view.quest_id}"
            else:
                state, action = "Indisponível", None
            secondary_entries.append((f"📜 {mission_view.title} · {state}", action))
        if varzeas_s19_view is not None:
            if varzeas_s19_view.status == "active":
                state, action = "Em Andamento", f"varzeas:mission:{S19_ID}"
            elif varzeas_s19_view.status == "completed":
                state, action = "Concluída", f"varzeas:mission:{S19_ID}"
            elif varzeas_s19_view.available:
                state, action = "Disponível", f"varzeas:start:{S19_ID}"
            else:
                state, action = "Requer P19 concluída e Nv.32", None
            secondary_entries.append((f"📜 {varzeas_s19_view.title} · {state}", action))
        if varzeas_s20_view is not None:
            if varzeas_s20_view.status == "active":
                state, action = "Em Andamento", f"varzeas:mission:{S20_ID}"
            elif varzeas_s20_view.status == "completed":
                state, action = "Concluída", f"varzeas:mission:{S20_ID}"
            elif varzeas_s20_view.available:
                state, action = "Disponível", f"varzeas:start:{S20_ID}"
            else:
                state, action = "Requer P20 concluída e Nv.34", None
            secondary_entries.append((f"📜 {varzeas_s20_view.title} · {state}", action))
        if varzeas_s21_view is not None:
            if varzeas_s21_view.status == "active":
                state, action = "Em Andamento", f"varzeas:mission:{varzeas_s21_view.quest_id}"
            elif varzeas_s21_view.status == "completed":
                state, action = "Concluída", f"varzeas:mission:{varzeas_s21_view.quest_id}"
            elif varzeas_s21_view.available:
                state, action = "Disponível", f"varzeas:start:{varzeas_s21_view.quest_id}"
            else:
                state, action = "Requer acesso aos Hortos, P21 ativa ou concluída e Nv.35", None
            secondary_entries.append((f"📜 {varzeas_s21_view.title} · {state}", action))
        if varzeas_s22_view is not None:
            if varzeas_s22_view.status == "active":
                state, action = "Em Andamento", f"varzeas:mission:{S22_ID}"
            elif varzeas_s22_view.status == "completed":
                state, action = "Concluída", f"varzeas:mission:{S22_ID}"
            elif varzeas_s22_view.available:
                state, action = "Disponível", f"varzeas:start:{S22_ID}"
            else:
                state, action = "Requer P22 ativa/concluída, Enfermaria descoberta e Nv.37", None
            secondary_entries.append((f"📜 {varzeas_s22_view.title} · {state}", action))
        if varzeas_s23_view is not None:
            if varzeas_s23_view.status == "active":
                state, action = "Em Andamento", f"varzeas:mission:{S23_ID}"
            elif varzeas_s23_view.status == "completed":
                state, action = "Concluída", f"varzeas:mission:{S23_ID}"
            elif varzeas_s23_view.available:
                state, action = "Disponível", f"varzeas:start:{S23_ID}"
            else:
                state, action = "Requer P22 concluída e Nv.38 no Porto", None
            secondary_entries.append((f"📜 {varzeas_s23_view.title} · {state}", action))
        if varzeas_s24_view is not None:
            if varzeas_s24_view.status == "active":
                state, action = "Em Andamento", f"varzeas:mission:{S24_ID}"
            elif varzeas_s24_view.status == "completed":
                state, action = "Concluída", f"varzeas:mission:{S24_ID}"
            elif varzeas_s24_view.available:
                state, action = "Disponível", f"varzeas:start:{S24_ID}"
            else:
                state, action = "Bloqueada · Requer S22, P23 e Nv.40", None
            secondary_entries.append((f"📜 {varzeas_s24_view.title} · {state}", action))
        if s25_view is not None:
            if s25_view.status == "active":
                state, action = "Em Andamento", "s25:resume"
            elif s25_view.status == "completed":
                state, action = "Concluída", "s25:resume"
            elif s25_view.reacceptable:
                state, action = "Disponível para reaceite", "s25:doren"
            elif s25_view.available:
                state, action = "Disponível", "s25:doren"
            else:
                state, action = "Indisponível", None
            secondary_entries.append((f"📜 A Ponte que Espera · {state}", action))
        if s26_view is not None and (
            s26_view.status in {"active", "completed"}
            or s26_view.available
            or s26_view.reacceptable
        ):
            if s26_view.status == "active":
                state, action = "Em Andamento", "s26:resume"
            elif s26_view.status == "completed":
                state, action = "Concluída", "s26:resume"
            elif s26_view.reacceptable:
                state, action = "Disponível para reaceite", "s26:hesa"
            else:
                state, action = "Disponível", "s26:hesa"
            secondary_entries.append((f"📜 Turno sem Fim · {state}", action))
        if s27_view is not None and (
            s27_view.status in {"active", "completed"}
            or s27_view.available
            or s27_view.reacceptable
        ):
            if s27_view.status == "active":
                state, action = "Em Andamento", "s27:resume"
            elif s27_view.status == "completed":
                state, action = "Concluída", "s27:resume"
            elif s27_view.reacceptable:
                state, action = "Disponível para reaceite", "s27:doren"
            else:
                state, action = "Disponível", "s27:doren"
            secondary_entries.append((f"📜 Cabo Partido · {state}", action))
        if s28_view is not None and (
            s28_view.status in {"active", "completed"}
            or s28_view.available
            or s28_view.reacceptable
        ):
            if s28_view.status == "active":
                state, action = "Em Andamento", "s28:resume"
            elif s28_view.status == "completed":
                state, action = "Concluída", "s28:resume"
            elif s28_view.reacceptable:
                state, action = "Disponível para reaceite", "s28:maro"
            else:
                state, action = "Disponível", "s28:maro"
            secondary_entries.append((f"📜 Cartas de Emergência · {state}", action))
        if s29_view is not None and (
            s29_view.status in {"active", "completed"}
            or s29_view.available
            or s29_view.reacceptable
        ):
            if s29_view.status == "active":
                state, action = "Em Andamento", "s29:resume"
            elif s29_view.status == "completed":
                state, action = "Concluída", "s29:resume"
            elif s29_view.reacceptable:
                state, action = "Disponível para reaceite", "s29:maro"
            else:
                state, action = "Disponível", "s29:maro"
            secondary_entries.append((f"📜 Os que Disseram Não · {state}", action))
        if s30_view is not None and (
            s30_view.status in {"active", "completed"}
            or s30_view.available
            or s30_view.reacceptable
        ):
            if s30_view.status == "active":
                state, action = "Em Andamento", "s30:resume"
            elif s30_view.status == "completed":
                state, action = "Concluída", "s30:resume"
            elif s30_view.reacceptable:
                state, action = "Disponível para reaceite", "s30:sel"
            else:
                state, action = "Disponível", "s30:sel"
            secondary_entries.append((f"📜 A Ordem que Restou · {state}", action))
        if s31_view is not None:
            if s31_view.status == "active":
                state, action = "Em Andamento", "s31:resume"
            elif s31_view.status == "completed":
                state, action = "Concluída", "s31:resume"
            elif s31_view.reacceptable:
                state, action = "Disponível para reaceite", "s31:talen"
            elif s31_view.available:
                state, action = "Disponível", "s31:talen"
            else:
                state, action = "Bloqueada · requer P31 concluída + Nv.52", None
            secondary_entries.append((f"📜 Duas Vezes a Mesma Estrada · {state}", action))
        if s32_view is not None:
            if s32_view.status == "active":
                state, action = "Em Andamento", "s32:resume"
            elif s32_view.status == "completed":
                state, action = "Concluída", "s32:resume"
            elif s32_view.reacceptable:
                state, action = "Disponível para reaceite", "s32:haro"
            elif s32_view.available:
                state, action = "Disponível", "s32:haro"
            else:
                state, action = "Bloqueada · requer P32 concluída + Nv.54", None
            secondary_entries.append((f"📜 A Casa que Não Chegou · {state}", action))
        if s33_view is not None:
            if s33_view.status == "active":
                state, action = "Em Andamento", "s33:resume"
            elif s33_view.status == "completed":
                state, action = "Concluída", "s33:resume"
            elif s33_view.reacceptable:
                state, action = "Disponível para reaceite", "s33:roven"
            elif s33_view.available:
                state, action = "Disponível", "s33:roven"
            else:
                state, action = "Bloqueada · requer P33 concluída + Nv.55", None
            secondary_entries.append((f"📜 Nomes em Ordem Errada · {state}", action))
        if s34_view is not None:
            if s34_view.status == "active":
                state, action = "Em Andamento", "s34:resume"
            elif s34_view.status == "completed":
                state, action = "Concluída", "s34:resume"
            elif s34_view.reacceptable:
                state, action = "Disponível para reaceite", "s34:talen"
            elif s34_view.available:
                state, action = "Disponível", "s34:talen"
            else:
                state, action = "Bloqueada · requer P34 concluída + Nv.57", None
            secondary_entries.append((f"📜 A Testemunha de Ontem · {state}", action))
        if s35_view is not None:
            if s35_view.status == "active":
                state, action = "Em Andamento", "s35:resume"
            elif s35_view.status == "completed":
                state, action = "Concluída", "s35:resume"
            elif s35_view.reacceptable:
                state, action = "Disponível para reaceite", "s35:roven"
            elif s35_view.available:
                state, action = "Disponível", "s35:roven"
            else:
                state, action = "Bloqueada · requer P34 concluída + Nv.58", None
            secondary_entries.append((f"📜 O Registro que Discorda · {state}", action))
        if s36_view is not None:
            if s36_view.status == "active":
                state, action = "Em Andamento", "s36:resume"
            elif s36_view.status == "completed":
                state, action = "Concluída", "s36:resume"
            elif s36_view.reacceptable:
                state, action = "Disponível para reaceite", "s36:haro"
            elif s36_view.available:
                state, action = "Disponível", "s36:haro"
            else:
                state, action = "Bloqueada · requer P36 concluída + Nv.60 atual", None
            secondary_entries.append((f"📜 Depois da Última Ordem · {state}", action))
        secondary_buttons: list[list[InlineKeyboardButton]] = []
        if secondary_entries:
            secondary_lines = []
            choice_number = 0
            for line, action_callback in secondary_entries:
                if action_callback is None:
                    secondary_lines.append(line)
                    continue
                choice_number += 1
                secondary_lines.append(f"{choice_number} {line}")
                secondary_buttons.append(
                    [
                        InlineKeyboardButton(
                            text=str(choice_number), callback_data=action_callback
                        )
                    ]
                )
            text += "\n\n📖 Missões Secundárias\n\n" + "\n".join(secondary_lines)
            keyboard.extend(secondary_buttons)
        if p4_view is not None and p4_view.status == "completed":
            text += "\n\n✅ Pedras que Ainda Vigiam · Concluída"
        if p5_view is not None and p5_view.status == "completed":
            text += "\n\n✅ A Porta do Poente · Concluída"
            keyboard.append([InlineKeyboardButton(text="A Porta do Poente", callback_data="p5:resume")])
        elif p5_view is not None and p5_view.status != "active" and not p5_view.available:
            text += "\n\n🔒 A Porta do Poente · Bloqueada · Requer P4 concluída e Nv.9"
        if p6_view is not None and p6_view.status == "completed":
            text += "\n\n✅ O Vigia Partido · Concluída"
            keyboard.append([InlineKeyboardButton(text="O Vigia Partido", callback_data="p6:resume")])
        if vde_p8_view is not None:
            if vde_p8_view.status == "active":
                text += "\n\n🔥 Missão Principal · Entre Galhos Suspensos · Em Andamento"
                keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
            elif vde_p8_view.status == "completed":
                text += "\n\n✅ Entre Galhos Suspensos · Concluída"
                keyboard.append([InlineKeyboardButton(text="Entre Galhos Suspensos", callback_data=f"vde:{P8_ID}:resume")])
            elif vde_p8_view.available:
                text += "\n\n🔥 Missão Principal · Entre Galhos Suspensos · Disponível"
                keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
            else:
                text += "\n\n🔒 Entre Galhos Suspensos · Requer Nv.13 · Vigília do Vale"
        if vde_p9_view is not None:
            if vde_p9_view.status == "active":
                text += "\n\n🔥 Missão Principal · Sob a Madeira Morta · Em Andamento"
                keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
            elif vde_p9_view.status == "completed":
                text += "\n\n✅ Sob a Madeira Morta · Concluída"
            elif vde_p9_view.available:
                text += "\n\n🔥 Missão Principal · Sob a Madeira Morta · Disponível"
                keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
            else:
                text += "\n\n🔒 Sob a Madeira Morta · Requer Nv.15 e P8 concluída"
        if vde_p10_view is not None:
            if vde_p10_view.status == "active":
                text += "\n\n🔥 Missão Principal · Pedra sob as Raízes · Em Andamento"
                keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
            elif vde_p10_view.status == "completed":
                text += "\n\n✅ Pedra sob as Raízes · Concluída"
                keyboard.append([InlineKeyboardButton(text="Pedra sob as Raízes", callback_data=f"vde:{P10_ID}:resume")])
            elif vde_p10_view.available:
                text += "\n\n🔥 Missão Principal · Pedra sob as Raízes · Disponível"
                keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
            else:
                text += "\n\n🔒 Pedra sob as Raízes · Requer P9 concluída, Nv.17 e Baixios Enredados"
        if vde_p11_view is not None:
            if vde_p11_view.status == "active":
                text += "\n\n🔥 Missão Principal · Onde Tudo se Enreda · Em Andamento"
                keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
            elif vde_p11_view.status == "completed":
                text += "\n\n✅ Onde Tudo se Enreda · Concluída"
                keyboard.append([InlineKeyboardButton(text="Onde Tudo se Enreda", callback_data=f"vde:{P11_ID}:resume")])
            elif vde_p11_view.available:
                text += "\n\n🔥 Missão Principal · Onde Tudo se Enreda · Disponível"
                keyboard.append([InlineKeyboardButton(text="Principal", callback_data="world:principal")])
            else:
                text += "\n\n🔒 Onde Tudo se Enreda · Requer P10 concluída, Nv.19 e Claustro das Raízes"
        # Bloco UI 1 §6: o quadro calculado acima é repartido em entrada, Principais e
        # Secundárias; cada Missão segue com a própria tela (objetivos, acompanhar...).
        principal_text, principal_rows = split_board(text, keyboard, secondary_buttons)
        if query.data == MISSIONS_MAIN:
            screen = render_missions_main(principal_text, principal_rows)
        elif query.data == MISSIONS_SIDE:
            screen = render_missions_side(secondary_entries)
        else:
            screen = render_missions_entry(
                any_mission=has_missions(principal_rows, secondary_entries)
            )
        await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data == "world:oren")
    async def oren_npc(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        p2_view = await p2.resume(query.from_user.id) if p2 else None
        if (
            p2_view is not None
            and p2_view.status == "active"
            and p2_view.step == 5
        ):
            view = await p2.oren(query.from_user.id, p2_view.state_version)
            if view is not None:
                await present(query.message, render_p2(view), images, edit=True)
            return
        p4_view = await p4.resume(query.from_user.id) if p4 else None
        if p4_view is not None and p4_view.status == "active":
            if p4_view.step == 6:
                p4_view = await p4.action(
                    query.from_user.id, p4_view.state_version, "report_oren"
                )
            if p4_view is not None:
                await present(query.message, render_p4(p4_view), images, edit=True)
            return
        s2_view = await s2.oren(query.from_user.id) if s2 else None
        view = await s1.oren(query.from_user.id) if s1 else None
        p3_view = await p3.oren(query.from_user.id) if p3 else None
        if view is not None:
            from asterion.bot.s1_ui import render_s1

            screen = render_s1(view)
        elif s2_view is not None:
            screen = render_s2(s2_view)
        elif p3_view is not None:
            screen = render_p3(p3_view)
        else:
            screen = Screen(
                "✒️ Oren Cal\nRefúgio do Ocaso · Terras do Ocaso\n\n"
                "Não há uma missão disponível para conversar no momento.",
                "oren_cal",
                InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="← Local Atual", callback_data="world:local")]
                    ]
                ),
            )
        if s2_view is not None and view is not None:
            rows = list(screen.keyboard.inline_keyboard) if screen.keyboard else []
            if s2_view.status == "active":
                if s2_view.step == 6:
                    s2_action = f"s2:{s2_view.state_version}:complete"
                    s2_label = "Entregar o fragmento a Oren"
                else:
                    s2_action = "s2:objective"
                    s2_label = "Ver Os Nomes Esquecidos"
                rows.append([InlineKeyboardButton(text=s2_label, callback_data=s2_action)])
            elif s2_view.status == "completed":
                rows.append([InlineKeyboardButton(text="Os Nomes Esquecidos · Concluída", callback_data="s2:detail")])
            elif s2_view.reacceptable or s2_view.available:
                rows.append([InlineKeyboardButton(text="Os Nomes Esquecidos", callback_data="s2:offer")])
            text = screen.text + "\n\n📖 Os Nomes Esquecidos · " + (
                "Em Andamento" if s2_view.status == "active" else
                "Concluída" if s2_view.status == "completed" else
                "Disponível para reaceite" if s2_view.reacceptable else
                "Disponível" if s2_view.available else
                "Indisponível no momento"
            )
            screen = Screen(text, screen.image_key, InlineKeyboardMarkup(inline_keyboard=rows), parse_mode=screen.parse_mode)
        if p3_view is not None and (view is not None or s2_view is not None):
            rows = list(screen.keyboard.inline_keyboard) if screen.keyboard else []
            if p3_view.status == "active":
                p3_label = (
                    "Falar com Oren Cal · Sob Galhos Calcinados"
                    if p3_view.step == 5
                    else "Sob Galhos Calcinados · Em Andamento"
                )
                rows.append([InlineKeyboardButton(text=p3_label, callback_data="p3:oren")])
            elif p3_view.status == "completed":
                rows.append([InlineKeyboardButton(text="Sob Galhos Calcinados · Concluída", callback_data="p3:oren")])
            elif p3_view.available:
                rows.append([InlineKeyboardButton(text="Sob Galhos Calcinados", callback_data="p3:offer")])
            text = screen.text + "\n\n🌿 Sob Galhos Calcinados · " + (
                "Em Andamento" if p3_view.status == "active" else
                "Concluída" if p3_view.status == "completed" else
                "Disponível" if p3_view.available else
                "Indisponível no momento"
            )
            screen = Screen(text, screen.image_key, InlineKeyboardMarkup(inline_keyboard=rows), parse_mode=screen.parse_mode)
        elif p3_view is not None and view is None and s2_view is None:
            screen = render_p3(p3_view)
        s4_view = await s4.oren(query.from_user.id) if s4 else None
        s5_view = await s5.oren(query.from_user.id) if s5 else None
        p5_view = await p5.oren(query.from_user.id) if p5 else None
        s6_view = await s6.resume(query.from_user.id) if s6 else None
        p6_view = await p6.resume(query.from_user.id) if p6 else None
        additions = []
        rows = list(screen.keyboard.inline_keyboard) if screen.keyboard else []
        for mission_view, title, callback in (
            (s4_view, "Vigília sem Voz", "s4"),
            (s5_view, "A Luz que Não Aquece", "s5"),
        ):
            if mission_view is None:
                continue
            if mission_view.status == "active":
                status = "Em Andamento"
                action = "resume" if mission_view.kind == "report" else "detail"
            elif mission_view.status == "completed":
                status, action = "Concluída", "detail"
            elif mission_view.reacceptable:
                status, action = "Disponível para reaceite", "offer"
            elif mission_view.available:
                status, action = "Disponível", "offer"
            else:
                status, action = "Indisponível no momento", None
            additions.append(f"📜 {title} · {status}")
            if action is not None:
                rows.append([InlineKeyboardButton(text=title, callback_data=f"{callback}:{action}")])
        if p5_view is not None and p5_view.status == "active":
            reports = set(p5_view.progress.get("reports", ()))
            action = (
                f"p5:{p5_view.state_version}:report:oren"
                if p5_view.step == 6 and "oren" not in reports
                else "p5:resume"
            )
            additions.append("📜 A Porta do Poente · Em Andamento")
            rows.append([InlineKeyboardButton(text="A Porta do Poente", callback_data=action)])
        elif p5_view is not None and p5_view.status == "completed":
            additions.append("✅ A Porta do Poente · Concluída")
            rows.append([InlineKeyboardButton(text="A Porta do Poente", callback_data="p5:resume")])
        if s6_view is not None:
            if s6_view.status in {"active", "completed"}:
                label = "Onde os Nomes Terminaram · " + ("Concluída" if s6_view.status == "completed" else "Em Andamento")
                action = "resume"
            elif s6_view.reacceptable:
                label, action = "Onde os Nomes Terminaram · Reaceitar", "offer"
            elif s6_view.available:
                label, action = "Onde os Nomes Terminaram · Disponível", "offer"
            else:
                label, action = "Onde os Nomes Terminaram · Indisponível", None
            additions.append(f"📜 {label}")
            if action is not None:
                rows.append([InlineKeyboardButton(text=label, callback_data=f"s6:{action}")])
        if p6_view is not None and p6_view.status == "active":
            label = "O Vigia Partido · Em Andamento"
            additions.append(f"📜 {label}")
            rows.append([InlineKeyboardButton(text="Relato de P6", callback_data="p6:resume")])
        elif p6_view is not None and p6_view.status == "completed":
            additions.append("✅ O Vigia Partido · Concluída")
            rows.append([InlineKeyboardButton(text="O Vigia Partido", callback_data="p6:resume")])
        if additions:
            screen = Screen(
                screen.text + "\n\n" + "\n".join(additions),
                screen.image_key,
                InlineKeyboardMarkup(inline_keyboard=rows),
                parse_mode=screen.parse_mode,
            )
        await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data == "world:principal")
    async def principal(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        p1_view = await p1.resume(query.from_user.id) if p1 else None
        if p1_view is not None and p1_view.status == "active":
            await _present_p1_principal(query, p1_view)
            return
        p2_view = await p2.resume(query.from_user.id) if p2 else None
        if p2_view is not None and p2_view.status == "active":
            await present(
                query.message,
                render_p2_mission_detail(p2_view),
                images,
                edit=True,
            )
            return
        p4_view = await p4.resume(query.from_user.id) if p4 else None
        if p4_view is not None and p4_view.status == "active":
            await present(query.message, render_p4_detail(p4_view), images, edit=True)
            return
        p6_view = await p6.resume(query.from_user.id) if p6 else None
        if p6_view is not None and p6_view.status == "active":
            await present(query.message, render_p6(p6_view), images, edit=True)
            return
        if varzeas_missions is not None:
            varzeas_view = await varzeas_missions.resume_active(query.from_user.id)
            if varzeas_view is not None:
                await present(query.message, render_varzeas_mission(varzeas_view), images, edit=True)
                return
        if nareth_missions is not None:
            nareth_view = await nareth_missions.resume_active(query.from_user.id)
            if nareth_view is not None:
                await present(
                    query.message,
                    render_nareth_mission(nareth_view),
                    images,
                    edit=True,
                )
                return
        if vde_missions is not None:
            vde_p12_view = await vde_missions.resume(query.from_user.id, P12_ID)
            if vde_p12_view is not None and vde_p12_view.status in {"active", "completed"}:
                await present(
                    query.message,
                    render_vde_mission(vde_p12_view),
                    images,
                    edit=True,
                )
                return
            vde_p11_view = await vde_missions.resume(query.from_user.id, P11_ID)
            if vde_p11_view is not None and (
                vde_p11_view.status == "active" or vde_p11_view.available
            ):
                await present(query.message, render_vde_mission(vde_p11_view), images, edit=True)
                return
            vde_p10_view = await vde_missions.resume(query.from_user.id, P10_ID)
            if vde_p10_view is not None and (
                vde_p10_view.status == "active" or vde_p10_view.available
            ):
                await present(query.message, render_vde_mission(vde_p10_view), images, edit=True)
                return
            vde_p9_view = await vde_missions.resume(query.from_user.id, P9_ID)
            if vde_p9_view is not None and (
                vde_p9_view.status == "active" or vde_p9_view.available
            ):
                await present(query.message, render_vde_mission(vde_p9_view), images, edit=True)
                return
            vde_p8_view = await vde_missions.resume(query.from_user.id, P8_ID)
            if vde_p8_view is not None and (
                vde_p8_view.status in {"active", "completed"} or vde_p8_view.available
            ):
                await present(query.message, render_vde_mission(vde_p8_view), images, edit=True)
                return
        p5_view = await p5.resume(query.from_user.id) if p5 else None
        if p5_view is not None and p5_view.status == "active":
            await present(query.message, render_p5_detail(p5_view), images, edit=True)
            return
        if p5_view is not None and p5_view.status == "completed":
            await present(query.message, render_p5(p5_view), images, edit=True)
            return
        if p5 is not None:
            p5_view = await p5.offer(query.from_user.id)
            if p5_view is not None and p5_view.available:
                await present(query.message, render_p5(p5_view), images, edit=True)
                return
        p3_view = await p3.resume(query.from_user.id) if p3 else None
        if p3_view is not None and p3_view.status == "active":
            await present(
                query.message,
                render_p3_detail(p3_view),
                images,
                edit=True,
            )
            return
        if p1_view is None or p1_view.status != "active":
            await present(
                query.message,
                Screen(
                    "📜 Missões\n\nObjetivos, promessas e caminhos ainda inacabados acompanham sua jornada por Asterion.",
                    "missions",
                    InlineKeyboardMarkup(
                        inline_keyboard=[
                            [
                                await region_return_button(query.from_user.id, "← Campanha")
                            ]
                        ]
                    ),
                ),
                images,
                edit=True,
            )
            return
    async def _present_p1_principal(query: CallbackQuery, p1_view) -> None:
        if not isinstance(query.message, Message):
            return
        progress = p1_view.progress or {}
        if p1_view.step == 1:
            objective, local = "Seguir pela Estrada das Cinzas", "Estrada das Cinzas"
        elif p1_view.step == 2:
            objective, local = (
                f"Examinar Sinais · {'1/2' if progress.get('pegadas') else '0/2'}",
                "Estrada das Cinzas",
            )
        elif p1_view.step == 3:
            objective, local = "Sobreviver ao encontro na Estrada", "Estrada das Cinzas"
            context = "Os sulcos desaparecem onde a estrada se estreita entre pedras partidas. Antes que você possa seguir as marcas, um rosnado baixo rompe o silêncio. Um Cão Cinéreo emerge da fuligem e fecha a passagem."
        elif p1_view.step == 4:
            objective, local = "Alcançar o Refúgio do Ocaso", "Refúgio do Ocaso"
            context = "Mais adiante, a estrada deixa de ser apenas ruína. Pedras empilhadas, madeira reaproveitada e pontos de luz surgem através da fuligem."
        elif p1_view.step == 5:
            objective, local = "Falar com Alda Veyr", "Refúgio do Ocaso"
            context = "Uma mulher observa a estrada antes mesmo de olhar para você. Sua atenção passa primeiro pelas marcas da fuligem, depois por suas armas e só então pelo seu rosto."
        elif p1_view.step == 6:
            objective, local = "Conhecer Oren Cal", "Refúgio do Ocaso"
            context = "Alda indica um homem cercado por folhas, tábuas riscadas e fragmentos trazidos das estradas. Ele organiza cada peça como se perder uma palavra fosse tão grave quanto perder uma pessoa."
        else:
            objective, local = "Ativar o Braseiro do Refúgio", "Refúgio do Ocaso"
            context = "No centro do Refúgio, uma chama resiste entre pedras marcadas pelo uso. Pessoas passam por ela sem cerimônia, mas nenhuma ignora completamente sua presença."
        if p1_view.step == 1:
            context = "A chama deixada para trás desaparece pouco a pouco entre a fuligem. A Estrada das Cinzas segue adiante, irregular e silenciosa, mas desta vez há marcas recentes onde antes havia apenas abandono."
        elif p1_view.step == 2 and not progress.get("pegadas"):
            context = "Marcas de botas cortam a fuligem em uma única direção. As bordas ainda estão nítidas demais para terem permanecido ali por muito tempo."
        elif p1_view.step == 2:
            context = "Duas marcas estreitas atravessam a cinza ao lado das pegadas. A fuligem ainda não voltou a cobrir completamente os sulcos deixados pelas rodas."
        elif p1_view.step == 3 and progress.get("defeat"):
            context = "Recuperado no Braseiro da Estrada, você precisará retornar ao encontro e vencê-lo antes de seguir viagem."
        text = (
            f"📜 Vozes na Estrada · Em Andamento\nMissão Principal · Terras do Ocaso\n\n<i>{context}</i>\n\n🎯 Objetivo · {objective}\n\n"
            f"Local · {local}\n\n🎁 Recompensas\n\n✨ XP · 2.400\n🪙 Coroas · 120\n📦 Ferro de Fuligem · 1 · Vinculado\n📦 Couro Escoriado · 1 · Vinculado"
        )
        buttons = [[InlineKeyboardButton(text="Ver Objetivo", callback_data="world:objective")]]
        road_known = "tdo.location.estrada_das_cinzas" in p1_view.known_locations
        refuge_known = "tdo.location.refugio_do_ocaso" in p1_view.known_locations
        if (local == "Estrada das Cinzas" and road_known) or (
            local == "Refúgio do Ocaso" and refuge_known
        ):
            buttons.append([InlineKeyboardButton(text="Ver no Mapa", callback_data="world:map")])
        buttons.append([InlineKeyboardButton(text="← Missões", callback_data="world:missions")])
        await present(
            query.message,
            Screen(
                text, "mission_p1", InlineKeyboardMarkup(inline_keyboard=buttons), parse_mode="HTML"
            ),
            images,
            edit=True,
        )

    @router.callback_query(F.data == "world:objective")
    async def objective(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if isinstance(query.message, Message) and p2 is not None:
            p2_view = await p2.resume(query.from_user.id)
            if p2_view is not None and p2_view.status == "active":
                await present(query.message, render_p2(p2_view), images, edit=True)
                return
        if isinstance(query.message, Message) and p3 is not None:
            p3_view = await p3.objective(query.from_user.id)
            if p3_view is not None and p3_view.status == "active":
                await present(query.message, render_p3(p3_view), images, edit=True)
                return
        if isinstance(query.message, Message) and p1 is not None:
            view = await p1.resume(query.from_user.id)
            if view is not None:
                await present(query.message, render_p1(view), images, edit=True)

    async def map_state(actor: int):
        known: set[str] = set()
        if p1 is not None:
            p1_view = await p1.resume(actor)
            if p1_view is not None:
                ids = set(p1_view.known_locations)
                if "tdo.location.estrada_das_cinzas" in ids:
                    known.add("Estrada das Cinzas")
                if "tdo.location.refugio_do_ocaso" in ids:
                    known.add("Refúgio do Ocaso")
                if "tdo.location.charneca_da_fuligem" in ids:
                    known.add(CHARNECA)
        p2_view = await p2.resume(actor) if p2 is not None else None
        if p2_view is not None and p2_view.status == "active" and p2_view.location == CHARNECA:
            known.add(CHARNECA)
        p3_view = await p3.resume(actor) if p3 is not None else None
        if p3_view is not None and (
            p3_view.status == "completed"
            or (p3_view.status == "active" and (p3_view.progress or {}).get("bosque_entered"))
        ):
            known.add(BOSQUE)
        p4_view = await p4.resume(actor) if p4 is not None else None
        if p4_view is not None and (
            p4_view.status == "completed"
            or (p4_view.status == "active" and (p4_view.progress or {}).get("ruins_discovered"))
        ):
            known.add(RUINS)
        if road is not None:
            # v1.0.18: Locais descobertos por Explorar (LocationDiscovery) aparecem no mapa.
            known.update(
                label for label in await road.tdo_known_locations(actor) if label != ROAD
            )
        if vde_missions is not None and await vde_missions.region_access(actor):
            known.update((VDE_GARGANTA, VDE_VIGILIA))
            vde_p8_view = await vde_missions.resume(actor, P8_ID)
            if vde_p8_view is not None and vde_p8_view.status in {"active", "completed"}:
                known.add(VDE_MATA)
            vde_p9_view = await vde_missions.resume(actor, P9_ID)
            if vde_p9_view is not None and vde_p9_view.status in {"active", "completed"}:
                known.add(VDE_BAIXIOS)
            vde_p10_view = await vde_missions.resume(actor, P10_ID)
            if vde_p10_view is not None and (
                vde_p10_view.status == "completed"
                or (vde_p10_view.status == "active" and vde_p10_view.step >= 3)
            ):
                known.add(VDE_CLAUSTRO)
            vde_p11_view = await vde_missions.resume(actor, P11_ID)
            if vde_p11_view is not None and vde_p11_view.status == "completed":
                known.add(VDE_BERCO)
        if nareth_missions is not None and await nareth_missions.region_access(actor):
            known.update(await nareth_missions.known_locations(actor))
        if varzeas_missions is not None and await varzeas_missions.region_access(actor):
            known.update(await varzeas_missions.known_locations(actor))
        if altos_missions is not None:
            known.update(await altos_missions.known_locations(actor))
        current = None
        road_view = None
        if road is not None:
            road_view = await road.resume(actor)
            if road_view is not None:
                current = getattr(road_view, "recovery_location", None) or road_view.location
        if current is None and p2_view is not None and p2_view.status == "active":
            current = p2_view.location
        if current is None and p3_view is not None and p3_view.status == "active":
            current = p3_view.location
        if current is None and p4_view is not None and p4_view.status == "active":
            current = p4_view.location
        if current is None:
            world_view = await service.resume(actor)
            if world_view is not None:
                current = world_view.location
        return known, current, road_view, p2_view, p3_view, p4_view

    async def current_local_screen(actor: int, view=None) -> Screen | None:
        local_kinds = {
            "road", "refuge", "charneca", "bosque", "ruinas", "camara",
            "vde_garganta", "vde_vigilia", "vde_mata", "vde_baixios", "vde_claustro", "vde_berco",
            "nareth_campinas", "nareth_posto",
            "varzeas_diques", "varzeas_porto", "varzeas_brejos",
            "altos_escarpa", "altos_abrigo", "altos_pontes", "altos_pedreiras", "altos_bastilha",
            "confins_marcha",
        }
        if view is None and road is not None:
            view = await road.resume(actor)
        if road is None or view is None or view.kind not in local_kinds:
            return None
        explore_state = None
        explore_message = None
        if view.location in {ROAD, CHARNECA, BOSQUE, RUINS, VDE_GARGANTA, VDE_MATA, VDE_BAIXIOS, VDE_CLAUSTRO, NARETH_CAMPINAS, VARZEAS_DIQUES, VARZEAS_BREJOS, VARZEAS_HORTOS, VARZEAS_GALERIAS, ALTOS_ESCARPA_LABEL, ALTOS_PONTES_LABEL, ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, CONFINS_MARCHA_LABEL} and view.explore_enabled:
            explore_view = await road.prepare_explore(actor)
            if explore_view is not None:
                if explore_view.kind == "explore_prepare":
                    explore_state = "available"
                elif explore_view.kind == "explore_cooldown":
                    explore_state = "cooldown"
                    explore_message = explore_view.result_text
                elif explore_view.kind == "explore_limit":
                    explore_state = "limit"
                    explore_message = explore_view.result_text
        dungeon = None
        family_by_location = {
            CHARNECA: ("dungeon.tdo.cripta_ocaso", "dungeon:crypt"),
            RUINS: ("dungeon.tdo.galerias_vigia", "dungeon:galleries"),
            VDE_CLAUSTRO: ("dungeon.vde.santuario_no_antigo", "dungeon:sanctuary"),
            NARETH_CANAIS: (
                "dungeon.nareth.galerias_meridiano",
                "dungeon:nareth-galleries",
            ),
            NARETH_OBSERVATORIO: (
                "dungeon.nareth.observatorio_afundado",
                "dungeon:nareth-observatory",
            ),
            CONFINS_ESTRADAS_AUSENTES_LABEL: (
                "dungeon.confins.arquivo_retorno",
                "dungeon:confins-arquivo",
            ),
            CONFINS_NO_CENTRAL_LABEL: (
                "dungeon.confins.camara_contradicoes",
                "dungeon:confins-contradicoes",
            ),
        }
        family = family_by_location.get(view.location)
        if dungeons is not None and family is not None:
            detail = await dungeons.detail(actor, family[0])
            if detail is not None and detail.kind != "hidden":
                dungeon = (detail.dungeon_name, family[1])
        explore_remaining = None
        if view.location == REFUGE and tdo_explore is not None:
            remaining = await tdo_explore.remaining(actor)
            explore_remaining = len(remaining) if remaining is not None else None
        local_screen = render_current_local(
            view,
            explore_state=explore_state,
            explore_message=explore_message,
            dungeon=dungeon,
            mission_available=True,
            explore_remaining=explore_remaining,
        )
        if s31 is not None and view.location == CONFINS_MARCHA_LABEL:
            contact = await s31.giver(actor)
            if contact is not None:
                if contact.status == "active":
                    state, callback = "Em Andamento", "s31:resume"
                elif contact.status == "completed":
                    state, callback = "Concluída", "s31:talen"
                elif contact.reacceptable:
                    state, callback = "Disponível para reaceite", "s31:talen"
                elif contact.available:
                    state, callback = "Disponível", "s31:talen"
                else:
                    state, callback = "Requer P31 concluída + Nv.52", None
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                if callback is not None:
                    rows.append([InlineKeyboardButton(text="Talen Nyr · Duas Vezes a Mesma Estrada", callback_data=callback)])
                local_screen = Screen(
                    local_screen.text + f"\n\n📜 Talen Nyr · Duas Vezes a Mesma Estrada · {state}",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
        if s32 is not None and view.location == CONFINS_ULTIMO_REFUGIO_LABEL:
            contact = await s32.giver(actor)
            if contact is not None:
                contact_name = (
                    "Roven Pell"
                    if contact.status == "active" and contact.step == 5
                    else "Haro Sen"
                )
                if contact.status == "active" and contact.step == 5:
                    state, callback = "Comparação pessoal disponível", "s32:resume"
                    button_label = "Roven Pell · Comparar as duas fichas"
                elif contact.status == "active":
                    state, callback = "Em Andamento", "s32:resume"
                    button_label = "Haro Sen · A Casa que Não Chegou"
                elif contact.status == "completed":
                    state, callback = "Concluída", "s32:haro"
                    button_label = "Haro Sen · A Casa que Não Chegou"
                elif contact.reacceptable:
                    state, callback = "Disponível para reaceite", "s32:haro"
                    button_label = "Haro Sen · A Casa que Não Chegou"
                elif contact.available:
                    state, callback = "Disponível", "s32:haro"
                    button_label = "Haro Sen · A Casa que Não Chegou"
                else:
                    state, callback = "Requer P32 concluída + Nv.54", None
                    button_label = "Haro Sen · A Casa que Não Chegou"
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                if callback is not None:
                    rows.append([InlineKeyboardButton(text=button_label, callback_data=callback)])
                local_screen = Screen(
                    local_screen.text + f"\n\n📜 {contact_name} · A Casa que Não Chegou · {state}",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
        elif s32 is not None and view.location == CONFINS_ESTRADAS_AUSENTES_LABEL:
            active_s32 = await s32.summary(actor)
            if active_s32 is not None and active_s32.status == "active":
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="S32 · Retomar A Casa que Não Chegou", callback_data="s32:resume")])
                local_screen = Screen(
                    local_screen.text + "\n\n📜 S32 · A Casa que Não Chegou · Em andamento",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
        if s33 is not None and view.location == CONFINS_ULTIMO_REFUGIO_LABEL:
            contact = await s33.giver(actor)
            if contact is not None:
                if contact.status == "active":
                    state, callback = "Em Andamento", "s33:resume"
                elif contact.status == "completed":
                    state, callback = "Concluída", "s33:resume"
                elif contact.reacceptable:
                    state, callback = "Disponível para reaceite", "s33:roven"
                elif contact.available:
                    state, callback = "Disponível", "s33:roven"
                else:
                    state, callback = "Requer P33 concluída + Nv.55", None
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                if callback is not None:
                    rows.append([InlineKeyboardButton(text="Roven Pell · Nomes em Ordem Errada", callback_data=callback)])
                local_screen = Screen(
                    local_screen.text + f"\n\n📜 Roven Pell · Nomes em Ordem Errada · {state}",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
        elif s33 is not None and view.location == CONFINS_FRATURAS_LIMIAR_LABEL:
            active_s33 = await s33.summary(actor)
            if active_s33 is not None and active_s33.status == "active":
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="S33 · Retomar Nomes em Ordem Errada", callback_data="s33:resume")])
                local_screen = Screen(
                    local_screen.text + "\n\n📜 S33 · Nomes em Ordem Errada · Em andamento",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
        if s34 is not None and view.location in {
            CONFINS_FRATURAS_LIMIAR_LABEL,
            CONFINS_NO_CENTRAL_LABEL,
        }:
            contact = await s34.giver(actor)
            if contact is not None:
                if contact.status == "active":
                    state, callback = "Em Andamento", "s34:resume"
                elif contact.status == "completed":
                    state, callback = "Concluída", "s34:resume"
                elif contact.reacceptable:
                    state, callback = "Disponível para reaceite", "s34:talen"
                elif contact.available:
                    state, callback = "Disponível", "s34:talen"
                else:
                    state, callback = "Requer P34 concluída + Nv.57", None
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                if callback is not None:
                    rows.append([InlineKeyboardButton(text="Talen Nyr · A Testemunha de Ontem", callback_data=callback)])
                local_screen = Screen(
                    local_screen.text + f"\n\n🧭 Talen Nyr · A Testemunha de Ontem · {state}",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
            active_s34 = await s34.summary(actor)
            if active_s34 is not None and active_s34.status == "active":
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="S34 · Retomar A Testemunha de Ontem", callback_data="s34:resume")])
                local_screen = Screen(
                    local_screen.text + "\n\n📜 S34 · A Testemunha de Ontem · Em andamento",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
        if s35 is not None and view.location in {
            CONFINS_NO_CENTRAL_LABEL,
            CONFINS_ULTIMO_REFUGIO_LABEL,
        }:
            contact = await s35.giver(actor)
            if contact is not None:
                if contact.status == "active":
                    state, callback = "Em Andamento", "s35:resume"
                elif contact.status == "completed":
                    state, callback = "Concluída", "s35:resume"
                elif contact.reacceptable:
                    state, callback = "Disponível para reaceite", "s35:roven"
                elif contact.available:
                    state, callback = "Disponível", "s35:roven"
                else:
                    state, callback = "Requer P34 concluída + Nv.58", None
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                if callback is not None:
                    rows.append([InlineKeyboardButton(text="Roven Pell / Eris Val · O Registro que Discorda", callback_data=callback)])
                local_screen = Screen(
                    local_screen.text + f"\n\n🧭 Roven Pell / Eris Val · O Registro que Discorda · {state}",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
            active_s35 = await s35.summary(actor)
            if active_s35 is not None and active_s35.status == "active":
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="S35 · Retomar O Registro que Discorda", callback_data="s35:resume")])
                local_screen = Screen(
                    local_screen.text + "\n\n📜 S35 · O Registro que Discorda · Em andamento",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
        if s36 is not None and view.location in {
            CONFINS_NO_CENTRAL_LABEL,
            CONFINS_ULTIMO_REFUGIO_LABEL,
        }:
            contact = await s36.giver(actor)
            if contact is not None:
                if contact.status == "active":
                    state, callback = "Em Andamento", "s36:resume"
                elif contact.status == "completed":
                    state, callback = "Concluída", "s36:resume"
                elif contact.reacceptable:
                    state, callback = "Disponível para reaceite", "s36:haro"
                elif contact.available:
                    state, callback = "Disponível", "s36:haro"
                else:
                    state, callback = "Requer P36 concluída + Nv.60 atual", None
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                if callback is not None:
                    rows.append([InlineKeyboardButton(text="Haro Sen / Sera Nol · Depois da Última Ordem", callback_data=callback)])
                local_screen = Screen(
                    local_screen.text + f"\n\n🧭 Haro Sen / Sera Nol · Depois da Última Ordem · {state}",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
            active_s36 = await s36.summary(actor)
            if active_s36 is not None and active_s36.status == "active":
                rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
                rows.append([InlineKeyboardButton(text="S36 · Retomar Depois da Última Ordem", callback_data="s36:resume")])
                local_screen = Screen(
                    local_screen.text + "\n\n📜 S36 · Depois da Última Ordem · Em andamento",
                    local_screen.image_key,
                    InlineKeyboardMarkup(inline_keyboard=rows),
                    parse_mode=local_screen.parse_mode,
                )
        if (chronicle_activities is not None and await chronicle_activities.here(actor)) or (
            chronicle_encounters is not None and await chronicle_encounters.here(actor)
        ):
            rows = list(local_screen.keyboard.inline_keyboard) if local_screen.keyboard else []
            rows.append([InlineKeyboardButton(text="🌌 Crônica · Neste Local", callback_data="cr:here")])
            local_screen = Screen(
                local_screen.text,
                local_screen.image_key,
                InlineKeyboardMarkup(inline_keyboard=rows),
                parse_mode=local_screen.parse_mode,
            )
        return local_screen

    @router.callback_query(F.data == "world:local")
    async def current_local(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        _, current, road_view, _, _, _ = await map_state(query.from_user.id)
        refuge_screen = await refuge_home(query.from_user.id)
        if current == REFUGE and refuge_screen is not None:
            await present(query.message, refuge_screen, images, edit=True)
            return
        local_screen = await current_local_screen(query.from_user.id, road_view)
        if local_screen is not None:
            await present(query.message, local_screen, images, edit=True)
            return
        text = (
            "📍 Local Atual\n\n"
            f"{current or 'Nenhum Local acessível no momento.'}\n\n"
            "Consulte Missões para continuar o percurso disponível."
        )
        await present(
            query.message,
            Screen(
                text,
                "local_current",
                InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="Missões", callback_data="world:missions")],
                        [InlineKeyboardButton(text="Viajar", callback_data="world:map:fromlocal")],
                        [await region_return_button(query.from_user.id, "← Campanha")],
                    ]
                ),
            ),
            images,
            edit=True,
        )

    @router.callback_query(F.data == "world:round")
    async def round_menu(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message) or road is None:
            return
        view = await road.resume(query.from_user.id)
        if view is None or view.kind not in {
            "road", "charneca", "bosque", "ruinas", "vde_garganta", "vde_mata",
            "vde_baixios", "vde_claustro", "nareth_campinas", "nareth_canais",
            "nareth_campos", "nareth_observatorio",
            "varzeas_brejos",
            "varzeas_hortos",
            "varzeas_galerias",
            "altos_escarpa",
            "altos_pedreiras",
            "altos_bastilha",
        } or not view.hunt_enabled:
            await restore_context(query)
            return
        await present(
            query.message,
            render_round_selection(view),
            images,
            edit=True,
        )

    async def map_local_detail(actor: int, key: str, *, from_local: bool) -> Screen | None:
        names = {
            "road": ROAD, "refuge": REFUGE, "charneca": CHARNECA,
            "bosque": BOSQUE, "ruinas": RUINS, "camara": CAMARA,
            "vde_garganta": VDE_GARGANTA, "vde_vigilia": VDE_VIGILIA,
            "vde_mata": VDE_MATA, "vde_baixios": VDE_BAIXIOS,
            "vde_claustro": VDE_CLAUSTRO, "vde_berco": VDE_BERCO,
            "nareth_campinas": NARETH_CAMPINAS, "nareth_posto": NARETH_POSTO,
            "nareth_canais": NARETH_CANAIS, "nareth_campos": NARETH_CAMPOS,
            "nareth_observatorio": NARETH_OBSERVATORIO,
            "nareth_camara": NARETH_CAMARA,
            "varzeas_diques": VARZEAS_DIQUES, "varzeas_porto": VARZEAS_PORTO,
            "varzeas_brejos": VARZEAS_BREJOS,
            "varzeas_hortos": VARZEAS_HORTOS,
            "varzeas_galerias": VARZEAS_GALERIAS,
            "varzeas_camara": VARZEAS_CAMARA,
            "altos_escarpa": ALTOS_ESCARPA_LABEL,
            "altos_abrigo": ALTOS_ABRIGO_LABEL,
            "altos_pontes": ALTOS_PONTES_LABEL,
            "altos_pedreiras": ALTOS_PEDREIRAS_LABEL,
            "altos_bastilha": ALTOS_BASTILHA_LABEL,
            "altos_coracao": ALTOS_CORACAO_LABEL,
            "confins_marcha": CONFINS_MARCHA_LABEL,
            "confins_ultimo_refugio": CONFINS_ULTIMO_REFUGIO_LABEL,
            "confins_estradas_ausentes": CONFINS_ESTRADAS_AUSENTES_LABEL,
            "confins_fraturas_limiar": CONFINS_FRATURAS_LIMIAR_LABEL,
            "confins_no_central": CONFINS_NO_CENTRAL_LABEL,
            "confins_camara_regencia": CONFINS_CAMARA_REGENCIA_LABEL,
        }
        name = names.get(key)
        if name is None:
            return None
        known, current, road_view, p2_view, p3_view, p4_view = await map_state(actor)
        if name not in known:
            return None
        is_current = name == current
        icon = {
            "road": "🔥", "refuge": "🏚️", "charneca": "🌑", "bosque": "🌲", "ruinas": "🪨",
            "camara": "🕯",
            "vde_garganta": "🪢", "vde_vigilia": "🌫️", "vde_mata": "🌲",
            "vde_baixios": "🌫️", "vde_claustro": "🪨",
            "vde_berco": "🌿",
            "nareth_campinas": "🌾", "nareth_posto": "🏘️",
            "nareth_canais": "〰️", "nareth_campos": "🌾",
            "nareth_observatorio": "🧭",
            "nareth_camara": "🏛️",
            "varzeas_diques": "🧱", "varzeas_porto": "⚓", "varzeas_brejos": "🌫️", "varzeas_hortos": "🌱", "varzeas_galerias": "🧱", "varzeas_camara": "🏛️",
            "altos_escarpa": "🌋", "altos_abrigo": "🏘️", "altos_pontes": "🌉", "altos_pedreiras": "⛏️", "altos_bastilha": "🏰", "altos_coracao": "🌋",
            "confins_marcha": "🌫️", "confins_ultimo_refugio": "🏚️",
            "confins_estradas_ausentes": "🧭",
            "confins_fraturas_limiar": "🌫️",
            "confins_no_central": "🧭",
            "confins_camara_regencia": "🏛️",
        }[key]
        level_band = {
            "road": "Nv. 1–10",
            "refuge": "Nv. 1–10",
            "charneca": "Nv. 3–5",
            "bosque": "Nv. 5–8",
            "ruinas": "Nv. 8–10",
            "camara": "Local narrativo",
            "vde_garganta": "Nv. 11–14",
            "vde_vigilia": "Hub seguro",
            "vde_mata": "Nv. 13–17",
            "vde_baixios": "Nv. 15–18", "vde_claustro": "Nv. 18–20",
            "vde_berco": "Local de clímax",
            "nareth_campinas": "Nv. 21–24",
            "nareth_posto": "Hub seguro",
            "nareth_canais": "Nv. 23–26",
            "nareth_campos": "Nv. 25–28",
            "nareth_observatorio": "Nv. 27–30",
            "nareth_camara": "Local de clímax",
            "varzeas_diques": "Nv. 31–34",
            "varzeas_porto": "Hub seguro",
            "varzeas_brejos": "Nv. 33–37",
            "varzeas_hortos": "Nv. 35–39",
            "varzeas_galerias": "Nv. 37–40",
            "varzeas_camara": "Local de clímax · acesso pela Campanha",
            "altos_escarpa": "Nv. 41–45",
            "altos_abrigo": "Hub seguro",
            "altos_pontes": "Nv. 43–49",
            "altos_pedreiras": "Nv. 45–49",
            "altos_bastilha": "Nv. 47–50",
            "altos_coracao": "Local de clímax",
            "confins_marcha": "Nv. 51–54",
            "confins_ultimo_refugio": "Hub seguro",
            "confins_estradas_ausentes": "Nv. 53–56",
            "confins_fraturas_limiar": "Nv. 55–60",
            "confins_no_central": "Nv. 57–60",
            "confins_camara_regencia": "Nv. 59–60 · Local narrativo",
        }[key]
        region = (
            "Vales dos Enforcados"
            if key.startswith("vde_")
            else NARETH_REGION
            if key.startswith("nareth_")
            else VARZEAS_REGION
            if key.startswith("varzeas_")
            else ALTOS_REGION_LABEL
            if key.startswith("altos_")
            else CONFINS_REGION_LABEL
            if key.startswith("confins_")
            else "Terras do Ocaso"
        )
        lines = [f"{icon} {name}" + (" · Local Atual" if is_current else ""), f"{region} · {level_band}"]
        keyboard: list[list[InlineKeyboardButton]] = []
        if key in {"charneca", "bosque", "ruinas", "vde_garganta", "vde_vigilia", "vde_mata", "vde_baixios", "vde_claustro", "nareth_campinas", "nareth_posto", "nareth_canais", "nareth_campos", "nareth_observatorio", "varzeas_diques", "varzeas_porto", "varzeas_brejos", "varzeas_hortos", "varzeas_galerias", "altos_escarpa", "altos_abrigo", "altos_pontes", "altos_pedreiras", "altos_bastilha", "confins_marcha", "confins_ultimo_refugio", "confins_estradas_ausentes", "confins_fraturas_limiar", "confins_no_central"}:
            known_brazier = None
            if is_current and road_view is not None and road_view.location == name:
                known_brazier = road_view.brazier_label
            if known_brazier is None and road_view is not None:
                known_brazier = next(
                    (label for _id, label, destination in road_view.brazier_destinations if destination == name),
                    None,
                )
            lines.extend(["", f"🔥 {known_brazier} · Descoberto" if known_brazier else "🔥 Braseiro · Não descoberto"])
        elif key == "refuge":
            lines.extend(["", "🔥 Braseiro do Refúgio · Descoberto"])
        elif key == "camara":
            lines.extend(["", "Sem Caçada, Desbravar, Ronda ou Braseiro. Volta ao Refúgio."])
        elif key == "nareth_camara":
            lines.extend(["", "Local de clímax · Acesso aberto pela Campanha."])
        elif key == "varzeas_camara":
            lines.extend(["", "Local de clímax · Acesso aberto pela Campanha. Sem Caçada, Ronda ou Braseiro permanente."])

        fast_travel_allowed = (
            (p2_view is None or p2_view.status != "active")
            and (p3_view is None or p3_view.status != "active")
            and (p4_view is None or p4_view.status != "active")
        )
        if is_current:
            keyboard.append([InlineKeyboardButton(text="Abrir Local Atual", callback_data="world:local")])
            if road_view is not None and road_view.location == current:
                route_callbacks = {
                    REFUGE: "road:route:refuge",
                    ROAD: "road:route:road",
                    CAMARA: "road:route:camara",
                    CHARNECA: "road:route:charneca",
                    BOSQUE: "road:route:bosque",
                    RUINS: "road:route:ruinas",
                    VDE_GARGANTA: "road:route:vde_garganta",
                    VDE_VIGILIA: "road:route:vde_vigilia",
                    VDE_MATA: "road:route:vde_mata",
                    VDE_BAIXIOS: "road:route:vde_baixios",
                    VDE_CLAUSTRO: "road:route:vde_claustro",
                    VDE_BERCO: "road:route:vde_berco",
                    NARETH_CAMPINAS: "road:route:nareth_campinas",
                    NARETH_POSTO: "road:route:nareth_posto",
                    NARETH_CANAIS: "road:route:nareth_canais",
                    NARETH_CAMPOS: "road:route:nareth_campos",
                    NARETH_OBSERVATORIO: "road:route:nareth_observatorio",
                    NARETH_CAMARA: "road:route:nareth_camara",
                    VARZEAS_DIQUES: "road:route:varzeas_diques",
                    VARZEAS_PORTO: "road:route:varzeas_porto",
                    VARZEAS_BREJOS: "road:route:varzeas_brejos",
                    VARZEAS_HORTOS: "road:route:varzeas_hortos",
                    VARZEAS_GALERIAS: "road:route:varzeas_galerias",
                    VARZEAS_CAMARA: "road:route:varzeas_camara",
                    ALTOS_ESCARPA_LABEL: "road:route:altos_escarpa",
                    ALTOS_ABRIGO_LABEL: "road:route:altos_abrigo",
                    ALTOS_PONTES_LABEL: "road:route:altos_pontes",
                    ALTOS_PEDREIRAS_LABEL: "road:route:altos_pedreiras",
                    ALTOS_BASTILHA_LABEL: "road:route:altos_bastilha",
                    ALTOS_CORACAO_LABEL: "road:route:altos_coracao",
                    CONFINS_MARCHA_LABEL: "road:route:confins_marcha",
                    CONFINS_ULTIMO_REFUGIO_LABEL: "road:route:confins_ultimo_refugio",
                    CONFINS_ESTRADAS_AUSENTES_LABEL: "road:route:confins_estradas_ausentes",
                    CONFINS_FRATURAS_LIMIAR_LABEL: "road:route:confins_fraturas_limiar",
                    CONFINS_NO_CENTRAL_LABEL: "road:route:confins_no_central",
                    CONFINS_CAMARA_REGENCIA_LABEL: "road:route:confins_camara_regencia",
                }
                for destination in road_view.route_destinations:
                    if destination == current:
                        continue
                    if destination == REFUGE and current in HUB_DESTINATION_LABELS:
                        label = "Retornar ao Refúgio"
                    elif current == REFUGE and destination in HUB_DESTINATION_LABELS:
                        label = {
                            ROAD: "Seguir para a Estrada das Cinzas",
                            CHARNECA: "Seguir para a Charneca",
                            BOSQUE: "Seguir para o Bosque",
                            RUINS: "Seguir para as Ruínas",
                            CAMARA: "Seguir para a Câmara do Poente",
                        }[destination]
                    elif current == VDE_GARGANTA and destination == VDE_VIGILIA:
                        label = "Seguir para a Vigília do Vale"
                    elif current == VDE_VIGILIA and destination == VDE_GARGANTA:
                        label = "Retornar à Garganta dos Laços"
                    elif current == VDE_VIGILIA and destination == VDE_MATA:
                        label = "Seguir para a Mata Suspensa"
                    elif current == VDE_MATA and destination == VDE_VIGILIA:
                        label = "Retornar à Vigília do Vale"
                    elif current == VDE_MATA and destination == VDE_BAIXIOS:
                        label = "Descer aos Baixios Enredados"
                    elif current == VDE_BAIXIOS and destination == VDE_MATA:
                        label = "Retornar à Mata Suspensa"
                    elif current == VDE_BAIXIOS and destination == VDE_CLAUSTRO:
                        label = "Seguir para o Claustro das Raízes"
                    elif current == VDE_CLAUSTRO and destination == VDE_BAIXIOS:
                        label = "Retornar aos Baixios Enredados"
                    elif current == VDE_CLAUSTRO and destination == VDE_BERCO:
                        label = "Seguir para o Berço da Matriarca"
                    elif current == VDE_BERCO and destination == VDE_CLAUSTRO:
                        label = "Retornar ao Claustro das Raízes"
                    elif current == VDE_BERCO and destination == NARETH_CAMPINAS:
                        label = "Atravessar às Campinas do Meridiano"
                    elif current == NARETH_CAMPINAS and destination == VDE_BERCO:
                        label = "Retornar aos Vales dos Enforcados"
                    elif current == NARETH_CAMPINAS and destination == NARETH_POSTO:
                        label = "Seguir para o Posto de Nareth"
                    elif current == NARETH_POSTO and destination == NARETH_CAMPINAS:
                        label = "Retornar às Campinas do Meridiano"
                    elif current == NARETH_POSTO and destination == NARETH_CANAIS:
                        label = "Seguir para os Canais Secos"
                    elif current == NARETH_CANAIS and destination == NARETH_POSTO:
                        label = "Retornar ao Posto de Nareth"
                    elif current == NARETH_CANAIS and destination == NARETH_CAMPOS:
                        label = "Seguir para os Campos Invertidos"
                    elif current == NARETH_CAMPOS and destination == NARETH_CANAIS:
                        label = "Retornar aos Canais Secos"
                    elif current == NARETH_CAMPOS and destination == NARETH_OBSERVATORIO:
                        label = "Seguir para o Observatório do Eixo"
                    elif current == NARETH_OBSERVATORIO and destination == NARETH_CAMPOS:
                        label = "Retornar aos Campos Invertidos"
                    elif current == NARETH_OBSERVATORIO and destination == NARETH_CAMARA:
                        label = "Entrar na Câmara do Arconte"
                    elif current == NARETH_CAMARA and destination == NARETH_OBSERVATORIO:
                        label = "Retornar ao Observatório do Eixo"
                    elif current == NARETH_CAMARA and destination == VARZEAS_DIQUES:
                        label = "Atravessar para os Diques Rubros"
                    elif current == VARZEAS_DIQUES and destination == NARETH_CAMARA:
                        label = "Retornar à Câmara do Arconte"
                    elif current == VARZEAS_DIQUES and destination == VARZEAS_PORTO:
                        label = "Seguir para o Porto da Salmoura"
                    elif current == VARZEAS_PORTO and destination == VARZEAS_DIQUES:
                        label = "Retornar aos Diques Rubros"
                    elif current == VARZEAS_PORTO and destination == VARZEAS_BREJOS:
                        label = "Seguir aos Brejos do Pulso"
                    elif current == VARZEAS_BREJOS and destination == VARZEAS_PORTO:
                        label = "Retornar ao Porto da Salmoura"
                    elif current == VARZEAS_BREJOS and destination == VARZEAS_HORTOS:
                        label = "Seguir aos Hortos Hemaris"
                    elif current == VARZEAS_HORTOS and destination == VARZEAS_BREJOS:
                        label = "Retornar aos Brejos do Pulso"
                    elif current == VARZEAS_HORTOS and destination == VARZEAS_GALERIAS:
                        label = "Seguir às Galerias de Transferência"
                    elif current == VARZEAS_GALERIAS and destination == VARZEAS_HORTOS:
                        label = "Retornar aos Hortos Hemaris"
                    elif current == VARZEAS_GALERIAS and destination == VARZEAS_CAMARA:
                        label = "Seguir à Câmara da Matriz"
                    elif current == VARZEAS_CAMARA and destination == ALTOS_ESCARPA_LABEL:
                        label = "Atravessar para a Escarpa da Cinza"
                    elif current == ALTOS_ESCARPA_LABEL and destination == VARZEAS_CAMARA:
                        label = "Retornar à Câmara da Matriz"
                    elif current == ALTOS_ESCARPA_LABEL and destination == ALTOS_ABRIGO_LABEL:
                        label = "Seguir para o Abrigo do Peso"
                    elif current == ALTOS_ABRIGO_LABEL and destination == ALTOS_ESCARPA_LABEL:
                        label = "Retornar à Escarpa da Cinza"
                    elif current == ALTOS_ABRIGO_LABEL and destination == ALTOS_PONTES_LABEL:
                        label = "Seguir para Pontes de Fuligem"
                    elif current == ALTOS_PONTES_LABEL and destination == ALTOS_ABRIGO_LABEL:
                        label = "Retornar ao Abrigo do Peso"
                    elif current == ALTOS_PONTES_LABEL and destination == ALTOS_PEDREIRAS_LABEL:
                        label = "Seguir para Pedreiras Suspensas"
                    elif current == ALTOS_PEDREIRAS_LABEL and destination == ALTOS_PONTES_LABEL:
                        label = "Retornar a Pontes de Fuligem"
                    elif current == ALTOS_PEDREIRAS_LABEL and destination == ALTOS_BASTILHA_LABEL:
                        label = "Seguir para Bastilha de Carga"
                    elif current == ALTOS_BASTILHA_LABEL and destination == ALTOS_PEDREIRAS_LABEL:
                        label = "Retornar a Pedreiras Suspensas"
                    elif current == ALTOS_BASTILHA_LABEL and destination == ALTOS_CORACAO_LABEL:
                        label = "Abrir rota ao Coração do Colosso"
                    elif current == ALTOS_CORACAO_LABEL and destination == ALTOS_BASTILHA_LABEL:
                        label = "Retornar à Bastilha de Carga"
                    elif current == VARZEAS_CAMARA and destination == VARZEAS_GALERIAS:
                        label = "Retornar às Galerias de Transferência"
                    else:
                        continue
                    keyboard.append([
                        InlineKeyboardButton(text=label, callback_data=route_callbacks[destination])
                    ])
        else:
            route_callback = {
                    REFUGE: "road:route:refuge",
                    ROAD: "road:route:road",
                    CAMARA: "road:route:camara",
                    CHARNECA: "road:route:charneca",
                    BOSQUE: "road:route:bosque",
                    RUINS: "road:route:ruinas",
                    VDE_GARGANTA: "road:route:vde_garganta",
                    VDE_VIGILIA: "road:route:vde_vigilia",
                    VDE_MATA: "road:route:vde_mata",
                    VDE_BAIXIOS: "road:route:vde_baixios",
                    VDE_CLAUSTRO: "road:route:vde_claustro",
                    VDE_BERCO: "road:route:vde_berco",
                    NARETH_CAMPINAS: "road:route:nareth_campinas",
                    NARETH_POSTO: "road:route:nareth_posto",
                    NARETH_CANAIS: "road:route:nareth_canais",
                    NARETH_CAMPOS: "road:route:nareth_campos",
                    NARETH_OBSERVATORIO: "road:route:nareth_observatorio",
                    NARETH_CAMARA: "road:route:nareth_camara",
                    VARZEAS_DIQUES: "road:route:varzeas_diques",
                    VARZEAS_PORTO: "road:route:varzeas_porto",
                    VARZEAS_BREJOS: "road:route:varzeas_brejos",
                    VARZEAS_HORTOS: "road:route:varzeas_hortos",
                    VARZEAS_GALERIAS: "road:route:varzeas_galerias",
                    VARZEAS_CAMARA: "road:route:varzeas_camara",
                    ALTOS_ESCARPA_LABEL: "road:route:altos_escarpa",
                    ALTOS_ABRIGO_LABEL: "road:route:altos_abrigo",
                    ALTOS_PONTES_LABEL: "road:route:altos_pontes",
                    ALTOS_PEDREIRAS_LABEL: "road:route:altos_pedreiras",
                    ALTOS_BASTILHA_LABEL: "road:route:altos_bastilha",
                    ALTOS_CORACAO_LABEL: "road:route:altos_coracao",
                    CONFINS_MARCHA_LABEL: "road:route:confins_marcha",
                    CONFINS_ULTIMO_REFUGIO_LABEL: "road:route:confins_ultimo_refugio",
                    CONFINS_ESTRADAS_AUSENTES_LABEL: "road:route:confins_estradas_ausentes",
                    CONFINS_FRATURAS_LIMIAR_LABEL: "road:route:confins_fraturas_limiar",
                    CONFINS_NO_CENTRAL_LABEL: "road:route:confins_no_central",
                }.get(name)
            if road_view is not None and route_callback and name in road_view.route_destinations:
                route_label = {
                    REFUGE: "Retornar ao Refúgio",
                    ROAD: "Seguir para a Estrada das Cinzas",
                    CAMARA: "Seguir para a Câmara do Poente",
                    CHARNECA: "Seguir para a Charneca",
                    BOSQUE: "Seguir para o Bosque",
                    RUINS: "Seguir para as Ruínas",
                    VDE_GARGANTA: "Retornar à Garganta dos Laços",
                    VDE_VIGILIA: "Seguir para a Vigília do Vale",
                    VDE_MATA: "Seguir para a Mata Suspensa",
                    VDE_BAIXIOS: "Seguir para os Baixios Enredados",
                    VDE_CLAUSTRO: "Seguir para o Claustro das Raízes",
                    VDE_BERCO: "Seguir para o Berço da Matriarca",
                    NARETH_CAMPINAS: "Seguir para as Campinas do Meridiano",
                    NARETH_POSTO: "Seguir para o Posto de Nareth",
                    NARETH_CANAIS: "Seguir para os Canais Secos",
                    NARETH_CAMPOS: "Seguir para os Campos Invertidos",
                    NARETH_OBSERVATORIO: "Seguir para o Observatório do Eixo",
                    NARETH_CAMARA: "Entrar na Câmara do Arconte",
                    VARZEAS_DIQUES: "Atravessar para os Diques Rubros",
                    VARZEAS_PORTO: "Seguir para o Porto da Salmoura",
                    VARZEAS_BREJOS: "Seguir aos Brejos do Pulso",
                    VARZEAS_HORTOS: "Seguir aos Hortos Hemaris",
                    VARZEAS_GALERIAS: "Seguir às Galerias de Transferência",
                    VARZEAS_CAMARA: "Seguir à Câmara da Matriz",
                    ALTOS_ESCARPA_LABEL: "Atravessar para a Escarpa da Cinza",
                    ALTOS_ABRIGO_LABEL: "Seguir para o Abrigo do Peso",
                    ALTOS_PONTES_LABEL: "Seguir para Pontes de Fuligem",
                    ALTOS_PEDREIRAS_LABEL: "Seguir para Pedreiras Suspensas",
                    ALTOS_BASTILHA_LABEL: "Seguir para Bastilha de Carga",
                    ALTOS_CORACAO_LABEL: "Seguir ao Coração do Colosso",
                    CONFINS_MARCHA_LABEL: "Atravessar à Marcha Nebulosa",
                    CONFINS_ULTIMO_REFUGIO_LABEL: "Seguir para o Último Refúgio",
                    CONFINS_ESTRADAS_AUSENTES_LABEL: "Seguir para Estradas Ausentes",
                    CONFINS_FRATURAS_LIMIAR_LABEL: "Seguir para Fraturas do Limiar",
                    CONFINS_NO_CENTRAL_LABEL: "Seguir para o Nó Central",
                    CONFINS_CAMARA_REGENCIA_LABEL: "Seguir para a Câmara da Regência",
                }[name]
                lines.extend(["", "🧭 Rota terrestre · Disponível"])
                keyboard.append([InlineKeyboardButton(text=route_label, callback_data=route_callback)])
            destination_brazier = next(
                (
                    brazier_id
                    for brazier_id, _label, destination in (
                        road_view.brazier_destinations if road_view is not None else ()
                    )
                    if destination == name
                ),
                None,
            )
            if (
                fast_travel_allowed
                and road_view is not None
                and road_view.location == current
                and road_view.brazier_id
                and destination_brazier is not None
            ):
                keyboard.append(
                    [
                        InlineKeyboardButton(
                            text="Viajar pelo Braseiro",
                            callback_data=f"world:travel:to:{key}{':fromlocal' if from_local else ''}",
                        )
                    ]
                )
            if not any(
                (row[0].callback_data or "").startswith("road:route:")
                or "world:travel" in (row[0].callback_data or "")
                for row in keyboard
            ):
                lines.extend(["", "🧭 Deslocamento · Indisponível a partir do Local atual"])
        region_key = "confins" if key.startswith("confins_") else "altos" if key.startswith("altos_") else "varzeas" if key.startswith("varzeas_") else "nareth" if key.startswith("nareth_") else "vde" if key.startswith("vde_") else "tdo"
        region_callback = f"world:map:region:{region_key}" + (":fromlocal" if from_local else "")
        keyboard.append([InlineKeyboardButton(text=f"← {region}", callback_data=region_callback)])
        return Screen("\n".join(lines), location_key(name), InlineKeyboardMarkup(inline_keyboard=keyboard))

    @router.callback_query(F.data.in_({"world:map", "world:map:fromlocal"}))
    async def map_screen(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        from_local = (query.data or "") == "world:map:fromlocal"
        known, current, _road_view, _p2_view, _p3_view, _p4_view = await map_state(
            query.from_user.id
        )
        in_tdo = current in TDO_LOCATIONS
        # Contrato Mestre de Telas UI v1.0.0 §15: nas Terras do Ocaso, o Voltar do Mapa
        # retorna ao Menu Principal do Refúgio; nas demais regiões, ao Local/Campanha.
        back_callback = (
            "menu:back" if in_tdo else "world:local" if from_local else "world:adventure"
        )
        regions = [("Terras do Ocaso", "tdo", "🌘")]
        if VDE_GARGANTA in known or VDE_VIGILIA in known:
            regions.append(("Vales dos Enforcados", "vde", "🪢"))
        if NARETH_CAMPINAS in known or NARETH_POSTO in known:
            regions.append((NARETH_REGION, "nareth", "🌾"))
        if VARZEAS_DIQUES in known or VARZEAS_PORTO in known or VARZEAS_BREJOS in known:
            regions.append((VARZEAS_REGION, "varzeas", "🥀"))
        if known & {
            ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL,
            ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL,
        }:
            regions.append((ALTOS_REGION_LABEL, "altos", "🌋"))
        if known & {
            CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL,
            CONFINS_ESTRADAS_AUSENTES_LABEL, CONFINS_FRATURAS_LIMIAR_LABEL,
            CONFINS_NO_CENTRAL_LABEL, CONFINS_CAMARA_REGENCIA_LABEL,
        }:
            regions.append((CONFINS_REGION_LABEL, "confins", "🌫️"))
        if not known:
            regions = []
        await present(
            query.message,
            render_map_screen(
                regions,
                back_callback=back_callback,
                from_local=from_local,
                region_key=region_key_of(current) if current else None,
            ),
            images,
            edit=True,
        )

    # Chegada preferida em cada Região (o abrigo/hub); sem ela, o primeiro Braseiro
    # conhecido da Região.
    region_hubs = {
        "tdo": REFUGE,
        "vde": VDE_VIGILIA,
        "nareth": NARETH_POSTO,
        "varzeas": VARZEAS_PORTO,
        "altos": ALTOS_ABRIGO_LABEL,
        "confins": CONFINS_ULTIMO_REFUGIO_LABEL,
    }

    @router.callback_query(F.data.startswith(MAP_GO_PREFIX))
    async def map_region_go(query: CallbackQuery):
        """Decisão do autor 2026-11-29: tocar na Região do Mapa teleporta até ela.

        Só Regiões liberadas; na Região atual nada acontece. Nível abaixo do de
        referência não bloqueia: o risco da Região fica com o jogador.
        """
        if await foreground(query):
            await query.answer()
            return
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        key = (query.data or "").removeprefix(MAP_GO_PREFIX)
        known, current, road_view, p2_view, p3_view, p4_view = await map_state(
            query.from_user.id
        )
        if current is not None and region_key_of(current) == key:
            await query.answer()
            return
        candidates = [
            (brazier_id, location)
            for brazier_id, _label, location in (
                road_view.brazier_destinations if road_view is not None else ()
            )
            if location in known and region_key_of(location) == key
        ]
        candidates.sort(key=lambda item: item[1] != region_hubs.get(key))
        blocked = (
            not candidates
            or road_view is None
            or road_view.brazier_id is None
            or any(
                view is not None and view.status == "active"
                for view in (p2_view, p3_view, p4_view)
            )
        )
        if blocked:
            await query.answer("Não é possível viajar para esta Região agora.", show_alert=True)
            return
        view = await road.travel_brazier(query.from_user.id, candidates[0][0])
        if view is None:
            await query.answer("Não é possível viajar para esta Região agora.", show_alert=True)
            return
        if await open_region_home(query):
            return
        await query.answer()
        if view.location in {
            ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL,
            ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL,
            CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL,
            CONFINS_ESTRADAS_AUSENTES_LABEL,
        }:
            if altos_missions is not None:
                await altos_missions.on_location(query.from_user.id)
            if await resume_altos(query.message, query.from_user.id, edit=True):
                return
        local_screen = await current_local_screen(query.from_user.id, view)
        await present(query.message, local_screen or render_road(view), images, edit=True)

    @router.callback_query(
        F.data.in_({"world:map:region:tdo", "world:map:region:tdo:fromlocal"})
    )
    async def map_region_tdo(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        from_local = (query.data or "").endswith(":fromlocal")
        known, *_ = await map_state(query.from_user.id)
        await present(
            query.message, render_tdo_map_region(known, from_local=from_local), images, edit=True
        )

    @router.callback_query(
        F.data.in_({"world:map:region:vde", "world:map:region:vde:fromlocal"})
    )
    async def map_region_vde(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message) or vde_missions is None:
            return
        if not await vde_missions.region_access(query.from_user.id):
            await restore_context(query)
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view, _p2_view, _p3_view, _p4_view = await map_state(query.from_user.id)
        ordered = (
            (VDE_VIGILIA, "vde_vigilia"),
            (VDE_GARGANTA, "vde_garganta"),
            (VDE_MATA, "vde_mata"),
            (VDE_BAIXIOS, "vde_baixios"),
            (VDE_CLAUSTRO, "vde_claustro"),
            (VDE_BERCO, "vde_berco"),
        )
        visible = [(name, key) for name, key in ordered if name in known]
        lines = ["🪢 Vales dos Enforcados", ""]
        buttons = []
        for index, (name, key) in enumerate(visible, start=1):
            reachable = bool(road_view is not None and name in road_view.route_destinations)
            state = "Local Atual" if name == current else "Acessível" if reachable else "Conhecido"
            icon = (
                "🌫️" if name == VDE_VIGILIA else
                "🪢" if name == VDE_GARGANTA else
                "🪨" if name == VDE_CLAUSTRO else
                "🌿" if name == VDE_BERCO else "🌲"
            )
            lines.append(f"{index} {icon} {name} · {state}")
            buttons.append(InlineKeyboardButton(text=str(index), callback_data=f"world:map:local:{key}{':fromlocal' if from_local else ''}"))
        keyboard = ([buttons] if buttons else []) + [[InlineKeyboardButton(text="← Mapa", callback_data=map_callback)]]
        await present(
            query.message,
            with_region_flavor(
                Screen("\n".join(lines), "region.vde", InlineKeyboardMarkup(inline_keyboard=keyboard)),
                "vde",
            ),
            images,
            edit=True,
        )

    @router.callback_query(
        F.data.in_({"world:map:region:nareth", "world:map:region:nareth:fromlocal"})
    )
    async def map_region_nareth(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message) or nareth_missions is None:
            return
        if not await nareth_missions.region_access(query.from_user.id):
            await restore_context(query)
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view, _p2_view, _p3_view, _p4_view = await map_state(
            query.from_user.id
        )
        ordered = (
            (NARETH_CAMPINAS, "nareth_campinas"),
            (NARETH_POSTO, "nareth_posto"),
            (NARETH_CANAIS, "nareth_canais"),
            (NARETH_CAMPOS, "nareth_campos"),
            (NARETH_OBSERVATORIO, "nareth_observatorio"),
            (NARETH_CAMARA, "nareth_camara"),
        )
        visible = [(name, key) for name, key in ordered if name in known]
        lines = ["🌾 Planícies de Nareth · Nv. 21–30", ""]
        buttons = []
        for index, (name, key) in enumerate(visible, start=1):
            route_open = bool(road_view is not None and name in road_view.route_destinations)
            brazier_open = bool(
                road_view is not None
                and any(destination == name for _id, _label, destination in road_view.brazier_destinations)
            )
            state = "Local Atual" if name == current else "Acessível" if route_open or brazier_open else "Conhecido"
            icon = {
                NARETH_CAMPINAS: "🌾",
                NARETH_POSTO: "🏘️",
                NARETH_CANAIS: "〰️",
                NARETH_CAMPOS: "🌾",
                NARETH_OBSERVATORIO: "🧭",
                NARETH_CAMARA: "🏛️",
            }[name]
            lines.append(f"{index} {icon} {name} · {state}")
            buttons.append(
                InlineKeyboardButton(
                    text=str(index),
                    callback_data=f"world:map:local:{key}{':fromlocal' if from_local else ''}",
                )
            )
        keyboard = ([buttons] if buttons else []) + [
            [InlineKeyboardButton(text="← Mapa", callback_data=map_callback)]
        ]
        await present(
            query.message,
            with_region_flavor(
                Screen("\n".join(lines), "region.nareth", InlineKeyboardMarkup(inline_keyboard=keyboard)),
                "nareth",
            ),
            images,
            edit=True,
        )

    @router.callback_query(
        F.data.in_({"world:map:region:varzeas", "world:map:region:varzeas:fromlocal"})
    )
    async def map_region_varzeas(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message) or varzeas_missions is None:
            return
        if not await varzeas_missions.region_access(query.from_user.id):
            await restore_context(query)
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view, _p2_view, _p3_view, _p4_view = await map_state(
            query.from_user.id
        )
        ordered = (
            (VARZEAS_DIQUES, "varzeas_diques"),
            (VARZEAS_PORTO, "varzeas_porto"),
            (VARZEAS_BREJOS, "varzeas_brejos"),
            (VARZEAS_HORTOS, "varzeas_hortos"),
            (VARZEAS_GALERIAS, "varzeas_galerias"),
            (VARZEAS_CAMARA, "varzeas_camara"),
        )
        visible = [(name, key) for name, key in ordered if name in known]
        lines = ["🥀 Várzeas Carmesins · Nv. 31–40", ""]
        buttons = []
        for index, (name, key) in enumerate(visible, start=1):
            route_open = bool(road_view is not None and name in road_view.route_destinations)
            brazier_open = bool(
                road_view is not None
                and any(destination == name for _id, _label, destination in road_view.brazier_destinations)
            )
            state = "Local Atual" if name == current else "Acessível" if route_open or brazier_open else "Conhecido"
            icon = "🏛️" if name == VARZEAS_CAMARA else "🧱" if name in {VARZEAS_DIQUES, VARZEAS_GALERIAS} else "⚓" if name == VARZEAS_PORTO else "🌱" if name == VARZEAS_HORTOS else "🌫️"
            lines.append(f"{index} {icon} {name} · {state}")
            buttons.append(
                InlineKeyboardButton(
                    text=str(index),
                    callback_data=f"world:map:local:{key}{':fromlocal' if from_local else ''}",
                )
            )
        keyboard = ([buttons] if buttons else []) + [
            [InlineKeyboardButton(text="← Mapa", callback_data=map_callback)]
        ]
        await present(
            query.message,
            with_region_flavor(
                Screen("\n".join(lines), "region.varzeas", InlineKeyboardMarkup(inline_keyboard=keyboard)),
                "varzeas",
            ),
            images,
            edit=True,
        )

    @router.callback_query(
        F.data.in_({"world:map:region:altos", "world:map:region:altos:fromlocal"})
    )
    async def map_region_altos(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message) or altos_missions is None:
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view, _p2_view, _p3_view, _p4_view = await map_state(
            query.from_user.id
        )
        ordered = (
            (ALTOS_ESCARPA_LABEL, "altos_escarpa"),
            (ALTOS_ABRIGO_LABEL, "altos_abrigo"),
            (ALTOS_PONTES_LABEL, "altos_pontes"),
            (ALTOS_PEDREIRAS_LABEL, "altos_pedreiras"),
            (ALTOS_BASTILHA_LABEL, "altos_bastilha"),
            (ALTOS_CORACAO_LABEL, "altos_coracao"),
        )
        visible = [(name, key) for name, key in ordered if name in known]
        if not visible:
            await restore_context(query)
            return
        lines = [f"🌋 {ALTOS_REGION_LABEL} · Nv. 41–50", ""]
        buttons = []
        for index, (name, key) in enumerate(visible, start=1):
            route_open = bool(road_view is not None and name in road_view.route_destinations)
            brazier_open = bool(
                road_view is not None
                and any(
                    destination == name
                    for _id, _label, destination in road_view.brazier_destinations
                )
            )
            state = (
                "Local Atual"
                if name == current
                else "Acessível"
                if route_open or brazier_open
                else "Conhecido"
            )
            icon = "🌋" if name == ALTOS_ESCARPA_LABEL else "🌉" if name == ALTOS_PONTES_LABEL else "⛏️" if name == ALTOS_PEDREIRAS_LABEL else "🏰" if name == ALTOS_BASTILHA_LABEL else "🏘️"
            lines.append(f"{index} {icon} {name} · {state}")
            buttons.append(
                InlineKeyboardButton(
                    text=str(index),
                    callback_data=f"world:map:local:{key}{':fromlocal' if from_local else ''}",
                )
            )
        keyboard = ([buttons] if buttons else []) + [
            [InlineKeyboardButton(text="← Mapa", callback_data=map_callback)]
        ]
        await present(
            query.message,
            with_region_flavor(
                Screen("\n".join(lines), "region.altos", InlineKeyboardMarkup(inline_keyboard=keyboard)),
                "altos",
            ),
            images,
            edit=True,
        )

    @router.callback_query(
        F.data.in_({"world:map:region:confins", "world:map:region:confins:fromlocal"})
    )
    async def map_region_confins(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message) or altos_missions is None:
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view, _p2_view, _p3_view, _p4_view = await map_state(
            query.from_user.id
        )
        map_keys = {
            CONFINS_MARCHA_LABEL: "confins_marcha",
            CONFINS_ULTIMO_REFUGIO_LABEL: "confins_ultimo_refugio",
            CONFINS_ESTRADAS_AUSENTES_LABEL: "confins_estradas_ausentes",
            CONFINS_FRATURAS_LIMIAR_LABEL: "confins_fraturas_limiar",
            CONFINS_NO_CENTRAL_LABEL: "confins_no_central",
            CONFINS_CAMARA_REGENCIA_LABEL: "confins_camara_regencia",
        }
        known_locations = set(known)
        ordered = tuple((name, map_keys.get(name)) for name in CONFINS_LOCATION_CATALOG)
        if not any(name in known_locations for name, _key in ordered):
            await restore_context(query)
            return
        lines = [f"🌫️ {CONFINS_REGION_LABEL} · Nv. 51–60", ""]
        buttons = []
        for index, (name, key) in enumerate(ordered, start=1):
            route_open = bool(road_view is not None and name in road_view.route_destinations)
            brazier_open = bool(
                road_view is not None
                and any(destination == name for _id, _label, destination in road_view.brazier_destinations)
            )
            known_here = name in known_locations
            state = (
                "Local Atual"
                if name == current
                else "Acessível"
                if route_open or brazier_open
                else "Conhecido"
                if known_here
                else "Bloqueado"
            )
            icon = (
                "🏚️" if name == CONFINS_ULTIMO_REFUGIO_LABEL else
                "🧭" if name == CONFINS_ESTRADAS_AUSENTES_LABEL else "🌫️"
            )
            lines.append(f"{index} {icon} {name} · {state}")
            if key is not None and (known_here or route_open or brazier_open):
                buttons.append(
                    InlineKeyboardButton(
                        text=str(index),
                        callback_data=f"world:map:local:{key}{':fromlocal' if from_local else ''}",
                    )
                )
        keyboard = ([buttons] if buttons else []) + [
            [InlineKeyboardButton(text="← Mapa", callback_data=map_callback)]
        ]
        await present(
            query.message,
            with_region_flavor(
                Screen("\n".join(lines), "region.confins", InlineKeyboardMarkup(inline_keyboard=keyboard)),
                "confins",
            ),
            images,
            edit=True,
        )

    TDO_LOCATIONS = frozenset((ROAD, *HUB_LOCATION_LABELS))

    async def tdo_map_local(actor: int, key: str, *, from_local: bool) -> Screen | None:
        """Local das Terras do Ocaso no Mapa (Contrato Mestre §15): só descrição e Voltar.

        Fora das Terras do Ocaso o detalhe anterior continua, porque é por ele que o
        deslocamento regional de volta às Terras do Ocaso acontece.
        """
        if key not in TDO_MAP_LOCALS:
            return None
        known, current, *_ = await map_state(actor)
        if current not in TDO_LOCATIONS or TDO_MAP_LOCALS[key][0] not in known:
            return None
        p6_view = await p6.resume(actor) if p6 is not None else None
        return render_tdo_map_local(
            key,
            p6_completed=p6_view is not None and p6_view.status == "completed",
            from_local=from_local,
        )

    @router.callback_query(F.data.startswith("world:map:local:"))
    async def map_local(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        parts = (query.data or "").split(":")
        if len(parts) not in {4, 5} or (len(parts) == 5 and parts[4] != "fromlocal"):
            await restore_context(query)
            return
        screen = await tdo_map_local(query.from_user.id, parts[3], from_local=len(parts) == 5)
        if screen is None:
            screen = await map_local_detail(
                query.from_user.id,
                parts[3],
                from_local=len(parts) == 5,
            )
        if screen is None:
            await restore_context(query)
            return
        await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("world:travel:to:"))
    async def map_travel_to(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        parts = (query.data or "").removeprefix("world:travel:to:").split(":")
        if len(parts) not in {1, 2} or (len(parts) == 2 and parts[1] != "fromlocal"):
            await restore_context(query)
            return
        key = parts[0]
        from_local = len(parts) == 2
        names = {
            "road": ROAD,
            "refuge": REFUGE,
            "charneca": CHARNECA,
            "bosque": BOSQUE,
            "ruinas": RUINS,
            "vde_garganta": VDE_GARGANTA,
            "vde_vigilia": VDE_VIGILIA,
            "vde_mata": VDE_MATA,
            "vde_baixios": VDE_BAIXIOS,
            "vde_claustro": VDE_CLAUSTRO,
            "nareth_campinas": NARETH_CAMPINAS,
            "nareth_posto": NARETH_POSTO,
            "nareth_canais": NARETH_CANAIS,
            "nareth_campos": NARETH_CAMPOS,
            "nareth_observatorio": NARETH_OBSERVATORIO,
            "nareth_camara": NARETH_CAMARA,
            "varzeas_diques": VARZEAS_DIQUES,
            "varzeas_porto": VARZEAS_PORTO,
            "varzeas_brejos": VARZEAS_BREJOS,
            "varzeas_hortos": VARZEAS_HORTOS,
            "varzeas_galerias": VARZEAS_GALERIAS,
            "varzeas_camara": VARZEAS_CAMARA,
            "altos_escarpa": ALTOS_ESCARPA_LABEL,
            "altos_abrigo": ALTOS_ABRIGO_LABEL,
            "altos_pontes": ALTOS_PONTES_LABEL,
            "altos_pedreiras": ALTOS_PEDREIRAS_LABEL,
            "altos_bastilha": ALTOS_BASTILHA_LABEL,
            "altos_coracao": ALTOS_CORACAO_LABEL,
            "confins_marcha": CONFINS_MARCHA_LABEL,
            "confins_ultimo_refugio": CONFINS_ULTIMO_REFUGIO_LABEL,
            "confins_estradas_ausentes": CONFINS_ESTRADAS_AUSENTES_LABEL,
            "confins_fraturas_limiar": CONFINS_FRATURAS_LIMIAR_LABEL,
            "confins_no_central": CONFINS_NO_CENTRAL_LABEL,
            "confins_camara_regencia": CONFINS_CAMARA_REGENCIA_LABEL,
        }
        destination = names.get(key)
        if destination is None:
            await restore_context(query)
            return
        known, _current, road_view, p2_view, p3_view, p4_view = await map_state(
            query.from_user.id
        )
        brazier_id = next(
            (
                brazier_id
                for brazier_id, _label, location in (
                    road_view.brazier_destinations if road_view is not None else ()
                )
                if location == destination
            ),
            None,
        )
        travel_allowed = (
            destination in known
            and road_view is not None
            and road_view.brazier_id is not None
            and brazier_id is not None
            and (p2_view is None or p2_view.status != "active")
            and (p3_view is None or p3_view.status != "active")
            and (p4_view is None or p4_view.status != "active")
        )
        if not travel_allowed:
            screen = await map_local_detail(
                query.from_user.id, key, from_local=from_local
            )
            if screen is not None:
                await present(query.message, screen, images, edit=True)
            else:
                await restore_context(query)
            return
        view = await road.travel_brazier(query.from_user.id, brazier_id)
        if view is not None:
            if view.location in {
                ALTOS_ESCARPA_LABEL, ALTOS_ABRIGO_LABEL, ALTOS_PONTES_LABEL,
                ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, ALTOS_CORACAO_LABEL,
                CONFINS_MARCHA_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL,
                CONFINS_ESTRADAS_AUSENTES_LABEL,
            }:
                if altos_missions is not None:
                    await altos_missions.on_location(query.from_user.id)
                if await resume_altos(query.message, query.from_user.id, edit=True):
                    return
            local_screen = await current_local_screen(query.from_user.id, view)
            await present(query.message, local_screen or render_road(view), images, edit=True)
            return
        screen = await map_local_detail(query.from_user.id, key, from_local=from_local)
        if screen is not None:
            await present(query.message, screen, images, edit=True)
        else:
            await restore_context(query)
    @router.callback_query(F.data.in_({"world:travel", "world:travel:fromlocal"}))
    async def world_travel(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        from_local = (query.data or "").endswith(":fromlocal")
        _, current, road_view, _, _, _ = await map_state(query.from_user.id)
        if road_view is None or road_view.location != current or not road_view.brazier_id:
            return
        lines = [
            "🔥 Travessia dos Braseiros",
            "",
            f"🔥 Atual · {road_view.brazier_label}",
        ]
        keyboard = []
        if road_view.brazier_destinations:
            lines.extend(["", "🗺️ Destinos"])
            for index, (brazier_id, label, location) in enumerate(road_view.brazier_destinations, start=1):
                lines.extend(["", f"{index} 🔥 {label} · {location}"])
                brazier_key = brazier_id
                for prefix in ("bonfire.altos.", "varzeas.brazier.", "nareth.brazier.", "vde.brazier.", "tdo.brazier."):
                    if brazier_key.startswith(prefix):
                        brazier_key = brazier_key.removeprefix(prefix)
                        break
                keyboard.append([InlineKeyboardButton(text=str(index), callback_data=f"road:travel:brazier:{brazier_key}")])
        current_key = {
            ROAD: "road", REFUGE: "refuge", CHARNECA: "charneca", BOSQUE: "bosque", RUINS: "ruinas",
            VARZEAS_DIQUES: "varzeas_diques", VARZEAS_PORTO: "varzeas_porto",
            VARZEAS_BREJOS: "varzeas_brejos",
            ALTOS_ESCARPA_LABEL: "altos_escarpa",
            ALTOS_ABRIGO_LABEL: "altos_abrigo",
            ALTOS_PONTES_LABEL: "altos_pontes",
            ALTOS_PEDREIRAS_LABEL: "altos_pedreiras",
            ALTOS_BASTILHA_LABEL: "altos_bastilha",
            ALTOS_CORACAO_LABEL: "altos_coracao",
            CONFINS_MARCHA_LABEL: "confins_marcha",
            CONFINS_ULTIMO_REFUGIO_LABEL: "confins_ultimo_refugio",
            CONFINS_ESTRADAS_AUSENTES_LABEL: "confins_estradas_ausentes",
            CONFINS_FRATURAS_LIMIAR_LABEL: "confins_fraturas_limiar",
            CONFINS_NO_CENTRAL_LABEL: "confins_no_central",
            CONFINS_CAMARA_REGENCIA_LABEL: "confins_camara_regencia",
        }.get(current)
        back_callback = (
            "world:local"
            if from_local
            else f"world:map:local:{current_key}"
            if current_key
            else "world:map:region:tdo"
        )
        keyboard.append([InlineKeyboardButton(text=f"← {current}", callback_data=back_callback)])
        await present(
            query.message,
            Screen(
                "\n".join(lines),
                "map",
                InlineKeyboardMarkup(inline_keyboard=keyboard),
            ),
            images,
            edit=True,
        )

    @router.callback_query(F.data == "menu:back")
    async def back(query: CallbackQuery):
        if road is not None and isinstance(query.message, Message):
            road_view = await road.resume(query.from_user.id)
            if road_view is not None and road_view.kind == "invalid_location":
                await query.answer()
                await present(
                    query.message,
                    render_invalid_location_menu(),
                    images,
                    edit=True,
                )
                return
        if await open_region_home(query):
            return
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        await show_menu(query)

    return router
