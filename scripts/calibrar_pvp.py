"""Calibra as medias do PvP pela margem de vida no fim da luta. Somente leitura, sem banco.

A margem (HP que sobra de um lado menos o do outro) diz mais que vitoria ou derrota: com ela, 4
lutas por par bastam para acertar a media de cada Classe ou Caminho. Um processo por nivel; para
varios niveis, abra varios comandos ao mesmo tempo. O resultado fica em JSON na pasta --saida e
continua de onde parou.

Uso: python scripts/calibrar_pvp.py classes|caminhos NIVEL [--passos 3] [--lutas 4]
     [--motor guilda] [--style -1] --saida PASTA
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from itertools import combinations
from math import exp, log
from pathlib import Path
from statistics import mean

import sim_pvp
from sim_caminhos import BUILDS, pick, pvp_spec
from sim_desbravar import CLASSES
from sim_pvp import ARTS, duel, pick_arts, set_build, spec

from asterion.domain import balance
from asterion.domain import combat as engine
from asterion.domain.paths import PATH_CLASS

LAST: dict = {}


def watch_margin() -> None:
    """Guarda o ultimo estado real da luta, para ler o HP que sobrou."""
    resolve = sim_pvp.resolve

    def spy(combat, choices, motor):
        after = resolve(combat, choices, motor)
        if after.rng_cursor < sim_pvp.POLICY_RNG_OFFSET:
            LAST["combat"] = after
        return after

    sim_pvp.resolve = spy


def margin(index: int) -> float:
    left, right = (LAST["combat"].fighters[key] for key in ("player", "enemy"))
    value = float(left.hp / left.stats.hp - right.hp / right.stats.hp)
    return -value if index % 2 else value


def build_for(names, level: int, folder: Path) -> None:
    for name in names:
        cache = folder / f"artes_{name}_{level}.json"
        if cache.exists():
            arts = tuple(json.loads(cache.read_text()))
        else:
            arts = (pick if name in PATH_CLASS else pick_arts)((name, level))[1]
            cache.write_text(json.dumps(arts))
        (BUILDS if name in PATH_CLASS else ARTS)[name, level] = arts


def play_all(names, level: int, runs: int, motor: str, seed: str):
    make = pvp_spec if names[0] in PATH_CLASS else spec
    margins, points = defaultdict(list), defaultdict(list)
    for left, right in combinations(names, 2):
        for index in range(runs):
            score, *_ = duel(left, right, level, index, motor, seed, make)
            # A margem sozinha esconde quem vence por pouco (o Bastiao ficava em 34% na Arena com
            # margem zero): a vitoria tambem conta.
            bonus = (0.15 if motor == "guilda" else 0.4) * (2 * score - 1)
            margins[left, right].append(margin(index) + bonus)
            points[left, right].append(score)
    return margins, points


def skills(names, table) -> dict[str, float]:
    return {
        name: sum(
            mean(values) * (1 if name == left else -1)
            for (left, right), values in table.items() if name in (left, right)
        ) / len(names)
        for name in names
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("tipo", choices=("classes", "caminhos"))
    parser.add_argument("nivel", type=int)
    parser.add_argument("--passos", type=int, default=3)
    parser.add_argument("--lutas", type=int, default=4)
    parser.add_argument("--motor", choices=("arena", "guilda"), default="arena")
    parser.add_argument("--semente", default="cal")
    parser.add_argument("--style", type=int, default=0, help="Talentos: 0/1/2; -1 mistura")
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    args.saida.mkdir(parents=True, exist_ok=True)
    names = tuple(CLASSES) if args.tipo == "classes" else tuple(PATH_CLASS)
    set_build({"style": args.style})
    build_for(names, args.nivel, args.saida)
    watch_margin()
    path = args.saida / f"fator_{args.motor}_{args.tipo}_{args.nivel}.json"
    if path.exists():
        history = json.loads(path.read_text())
    else:
        history = [{
            name: float(balance.pvp_damage(
                PATH_CLASS.get(name, name), name if name in PATH_CLASS else None, args.nivel))
            for name in names
        }]
    for _ in range(args.passos):
        step = len(history)
        factors = history[-1]
        engine.pvp_damage = lambda cls, own, level, f=factors, **_: (
            balance.D(f"{f[own or cls]:.4f}"))
        table, _ = play_all(names, args.nivel, args.lutas, args.motor, f"{args.semente}{step}")
        found = skills(names, table)
        print(f"Nv.{args.nivel} passo {step}: maior desvio de margem "
              f"{max(map(abs, found.values())):.3f}", flush=True)
        # 10% de dano a mais rendem cerca de 0,1 de margem e, com a vitoria junto, 0,3 na Arena.
        pull = (0.9 if args.motor == "guilda" else 0.3) / (1 + max(0, step - 2) / 2)
        new = {name: factors[name] * exp(-found[name] * pull) for name in names}
        center = exp(mean(log(value) for value in new.values()))
        history.append({name: value / center for name, value in new.items()})
        path.write_text(json.dumps(history))


if __name__ == "__main__":
    main()
