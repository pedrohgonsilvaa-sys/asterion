"""Curva de XP da Baseline Numérica v2.0 (escala Nv.1-60 v1.0.0 FINAL, §2.7)."""

from decimal import Decimal

from asterion.domain.rounding import ceil_10, ceil_int

MAX_LEVEL = 60
# Progressão mais lenta (decisão do autor, 2026-12-31): o nível pede 2,5x o XP de referência.
# O começo é mais rápido (2027-01-01): 1x do Nv.1 ao 5, subindo 0,3 por nível até 2,5x no Nv.10.
# As recompensas continuam calculadas sobre ``level_xp``, senão cresceriam junto.
LEVEL_REQUIREMENT_FACTOR = Decimal("2.5")
EARLY_LAST_LEVEL, FULL_FACTOR_LEVEL = 5, 10


def requirement_factor(level: int) -> Decimal:
    steps = FULL_FACTOR_LEVEL - EARLY_LAST_LEVEL
    done = min(max(level - EARLY_LAST_LEVEL, 0), steps)
    return 1 + (LEVEL_REQUIREMENT_FACTOR - 1) * done / steps


def level_xp(level: int) -> int:
    """XP de referência das recompensas: ``ceil_10(100 + 15n)`` (120 no Nv.1, 990 no Nv.59)."""
    return ceil_10(100 + 15 * level)


def level_requirement(level: int) -> int:
    """XP necessário para subir do nível ``level`` (120 no Nv.1, 2.480 no Nv.59)."""
    return ceil_10(Decimal(level_xp(level)) * requirement_factor(level))


def fights_factor(level: int) -> Decimal:
    """h(n): lutas comuns para subir do nível ``n``, em múltiplos de 20.

    20 lutas no Nv.1, 37 no Nv.10, 75 no Nv.30, 131 no Nv.60. Com contratos e eventos, um
    jogador ativo leva cerca de 54 dias até o Nv.60 (``scripts/sim_progressao.py``).
    """
    return Decimal("0.905903") + Decimal("0.094097") * level


def boss_milestone_xp(reference_level: int) -> int:
    """Marco de Chefe: ``ceil(0,03 × XP(n_ref))`` (3% do XP para subir, PR 2)."""
    return ceil_int(Decimal(level_xp(reference_level)) * Decimal("0.03"))


def xp_display(level: int, xp: int) -> tuple[int, int]:
    """XP atual e necessário para mostrar nas telas.

    No nível máximo não há próximo nível: mostra a barra cheia (990/990), em vez de 0/0.
    """
    if level >= MAX_LEVEL:
        full = level_requirement(MAX_LEVEL - 1)
        return full, full
    return int(xp or 0), level_requirement(level)
