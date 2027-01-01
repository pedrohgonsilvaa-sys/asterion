"""Regras puras do Vigor (decisão do autor de 2026-11-30; ver SOURCE_AUTHORITY.md)."""

from decimal import ROUND_HALF_UP, Decimal, localcontext
from hashlib import sha256
from typing import Any

from asterion.domain.growth import growth_with_base
from asterion.domain.rounding import ceil_int

# Toda ação (Caçada, Desbravar, Explorar, Masmorra, Evento Mundial, PvP, Flagelos)
# custa 1 Vigor. O valor da Masmorra é provisório e será rebalanceado depois.
VIGOR_COST_PER_ACTION = 1

# Vigor insuficiente nunca bloqueia a ação: XP, Coroas e a chance de materiais
# e de outros drops são multiplicados por este fator.
VIGOR_PENALTY_FACTOR = Decimal("0.5")
VIGOR_XP_PENALTY_FACTOR = Decimal("0.15")
VIGOR_CROWNS_PENALTY_FACTOR = VIGOR_PENALTY_FACTOR
VIGOR_DROP_CHANCE_PENALTY_FACTOR = VIGOR_PENALTY_FACTOR

# Vigor máximo (decisão do autor de 2026-11-30, variante A): HP base e AGI base da classe.
MAX_VIGOR_HP_DIVISOR = 27
MAX_VIGOR_AGI_DIVISOR = 9

# Tabela antiga congelada (escala FINAL §2.6): o Vigor ficou desacoplado da
# Classe da Baseline v2.0. HP/ATQ/DEF/AGI da Classe no Nv.60 da Baseline v1.0.
VIGOR_CLASS_60 = {
    "sentinela": (2808, 368, 324, 276),
    "errante": (2470, 424, 282, 330),
    "vigia": (2522, 420, 288, 321),
    "tecelao": (2418, 436, 273, 300),
    "oraculo": (2574, 400, 291, 309),
    "luminar": (2678, 384, 309, 288),
}
VIGOR_GROWTH_BASE = 4

# Regeneração: +1 Vigor a cada 600 s (10 min), igual para todos.
BASE_REGEN_INTERVAL_SECONDS = 600


def _frozen_class_hp_agility(character_class: str, level: int) -> tuple[Decimal, Decimal]:
    """HP e AGI da tabela congelada, com ``round_half_up`` por atributo (como antes)."""
    hp60, _, _, agility60 = VIGOR_CLASS_60[character_class]
    g = growth_with_base(level, VIGOR_GROWTH_BASE)
    with localcontext() as ctx:
        ctx.prec = 50
        return tuple(
            (Decimal(value) * g).quantize(Decimal(1), rounding=ROUND_HALF_UP)
            for value in (hp60, agility60)
        )


def max_vigor_for(character_class: str, level: int) -> int:
    """Vigor máximo: ceil(HP / 27 + AGI / 9) sobre a tabela antiga congelada.

    Sem raça, equipamento, Caminho ou Talentos (escala FINAL §2.6).
    """
    hp, agility = _frozen_class_hp_agility(character_class, level)
    with localcontext() as ctx:
        ctx.prec = 50
        value = hp / MAX_VIGOR_HP_DIVISOR + agility / MAX_VIGOR_AGI_DIVISOR
        return ceil_int(value)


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
    return ceil_int(Decimal(amount) * VIGOR_PENALTY_FACTOR)


def vigor_xp(amount: int, penalized: bool) -> int:
    """XP repetível com Vigor insuficiente: ×0,15. XP único não passa por aqui."""
    if not penalized:
        return amount
    return ceil_int(Decimal(amount) * VIGOR_XP_PENALTY_FACTOR)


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
