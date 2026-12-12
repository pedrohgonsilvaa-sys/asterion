"""Equipamento Especial (spec docs/specs/ASTERION_SPEC_EQUIPAMENTO_ESPECIAL_v0.1.0_DECIDIDA.md).

Especial = Lendário com efeito próprio (``special_effect_id`` não nulo). Só Chefe ou masmorra.
O valor do efeito deriva da Escala: SW do slot x multiplicador de Lendário (sem constante nova).
Nomes/efeitos reais são pendência do narrative-designer: aqui vale "Especial provisório".
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from asterion.domain.drop_table import is_special_eligible
from asterion.domain.equipment_modifications import RARITY_MULT, SLOT_WEIGHTS

SPECIAL_RARITY = "Lendário"
SPECIAL_MARKER = "Especial"
PROVISIONAL_NAME = "Especial provisório"  # PROVISÓRIO: nome pendente (narrative-designer)

# Decisão do autor (sem fonte numérica): 10% por Chefe, com pity.
BOSS_SPECIAL_CHANCE_PERCENT = 10
# PROVISÓRIO: N da garantia não foi definido pelo autor; 10 vitórias casa com 10%.
BOSS_SPECIAL_PITY_THRESHOLD = 10


def special_effect_value(slot: str) -> Decimal:
    """Valor derivado da Escala: SW do slot x multiplicador de Lendário."""
    return Decimal(SLOT_WEIGHTS[slot]) * RARITY_MULT[SPECIAL_RARITY]


def is_special(item: Mapping[str, Any]) -> bool:
    return bool(item.get("special_effect_id"))


def make_special(payload: dict[str, Any]) -> dict[str, Any]:
    """Marca um payload de equipamento como Especial (força Lendário + efeito próprio)."""
    slot = payload["slot"]
    payload["rarity"] = SPECIAL_RARITY
    payload["special_effect_id"] = f"especial_provisorio:{slot}"
    payload["special_effect"] = {
        "name": PROVISIONAL_NAME,
        "provisional": True,
        "value": str(special_effect_value(slot)),
    }
    return payload


def boss_special_roll(draw_percent: int, pity: int) -> tuple[bool, int]:
    """Chefe de caça: ``draw_percent`` em [0, 100). Devolve (é especial, novo pity)."""
    if pity + 1 >= BOSS_SPECIAL_PITY_THRESHOLD or draw_percent < BOSS_SPECIAL_CHANCE_PERCENT:
        return True, 0
    return False, pity + 1


def maybe_special_for_source(source: str, rarity: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Masmorra/Chefe: um Lendário sorteado vira Especial. Outras fontes: nunca."""
    if is_special_eligible(source) and rarity == SPECIAL_RARITY:
        return make_special(payload)
    return payload


def special_label(item: Mapping[str, Any]) -> str | None:
    """Linha de tela: marcador + texto do efeito; ``None`` para Lendário comum."""
    if not is_special(item):
        return None
    effect = item.get("special_effect") or {}
    return f"{SPECIAL_MARKER}: {effect.get('name', PROVISIONAL_NAME)} (+{effect.get('value', '?')})"
