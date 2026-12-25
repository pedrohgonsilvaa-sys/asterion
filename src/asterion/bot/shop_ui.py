"""Telegram screens for Apoiar Asterion: Patrono, Passe da Crônica and orders (GDD §35)."""

from __future__ import annotations

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.payments import OrderView, ShopView
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back_home
from asterion.domain.chronicle import TIMEZONE
from asterion.domain.payments import (
    CHRONICLE_PASS,
    CREATED,
    EXPIRED,
    PAID,
    PATRON,
    PATRON_DAYS,
    PATRON_PRESTIGE,
    PATRON_TEMPORARY_COSMETICS,
    PRODUCTS,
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
    "chronicle_pass_closed": "O Passe só pode ser comprado enquanto a Crônica está aberta.",
    "chronicle_pass_active": "Seu Passe da Crônica já está ativo neste servidor.",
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
_PRODUCT_BACK = {PATRON: "pay:root", CHRONICLE_PASS: "pay:pass"}
SUPPORT_TEXT = (
    "Asterion é feito por um apaixonado por RPGs e se mantém com o apoio de quem joga. "
    "Apoiar não compra poder: nada aqui dá XP, Coroas, itens ou vantagem em combate. O que "
    "você recebe é aparência e reconhecimento."
)
PRESTIGE_TEXT = "Recompensas que ficam para sempre, conforme os dias de apoio somados:"
# Fase C3, 3ª revisão §10.4: o emoji da linha é o do tipo de recompensa.
_PRESTIGE_EMOJI = {"title": "🏅", "frame": "🖼️", "appearance": "🧥"}


def _html(*parts: str | None) -> str:
    return "\n\n".join(part for part in parts if part)


def _m(text: str) -> str:
    return f"<code>{escape(text)}</code>"


def _patron_text(price_cents: int | None) -> str:
    title, frame = (name for _, _, name in PATRON_TEMPORARY_COSMETICS)
    text = (
        f"Skin exclusiva, o título {title} e a moldura {frame} enquanto o apoio estiver ativo."
    )
    if price_cents:
        text += f" No valor de {format_brl(price_cents)} por {PATRON_DAYS} dias."
    return text


def render_shop(view: ShopView, notice: str | None = None) -> Screen:
    """Patrono de Asterion: só o Patrono; o Passe fica na Trilha da Crônica."""
    prestige = "\n".join(
        f"{_PRESTIGE_EMOJI.get(kind, '🏅')} <b>{days} dias</b> · {_m(name)}"
        for days, (_, kind, name) in PATRON_PRESTIGE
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
                [_button("📄 Termos do Patrono", f"pay:t:{PATRON}")],
                [_button("🧾 Meus Pedidos", "pay:orders")],
                *back_home("bn:root"),
            ]
        ),
        "HTML",
    )


def terms_text(product_id: str, price_cents: int, link_minutes: int) -> str:
    """Termos (Fase C3 §30 e seção Q). ``link_minutes`` fica na assinatura por compatibilidade."""
    product = PRODUCTS[product_id]
    if product_id == PATRON:
        title = "📄 <b>Termos do Patrono de Asterion</b>"
        duration = f"\n⏳ <b>Duração</b> · {_m(f'{PATRON_DAYS} dias')}"
        benefit = (
            "Skin, título e moldura exclusivos enquanto o apoio estiver ativo, e o Prestígio "
            "permanente conforme os dias somados. Não concede XP, Coroas, itens, combate nem "
            "progressão, e não pode ser trocado nem vendido no Mercado."
        )
    else:
        title = f"📄 <b>Termos do {escape(product.name)}</b>"
        duration = ""
        benefit = (
            "O Passe libera a camada Premium da Trilha desta Crônica neste servidor, "
            "inclusive nos Marcos já alcançados. Não concede XP, Coroas, itens, combate nem "
            "progressão, e não pode ser trocado nem vendido no Mercado."
        )
    refund_days = REFUND_WINDOW.days
    return _html(
        title,
        f"<i>{escape(benefit)}</i>",
        f"💰 <b>Valor</b> · {_m(format_brl(price_cents))}{duration}",
        "💳 <b>Pagamento</b>\n\n<i>Por Pix ou cartão, numa página de pagamento fora do "
        "Telegram. Assim que o pagamento é confirmado, o benefício é liberado sozinho.</i>",
        f"🔄 <b>Reembolso</b>\n\n<i>Você pode pedir reembolso em até {refund_days} dias "
        "após o pagamento, pelo suporte do jogo.</i>",
    )


def render_terms(product_id: str, price_cents: int, link_minutes: int) -> Screen:
    return Screen(
        terms_text(product_id, price_cents, link_minutes),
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
    product = "Patrono" if order.product == PATRON else order.product_name
    return Screen(
        _html(
            f"🧾 <b>Pedido do {escape(product)}</b>",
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
            "\n\n".join(blocks) if blocks else "🚫 Nenhum pedido ainda.",
        ),
        "menu.patrono",
        _keyboard(rows),
        "HTML",
    )


def render_pass(view: ShopView) -> Screen:
    """Passe da Crônica (§31.5). Sem Crônica aberta, a tela é só informativa."""
    if view.pass_active:
        current, status = "Aberta", "Ativo"
    elif view.pass_open:
        current, status = "Aberta", "Disponível"
    else:
        current, status = "Nenhuma Crônica aberta", "Indisponível"
    rows = []
    pass_price = view.prices.get(CHRONICLE_PASS)
    if view.enabled and pass_price and view.pass_open and not view.pass_active:
        rows.append([_button("📜 Comprar", f"pay:t:{CHRONICLE_PASS}")])
    rows.extend(back_home("cr:trail"))
    return Screen(
        _html(
            "📜 <b>Passe da Crônica</b>",
            "<i>O Passe libera a camada Premium da Trilha da Crônica e permite receber os "
            "benefícios Premium dos Marcos da Crônica.</i>",
            f"📜 <b>Crônica Atual</b> · {_m(current)}",
            f"✨ <b>Status</b> · {_m(status)}",
            None
            if view.pass_open
            else "<i>Uma nova Crônica aparecerá aqui quando uma temporada estiver "
            "disponível.</i>",
        ),
        _IMAGE,
        _keyboard(rows),
        "HTML",
    )
