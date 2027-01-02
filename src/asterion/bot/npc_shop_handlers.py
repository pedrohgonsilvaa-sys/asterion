"""Rotas do Telegram para a loja do refúgio de cada Região."""

from __future__ import annotations

from uuid import UUID

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.npc_shop import (
    STACK_LIMIT,
    NpcShopService,
    ShopOutcome,
    ShopRejected,
    ShopView,
)
from asterion.bot.creation_handlers import present
from asterion.bot.npc_shop_ui import (
    EQUIPMENT_FILTERS,
    REJECTION_TEXT,
    SELL_DONE,
    SELL_FILTERS,
    equipment_page_of,
    render_shop_buy_confirm,
    render_shop_buy_quantity,
    render_shop_component_confirm,
    render_shop_components,
    render_shop_consumables,
    render_shop_elixir,
    render_shop_elixirs,
    render_shop_equipment,
    render_shop_equipment_detail,
    render_shop_material_confirm,
    render_shop_material_quantity,
    render_shop_materials,
    render_shop_recipe_confirm,
    render_shop_recipes,
    render_shop_root,
    render_shop_sell,
    render_shop_sell_equipment,
    render_shop_sell_quantity,
    render_shop_sell_stack,
)
from asterion.bot.region_npcs import localize, localize_text
from asterion.bot.text_prompt import (
    PROMPTS,
    HasPrompt,
    PendingPrompt,
    consume_reply,
    show_on_prompt,
)
from asterion.bot.ui_format import number
from asterion.domain.npc_shop import (
    shop_components,
    shop_consumables,
    shop_elixirs,
    shop_equipment,
    shop_materials,
)
from asterion.domain.recipe_gate import shop_recipes

# Ações que mudam Coroas ou itens: fora do Refúgio mostram popup.
MUTATING = {"kb", "mb", "rb", "bb", "bq", "bx", "sv", "se", "sx"}
# Pedidos de quantidade digitada no chat. ``bb``/``bx``/``se`` só atendem mensagens antigas.
PROMPT_BUY = "shop:bqty"
PROMPT_SELL = "shop:sqty"


def _page(token: str) -> int:
    return int(token) if token.isdecimal() else 0


def _quantity(token: str) -> int:
    return int(token) if token.isdecimal() else 1


def _filter(token: str) -> int:
    """Filtro de tipo do equipamento (ver EQUIPMENT_FILTERS); 0 = Todos."""
    value = int(token) if token.isdecimal() else 0
    return value if value < len(EQUIPMENT_FILTERS) else 0


def _sell_filter(token: str) -> int:
    """Filtro da venda (ver SELL_FILTERS); 0 = Todos."""
    value = int(token) if token.isdecimal() else 0
    return value if value < len(SELL_FILTERS) else 0


def _known_consumable(view: ShopView, consumable_id: str):
    return next(
        (
            entry
            for entry in shop_consumables(view.region_key)
            if entry.consumable_id == consumable_id
        ),
        None,
    )


def _equipment_index(view: ShopView, token: str) -> int | None:
    entries = shop_equipment(view.region_key)
    return int(token) if token.isdecimal() and int(token) < len(entries) else None


def _material_index(view: ShopView, token: str) -> int | None:
    entries = shop_materials(view.region_key)
    return int(token) if token.isdecimal() and int(token) < len(entries) else None


def _typed_quantity(raw: str | None) -> int | None:
    """Número digitado no chat, aceitando separador de milhar (ex.: ``1.000``)."""
    cleaned = (raw or "").strip().replace(".", "")
    if not cleaned.isascii() or not cleaned.isdecimal():
        return None
    return int(cleaned)


def npc_shop_router(service: NpcShopService, images: dict[str, str]) -> Router:
    router = Router(name="npc_shop")
    router.callback_query.filter(F.message.chat.type == "private")
    # Seleção da venda em lote: por jogador, presa à mensagem em que os ✅ aparecem.
    selections: dict[int, tuple[int, set[tuple[str, str]]]] = {}

    @router.callback_query(F.data.startswith("shop:"))
    async def shop(query: CallbackQuery):
        if not isinstance(query.message, Message) or query.data is None:
            await query.answer()
            return
        actor = query.from_user.id
        parts = query.data.split(":")
        action = parts[1] if len(parts) > 1 else "root"
        arg = parts[2] if len(parts) > 2 else ""
        token = parts[3] if len(parts) > 3 else ""
        qty = _quantity(token)

        view = await service.view(actor)
        if view is None:
            await query.answer()
            return

        # Fora do Refúgio, só o balcão com o aviso (a loja recusa qualquer compra ou venda).
        if not view.at_shop:
            notice = REJECTION_TEXT[ShopRejected.LOCATION_REQUIRED]
            if action in MUTATING:
                await query.answer(notice, show_alert=True)
            else:
                await query.answer()
            await present(
                query.message,
                localize(render_shop_root(view, notice), view.region_key),
                images,
                edit=True,
            )
            return

        if action in {"sn", "sm", "t", "sx"}:
            await _select(query, view, action, parts[2:])
            return
        if action in {"s", "root"}:
            selections.pop(actor, None)

        if action in {"k", "kc", "kb"}:
            entries = shop_components(view.region_key)
            index = int(arg) if arg.isdecimal() and int(arg) < len(entries) else None
            if action == "kc" and index is not None:
                await query.answer()
                screen = render_shop_component_confirm(view, index)
            else:
                notice = None
                if action == "kb":
                    # O botão guarda a Região: mensagem antiga não compra em outra loja.
                    if index is None or token != view.region_key:
                        notice = REJECTION_TEXT[ShopRejected.UNKNOWN_ITEM]
                    else:
                        outcome = await service.buy_material(actor, entries[index].material_id)
                        notice = (
                            "Compra concluída."
                            if outcome.ok
                            else REJECTION_TEXT[outcome.reason]
                        )
                    await query.answer(localize_text(notice, view.region_key), show_alert=True)
                    view = await service.view(actor) or view
                else:
                    await query.answer()
                screen = render_shop_components(view, notice)
            await present(
                query.message, localize(screen, view.region_key), images, edit=True
            )
            return

        if action in {"m", "mc", "mb"}:
            index = _material_index(view, arg)
            notice = None
            if action == "mc" and index is not None:
                await query.answer()
                PROMPTS.open(actor, PROMPT_BUY, query.message, {"mat": arg})
                screen = render_shop_material_quantity(view, index)
            else:
                if action == "mb":
                    # O botão guarda a Região: mensagem antiga não compra em outra loja.
                    region = parts[4] if len(parts) > 4 else ""
                    if index is None or region != view.region_key:
                        notice = REJECTION_TEXT[ShopRejected.UNKNOWN_ITEM]
                    else:
                        entry = shop_materials(view.region_key)[index]
                        outcome = await service.buy_material(actor, entry.material_id, qty)
                        notice = (
                            "Compra concluída."
                            if outcome.ok
                            else REJECTION_TEXT[outcome.reason]
                        )
                    await query.answer(localize_text(notice, view.region_key), show_alert=True)
                    view = await service.view(actor) or view
                else:
                    await query.answer()
                screen = render_shop_materials(view, notice)
            await present(
                query.message, localize(screen, view.region_key), images, edit=True
            )
            return

        if action in {"r", "rc", "rb"}:
            count = len(shop_recipes(view.region_key))
            index = int(arg) if arg.isdecimal() and int(arg) < count else None
            if action == "rc" and index is not None:
                await query.answer()
                screen = render_shop_recipe_confirm(view, index)
            else:
                notice, page = None, _page(arg)
                if action == "rb":
                    page = 0
                    # O botão guarda a Região: mensagem antiga não compra em outra loja.
                    if index is None or token != view.region_key:
                        notice = REJECTION_TEXT[ShopRejected.UNKNOWN_ITEM]
                    else:
                        recipe = shop_recipes(view.region_key)[index]
                        outcome = await service.buy_recipe(actor, recipe.recipe_id)
                        notice = (
                            "Receita comprada. Use o item na bolsa para aprender."
                            if outcome.ok
                            else REJECTION_TEXT[outcome.reason]
                        )
                    await query.answer(
                        localize_text(notice, view.region_key), show_alert=True
                    )
                    view = await service.view(actor) or view
                else:
                    await query.answer()
                screen = render_shop_recipes(view, notice, page)
            await present(
                query.message, localize(screen, view.region_key), images, edit=True
            )
            return

        # Telas só de consulta: abrem o pedido de quantidade no chat, sem mudar nada.
        if action in {"bc", "be", "sq", "sc", "si", "sk"}:
            await query.answer()
            if action == "bc" and _known_consumable(view, arg) is not None:
                PROMPTS.open(actor, PROMPT_BUY, query.message, {"cid": arg})
            elif action == "be" and _equipment_index(view, arg) is not None:
                data = {"index": arg, "filter": _filter(token)}
                PROMPTS.open(actor, PROMPT_BUY, query.message, data)
            elif action in {"sc", "sq"} and view.owned_consumables.get(arg, 0) > 0:
                PROMPTS.open(actor, PROMPT_SELL, query.message, {"cid": arg})
            if action == "si" and any(i.item_id.hex == arg for i in view.sellable_equipment):
                data = {"item": arg, "filter": _sell_filter(token)}
                PROMPTS.open(actor, PROMPT_SELL, query.message, data)
            if action == "sk" and any(s.stack_id.hex == arg for s in view.sellable_stacks):
                data = {"stack": arg, "filter": _sell_filter(token)}
                PROMPTS.open(actor, PROMPT_SELL, query.message, data)
            screen = _browse_screen(view, action, arg, token)
            await present(
                query.message, localize(screen, view.region_key), images, edit=True
            )
            return

        target, page, notice, filter_index = await _act(
            service, query, view, action, arg, qty, token, parts
        )
        if target is None:
            # Coroas insuficientes: só o popup, sem mensagem editada embaixo.
            return
        view = await service.view(actor) or view
        if target == "consumables":
            screen = render_shop_consumables(view, notice, page)
        elif target == "equipment":
            screen = render_shop_equipment(view, page, notice, filter_index)
        elif target == "sell":
            screen = render_shop_sell(view, page, notice, filter_index)
        else:
            screen = render_shop_root(view, notice)
        await present(
                query.message, localize(screen, view.region_key), images, edit=True
            )

    async def _select(query: CallbackQuery, view: ShopView, action: str, args: list[str]):
        """Modo Selecionar: marcar, trocar de filtro ou página e confirmar a venda."""
        actor = query.from_user.id
        message_id = query.message.message_id
        args = args + [""] * 4
        key = (args[0], args[1])
        page = _page(args[2] if action == "t" else args[0])
        filter_index = _sell_filter(args[3] if action == "t" else args[1])
        # Um número digitado não pode vender nada enquanto a seleção está aberta.
        PROMPTS.close(actor)

        current = selections.get(actor)
        lost = action != "sn" and (current is None or current[0] != message_id)
        chosen = set() if action == "sn" or lost else current[1]
        selections[actor] = (message_id, chosen)
        notice = None
        if lost:
            # Mensagem antiga ou bot reiniciado: nada é vendido sem os ✅ na tela.
            await query.answer("A seleção recomeçou. Marque os itens de novo.", show_alert=True)
        elif action == "t":
            chosen.symmetric_difference_update({key})
            await query.answer()
        elif action == "sx":
            if not chosen:
                await query.answer("Marque pelo menos um item.", show_alert=True)
                return
            selections.pop(actor, None)
            outcome, sold = await service.sell_many(actor, chosen)
            if outcome.ok:
                items = "item vendido" if sold == 1 else "itens vendidos"
                notice = (
                    f"Venda Concluída. {number(sold)} {items} por "
                    f"{number(outcome.crowns_delta)} Coroas."
                )
            else:
                notice = REJECTION_TEXT[outcome.reason]
            await query.answer(localize_text(notice, view.region_key), show_alert=True)
            view = await service.view(actor) or view
            screen = render_shop_sell(view, 0, notice, filter_index)
            await present(
                query.message, localize(screen, view.region_key), images, edit=True
            )
            return
        else:
            await query.answer()
        screen = render_shop_sell(view, page, None, filter_index, selected=chosen)
        await present(
                query.message, localize(screen, view.region_key), images, edit=True
            )

    async def show_elixirs(message: Message, view: ShopView, screen) -> None:
        await present(message, localize(screen, view.region_key), images, edit=True)

    @router.callback_query(F.data.startswith("elx:"))
    async def elixir_action(query: CallbackQuery) -> None:
        if not isinstance(query.message, Message):
            await query.answer()
            return
        parts = (query.data or "").split(":")
        view = await service.view(query.from_user.id)
        if view is None or not view.at_shop:
            await query.answer(REJECTION_TEXT[ShopRejected.LOCATION_REQUIRED], show_alert=True)
            return
        known = {e.consumable_id: e for e in shop_elixirs(view.region_key)}
        action = parts[1]
        if action == "l":
            await query.answer()
            await show_elixirs(query.message, view, render_shop_elixirs(view))
            return
        entry = known.get(parts[2]) if len(parts) > 2 else None
        if entry is None:
            await query.answer(REJECTION_TEXT[ShopRejected.UNKNOWN_ITEM], show_alert=True)
            return
        if action == "c":
            await query.answer()
            await show_elixirs(query.message, view, render_shop_elixir(view, entry.consumable_id))
            PROMPTS.open(
                query.from_user.id, "elx:qty", query.message, {"cid": entry.consumable_id}
            )
            return
        outcome = await service.buy_elixir(
            query.from_user.id, entry.consumable_id, int(parts[3])
        )
        notice = (
            f"✅ {parts[3]}x {entry.name} comprado."
            if outcome.ok
            else REJECTION_TEXT[outcome.reason]
        )
        await query.answer(localize_text(notice, view.region_key), show_alert=True)
        view = await service.view(query.from_user.id) or view
        await show_elixirs(query.message, view, render_shop_elixirs(view))

    @router.message(F.text, F.chat.type == "private", HasPrompt("elx:qty"))
    async def elixir_quantity(message: Message, prompt: PendingPrompt) -> None:
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        view = await service.view(actor)
        if view is None:
            return
        entry = next(
            (e for e in shop_elixirs(view.region_key) if e.consumable_id == prompt.data["cid"]),
            None,
        )
        quantity = _typed_quantity(message.text)
        if entry is None or not view.at_shop:
            screen = render_shop_root(view, REJECTION_TEXT[ShopRejected.UNKNOWN_ITEM])
        elif quantity is None or not 1 <= quantity <= STACK_LIMIT:
            screen = render_shop_elixir(
                view, entry.consumable_id, REJECTION_TEXT[ShopRejected.INVALID_QUANTITY]
            )
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            PROMPTS.follow(actor, prompt)
            return
        else:
            screen = render_shop_buy_confirm(
                view, entry, quantity, f"elx:b:{entry.consumable_id}:{quantity}", "elx:l"
            )
        await show_on_prompt(message, prompt, localize(screen, view.region_key), images)

    @router.message(F.text, F.chat.type == "private", HasPrompt(PROMPT_BUY))
    async def buy_quantity_text(message: Message, prompt: PendingPrompt) -> None:
        """Quantidade digitada no chat: compra na hora e avisa no topo."""
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        cid = str(prompt.data.get("cid", ""))
        view = await service.view(actor)
        if view is None:
            return
        if not view.at_shop:
            screen = render_shop_root(view, REJECTION_TEXT[ShopRejected.LOCATION_REQUIRED])
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            return
        if "mat" in prompt.data:
            await _buy_typed_material(message, prompt, view)
            return
        if "index" in prompt.data:
            await _buy_typed_equipment(message, prompt, view)
            return
        if _known_consumable(view, cid) is None:
            screen = render_shop_consumables(view, REJECTION_TEXT[ShopRejected.UNKNOWN_ITEM])
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            return
        quantity = _typed_quantity(message.text)
        if quantity is None or not 1 <= quantity <= STACK_LIMIT:
            screen = render_shop_buy_quantity(
                view, cid, REJECTION_TEXT[ShopRejected.INVALID_QUANTITY]
            )
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            PROMPTS.follow(actor, prompt)
            return
        entry = _known_consumable(view, cid)
        screen = render_shop_buy_confirm(
            view,
            entry,
            quantity,
            f"shop:bb:{cid}:{quantity}",
            "shop:c",
        )
        await show_on_prompt(message, prompt, localize(screen, view.region_key), images)

    async def _buy_typed_material(
        message: Message, prompt: PendingPrompt, view: ShopView
    ) -> None:
        actor = message.from_user.id
        index = _material_index(view, str(prompt.data.get("mat", "")))
        if index is None:
            screen = render_shop_materials(view, REJECTION_TEXT[ShopRejected.UNKNOWN_ITEM])
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            return
        quantity = _typed_quantity(message.text)
        if quantity is None or not 1 <= quantity <= STACK_LIMIT:
            notice = REJECTION_TEXT[ShopRejected.INVALID_QUANTITY]
            screen = render_shop_material_quantity(view, index, notice)
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            PROMPTS.follow(actor, prompt)
            return
        screen = render_shop_material_confirm(view, index, quantity)
        await show_on_prompt(message, prompt, localize(screen, view.region_key), images)

    async def _buy_typed_equipment(
        message: Message, prompt: PendingPrompt, view: ShopView
    ) -> None:
        actor = message.from_user.id
        index = _equipment_index(view, str(prompt.data.get("index", "")))
        filter_index = int(prompt.data.get("filter", 0))
        if index is None:
            screen = render_shop_equipment(view, 0, REJECTION_TEXT[ShopRejected.UNKNOWN_ITEM])
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            return
        quantity = _typed_quantity(message.text)
        if quantity is None or not 1 <= quantity <= STACK_LIMIT:
            notice = REJECTION_TEXT[ShopRejected.INVALID_QUANTITY]
            screen = render_shop_equipment_detail(view, index, notice, filter_index)
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            PROMPTS.follow(actor, prompt)
            return
        entry = shop_equipment(view.region_key, view.character_level)[index]
        page = equipment_page_of(view.region_key, index, filter_index)
        screen = render_shop_buy_confirm(
            view,
            entry,
            quantity,
            f"shop:bq:{index}:{quantity}:{filter_index}:{view.region_key}",
            f"shop:e:{page}:{filter_index}",
        )
        await show_on_prompt(message, prompt, localize(screen, view.region_key), images)

    async def _sell_typed_equipment(
        message: Message, prompt: PendingPrompt, view: ShopView
    ) -> None:
        """Cada equipamento é uma peça só: o número aceito é 1."""
        actor = message.from_user.id
        item_hex = str(prompt.data.get("item", ""))
        filter_index = int(prompt.data.get("filter", 0))
        if _typed_quantity(message.text) != 1:
            notice = REJECTION_TEXT[ShopRejected.INVALID_QUANTITY]
            screen = render_shop_sell_equipment(view, item_hex, filter_index, notice)
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            PROMPTS.follow(actor, prompt)
            return
        outcome = await service.sell_equipment(actor, UUID(hex=item_hex))
        notice = SELL_DONE if outcome.ok else REJECTION_TEXT[outcome.reason]
        view = await service.view(actor) or view
        screen = render_shop_sell(view, 0, notice, filter_index)
        await show_on_prompt(message, prompt, localize(screen, view.region_key), images)

    async def _sell_typed_stack(
        message: Message, prompt: PendingPrompt, view: ShopView
    ) -> None:
        actor = message.from_user.id
        stack_hex = str(prompt.data.get("stack", ""))
        filter_index = int(prompt.data.get("filter", 0))
        stack = next((s for s in view.sellable_stacks if s.stack_id.hex == stack_hex), None)
        if stack is None:
            notice = REJECTION_TEXT[ShopRejected.NOT_OWNED]
            screen = render_shop_sell(view, 0, notice, filter_index)
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            return
        quantity = _typed_quantity(message.text)
        if quantity is None or not 1 <= quantity <= stack.quantity:
            notice = REJECTION_TEXT[ShopRejected.INVALID_QUANTITY]
            screen = render_shop_sell_stack(view, stack_hex, filter_index, notice)
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            PROMPTS.follow(actor, prompt)
            return
        outcome = await service.sell_stack(actor, stack.kind, stack.stack_id, quantity)
        notice = SELL_DONE if outcome.ok else REJECTION_TEXT[outcome.reason]
        view = await service.view(actor) or view
        screen = render_shop_sell(view, 0, notice, filter_index)
        await show_on_prompt(message, prompt, localize(screen, view.region_key), images)

    @router.message(F.text, F.chat.type == "private", HasPrompt(PROMPT_SELL))
    async def sell_quantity_text(message: Message, prompt: PendingPrompt) -> None:
        """Quantidade digitada no chat: vende na hora e avisa no topo."""
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        cid = str(prompt.data.get("cid", ""))
        view = await service.view(actor)
        if view is None:
            return
        if not view.at_shop:
            screen = render_shop_root(view, REJECTION_TEXT[ShopRejected.LOCATION_REQUIRED])
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            return
        if "item" in prompt.data:
            await _sell_typed_equipment(message, prompt, view)
            return
        if "stack" in prompt.data:
            await _sell_typed_stack(message, prompt, view)
            return
        owned = view.owned_consumables.get(cid, 0)
        if owned <= 0:
            screen = render_shop_sell(view, 0, REJECTION_TEXT[ShopRejected.NOT_OWNED])
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            return
        quantity = _typed_quantity(message.text)
        if quantity is None or not 1 <= quantity <= owned:
            screen = render_shop_sell_quantity(
                view, cid, notice=REJECTION_TEXT[ShopRejected.INVALID_QUANTITY]
            )
            await show_on_prompt(message, prompt, localize(screen, view.region_key), images)
            PROMPTS.follow(actor, prompt)
            return
        outcome = await service.sell_consumable(actor, cid, quantity)
        if outcome.ok:
            view = await service.view(actor) or view
            screen = render_shop_sell(view, 0, SELL_DONE)
        else:
            notice = REJECTION_TEXT.get(outcome.reason, "Venda não realizada.")
            screen = render_shop_sell_quantity(view, cid, notice)
            PROMPTS.follow(actor, prompt)
        await show_on_prompt(message, prompt, localize(screen, view.region_key), images)

    return router


def _browse_screen(view: ShopView, action: str, arg: str, token: str = ""):
    if action == "bc":
        return render_shop_buy_quantity(view, arg)
    if action == "be":
        index = _equipment_index(view, arg)
        if index is None:
            return render_shop_equipment(view, 0)
        return render_shop_equipment_detail(view, index, filter_index=_filter(token))
    if action == "si":
        return render_shop_sell_equipment(view, arg, _sell_filter(token))
    if action == "sk":
        return render_shop_sell_stack(view, arg, _sell_filter(token))
    if action == "sq":
        return render_shop_sell_quantity(view, arg)
    # "sc" abre a venda mesmo com 1 unidade (o número enviado no chat conclui).
    return render_shop_sell_quantity(view, arg)


async def _act(
    service: NpcShopService,
    query: CallbackQuery,
    view: ShopView,
    action: str,
    arg: str,
    qty: int,
    token: str = "",
    parts: list[str] | None = None,
):
    """Executa compra ou venda.

    Devolve (destino, página, aviso, filtro); destino None = só popup.
    """
    actor = query.from_user.id
    outcome: ShopOutcome | None = None
    target = "root"
    page = _page(arg) if action in {"c", "e", "s"} else 0
    filter_index = _filter(token) if action in {"e", "bx"} else 0
    if action in {"s", "se"}:
        filter_index = _sell_filter(token)

    if action == "bb":
        outcome = await service.buy_consumable(actor, arg, qty)
        target = "consumables"
    elif action == "bq":
        # shop:bq:<índice>:<quantidade>:<filtro>:<região>
        index = _equipment_index(view, arg)
        target = "equipment"
        extra = (parts or [])[4:] + ["", ""]
        filter_index = _filter(extra[0])
        if index is not None and extra[1] == view.region_key:
            entry = shop_equipment(view.region_key)[index]
            outcome = await service.buy_equipment(actor, entry.template_id, qty)
            page = equipment_page_of(view.region_key, index, filter_index)
    elif action == "bx":
        index = _equipment_index(view, arg)
        target = "equipment"
        # O botão ``bx`` só existe em mensagens antigas, todas da loja do Ocaso: em outra
        # Região o mesmo índice seria outro item, com outro preço.
        if index is not None and view.region_key == "tdo":
            entry = shop_equipment(view.region_key)[index]
            outcome = await service.buy_equipment(actor, entry.template_id)
            page = equipment_page_of(view.region_key, index, filter_index)
    elif action == "sv":
        outcome = await service.sell_consumable(actor, arg, qty)
        target = "sell"
    elif action == "se":
        try:
            outcome = await service.sell_equipment(actor, UUID(hex=arg))
        except ValueError:
            outcome = None
        target = "sell"
    elif action == "e":
        target = "equipment"
    elif action == "s":
        target = "sell"
    elif action == "c":
        target = "consumables"

    if (
        outcome is not None
        and not outcome.ok
        and outcome.reason in {ShopRejected.SOLD_OUT, ShopRejected.INSUFFICIENT_STOCK}
        and action in {"bb", "bq"}
    ):
        await query.answer("Compra recusada.", show_alert=True)
        return None, 0, None, 0

    if outcome is not None and not outcome.ok and outcome.reason is not None:
        if outcome.reason is ShopRejected.NOT_ENOUGH_CROWNS and action in {"bb", "bq", "bx"}:
            await query.answer("Compra recusada.", show_alert=True)
            return None, 0, None, 0
        notice = REJECTION_TEXT[outcome.reason]
        popup = "Compra recusada." if action in {"bb", "bq", "bx"} else notice
        await query.answer(localize_text(popup, view.region_key), show_alert=True)
        return target, page, notice, filter_index
    if outcome is not None and outcome.ok:
        # Compra: aviso com botão OK. Venda: aviso no topo que some sozinho.
        if action in {"bb", "bq", "bx"}:
            await query.answer("Compra concluída.", show_alert=True)
        else:
            await query.answer(SELL_DONE)
    else:
        await query.answer()
    return target, page, None, filter_index
