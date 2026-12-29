"""Compra da Trilha da Crônica pelo botão: abre, recusa ativa/fechada e aceita o botão antigo."""

from types import SimpleNamespace

import pytest

from asterion.application.payments import ShopView
from asterion.bot import shop_handlers
from asterion.domain.payments import CHRONICLE_PASS


class _Payments:
    provider = object()

    def __init__(self, *, active: bool, open_: bool, price: int | None = 1490, started=True):
        self.config = SimpleNamespace(price=lambda product: price, link_minutes=60)
        self.view = ShopView(
            True, {CHRONICLE_PASS: price}, None, False, 0, (), active, open_, started
        )

    async def shop(self, actor):
        return self.view


class _Query:
    def __init__(self, data):
        self.data, self.from_user, self.message = data, SimpleNamespace(id=1), _Message()
        self.alert = None

    async def answer(self, text=None, show_alert=False):
        self.alert = text


class _Message:
    pass


async def _press(monkeypatch, data, **state):
    shown = []

    async def present(message, screen, images, *, edit=False):
        shown.append(screen)

    monkeypatch.setattr(shop_handlers, "Message", _Message)
    monkeypatch.setattr(shop_handlers, "present", present)
    router = shop_handlers.shop_router(_Payments(**state), {})
    query = _Query(data)
    await router.callback_query.handlers[0].callback(query)
    return shown, query.alert


@pytest.mark.parametrize("data", ["pay:t:chronicle_pass", "pay:pass"])
async def test_purchase_screen_opens_from_new_and_old_buttons(monkeypatch, data):
    shown, alert = await _press(monkeypatch, data, active=False, open_=True)
    assert alert is None and "Comprar Trilha da Crônica" in shown[0].text


@pytest.mark.parametrize(
    ("state", "message"),
    [
        ({"active": True, "open_": True}, "já está ativa"),
        ({"active": False, "open_": False}, "já terminou"),
        ({"active": False, "open_": True, "price": None}, "ainda não estão disponíveis"),
    ],
)
async def test_purchase_is_refused_with_a_clear_alert(monkeypatch, state, message):
    shown, alert = await _press(monkeypatch, "pay:t:chronicle_pass", **state)
    assert shown == [] and message in alert


async def test_purchase_before_the_chronicle_says_it_waits(monkeypatch):
    state = {"active": False, "open_": True}
    shown, _ = await _press(monkeypatch, "pay:t:chronicle_pass", started=False, **state)
    assert "ainda não começou" in shown[0].text
    shown, _ = await _press(monkeypatch, "pay:t:chronicle_pass", started=True, **state)
    assert "ainda não começou" not in shown[0].text
