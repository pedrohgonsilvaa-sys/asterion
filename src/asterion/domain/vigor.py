"""Regras puras do Vigor (decisão do autor de 2026-11-30; ver SOURCE_AUTHORITY.md)."""

from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from asterion.domain.combat_math import class_stats

# Toda ação (Caçada, Desbravar, Explorar, Masmorra, Evento Mundial, PvP, Flagelos)
# custa 1 Vigor. O valor da Masmorra é provisório e será rebalanceado depois.
VIGOR_COST_PER_ACTION = 1

# Vigor insuficiente nunca bloqueia a ação: XP, Coroas e a chance de materiais
# e de outros drops são multiplicados por este fator.
VIGOR_PENALTY_FACTOR = Decimal("0.5")
VIGOR_XP_PENALTY_FACTOR = VIGOR_PENALTY_FACTOR
VIGOR_CROWNS_PENALTY_FACTOR = VIGOR_PENALTY_FACTOR
VIGOR_DROP_CHANCE_PENALTY_FACTOR = VIGOR_PENALTY_FACTOR

# Divisor do HP base da classe para obter o Vigor máximo.
MAX_VIGOR_HP_DIVISOR = 20

# Regeneração: +1 Vigor a cada 600 s (10 min), igual para todos.
BASE_REGEN_INTERVAL_SECONDS = 600


def max_vigor_for(character_class: str, level: int) -> int:
    """Vigor máximo: round(HP base da classe no nível / 20), ROUND_HALF_UP, sem equipamento."""
    hp = class_stats(character_class, level).hp
    return int((hp / MAX_VIGOR_HP_DIVISOR).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def regen_interval(character: Any = None) -> int:
    """Segundos para regenerar +1 Vigor. Hoje é 600 para todos.

    Recebe o personagem para que a regra possa depender dele no futuro.
    """
    return BASE_REGEN_INTERVAL_SECONDS


def has_enough_vigor(current_vigor: int) -> bool:
    """Vigor suficiente para pagar o custo da ação. Falso nunca bloqueia a ação."""
    return current_vigor >= VIGOR_COST_PER_ACTION
