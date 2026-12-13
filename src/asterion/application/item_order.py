"""Ordem de raridade das listas de itens (v1.3): Comum → Mítico."""

from sqlalchemy import case

RARITY_ORDER = ("Comum", "Raro", "Épico", "Lendário", "Mítico")


def rarity_rank(column):
    """Expressão SQL para ordenar por raridade; valor desconhecido ou vazio vem antes."""
    return case({name: index for index, name in enumerate(RARITY_ORDER)}, value=column, else_=-1)


def pending_rarity_rank(rarity: str | None) -> int:
    """Mesma ordem, para listas montadas em Python (raridade desconhecida vem antes)."""
    return RARITY_ORDER.index(rarity) if rarity in RARITY_ORDER else -1
