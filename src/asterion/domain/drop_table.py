"""Tabela oficial de drops de equipamento (decisão do autor de 2026-12-10, Item 3).

Igual nas 6 regiões; nenhuma taxa nova. A região do drop é a do local do encontro.
A raridade sai de ``domain.road.equipment_rarity`` (faixas acumuladas, já medidas):

| Categoria | Equipamento | Comum / Raro / Épico / Lendário / Mítico (%) |
|-----------|-------------|-----------------------------------------------|
| Comum     | 10%         | 78 / 19 / 2,8 / 0,2 / 0                       |
| Incomum   | 18%         | 65 / 29 / 5,5 / 0,5 / 0                       |
| Elite     | 40% (pity)  | 45 / 42 / 11 / 1,9 / 0,1                      |
| Chefe     | 70%         | 25 / 45 / 25 / 4,7 / 0,3                      |

Lendário/Mítico de Comum, Incomum e Elite são "Lendário não especial" (opção A): não
mudam ``equipment_rarity``. "Especial" só vem de Chefe ou masmorra, sem receita e sem loja.
"""

from __future__ import annotations

from types import MappingProxyType

from asterion.domain.balance import POTION_DROP_CHANCE

# Chance (em %) de a criatura soltar um equipamento, por categoria.
EQUIPMENT_DROP_CHANCE = MappingProxyType({"common": 10, "uncommon": 18, "elite": 40, "boss": 70})

# Fase 2 da revisão de drops (autor, 2026-12-31): Pó de Têmpera e Catalisador de Elite.
# Chance (em %) de soltar 1 unidade; categoria ausente não solta.
FRAGMENT_DROP_CHANCE = MappingProxyType({"common": 5, "uncommon": 15, "elite": 70})
CATALYST_DROP_CHANCE = MappingProxyType({"uncommon": 5, "elite": 100})

# Chance (em %) de soltar 1 Poção de Cura da Região (Escala nova v1.0.0 §2.10, item 26).
HEALING_POTION_DROP_CHANCE = MappingProxyType(POTION_DROP_CHANCE)

# Faixas acumuladas (limite superior em %, raridade) por categoria, sem pity.
EQUIPMENT_RARITY_BANDS = MappingProxyType(
    {
        "common": ((78, "Comum"), (97, "Raro"), (99.8, "Épico"), (100, "Lendário")),
        "uncommon": ((65, "Comum"), (94, "Raro"), (99.5, "Épico"), (100, "Lendário")),
        "elite": (
            (45, "Comum"),
            (87, "Raro"),
            (98, "Épico"),
            (99.9, "Lendário"),
            (100, "Mítico"),
        ),
        "boss": ((25, "Comum"), (70, "Raro"), (95, "Épico"), (99.7, "Lendário"), (100, "Mítico")),
    }
)

# Categorias em que o Lendário pode ser "Especial" (Chefe de caça e masmorra).
SPECIAL_ELIGIBLE_SOURCES = frozenset({"boss", "dungeon"})


def is_special_eligible(source: str) -> bool:
    """Só Chefe e masmorra podem dar Equipamento Especial; o resto é Lendário comum."""
    return source in SPECIAL_ELIGIBLE_SOURCES
