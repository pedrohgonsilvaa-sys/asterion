"""Equipamento Especial (spec docs/specs/ASTERION_SPEC_EQUIPAMENTO_ESPECIAL_v0.1.0_DECIDIDA.md).

Só o Chefe marca o item com ``special_effect_id``: é o "Troféu de Chefe", Lendário sem efeito,
por isso a tela não o chama de Especial (2026-12-23). Os 12 Lendários de masmorra foram
retirados pelo autor em 2026-12-25.
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from asterion.domain.drop_table import is_special_eligible
from asterion.domain.equipment_modifications import RARITY_MULT, SLOT_WEIGHTS
from asterion.domain.mission_effects import effect_line, mission_effect_of

SPECIAL_RARITY = "Lendário"
BOSS_SPECIAL_NAME = "Troféu de Chefe"


# Decisão do autor (sem fonte numérica): 10% por Chefe, com pity.
BOSS_SPECIAL_CHANCE_PERCENT = 10
# PROVISÓRIO: N da garantia não foi definido pelo autor; 10 vitórias casa com 10%.
BOSS_SPECIAL_PITY_THRESHOLD = 10


def special_effect_value(slot: str) -> Decimal:
    """Valor derivado da Escala: SW do slot x multiplicador de Lendário."""
    return Decimal(SLOT_WEIGHTS[slot]) * RARITY_MULT[SPECIAL_RARITY]


def is_special(item: Mapping[str, Any]) -> bool:
    return bool(item.get("special_effect_id")) and mission_effect_of(item) is None


def make_special(payload: dict[str, Any]) -> dict[str, Any]:
    """Marca um payload de equipamento como Especial (força Lendário + efeito próprio)."""
    slot = payload["slot"]
    payload["rarity"] = SPECIAL_RARITY
    payload["special_effect_id"] = f"especial:chefe:{slot}"
    payload["special_effect"] = {
        "name": BOSS_SPECIAL_NAME,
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
    """Linha de tela: efeito do item de missão, "Troféu de Chefe" ou ``None``."""
    if effect := mission_effect_of(item):
        return effect_line(effect)
    return BOSS_SPECIAL_NAME if is_special(item) else None
