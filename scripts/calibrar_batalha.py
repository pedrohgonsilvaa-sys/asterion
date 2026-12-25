"""Calibra os fatores da Batalha de Guildas (1x1, 2x2 e 3x3 juntos). Sem banco, so leitura.

Cada passo joga lutas novas nos tres formatos da Batalha, mede quanto cada Caminho puxa a margem
de vida do time e ajusta o fator dele. Um comando por nivel; o JSON em --saida continua de onde
parou.

Uso: python scripts/calibrar_batalha.py NIVEL [--passos 5] [--processos 2] --saida PASTA
"""

from __future__ import annotations

import argparse
import json
import random
from concurrent.futures import ProcessPoolExecutor
from math import exp, log
from pathlib import Path
from statistics import mean

from sim_caminhos import pick
from sim_pvp import set_build
from sim_times import fight, pulls

from asterion.domain import balance
from asterion.domain import combat as engine
from asterion.domain.paths import PATH_CLASS

PATHS = tuple(PATH_CLASS)
# tamanho do time -> (lutas por passo, peso na media)
PLAN = {1: (132, 0.30), 2: (72, 0.35), 3: (60, 0.35)}


def job(args):
    size, index, level, builds, factors, seed = args
    engine.pvp_damage = lambda cls, own, lv, **_: balance.D(f"{factors[own]:.4f}")
    table = random.Random(seed + str(index)).sample(PATHS, 2 * size)
    left, right = table[:size], table[size:]
    return size, (left, right, *fight(left, right, level, builds, "guilda", 100, f"{seed}{index}"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("nivel", type=int)
    parser.add_argument("--passos", type=int, default=5)
    parser.add_argument("--processos", type=int, default=2)
    parser.add_argument("--semente", default="cal")
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    args.saida.mkdir(parents=True, exist_ok=True)
    path = args.saida / f"fator_guilda_caminhos_{args.nivel}.json"
    history = json.loads(path.read_text()) if path.exists() else [
        {name: float(balance.pvp_damage(None, name, args.nivel, guild=True))
         for name in PATHS}
    ]
    with ProcessPoolExecutor(args.processos, initializer=set_build, initargs=({},)) as pool:
        keys = [(name, args.nivel) for name in PATHS]
        builds = {name: arts for (name, _), arts in pool.map(pick, keys)}
        for _ in range(args.passos):
            step, factors = len(history), history[-1]
            jobs = [
                (size, index, args.nivel, builds, factors, f"{args.semente}{step}:{size}:")
                for size, (runs, _) in PLAN.items() for index in range(runs)
            ]
            rows: dict = {size: [] for size in PLAN}
            for size, row in pool.map(job, jobs, chunksize=4):
                if size == 1:
                    # No 1x1 a margem e pequena e esconde quem vence: a vitoria tambem conta.
                    left, right, points, gap, length = row
                    row = (left, right, points, gap + 0.15 * (2 * points - 1), length)
                rows[size].append(row)
            found = dict.fromkeys(PATHS, 0.0)
            for size, (_, weight) in PLAN.items():
                for name, value in pulls(rows[size]).items():
                    found[name] += weight * value
            draws = mean(row[2] == 0.5 for row in rows[1])
            print(f"Nv.{args.nivel} passo {step}: maior desvio {max(map(abs, found.values())):.3f}"
                  f", empate 1x1 {100 * draws:.0f}%", flush=True)
            gain = 0.9 / (1 + step / 3)
            new = {name: factors[name] * exp(-gain * found[name]) for name in PATHS}
            center = exp(mean(log(value) for value in new.values()))
            history.append({name: value / center for name, value in new.items()})
            path.write_text(json.dumps(history))


if __name__ == "__main__":
    main()
