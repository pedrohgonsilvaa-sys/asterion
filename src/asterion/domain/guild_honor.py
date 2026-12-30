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

# Cosméticos da Honra: (id, tipo, nome, nível mínimo). Quem sai da Guilda perde.
GUILD_HONOR_COSMETICS: tuple[tuple[str, str, str, int], ...] = (
    ("cosmetic.title.honra.portador_do_estandarte", "title", "Portador do Estandarte", 2),
    ("cosmetic.frame.honra.juramento_de_ferro", "frame", "Juramento de Ferro", 5),
    ("cosmetic.title.honra.lenda_da_bandeira", "title", "Lenda da Bandeira", 9),
    ("cosmetic.frame.honra.coroa_das_cinzas", "frame", "Coroa das Cinzas", 9),
    ("cosmetic.appearance.honra.traje_da_bandeira", "appearance", "Traje da Bandeira", 10),
)
RENAME_DISCOUNT_LEVEL = 6
DISCOUNTED_RENAME_COST = 250
DUNGEON_CROWN_BONUS_LEVEL = 7
DUNGEON_CROWN_BONUS_PERCENT = 2

# Etapa 3 (decisão do Pedro, 2026-12-30): mural, brasões, XP em Masmorra e aparência.
SYMBOL_LEVEL = 4
EXCLUSIVE_SYMBOLS = ("🔱", "🦇", "🕷️", "💎")
MURAL_LEVEL = 3
DUNGEON_XP_BONUS_LEVEL = 8
DUNGEON_XP_BONUS_PERCENT = 2
NOTE_MAX = 300
MURAL_PAGE_SIZE = 4
MURAL_DAYS = 7

BENEFITS = (
    "Nível na Classificação",
    'Título "Portador do Estandarte"',
    "Mural da Guilda",
    "Símbolos exclusivos",
    'Moldura "Juramento de Ferro"',
    "Renomear por 250 Coroas",
    "+2% Coroas em Masmorra",
    "+2% XP em Masmorra",
    'Título "Lenda da Bandeira" e moldura "Coroa das Cinzas"',
    'Aparência "Traje da Bandeira"',
)


def level_for(honor: int) -> int:
    return sum(1 for needed in LEVEL_THRESHOLDS if honor >= needed)


def rename_cost(honor: int, full_cost: int) -> int:
    return DISCOUNTED_RENAME_COST if level_for(honor) >= RENAME_DISCOUNT_LEVEL else full_cost


def dungeon_crown_percent(honor: int) -> int:
    return DUNGEON_CROWN_BONUS_PERCENT if level_for(honor) >= DUNGEON_CROWN_BONUS_LEVEL else 0


def dungeon_xp_percent(honor: int) -> int:
    return DUNGEON_XP_BONUS_PERCENT if level_for(honor) >= DUNGEON_XP_BONUS_LEVEL else 0


def next_threshold(honor: int) -> int | None:
    return next((needed for needed in LEVEL_THRESHOLDS if honor < needed), None)


def dungeon_counts(dungeon_level: int, character_level: int) -> bool:
    """A Masmorra vale Honra se for da faixa de 10 níveis do personagem, ou acima."""
    return (dungeon_level - 1) // 10 >= (character_level - 1) // 10
