"""Regras puras do Vigor (decisão do autor de 2026-11-30; ver SOURCE_AUTHORITY.md)."""

from decimal import ROUND_HALF_UP, Decimal
from hashlib import sha256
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

# Vigor máximo (decisão do autor de 2026-11-30, variante A): HP base e AGI base da classe.
MAX_VIGOR_HP_DIVISOR = 27
MAX_VIGOR_AGI_DIVISOR = 9

# Regeneração: +1 Vigor a cada 600 s (10 min), igual para todos.
BASE_REGEN_INTERVAL_SECONDS = 600


def max_vigor_for(character_class: str, level: int) -> int:
    """Vigor máximo: round(HP base / 27 + AGI base / 9), ROUND_HALF_UP, sem equipamento.

    HP e AGI base vêm de ``class_stats`` (sem raça, equipamento, caminho ou talentos).
    """
    stats = class_stats(character_class, level)
    value = stats.hp / MAX_VIGOR_HP_DIVISOR + stats.agility / MAX_VIGOR_AGI_DIVISOR
    return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def regen_interval(character: Any = None) -> int:
    """Segundos para regenerar +1 Vigor. Hoje é 600 para todos.

    Recebe o personagem para que a regra possa depender dele no futuro.
    """
    return BASE_REGEN_INTERVAL_SECONDS


def has_enough_vigor(current_vigor: int) -> bool:
    """Vigor suficiente para pagar o custo da ação. Falso nunca bloqueia a ação."""
    return current_vigor >= VIGOR_COST_PER_ACTION


def vigor_scaled(amount: int, penalized: bool) -> int:
    """Coroas (ou outro valor) com Vigor insuficiente: ×0,5, arredondando para cima."""
    if not penalized:
        return amount
    return int((Decimal(amount) * VIGOR_PENALTY_FACTOR).quantize(Decimal(1), ROUND_HALF_UP))


def vigor_keep_drop(seed: str, key: str, penalized: bool) -> bool:
    """Chance de material/drop ×0,5 com Vigor insuficiente, sorteada pela semente."""
    if not penalized:
        return True
    threshold = int(Decimal(100) * VIGOR_DROP_CHANCE_PENALTY_FACTOR)
    draw = int.from_bytes(sha256(f"{seed}:vigor-penalty:{key}".encode()).digest(), "big") % 100
    return draw < threshold


def vigor_units(units: int, seed: str, penalized: bool) -> int:
    """Quantas unidades de material sobrevivem à penalidade (cada uma com chance ×0,5)."""
    if not penalized:
        return units
    return sum(1 for ordinal in range(units) if vigor_keep_drop(seed, f"unit:{ordinal}", True))
