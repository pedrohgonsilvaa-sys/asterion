"""Compara os 12 Caminhos no motor real. Somente leitura, sem banco.

Personagem tipico de ``sim_jogador_real`` e as 3 Artes que mais rendem com o jogador "bom".
- PvE: contra um Elite Equilibrado do mesmo nivel, sozinho, com 1 Pocao.
- PvP: todos contra todos, sem Pocao, turnos simultaneos (ver sim_pvp.py).
Caminhos de apoio (Guardiao, Runico) rendem mais em Grupo do que esta medida mostra.

Uso: python scripts/sim_caminhos.py LUTAS [--nivel 60] [--pvp] [--niveis 30,60]
     [--motor guilda] [--semente b] [--calibrar RODADAS]
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from itertools import combinations
from uuid import NAMESPACE_URL, uuid5

from sim_desbravar import RACE, play, road
from sim_jogador_real import loadout, pick_arts, stats_of
from sim_pvp import add_build_options, calibrate, duel, report, set_build, spec

from asterion.domain.balance import PVP_PATH_DAMAGE, PVP_PATH_LEVELS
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


def share(builds, build) -> None:
    BUILDS.update(builds)
    set_build(build)


def pve(path: str, level: int, arts, tag: str):
    combat = road.create_road_combat(
        uuid5(NAMESPACE_URL, f"caminho:{path}:{level}:{tag}"), "Sim", PATH_CLASS[path], RACE,
        stats_of(PATH_CLASS[path], level, loadout(path, level)).hp, ELITE, level, None,
        player_level=level, equipment_configuration=loadout(path, level), active_art_ids=arts,
    )
    end, actions = play(combat, "bom", 1)
    me, foe = end.fighters["player"], end.fighters["enemy"]
    return end.result == "victory", float(me.hp / me.stats.hp - foe.hp / foe.stats.hp), actions


def pick(key):
    path, level = key
    return key, pick_arts(path, level, loadout(path, level), "bom")


def pve_job(args):
    path, level, runs = args
    return path, [pve(path, level, BUILDS[path, level], str(i)) for i in range(runs)]


def pvp_spec(path: str, level: int, side: str):
    return spec(PATH_CLASS[path], level, side, path, BUILDS[path, level])


def pvp_job(args):
    left, right, level, runs, factors, engine, seed = args
    PVP_PATH_DAMAGE.update(factors)
    return [
        (left, right, level, *duel(left, right, level, index, engine, seed, pvp_spec))
        for index in range(runs)
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--nivel", type=int, default=60)
    parser.add_argument("--pvp", action="store_true")
    parser.add_argument("--niveis", default="", help="so estes niveis (calibrar ou PvP)")
    add_build_options(parser)
    args = parser.parse_args()
    levels = tuple(map(int, args.niveis.split(","))) if args.niveis else ()
    build = {"raridade": args.raridade, "grau": args.grau, "style": args.style}
    levels = levels or (PVP_PATH_LEVELS if args.calibrar else (args.nivel,))
    keys = [(path, level) for path in PATH_CLASS for level in levels]
    with ProcessPoolExecutor(args.processos) as pool:
        builds = dict(pool.map(pick, keys))
    with ProcessPoolExecutor(args.processos, initializer=share, initargs=(builds, build)) as pool:
        if args.calibrar:
            calibrate(pool, pvp_job, "PVP_PATH_DAMAGE", levels, args, (0.5, 2.0))
            return
        if args.pvp:
            jobs = [
                (a, b, n, args.lutas, {}, args.motor, args.semente)
                for a, b in combinations(PATH_CLASS, 2) for n in levels
            ]
            rows = [row for chunk in pool.map(pvp_job, jobs) for row in chunk]
            report(rows, levels, tuple(PATH_CLASS))
            return
        solo = dict(pool.map(pve_job, [(*key, args.lutas) for key in keys]))
    print(f"Nv.{args.nivel}: Caminho | PvE vitoria, folga de HP, acoes | Artes")
    for path in PATH_CLASS:
        rows = solo[path]
        won, margin, actions = (sum(column) / len(rows) for column in zip(*rows, strict=True))
        arts = " ".join(art.rsplit(".", 1)[-1] for art in builds[path, args.nivel])
        print(f"  {PATH_CLASS[path]:10}{path:12} {100 * won:3.0f}% {100 * margin:4.0f} "
              f"{actions:5.1f} | {arts}")


if __name__ == "__main__":
    main()
