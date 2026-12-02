"""Paid products: orders, webhook, server-side check, delivery and refunds (GDD §35)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select

from asterion.bot.shop_ui import render_terms, terms_text
from asterion.domain.payments import (
    CHRONICLE_PASS,
    PATRON,
    TERMS_VERSION,
    extend_patron,
    format_brl,
    new_order_nsu,
    parse_order_nsu,
    patron_cosmetics_for,
    refund_allowed,
)
from asterion.infrastructure.db.models import (
    Character,
    CharacterCosmetic,
)
from asterion.infrastructure.infinitepay import (
    PaymentCheck,
    PaymentProviderError,
    _link_url,
)

PRICES = {PATRON: 1490, CHRONICLE_PASS: 2490}
NOW = datetime(2026, 11, 20, 15, 0, tzinfo=UTC)
TEMP_TITLE = "cosmetic.title.patrono.patrono_das_cinzas"
TEMP_FRAME = "cosmetic.frame.patrono.vigilia_do_patrono"
ALIADO = "cosmetic.title.patrono.aliado_do_refugio"


class FakeProvider:
    name = "infinitepay"

    def __init__(self):
        self.links: list[dict] = []
        self.checks: list[dict] = []
        self.paid = True
        self.amount: int | None = None  # None: the order's own amount
        self.down = False

    async def create_link(self, **kwargs) -> str:
        if self.down:
            raise PaymentProviderError("down")
        self.links.append(kwargs)
        return f"https://checkout.example/{len(self.links)}"

    async def check(self, *, order_nsu, transaction_nsu, slug) -> PaymentCheck:
        self.checks.append({"order_nsu": order_nsu, "transaction_nsu": transaction_nsu})
        amount = self.amount
        if amount is None:
            amount = next(
                (link["amount_cents"] for link in self.links if link["order_nsu"] == order_nsu),
                None,
            )
        return PaymentCheck(True, self.paid, amount, amount, "pix")




def _notice(order, transaction="tx-1", **extra):
    return {
        "order_nsu": order.order_nsu,
        "transaction_nsu": transaction,
        "invoice_slug": "slug-" + transaction,
        "amount": order.amount_cents,
        **extra,
    }


async def _buy(service, actor, product=PATRON, *, now=NOW, transaction="tx-1"):
    order = await service.create_order(actor, product, TERMS_VERSION, now=now)
    assert await service.record_notice(_notice(order, transaction), now=now) == "queued"
    assert await service.confirm(order.id, now=now) == "paid"
    return order


async def _cosmetics(database, actor) -> set[str]:
    async with database[1]() as session:
        return set(
            (
                await session.scalars(
                    select(CharacterCosmetic.cosmetic_id)
                    .join(Character, Character.id == CharacterCosmetic.character_id)
                    .where(Character.telegram_id == actor)
                )
            ).all()
        )


async def _count(database, model, *where) -> int:
    async with database[1]() as session:
        return int(await session.scalar(select(func.count()).select_from(model).where(*where)))


# ---------------------------------------------------------------- pure rules


def test_order_nsu_roundtrip_and_rejects_junk():
    nsu = new_order_nsu(PATRON, 123, "ocaso")
    reference = parse_order_nsu(nsu)
    assert reference is not None
    assert (reference.product.product_id, reference.account_id, reference.server_id) == (
        PATRON,
        123,
        "ocaso",
    )
    for junk in (None, 5, "", "ast1:p:12:ocaso", "ast1:x:1:ocaso:" + "a" * 32, nsu + "z"):
        assert parse_order_nsu(junk) is None


def test_patron_stacks_from_the_later_of_now_and_until():
    assert extend_patron(NOW, None) == NOW + timedelta(days=30)
    assert extend_patron(NOW, NOW - timedelta(days=3)) == NOW + timedelta(days=30)
    assert extend_patron(NOW, NOW + timedelta(days=10)) == NOW + timedelta(days=40)


def test_patron_cosmetics_by_state():
    assert patron_cosmetics_for(NOW, None, 0) == ()
    active = patron_cosmetics_for(NOW, NOW + timedelta(days=1), 30)
    assert active == (TEMP_TITLE, TEMP_FRAME, ALIADO)
    assert len(patron_cosmetics_for(NOW, None, 360)) == 5


def test_refund_window_and_money_format():
    assert refund_allowed(NOW, NOW - timedelta(days=7), our_error=False)
    assert not refund_allowed(NOW, NOW - timedelta(days=7, seconds=1), our_error=False)
    assert refund_allowed(NOW, NOW - timedelta(days=90), our_error=True)
    assert format_brl(1490) == "R$ 14,90"
    assert format_brl(123456) == "R$ 1.234,56"


def test_link_url_from_unknown_response_shape():
    assert _link_url({"url": "https://a"}) == "https://a"
    assert _link_url({"data": {"link": "https://b"}}) == "https://b"
    assert _link_url({"url": "http://insecure"}) is None


def test_terms_and_buttons():
    text = terms_text(PATRON, 1490, 60)
    assert "📄 <b>Termos do Patrono de Asterion</b>" in text and "R$ 14,90" in text
    assert "⏳ <b>Duração</b> · <code>30 dias</code>" in text
    screen = render_terms(CHRONICLE_PASS, 2490, 60)
    buttons = [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]
    assert f"pay:b:{CHRONICLE_PASS}:{TERMS_VERSION}" in buttons
    assert all(len((data or "").encode()) <= 64 for data in buttons)


# ---------------------------------------------------------------- orders




























# ---------------------------------------------------------------- webhook endpoint




def test_benefits_shows_the_shop_only_when_open():
    from asterion.bot.benefits_ui import render_benefits

    def labels(screen):
        return {b.text for row in screen.keyboard.inline_keyboard for b in row}

    assert "🔱 Patrono" not in labels(render_benefits())
    assert "🔱 Patrono" in labels(render_benefits(shop_open=True))
