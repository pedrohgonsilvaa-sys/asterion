"""Mede os efeitos dos itens das Missoes Principais. Somente leitura, sem banco.

PvP: dois personagens iguais (mesma Classe, pecas e Artes) e so um lado usa o efeito; ele troca
de lado a cada luta. 50% e o empate.

Uso: python scripts/sim_itens_missao.py LUTAS [--niveis 30,60] [--so vigia,colosso] [--processos 4]
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from uuid import NAMESPACE_URL, uuid5

from sim_desbravar import CLASSES, road
from sim_pvp import fast_copies, fight, pick_arts, share_arts, spec

from asterion.domain import mission_effects as missions

EFFECTS = {
    "vigia": (missions.VIGIA,),
    "matriarca": (missions.MATRIARCA,),
    "arconte": (missions.ARCONTE,),
    "matriz": (missions.MATRIZ,),
    "colosso": (missions.COLOSSO,),
    "regente": (missions.REGENTE,),
}
EFFECTS["todos"] = tuple(effect for (effect,) in EFFECTS.values())
EFFECTS["nenhum"] = ()


def equip(member, effects):
    equipment = member.equipment_configuration
    items = list(equipment.items)
    for index, effect in enumerate(effects):
        items[index] = replace(items[index], mission_effect=effect)
    return replace(member, equipment_configuration=replace(equipment, items=tuple(items)))


def job(args):
    name, cls, level, runs = args
    points = 0.0
    for index in range(runs):
        sides = [spec(cls, level, side) for side in ("player", "enemy")]
        owner = index % 2
        sides[owner] = equip(sides[owner], EFFECTS[name])
        combat = road.create_player_versus_player_combat(
            uuid5(NAMESPACE_URL, f"item-missao:{cls}:{level}:{index // 2}"),
            (sides[0],), (sides[1],), full_hp=True,
        )
        score = fight(combat)[0]
        points += 1 - score if owner else score
    return name, level, points, runs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="30,60")
    parser.add_argument("--so", default=",".join(EFFECTS))
    parser.add_argument("--processos", type=int, default=4)
    args = parser.parse_args()
    fast_copies()
    levels = [int(level) for level in args.niveis.split(",")]
    arts = dict(pick_arts((cls, level)) for cls in CLASSES for level in levels)
    jobs = [
        (name, cls, level, args.lutas)
        for name in args.so.split(",") for level in levels for cls in CLASSES
    ]
    found: dict = {}
    with ProcessPoolExecutor(
        args.processos, initializer=share_arts, initargs=(arts, {"sorteios": 0})
    ) as pool:
        for name, level, points, runs in pool.map(job, jobs):
            old = found.get((name, level), (0.0, 0))
            found[name, level] = (old[0] + points, old[1] + runs)
    for (name, level), (points, runs) in found.items():
        error = 50 / runs**0.5
        rate = 100 * points / runs
        print(f"{name:10} Nv.{level} vence {rate:4.1f}% (erro {error:.1f}, n={runs})")


if __name__ == "__main__":
    main()
