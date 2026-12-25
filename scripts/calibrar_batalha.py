"""Calibra os fatores de um formato da Batalha de Guildas ou do PvPvE. Sem banco, so leitura.

O duelo (1x1) da Batalha tem tabela propria: GUILD_DUEL_DAMAGE, por scripts/calibrar_pvp.py. No
PvPvE (--motor arena --vida 40) o fator achado e o total: divida pelo da Arena para a tabela.

Cada passo joga lutas novas, mede quanto cada Caminho puxa a margem
de vida do time e ajusta o fator dele. Um comando por nivel; o JSON em --saida continua de onde
parou.

Uso: python scripts/calibrar_batalha.py NIVEL [--tamanho 3] [--passos 5] [--processos 2]
     [--motor arena --vida 40] --saida PASTA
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


def job(args):
    size, index, level, builds, factors, seed, motor, life = args
    engine.pvp_damage = lambda cls, own, lv, **_: balance.D(f"{factors[own]:.4f}")
    engine.pvpve_damage = lambda *_: balance.D(1)
    table = random.Random(seed + str(index)).sample(PATHS, 2 * size)
    left, right = table[:size], table[size:]
    return left, right, *fight(left, right, level, builds, motor, life, f"{seed}{index}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("nivel", type=int)
    parser.add_argument("--passos", type=int, default=5)
    parser.add_argument("--processos", type=int, default=2)
    parser.add_argument("--semente", default="cal")
    parser.add_argument("--tamanho", type=int, default=2, choices=(1, 2, 3, 4))
    parser.add_argument("--lutas", type=int, default=200)
    parser.add_argument("--motor", choices=("arena", "guilda"), default="guilda")
    parser.add_argument("--vida", type=int, default=100)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    args.saida.mkdir(parents=True, exist_ok=True)
    path = args.saida / f"fator_{args.motor}_{args.tamanho}x{args.tamanho}_{args.nivel}.json"
    history = json.loads(path.read_text()) if path.exists() else [
        {name: float(balance.pvp_damage(None, name, args.nivel, guild=args.motor == "guilda",
                                       team=args.tamanho))
         for name in PATHS}
    ]
    with ProcessPoolExecutor(args.processos, initializer=set_build, initargs=({},)) as pool:
        keys = [(name, args.nivel) for name in PATHS]
        builds = {name: arts for (name, _), arts in pool.map(pick, keys)}
        for _ in range(args.passos):
            step, factors = len(history), history[-1]
            jobs = [
                (args.tamanho, index, args.nivel, builds, factors,
                 f"{args.semente}{step}:{args.tamanho}:", args.motor, args.vida)
                for index in range(args.lutas)
            ]
            rows = []
            for row in pool.map(job, jobs, chunksize=4):
                # A margem sozinha esconde quem vence por pouco: a vitoria tambem conta.
                left, right, points, gap, length = row
                rows.append((left, right, points, gap + 0.15 * (2 * points - 1), length))
            found = pulls(rows)
            print(f"Nv.{args.nivel} passo {step}: maior desvio {max(map(abs, found.values())):.3f}",
                  flush=True)
            gain = 0.9 / (1 + step / 3)
            new = {name: factors[name] * exp(-gain * found[name]) for name in PATHS}
            center = exp(mean(log(value) for value in new.values()))
            history.append({name: value / center for name, value in new.items()})
            path.write_text(json.dumps(history))


if __name__ == "__main__":
    main()
