"""Telegram screens for Apoiar Asterion: Patrono, Trilha da Crônica and orders (GDD §35)."""

from __future__ import annotations

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.cosmetic_catalog import COSMETICS_BY_ID, RARITY_EMOJI
from asterion.application.payments import OrderView, ShopView
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back_home
from asterion.domain.chronicle import PREMIUM_TRACK, TIMEZONE
from asterion.domain.payments import (
    CHRONICLE_PASS,
    CREATED,
    EXPIRED,
    PAID,
    PATRON,
    PATRON_DAYS,
    PATRON_PRESTIGE,
    PATRON_TEMPORARY_COSMETICS,
    REFUND_WINDOW,
    REFUNDED,
    REVERSED,
    TERMS_VERSION,
    format_brl,
)

_IMAGE = "menu"

_ERRORS = {
    "payments_disabled": "As compras ainda não estão disponíveis.",
    "terms_outdated": "Os termos mudaram. Abra a loja de novo e leia a versão atual.",
    "chronicle_pass_closed": "A Crônica já terminou: a Trilha da Crônica não está mais à venda.",
    "chronicle_pass_active": "Sua Trilha da Crônica já está ativa neste servidor.",
    "provider_unavailable": "O pagamento está indisponível agora. Tente de novo em instantes.",
    "unknown_product": "Este produto não existe.",
}

_STATUS = {
    CREATED: "⏳ Aguardando pagamento",
    PAID: "✅ Pago",
    EXPIRED: "⌛ Expirado",
    REFUNDED: "↩️ Reembolsado",
    REVERSED: "↩️ Estornado",
}


def error_text(code: str) -> str:
    return _ERRORS.get(code, "Esta ação não está mais disponível.")


def _button(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _when(moment) -> str:
    return moment.astimezone(TIMEZONE).strftime("%d/%m/%Y %H:%M")


_TEMPORARY = " e ".join(
    f"{'Título' if kind == 'title' else 'Moldura'} {name}"
    for _, kind, name in PATRON_TEMPORARY_COSMETICS
)
_PRESTIGE_DAYS = "/".join(str(days) for days, _ in PATRON_PRESTIGE)


# Emoji e texto do andamento do pedido; o texto sai em monoespaçado.
_ORDER_STATUS = {
    CREATED: ("⏳", "Aguardando Pagamento"),
    PAID: ("✅", "Pago"),
    EXPIRED: ("⏳", "Expirado"),
    REFUNDED: ("↩️", "Reembolsado"),
    REVERSED: ("↩️", "Estornado"),
}
# Cada produto tem a sua lista de pedidos: (botão dos pedidos, tela para onde se volta).
_ORDERS_DATA = {PATRON: "pay:orders", CHRONICLE_PASS: "pay:orders:pass"}
_ORDERS_BACK = {PATRON: "pay:root", CHRONICLE_PASS: "cr:trail"}
_PRODUCT_BACK = _ORDERS_BACK
SUPPORT_TEXT = (
    "Asterion é feito por um apaixonado por RPGs e se mantém com o apoio de quem joga. "
    "Apoiar não compra poder: nada aqui dá XP, Coroas, itens ou vantagem em combate. O que "
    "você recebe é aparência e reconhecimento."
)
PRESTIGE_TEXT = (
    "O Refúgio não esquece quem ajuda a manter a chama acesa. Os dias de apoio se somam, mesmo "
    "com pausas, e cada marca alcançada rende um cosmético que fica com você para sempre."
)
PASS_WAITING_TEXT = (
    "A Crônica ainda não começou; veja a data em Eventos › Crônica. Se você comprar agora, a "
    "Trilha da Crônica fica guardada na sua conta e passa a valer quando ela começar."
)
ORDERS_EMPTY_TEXT = (
    "O livro de contas do Refúgio ainda não guarda nenhum pedido seu. Quando você fizer uma "
    "compra, ela aparece aqui com a data, o valor e o andamento."
)
PASS_SUPPORT_TEXT = (
    "Asterion é feito por um apaixonado por RPGs e se mantém com o apoio de quem joga. A Trilha "
    "Premium não compra poder: nada aqui dá XP, Coroas, itens ou vantagem em combate. O que "
    "você recebe é aparência e reconhecimento."
)
# Fase C3, 3ª revisão §10.4: o emoji da linha é o do tipo de recompensa.
_PRESTIGE_EMOJI = {"title": "🏅", "frame": "🖼️", "appearance": "🧥"}


def _html(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def _m(text: str) -> str:
    return f"<code>{escape(text)}</code>"


def _patron_text(price_cents: int | None) -> str:
    title, frame = (name for _, _, name in PATRON_TEMPORARY_COSMETICS)
    text = f"O título {title} e a moldura {frame} enquanto o apoio estiver ativo."
    if price_cents:
        text += f" No valor de {format_brl(price_cents)} por {PATRON_DAYS} dias."
    return text


def render_shop(view: ShopView, notice: str | None = None) -> Screen:
    """Patrono de Asterion: só o Patrono; a Trilha da Crônica fica na Trilha da Crônica."""
    prestige = "\n\n".join(
        f"{_PRESTIGE_EMOJI.get(kind, '🏅')} <b>{days} dias</b>\n"
        f"{RARITY_EMOJI[COSMETICS_BY_ID[cosmetic_id].rarity]} {_m(name)}"
        for days, (cosmetic_id, kind, name) in PATRON_PRESTIGE
    )
    return Screen(
        _html(
            "👑 <b>Patrono de Asterion</b>",
            f"<i>{escape(SUPPORT_TEXT)}</i>",
            f"<i>{escape(_patron_text(view.prices.get(PATRON)))}</i>",
            f"🏅 <b>Prestígio</b>\n\n<i>{escape(PRESTIGE_TEXT)}</i>\n\n{prestige}",
            escape(notice) if notice else None,
        ),
        "menu.patrono",
        _keyboard(
            [
                [_button("🛒 Comprar Patrono", f"pay:t:{PATRON}")],
                [_button("🧾 Meus Pedidos", "pay:orders")],
                *back_home("bn:root"),
            ]
        ),
        "HTML",
    )


def terms_text(
    product_id: str, price_cents: int, link_minutes: int, *, started: bool = True
) -> str:
    """Tela de compra, com os termos. ``link_minutes`` fica na assinatura por compatibilidade."""
    price = format_brl(price_cents)
    payment = (
        "💳 <b>Pagamento</b>\n\n<i>Por Pix ou cartão, numa página de pagamento fora do "
        "Telegram. Assim que o pagamento é confirmado, o benefício é liberado sozinho. Você "
        f"pode pedir reembolso em até {REFUND_WINDOW.days} dias após o pagamento, pelo suporte "
        "do jogo.</i>"
    )
    if product_id == PATRON:
        return _html(
            "🛒 <b>Comprar Patrono</b>",
            "<i>Título e moldura exclusivos enquanto o apoio estiver ativo, e o Prestígio "
            "permanente conforme os dias somados. Não concede XP, Coroas, itens, combate nem "
            "progressão, e não pode ser trocado nem vendido no Mercado.</i>",
            f"💰 <b>Valor</b> · {_m(price)}\n⏳ <b>Duração</b> · {_m(f'{PATRON_DAYS} dias')}",
            payment,
        )
    return _html(
        "🛒 <b>Comprar Trilha da Crônica</b>",
        f"<i>{escape(PASS_SUPPORT_TEXT)}</i>",
        f"<i>Libera os {len(PREMIUM_TRACK)} Marcos Premium desta Crônica, inclusive os já "
        f"alcançados. No valor de {price}, em pagamento único, válido só para esta Crônica.</i>",
        None if started else f"<i>{escape(PASS_WAITING_TEXT)}</i>",
        payment,
    )


def render_terms(
    product_id: str, price_cents: int, link_minutes: int, *, started: bool = True
) -> Screen:
    return Screen(
        terms_text(product_id, price_cents, link_minutes, started=started),
        "menu.patrono",
        _keyboard(
            [
                [_button("✅ Aceitar", f"pay:b:{product_id}:{TERMS_VERSION}")],
                *back_home(_PRODUCT_BACK[product_id]),
            ]
        ),
        "HTML",
    )


def render_checkout(order: OrderView) -> Screen:
    """Pedido criado (§31.4)."""
    rows = []
    if order.checkout_url:
        rows.append([InlineKeyboardButton(text="💳 Pagar", url=order.checkout_url)])
    rows.append([_button("🧾 Meus Pedidos", _ORDERS_DATA[order.product])])
    rows.extend(back_home(_PRODUCT_BACK[order.product]))
    product = "do Patrono" if order.product == PATRON else "da Trilha da Crônica"
    return Screen(
        _html(
            f"🧾 <b>Pedido {product}</b>",
            "<i>Pague pelo checkout para concluir a compra. O benefício será liberado "
            "automaticamente quando o pagamento for confirmado.</i>",
            f"💰 <b>Valor</b> · {_m(format_brl(order.amount_cents))}\n"
            f"⏳ {_m('Aguardando Pagamento')}",
        ),
        _IMAGE,
        _keyboard(rows),
        "HTML",
    )


ORDERS_TEXT = (
    "Suas compras e o andamento de cada uma. Dúvidas ou reembolso: fale com o suporte do jogo."
)


def render_orders(orders: list[OrderView], now, product: str = PATRON) -> Screen:
    """Meus Pedidos de um produto só: data, valor e andamento, um pedido por bloco."""
    blocks = []
    pay_url = None
    for order in orders:
        if order.product != product:
            continue
        emoji, label = _ORDER_STATUS.get(order.status, ("🧾", order.status))
        if order.status == PAID and order.grant_error:
            label += " · Liberação Pendente"
        local = order.created_at.astimezone(TIMEZONE)
        blocks.append(
            f"📅 <b>{local:%d/%m/%Y, %H:%M}</b>\n"
            f"💰 {escape(format_brl(order.amount_cents))}\n"
            f"{emoji} {_m(label)}"
        )
        if (
            pay_url is None
            and order.status == CREATED
            and order.checkout_url
            and order.expires_at is not None
            and order.expires_at > now
        ):
            pay_url = order.checkout_url
    rows = []
    if pay_url:
        rows.append([InlineKeyboardButton(text="💳 Pagar", url=pay_url)])
    rows.extend(back_home(_ORDERS_BACK[product]))
    return Screen(
        _html(
            "🧾 <b>Meus Pedidos</b>",
            f"<i>{escape(ORDERS_TEXT)}</i>",
            "\n\n".join(blocks) if blocks else f"<i>{escape(ORDERS_EMPTY_TEXT)}</i>",
        ),
        "menu.patrono",
        _keyboard(rows),
        "HTML",
    )
