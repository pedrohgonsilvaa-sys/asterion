"""Leitura simples dos cosméticos escolhidos (Título, Aparência, Moldura) para o HUD."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from asterion.infrastructure.db.models import CharacterCosmeticSelection


async def selected_cosmetic_ids(session: AsyncSession, character_id: UUID) -> dict[str, str]:
    """``{"title": id, "appearance": id, "frame": id}`` só com o que está equipado."""
    rows = await session.execute(
        select(
            CharacterCosmeticSelection.cosmetic_type, CharacterCosmeticSelection.cosmetic_id
        ).where(CharacterCosmeticSelection.character_id == character_id)
    )
    return {kind: cosmetic_id for kind, cosmetic_id in rows.all()}
