"""Feitos dos Confins do Véu que o covil da História concede.

Só o Feito do Regente: os outros da fonte (Confins §18) dependem de Missões que saíram do jogo.
"""

from sqlalchemy import or_, select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from asterion.application.achievement_rewards import grant_achievement_rewards
from asterion.domain.confins_regent import REGENT_ID
from asterion.domain.story_lair import REGENCIA_LAIR_ID
from asterion.infrastructure.db.models import Achievement, BestiaryEvidence, RewardEvent

REGENT_FEAT = "achievement.confins.regente_primeira"


async def reconcile_confins_feats(session, character) -> None:
    """Primeira vitória contra o Regente: no Bestiário, ou o prêmio do covil já pago.

    Quem caiu cedo no grupo pode não ter a evidência no Bestiário, mas recebe o prêmio.
    """
    won = await session.scalar(
        select(
            or_(
                select(BestiaryEvidence.id)
                .where(
                    BestiaryEvidence.character_id == character.id,
                    BestiaryEvidence.creature_id == REGENT_ID,
                    BestiaryEvidence.evidence_id == "first_victory",
                )
                .exists(),
                select(RewardEvent.id)
                .where(
                    RewardEvent.character_id == character.id,
                    RewardEvent.source_id == f"story:lair:{REGENCIA_LAIR_ID}",
                )
                .exists(),
            )
        )
    )
    if not won:
        return
    created = await session.scalar(
        pg_insert(Achievement)
        .values(character_id=character.id, achievement_id=REGENT_FEAT)
        .on_conflict_do_nothing(
            index_elements=[Achievement.character_id, Achievement.achievement_id]
        )
        .returning(Achievement.id)
    )
    if created is not None:
        await grant_achievement_rewards(session, character.id, REGENT_FEAT)
