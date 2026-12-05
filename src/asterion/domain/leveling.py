"""Curva de XP da Baseline Numérica v2.0 (escala Nv.1-60 v1.0.0 FINAL, §2.7)."""

from asterion.domain.rounding import ceil_10

MAX_LEVEL = 60


def level_xp(level: int) -> int:
    """XP para subir do nível ``level``: ``ceil_10(100 + 15n)`` (120 no Nv.1, 990 no Nv.59)."""
    return ceil_10(100 + 15 * level)
