"""Honra da Guilda: pontos, limites e níveis (decisão do Pedro, 2026-12-29)."""

from __future__ import annotations

from enum import StrEnum


class HonorSource(StrEnum):
    DUNGEON = "dungeon"
    FLAGELO = "flagelo"
    RUPTURE = "rupture"
    BATTLE = "battle"
    EXPEDITION = "expedition"
    OATH = "oath"


# Só estas entram nos limites semanais; as demais o calendário do jogo já limita.
CAPPED_SOURCES = (HonorSource.DUNGEON, HonorSource.FLAGELO, HonorSource.RUPTURE)
MEMBER_WEEKLY_CAP = 100
GUILD_WEEKLY_CAP = 500

DUNGEON_HONOR = 10
FLAGELO_HONOR = 20
RUPTURE_HONOR = 20
BATTLE_HONOR = {"win": 30, "draw": 20, "loss": 15}
BATTLES_PER_WEEK = 2
EXPEDITION_SUCCESS_HONOR = 50
EXPEDITION_FAILURE_HONOR = 20
OATH_HONOR_BY_TIER = (20, 30, 40, 50)

# Honra total para cada nível, do 1 ao 10.
LEVEL_THRESHOLDS = (0, 300, 900, 1800, 3000, 4500, 6300, 8500, 11200, 14500)

BENEFITS = (
    "Nível na Classificação",
    'Título "Portador do Estandarte"',
    "Lema da Guilda",
    "Símbolos exclusivos",
    'Moldura "Juramento de Ferro"',
    "Renomear por 250 Coroas",
    "+2% Coroas em Masmorra",
    "Mural da Guilda",
    "Aviso de vitória no grupo",
    'Título "Lenda da Bandeira" e moldura "Coroa das Cinzas"',
)


def level_for(honor: int) -> int:
    return sum(1 for needed in LEVEL_THRESHOLDS if honor >= needed)


def next_threshold(honor: int) -> int | None:
    return next((needed for needed in LEVEL_THRESHOLDS if honor < needed), None)


def dungeon_counts(dungeon_level: int, character_level: int) -> bool:
    """A Masmorra vale Honra se for da faixa de 10 níveis do personagem, ou acima."""
    return (dungeon_level - 1) // 10 >= (character_level - 1) // 10
