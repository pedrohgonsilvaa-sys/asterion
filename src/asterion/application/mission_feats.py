"""Feitos e cosméticos ganhos com as Missões Principais e Secundárias.

As Missões antigas (P1 a P36 e S1 a S36) saíram do jogo e levaram junto o caminho de vários
Títulos, Molduras e Aparências. Como já valia no covil do Ato 6, a missão nova vale como a
antiga concluída. O fato usado é o pagamento da missão em ``reward_events``: não se repete e
também alcança quem terminou a missão antes desta regra.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import or_, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from asterion.application.achievement_rewards import grant_achievement_rewards
from asterion.application.cosmetic_catalog import COSMETICS
from asterion.infrastructure.db.models import (
    Achievement,
    Character,
    CharacterCosmetic,
    RewardEvent,
    Unlock,
)


@dataclass(frozen=True, slots=True)
class MissionFeat:
    """O Feito sai quando todas as missões foram pagas e o desbloqueio, se houver, existe."""

    missions: tuple[str, ...]
    unlock: str | None = None


def _act(act: int, mission: int) -> str:
    return f"story:{act}:{mission}"


def _side(region: int, *orders: int) -> tuple[str, ...]:
    return tuple(f"side:S{region}.{order}" for order in orders or (1, 2, 3))


MISSION_FEATS: dict[str, MissionFeat] = {
    # Terras do Ocaso
    "feat.tdo.terras_do_ocaso": MissionFeat((_act(1, 3),)),
    "feat.tdo.a_ordem_ainda_permanece": MissionFeat(
        (_act(1, 3),), "dungeon.tdo.galerias_vigia.first_clear.stable"
    ),
    "feat.tdo.nomes_sob_a_cinza": MissionFeat(_side(1)),
    # Vales dos Enforcados
    "feat.vde.andarilho_dos_vales": MissionFeat((_act(2, 1),)),
    "feat.vde.vales_dos_enforcados": MissionFeat((_act(2, 3),)),
    "feat.vde.a_rede_nao_dorme": MissionFeat(
        (_act(2, 3),), "dungeon.vde.santuario_no_antigo.first_clear.stable"
    ),
    "feat.vde.nomes_presos_madeira": MissionFeat(_side(2)),
    # Planícies de Nareth
    "feat.nareth.andarilho_de_nareth": MissionFeat((_act(3, 1),)),
    "feat.nareth.planicies_de_nareth": MissionFeat((_act(3, 3),)),
    "feat.nareth.a_rede_mede_ainda": MissionFeat(
        (_act(3, 3),), "dungeon.nareth.observatorio_afundado.first_clear.stable"
    ),
    "feat.nareth.os_caminhos_que_nao_coincidem": MissionFeat(_side(3)),
    # Várzeas Carmesins
    "feat.varzeas.o_pulso_sob_a_lama": MissionFeat((_act(4, 1),)),
    "feat.varzeas.nome_recuperado": MissionFeat((_act(4, 2),)),
    "feat.varzeas.matriz_silenciada": MissionFeat((_act(4, 3),)),
    "feat.varzeas.quarentena_encerrada": MissionFeat(_side(4, 3)),
    "feat.varzeas.entre_os_diques": MissionFeat(_side(4)),
    # Altos Cinéreos
    "achievement.altos.colosso_silenciado": MissionFeat((_act(5, 3),)),
    "achievement.altos.regiao": MissionFeat((_act(5, 3), *_side(5))),
    # Confins do Véu
    "achievement.confins.primeira_marcha": MissionFeat((_act(6, 1),)),
    "achievement.confins.cadeia_ruptura": MissionFeat((_act(6, 2),)),
    "achievement.confins.avesso_nomeado": MissionFeat(_side(6, 2)),
    "achievement.confins.s36": MissionFeat(_side(6)),
    "achievement.confins.regiao": MissionFeat((_act(6, 3),)),
}


async def reconcile_mission_feats(session: AsyncSession, character: Character) -> tuple[str, ...]:
    """Entrega os Feitos das missões já pagas e os cosméticos de todo Feito que tem um."""
    paid = set(
        await session.scalars(
            select(RewardEvent.source_id).where(
                RewardEvent.character_id == character.id,
                or_(
                    RewardEvent.source_id.like("story:%"),
                    RewardEvent.source_id.like("side:%"),
                ),
            )
        )
    )
    unlocks = set(
        await session.scalars(
            select(Unlock.unlock_id).where(
                Unlock.character_id == character.id,
                Unlock.unlock_id.in_([f.unlock for f in MISSION_FEATS.values() if f.unlock]),
            )
        )
    )
    earned = []
    for achievement_id, feat in MISSION_FEATS.items():
        if not paid.issuperset(feat.missions) or (feat.unlock and feat.unlock not in unlocks):
            continue
        created = await session.scalar(
            pg_insert(Achievement)
            .values(character_id=character.id, achievement_id=achievement_id)
            .on_conflict_do_nothing(
                index_elements=[Achievement.character_id, Achievement.achievement_id]
            )
            .returning(Achievement.id)
        )
        if created is not None:
            earned.append(achievement_id)
            await grant_achievement_rewards(session, character.id, achievement_id)
    await _grant_cosmetics(session, character)
    return tuple(earned)


async def _grant_cosmetics(session: AsyncSession, character: Character) -> None:
    owned = set(
        await session.scalars(
            select(Achievement.achievement_id).where(Achievement.character_id == character.id)
        )
    )
    rows = [
        {
            "character_id": character.id,
            "cosmetic_id": item.cosmetic_id,
            "cosmetic_type": item.cosmetic_type,
            "source_achievement_id": item.achievement_id,
        }
        for item in COSMETICS
        if item.achievement_id in owned
    ]
    if rows:
        await session.execute(
            pg_insert(CharacterCosmetic)
            .values(rows)
            .on_conflict_do_nothing(
                index_elements=[CharacterCosmetic.character_id, CharacterCosmetic.cosmetic_id]
            )
        )
