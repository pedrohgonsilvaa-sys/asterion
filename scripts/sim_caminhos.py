"""Compara os 12 Caminhos no motor real. Somente leitura, sem banco.

Cada Caminho usa as 3 Artes (da Classe e do Caminho) que mais rendem com o jogador "bom".
- PvE: contra um Elite Equilibrado do mesmo nivel, sozinho, com 1 Pocao.
- PvP: todos contra todos, sem Pocao.
Caminhos de apoio (Guardiao, Runico) rendem mais em Grupo do que esta medida mostra.

Uso: python scripts/sim_caminhos.py LUTAS [--nivel 60] [--pvp] [--calibrar RODADAS]
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from decimal import Decimal
from itertools import combinations
from math import exp
from uuid import NAMESPACE_URL, uuid5

from sim_desbravar import RACE, allowed_actions, damage_arts, kit, play, road, use, value

from asterion.domain.arts import ACTIVE_ART_DEFINITIONS
from asterion.domain.balance import PVP_PATH_DAMAGE, PVP_PATH_LEVELS
from asterion.domain.combat import active_player_key
from asterion.domain.combat_math import resolve_combat_stats
from asterion.domain.paths import PATH_CLASS
from asterion.domain.road import Creature

ELITE = Creature(
    "sim_elite", "Elite", "elite", "balanced", 1, 60, 0, ("golpe", "golpe", "forte"),
    (
        ("golpe", "Golpe", Decimal("1.00"), 0, Decimal(0), 0),
        ("forte", "Forte", Decimal("1.60"), 0, Decimal(0), 0, None, 0, True),
    ),
)
BUILDS: dict = {}


def share(builds) -> None:
    BUILDS.update(builds)


def loadout(path: str, level: int):
    return replace(kit(PATH_CLASS[path], level), selected_path=path)


def hp_of(path: str, level: int) -> Decimal:
    equipment = loadout(path, level)
    return resolve_combat_stats(
        PATH_CLASS[path], level, RACE, equipment.contribution(), path, ()
    ).hp


def pve(path: str, level: int, arts, tag: str):
    combat = road.create_road_combat(
        uuid5(NAMESPACE_URL, f"caminho:{path}:{level}:{tag}"), "Sim", PATH_CLASS[path], RACE,
        hp_of(path, level), ELITE, level, None, player_level=level,
        equipment_configuration=loadout(path, level), active_art_ids=arts,
    )
    end, actions = play(combat, "bom", 1)
    me, foe = end.fighters["player"], end.fighters["enemy"]
    return end.result == "victory", float(me.hp / me.stats.hp - foe.hp / foe.stats.hp), actions


def pick(key):
    path, level = key
    prefix = f"path_art.{PATH_CLASS[path]}.{path}."
    own = [
        art for art, item in ACTIVE_ART_DEFINITIONS.items()
        if art.startswith(prefix) and item.min_level <= level
    ]
    options = (*own, *damage_arts(PATH_CLASS[path], level)[: 2 if own else 3])
    return key, max(
        combinations(options, min(3, len(options))),
        key=lambda arts: sum(pve(path, level, arts, f"b{i}")[1] for i in range(3)),
    )


def pve_job(args):
    path, level, runs = args
    return path, [pve(path, level, BUILDS[path, level], str(i)) for i in range(runs)]


def spec(path: str, level: int, side: str):
    return road.PlayerCombatantSpec(
        side, f"id-{side}", side, PATH_CLASS[path], RACE, level, hp_of(path, level),
        loadout(path, level), BUILDS[path, level],
    )


def pvp_job(args):
    left, right, level, runs, factors = args
    PVP_PATH_DAMAGE.update(factors)
    won = 0
    for index in range(runs):
        first, second = (left, right) if index % 2 == 0 else (right, left)
        combat = road.create_player_versus_player_combat(
            uuid5(NAMESPACE_URL, f"caminho:{left}:{right}:{level}:{index}"),
            (spec(first, level, "player"),), (spec(second, level, "enemy"),), full_hp=True,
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
        first_won = combat.fighters["player"].hp > 0 and combat.fighters["enemy"].hp <= 0
        won += first_won == (index % 2 == 0)
    return left, right, level, won / runs


def calibrate(runs: int, steps: int, levels: tuple[int, ...]) -> None:
    """Ajusta cada nivel de PVP_PATH_LEVELS e guarda a rodada mais equilibrada."""
    keys = [(path, level) for path in PATH_CLASS for level in levels]
    with ProcessPoolExecutor() as pool:
        builds = dict(pool.map(pick, keys))
    factors = {path: [float(value) for value in PVP_PATH_DAMAGE[path]] for path in PATH_CLASS}
    best = {level: (9.0,) for level in levels}
    with ProcessPoolExecutor(initializer=share, initargs=(builds,)) as pool:
        for step in range(steps):
            fixed = {p: tuple(Decimal(f"{v:.2f}") for v in row) for p, row in factors.items()}
            jobs = [
                (a, b, n, runs, fixed) for a, b in combinations(PATH_CLASS, 2)
                for n in levels
            ]
            rates = defaultdict(list)
            for left, right, level, rate in pool.map(pvp_job, jobs, chunksize=2):
                rates[left, level].append(rate)
                rates[right, level].append(1 - rate)
            for at, level in enumerate(PVP_PATH_LEVELS):
                if level not in levels:
                    continue
                mean = {p: sum(rates[p, level]) / len(rates[p, level]) for p in PATH_CLASS}
                worst = max(abs(rate - 0.5) for rate in mean.values())
                if worst < best[level][0]:
                    best[level] = (worst, {p: fixed[p][at] for p in PATH_CLASS}, mean)
                for path, rate in mean.items():
                    pull = exp((0.5 - rate) * 0.4 / (1 + step / 5))
                    factors[path][at] = min(2.0, max(0.5, factors[path][at] * pull))
            print(f"rodada {step}: " + " ".join(
                f"Nv.{n} {100 * best[n][0]:.0f}" for n in levels), flush=True)
    for path in PATH_CLASS:
        row = ", ".join(
            f'D("{best[n][1][path] if n in best else PVP_PATH_DAMAGE[path][at]:.2f}")'
            for at, n in enumerate(PVP_PATH_LEVELS)
        )
        shown = " ".join(f"{100 * best[n][2][path]:.0f}" for n in levels)
        print(f'    "{path}": ({row}),  # {shown}')


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--nivel", type=int, default=60)
    parser.add_argument("--pvp", action="store_true")
    parser.add_argument("--calibrar", type=int, default=0, help="rodadas de ajuste do PvP")
    parser.add_argument("--niveis", default="", help="com --calibrar: so estes niveis")
    args = parser.parse_args()
    if args.calibrar:
        levels = tuple(map(int, args.niveis.split(","))) if args.niveis else PVP_PATH_LEVELS
        calibrate(args.lutas, args.calibrar, levels)
        return
    keys = [(path, args.nivel) for path in PATH_CLASS]
    with ProcessPoolExecutor() as pool:
        builds = dict(pool.map(pick, keys))
    with ProcessPoolExecutor(initializer=share, initargs=(builds,)) as pool:
        solo = dict(pool.map(pve_job, [(*key, args.lutas) for key in keys]))
        rates = defaultdict(list)
        if args.pvp:
            jobs = [(a, b, args.nivel, args.lutas, {}) for a, b in combinations(PATH_CLASS, 2)]
            for left, right, _, rate in pool.map(pvp_job, jobs):
                rates[left].append(rate)
                rates[right].append(1 - rate)
    print(f"Nv.{args.nivel}: Caminho | PvE vitoria, folga de HP, acoes | PvP vitoria | Artes")
    for path in PATH_CLASS:
        rows = solo[path]
        won, margin, actions = (sum(column) / len(rows) for column in zip(*rows, strict=True))
        duel = f"{100 * sum(rates[path]) / len(rates[path]):3.0f}%" if rates[path] else "-"
        arts = " ".join(art.rsplit(".", 1)[-1] for art in builds[path, args.nivel])
        print(f"  {PATH_CLASS[path]:10}{path:12} {100 * won:3.0f}% {100 * margin:4.0f} "
              f"{actions:5.1f} | {duel} | {arts}")


if __name__ == "__main__":
    main()
