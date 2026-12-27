"""Cada Raca contra o Velado na Arena, com margem de erro. Sem banco, so leitura.

Caminhos, Talentos e pecas sorteados; cada luta e jogada dos dois lados. 50% = igual ao Velado.

Uso: python scripts/precisao_racas.py --niveis 30,60 --lutas 720 [--semente b] [--processos 4]
"""

from __future__ import annotations

import argparse
import json
import random
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from statistics import mean
from tempfile import gettempdir
from uuid import NAMESPACE_URL, uuid5

from precisao_pvp import PATHS, start
from sim_caminhos import pick, pvp_spec
from sim_desbravar import road
from sim_pvp import BUILD, fight
from sim_variantes import BASE_RACE, RACES, hp_of


def job(args):
    race, level, index, seed = args
    dice = random.Random(f"{seed}:{level}:{index // 2}")
    mine, foe = dice.sample(PATHS, 2)
    BUILD["luta"] = f"{seed}:{level}:{index // 2}"
    swap = index % 2 == 1

    def side(path, name, own):
        item = pvp_spec(path, level, name)
        hp = hp_of(item.character_class, level, item.equipment_configuration, own)
        return replace(item, race=own, hp=hp)

    teams = [side(mine, "enemy" if swap else "player", race),
             side(foe, "player" if swap else "enemy", BASE_RACE)]
    if swap:
        teams.reverse()
    combat = road.create_player_versus_player_combat(
        uuid5(NAMESPACE_URL, f"raca:{seed}:{level}:{index}"), (teams[0],), (teams[1],),
        full_hp=True,
    )
    score = fight(combat)[0]
    return 1 - score if swap else score


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--niveis", default="30,60")
    parser.add_argument("--lutas", type=int, default=720)
    parser.add_argument("--racas", default=",".join(RACES))
    parser.add_argument("--semente", default="a")
    parser.add_argument("--processos", type=int, default=4)
    args = parser.parse_args()
    levels = [int(value) for value in args.niveis.split(",")]
    cache = Path(gettempdir()) / "asterion_artes.json"
    known = json.loads(cache.read_text()) if cache.exists() else {}
    missing = [(p, n) for n in levels for p in PATHS if f"{p}:{n}" not in known]
    if missing:
        with ProcessPoolExecutor(args.processos) as pool:
            known |= {f"{p}:{n}": arts for (p, n), arts in pool.map(pick, missing)}
        cache.write_text(json.dumps(known))
    builds = {(p, n): tuple(known[f"{p}:{n}"]) for n in levels for p in PATHS}
    with ProcessPoolExecutor(args.processos, initializer=start, initargs=(builds,)) as pool:
        for level in levels:
            for race in args.racas.split(","):
                jobs = [(race, level, index, args.semente) for index in range(args.lutas)]
                rate = mean(pool.map(job, jobs, chunksize=8))
                print(f"Nv.{level} {race:13} {100 * rate:3.0f}% (erro {50 / args.lutas**0.5:.1f})",
                      flush=True)


if __name__ == "__main__":
    main()
