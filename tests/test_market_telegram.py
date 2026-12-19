"""Telegram flows for Mercado, Loja Pessoal and Negociação (GDD v1.6.0 §28, §29)."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from aiogram.methods import AnswerCallbackQuery, EditMessageText, GetMe, SendMessage
from aiogram.types import Chat, User
from aiogram.types import Message as TelegramMessage

from asterion.application.market import MarketError, MarketService
from asterion.application.trades import TradeService
from asterion.bot.guilds_ui import pack
from asterion.bot.market_handlers import market_router
from asterion.bot.market_ui import (
    ERROR_FALLBACK,
    ERROR_MESSAGES,
    LISTING_PRICE_PROMPT,
    SEARCH_PROMPT,
    TRADE_START_PROMPT,
    error_text,
    parse_whole,
)
from asterion.bot.text_prompt import PROMPTS
from tests.test_guilds_telegram import _button, _message_update, callback_update
from tests.test_market import BUYER, SELLER, _give_equipment, _give_material, _material_total, _seed


class _Client:
    def __init__(self, database, chat_id=None, topic_id=None, fail_community=False):
        self.market = MarketService(database[1], "ocaso")
        self.trades = TradeService(database[1], "ocaso")
        self.dispatcher = Dispatcher(disable_fsm=True)
        self.dispatcher.include_router(
            market_router(
                self.market,
                self.trades,
                {},
                community_chat_id=chat_id,
                community_topic_id=topic_id,
            )
        )
        self.bot = Bot("123456:local-test-token")
        self.update_id = 0
        self.ids = iter(range(5000, 6000))
        self.sent = []

        async def respond(_bot, method, **_kwargs):
            if isinstance(method, GetMe):
                return User(id=123456, is_bot=True, first_name="Asterion", username="asterion_bot")
            if isinstance(method, (SendMessage, EditMessageText)):
                chat = getattr(method, "chat_id", None)
                if isinstance(method, SendMessage):
                    if fail_community and chat == chat_id:
                        from aiogram.exceptions import TelegramBadRequest

                        raise TelegramBadRequest(method=method, message="chat not found")
                    self.sent.append(method)
                return TelegramMessage(
                    message_id=getattr(method, "message_id", None) or next(self.ids),
                    date=1,
                    chat=Chat(id=chat or 1, type="private"),
                    from_user=User(id=123456, is_bot=True, first_name="Asterion"),
                    text=method.text,
                )
            return True

        self.bot.session.make_request = AsyncMock(side_effect=respond)

    async def click(self, actor, data):
        self.update_id += 1
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, actor=actor, update_id=self.update_id)
        )
        return self._screen_of(actor)

    async def say(self, actor, text, reply_prompt=None):
        self.update_id += 1
        reply = None
        if reply_prompt is not None:
            reply = {
                "message_id": 700,
                "date": 1,
                "chat": {"id": actor, "type": "private"},
                "from": {"id": 123456, "is_bot": True, "first_name": "Asterion"},
                "text": reply_prompt,
            }
        await self.dispatcher.feed_raw_update(
            self.bot,
            _message_update(text, actor=actor, update_id=self.update_id, reply_to=reply),
        )
        return self._screen_of(actor)

    def toasts(self):
        """Textos dos avisos de botão (toast e popup), na ordem."""
        return [
            call.args[1].text
            for call in self.bot.session.make_request.call_args_list
            if isinstance(call.args[1], AnswerCallbackQuery) and call.args[1].text
        ]

    def new_messages(self, actor):
        """Mensagens novas enviadas ao jogador (a Fase C3 só edita a tela)."""
        return [
            call.args[1]
            for call in self.bot.session.make_request.call_args_list
            if isinstance(call.args[1], SendMessage) and call.args[1].chat_id == actor
        ]

    def _screen_of(self, actor):
        """The last screen shown to this player, skipping notices sent to the other one."""
        for call in reversed(self.bot.session.make_request.call_args_list):
            method = call.args[1]
            if isinstance(method, (SendMessage, EditMessageText)) and method.chat_id == actor:
                return method
        return None


def test_parse_whole_accepts_only_whole_numbers():
    assert parse_whole("1.000") == 1000
    assert parse_whole(" 15 ") == 15
    assert parse_whole("-3") is None
    assert parse_whole("1,5") is None
    assert parse_whole("9" * 20) is None


def test_every_known_error_has_a_message():
    assert error_text("not_a_code") == ERROR_FALLBACK
    assert all(message for message in ERROR_MESSAGES.values())


def _last_two(screen):
    return [b.text for row in screen.reply_markup.inline_keyboard for b in row][-2:]


@pytest.fixture(autouse=True)
def _clear_prompts():
    PROMPTS._items.clear()
    yield
    PROMPTS._items.clear()


@pytest.mark.asyncio
async def test_sell_search_and_buy_flow(database):
    await _seed(database)
    client = _Client(database)
    stack = await _give_material(database, SELLER, 10)

    screen = await client.click(SELLER, "mkt:mine")
    assert "🏪 <b>Loja Pessoal</b>" in screen.text
    assert "🧾 <b>Itens à Venda</b> · <code>0/6</code>" in screen.text
    assert "🛠️ <b>Serviços Oferecidos</b> · <code>0/3</code>" in screen.text
    assert "🏷️ <b>Código</b> · <code>" in screen.text
    assert "Editar Loja" not in str(screen.reply_markup)
    assert "Anúncios" not in str(screen.reply_markup)
    assert _last_two(screen) == ["↩️ Retornar", "🏠 Menu Principal"]
    labels = [b.text for row in screen.reply_markup.inline_keyboard for b in row]
    assert labels[:5] == [
        "📦 Vender",
        "🛠️ Serviços",
        "📣 Divulgar",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]
    divulgar = next(
        b for row in screen.reply_markup.inline_keyboard for b in row if "Divulgar" in b.text
    )
    assert divulgar.callback_data == "mkt:promote" and divulgar.url is None

    # Vender: filtro da Mochila, sem a linha de Anúncios (Fase C3).
    screen = await client.click(SELLER, "mkt:add")
    assert "📦 <b>Vender</b>" in screen.text
    assert "🔎 <b>Filtro</b> · <code>Todos</code>" in screen.text
    assert "📦 <b>Anúncios</b>" not in screen.text
    # A Página aparece sempre, como no Inventário.
    assert "📄 <b>Página</b> · <code>1/1</code>" in screen.text
    assert "🗳️ <b>Espaço</b> · <code>" in screen.text
    assert "📋 Todos" not in str(screen.reply_markup)

    # Novo Anúncio: quantidade e preço digitados no chat editam a mesma tela.
    screen = await client.click(SELLER, f"mkt:pick:m:{pack(stack)}:10")
    assert "📋 <b>Novo Anúncio</b>" in screen.text
    assert "📦 <b>Disponível</b> · <code>×10</code>" in screen.text
    assert "Validade" not in screen.text
    screen = await client.say(SELLER, "11")
    assert "<i>Quantidade inválida.</i>" in screen.text and "Envie no chat" not in screen.text
    screen = await client.say(SELLER, "4")
    assert "📦 <b>Quantidade</b> · <code>×4</code>" in screen.text
    assert LISTING_PRICE_PROMPT in screen.text
    screen = await client.say(SELLER, "100")
    assert "📋 <b>Confirmar Anúncio</b>" in screen.text
    assert (
        "📦 <b>Quantidade</b> · <code>×4</code>\n🪙 <b>Preço</b> · <code>100 Coroas (un.)</code>"
    ) in screen.text
    screen = await client.click(SELLER, _button(screen, "✅ Confirmar"))
    assert "🏪 <b>Loja Pessoal</b>" in screen.text and "Oferta criada" not in screen.text
    assert (
        "🏷️ <b>Tipo</b> · <code>Material</code>\n"
        "📦 <b>Quantidade</b> · <code>4</code>\n"
        "🪙 <b>Preço</b> · <code>100 Coroas (un.)</code>"
    ) in screen.text
    assert "×4" not in screen.text
    assert client.toasts()[-1] == "✅ Anúncio criado."
    assert await _material_total(database, SELLER) == 6

    # Lojas: código errado vira aviso na tela, no lugar do pedido.
    code = (await client.market.my_shop(SELLER)).code
    screen = await client.click(BUYER, "mkt:search")
    assert "🔎 <b>Lojas</b>" in screen.text
    assert screen.text.endswith(SEARCH_PROMPT)
    screen = await client.say(BUYER, "ZZZZZZ")
    assert "<i>Loja indisponível ou código inválido." in screen.text
    assert "Envie no chat" not in screen.text
    screen = await client.say(BUYER, code)
    assert "🏪 <b>Loja de Vendedor</b>" in screen.text
    assert (
        "· <code>×4</code>\n🏷️ <b>Tipo</b> · <code>Material</code>\n"
        "🪙 <b>Preço</b> · <code>100 Coroas (un.)</code>"
    ) in screen.text
    listing = (await client.market.find_shop(BUYER, code)).listings[0]

    # Item à venda e quantidade da compra na mesma tela.
    screen = await client.click(BUYER, f"mkt:l:{pack(listing.listing_id)}")
    assert screen.text.startswith("🧱 <b>")  # o emoji do próprio item, não o carrinho
    screen = await client.click(BUYER, _button(screen, "🛒 Comprar"))
    assert "Há 4 à venda." in screen.text
    screen = await client.say(BUYER, "9")
    assert "<i>Quantidade inválida.</i>" in screen.text
    screen = await client.say(BUYER, "2")
    assert "🧾 <b>Confirmar Compra</b>" in screen.text
    assert "💰 <b>Total</b> · <code>200 Coroas</code>" in screen.text

    screen = await client.click(BUYER, _button(screen, "✅ Confirmar"))
    assert "✅ <b>Compra Concluída</b>" in screen.text
    assert "💰 <b>Total Pago</b> · <code>200 Coroas</code>" in screen.text
    assert await _material_total(database, BUYER) == 2
    sale = [item for item in client.sent if item.chat_id == SELLER]
    assert sale and "Você recebeu <b>190 Coroas</b> (taxa 10 Coroas)." in sale[-1].text
    assert sale[-1].text.startswith("<i>") and sale[-1].text.endswith("</i>")
    screen = await client.click(BUYER, _button(screen, "🏪 Voltar à Loja"))
    assert "🏪 <b>Loja de Vendedor</b>" in screen.text

    # Editar Preço: pedido na mesma tela; depois volta para a Loja Pessoal.
    screen = await client.click(SELLER, f"mkt:eprice:{pack(listing.listing_id)}")
    assert "✏️ <b>Editar Item</b>" in screen.text
    assert "📦 <b>Quantidade</b> · <code>×2</code>" in screen.text  # 4 anunciados, 2 vendidos
    assert "🪙 <b>Preço Atual</b>" in screen.text
    assert [b.text for b in screen.reply_markup.inline_keyboard[0]] == ["➕", "➖"]
    screen = await client.say(SELLER, "abc")
    assert "<i>O preço precisa ser de pelo menos 1 Coroa.</i>" in screen.text
    screen = await client.say(SELLER, "30")
    assert "🏪 <b>Loja Pessoal</b>" in screen.text and "<b>#1</b>" in screen.text
    assert "#1 🧱" in str(screen.reply_markup)
    assert (await client.market.listing(SELLER, listing.listing_id)).unit_price == 30

    # Nenhuma tela do Mercado abre mensagem nova nem mostra "Ref:".
    for actor in (SELLER, BUYER):
        assert not [item for item in client.new_messages(actor) if "Ref:" in item.text]
        assert not [item for item in client.new_messages(actor) if item.reply_markup]


@pytest.mark.asyncio
async def test_price_change_shows_the_current_offer(database):
    await _seed(database)
    client = _Client(database)
    stack = await _give_material(database, SELLER, 5)
    listing = await client.market.create_listing(SELLER, "material", stack, 5, 10)
    preview = await client.market.prepare_purchase(BUYER, listing.listing_id, 1)
    await client.market.edit_price(SELLER, listing.listing_id, 25)
    screen = await client.click(BUYER, f"mkt:cp:{pack(preview.purchase_id)}")
    # Erro de botão: a tela volta ao anúncio e o motivo sai em popup.
    assert "25 Coroas (un.)" in screen.text
    assert client.toasts()[-1] == ERROR_MESSAGES["offer_updated"]
    assert await _material_total(database, BUYER) == 0


@pytest.mark.asyncio
async def test_edit_item_plus_minus_changes_quantity_and_remove_is_direct(database):
    await _seed(database)
    client = _Client(database)
    stack = await _give_material(database, SELLER, 5)
    listing = await client.market.create_listing(SELLER, "material", stack, 3, 10)
    token = pack(listing.listing_id)
    assert await _material_total(database, SELLER) == 2
    await client.click(SELLER, f"mkt:eprice:{token}")
    screen = await client.click(SELLER, f"mkt:qp:{token}")
    assert "📦 <b>Quantidade</b> · <code>×4</code>" in screen.text
    assert await _material_total(database, SELLER) == 1
    screen = await client.click(SELLER, f"mkt:qm:{token}")
    screen = await client.click(SELLER, f"mkt:qm:{token}")
    assert "📦 <b>Quantidade</b> · <code>×2</code>" in screen.text
    assert await _material_total(database, SELLER) == 3
    # Nunca abaixo de 1: para tirar tudo, remove-se o anúncio.
    await client.click(SELLER, f"mkt:qm:{token}")
    await client.click(SELLER, f"mkt:qm:{token}")
    assert (await client.market.listing(SELLER, listing.listing_id)).remaining == 1
    # Remover: direto, sem tela de confirmação; a unidade volta para a bolsa.
    screen = await client.click(SELLER, f"mkt:rm:{token}")
    assert "🏪 <b>Loja Pessoal</b>" in screen.text and "<b>#1</b>" not in screen.text
    assert await _material_total(database, SELLER) == 5


@pytest.mark.asyncio
async def test_plus_without_units_in_the_bag_is_refused(database):
    await _seed(database)
    client = _Client(database)
    stack = await _give_material(database, SELLER, 2)
    listing = await client.market.create_listing(SELLER, "material", stack, 2, 10)
    with pytest.raises(MarketError) as exc:
        await client.market.change_quantity(SELLER, listing.listing_id, 1)
    assert exc.value.code == "quantity_unavailable"


@pytest.mark.asyncio
async def test_promote_posts_the_shop_card_with_an_open_shop_link(database):
    await _seed(database)
    client = _Client(database, chat_id=-1001, topic_id=77)
    stack = await _give_material(database, SELLER, 5)
    await client.market.create_listing(SELLER, "material", stack, 2, 10)
    await client.click(SELLER, "mkt:promote")
    post = next(item for item in client.sent if item.chat_id == -1001)
    assert post.message_thread_id == 77 and post.parse_mode == "HTML"
    assert post.text.startswith("🏪 <b>Loja de ")
    assert (
        "🏷️ <b>Tipo</b> · <code>Material</code>\n📦 <b>Quantidade</b> · <code>2</code>\n"
        "🪙 <b>Preço</b> · <code>10 Coroas (un.)</code>"
    ) in post.text
    assert "<b>#1</b> " in post.text
    assert "×2" not in post.text
    assert "Código" not in post.text
    assert post.reply_markup.inline_keyboard[0][0].url.startswith(
        "https://t.me/asterion_bot?start=shop_"
    )
    assert "divulgada" in client.toasts()[-1]


@pytest.mark.asyncio
async def test_refused_post_does_not_spend_the_cooldown(database):
    await _seed(database)
    client = _Client(database, chat_id=-1001, topic_id=77, fail_community=True)
    await client.click(SELLER, "mkt:promote")
    assert (await client.market.my_shop(SELLER)).promotion_available_at is None


@pytest.mark.asyncio
async def test_sell_list_is_alphabetical_then_by_rarity_with_stats(database):
    await _seed(database)
    client = _Client(database)
    await _give_equipment(database, SELLER, rarity="Raro", payload={"item_name": "Lâmina"})
    await _give_equipment(database, SELLER, rarity="Comum", payload={"item_name": "Lâmina"})
    await _give_material(database, SELLER, 3)
    screen = await client.click(SELLER, "mkt:add")
    assert screen.text.index("⚪") < screen.text.index("🔵") or "🔵" not in screen.text
    assert "· <code>×1</code>" in screen.text  # equipamento também mostra ×1
    assert "🗳️ <b>Espaço</b>" in screen.text


@pytest.mark.asyncio
async def test_weapon_listing_shows_its_type_in_the_personal_shop(database):
    await _seed(database)
    client = _Client(database)
    item = await _give_equipment(
        database,
        SELLER,
        payload={
            "item_name": "Arma do Caminhante",
            "weapon_type_id": "weapon.type.tdo.arma_caminhante",
        },
    )
    await client.click(SELLER, f"mkt:pick:e:{pack(item)}:1")
    screen = await client.say(SELLER, "100")
    await client.click(SELLER, _button(screen, "✅ Confirmar"))
    screen = await client.click(SELLER, "mkt:mine")
    assert (
        "🏷️ <b>Tipo</b> · <code>Espada</code>\n"
        "📦 <b>Quantidade</b> · <code>1</code>\n"
        "🪙 <b>Preço</b>"
    ) in screen.text


def test_armor_listing_type_is_its_class():
    from datetime import UTC, datetime
    from uuid import uuid4

    from asterion.application.market import ListingView
    from asterion.bot.market_ui import listing_type

    def row(slot, name, armor_class=None):
        payload = {"item_name": name}
        if armor_class:
            payload["armor_class"] = armor_class
        return ListingView(
            uuid4(),
            "equipment",
            name,
            "Raro",
            1,
            1,
            10,
            1,
            datetime.now(UTC),
            item_snapshot={"slot": slot, "payload": payload},
        )

    assert listing_type(row("Torso", "Veste do Caminhante")) == "Veste"
    assert listing_type(row("Torso", "Peitoral", "pesada")) == "Pesada"
    assert listing_type(row("Cabeça", "Elmo", "media")) == "Média"
    assert listing_type(row("Pés", "Botas", "leve")) == "Leve"


@pytest.mark.asyncio
async def test_mythic_listing_goes_straight_and_purchase_keeps_the_extra_screen(database):
    await _seed(database)
    client = _Client(database)
    item = await _give_equipment(database, SELLER, rarity="Mítico")
    screen = await client.click(SELLER, f"mkt:pick:e:{pack(item)}:1")
    assert LISTING_PRICE_PROMPT in screen.text
    assert "🔴 <b>Raridade</b> · <code>Mítico</code>" in screen.text
    screen = await client.say(SELLER, "500")
    assert "Confirmar Anúncio" in screen.text
    screen = await client.click(SELLER, _button(screen, "✅ Confirmar"))
    # v1.35: o anúncio de item Mítico não pede confirmação extra.
    assert "Item Mítico" not in screen.text
    assert "🏪 <b>Loja Pessoal</b>" in screen.text
    listing = (await client.market.my_shop(SELLER)).listings[0]
    screen = await client.click(BUYER, f"mkt:buy:{pack(listing.listing_id)}:1")
    screen = await client.click(BUYER, _button(screen, "✅ Confirmar"))
    assert "confirmação final" in screen.text
    screen = await client.click(BUYER, _button(screen, "✅ Confirmar"))
    assert "Compra Concluída" in screen.text


@pytest.mark.asyncio
async def test_deep_link_resolves_the_code_on_the_server(database):
    await _seed(database)
    client = _Client(database)
    code = (await client.market.my_shop(SELLER)).code
    screen = await client.say(BUYER, f"/start shop_{code}")
    assert "Loja de Vendedor" in screen.text
    await client.say(BUYER, "/start shop_INVALIDO")
    assert (
        client.bot.session.make_request.call_args[0][1].text == (ERROR_MESSAGES["shop_unavailable"])
    )


@pytest.mark.asyncio
async def test_trade_flow_with_two_confirmations(database):
    await _seed(database)
    client = _Client(database)
    stack = await _give_material(database, SELLER, 3)

    screen = await client.click(SELLER, "trd:root")
    assert "🤝 <b>Negociação</b>" in screen.text
    assert "O convite fica aberto por 5 minutos" in screen.text
    assert screen.text.endswith(TRADE_START_PROMPT)
    screen = await client.say(SELLER, "ninguem-existe")
    assert "<i>Personagem não encontrado" in screen.text and "Envie no chat" not in screen.text
    screen = await client.say(SELLER, "comprador")
    assert "Aguardando <b>Comprador</b>" in screen.text
    assert any(item.chat_id == BUYER and "convite" in item.text for item in client.sent)

    screen = await client.click(BUYER, "trd:root")
    screen = await client.click(BUYER, _button(screen, "✅ Aceitar"))
    assert "🤝 <b>Negociação</b>" in screen.text and "<b>Vendedor</b>" in screen.text
    assert "<i>Vazio</i>" in screen.text and "➖" not in screen.text

    # Quantidade pedida na mesma tela, sem mensagem nova.
    screen = await client.click(SELLER, "trd:add")
    assert "➕ <b>Adicionar à Troca</b>" in screen.text
    screen = await client.click(SELLER, f"trd:pick:m:{pack(stack)}:3")
    assert "Você tem 3." in screen.text
    screen = await client.say(SELLER, "2")
    assert "<code>×2</code>" in screen.text
    assert "➖ Retirar" not in str(screen.reply_markup)

    # ✏️ muda a quantidade na própria mesa.
    screen = await client.click(SELLER, _button(screen, "✏️"))
    assert "Envie no chat a nova quantidade, usando apenas números. Você tem 3.</i>" in screen.text
    screen = await client.say(SELLER, "3")
    assert "<code>×3</code>" in screen.text
    assert not client.new_messages(SELLER) or all(
        "Ref:" not in item.text for item in client.new_messages(SELLER)
    )

    for actor, label in (
        (SELLER, "✅ Confirmar"),
        (BUYER, "✅ Confirmar"),
        (SELLER, "✅ Confirmar"),
    ):
        screen = await client.click(actor, "trd:root")
        await client.click(actor, _button(screen, label))
    screen = await client.click(BUYER, "trd:root")
    screen = await client.click(BUYER, _button(screen, "✅ Confirmar"))
    assert "Negociação concluída" in screen.text
    assert await _material_total(database, BUYER) == 3


@pytest.mark.asyncio
async def test_trade_item_leaves_the_table_with_the_block_button(database):
    await _seed(database)
    client = _Client(database)
    stack = await _give_material(database, SELLER, 3)
    view = await client.trades.invite(SELLER, "comprador")
    await client.trades.respond(BUYER, view.trade_id, accept=True)
    await client.trades.add_item(SELLER, view.trade_id, "material", stack, 2)
    screen = await client.click(SELLER, "trd:root")
    assert "🚫" in [b.text for row in screen.reply_markup.inline_keyboard for b in row]
    screen = await client.click(SELLER, _button(screen, "🚫"))
    assert "<i>Vazio</i>" in screen.text
    assert await _material_total(database, SELLER) == 3


@pytest.mark.asyncio
async def test_forged_trade_id_is_rejected_by_the_server(database):
    await _seed(database)
    client = _Client(database)
    view = await client.trades.invite(SELLER, "comprador")
    await client.click(SELLER + 2, f"trd:x:{pack(view.trade_id)}")
    assert (await client.trades.current(SELLER)).status == "invited"
