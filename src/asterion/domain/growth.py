"""Curva de crescimento G(n) da Baseline Numérica v2.0 (escala Nv.1-60 v1.0.0 FINAL)."""

from decimal import Decimal, localcontext

D = Decimal
PRECISION = 50
# Base da curva G(n) = 16^((n - 60) / 59) (escala FINAL §2.1).
GROWTH_BASE = 16
# Base da curva da Baseline v1.0. Fica congelada para o que a escala FINAL manda
# não mudar: secundárias de ponto percentual (PER, CRIT, Esquiva, Bloqueio) e o
# Vigor máximo (§2.5 e §2.6).
LEGACY_GROWTH_BASE = 4


def growth_with_base(level: int, base: int) -> Decimal:
    if not 1 <= level <= 60:
        raise ValueError("The class curve is specified for levels 1 through 60")
    with localcontext() as ctx:
        ctx.prec = PRECISION
        return D(base) ** (D(level - 60) / D(59))


def growth(level: int) -> Decimal:
    """G(n) = 16^((n - 60) / 59): Nv.1 = 1/16, Nv.60 = 1."""
    return growth_with_base(level, GROWTH_BASE)


def point_secondary_scale(level: int) -> Decimal:
    """Escala das secundárias de ponto percentual: raiz da curva antiga (não muda)."""
    with localcontext() as ctx:
        ctx.prec = PRECISION
        return growth_with_base(level, LEGACY_GROWTH_BASE).sqrt()
