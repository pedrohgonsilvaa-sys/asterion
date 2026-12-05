"""Arredondamento oficial da Baseline Numérica v2.0 (escala Nv.1-60 v1.0.0 FINAL, §1).

- Um ceil só, no fim: o valor exato é cortado na 9ª casa decimal e depois
  arredondado para cima (7,01 vira 8). O corte descarta a 9ª casa em diante,
  como no exemplo da spec: 7,000000001 (1 na 9ª casa) fica 7.
- ``ceil_10`` arredonda para cima até o múltiplo de 10 (XP para subir de nível).
"""

from decimal import ROUND_CEILING, ROUND_DOWN, Decimal, localcontext

D = Decimal
# Mantém 8 casas: a 9ª casa em diante é ruído de cálculo (spec §1.4).
GUARD_PLACES = D("1E-8")
_PRECISION = 50


def game_ceil(value: Decimal | int) -> Decimal:
    """Corta na 9ª casa e arredonda para cima; devolve Decimal inteiro."""
    with localcontext() as ctx:
        ctx.prec = _PRECISION
        truncated = D(value).quantize(GUARD_PLACES, rounding=ROUND_DOWN)
        return truncated.to_integral_value(rounding=ROUND_CEILING)


def ceil_int(value: Decimal | int) -> int:
    """``game_ceil`` como ``int``."""
    return int(game_ceil(value))


def ceil_10(value: Decimal | int) -> int:
    """Arredonda para cima até o múltiplo de 10 (com o mesmo corte na 9ª casa)."""
    with localcontext() as ctx:
        ctx.prec = _PRECISION
        return ceil_int(D(value) / D(10)) * 10
