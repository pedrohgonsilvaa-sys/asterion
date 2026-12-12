"""Ajuda dos testes do Flagelo: ``enter`` já abre a rodada (decisão de 2026-12-11)."""

from __future__ import annotations

from sqlalchemy import select

from asterion.infrastructure.db.models import FlageloRound


async def open_or_current(service, now):
    """Abre a rodada, ou devolve a que ``enter`` já abriu (sem rodada aberta, abre uma)."""
    opened = await service.open_round(now=now)
    if opened is not None:
        return opened
    async with service.sessions() as session:
        return await session.scalar(
            select(FlageloRound)
            .where(FlageloRound.state == "OPEN")
            .order_by(FlageloRound.round_number.desc())
        )
