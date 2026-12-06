"""Shared economic units used by character services (Baseline v2.0, escala FINAL §2.8)."""

from decimal import ROUND_HALF_EVEN, Decimal

from asterion.domain.rounding import ceil_int

D = Decimal

# Troca de Caminho: ceil(1,5 × C(n)).
PATH_SWITCH_C_FACTOR = D("1.5")
# Respec de Talentos e de Doutrinas: ceil(2 × C(n)).
RESPEC_C_FACTOR = D(2)


def round_10(value: Decimal | int) -> int:
    """Arredondamento da Baseline v1.0, mantido só para regras fora da escala nova."""
    return int((D(value) / D(10)).quantize(D(1), rounding=ROUND_HALF_EVEN) * 10)


def crowns_per_level(level: int) -> Decimal:
    """C(n) = 10 + 1,5n, exato (11,5 no Nv.1). Nunca aparece na tela."""
    if not 1 <= level <= 60:
        raise ValueError("Character level must be between 1 and 60.")
    return D(10) + D("1.5") * level


def ceil_crowns(factor: Decimal | int, level: int) -> int:
    """Valor derivado de C(n) com um ceil só: ``ceil(fator × C(n))``."""
    return ceil_int(D(factor) * crowns_per_level(level))


def path_switch_cost(level: int) -> int:
    return ceil_crowns(PATH_SWITCH_C_FACTOR, level)


def respec_cost(level: int) -> int:
    return ceil_crowns(RESPEC_C_FACTOR, level)
