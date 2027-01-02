"""Marcas da missão da Crônica para testes que começam no meio do capítulo."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.dialects.postgresql import insert

from asterion.domain.chronicle import CHRONICLE_ID, ObjectiveKind, objectives_of
from asterion.domain.chronicle_flow import accept_id, choice_id
from asterion.infrastructure.db.models import Character, ChronicleCompletion

MOMENT = datetime(2026, 11, 10, 12, 0, tzinfo=UTC)


async def mark(database, character_id, *flags, server="ocaso", moment=MOMENT):
    """Grava marcas direto, sem pontos de Trilha."""
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        for flag in flags:
            await session.execute(
                insert(ChronicleCompletion)
                .values(
                    character_id=character_id,
                    chronicle_id=CHRONICLE_ID,
                    objective_id=flag,
                    account_id=character.telegram_id,
                    server_id=server,
                    completed_at=moment,
                )
                .on_conflict_do_nothing()
            )


def before_fight(chapter: int) -> list[str]:
    """Aceite, descoberta, escolha e leituras: o que a missão pede antes da luta."""
    earlier = (ObjectiveKind.DESBRAVAR, ObjectiveKind.EVIDENCE)
    return [accept_id(chapter), choice_id(chapter, 0)] + [
        item.objective_id for item in objectives_of(chapter) if item.kind in earlier
    ]


async def ready_to_fight(database, character_id):
    await mark(database, character_id, *(f for n in range(1, 9) for f in before_fight(n)))
