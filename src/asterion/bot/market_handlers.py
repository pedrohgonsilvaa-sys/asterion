"""Telegram adapters for Mercado, Loja Pessoal and Negociação (GDD v1.6.0 §28, §29).

Fase C3 (correção da Fase A): todo texto pedido ao jogador (código, nome, descrição,
preço, quantidade) é pedido na própria tela com ``PROMPTS``; a resposta é apagada e a
mesma mensagem é editada. Erro de texto digitado vira aviso ⚠️ na tela; erro de botão
vira popup (``show_alert``); confirmações de botão viram um aviso rápido (toast).
"""

from __future__ import annotations

from collections.abc import Callable
from uuid import UUID

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import CommandObject, CommandStart
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from asterion.application.account import private_notice_allowed
from asterion.application.craft_services import CraftServiceService
from asterion.application.market import MarketError, MarketService, ShopView
from asterion.application.trades import TradeError, TradeService, TradeView
from asterion.bot.craft_service_ui import service_block
from asterion.bot.creation_handlers import present
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack, unpack
from asterion.bot.invite_notices import send_answer_notice
from asterion.bot.market_ui import (
    ALL_CODE,
    KIND_BY_CODE,
    PUBLIC_SHOP_TEXT,
    REMOVED_NOTICES,
    error_text,
    filter_kinds,
    listing_block,
    parse_whole,
    promotion_keyboard,
    promotion_text,
    render_buy_quantity,
    render_confirm_listing,
    render_confirm_mythic_purchase,
    render_edit_price,
    render_listing,
    render_my_shop,
    render_new_listing,
    render_public_shop,
    render_purchase_done,
    render_purchase_preview,
    render_root,
    render_search_prompt,
    render_sources,
    render_trade,
    render_trade_closed,
    render_trade_item,
    render_trade_quantity,
    render_trade_start,
    sale_notice,
    trade_edit_prompt,
)
from asterion.bot.media import resolve_asset_file
from asterion.bot.text_prompt import (
    PROMPTS,
    HasPrompt,
    PendingPrompt,
    consume_reply,
    show_on_prompt,
)

_Failure = (MarketError, TradeError)
DEEP_LINK_PREFIX = "shop_"
PURCHASE_POPUP = "Compra concluída."
# Grupo e tópico do link de Divulgar (https://t.me/c/3918371529/223), usados quando o
# ambiente não configura o Chat da comunidade.
PROMOTE_CHAT_ID = -1003918371529
PROMOTE_TOPIC_ID = 223
# v1.48: o card da Divulgação sai com a arte da Loja Pessoal.
PROMOTE_IMAGE_KEY = "menu.loja_pessoal"
TRADE_CHANGED = "🤝 A Negociação mudou. Confira os itens."


def _promotion_photo(images: dict[str, str]) -> FSInputFile | None:
    """Arte da Loja Pessoal para o card no grupo; None quando a imagem não existe."""
    ref = images.get(PROMOTE_IMAGE_KEY)
    path = resolve_asset_file(ref) if ref and ref.startswith("file:") else None
    return FSInputFile(path) if path else None


def market_router(
    market: MarketService,
    trades: TradeService,
    images: dict[str, str],
    *,
    community_chat_id: int | None = None,
    community_topic_id: int | None = None,
    services: CraftServiceService | None = None,
) -> Router:
    router = Router(name="market")

    async def show(query: CallbackQuery, screen: Screen) -> None:
        if isinstance(query.message, Message):
            await present(query.message, screen, images, edit=True)

    async def ask(
        query: CallbackQuery, screen: Screen, kind: str, data: dict | None = None
    ) -> None:
        """Edita a tela atual com o pedido; a resposta digitada edita a mesma mensagem."""
        await show(query, screen)
        if isinstance(query.message, Message):
            PROMPTS.open(query.from_user.id, kind, query.message, data)

    async def my_shop_screen(actor: int, notice: str | None = None) -> Screen:
        offers = (await services.my_services(actor)).offers if services is not None else ()
        return render_my_shop(await market.my_shop(actor), offers, notice)

    async def shop_screen(shop: ShopView, actor: int, notice: str | None = None) -> Screen:
        if shop.is_owner:
            return await my_shop_screen(actor, notice)
        offers = ()
        if services is not None:
            offers = (await services.shop_services(actor, shop.shop_id)).offers
        return render_public_shop(shop, offers, notice)

    async def notify(
        bot: Bot,
        telegram_id: int | None,
        text: str,
        markup: InlineKeyboardMarkup | None = None,
    ) -> None:
        if telegram_id is None:
            return
        try:
            await bot.send_message(telegram_id, text, reply_markup=markup)
        except TelegramAPIError:
            return  # The state is durable; the player sees it on the next screen.

    async def notify_trade(bot: Bot, view: TradeView, text: str) -> None:
        keyboard = render_trade_closed("").keyboard
        if view.status in {"invited", "open"}:
            keyboard = _open_trade_keyboard()
        await notify(bot, view.counterpart_telegram_id, text, keyboard)

    async def deep_link(bot: Bot) -> Callable[[str], str] | None:
        try:
            me = await bot.me()
        except TelegramAPIError:
            return None
        if not me.username:
            return None
        return lambda code: f"https://t.me/{me.username}?start={DEEP_LINK_PREFIX}{code}"

    async def promote(query: CallbackQuery, actor: int) -> str | None:
        """Divulgar: posta no grupo o card da Loja (itens e serviços) com o link para abri-la."""
        chat_id = community_chat_id if community_chat_id is not None else PROMOTE_CHAT_ID
        topic_id = community_topic_id if community_chat_id is not None else PROMOTE_TOPIC_ID
        promotion = await market.promote(actor)
        shop = await market.my_shop(actor)
        offers = (await services.my_services(actor)).offers if services is not None else ()
        blocks = [listing_block(row) for row in shop.listings]
        blocks += [service_block(offer) for offer in offers]
        bot = query.bot
        builder = await deep_link(bot)
        link = builder(promotion.code) if builder else None
        text = promotion_text(
            promotion.owner_name, blocks, shop.description or PUBLIC_SHOP_TEXT
        )
        keyboard = promotion_keyboard(link)
        photo = _promotion_photo(images)
        try:
            if photo is not None and len(text) <= 1024:
                # Legenda de foto aceita até 1024 caracteres: card curto sai numa mensagem só.
                await bot.send_photo(
                    chat_id,
                    photo,
                    caption=text,
                    message_thread_id=topic_id,
                    parse_mode="HTML",
                    reply_markup=keyboard,
                )
            else:
                if photo is not None:
                    await bot.send_photo(chat_id, photo, message_thread_id=topic_id)
                await bot.send_message(
                    chat_id,
                    text,
                    message_thread_id=topic_id,
                    parse_mode="HTML",
                    reply_markup=keyboard,
                )
        except TelegramAPIError:
            await market.revert_promotion(actor, promotion.previous_promoted_at)
            raise MarketError("promotion_failed") from None
        return "📣 Loja divulgada no grupo."

    async def open_trade(query: CallbackQuery, actor: int) -> None:
        view = await trades.current(actor)
        if view is not None:
            await show(query, render_trade(view))
            return
        # O nome do jogador chega por texto, na própria tela.
        await ask(query, render_trade_start(), "trd:invite")

    async def sell_sources(actor: int, code: str):
        entries = []
        for kind in filter_kinds(code):
            entries += await market.sources(actor, kind)
        return entries

    async def trade_sources(actor: int, code: str):
        entries = []
        for kind in filter_kinds(code):
            entries += await trades.sources(actor, kind)
        return entries

    async def show_sell(query: CallbackQuery, actor: int, code: str, page: int) -> None:
        shop = await market.my_shop(actor)
        entries = await sell_sources(actor, code)
        listings = (len(shop.listings), shop.listing_slots)
        space = await market.inventory_space(actor)
        await show(
            query,
            render_sources(
                "mkt", code, entries, page, "mkt:mine", listings=listings, space=space
            ),
        )

    async def pick_listing(query: CallbackQuery, actor: int, kind: str, source_id: UUID) -> None:
        entries = await market.sources(actor, kind)
        entry = next((item for item in entries if item.id == source_id), None)
        if entry is None or not entry.eligible:
            raise MarketError("item_unavailable")
        # Quantidade e preço são digitados no chat e editam esta mesma tela.
        data = {"kind": kind, "source": source_id}
        if entry.quantity == 1:
            screen = render_new_listing(kind, source_id, entry, quantity=1)
            await ask(query, screen, "mkt:lprice", {**data, "quantity": 1})
        else:
            await ask(query, render_new_listing(kind, source_id, entry), "mkt:lqty", data)

    async def handle_market(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        """Executa o botão; devolve o aviso rápido (toast) da confirmação, se houver."""
        action = parts[1]
        if action == "root":
            await show(query, render_root(await trades.current(actor)))
        elif action == "search":
            await ask(query, render_search_prompt(), "mkt:search")
        elif action == "shop":
            shop = await market.open_shop(actor, unpack(parts[2]))
            await show(query, await shop_screen(shop, actor))
        elif action == "mine":
            await show(query, await my_shop_screen(actor))
        elif action == "add":
            await show_sell(query, actor, ALL_CODE, 0)
        elif action == "src":
            code = parts[2]
            filter_kinds(code)  # Filtro desconhecido: KeyError vira popup.
            await show_sell(query, actor, code, int(parts[3]))
        elif action in {"pick", "cont"}:
            # ``cont`` é o botão antigo de Continuar: abre o mesmo pedido na tela.
            await pick_listing(query, actor, KIND_BY_CODE[parts[2]], unpack(parts[3]))
        elif action == "lc":
            kind = KIND_BY_CODE[parts[2]]
            source_id, quantity, price = unpack(parts[3]), int(parts[4]), int(parts[5])
            # v1.35: o item Mítico anuncia direto, sem tela de confirmação extra.
            await market.create_listing(
                actor, kind, source_id, quantity, price, mythic_confirmed=True
            )
            # v1.95: depois de vender, volta para a lista Vender para vender outro item.
            await show_sell(query, actor, ALL_CODE, 0)
            return "✅ Anúncio criado."
        elif action == "lm":
            kind = KIND_BY_CODE[parts[2]]
            await market.create_listing(
                actor, kind, unpack(parts[3]), int(parts[4]), int(parts[5]), mythic_confirmed=True
            )
            # v1.95: depois de vender, volta para a lista Vender para vender outro item.
            await show_sell(query, actor, ALL_CODE, 0)
            return "✅ Anúncio criado."
        elif action == "own":
            row = await market.listing(actor, unpack(parts[2]))
            await show(query, render_listing(row, owner=True))
        elif action == "eprice":
            row = await market.listing(actor, unpack(parts[2]))
            await ask(query, render_edit_price(row), "mkt:price", {"listing": row.listing_id})
        elif action in {"qp", "qm"}:
            # ➕ e ➖: uma unidade a mais ou a menos; o preço continua sendo pedido no chat.
            row = await market.change_quantity(
                actor, unpack(parts[2]), 1 if action == "qp" else -1
            )
            await ask(query, render_edit_price(row), "mkt:price", {"listing": row.listing_id})
        elif action in {"rm", "rmok"}:
            # Remove direto, sem tela de confirmação.
            destination = await market.remove_listing(actor, unpack(parts[2]))
            await show(query, await my_shop_screen(actor))
            return REMOVED_NOTICES[destination]
        elif action == "l":
            await show(query, render_listing(await market.listing(actor, unpack(parts[2]))))
        elif action == "buy":
            listing_id = unpack(parts[2])
            if int(parts[3]) > 1:
                row = await market.listing(actor, listing_id)
                await ask(query, render_buy_quantity(row), "mkt:buy", {"listing": listing_id})
                return None
            preview = await market.prepare_purchase(actor, listing_id, 1)
            await show(query, render_purchase_preview(preview))
        elif action == "cm":
            purchase_id = unpack(parts[2])
            listing_id = await market.purchase_listing(actor, purchase_id)
            await show(query, render_confirm_mythic_purchase(purchase_id, listing_id))
        elif action in {"cp", "cp2"}:
            await confirm_purchase(query, actor, unpack(parts[2]), mythic=action == "cp2")
            return PURCHASE_POPUP
        elif action == "promote":
            return await promote(query, actor)
        elif action in {"ads", "edit", "ename", "edesc", "cname", "cdesc"}:
            # Botões de mensagens antigas: a Loja Pessoal não tem mais essas telas.
            await show(query, await my_shop_screen(actor))
        else:
            raise ValueError(action)
        return None

    async def confirm_purchase(
        query: CallbackQuery, actor: int, purchase_id: UUID, *, mythic: bool
    ) -> None:
        try:
            result = await market.confirm_purchase(actor, purchase_id, mythic_confirmed=mythic)
        except MarketError as exc:
            if exc.code != "offer_updated":
                raise
            # Erro de botão: a tela volta ao anúncio atualizado e o motivo sai em popup.
            listing_id = await market.purchase_listing(actor, purchase_id)
            try:
                row = await market.listing(actor, listing_id)
            except MarketError:
                await show(query, render_root(await trades.current(actor)))
            else:
                await show(query, render_listing(row))
            raise
        await show(query, render_purchase_done(result))
        if result.notify_seller and not result.already_committed:
            await notify(query.bot, result.seller_telegram_id, sale_notice(result))

    async def handle_trade(query: CallbackQuery, actor: int, parts: list[str]) -> str | None:
        action = parts[1]
        if action == "root":
            await open_trade(query, actor)
        elif action == "ret":
            # Retornar encerra a negociação pendente e volta ao menu Mercado.
            try:
                view = await trades.cancel(actor, unpack(parts[2]))
            except TradeError:
                view = None
            await show(query, render_root(await trades.current(actor)))
            if view is not None:
                await notify_trade(
                    query.bot, view, "🤝 A Negociação foi cancelada. Os itens voltaram."
                )
        elif action in {"yes", "no"}:
            view = await trades.respond(actor, unpack(parts[2]), accept=action == "yes")
            # view é a visão de quem respondeu; o convidador é o outro lado (counterpart).
            if action == "yes":
                await show(query, render_trade(view))
                await send_answer_notice(
                    query.bot,
                    view.counterpart_telegram_id,
                    f"🤝 {view.my_name} aceitou seu convite de Negociação.",
                    _open_trade_keyboard(),
                )
            else:
                await show(query, render_root(await trades.current(actor)))
                await send_answer_notice(
                    query.bot,
                    view.counterpart_telegram_id,
                    f"🤝 {view.my_name} recusou seu convite de Negociação.",
                )
                return "Convite recusado."
        elif action == "add":
            await _require_live(actor)
            entries = await trade_sources(actor, ALL_CODE)
            await show(query, render_sources("trd", ALL_CODE, entries, 0, "trd:root"))
        elif action == "src":
            code = parts[2]
            entries = await trade_sources(actor, code)
            await show(query, render_sources("trd", code, entries, int(parts[3]), "trd:root"))
        elif action == "pick":
            kind = KIND_BY_CODE[parts[2]]
            source_id = unpack(parts[3])
            entries = await trades.sources(actor, kind)
            entry = next((item for item in entries if item.id == source_id), None)
            if entry is None or not entry.eligible:
                raise TradeError("item_unavailable")
            if entry.quantity > 1:
                data = {"kind": kind, "source": source_id}
                await ask(query, render_trade_quantity(entry), "trd:qty", data)
                return None
            view = await _require_live(actor)
            updated = await trades.add_item(actor, view.trade_id, kind, source_id, 1)
            await show(query, render_trade(updated))
            await notify_trade(query.bot, updated, TRADE_CHANGED)
        elif action == "i":
            view = await _require_live(actor)
            await show(query, render_trade_item(_my_item(view, unpack(parts[2]))))
        elif action == "eq":
            view = await _require_live(actor)
            item = _my_item(view, unpack(parts[2]))
            total = item.quantity + await _source_quantity(actor, item)
            prompt = trade_edit_prompt(total)
            await ask(
                query,
                render_trade(view, prompt=prompt),
                "trd:edit",
                {"item": item.item_id, "total": total},
            )
        elif action == "rm":
            updated = await trades.remove_item(actor, unpack(parts[2]), unpack(parts[3]))
            await show(query, render_trade(updated))
            await notify_trade(query.bot, updated, TRADE_CHANGED)
        elif action == "c":
            outcome = await trades.confirm(actor, unpack(parts[2]), int(parts[3]))
            if outcome.status == "committed":
                await show(query, render_trade_closed("✅ Negociação concluída."))
                await notify_trade(query.bot, outcome.view, "✅ Negociação concluída.")
            elif outcome.status == "no_space":
                notice = "Uma das bolsas não tem espaço. Confirme de novo depois de liberar."
                await show(query, render_trade(outcome.view))
                await notify_trade(query.bot, outcome.view, f"🤝 {notice}")
                raise TradeError("no_space")
            else:
                await show(query, render_trade(outcome.view))
                await notify_trade(query.bot, outcome.view, "🤝 O outro jogador confirmou.")
        elif action == "x":
            view = await trades.cancel(actor, unpack(parts[2]))
            await show(query, render_root(await trades.current(actor)))
            await notify_trade(query.bot, view, "🤝 A Negociação foi cancelada. Os itens voltaram.")
            return "Negociação cancelada. Os itens voltaram."
        else:
            raise ValueError(action)
        return None

    async def _require_live(actor: int) -> TradeView:
        view = await trades.current(actor)
        if view is None:
            raise TradeError("trade_unavailable")
        return view

    def _my_item(view: TradeView, item_id: UUID):
        item = next((row for row in view.my_items if row.item_id == item_id), None)
        if item is None:
            raise TradeError("item_unavailable")
        return item

    async def _source_entry(actor: int, item):
        """O monte da bolsa do mesmo item (mesmo nome e raridade), se houver."""
        entries = await trades.sources(actor, item.kind)
        return next(
            (
                entry
                for entry in entries
                if entry.eligible and entry.title == item.title and entry.rarity == item.rarity
            ),
            None,
        )

    async def _source_quantity(actor: int, item) -> int:
        entry = await _source_entry(actor, item)
        return entry.quantity if entry is not None else 0

    @router.callback_query(F.data.startswith("mkt:"))
    async def market_action(query: CallbackQuery) -> None:
        await run_callback(query, handle_market)

    @router.callback_query(F.data.startswith("trd:"))
    async def trade_action(query: CallbackQuery) -> None:
        await run_callback(query, handle_trade)

    async def run_callback(query: CallbackQuery, handler) -> None:
        try:
            toast = await handler(query, query.from_user.id, (query.data or "").split(":"))
        except _Failure as exc:
            await query.answer(error_text(exc.code), show_alert=True)
            return
        except (IndexError, KeyError, ValueError):
            await query.answer(error_text("unknown"), show_alert=True)
            return
        # Compra pede o OK; os outros avisos somem sozinhos.
        await query.answer(toast, show_alert=toast == PURCHASE_POPUP)

    @router.message(
        CommandStart(deep_link=True, magic=F.args.startswith(DEEP_LINK_PREFIX)),
    )
    async def open_shop_link(message: Message, command: CommandObject) -> None:
        """§28.9: a link only navigates; the Code is resolved server-side."""
        if message.from_user is None or command.args is None:
            return
        code = command.args.removeprefix(DEEP_LINK_PREFIX)
        try:
            shop = await market.find_shop(message.from_user.id, code)
        except MarketError as exc:
            await message.answer(error_text(exc.code))
            return
        await present(message, await shop_screen(shop, message.from_user.id), images)

    async def keep_asking(message: Message, prompt: PendingPrompt, screen: Screen) -> None:
        """Erro de texto: aviso ⚠️ na mesma tela, e o pedido continua aberto."""
        message_id = await show_on_prompt(message, prompt, screen, images)
        PROMPTS.follow(message.from_user.id, prompt, message_id=message_id)

    @router.message(F.text, HasPrompt("mkt:search"))
    async def search_text(message: Message, prompt: PendingPrompt) -> None:
        text = message.text or ""
        await consume_reply(message)
        PROMPTS.close(message.from_user.id)
        try:
            shop = await market.find_shop(message.from_user.id, text)
        except _Failure as exc:
            await keep_asking(message, prompt, render_search_prompt(error_text(exc.code)))
            return
        await show_on_prompt(message, prompt, await shop_screen(shop, message.from_user.id), images)

    async def listing_entry(actor: int, prompt: PendingPrompt):
        kind, source_id = prompt.data["kind"], prompt.data["source"]
        entry = next(
            (item for item in await market.sources(actor, kind) if item.id == source_id), None
        )
        if entry is None or not entry.eligible:
            raise MarketError("item_unavailable")
        return kind, source_id, entry

    @router.message(F.text, HasPrompt("mkt:lqty"))
    async def listing_quantity_text(message: Message, prompt: PendingPrompt) -> None:
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        try:
            kind, source_id, entry = await listing_entry(actor, prompt)
        except _Failure as exc:
            screen = await my_shop_screen(actor, error_text(exc.code))
            await show_on_prompt(message, prompt, screen, images)
            return
        quantity = parse_whole(message.text or "")
        if quantity is None or not 1 <= quantity <= entry.quantity:
            error = error_text("invalid_quantity")
            await keep_asking(
                message, prompt, render_new_listing(kind, source_id, entry, error=error)
            )
            return
        prompt.data["quantity"] = quantity
        screen = render_new_listing(kind, source_id, entry, quantity=quantity)
        message_id = await show_on_prompt(message, prompt, screen, images)
        PROMPTS.follow(actor, prompt, kind="mkt:lprice", message_id=message_id)

    @router.message(F.text, HasPrompt("mkt:lprice"))
    async def listing_price_text(message: Message, prompt: PendingPrompt) -> None:
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        quantity = int(prompt.data["quantity"])
        try:
            kind, source_id, entry = await listing_entry(actor, prompt)
            if quantity > entry.quantity:
                raise MarketError("item_unavailable")
        except _Failure as exc:
            screen = await my_shop_screen(actor, error_text(exc.code))
            await show_on_prompt(message, prompt, screen, images)
            return
        price = parse_whole(message.text or "")
        if price is None:
            screen = render_new_listing(
                kind, source_id, entry, quantity=quantity, error=error_text("invalid_price")
            )
            await keep_asking(message, prompt, screen)
            return
        screen = render_confirm_listing(kind, source_id, entry, quantity, price)
        await show_on_prompt(message, prompt, screen, images)

    @router.message(F.text, HasPrompt("mkt:price"))
    async def edit_price_text(message: Message, prompt: PendingPrompt) -> None:
        """Editar Preço (Fase C3 §8.1): depois do preço válido, volta para a Loja Pessoal."""
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        listing_id = prompt.data["listing"]
        try:
            row = await market.listing(actor, listing_id)
        except _Failure as exc:
            screen = await my_shop_screen(actor, error_text(exc.code))
            await show_on_prompt(message, prompt, screen, images)
            return
        try:
            price = parse_whole(message.text or "")
            if price is None:
                raise MarketError("invalid_price")
            await market.edit_price(actor, listing_id, price)
        except _Failure as exc:
            await keep_asking(message, prompt, render_edit_price(row, error_text(exc.code)))
            return
        await show_on_prompt(message, prompt, await my_shop_screen(actor), images)

    @router.message(F.text, HasPrompt("mkt:buy"))
    async def buy_quantity_text(message: Message, prompt: PendingPrompt) -> None:
        """Quantidade da compra (Fase C3 §3.2): o número leva à Confirmação."""
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        listing_id = prompt.data["listing"]
        try:
            row = await market.listing(actor, listing_id)
        except _Failure as exc:
            await show_on_prompt(message, prompt, render_trade_closed(error_text(exc.code)), images)
            return
        try:
            quantity = parse_whole(message.text or "")
            if quantity is None or not 1 <= quantity <= row.remaining:
                raise MarketError("invalid_quantity")
            preview = await market.prepare_purchase(actor, listing_id, quantity)
        except _Failure as exc:
            await keep_asking(message, prompt, render_buy_quantity(row, error_text(exc.code)))
            return
        await show_on_prompt(message, prompt, render_purchase_preview(preview), images)

    @router.message(F.text, HasPrompt("trd:invite"))
    async def invite_text(message: Message, prompt: PendingPrompt) -> None:
        actor = message.from_user.id
        text = message.text or ""
        await consume_reply(message)
        PROMPTS.close(actor)
        try:
            view = await trades.invite(actor, text)
        except _Failure as exc:
            await keep_asking(message, prompt, render_trade_start(error_text(exc.code)))
            return
        await show_on_prompt(message, prompt, render_trade(view), images)
        if await private_notice_allowed(
            market.sessions, market.server_id, view.counterpart_telegram_id, "market"
        ):
            await notify(
                message.bot,
                view.counterpart_telegram_id,
                f"🤝 {view.my_name} convidou você para uma Negociação. "
                "O convite fica aberto por 5 minutos.",
                _invite_keyboard(view.trade_id),
            )

    @router.message(F.text, HasPrompt("trd:qty"))
    async def trade_quantity_text(message: Message, prompt: PendingPrompt) -> None:
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        kind, source_id = prompt.data["kind"], prompt.data["source"]
        entry = next(
            (item for item in await trades.sources(actor, kind) if item.id == source_id), None
        )
        try:
            view = await _require_live(actor)
            if entry is None or not entry.eligible:
                raise TradeError("item_unavailable")
        except _Failure as exc:
            await show_on_prompt(message, prompt, render_trade_closed(error_text(exc.code)), images)
            return
        quantity = parse_whole(message.text or "")
        try:
            if quantity is None or not 1 <= quantity <= entry.quantity:
                raise TradeError("invalid_quantity")
            updated = await trades.add_item(actor, view.trade_id, kind, source_id, quantity)
        except _Failure as exc:
            await keep_asking(message, prompt, render_trade_quantity(entry, error_text(exc.code)))
            return
        await show_on_prompt(message, prompt, render_trade(updated), images)
        await notify_trade(message.bot, updated, TRADE_CHANGED)

    @router.message(F.text, HasPrompt("trd:edit"))
    async def trade_edit_text(message: Message, prompt: PendingPrompt) -> None:
        """✏️ da mesa: devolve o item à bolsa e põe de novo com a nova quantidade."""
        actor = message.from_user.id
        await consume_reply(message)
        PROMPTS.close(actor)
        total = int(prompt.data["total"])
        try:
            view = await _require_live(actor)
            item = _my_item(view, prompt.data["item"])
        except _Failure as exc:
            await show_on_prompt(message, prompt, render_trade_closed(error_text(exc.code)), images)
            return
        quantity = parse_whole(message.text or "")
        if quantity is None or not 1 <= quantity <= total:
            screen = render_trade(view, error_text("invalid_quantity"))
            await keep_asking(message, prompt, screen)
            return
        if quantity == item.quantity:
            await show_on_prompt(message, prompt, render_trade(view), images)
            return
        try:
            updated = await trades.remove_item(actor, view.trade_id, item.item_id)
            entry = await _source_entry(actor, item)
            if entry is None or entry.quantity < quantity:
                raise TradeError("item_unavailable")
            updated = await trades.add_item(actor, view.trade_id, item.kind, entry.id, quantity)
        except _Failure as exc:
            current = await trades.current(actor)
            screen = (
                render_trade(current, error_text(exc.code))
                if current is not None
                else render_trade_closed(error_text(exc.code))
            )
            await show_on_prompt(message, prompt, screen, images)
            return
        await show_on_prompt(message, prompt, render_trade(updated), images)
        await notify_trade(message.bot, updated, TRADE_CHANGED)

    return router


def _invite_keyboard(trade_id: UUID) -> InlineKeyboardMarkup:
    """Aceitar ou Recusar direto na mensagem do convite, sem abrir a Negociação."""
    token = pack(trade_id)
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Aceitar", callback_data=f"trd:yes:{token}"),
                InlineKeyboardButton(text="❌ Recusar", callback_data=f"trd:no:{token}"),
            ]
        ]
    )


def _open_trade_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🤝 Abrir Negociação", callback_data="trd:root")]
        ]
    )
