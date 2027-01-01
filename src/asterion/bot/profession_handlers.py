"""Callbacks de Ofícios: Edran, escolha inicial, Hub, Receitas, Criação e Trocar Ofícios.

Fluxo e textos: ASTERION_OFICIOS_FLUXO_COMPLETO.md. Regras: GDD v1.6.0 §27 e §49.11.
"""

from uuid import UUID

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.character_surfaces import CharacterSurfacesService
from asterion.application.crafting import CraftingRejected, CraftingService
from asterion.application.professions import (
    ProfessionHomeView,
    ProfessionMutationCode,
    ProfessionMutationRejected,
    ProfessionService,
)
from asterion.application.recipe_research import RecipeResearchService
from asterion.application.world import actor_region_key
from asterion.bot.character_ui import render_character
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.professions_ui import (
    FILTER_ALL,
    RecipeFilter,
    change_block_reason,
    craft_block_reason,
    parse_recipe_filter,
    render_craft_result,
    render_recipe_detail,
    render_recipe_list,
)
from asterion.bot.region_npcs import localize
from asterion.bot.research_ui import (
    ERRORS,
    render_research_empty,
    render_research_preview,
    render_research_professions,
    render_research_result,
)
from asterion.bot.thorin_ui import (
    render_change_preview,
    render_change_root,
    render_choose_primary,
    render_choose_secondary,
    render_confirm_initial,
    render_owned_detail,
    render_primary_detail,
    render_profession_home,
    render_replace_profession,
    render_secondary_detail,
    slot_options,
)
from asterion.domain.professions import PROFESSION_IDS, RECIPE_DEFINITIONS, ProfessionSlot

STALE = "A tela foi atualizada."
CHOOSE_AT_REFUGE = (
    "Você ainda não escolheu seus Ofícios. Vá ao Refúgio, fale com o mestre de "
    "treinamento e escolha. Depois eles aparecem aqui."
)
SLOT_BY_CODE = {"p": ProfessionSlot.PRIMARY.value, "s": ProfessionSlot.SECONDARY.value}


def _ints(data: str | None, prefix: str, count: int) -> tuple[int, ...] | None:
    """Lê ``count`` inteiros depois de ``prefix``; ``None`` se o callback estiver malformado."""
    parts = (data or "").removeprefix(prefix).split(":")
    if len(parts) != count:
        return None
    try:
        return tuple(int(part) for part in parts)
    except ValueError:
        return None


def _profession_index(value: int) -> bool:
    return 0 <= value < len(PROFESSION_IDS)


def _list_state(data: str | None, prefix: str) -> tuple[int, str, int] | None:
    """``<prefix><recipe>:<filtro>:<página>`` → (receita, filtro, página)."""
    parts = (data or "").removeprefix(prefix).split(":")
    if len(parts) != 3:
        return None
    try:
        recipe_index, page = int(parts[0]), int(parts[2])
    except ValueError:
        return None
    if not 0 <= recipe_index < len(RECIPE_DEFINITIONS) or not _valid_filter(parts[1]):
        return None
    return recipe_index, parts[1], max(page, 0)


def _valid_filter(value: str) -> bool:
    return parse_recipe_filter(value) is not None


def profession_router(
    professions: ProfessionService,
    crafting: CraftingService,
    surfaces: CharacterSurfacesService,
    images: dict[str, str],
) -> Router:
    router = Router(name="professions_crafting")
    router.callback_query.filter(F.message.chat.type == "private")

    async def show(query: CallbackQuery, screen: Screen) -> None:
        if isinstance(query.message, Message):
            region_key = await actor_region_key(
                professions.sessions, professions.server_id, query.from_user.id
            )
            await present(query.message, localize(screen, region_key), images, edit=True)

    async def show_home(query: CallbackQuery) -> ProfessionHomeView | None:
        view = await professions.view(query.from_user.id)
        if view is not None:
            await show(query, render_profession_home(view))
        return view

    async def unconfigured(query: CallbackQuery) -> bool:
        """Antes da escolha inicial só existe o caminho de Edran."""
        view = await professions.view(query.from_user.id)
        if view is None:
            return True
        if view.configured:
            return False
        await show(query, render_profession_home(view))
        return True

    async def still_choosing(query: CallbackQuery) -> bool:
        """Depois da escolha inicial, as telas de primeiro acesso levam ao Hub."""
        view = await professions.view(query.from_user.id)
        if view is None:
            return False
        if view.configured:
            await show(query, render_profession_home(view))
            return False
        return True

    async def show_recipe_list(query: CallbackQuery, active_filter: str, page: int) -> None:
        known = await crafting.known_recipes(query.from_user.id)
        if known is None:
            return
        active, recipes = known
        if not active:
            await show_home(query)
            return
        chosen = (parse_recipe_filter(active_filter) or RecipeFilter()).profession
        if chosen != FILTER_ALL and PROFESSION_IDS[int(chosen)] not in active:
            active_filter, page = FILTER_ALL, 0
        await show(query, render_recipe_list(active, recipes, active_filter, page))

    async def show_recipe(
        query: CallbackQuery, recipe_index: int, active_filter: str, page: int
    ) -> None:
        view = await crafting.recipe(query.from_user.id, RECIPE_DEFINITIONS[recipe_index].recipe_id)
        if view is None:
            await show_recipe_list(query, active_filter, page)
            return
        await show(query, render_recipe_detail(view, active_filter, page))

    # --- Entrada ---------------------------------------------------------------------------

    @router.callback_query(F.data.in_({"character:professions", "prof:root", "craft:root"}))
    async def open_professions(query: CallbackQuery):
        await query.answer()
        await show_home(query)

    @router.callback_query(F.data == "character:crafts")
    async def open_from_character(query: CallbackQuery):
        """Pelo menu Personagem, sem Ofícios escolhidos, só avisa onde escolher."""
        view = await professions.view(query.from_user.id)
        if view is not None and not view.configured:
            await query.answer(CHOOSE_AT_REFUGE, show_alert=True)
            return
        await query.answer()
        await show_home(query)

    # --- Pesquisa de Receitas ---------------------------------------------------------------

    research = RecipeResearchService(professions.sessions, professions.server_id)

    async def show_research(query: CallbackQuery) -> None:
        view = await professions.view(query.from_user.id)
        if view is None:
            return
        if view.primary is None or view.secondary is None:
            await show(query, render_profession_home(view))
            return
        ids = (view.primary.profession_id, view.secondary.profession_id)
        await show(query, render_research_professions(ids))

    @router.callback_query(F.data.startswith("prof:res"))
    async def research_screens(query: CallbackQuery):
        """``prof:res[:ofício[:grau]]`` e ``prof:resok:ofício:grau``."""
        parts = (query.data or "").split(":")[1:]
        action, values = parts[0], parts[1:]
        if not all(value.isdigit() for value in values) or (
            values and not _profession_index(int(values[0]))
        ):
            await query.answer()
            await show_research(query)
            return
        actor = query.from_user.id
        screen = None
        if values:
            profession_id = PROFESSION_IDS[int(values[0])]
            if action == "resok" and len(values) == 2:
                result = await research.research(actor, profession_id, int(values[1]))
                if result and result.error:
                    # Erro só avisa: a tela do Grau continua como está (autor, 2027-01-01).
                    await query.answer(ERRORS[result.error], show_alert=True)
                    return
                screen = render_research_result(result) if result else None
            else:
                grade = int(values[1]) if len(values) > 1 else 0
                if not grade:
                    grades = await research.grades(actor, profession_id)
                    levels = await research.levels(actor, profession_id) if grades == () else None
                    if levels:
                        screen = render_research_empty(profession_id, *levels)
                    grade = grades[0] if grades else 0
                if grade:
                    option = await research.preview(actor, profession_id, grade)
                    screen = render_research_preview(option) if option else None
        await query.answer()
        if screen is None:
            await show_research(query)
        else:
            await show(query, screen)

    # --- Primeiro acesso -------------------------------------------------------------------

    @router.callback_query(F.data == "prof:init")
    async def choose_primary(query: CallbackQuery):
        await query.answer()
        if await still_choosing(query):
            await show(query, render_choose_primary())

    @router.callback_query(F.data.startswith("prof:ip:"))
    async def primary_detail(query: CallbackQuery):
        values = _ints(query.data, "prof:ip:", 1)
        if values is None or not _profession_index(values[0]):
            await query.answer(STALE)
            await show_home(query)
            return
        await query.answer()
        if await still_choosing(query):
            await show(query, render_primary_detail(values[0]))

    @router.callback_query(F.data.startswith("prof:p:"))
    async def choose_secondary(query: CallbackQuery):
        values = _ints(query.data, "prof:p:", 1)
        if values is None or not _profession_index(values[0]):
            await query.answer(STALE)
            await show_home(query)
            return
        await query.answer()
        if await still_choosing(query):
            await show(query, render_choose_secondary(values[0]))

    def _pair(data: str | None, prefix: str) -> tuple[int, int] | None:
        values = _ints(data, prefix, 2)
        if values is None:
            return None
        primary, secondary = values
        if not (_profession_index(primary) and _profession_index(secondary)):
            return None
        if primary == secondary:
            return None
        return primary, secondary

    @router.callback_query(F.data.startswith("prof:is:"))
    async def secondary_detail(query: CallbackQuery):
        pair = _pair(query.data, "prof:is:")
        if pair is None:
            await query.answer(STALE)
            await show_home(query)
            return
        await query.answer()
        if await still_choosing(query):
            await show(query, render_secondary_detail(*pair))

    @router.callback_query(F.data.startswith("prof:s:"))
    async def confirm_initial(query: CallbackQuery):
        pair = _pair(query.data, "prof:s:")
        if pair is None:
            await query.answer(STALE)
            await show_home(query)
            return
        await query.answer()
        if await still_choosing(query):
            await show(query, render_confirm_initial(*pair))

    @router.callback_query(F.data.startswith("prof:c:"))
    async def commit_initial(query: CallbackQuery):
        pair = _pair(query.data, "prof:c:")
        if pair is None:
            await query.answer(STALE)
            await show_home(query)
            return
        try:
            result = await professions.initial_selection(
                query.from_user.id, PROFESSION_IDS[pair[0]], PROFESSION_IDS[pair[1]]
            )
        except ProfessionMutationRejected as exc:
            if exc.code == ProfessionMutationCode.ALREADY_CONFIGURED:
                await query.answer(STALE)
                await show_home(query)
                return
            # A tela continua igual ao fluxo aprovado; o motivo vai no pop-up.
            await query.answer(change_block_reason(exc.code), show_alert=True)
            return
        await query.answer()
        if result is not None:
            # Escolha feita: sai do NPC e vai para o menu Personagem.
            identity = await surfaces.identity(query.from_user.id)
            stats = await surfaces.attributes(query.from_user.id)
            await show(query, render_character(identity, stats))

    # --- Ofícios já possuídos --------------------------------------------------------------

    @router.callback_query(F.data.startswith("prof:own:"))
    async def owned_detail(query: CallbackQuery):
        values = _ints(query.data, "prof:own:", 1)
        view = await professions.view(query.from_user.id)
        if (
            values is None
            or view is None
            or not view.configured
            or not _profession_index(values[0])
        ):
            await query.answer(STALE)
            await show_home(query)
            return
        profession_id = PROFESSION_IDS[values[0]]
        if view.primary is not None and view.primary.profession_id == profession_id:
            progress, primary = view.primary, True
        elif view.secondary is not None and view.secondary.profession_id == profession_id:
            progress, primary = view.secondary, False
        else:
            await query.answer(STALE)
            await show_home(query)
            return
        await query.answer()
        await show(query, render_owned_detail(progress, primary=primary))

    # --- Trocar Ofícios --------------------------------------------------------------------

    @router.callback_query(F.data == "prof:change")
    async def change_root(query: CallbackQuery):
        await query.answer()
        await show_change_root(query)

    async def show_change_root(query: CallbackQuery) -> None:
        view = await professions.view(query.from_user.id)
        if view is None:
            return
        if view.primary is None or view.secondary is None:
            await show(query, render_profession_home(view))
            return
        await show(query, render_change_root(view.primary, view.secondary))

    @router.callback_query(F.data.startswith("prof:slot:"))
    async def replace_slot(query: CallbackQuery):
        slot = SLOT_BY_CODE.get((query.data or "").removeprefix("prof:slot:"))
        view = await professions.view(query.from_user.id)
        if view is None:
            await query.answer()
            return
        if slot is None or not view.configured:
            await query.answer(STALE)
            await show(query, render_profession_home(view))
            return
        await query.answer()
        await show(query, render_replace_profession(slot, slot_options(view, slot)))

    @router.callback_query(F.data.startswith("prof:replace:"))
    async def replace_preview(query: CallbackQuery):
        parts = (query.data or "").removeprefix("prof:replace:").split(":")
        slot = SLOT_BY_CODE.get(parts[0]) if len(parts) == 2 else None
        try:
            index = int(parts[1]) if slot is not None else -1
        except ValueError:
            index = -1
        view = await professions.view(query.from_user.id)
        if view is None:
            await query.answer()
            return
        if (
            slot is None
            or not _profession_index(index)
            or PROFESSION_IDS[index] not in slot_options(view, slot)
        ):
            await query.answer(STALE)
            await show(query, render_profession_home(view))
            return
        other = view.secondary if slot == ProfessionSlot.PRIMARY.value else view.primary
        if other is not None and other.profession_id == PROFESSION_IDS[index]:
            # Escolher o Ofício da outra posição é só trocar as posições (sem tela extra).
            await show_swap(query)
            return
        try:
            preview = await professions.change_preview(
                query.from_user.id, "replace", slot=slot, profession_id=PROFESSION_IDS[index]
            )
        except ProfessionMutationRejected:
            await query.answer(STALE)
            await show_home(query)
            return
        await query.answer()
        if preview is not None:
            await show(query, render_change_preview(preview))

    async def show_swap(query: CallbackQuery) -> None:
        try:
            preview = await professions.change_preview(query.from_user.id, "swap")
        except ProfessionMutationRejected:
            preview = None
        if preview is None or preview.primary is None or preview.secondary is None:
            await query.answer(STALE)
            await show_home(query)
            return
        await query.answer()
        await show(query, render_change_preview(preview))

    @router.callback_query(F.data.startswith("prof:ok:"))
    async def change_commit(query: CallbackQuery):
        parts = (query.data or "").split(":")
        try:
            if parts[2] == "s" and len(parts) == 4:
                result = await professions.confirm_change(query.from_user.id, parts[3], "swap")
            elif parts[2] == "r" and len(parts) == 6 and parts[3] in SLOT_BY_CODE:
                result = await professions.confirm_change(
                    query.from_user.id,
                    parts[5],
                    "replace",
                    slot=SLOT_BY_CODE[parts[3]],
                    profession_id=PROFESSION_IDS[int(parts[4])],
                )
            else:
                raise ValueError
        except ProfessionMutationRejected as exc:
            await query.answer(change_block_reason(exc.code), show_alert=True)
            if exc.code not in {
                ProfessionMutationCode.WRONG_LOCATION,
                ProfessionMutationCode.FOREGROUND,
                ProfessionMutationCode.INSUFFICIENT_CROWNS,
            }:
                await show_change_root(query)
            return
        except (IndexError, ValueError):
            await query.answer(STALE)
            await show_home(query)
            return
        await query.answer()
        if result is not None:
            await show_home(query)

    # --- Receitas e Criação ----------------------------------------------------------------

    @router.callback_query(F.data.startswith("craft:list:"))
    async def recipe_list(query: CallbackQuery):
        parts = (query.data or "").removeprefix("craft:list:").split(":")
        await query.answer()
        if len(parts) != 2 or not _valid_filter(parts[0]) or not parts[1].isdigit():
            await show_recipe_list(query, FILTER_ALL, 0)
            return
        if await unconfigured(query):
            return
        await show_recipe_list(query, parts[0], int(parts[1]))

    @router.callback_query(F.data.startswith("craft:r:"))
    async def recipe_detail(query: CallbackQuery):
        state = _list_state(query.data, "craft:r:")
        await query.answer()
        if state is None:
            await show_recipe_list(query, FILTER_ALL, 0)
            return
        if await unconfigured(query):
            return
        await show_recipe(query, *state)

    @router.callback_query(F.data.startswith("craft:pv:"))
    async def craft_preview(query: CallbackQuery):
        state = _list_state(query.data, "craft:pv:")
        if state is None:
            await query.answer(STALE)
            await show_recipe_list(query, FILTER_ALL, 0)
            return
        recipe_index, active_filter, page = state
        try:
            preview = await crafting.preview(
                query.from_user.id, RECIPE_DEFINITIONS[recipe_index].recipe_id
            )
        except CraftingRejected as exc:
            # O detalhe da Receita fica como está; o motivo vai no pop-up.
            await query.answer(craft_block_reason(exc.code), show_alert=True)
            return
        if preview is None:
            await query.answer()
            return
        # Molde 11: "🛠️ Criar" produz direto, sem a tela de Preview. A prévia ainda serve de base.
        try:
            result = await crafting.commit(query.from_user.id, preview.receipt_id)
        except CraftingRejected as exc:
            await query.answer(craft_block_reason(exc.code), show_alert=True)
            return
        await query.answer()
        if result is not None:
            await show(query, render_craft_result(result, active_filter, page))

    @router.callback_query(F.data.startswith("craft:cf:"))
    async def craft_commit(query: CallbackQuery):
        parts = (query.data or "").removeprefix("craft:cf:").split(":")
        try:
            if len(parts) != 3 or not _valid_filter(parts[1]):
                raise ValueError
            receipt_id = UUID(hex=parts[0])
            page = int(parts[2])
            result = await crafting.commit(query.from_user.id, receipt_id)
        except (ValueError, CraftingRejected):
            await query.answer(
                "O Preview expirou ou ficou desatualizado; revise a Receita.", show_alert=True
            )
            await show_recipe_list(query, FILTER_ALL, 0)
            return
        await query.answer()
        if result is not None:
            await show(query, render_craft_result(result, parts[1], page))

    return router
