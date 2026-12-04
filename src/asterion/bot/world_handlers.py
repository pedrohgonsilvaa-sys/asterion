# ruff: noqa: E501
from uuid import UUID

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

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
    CHARNECA,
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
from asterion.application.tdo_explore import TdoExploreService
from asterion.application.warehouse import WarehouseRejected, WarehouseService
from asterion.application.world import WorldService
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
from asterion.bot.refuge_hud import RefugeHudLoader
from asterion.bot.refuge_ui import (
    REFUGE_BRAZIER_ID,
    render_alda,
    render_darian,
    render_oren,
    render_refuge_brazier,
    render_refuge_local,
    render_sila,
    render_vael,
)
from asterion.bot.road_ui import (
    render_current_local,
    render_invalid_location_menu,
    render_road,
)
from asterion.bot.tdo_hub_ui import render_explore_result
from asterion.bot.world_ui import (
    CLASS_EMOJI,
    render_adventure,
    render_campaign,
    render_legacy,
    render_refuge_dashboard,
    render_world,
)
from asterion.domain.tdo_hub import HUB_LOCATION_LABELS
from asterion.domain.weapon_proficiency import ProficiencyFamily

# Sorteio uniforme do Local das Caçadas (decisão do autor, 2026-11-24).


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


_FREE_NAVIGATION = frozenset(
    {"menu:back", "world:adventure", "world:local", "refuge:local", "dungeon:known"}
)


def _is_free_navigation(data: str | None) -> bool:
    """Navegação que não é bloqueada por resultado de Desbravar pendente.

    O resultado fica na tela de Desbravar até ser confirmado ali.
    """
    if not data:
        return False
    return data in _FREE_NAVIGATION or data.startswith(("world:map", "refuge:"))


def _callback_page(data: str | None) -> int:
    token = (data or "").rsplit(":", 1)[-1]
    return int(token) if token.isdecimal() else 0




def world_router(
    service: WorldService,
    images: dict[str, str],
    road: RoadService | None = None,
    inventory: InventoryService | None = None,
    consumables: ConsumableService | None = None,
    prologue: PrologueService | None = None,
    class_trials: ClassTrialService | None = None,
    dungeons: DungeonService | None = None,
    legacy: LegacyService | None = None,
    warehouse: WarehouseService | None = None,
    discard: DiscardService | None = None,
    community_url: str | None = None,
    chronicle_activities: ChronicleActivityService | None = None,
    chronicle_encounters: ChronicleEncounterService | None = None,
    tdo_explore: TdoExploreService | None = None,
    refuge_hud: RefugeHudLoader | None = None,
    guilds: GuildService | None = None,
    trainers: tuple | None = None,
) -> Router:
    router = Router(name="world")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")

    async def trainings_done(actor: int) -> tuple[frozenset[str], bool]:
        """Categorias de Darian já esgotadas (armas, armaduras, escudos) e se as três estão prontas.

        ``trainers`` é (WeaponTrainerService, ArmorTrainerService). Escudo só conta se a Classe
        pode aprendê-lo; sem ele na lista, não entra na conta.
        """
        if trainers is None:
            return frozenset(), False
        weapon_service, armor_service = trainers
        weapon_view = await weapon_service.view(actor)
        armor_view = await armor_service.view(actor)
        if weapon_view is None or armor_view is None:
            return frozenset(), False
        weapons = [e for e in weapon_view.entries if e.family != ProficiencyFamily.SHIELD]
        shields = [e for e in weapon_view.entries if e.family == ProficiencyFamily.SHIELD]
        done: set[str] = set()
        if weapons and all(e.owned for e in weapons):
            done.add("weapons")
        if armor_view.entries and all(e.owned for e in armor_view.entries):
            done.add("armor")
        if shields and all(e.owned for e in shields):
            done.add("shield")
        all_done = {"weapons", "armor"} <= done and (not shields or "shield" in done)
        return frozenset(done), all_done

    async def refuge_home(actor: int, view=None, *, navigation_only: bool = False) -> Screen | None:
        view = view or await service.resume(actor)
        if view is None or view.region != "Terras do Ocaso":
            return None
        # navigation_only: mostra a tela do Refúgio sem exigir nem alterar o Local.
        if view.location != REFUGE and not navigation_only:
            return None
        road_view = await road.resume(actor) if road is not None else None
        routes = road_view.route_destinations if road_view is not None else ()
        remaining = await tdo_explore.remaining(actor) if tdo_explore is not None else None
        dungeon_view = await dungeons.known(actor) if dungeons is not None else None
        return render_refuge_dashboard(
            view,
            route_destinations=routes,
            explore_remaining=len(remaining) if remaining is not None else None,
            can_hunt=bool(routes),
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
        return False

    async def show(message: Message):
        dungeon_view = await dungeons.resume(message.from_user.id) if dungeons and message.from_user else None
        if dungeon_view is not None:
            await present(message, render_dungeons(dungeon_view), images)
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
        if message.from_user and await resume_altos(message, message.from_user.id):
            return
        road_view = await road.resume(message.from_user.id) if road and message.from_user else None
        if road_view is not None:
            refuge_screen = await refuge_home(message.from_user.id)
            if refuge_screen is not None:
                await present(message, refuge_screen, images)
                return
            local_screen = await current_local_screen(message.from_user.id, road_view)
            await present(message, local_screen or render_road(road_view), images)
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
        road_view = await road.resume(query.from_user.id) if road else None
        if (
            road_view is not None
            and isinstance(query.message, Message)
            and (
                road_view.kind
                in {"combat", "hunt_queue", "hunt_defeat", "hunt_victory"}
                or road_view.kind.startswith("round_")
            )
        ):
            await present(query.message, render_road(road_view), images, edit=True)
            return
        screen = await resume_world_or_prologue(query.from_user.id)
        if screen is not None and isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def s2_combat_foreground(query: CallbackQuery) -> bool:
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
        elif len(parts) == 4 and parts[:3] == ["tdo", "explore", "ack"]:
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
        road_view = await road.resume(query.from_user.id) if road else None
        if road_view is not None and road_view.kind == "invalid_location":
            if isinstance(query.message, Message):
                await present(query.message, render_road(road_view), images, edit=True)
            return True
        if road_view is not None and road_view.kind == "hunt_queue":
            if isinstance(query.message, Message):
                await present(query.message, render_road(road_view), images, edit=True)
            return True
        if (
            road_view is not None
            and road_view.kind == "exploration"
            and not _is_free_navigation(query.data)
        ):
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
        return False

    async def restore_context(query: CallbackQuery):
        if not isinstance(query.message, Message):
            return
        road_view = await road.resume(query.from_user.id) if road is not None else None
        if road_view is not None and (
            road_view.kind == "invalid_location"
            or road_view.kind in {"combat", "exploration", "hunt_victory", "hunt_defeat"}
            or road_view.kind.startswith("round_")
        ):
            await present(query.message, render_road(road_view), images, edit=True)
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

                screen = render_prologue_ending(seed=query.from_user.id)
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
        # Descansar da tela de Derrota: o resultado pendente não bloqueia o botão;
        # o descanso o confirma e leva o personagem à ⚔️ Aventura.
        pending = await road.resume(query.from_user.id) if road is not None else None
        from_defeat = pending is not None and pending.kind in {"exploration", "hunt_defeat"} and bool(
            pending.recovery_brazier
        )
        if not from_defeat and await foreground(query):
            await query.answer()
            return
        brazier_id = (query.data or "").removeprefix("world:rest:")
        view = (
            await road.rest(
                query.from_user.id,
                expected_brazier_id=brazier_id,
                acknowledge_defeat=from_defeat,
            )
            if road is not None
            else None
        )
        if view is not None and isinstance(query.message, Message):
            await query.answer()
            if from_defeat and view.location in HUB_LOCATION_LABELS:
                await present(
                    query.message,
                    render_adventure(region_key_of(view.location)),
                    images,
                    edit=True,
                )
                return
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

    async def return_to_refuge(query: CallbackQuery):
        """Move o personagem de um Local das Terras do Ocaso para o Refúgio (hub)."""
        if road is None or not isinstance(query.message, Message):
            return None
        actor = query.from_user.id
        current = await acknowledged_road_view(actor)
        if current is None or current.location not in HUB_LOCATION_LABELS:
            return None
        if current.location != REFUGE:
            moved = await road.travel_route(actor, REFUGE)
            if moved is None or moved.location != REFUGE:
                return None
        return await refuge_world_view(query)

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
                                       "refuge:alda", "refuge:oren",
                                       "refuge:sila", "refuge:vael"}))
    async def refuge_local(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        view = await refuge_world_view(query)
        if view is None and query.data == "refuge:local":
            # ⚔️ Aventura → 🌒 Refúgio do Ocaso: depois de um Desbravar o personagem fica
            # no Local sorteado. O Refúgio é o hub (TDO v1.0.18 §33.1, volta custa 0):
            # confirma os resultados pendentes, leva o personagem ao Refúgio e abre o hub.
            # Nunca cai na tela antiga de Local (``Local Atual · Charneca da Fuligem``).
            view = await return_to_refuge(query)
        if view is None:
            await restore_context(query)
            return
        data = query.data
        if data == "refuge:brazier":
            screen = await refuge_brazier_screen(query.from_user.id, view)
        elif data == "refuge:darian":
            done, all_done = await trainings_done(query.from_user.id)
            screen = render_darian(done, all_done)
        elif data == "refuge:alda":
            screen = render_alda()
        elif data == "refuge:oren":
            screen = render_oren()
        elif data == "refuge:sila":
            screen = render_sila()
        elif data == "refuge:vael":
            screen = render_vael()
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
        """⚔️ Desbravar em um clique, direto no hub (decisão do autor 2026-12-02).

        O personagem não muda de Local: o evento (luta, NPC ou descoberta) sai das
        listas dos Locais da Região do hub.
        """
        if await foreground(query):
            await query.answer()
            return
        if road is None or not isinstance(query.message, Message):
            await query.answer()
            return
        actor = query.from_user.id
        view = await acknowledged_road_view(actor)
        if view is None or view.location not in HUB_LOCATION_LABELS:
            await query.answer()
            await restore_context(query)
            return
        # Decisão do autor 2026-12-02: sem navegar. O Desbravar acontece no próprio hub,
        # com as listas de criaturas e eventos dos Locais da Região.
        event = await road.explore(actor)
        if event is not None and event.kind == "explore_throttle":
            # 33.2 item 1 / UI 66.2: anti-spam de 3 s, recusado sem efeito.
            await query.answer("Aguarde um instante.")
            await present(query.message, render_road(view), images, edit=True)
            return
        if event is None:
            # Diagnóstico: sem evento, mostra o motivo em vez de só a tela do Local.
            reason = await road.explore_diagnosis(actor)
            await query.answer(reason[:190], show_alert=True)
            await present(query.message, render_road(view), images, edit=True)
            return
        await query.answer()
        await present(query.message, render_road(event or view), images, edit=True)

    @router.callback_query(F.data.regexp(r"^tdo:explore:ack:[0-9a-fA-F]{32}$"))
    async def tdo_explore_after_combat(query: CallbackQuery):
        """[← Aventura] da vitória ou derrota de luta do Desbravar (decisão 2026-11-29).

        Confirma o resultado e abre o menu ⛰️ Aventura.
        """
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
            # Clique repetido ou antigo: sem atividade pendente, volta à Aventura (nunca
            # a Local Atual); havendo combate ou resultado novo, mostra esse contexto.
            pending = current is not None and (
                current.kind in {"invalid_location", "combat", "exploration", "hunt_victory", "hunt_defeat"}
                or current.kind.startswith("round_")
            )
            if pending or current is None or current.location not in HUB_LOCATION_LABELS:
                await restore_context(query)
                return
            await present(
                query.message,
                render_adventure(region_key_of(current.location)),
                images,
                edit=True,
            )
            return
        view = await road.acknowledge_result(query.from_user.id, attempt_id)
        if view is None or view.location not in HUB_LOCATION_LABELS:
            await restore_context(query)
            return
        await present(
            query.message,
            render_adventure(region_key_of(view.location)),
            images,
            edit=True,
        )

    @router.callback_query(F.data == "tdo:explore:back")
    async def tdo_explore_back(query: CallbackQuery):
        """↩️ Retornar do molde de resultado do Desbravar (Vitória, Derrota e Descoberta).

        Confirma os resultados pendentes e abre a ⚔️ Aventura; com combate ou outro
        contexto ativo, mostra esse contexto.
        """
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if road is None or not isinstance(query.message, Message):
            return
        view = await acknowledged_road_view(query.from_user.id)
        if (
            view is None
            or view.location not in HUB_LOCATION_LABELS
            or view.kind in {"combat", "hunt_victory", "hunt_defeat", "exploration"}
            or view.kind.startswith("round_")
        ):
            await restore_context(query)
            return
        await present(
            query.message,
            render_adventure(region_key_of(view.location)),
            images,
            edit=True,
        )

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

    async def acknowledged_road_view(actor: int):
        """Confirma os resultados pendentes (Caçada e/ou Desbravar), como ``road:local`` já faz.

        Uma luta do Desbravar deixa dois resultados a confirmar (o da luta e o da tentativa);
        cada confirmação pode revelar o próximo, então confirma em sequência.
        """
        view = await road.resume(actor)
        for _ in range(4):
            if view is None:
                break
            if view.kind == "hunt_defeat":
                view = await road.acknowledge_defeat(actor)
            elif view.kind == "hunt_victory":
                view = await road.acknowledge_result(actor)
            elif view.kind == "exploration" and view.attempt_id is not None:
                view = await road.acknowledge_result(actor, view.attempt_id)
            else:
                break
        return view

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

    # Último filtro (e página) que o jogador escolheu: o Retornar do detalhe de um
    # item volta para ele, e não para a categoria do item.
    inventory_filter: dict[int, tuple[str, int]] = {}

    @router.callback_query(F.data == "inventory:root")
    async def inventory_root(query: CallbackQuery):
        warehouse_from_refuge.discard(query.from_user.id)
        inventory_filter[query.from_user.id] = ("all", 0)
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
        page = _callback_page(query.data)
        inventory_filter[query.from_user.id] = (category, page)
        view = await inventory.category(query.from_user.id, category)
        if view is not None:
            screen = render_inventory(view, page)
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data == "inventory:back")
    async def inventory_back(query: CallbackQuery):
        """Retornar do detalhe de um item: volta ao filtro escolhido pelo jogador."""
        warehouse_from_refuge.discard(query.from_user.id)
        await query.answer()
        if inventory is None or not isinstance(query.message, Message):
            return
        category, page = inventory_filter.get(query.from_user.id, ("all", 0))
        view = await inventory.category(query.from_user.id, category)
        if view is not None:
            await present(query.message, render_inventory(view, page), images, edit=True)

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
            maximum = view.max_vigor if view is not None else value
            await query.answer(f"Vigor recuperado · {value}/{maximum}.")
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
                if await resume_altos(query.message, query.from_user.id, edit=True):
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
            _, current, _ = await map_state(query.from_user.id)
            await present(
                query.message,
                render_campaign(current),
                images,
                edit=True,
            )

    @router.callback_query(F.data == "adv:hub")
    async def adventure_hub(query: CallbackQuery):
        # Decisão do autor 2026-11-26 §3–§4: ⛰️ Aventura é entrada do Menu Principal e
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

    @router.callback_query(F.data == "world:oren")
    async def oren_npc(query: CallbackQuery):
        if await foreground(query):
            await query.answer()
            return
        await query.answer()
        if not isinstance(query.message, Message):
            return
        screen = Screen(
            "✒️ Oren, o Cronista das Cinzas\nRefúgio do Ocaso · Terras do Ocaso\n\n"
            "Não há uma missão disponível para conversar no momento.",
            "oren_cal",
            InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="← Local Atual", callback_data="world:local")]
                ]
            ),
        )
        await present(query.message, screen, images, edit=True)

    async def map_state(actor: int):
        known: set[str] = set()
        if road is not None:
            # v1.0.18: Locais descobertos por Explorar (LocationDiscovery) aparecem no mapa.
            known.update(
                label for label in await road.tdo_known_locations(actor) if label != ROAD
            )
        if road is not None:
            # Decisão do autor 2026-11-29 (Entrega 3): a Passagem achada no Desbravar
            # libera a Região seguinte no Mapa, somada à liberação pela história.
            known.update(await road.passage_known_locations(actor))
        current = None
        road_view = None
        if road is not None:
            road_view = await road.resume(actor)
            if road_view is not None:
                current = getattr(road_view, "recovery_location", None) or road_view.location
        if current is None:
            world_view = await service.resume(actor)
            if world_view is not None:
                current = world_view.location
        return known, current, road_view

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
        if view.location in {ROAD, CHARNECA, BOSQUE, RUINS, VDE_GARGANTA, VDE_MATA, VDE_BAIXIOS, VDE_CLAUSTRO, NARETH_CAMPINAS, VARZEAS_DIQUES, VARZEAS_BREJOS, VARZEAS_HORTOS, VARZEAS_GALERIAS, ALTOS_ESCARPA_LABEL, ALTOS_PONTES_LABEL, ALTOS_PEDREIRAS_LABEL, ALTOS_BASTILHA_LABEL, CONFINS_MARCHA_LABEL, VDE_VIGILIA, NARETH_POSTO, VARZEAS_PORTO, ALTOS_ABRIGO_LABEL, CONFINS_ULTIMO_REFUGIO_LABEL} and view.explore_enabled:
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
            CHARNECA: ("dungeon.tdo.cripta_ocaso", "dungeon:m:c"),
            RUINS: ("dungeon.tdo.galerias_vigia", "dungeon:m:g"),
            VDE_CLAUSTRO: ("dungeon.vde.santuario_no_antigo", "dungeon:m:s"),
            NARETH_CANAIS: (
                "dungeon.nareth.galerias_meridiano",
                "dungeon:m:n",
            ),
            NARETH_OBSERVATORIO: (
                "dungeon.nareth.observatorio_afundado",
                "dungeon:m:o",
            ),
            CONFINS_ESTRADAS_AUSENTES_LABEL: (
                "dungeon.confins.arquivo_retorno",
                "dungeon:m:a",
            ),
            CONFINS_NO_CENTRAL_LABEL: (
                "dungeon.confins.camara_contradicoes",
                "dungeon:m:v",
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
            explore_remaining=explore_remaining,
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
        _, current, road_view = await map_state(query.from_user.id)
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
        known, current, road_view = await map_state(actor)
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
            lines.extend(["", "Sem Desbravar ou Braseiro. Volta ao Refúgio."])
        elif key == "nareth_camara":
            lines.extend(["", "Local de clímax · Acesso aberto pela Campanha."])
        elif key == "varzeas_camara":
            lines.extend(["", "Local de clímax · Acesso aberto pela Campanha. Sem Desbravar ou Braseiro permanente."])

        fast_travel_allowed = True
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
        known, current, _road_view = await map_state(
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

    # A chegada preferida em cada Região (abrigo/hub) fica em MAP_REGION_HUBS
    # (application/road.py), dentro de travel_map_region.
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
        known, current, road_view = await map_state(
            query.from_user.id
        )
        if current is not None and region_key_of(current) == key:
            await query.answer()
            return
        blocked = False
        # Decisão do autor 2026-11-29: o Mapa teleporta para qualquer Região liberada
        # (história ou Passagem), inclusive saindo das Terras do Ocaso.
        view = None if blocked else await road.travel_map_region(query.from_user.id, key)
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
        if not isinstance(query.message, Message):
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view = await map_state(query.from_user.id)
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
        if not isinstance(query.message, Message):
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view = await map_state(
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
        if not isinstance(query.message, Message):
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view = await map_state(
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
        if not isinstance(query.message, Message):
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view = await map_state(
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
        if not isinstance(query.message, Message):
            return
        from_local = (query.data or "").endswith(":fromlocal")
        map_callback = "world:map:fromlocal" if from_local else "world:map"
        known, current, road_view = await map_state(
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
        return render_tdo_map_local(
            key,
            p6_completed=False,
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
        known, _current, road_view = await map_state(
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
        _, current, road_view = await map_state(query.from_user.id)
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
