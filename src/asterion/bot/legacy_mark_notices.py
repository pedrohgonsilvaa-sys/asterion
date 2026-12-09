"""Textos e envio dos avisos de Marcas de Legado pela Outbox (GDD §16.1)."""

from __future__ import annotations

from datetime import UTC, datetime
from html import escape

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.legacy_mark_notices import (
    KIND_OFFER_EXPIRED,
    KIND_RECHARGE_PROMOTION,
    KIND_RECHARGE_RESPEC,
    KIND_VIGOR_FULL,
    LegacyMarkNotice,
    collect_legacy_mark_notices,
)
from asterion.bot.telegram_outbox import OutboundTelegram, TelegramOutbox

_PARSE_MODE = "HTML"


def render_legacy_notice(notice: LegacyMarkNotice) -> str:
    if notice.kind == KIND_VIGOR_FULL:
        return "⚡ Seu Vigor chegou ao máximo."
    if notice.kind == KIND_RECHARGE_PROMOTION:
        return "📣 A Recarga de Divulgar da sua Loja terminou. Você já pode divulgar de novo."
    if notice.kind == KIND_RECHARGE_RESPEC:
        return "🔁 A Recarga de Redistribuição terminou. Você já pode redistribuir suas Marcas."
    if notice.kind == KIND_OFFER_EXPIRED:
        name = escape(notice.title or "sem título")
        return f"📦 Sua oferta «{name}» expirou e os itens voltaram para você."
    raise ValueError(f"Unknown legacy mark notice kind: {notice.kind}")


async def enqueue_legacy_mark_notices(
    outbox: TelegramOutbox,
    sessions: async_sessionmaker[AsyncSession],
    server_id: str,
    *,
    now: datetime | None = None,
) -> int:
    """Coleta os avisos vencidos e grava na Outbox. Devolve quantos eram novos."""
    current = now or datetime.now(UTC)
    notices = await collect_legacy_mark_notices(sessions, server_id, now=current)
    if not notices:
        return 0
    return await outbox.send_many(
        OutboundTelegram(
            chat_id=notice.telegram_id,
            text=render_legacy_notice(notice),
            dedup_key=notice.dedup_key,
            parse_mode=_PARSE_MODE,
        )
        for notice in notices
    )
