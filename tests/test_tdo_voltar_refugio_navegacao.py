"""Voltar ao Refúgio nas Terras do Ocaso é só navegação de UI (sem teleporte).

Regra: docs/SOURCE_AUTHORITY.md (2026-11-19, item 3). O botão mostra a tela do
Refúgio e não altera Local, região, exploração, Missão, recompensas nem desbloqueios.
"""


from sqlalchemy import select

from asterion.infrastructure.db.models import (
    Achievement,
    Character,
    GameActivity,
    LocationDiscovery,
    Quest,
    Unlock,
    WorldState,
)

TDO_REGION = "Terras do Ocaso"
RETURN_CALLBACKS = ["menu:back", "world:adventure"]


async def _snapshot(sessions, actor):
    """Estado que o retorno não pode alterar: posição, progresso, descobertas e desbloqueios."""
    async with sessions() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == character.id)
        )
        quests = (
            await session.scalars(
                select(Quest).where(Quest.character_id == character.id).order_by(Quest.quest_id)
            )
        ).all()
        discoveries = (
            await session.scalars(
                select(LocationDiscovery.location_id).where(
                    LocationDiscovery.character_id == character.id
                )
            )
        ).all()
        unlocks = (
            await session.scalars(
                select(Unlock.unlock_id).where(Unlock.character_id == character.id)
            )
        ).all()
        activities = (
            await session.scalars(
                select(GameActivity.content_id).where(
                    GameActivity.character_id == character.id,
                    GameActivity.status == "active",
                )
            )
        ).all()
        return {
            "region": world.region,
            "location": world.location,
            "quests": [
                (q.quest_id, q.status, q.step, dict(q.progress or {}), q.state_version)
                for q in quests
            ],
            "discoveries": sorted(discoveries),
            "unlocks": sorted(unlocks),
            "activities": sorted(activities),
        }






async def _set_location(sessions, actor, location):
    """Personagem nas Terras do Ocaso com P1 concluído (estado normal após o Prólogo)."""
    async with sessions.begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == character.id)
        )
        p1 = await session.scalar(
            select(Quest).where(Quest.character_id == character.id, Quest.quest_id == "P1")
        )
        p1.status = "completed"
        if (
            await session.scalar(
                select(Achievement.id).where(
                    Achievement.character_id == character.id,
                    Achievement.achievement_id == "feat.tdo.cinzas_na_estrada",
                )
            )
            is None
        ):
            session.add(
                Achievement(
                    character_id=character.id, achievement_id="feat.tdo.cinzas_na_estrada"
                )
            )
        world.region = TDO_REGION
        world.location = location








