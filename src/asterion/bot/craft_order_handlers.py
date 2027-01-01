"""Adaptadores do Telegram para as Encomendas."""

from __future__ import annotations

from uuid import uuid4

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, Message

from asterion.application.craft_orders import CraftOrderError, CraftOrderService, recipes_to_order
from asterion.bot.craft_order_ui import (
    CANCELLED,
    ITEM_PAYMENT_TEXT,
    QUANTITY_TEXT,
    client_notice,
    error_text,
    render_hub,
    render_item_prompt,
    render_items,
    render_job,
    render_own,
    render_payment,
    render_professions,
    render_publish_craft,
    render_publish_item,
    render_recipes,
    render_requests,
    render_sale,
    supplier_notice,
)
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack, unpack
from asterion.bot.market_ui import parse_whole
from asterion.bot.text_prompt import (
    PROMPTS,
    HasPrompt,
    PendingPrompt,
    consume_reply,
    show_on_prompt,
)
from asterion.domain.craft_orders import CATALOG, MAX_QUANTITY
from asterion.domain.professions import PROFESSION_IDS, RECIPE_DEFINITIONS


def craft_order_router(orders: CraftOrderService, images: dict[str, str]) -> Router:
    router = Router(name="craft_orders")

    async def show(query: CallbackQuery, screen: Screen) -> None:
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def ask(query: CallbackQuery, screen: Screen, **data) -> None:
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)
            PROMPTS.open(query.from_user.id, "ord:value", query.message, data)

    async def send(bot: Bot, telegram_id: int | None, text: str) -> None:
        if telegram_id is None:
            return
        try:
            await bot.send_message(telegram_id, text)
        except TelegramAPIError:
            return  # A entrega já foi gravada.

    async def hub(query: CallbackQuery, actor: int) -> None:
        await show(query, render_hub(await orders.my_orders(actor)))

    async def delivered(query: CallbackQuery, result) -> None:
        if result.notify_client:
            await send(
                query.bot,
                result.client_telegram_id,
                client_notice(result.supplier_name, result.title),
            )
        await send(
            query.bot,
            query.from_user.id,
            supplier_notice(result.client_name, result.title, result.net, result.fee),
        )

    async def handle(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        action = parts[1]
        if action == "root":
            await hub(query, actor)
        elif action == "o":
            await show(query, render_own(await orders.get(actor, unpack(parts[2]))))
        elif action == "x":
            await orders.cancel(actor, unpack(parts[2]))
            await hub(query, actor)
            return CANCELLED
        elif action == "c":
            await show(query, render_professions())
        elif action == "cp":
            index, page, grade = (int(value) for value in parts[2:5])
            recipes = recipes_to_order(PROFESSION_IDS[index])
            await show(query, render_recipes(index, recipes, page, grade))
        elif action == "cr":
            index = _position(parts[2], len(RECIPE_DEFINITIONS))
            await ask(query, render_payment(index), recipe=index)
        elif action == "pub":
            recipe = RECIPE_DEFINITIONS[_position(parts[3], len(RECIPE_DEFINITIONS))]
            await orders.publish_craft(actor, unpack(parts[2]), recipe.recipe_id, int(parts[4]))
            await hub(query, actor)
            return "✅ Encomenda publicada."
        elif action == "il":
            await show(query, render_items(parts[2], int(parts[3]), int(parts[4])))
        elif action == "ic":
            position = _position(parts[2], len(CATALOG))
            if CATALOG[position].kind == "equipment":
                screen = render_item_prompt(position, ITEM_PAYMENT_TEXT)
                await ask(query, screen, item=position, quantity=1)
            else:
                await ask(query, render_item_prompt(position, QUANTITY_TEXT), item=position)
        elif action == "ipub":
            position, quantity, payment = (int(value) for value in parts[3:6])
            await orders.publish_item(actor, unpack(parts[2]), position, quantity, payment)
            await hub(query, actor)
            return "✅ Encomenda publicada."
        elif action == "jobs":
            rows = await orders.craft_requests(actor)
            await show(query, render_requests(rows, craft=True, page=int(parts[2])))
        elif action == "sell":
            rows = await orders.item_requests(actor)
            await show(query, render_requests(rows, craft=False, page=int(parts[2])))
        elif action == "j":
            await show(query, render_job(await orders.get(actor, unpack(parts[2]))))
        elif action == "s":
            order_id = unpack(parts[2])
            candidates = await orders.candidates(actor, order_id)
            if not candidates:
                raise CraftOrderError("item")
            await show(query, render_sale(await orders.get(actor, order_id), candidates))
        elif action == "do":
            result = await orders.fulfil_craft(actor, unpack(parts[2]))
            rows = await orders.craft_requests(actor)
            await show(query, render_requests(rows, craft=True))
            await delivered(query, result)
        elif action == "sd":
            result = await orders.fulfil_item(actor, unpack(parts[2]), unpack(parts[3]))
            rows = await orders.item_requests(actor)
            await show(query, render_requests(rows, craft=False))
            await delivered(query, result)
        else:
            raise ValueError(action)
        return None

    @router.callback_query(F.data.startswith("ord:"))
    async def order_action(query: CallbackQuery) -> None:
        try:
            toast = await handle(query, query.from_user.id, (query.data or "").split(":"))
        except CraftOrderError as exc:
            await query.answer(error_text(exc.code), show_alert=True)
            return
        except (IndexError, KeyError, ValueError):
            await query.answer(error_text("unknown"), show_alert=True)
            return
        await query.answer(toast, show_alert=toast == CANCELLED)

    @router.message(F.text, HasPrompt("ord:value"))
    async def typed_value(message: Message, prompt: PendingPrompt) -> None:
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        value = parse_whole(message.text or "")
        recipe_index = prompt.data.get("recipe")
        position = prompt.data.get("item")
        quantity = prompt.data.get("quantity")
        follow: dict | None = None
        try:
            if recipe_index is not None:
                if value is None or value < 1:
                    screen = render_payment(recipe_index, error_text("payment"))
                    follow = {}
                else:
                    recipe = RECIPE_DEFINITIONS[recipe_index]
                    draft = await orders.craft_draft(actor, recipe.recipe_id)
                    screen = render_publish_craft(draft, recipe_index, value, pack(uuid4()))
            elif quantity is None:
                if value is None or not 1 <= value <= MAX_QUANTITY:
                    screen = render_item_prompt(position, QUANTITY_TEXT, error_text("quantity"))
                    follow = {}
                else:
                    screen = render_item_prompt(position, ITEM_PAYMENT_TEXT)
                    prompt.data["quantity"] = value
                    follow = {}
            elif value is None or value < 1:
                screen = render_item_prompt(position, ITEM_PAYMENT_TEXT, error_text("payment"))
                follow = {}
            else:
                screen = render_publish_item(position, quantity, value, pack(uuid4()))
        except CraftOrderError as exc:
            screen = render_hub(await orders.my_orders(actor), error_text(exc.code))
        message_id = await show_on_prompt(message, prompt, screen, images)
        if follow is not None:
            PROMPTS.follow(actor, prompt, message_id=message_id)

    return router


def _position(raw: str, size: int) -> int:
    value = int(raw)
    if not 0 <= value < size:
        raise ValueError(value)
    return value
