"""Telegram adapters for public Crafting Services (GDD v1.6.0 §27.3)."""

from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, Message

from asterion.application.craft_services import CraftServiceError, CraftServiceService
from asterion.bot.craft_service_ui import (
    error_text,
    render_confirm_cancel,
    render_enchant_mode,
    render_my_services,
    render_offerable,
    render_order_done,
    render_order_preview,
    render_own_offer,
    render_pick_profession,
    render_price_request,
    render_remove_affinity,
    render_reroll_pick,
    render_shop_services,
    render_transmute_quantity,
    render_transmute_sources,
    render_transmute_targets,
    render_work_kind,
    render_work_options,
    render_work_pieces,
    render_work_preview,
    render_work_price,
    service_notice,
)
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import unpack
from asterion.bot.market_ui import parse_whole
from asterion.bot.text_prompt import (
    PROMPTS,
    HasPrompt,
    PendingPrompt,
    consume_reply,
    show_on_prompt,
)
from asterion.domain.craft_services import (
    ELEVATE,
    ENCHANT,
    ENHANCE,
    REROLL,
    RUNE_INSTALL,
    TRANSMUTE,
    WORKS,
)
from asterion.domain.professions import PROFESSION_IDS, RECIPE_DEFINITIONS


def craft_service_router(services: CraftServiceService, images: dict[str, str]) -> Router:
    router = Router(name="craft_services")

    async def show(query: CallbackQuery, screen: Screen) -> None:
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def ask(query: CallbackQuery, screen: Screen, **data) -> None:
        """Edita a tela atual para pedir o preço; o valor digitado edita a mesma mensagem."""
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)
            PROMPTS.open(query.from_user.id, "svc:price", query.message, data)

    async def notify(bot: Bot, telegram_id: int | None, text: str) -> None:
        if telegram_id is None:
            return
        try:
            await bot.send_message(telegram_id, text)
        except TelegramAPIError:
            return  # The state is durable; the artisan sees it on the next screen.

    async def handle(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        """Executa o botão; devolve o aviso rápido (toast) da confirmação, se houver."""
        action = parts[1]
        if action == "mine":
            await show(query, render_my_services(await services.my_services(actor)))
        elif action == "new":
            await show(query, render_pick_profession(await services.my_services(actor)))
        elif action == "prof":
            await show(query, render_work_kind(PROFESSION_IDS[int(parts[2])]))
        elif action in {"recs", "comp"}:
            profession_id = PROFESSION_IDS[int(parts[2])]
            recipes = await services.offerable_recipes(actor, profession_id)
            page = int(parts[3]) if len(parts) > 3 else 0
            grade = int(parts[4]) if len(parts) > 4 else 0
            await show(
                query,
                render_offerable(profession_id, recipes, page, grade, component=action == "comp"),
            )
        elif action == "work":
            profession_id = PROFESSION_IDS[int(parts[3])]
            if parts[2] not in WORKS or profession_id not in WORKS[parts[2]].professions:
                raise ValueError(parts[2])
            await ask(
                query,
                render_work_price(parts[2], profession_id),
                work=parts[2],
                profession=profession_id,
            )
        elif action.startswith("w"):
            await work_step(query, actor, action, parts)
        elif action in {"rec", "rp"}:
            # v1.35: a Receita já abre a tela de preço (``rp`` é o botão antigo).
            index = _recipe_index(parts[2])
            await ask(query, render_price_request(index), recipe=index)
        elif action == "own":
            await show(query, render_own_offer(await services.offer(actor, unpack(parts[2]))))
        elif action == "eprice":
            row = await services.offer(actor, unpack(parts[2]))
            await ask(query, render_price_request(row=row), offer=parts[2])
        elif action == "x":
            await show(query, render_confirm_cancel(await services.offer(actor, unpack(parts[2]))))
        elif action == "xok":
            await services.cancel_offer(actor, unpack(parts[2]))
            await show(query, render_my_services(await services.my_services(actor)))
            return "Serviço removido."
        elif action == "rep":
            await services.republish(actor, unpack(parts[2]))
            await show(query, render_my_services(await services.my_services(actor)))
            return "✅ Serviço republicado por 7 dias."
        elif action == "shop":
            await show(
                query, render_shop_services(await services.shop_services(actor, unpack(parts[2])))
            )
        elif action in {"o", "ord"}:
            offer = await services.offer(actor, unpack(parts[2]))
            if offer.work == TRANSMUTE:
                await show(
                    query,
                    render_transmute_sources(
                        *await services.transmute_sources(actor, offer.offer_id)
                    ),
                )
            elif offer.work is not None:
                await show(
                    query,
                    render_work_pieces(*await services.work_pieces(actor, offer.offer_id)),
                )
            else:
                await show(
                    query,
                    render_order_preview(await services.prepare_order(actor, offer.offer_id)),
                )
        elif action == "cf":
            await confirm(query, actor, parts[2])
        else:
            raise ValueError(action)
        return None

    async def work_step(query: CallbackQuery, actor: int, action: str, parts: list[str]) -> None:
        """Passos do cliente num trabalho na peça: peça, escolha e confirmação."""
        offer_id = unpack(parts[2])
        if action == "wi":
            offer, pieces = await services.work_pieces(actor, offer_id)
            await show(query, render_work_pieces(offer, pieces, int(parts[3])))
            return
        if action in {"wt", "wm", "wn", "wq"}:
            await transmute_step(query, actor, action, offer_id, parts)
            return
        item_id = unpack(parts[3])
        offer, piece = await services.work_piece(actor, offer_id, item_id)

        async def options(create: bool = False, affinity: str = "A"):
            return await services.work_options(
                actor, offer_id, item_id, create=create, affinity=affinity
            )

        async def preview(**chosen) -> None:
            result = await services.prepare_work(actor, offer_id, item_id, **chosen)
            await show(query, render_work_preview(result))

        async def listing(create=False, affinity="A", page=0) -> None:
            rows = await options(create, affinity)
            await show(
                query,
                render_work_options(
                    offer, piece, rows, create=create, affinity=affinity, page=page
                ),
            )

        if action == "wp":
            if offer.work in (ENHANCE, ELEVATE):
                await preview()
            elif offer.work == REROLL:
                await show(query, render_reroll_pick(offer, piece))
            elif offer.work == ENCHANT:
                await show(query, render_enchant_mode(offer, piece))
            elif offer.work == RUNE_INSTALL:
                await listing()
            elif len(piece.runes) > 1:
                await show(query, render_remove_affinity(offer, piece))
            else:
                await preview(affinity=next(iter(piece.runes), "A"))
        elif action == "wk":
            await preview(index=int(parts[4]))
        elif action == "wx":
            await preview(affinity=parts[4])
        elif action == "wa":
            await listing(affinity=parts[4], page=int(parts[5]))
        elif action == "wr":
            chosen = (await options(affinity=parts[4]))[int(parts[5])]
            await preview(affinity=parts[4], stack_id=chosen.stack_id)
        elif action in {"wb", "wc"}:
            await listing(create=action == "wc", page=int(parts[4]) if len(parts) > 4 else 0)
        elif action == "wbp":
            await preview(stack_id=(await options())[int(parts[4])].stack_id)
        elif action == "wcp":
            chosen = (await options(create=True))[int(parts[4])]
            await preview(recipe_id=chosen.recipe.recipe_id)
        else:
            raise ValueError(action)

    async def transmute_step(
        query: CallbackQuery, actor: int, action: str, offer_id, parts: list[str]
    ) -> None:
        if action == "wq":
            quantity = None if parts[5] == "a" else int(parts[5])
            result = await services.prepare_transmute(
                actor, offer_id, int(parts[3]), int(parts[4]), quantity
            )
            await show(query, render_work_preview(result))
            return
        offer, sources = await services.transmute_sources(actor, offer_id)
        if action == "wt":
            await show(query, render_transmute_sources(offer, sources, int(parts[3])))
            return
        source = int(parts[3])
        if source not in {position for position, _, _ in sources}:
            raise CraftServiceError("materials")
        if action == "wm":
            await show(query, render_transmute_targets(offer, source))
        else:
            await show(query, render_transmute_quantity(offer, source, int(parts[4])))

    async def confirm(query: CallbackQuery, actor: int, token: str) -> None:
        order_id = unpack(token)
        try:
            result = await services.confirm_order(actor, order_id)
        except CraftServiceError as exc:
            if exc.code not in {"offer_updated", "order_stale", "preview_expired"}:
                raise
            offer = await services.offer(actor, await services.order_offer(actor, order_id))
            listing = await services.shop_services(actor, offer.shop_id)
            await show(query, render_shop_services(listing))
            raise  # Erro de botão: popup (Fase C3, alterações A).
        await show(query, render_order_done(result))
        if result.notify_artisan and not result.already_committed:
            await notify(query.bot, result.artisan_telegram_id, service_notice(result))

    @router.callback_query(F.data.startswith("svc:"))
    async def service_action(query: CallbackQuery) -> None:
        try:
            toast = await handle(query, query.from_user.id, (query.data or "").split(":"))
        except CraftServiceError as exc:
            await query.answer(error_text(exc.code), show_alert=True)
            return
        except (IndexError, KeyError, ValueError):
            await query.answer(error_text("unknown"), show_alert=True)
            return
        await query.answer(toast)

    @router.message(F.text, HasPrompt("svc:price"))
    async def price_text(message: Message, prompt: PendingPrompt) -> None:
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        recipe_index = prompt.data.get("recipe")
        offer_token = prompt.data.get("offer")
        work_id = prompt.data.get("work")
        try:
            row = await services.offer(actor, unpack(offer_token)) if offer_token else None
            price = parse_whole(message.text or "")
            if price is None:
                raise CraftServiceError("invalid_price")
            if row is not None:
                await services.edit_price(actor, row.offer_id, price)
            elif work_id is not None:
                await services.create_work_offer(
                    actor, work_id, price, prompt.data.get("profession")
                )
            else:
                recipe = RECIPE_DEFINITIONS[int(recipe_index)]
                await services.create_offer(actor, recipe.recipe_id, price)
        except CraftServiceError as exc:
            if exc.code == "invalid_price" or exc.code.startswith("price"):
                if work_id is not None:
                    screen = render_work_price(
                        work_id, prompt.data.get("profession"), error=error_text(exc.code)
                    )
                else:
                    screen = render_price_request(
                        None if row is not None else int(recipe_index),
                        row,
                        error=error_text(exc.code),
                    )
                message_id = await show_on_prompt(message, prompt, screen, images)
                PROMPTS.follow(actor, prompt, message_id=message_id)
                return
            screen = render_my_services(await services.my_services(actor), error_text(exc.code))
            await show_on_prompt(message, prompt, screen, images)
            return
        except (IndexError, KeyError, ValueError, TypeError):
            screen = render_my_services(await services.my_services(actor), error_text("unknown"))
            await show_on_prompt(message, prompt, screen, images)
            return
        if work_id is not None:
            screen = render_my_services(await services.my_services(actor))
        elif row is None:
            # v1.95: anúncio novo volta para as receitas do mesmo ofício, não para Serviços.
            recipe = RECIPE_DEFINITIONS[int(recipe_index)]
            recipes = await services.offerable_recipes(actor, recipe.profession_id)
            screen = render_offerable(
                recipe.profession_id, recipes, 0, component=recipe.output_kind == "material"
            )
        else:
            screen = render_my_services(await services.my_services(actor))
        await show_on_prompt(message, prompt, screen, images)

    return router


def _recipe_index(raw: str) -> int:
    index = int(raw)
    if not 0 <= index < len(RECIPE_DEFINITIONS):
        raise ValueError(index)
    return index
