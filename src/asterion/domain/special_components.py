"""Runas e Encantamentos com efeito de luta, sem atributo (fase 4b, autor, 2026-12-31).

Só existem em Épica, Lendária e Mítica. O ``effect_id`` entra nas passivas da ficha de combate;
duas peças com o mesmo efeito não somam. Os valores são os aprovados e não caem no PvP.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

D = Decimal


@dataclass(frozen=True, slots=True)
class SpecialComponent:
    family: str
    effect_id: str
    kind: str  # "rune" | "enchantment"
    title: str
    label: str  # rótulo curto depois do valor: "+5% {label}"
    text: str
    values: tuple[Decimal, Decimal, Decimal]  # Épica, Lendária, Mítica


def _values(*values: str) -> tuple[Decimal, Decimal, Decimal]:
    return tuple(D(value) for value in values)  # type: ignore[return-value]


RUNE_HUNTER, RUNE_THIRST = "runa_cacador", "runa_sede"
RUNE_DUELIST, RUNE_CUIRASS = "runa_duelista", "runa_couraca"
ENCHANT_BREATH, ENCHANT_ANTIDOTE = "enc_folego", "enc_antidoto"
ENCHANT_EXECUTION, ENCHANT_RETORT = "enc_execucao", "enc_revide"
THRESHOLD_HP = D("0.30")  # Execução e Revide

SPECIALS: tuple[SpecialComponent, ...] = (
    SpecialComponent(
        "Caçador", RUNE_HUNTER, "rune", "Runa do Caçador", "dano em Elite e Chefe",
        "Seus golpes causam mais dano em Elite e Chefe.", _values("3", "5", "7"),
    ),
    SpecialComponent(
        "Sede", RUNE_THIRST, "rune", "Runa da Sede", "do dano vira cura",
        "Você recupera parte do dano que causa contra criaturas.", _values("2", "3", "4"),
    ),
    SpecialComponent(
        "Duelista", RUNE_DUELIST, "rune", "Runa do Duelista", "dano em jogador",
        "Seus golpes causam mais dano em outros jogadores.", _values("2", "3", "4"),
    ),
    SpecialComponent(
        "Couraça", RUNE_CUIRASS, "rune", "Runa da Couraça", "menos dano de jogador",
        "Você sofre menos dano de outros jogadores.", _values("2", "3", "4"),
    ),
    SpecialComponent(
        "Fôlego", ENCHANT_BREATH, "enchantment", "Fôlego", "da Vida em Barreira inicial",
        "Você começa a luta com uma Barreira.", _values("4", "6", "8"),
    ),
    SpecialComponent(
        "Antídoto", ENCHANT_ANTIDOTE, "enchantment", "Antídoto",
        "menos Veneno, Sangramento e Queimadura",
        "Você sofre menos dano de Veneno, Sangramento e Queimadura.", _values("10", "15", "20"),
    ),
    SpecialComponent(
        "Execução", ENCHANT_EXECUTION, "enchantment", "Execução",
        "dano em alvo com menos de 30% da Vida",
        "Seus golpes causam mais dano em alvo quase caído.", _values("4", "6", "8"),
    ),
    SpecialComponent(
        "Revide", ENCHANT_RETORT, "enchantment", "Revide", "dano com menos de 30% da Vida",
        "Quando a sua Vida está baixa, você causa mais dano.", _values("4", "6", "8"),
    ),
)
BY_FAMILY = {item.family: item for item in SPECIALS}
BY_EFFECT = {item.effect_id: item for item in SPECIALS}
BY_TITLE = {item.title: item for item in SPECIALS}
# Runa usa o feminino e Encantamento o masculino.
_RARITY_INDEX = {
    "Épica": 0, "Épico": 0, "Lendária": 1, "Lendário": 1, "Mítica": 2, "Mítico": 2,
}


def special_families(kind: str) -> tuple[str, ...]:
    return tuple(item.family for item in SPECIALS if item.kind == kind)


def special_value(family: str, rarity: str) -> Decimal | None:
    """Valor em %; ``None`` se a família não existe nessa raridade."""
    index = _RARITY_INDEX.get(rarity)
    special = BY_FAMILY.get(family)
    return None if special is None or index is None else special.values[index]
