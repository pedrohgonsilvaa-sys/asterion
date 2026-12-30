"""Entrega de XP e materiais dos Feitos e contagem das Masmorras concluídas (Fase C1).

Conquistar o Feito só grava a linha; XP, materiais e cosmético saem quando o jogador o
conclui (``claim_achievement``). A
entrega é idempotente por ``RewardEvent`` (uma por personagem e Feito).
"""

from __future__ import annotations

from hashlib import sha256
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from asterion.application.cosmetic_catalog import COSMETICS
from asterion.application.item_escrow import return_to_owner
from asterion.domain.achievement_rewards import ACHIEVEMENT_REWARDS, reward_materials
from asterion.infrastructure.db.models import (
    Achievement,
    Character,
    CharacterCosmetic,
    DungeonRun,
    DungeonRunMember,
    OutboxMessage,
    RewardComponent,
    RewardEvent,
)

NOTICE_TOPIC = "achievement.community_notice"
# Feitos de repetição (Fase C1 §10.5): concluir as duas Masmorras da Região 10 vezes cada.
REPEATED_CLEARS_REQUIRED = 10


def _source_id(character_id: UUID, achievement_id: str) -> str:
    source_id = f"achievement:{character_id}:{achievement_id}"
    if len(source_id) <= 96:
        return source_id
    return f"achievement:{character_id}:{sha256(achievement_id.encode()).hexdigest()[:40]}"


async def _grant_cosmetic(
    session: AsyncSession, character_id: UUID, achievement_id: str
) -> None:
    """Concede os cosméticos ligados ao Feito (idempotente)."""
    for cosmetic in COSMETICS:
        if cosmetic.achievement_id != achievement_id:
            continue
        await session.execute(
            pg_insert(CharacterCosmetic)
            .values(
                character_id=character_id,
                cosmetic_id=cosmetic.cosmetic_id,
                cosmetic_type=cosmetic.cosmetic_type,
                source_achievement_id=achievement_id,
            )
            .on_conflict_do_nothing(
                index_elements=[CharacterCosmetic.character_id, CharacterCosmetic.cosmetic_id]
            )
        )


async def claim_achievement(
    session: AsyncSession, character_id: UUID, achievement_id: str
) -> bool:
    """Conclui um Feito conquistado; ``False`` se não há o que concluir."""
    row = await session.scalar(
        select(Achievement)
        .where(
            Achievement.character_id == character_id,
            Achievement.achievement_id == achievement_id,
        )
        .with_for_update()
    )
    if row is None or row.claimed_at is not None:
        return False
    row.claimed_at = func.now()
    await grant_achievement_rewards(session, character_id, achievement_id)
    # Aviso no grupo só dos Feitos que dão Título, Aparência ou Moldura (menos ruído).
    # Mesma transação da conclusão (Outbox), uma vez por Feito.
    if not any(item.achievement_id == achievement_id for item in COSMETICS):
        return True
    session.add(
        OutboxMessage(
            topic=NOTICE_TOPIC,
            dedup_key=f"achievement:{row.id}",
            aggregate_key=f"achievement:{character_id}",
            payload={"character_id": str(character_id), "achievement_id": achievement_id},
        )
    )
    return True


async def grant_achievement_rewards(
    session: AsyncSession, character_id: UUID, achievement_id: str
) -> bool:
    """Entrega cosmético, XP e materiais; ``False`` se não há XP a dar."""
    await _grant_cosmetic(session, character_id, achievement_id)
    reward = ACHIEVEMENT_REWARDS.get(achievement_id)
    if reward is None:
        return False
    source_id = _source_id(character_id, achievement_id)
    existing = await session.scalar(
        select(RewardEvent.id).where(
            RewardEvent.character_id == character_id, RewardEvent.source_id == source_id
        )
    )
    if existing is not None:
        return False
    character = await session.scalar(
        select(Character).where(Character.id == character_id).with_for_update()
    )
    if character is None:
        return False
    event = RewardEvent(character_id=character_id, source_id=source_id)
    session.add(event)
    await session.flush()
    session.add(
        RewardComponent(
            reward_event_id=event.id,
            kind="achievement_xp",
            item_id=achievement_id,
            quantity=reward.xp,
            payload={"grade": reward.grade},
        )
    )
    # XP entra como progresso; o nível é consolidado na próxima fronteira de atividade.
    character.xp += reward.xp
    for material_id, quantity in reward_materials(achievement_id):
        session.add(
            RewardComponent(
                reward_event_id=event.id,
                kind="achievement_material",
                item_id=material_id,
                quantity=quantity,
                payload={},
            )
        )
        await return_to_owner(
            session,
            character,
            "material",
            {"material_id": material_id, "bound": False},
            quantity,
            f"feat:{achievement_id}",
        )
    await session.flush()
    return True


async def completed_dungeon_runs(
    session: AsyncSession, character_id: UUID, family_ids: tuple[str, ...]
) -> dict[str, int]:
    """Quantas vezes o personagem concluiu cada Masmorra (tabela ``dungeon_runs``)."""
    rows = (
        await session.execute(
            select(DungeonRun.dungeon_family_id, func.count(DungeonRun.id))
            .join(DungeonRunMember, DungeonRunMember.run_id == DungeonRun.id)
            .where(
                DungeonRunMember.character_id == character_id,
                DungeonRun.status == "completed",
                DungeonRun.dungeon_family_id.in_(family_ids),
            )
            .group_by(DungeonRun.dungeon_family_id)
        )
    ).all()
    counts = {family_id: 0 for family_id in family_ids}
    counts.update({family_id: int(total) for family_id, total in rows})
    return counts


async def repeated_clears_done(
    session: AsyncSession, character_id: UUID, family_ids: tuple[str, ...]
) -> bool:
    counts = await completed_dungeon_runs(session, character_id, family_ids)
    return all(total >= REPEATED_CLEARS_REQUIRED for total in counts.values())
