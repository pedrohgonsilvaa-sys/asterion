"""O Chefe cresce com o equipamento do grupo (balanceamento geral, decisão do autor, 2026-12-29).

Vale em Covil, Juramento, Expedição e Masmorra. Cada passiva, Runa, Encantamento, espaço extra de
cinto e mistura sobe um pouco o HP e o ATQ dos inimigos, menos do que dá ao jogador. Quem não tem
nada disso enfrenta os mesmos inimigos de antes. Os pesos seguem o quanto cada fonte pesou em
``scripts/sim_chefes.py``.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import replace
from decimal import Decimal

from asterion.domain.consumables import CONSUMABLE_CATALOG, ConsumableFamily
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.rounding import game_ceil

D = Decimal

PASSIVE_WEIGHT = {"Épico": D("0.5"), "Lendário": D(1), "Mítico": D("1.5")}
PART_WEIGHT = {
    "Comum": D("0.2"), "Raro": D("0.4"), "Rara": D("0.4"), "Épico": D("0.6"), "Épica": D("0.6"),
    "Lendário": D("0.8"), "Lendária": D("0.8"), "Mítico": D(1), "Mítica": D(1),
}
# Quanto é "cheio" de cada fonte: 7 peças com passiva Lendária, Runa e Encantamento Míticos em
# todas, os 7 espaços extras e as 10 posições com mistura.
FULL_PASSIVES, FULL_PARTS, FULL_EXTRA_SLOTS, FULL_MIXTURES = D(7), D(14), D(7), D(10)
BASE_SLOTS = 3
# Peso de cada fonte cheia.
PASSIVES, EXTRA_SLOTS, PARTS, MIXTURES = D(1), D("0.7"), D("0.5"), D("0.4")

# HP e ATQ a mais dos inimigos por ponto de ameaça, por número de jogadores (1, 2, 3...).
# Calibrado com ``scripts/sim_chefes.py`` para as metas de 2026-12-29 (docs/DECISIONS.md).
CONTENT_SCALE: dict[str, tuple[Decimal, ...]] = {
    "covil": (D("0.17"), D("0.17"), D("0.17"), D("0.14")),
    "juramento": (D("0.20"), D("0.20"), D("0.23"), D("0.23")),
    "expedicao": (D("0.23"), D("0.21"), D("0.19"), D("0.17"), D("0.14"), D("0.11")),
    "masmorra": (D("0.23"), D("0.23"), D("0.23"), D("0.23")),
}


def member_threat(
    equipment: EquipmentConfigurationSnapshot, belt: Mapping[str, int]
) -> Decimal:
    """Ameaça de um jogador; ``belt`` é ``{id do frasco: quantidade}`` no começo da luta."""
    passives = sum(
        (PASSIVE_WEIGHT.get(item.rarity, D(0)) for item in equipment.items if item.passive),
        D(0),
    )
    parts = D(0)
    for item in equipment.items:
        installed = [item.rune, item.enchantment, *(rune for _, rune in item.runes)]
        # Na arma de duas mãos ``rune`` e ``runes`` podem repetir a mesma Runa.
        for part in {id(part): part for part in installed if part is not None}.values():
            parts += PART_WEIGHT.get(part.rarity, D(0))
    flasks = sum(belt.values())
    mixtures = sum(
        count
        for item_id, count in belt.items()
        if CONSUMABLE_CATALOG[item_id].family is not ConsumableFamily.HEALING
    )
    return (
        PASSIVES * min(D(1), passives / FULL_PASSIVES)
        + PARTS * min(D(1), parts / FULL_PARTS)
        + EXTRA_SLOTS * min(D(1), D(max(0, flasks - BASE_SLOTS)) / FULL_EXTRA_SLOTS)
        + MIXTURES * min(D(1), D(mixtures) / FULL_MIXTURES)
    )


def raise_enemies(
    combat,
    content: str,
    members: Iterable[tuple[EquipmentConfigurationSnapshot, Mapping[str, int]]],
) -> None:
    """Sobe HP e ATQ de quem não é jogador, pela ameaça média do grupo. Chamar ao criar a luta.

    ``members`` é ``(equipamento, cinto)`` de cada jogador.
    """
    members = tuple(members)
    threat = sum((member_threat(gear, belt) for gear, belt in members), D(0)) / len(members)
    scale = CONTENT_SCALE[content]
    extra = scale[min(len(members), len(scale)) - 1] * threat
    for fighter in combat.fighters.values():
        if fighter.character_class or not threat:  # jogadores têm Classe
            continue
        full = fighter.hp >= fighter.stats.hp
        fighter.stats = replace(
            fighter.stats,
            hp=game_ceil(fighter.stats.hp * (1 + extra)),
            attack=fighter.stats.attack * (1 + extra),
        )
        if full:
            fighter.hp = fighter.stats.hp
