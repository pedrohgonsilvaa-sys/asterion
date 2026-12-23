"""Mede o PvP 1x1 entre as seis Classes no motor real. Somente leitura, sem banco.

Mesmo nivel e kit (Comum +0), Artes gerais liberadas, sem Caminho nem Talento. Cada par luta nas
duas posicoes. Os dois lados escolhem a melhor acao a cada vez (sem Pocao: PvP nao permite).

Uso: python scripts/sim_pvp.py LUTAS [--niveis 10,30,60] [--calibrar RODADAS]
Com ``--calibrar``, procura o fator de dano de cada Classe que aproxima todas de 50%.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from itertools import combinations
from math import exp
from uuid import NAMESPACE_URL, uuid5

from sim_desbravar import CLASSES, RACE, allowed_actions, arts_for, kit, road, use, value

from asterion.domain.balance import PVP_CLASS_DAMAGE
from asterion.domain.combat import active_player_key
from asterion.domain.combat_math import resolve_combat_stats


def spec(cls: str, level: int, side: str):
    equipment = kit(cls, level)
    hp = resolve_combat_stats(cls, level, RACE, equipment.contribution(), None, ()).hp
    return road.PlayerCombatantSpec(
        side, f"id-{side}", side, cls, RACE, level, hp, equipment, arts_for(cls, level)
    )


def duel(left: str, right: str, level: int, index: int):
    combat = road.create_player_versus_player_combat(
        uuid5(NAMESPACE_URL, f"pvp:{left}:{right}:{level}:{index}"),
        (spec(left, level, "player"),), (spec(right, level, "enemy"),), full_hp=True,
    )
    for _ in range(300):
        if combat.result:
            break
        me = active_player_key(combat)
        foe = "enemy" if me == "player" else "player"
        options = [use(combat, key, foe, me) for key in allowed_actions(combat)]
        combat = max(
            (item for item in options if item is not combat),
            key=lambda item: value(combat, item, me, foe),
        )
    alive = {key: fighter.hp > 0 for key, fighter in combat.fighters.items()}
    return alive["player"] and not alive["enemy"], combat.round


def job(args):
    left, right, level, runs, factors = args
    PVP_CLASS_DAMAGE.update(factors)
    out = []
    for index in range(runs):
        first, second = (left, right) if index % 2 == 0 else (right, left)
        won, rounds = duel(first, second, level, index)
        out.append((left, right, level, won == (index % 2 == 0), rounds))
    return out


def calibrate(pool, levels: list[int], runs: int, steps: int) -> None:
    factors = {cls: float(PVP_CLASS_DAMAGE[cls]) for cls in CLASSES}
    for step in range(steps):
        fixed = {cls: Decimal(f"{factor:.2f}") for cls, factor in factors.items()}
        jobs = [(a, b, n, runs, fixed) for a, b in combinations(CLASSES, 2) for n in levels]
        wins = defaultdict(list)
        for left, right, level, left_won, _ in (r for c in pool.map(job, jobs) for r in c):
            wins[left, level].append(left_won)
            wins[right, level].append(not left_won)
        print(f"rodada {step}")
        for cls in CLASSES:
            rates = [sum(wins[cls, n]) / len(wins[cls, n]) for n in levels]
            shown = " ".join(f"{100 * rate:4.0f}" for rate in rates)
            print(f"  {cls:10} x{fixed[cls]}  {shown}")
            pull = 0.5 - sum(rates) / len(rates)
            factors[cls] = min(1.5, max(0.6, factors[cls] * exp(pull * 0.5 / (1 + step / 4))))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="1,10,30,60")
    parser.add_argument("--calibrar", type=int, default=0)
    args = parser.parse_args()
    levels = [int(value) for value in args.niveis.split(",")]
    if args.calibrar:
        with ProcessPoolExecutor() as pool:
            calibrate(pool, levels, args.lutas, args.calibrar)
        return
    jobs = [(a, b, n, args.lutas, {}) for a, b in combinations(CLASSES, 2) for n in levels]
    with ProcessPoolExecutor() as pool:
        rows = [row for chunk in pool.map(job, jobs) for row in chunk]
    for level in levels:
        score, rounds = defaultdict(lambda: defaultdict(list)), []
        for left, right, at, left_won, length in rows:
            if at == level:
                score[left][right].append(left_won)
                score[right][left].append(not left_won)
                rounds.append(length)
        length = sum(rounds) / len(rounds)
        print(f"\nNv.{level}: % de vitoria da linha contra a coluna; rodadas {length:.1f}")
        print(" " * 11 + "".join(f"{c[:9]:>10}" for c in CLASSES) + "     media")
        for a in CLASSES:
            values = {b: 100 * sum(v) / len(v) for b, v in score[a].items()}
            cells = "".join(f"{values[b]:10.0f}" if b in values else f"{'-':>10}" for b in CLASSES)
            print(f"{a:11}{cells}{sum(values.values()) / len(values):10.0f}")


if __name__ == "__main__":
    main()
