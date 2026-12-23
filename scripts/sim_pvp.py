"""Mede o PvP 1x1 entre as seis Classes no motor real. Somente leitura, sem banco.

Mesmo nivel e kit (Comum +0), Artes gerais liberadas, sem Caminho nem Talento. Cada par luta nas
duas posicoes. Os dois lados escolhem a melhor acao a cada vez (sem Pocao: PvP nao permite).

Uso: python scripts/sim_pvp.py LUTAS [--niveis 10,30,60] [--calibrar RODADAS]
Com ``--calibrar``, procura, em cada nivel de PVP_LEVELS, o fator que aproxima todas de 50%.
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

from asterion.domain.balance import PVP_CLASS_DAMAGE, PVP_LEVELS
from asterion.domain.combat import active_player_key
from asterion.domain.combat_math import resolve_combat_stats

ARTS: dict[tuple[str, int], tuple[str, ...]] = {}  # preenchido uma vez, para todos os processos


def pick_arts(key):
    return key, arts_for(*key)


def share_arts(arts) -> None:
    ARTS.update(arts)


def spec(cls: str, level: int, side: str):
    equipment = kit(cls, level)
    hp = resolve_combat_stats(cls, level, RACE, equipment.contribution(), None, ()).hp
    return road.PlayerCombatantSpec(
        side, f"id-{side}", side, cls, RACE, level, hp, equipment, ARTS[cls, level]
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


def calibrate(pool, runs: int, steps: int) -> None:
    """Ajusta cada nivel de PVP_LEVELS sozinho e guarda a rodada mais equilibrada."""
    factors = {cls: [float(value) for value in PVP_CLASS_DAMAGE[cls]] for cls in CLASSES}
    best = {level: (999.0, None) for level in PVP_LEVELS}
    for step in range(steps):
        fixed = {c: tuple(Decimal(f"{v:.2f}") for v in row) for c, row in factors.items()}
        jobs = [(a, b, n, runs, fixed) for a, b in combinations(CLASSES, 2) for n in PVP_LEVELS]
        wins = defaultdict(list)
        for left, right, level, left_won, _ in (r for c in pool.map(job, jobs) for r in c):
            wins[left, level].append(left_won)
            wins[right, level].append(not left_won)
        for at, level in enumerate(PVP_LEVELS):
            rates = {cls: sum(wins[cls, level]) / len(wins[cls, level]) for cls in CLASSES}
            worst = max(abs(rate - 0.5) for rate in rates.values())
            if worst < best[level][0]:
                best[level] = (worst, {cls: fixed[cls][at] for cls in CLASSES}, rates)
            for cls, rate in rates.items():
                pull = exp((0.5 - rate) * 0.35 / (1 + step / 4))
                factors[cls][at] = min(1.6, max(0.6, factors[cls][at] * pull))
        print(f"rodada {step}: " + " ".join(f"Nv.{n} {100 * best[n][0]:.0f}" for n in PVP_LEVELS),
              flush=True)
    for cls in CLASSES:
        row = ", ".join(f'D("{best[n][1][cls]}")' for n in PVP_LEVELS)
        rates = " ".join(f"{100 * best[n][2][cls]:.0f}" for n in PVP_LEVELS)
        print(f'    "{cls}": ({row}),  # {rates}')

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="1,10,30,60")
    parser.add_argument("--calibrar", type=int, default=0)
    args = parser.parse_args()
    levels = [int(value) for value in args.niveis.split(",")]
    wanted = PVP_LEVELS if args.calibrar else levels
    with ProcessPoolExecutor() as pool:
        arts = dict(pool.map(pick_arts, [(cls, n) for cls in CLASSES for n in wanted]))
    if args.calibrar:
        with ProcessPoolExecutor(initializer=share_arts, initargs=(arts,)) as pool:
            calibrate(pool, args.lutas, args.calibrar)
        return
    jobs = [(a, b, n, args.lutas, {}) for a, b in combinations(CLASSES, 2) for n in levels]
    with ProcessPoolExecutor(initializer=share_arts, initargs=(arts,)) as pool:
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
