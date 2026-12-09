"""Avisos das Marcas Vigia do Vigor, Lembrete de Recargas e Mensageiro (sem banco)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from asterion.application.legacy_mark_notices import (
    KIND_OFFER_EXPIRED,
    KIND_RECHARGE_PROMOTION,
    KIND_RECHARGE_RESPEC,
    KIND_VIGOR_FULL,
    LegacyMarkNotice,
    vigor_full_at,
)
from asterion.application.vigor import reconcile_vigor_state
from asterion.bot.legacy_mark_notices import render_legacy_notice
from asterion.domain.vigor import regen_interval

ANCHOR = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


def test_vigor_full_at_matches_the_moment_regeneration_reaches_cap() -> None:
    interval = regen_interval()
    character = SimpleNamespace(vigor=28, max_vigor=31, vigor_regen_at=ANCHOR)
    full_at = vigor_full_at(28, 31, ANCHOR, interval)

    assert full_at == ANCHOR + timedelta(seconds=3 * interval)
    # Um segundo antes ainda não está cheio; no instante exato, sim.
    reconcile_vigor_state(character, now=full_at - timedelta(seconds=1))
    assert character.vigor == 30
    reconcile_vigor_state(character, now=full_at)
    assert character.vigor == 31


def test_vigor_full_at_is_none_when_already_full_or_without_anchor() -> None:
    assert vigor_full_at(31, 31, ANCHOR, regen_interval()) is None
    assert vigor_full_at(10, 31, None, regen_interval()) is None


def test_render_vigor_full() -> None:
    notice = LegacyMarkNotice(KIND_VIGOR_FULL, 1, "k")
    assert render_legacy_notice(notice) == "⚡ Seu Vigor chegou ao máximo."


def test_render_recharge_notices_name_the_recharge() -> None:
    promo = render_legacy_notice(LegacyMarkNotice(KIND_RECHARGE_PROMOTION, 1, "k"))
    respec = render_legacy_notice(LegacyMarkNotice(KIND_RECHARGE_RESPEC, 1, "k"))
    assert "Divulgar" in promo
    assert "Redistribuição" in respec


def test_render_expired_offer_escapes_title_for_html() -> None:
    notice = LegacyMarkNotice(KIND_OFFER_EXPIRED, 1, "k", title="<b>Espada</b>")
    text = render_legacy_notice(notice)
    assert "<b>" not in text
    assert "&lt;b&gt;Espada&lt;/b&gt;" in text
