"""Elixires: buffs de 1 hora tomados fora da luta (decisões do autor, 2027-01-01).

Regras e números em docs/specs/ASTERION_ELIXIRES_E_FRASCOS_2027-01-01.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal

D = Decimal

ELIXIR_DURATION = timedelta(hours=1)
# Contra jogadores o efeito vale metade, como passivas e sets.
PVP_FACTOR = D("0.5")

# stat, emoji, rótulo curto, nome do item, se é percentual do atributo (senão, pontos).
_KINDS = (
    ("attack", "⚔️", "ATQ", "Ataque", True),
    ("defense", "🛡️", "DEF", "Defesa", True),
    ("hp", "❤️", "HP", "Vida", True),
    ("agility", "💨", "AGI", "Agilidade", True),
    ("crit", "💥", "Crítico", "Crítico", False),
    ("per", "🎯", "Precisão", "Precisão", False),
    ("evasion", "⚡️", "Esquiva", "Esquiva", False),
    ("block", "💢", "Bloqueio", "Bloqueio", False),
)
_ATTRIBUTE_VALUES = (D(5), D(6), D(7), D(8), D(9), D(10))
_POINT_VALUES = (D(2), D("2.5"), D(3), D("3.5"), D(4), D(5))
CHARACTER_LEVELS = (1, 11, 21, 31, 41, 51)
ALCHEMIST_LEVELS = (5, 10, 12, 16, 22, 28)
SHOP_PRICES = (35, 80, 125, 170, 215, 260)
COIN_PRICES = (4, 8, 13, 17, 22, 26)
_ROMAN = ("I", "II", "III", "IV", "V", "VI")


@dataclass(frozen=True, slots=True)
class Elixir:
    id: str
    stat: str
    emoji: str
    label: str
    name: str
    grade: int
    value: Decimal
    percent: bool

    @property
    def required_level(self) -> int:
        return CHARACTER_LEVELS[self.grade - 1]

    @property
    def price(self) -> int:
        return SHOP_PRICES[self.grade - 1]

    @property
    def coins(self) -> int:
        return COIN_PRICES[self.grade - 1]


ELIXIRS: dict[str, Elixir] = {
    item.id: item
    for item in (
        Elixir(
            f"consumable.elixir_{stat}.{grade}",
            stat,
            emoji,
            label,
            f"Elixir de {name} {_ROMAN[grade - 1]}",
            grade,
            (_ATTRIBUTE_VALUES if percent else _POINT_VALUES)[grade - 1],
            percent,
        )
        for stat, emoji, label, name, percent in _KINDS
        for grade in range(1, 7)
    )
}
