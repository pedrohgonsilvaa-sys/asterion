"""Acha as criaturas de caca duras demais e o fator de dano que as traz para a meta.

So alivia: criatura dentro do limite fica com fator 1 e nao aparece na tabela. Mede o nivel de
entrada e o maximo de cada uma contra as seis Classes, com os jogadores "normal" e "basico" de
``sim_desbravar.py``. Imprime as linhas prontas para ``CREATURE_DAMAGE`` em ``domain/balance.py``.

Uso: python scripts/calibrar_criaturas.py LUTAS_POR_CLASSE
"""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal

from sim_desbravar import CLASSES, REGIONS, damage_arts, play, potions_for, road, setup

from asterion.domain.balance import CREATURE_DAMAGE

# Derrota maxima (jogador "normal", jogador "basico"), no kit Comum.
LIMIT = {"common": (0.30, 0.80), "uncommon": (0.35, 0.95), "elite": (0.50, 1.00)}
FIRST_LEVEL_LIMIT = (0.20, 0.45)  # quem acabou de criar o personagem
FACTORS = [round(0.50 + 0.02 * step, 2) for step in range(26)]  # 0,50 a 1,00


def hunted() -> list:
    ids = []
    for names, _ in REGIONS.values():
        for name in names.split():
            for creature_id, _weight in getattr(road, f"{name}_PROFILE").creature_weights:
                if creature_id not in ids:
                    ids.append(creature_id)
    return [road.creature_for(creature_id) for creature_id in ids]


def loss(creature, level: int, factor: float, runs: int, tag: str, policy: str) -> float:
    CREATURE_DAMAGE[creature.creature_id] = (Decimal(str(factor)),) * 2
    # Nas Terras do Ocaso o inimigo costuma estar um nivel acima do jogador.
    player = level - 1 if 3 <= level <= 10 else level
    lost = 0
    for cls in CLASSES:
        arts = damage_arts(cls, player)
        for index in range(runs):
            combat = setup(cls, player, creature, level, f"{tag}:{index}", arts=arts)
            end, _ = play(combat, policy, potions_for(creature.category))
            lost += end.result != "victory"
    return lost / (runs * len(CLASSES))


def job(args):
    creature_id, level, runs = args
    creature = road.creature_for(creature_id)
    limits = FIRST_LEVEL_LIMIT if level == 1 else LIMIT[creature.category]

    def measure(factor: float, tag: str) -> list[float]:
        return [loss(creature, level, factor, runs, tag, p) for p in ("normal", "basico")]

    def fits(rates: list[float]) -> bool:
        return all(rate <= limit for rate, limit in zip(rates, limits, strict=True))

    before = measure(1.0, "busca")
    if fits(before):
        return creature_id, level, 1.0, before, before
    low, high = 0, len(FACTORS) - 1  # high ja se sabe que passa do limite
    while high - low > 1:
        middle = (low + high) // 2
        if fits(measure(FACTORS[middle], "busca")):
            low = middle
        else:
            high = middle
    return creature_id, level, FACTORS[low], before, measure(FACTORS[low], "confere")


def main() -> None:
    runs = int(sys.argv[1])
    creatures = hunted()
    jobs = [(c.creature_id, n, runs) for c in creatures for n in (c.unlock_level, c.max_level)]
    with ProcessPoolExecutor() as pool:
        found = {(row[0], row[1]): row[2:] for row in pool.map(job, jobs)}
    for creature in creatures:
        rows = [found[creature.creature_id, n] for n in (creature.unlock_level, creature.max_level)]
        if all(factor == 1.0 for factor, *_ in rows):
            continue
        factors = ", ".join(f'D("{factor:.2f}")' for factor, *_ in rows)
        notes = "; ".join(
            f"{b[0]:.0%}->{a[0]:.0%} normal, {b[1]:.0%}->{a[1]:.0%} basico" for _, b, a in rows
        )
        print(f'    "{creature.creature_id}": ({factors}),')
        print(f"    # {creature.category} {creature.unlock_level}-{creature.max_level}: {notes}")


if __name__ == "__main__":
    main()
