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
from asterion.application.recipe_items import RecipeLearnError, learn_recipe
from asterion.application.road import (
    ALTOS_ABRIGO_LABEL,
    ALTOS_BASTILHA_LABEL,
    ALTOS_CORACAO_LABEL,
    ALTOS_ESCARPA_LABEL,
    ALTOS_PEDREIRAS_LABEL,
    ALTOS_PONTES_LABEL,
    ALTOS_REGION_LABEL,
    BOSQUE,
    CHARNECA,
    CONFINS_CAMARA_REGENCIA_LABEL,
    CONFINS_ESTRADAS_AUSENTES_LABEL,
    CONFINS_FRATURAS_LIMIAR_LABEL,
    CONFINS_MARCHA_LABEL,
    CONFINS_NO_CENTRAL_LABEL,
    CONFINS_REGION_LABEL,
    CONFINS_ULTIMO_REFUGIO_LABEL,
    NARETH_CAMPINAS,
    NARETH_POSTO,
    NARETH_REGION,
    REFUGE,
    ROAD,
    RUINS,
    VARZEAS_BREJOS,
    VARZEAS_DIQUES,
    VARZEAS_PORTO,
    VARZEAS_REGION,
    VDE_GARGANTA,
    VDE_VIGILIA,
    RoadService,
    region_key_of,
)
from asterion.application.story import StoryService
from asterion.application.story import is_enabled as story_enabled
from asterion.application.tdo_explore import TdoExploreService
from asterion.application.warehouse import WarehouseRejected, WarehouseService
from asterion.application.world import WorldService
from asterion.bot.benefits_ui import community_invite_text, community_keyboard
from asterion.bot.class_trial_ui import render_class_trial_view
from asterion.bot.combat_ui import render_combat
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.dungeon_ui import render_dungeons
from asterion.bot.inventory_ui import (
    material_source,
    render_discard_confirm,
    render_inventory,
    render_material_detail,
    render_rune_detail,
)
from asterion.bot.legacy_ui import ascension_block_message
from asterion.bot.map_ui import MAP_GO_PREFIX
from asterion.bot.map_ui import render_map as render_map_screen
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
    is_brazier_result,
    render_brazier_rested,
    render_invalid_location_menu,
    render_road,
)
from asterion.bot.story_ui import render_story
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


REST_FULL_HP_NOTICE = "Você já está com a vida cheia. Não há o que descansar agora."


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
    story: StoryService | None = None,
) -> Router:
    router = Router(name="world")
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")

    async def adventure_menu(actor: int, region_key: str | None) -> Screen:
        """⛰️ Aventura, com o botão fixo do covil da história se ele já foi achado."""
        lair = await story.lair_button(actor) if story is not None else None
        return render_adventure(region_key, lair, diary=story is not None and story_enabled())

    async def trainings_done(actor: int) -> tuple[frozenset[str], bool, bool]:
        """Categorias de Darian já esgotadas (armas, armaduras, escudos), se as três estão
        prontas, e se a Classe pode aprender escudo (botão de Escudos no menu).

        ``trainers`` é (WeaponTrainerService, ArmorTrainerService). Escudo só conta se a Classe
        pode aprendê-lo; sem ele na lista, não entra na conta nem no menu.
        """
        if trainers is None:
            return frozenset(), False, True
        weapon_service, armor_service = trainers
        weapon_view = await weapon_service.view(actor)
        armor_view = await armor_service.view(actor)
        if weapon_view is None or armor_view is None:
            return frozenset(), False, True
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
        return frozenset(done), all_done, bool(shields)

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
        if road_view is not None and road_view.kind in {
            "exploration",
            "hunt_victory",
            "hunt_defeat",
        }:
            # /menu com um resultado encerrado (Vitória, Derrota, evento) abre o menu, como
            # o /start; o resultado continua pendente nos botões da própria tela.
            road_view = None
            screen = await resume_world_or_prologue(message.from_user.id)
            if screen:
                await present(message, screen, images)
                return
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
        current = pending if pending is not None else (
            await road.resume(query.from_user.id) if road is not None else None
        )
        if current is not None and current.max_hp and current.hp >= current.max_hp:
            await query.answer(REST_FULL_HP_NOTICE, show_alert=True)
            return
        rested_at_found_brazier = (
            not from_defeat
            and pending is not None
            and pending.kind == "exploration"
            and is_brazier_result(pending)
        )
        if not from_defeat and pending is not None and pending.kind in {
            "exploration",
            "hunt_victory",
        }:
            # Descansar na tela de resultado (ex.: Braseiro achado no Desbravar): o resultado
            # pendente é confirmado antes, senão a Região não volta a ser a do Braseiro.
            await acknowledged_road_view(query.from_user.id)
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
            if rested_at_found_brazier:
                # Braseiro achado no Desbravar: fica na tela do Braseiro, com o texto de descanso.
                await present(
                    query.message,
                    render_brazier_rested(brazier_id, view),
                    images,
                    edit=True,
                )
                return
            if from_defeat and view.location in HUB_LOCATION_LABELS:
                await present(
                    query.message,
                    await adventure_menu(query.from_user.id, region_key_of(view.location)),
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
            done, all_done, shield = await trainings_done(query.from_user.id)
            screen = render_darian(done, all_done, shield=shield)
        elif data == "refuge:alda":
            mission = await story.mission_button(query.from_user.id) if story else None
            screen = render_alda(mission)
        elif data == "refuge:oren":
            screen = render_oren(diary=story is not None and story_enabled())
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
        current = await road.resume(query.from_user.id) if road is not None else None
        if current is not None and current.max_hp and current.hp >= current.max_hp:
            await query.answer(REST_FULL_HP_NOTICE, show_alert=True)
            await refresh_refuge_brazier(query)
            return
        if road is not None:
            # Um resultado do Desbravar sem confirmar faria o ``rest`` curar e ainda assim
            # responder que o descanso não está disponível.
            await acknowledged_road_view(query.from_user.id)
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
            await refresh_refuge_brazier(query)
            return
        await query.answer()
        await refresh_refuge_brazier(query, recovered=True)

    async def refresh_refuge_brazier(query: CallbackQuery, *, recovered: bool = False):
        """Redesenha o Braseiro do Refúgio com o HP atual, mesmo depois de um alerta."""
        view = await refuge_world_view(query)
        if view is not None:
            screen = await refuge_brazier_screen(query.from_user.id, view, recovered=recovered)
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
        # História em 6 atos: a cena parada ou achada agora é o resultado deste Desbravar.
        scene = await story.desbravar(actor) if story is not None else None
        if scene is not None:
            await query.answer()
            await present(query.message, render_story(scene), images, edit=True)
            return
        # Decisão do autor 2026-12-02: sem navegar. O Desbravar acontece no próprio hub,
        # com as listas de criaturas e eventos dos Locais da Região.
        event = await road.explore(actor)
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
                await adventure_menu(query.from_user.id, region_key_of(current.location)),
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
            await adventure_menu(query.from_user.id, region_key_of(view.location)),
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
            await adventure_menu(query.from_user.id, region_key_of(view.location)),
            images,
            edit=True,
        )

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
        # Runas, Encantamentos e Receitas moram na mesma pilha, mas em seções diferentes.
        view = await inventory.category(query.from_user.id, "all")
        if view is None:
            return
        entry = next(
            (
                item
                for item in view.entries
                if item.kind == "rune" and material_source(item) == source
            ),
            None,
        )
        screen = render_rune_detail(entry) if entry is not None else render_inventory(view)
        await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("inventory:learn:"))
    async def inventory_learn(query: CallbackQuery):
        """Usa o item "Receita: X": aprende a Receita e o item some (v1.4)."""
        if inventory is None or not isinstance(query.message, Message):
            await query.answer()
            return
        source = (query.data or "").removeprefix("inventory:learn:")
        try:
            name = await learn_recipe(
                inventory.sessions, inventory.server_id, query.from_user.id, UUID(source)
            )
            await query.answer(f"Receita aprendida: {name}.", show_alert=True)
        except (RecipeLearnError, ValueError) as exc:
            code = getattr(exc, "code", "item_missing")
            text = {
                "already_known": "Você já conhece esta Receita.",
                "item_missing": "Este item não está mais na sua bolsa.",
            }.get(code, "Não foi possível aprender agora.")
            await query.answer(text, show_alert=True)
        view = await inventory.category(query.from_user.id, "recipes")
        if view is not None:
            await present(query.message, render_inventory(view), images, edit=True)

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

    async def _deposit_now(query: CallbackQuery, view) -> None:
        """Guardar não tem confirmação: a prévia do depósito já é gravada na hora."""
        actor = query.from_user.id
        result = await warehouse.confirm(actor, view.operation_id)
        warehouse_item_origin.pop(actor, None)
        if result.status != "COMMITTED":
            await query.answer("Não foi possível guardar este item.", show_alert=True)
        else:
            await query.answer("Guardado no Armazém.")
        # Volta à mesma lista do Guardar, para guardar o próximo item sem voltar atrás.
        back = await warehouse.inventory_sources(actor, view.item_kind or "")
        if back is None:
            back = await warehouse.root(actor)
        if back is not None:
            await present(query.message, warehouse_screen(actor, back), images, edit=True)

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
        if direction == "deposit" and view is not None:
            await _deposit_now(query, view)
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
        if direction == "deposit" and view is not None:
            await _deposit_now(query, view)
            return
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

    @router.callback_query(F.data.startswith("pending:claimg:"))
    async def pending_claim_group(query: CallbackQuery):
        if warehouse is None or inventory is None or not isinstance(query.message, Message):
            await query.answer()
            return
        try:
            pending_id = UUID(hex=(query.data or "").rsplit(":", 1)[1])
            claimed, _rows = await warehouse.claim_pending_group(query.from_user.id, pending_id)
        except (ValueError, WarehouseRejected) as exc:
            message = (
                _warehouse_error(exc.code)
                if isinstance(exc, WarehouseRejected)
                else "Entrega indisponível."
            )
            await query.answer(message, show_alert=True)
            return
        await query.answer(
            f"Resgatado: {claimed} unidade(s)." if claimed else "Sem espaço para resgatar.",
            show_alert=not claimed,
        )
        view = await inventory.pending(query.from_user.id)
        if view is not None:
            await present(query.message, render_inventory(view), images, edit=True)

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
            screen = await adventure_menu(query.from_user.id, region_key)
            await present(query.message, screen, images, edit=True)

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
        if legacy is None or not isinstance(query.message, Message):
            await query.answer()
            await restore_context(query)
            return
        try:
            expected_version = int(query.data.rsplit(":", 1)[1])
            prepared = await legacy.prepare(
                query.from_user.id,
                expected_configuration_version=expected_version,
            )
        except (ValueError, LegacyActionRejected):
            await query.answer()
            view = await legacy.view(query.from_user.id)
            if view is not None:
                await present(query.message, render_legacy(view), images, edit=True)
            return
        if prepared is None:
            await query.answer()
            await restore_context(query)
            return
        if prepared.confirmation_key is None:
            # Sem aviso fixo na tela: o motivo aparece em pop-up ao tocar no botão.
            await query.answer(
                ascension_block_message(prepared.view) or "Ascensão indisponível agora.",
                show_alert=True,
            )
            await present(query.message, render_legacy(prepared.view), images, edit=True)
            return
        await query.answer()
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
        # Diagnóstico (beta): mostra o motivo real da recusa em vez de só piscar a tela.
        try:
            confirmation_key = UUID(hex=query.data.rsplit(":", 1)[1])
            result = await legacy.confirm(query.from_user.id, confirmation_key)
        except (ValueError, LegacyActionRejected) as error:
            await query.answer(
                f"Confirmação recusada: {type(error).__name__}: {str(error)[:150]}",
                show_alert=True,
            )
            view = await legacy.view(query.from_user.id)
            if view is not None:
                await present(query.message, render_legacy(view), images, edit=True)
            return
        except Exception as error:
            await query.answer(
                f"Erro ao ascender: {type(error).__name__}: {str(error)[:150]}",
                show_alert=True,
            )
            view = await legacy.view(query.from_user.id)
            if view is not None:
                await present(query.message, render_legacy(view), images, edit=True)
            return
        if result is not None and not result.succeeded:
            await query.answer(
                f"Ascensão não realizada. Motivo: {result.reason}", show_alert=True
            )
        else:
            await query.answer("Ascensão concluída.")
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
                    [InlineKeyboardButton(text="← Menu", callback_data="world:local")]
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
        # Decisão do autor 2026-12-16: a tela "Local Atual" foi removida; o menu de Aventura
        # da Região ocupa o lugar dela.
        local_screen = await adventure_menu(actor, region_key_of(view.location))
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
        """Sem Locais navegáveis (decisão do autor 2026-12-02): abre o menu principal."""
        await back(query)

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
        # Fluxo do molde 28: Menu Principal → Mapa → Menu Principal (sem Retornar).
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
