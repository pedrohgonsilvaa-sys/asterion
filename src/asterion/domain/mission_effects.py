"""Efeitos de combate dos itens exclusivos das Missões Principais, um por chefe de ato.

O efeito é reconhecido pelo ``special_effect_id`` gravado no item. Só um vale por personagem:
o do item de maior nível. Juntos, os 6 venciam cerca de 70% das lutas entre iguais
(``scripts/sim_itens_missao.py``).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from decimal import Decimal
from typing import Any

D = Decimal

VIGIA = "missao:vigia"
MATRIARCA = "missao:matriarca"
ARCONTE = "missao:arconte"
MATRIZ = "missao:matriz"
COLOSSO = "missao:colosso"
REGENTE = "missao:regente"

VIGIA_REDUCTION = D("0.15")
MATRIARCA_DAMAGE = D("1.12")
ARCONTE_PER = D(6)
ARCONTE_TURNS = 3
MATRIZ_HEAL = D("0.01")
MATRIZ_EVERY = 3
COLOSSO_HP = D("0.30")
COLOSSO_BARRIER = D("0.02")
COLOSSO_DURATION = 2
REGENTE_DAMAGE = D("1.25")

EFFECT_TEXT: Mapping[str, str] = {
    VIGIA: "O primeiro golpe que você recebe na luta causa 15% menos dano.",
    MATRIARCA: "Seus golpes causam 12% mais dano em alvos com qualquer efeito negativo.",
    ARCONTE: "Nos seus 3 primeiros turnos da luta, você tem +6% de Precisão.",
    MATRIZ: "A cada 3 turnos seus, você recupera 1% do HP máximo.",
    COLOSSO: (
        "Na primeira vez que o seu HP chega a 30% ou menos, você ganha uma Barreira de 2% do "
        "HP máximo por 2 turnos."
    ),
    REGENTE: "Depois de Defender, o seu próximo golpe causa 25% mais dano.",
}


ONE_EFFECT_NOTE = "Só vale 1 efeito de missão por vez: o do item equipado de maior nível."


def mission_effect_of(payload: Mapping[str, Any]) -> str | None:
    """O efeito do item, ou ``None`` se ele não for exclusivo de missão."""
    effect_id = payload.get("special_effect_id")
    return effect_id if isinstance(effect_id, str) and effect_id in EFFECT_TEXT else None


def active_mission_effect(items: Iterable[Any]) -> str | None:
    """O único efeito que vale: o do item de maior nível (empate, ordem estável)."""
    found = [(item.item_level, item.mission_effect) for item in items if item.mission_effect]
    return max(found)[1] if found else None
