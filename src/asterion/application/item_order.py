"""Ordem de raridade das listas de itens (v1.3): Comum → Mítico."""

import unicodedata

from sqlalchemy import case

RARITY_ORDER = ("Comum", "Raro", "Épico", "Lendário", "Mítico")


def rarity_rank(column):
    """Expressão SQL para ordenar por raridade; valor desconhecido ou vazio vem antes."""
    return case({name: index for index, name in enumerate(RARITY_ORDER)}, value=column, else_=-1)


def pending_rarity_rank(rarity: str | None) -> int:
    """Mesma ordem, para listas montadas em Python (raridade desconhecida vem antes)."""
    return RARITY_ORDER.index(rarity) if rarity in RARITY_ORDER else -1


def name_then_rarity_key(name: str | None, rarity: str | None) -> tuple[str, int]:
    """v1.29: ordem alfabética (sem acento nem maiúscula) e, em nomes iguais, por raridade."""
    plain = unicodedata.normalize("NFD", name or "").casefold()
    plain = "".join(ch for ch in plain if not unicodedata.combining(ch))
    return (plain, pending_rarity_rank(rarity))
