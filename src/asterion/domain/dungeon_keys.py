"""Chave da Masmorra (decisão do autor, 2026-12-31).

Uma chave única abre qualquer Masmorra e cada integrante gasta a sua, inclusive na primeira
vez. O Covil da história não pede chave, para não travar a história.
"""

DUNGEON_KEY_COST = 1
DUNGEON_KEY_DROP_PERCENT = 3  # por luta vencida no Desbravar
DUNGEON_KEY_DAILY_BUY_LIMIT = 2
# 70% das Coroas que a Masmorra paga, por faixa de 10 níveis do personagem.
_PRICES = (10, 18, 27, 35, 43, 52)


def dungeon_key_price(level: int) -> int:
    return _PRICES[min(max(level - 1, 0) // 10, len(_PRICES) - 1)]


# A chave é um Material comum: ocupa espaço e pode ser negociada.
DUNGEON_KEY_ITEM_ID = "material.dungeon_key"
DUNGEON_KEY_NAME = "Chave da Masmorra"
DUNGEON_KEY_DESCRIPTION = "Abre a entrada de qualquer Masmorra. Cada entrada gasta uma."
