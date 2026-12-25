"""Efeitos de combate dos 12 Lendários de masmorra (aprovados pelo autor em 2026-12-23).

O efeito é reconhecido pelo ``special_effect_id`` gravado no item. O motor (``domain.combat``)
lê ``Fighter.legendary_ids``; dois itens iguais não somam. Todos valem no PvP, menos Página Viva.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from decimal import Decimal
from typing import Any

D = Decimal

SUDARIO_FINAL = "especial:dungeon.tdo.cripta_ocaso"
LANTERNA_INSONE = "especial:dungeon.tdo.galerias_vigia"
GARRA_FUNDA = "especial:dungeon.vde.fosso_raizes"
PRIMEIRO_NO = "especial:dungeon.vde.santuario_no_antigo"
PASSOS_ETERNOS = "especial:dungeon.nareth.galerias_meridiano"
OLHO_SUBMERSO = "especial:dungeon.nareth.observatorio_afundado"
MAOS_TARDIAS = "especial:dungeon.varzeas.enfermaria_afundada"
CORACAO_SALGADO = "especial:dungeon.varzeas.cisterna_transferencia"
QUEDA_FUNDA = "especial:dungeon.altos.pedreira_contrapeso"
PORTAO_MUDO = "especial:dungeon.altos.bastilha_profunda"
PAGINA_VIVA = "especial:dungeon.confins.arquivo_retorno"
DUAS_VERDADES = "especial:dungeon.confins.camara_contradicoes"

SUDARIO_HP = D("0.30")
SUDARIO_BARRIER = D("0.10")
SUDARIO_DURATION = 3
LANTERNA_PER = D(10)
LANTERNA_TURNS = 5
GARRA_DAMAGE = D("1.12")
GARRA_BASE_DAMAGE = D("1.04")  # em alvo sem efeito negativo
PRIMEIRO_NO_TURNS = 2
PRIMEIRO_NO_USES = 4  # no PvP, 1: com 2 a Arena subia 18 pontos
PASSOS_EVASION_PER_TURN = D(1)
PASSOS_EVASION_CAP = D(6)
OLHO_CRIT = D(5)
OLHO_HP = D("0.70")
PAGINA_HP = D("0.15")
MAOS_DAMAGE = D("1.25")
CORACAO_HEAL = D("0.03")
CORACAO_MAX_USES = 5
QUEDA_DAMAGE = D("1.08")
QUEDA_HP = D("0.35")
PORTAO_REDUCTION = D("0.15")
VERDADES_CHANCE = D("0.10")
VERDADES_DAMAGE = D("0.25")

EFFECT_TEXT: Mapping[str, str] = {
    SUDARIO_FINAL: "na 1ª vez com 30% de HP ou menos, Barreira de 10% do HP por 3 turnos",
    LANTERNA_INSONE: "+10% de Precisão nos 5 primeiros turnos",
    GARRA_FUNDA: "+4% de dano, ou +12% em alvo com qualquer efeito negativo",
    PRIMEIRO_NO: "os 4 primeiros efeitos negativos duram 2 turnos a menos (no PvP, só o 1º)",
    PASSOS_ETERNOS: "+1% de Esquiva por turno, até 6%",
    OLHO_SUBMERSO: "+5% de Crítico em alvo com mais de 70% de HP",
    MAOS_TARDIAS: "depois de Defender, o próximo golpe causa +25% de dano",
    CORACAO_SALGADO: "cura 3% do HP no turno em que alguém sangra, até 5 vezes por luta",
    QUEDA_FUNDA: "+8% de dano em alvo com 35% de HP ou menos",
    PORTAO_MUDO: "o 1º golpe recebido causa 15% menos",
    PAGINA_VIVA: "1 vez por luta, um golpe fatal deixa você com até 15% do HP (não vale no PvP)",
    DUAS_VERDADES: "10% de chance de repetir o golpe com 25% do dano",
}


def legendary_id_of(payload: Mapping[str, Any]) -> str | None:
    """O efeito do item, ou ``None`` se ele não for um dos 12 Lendários de masmorra."""
    effect_id = payload.get("special_effect_id")
    return effect_id if isinstance(effect_id, str) and effect_id in EFFECT_TEXT else None


def equipped_legendaries(items: Iterable[Any]) -> tuple[str, ...]:
    """Efeitos ativos de uma configuração, sem repetição e em ordem estável."""
    return tuple(sorted({item.legendary_id for item in items if item.legendary_id}))
