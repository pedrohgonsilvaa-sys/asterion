"""Mede e calibra qualquer luta entre jogadores com margem de erro. Sem banco, so leitura.

Diferente de ``sim_times.py`` e ``sim_caminhos.py``: cada Caminho joga o mesmo numero de lutas, os
tres estilos de Talento entram misturados, os atributos das pecas e o trio de Artes (um dos
``TRIOS`` que mais rendem) mudam a cada luta, e a saida separa desequilibrio de sorte:
- "erro" e a margem de uma media (1 desvio);
- "real" e o quanto as medias variam depois de descontar a sorte (0 = tudo igual).

Modos: arena; guilda (Batalha de Guildas); pvpve (Desbravar, vida inicial de 40% a 100%).
``--calibrar N`` procura o fator de cada Caminho em N passos; no pvpve o que muda e o ajuste em cima
do fator da Arena. Com --equip tipico,epico6 as duas medias pesam igual; --frascos 0,2 faz o
mesmo com
sem frascos e com todos (so no 1x1; o padrao e o que SIM_FRASCOS disser). ``--gravar`` escreve a
coluna do nivel em balance.py.

Uso: python scripts/precisao_pvp.py arena|guilda|pvpve --tamanho 1 --niveis 30,60 --lutas 3300
     [--equip tipico,epico6] [--frascos 0,2] [--semente b] [--calibrar 3 [--gravar]] [--pares]
     [--processos 5]
"""

from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from itertools import combinations
from math import exp, log
from pathlib import Path
from statistics import mean, pvariance
from tempfile import gettempdir
from uuid import NAMESPACE_URL, uuid5

import sim_pvp
import sim_times
from sim_jogador_real import ACTIVE_ART_DEFINITIONS, best_arts, loadout
from sim_pvp import BUILD, duel, set_build, spec, table_row

from asterion.domain import balance
from asterion.domain import combat as engine
from asterion.domain.paths import PATH_CLASS

PATHS = tuple(PATH_CLASS)
GEAR = {"tipico": (None, 0), "epico6": ("Épico", 6), "lendario10": ("Lendário", 10)}
# (modo, tamanho) -> (tabela, niveis). No pvpve, o 4x4 usa a tabela do 3x3.
TABLES = {
    ("arena", 1): ("PVP_PATH_DAMAGE", "PVP_PATH_LEVELS"),
    ("guilda", 1): ("GUILD_DUEL_DAMAGE", "PVP_PATH_LEVELS"),
    ("guilda", 2): ("GUILD_PATH_DAMAGE", "GUILD_PATH_LEVELS"),
    ("guilda", 3): ("GUILD_TRIO_DAMAGE", "GUILD_PATH_LEVELS"),
    ("pvpve", 1): ("PVPVE_DUEL_DAMAGE", "PVPVE_LEVELS"),
    ("pvpve", 2): ("PVPVE_PAIR_DAMAGE", "PVPVE_TEAM_LEVELS"),
    ("pvpve", 3): ("PVPVE_TEAM_DAMAGE", "PVPVE_TEAM_LEVELS"),
}
TRIOS = 4
# Niveis com trios proprios. Os outros usam os dos dois vizinhos: o sorteio de um nivel solto as
# vezes deixa de fora a Arte mais forte e finge um desequilibrio que nao existe.
TRIO_LEVELS = (10, 11, 12, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60)
BUILDS: dict = {}
REAL = (engine.pvp_damage, engine.pvpve_damage)


def pick(key):
    path, level = key
    return key, best_arts(path, level, loadout(path, level), "bom")[:TRIOS]


def trios(known, path: str, level: int):
    near = {max(n for n in TRIO_LEVELS if n <= level), min(n for n in TRIO_LEVELS if n >= level)}
    return sorted({
        tuple(arts) for n in near for arts in known[f"{path}:{n}"]
        if all(ACTIVE_ART_DEFINITIONS[art].min_level <= level for art in arts)
    })


def trio(path: str, level: int):
    """O trio de Artes deste Caminho nesta luta."""
    found = BUILDS[path, level]
    return found[uuid5(NAMESPACE_URL, f"artes:{BUILD['luta']}:{path}").int % len(found)]


def pvp_spec(path: str, level: int, side: str):
    return spec(PATH_CLASS[path], level, side, path, trio(path, level))


def start(builds) -> None:
    BUILDS.update(builds)
    set_build({"style": -1, "sorteios": 24})


def tables(mode: str, size: int, fights: int, seed: str):
    """Mesas equilibradas: no 1x1 todos os pares; em time, os 12 Caminhos em cada rodizio."""
    if size == 1:
        pairs = list(combinations(PATHS, 2))
        rounds = range(max(1, fights // len(pairs)))
        if mode == "pvpve":  # ``duel`` ja troca o lado sozinho; aqui e preciso trocar
            return [((a,), (b,)) if n % 2 else ((b,), (a,)) for n in rounds for a, b in pairs]
        return [((a,), (b,)) for _ in rounds for a, b in pairs]
    dice, found = random.Random(seed), []
    while len(found) < fights:
        deck = dice.sample(PATHS, len(PATHS))
        for at in range(0, len(deck) - 2 * size + 1, 2 * size):
            found.append((tuple(deck[at : at + size]), tuple(deck[at + size : at + 2 * size])))
    return found


ALL_FLASKS = {
    grade: tuple(item.id for item in sim_pvp.CONSUMABLE_CATALOG.values()
                 if item.grade == grade and item.belt_item)
    for grade in range(1, 7)
}
ENV_FLASKS = sim_pvp.FLASKS


def job(args):
    mode, level, gear, left, right, index, seed, factors, flasks = args
    sim_pvp.FLASKS = {None: ENV_FLASKS, "0": {}, "2": ALL_FLASKS}[flasks]
    BUILD["raridade"], BUILD["grau"] = GEAR[gear]
    engine.pvp_damage, engine.pvpve_damage = REAL
    if factors and mode == "pvpve":
        engine.pvpve_damage = lambda path, *_: Decimal(f"{factors[path]:.4f}")
    elif factors:
        engine.pvp_damage = lambda cls, own, lv, **_: Decimal(f"{factors[own]:.4f}")
    if len(left) == 1 and mode != "pvpve":
        points = duel(left[0], right[0], level, index, mode, seed, pvp_spec)[0]
    else:
        BUILD["luta"] = f"{seed}:{level}:{index}"
        builds = {path: trio(path, level) for path in PATHS}
        motor, life = ("arena", 40) if mode == "pvpve" else (mode, 100)
        points = sim_times.fight(left, right, level, builds, motor, life,
                                 f"{seed}:{level}:{index}")[0]
    return left, right, points


def play(pool, mode, size, level, gear, fights, seed, factors=None, flasks=None):
    jobs = [(mode, level, gear, left, right, index, seed, factors, flasks)
            for index, (left, right) in enumerate(tables(mode, size, fights, f"{seed}{level}"))]
    if size == 1:  # ``duel`` troca o lado pela paridade: cada par joga dos dois lados
        pairs = len(PATHS) * (len(PATHS) - 1) // 2
        jobs = [(*item[:5], at // pairs, seed, factors, flasks) if mode != "pvpve" else item
                for at, item in enumerate(jobs)]
    return list(pool.map(job, jobs, chunksize=8))


def rates(rows):
    wins = defaultdict(list)
    for left, right, points in rows:
        for path in left:
            wins[path].append(points)
        for path in right:
            wins[path].append(1 - points)
    return {path: mean(values) for path, values in wins.items()}, len(next(iter(wins.values())))


def report(rows, title: str, pairs: bool) -> None:
    found, count = rates(rows)
    error = 50 / count**0.5
    real = max(0.0, pvariance([100 * v for v in found.values()]) - error**2) ** 0.5
    print(f"{title}: {len(rows)} lutas, {min(found.values()):.0%} a {max(found.values()):.0%}, "
          f"erro {error:.1f}, real {real:.1f} | "
          + " ".join(f"{p[:6]} {100 * found[p]:.0f}" for p in sorted(found, key=found.get)),
          flush=True)
    if pairs:
        score = defaultdict(list)
        for (left,), (right,), points in rows:
            if left < right:
                score[left, right].append(points)
            else:
                score[right, left].append(1 - points)
        high = sorted(((max(mean(v), 1 - mean(v)), a, b, mean(v), len(v))
                       for (a, b), v in score.items()), reverse=True)[:6]
        print("   pares: " + ", ".join(
            f"{a if rate >= 0.5 else b}>{b if rate >= 0.5 else a} {100 * top:.0f}"
            for top, a, b, rate, _ in high) + f" (n={high[0][4]})", flush=True)


def write(name: str, anchors, level: int, factors) -> None:
    """Troca so a coluna de ``level`` na tabela ``name`` de balance.py."""
    path = Path(balance.__file__)
    text = path.read_text(encoding="utf-8")
    scope: dict = {}
    exec(compile(text, str(path), "exec"), {**balance.__dict__}, scope)  # noqa: S102
    table, at = scope[name], anchors.index(level)
    lines = []
    for key, row in table.items():
        row = list(row)
        row[at] = Decimal(f"{factors[key]:.2f}")
        lines.append(table_row(key, row))
    begin = text.index(f"{name}: dict")
    end = text.index("\n}", begin)
    head = text[begin:].split("\n", 1)[0]
    text = text[:begin] + head + "\n" + "\n".join(lines) + text[end:]
    path.write_text(text, encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("modo", choices=("arena", "guilda", "pvpve"))
    parser.add_argument("--tamanho", type=int, default=1, choices=(1, 2, 3, 4))
    parser.add_argument("--niveis", default="30,60")
    parser.add_argument("--lutas", type=int, default=3300)
    parser.add_argument("--equip", default="tipico")
    parser.add_argument("--frascos", default="", help="0 sem, 2 todos; vazio usa SIM_FRASCOS")
    parser.add_argument("--semente", default="a")
    parser.add_argument("--calibrar", type=int, default=0)
    parser.add_argument("--gravar", action="store_true")
    parser.add_argument("--pares", action="store_true")
    parser.add_argument("--processos", type=int, default=5)
    args = parser.parse_args()
    levels, gears = [int(v) for v in args.niveis.split(",")], args.equip.split(",")
    size, mode = args.tamanho, args.modo
    kinds = args.frascos.split(",") if args.frascos else [None]
    cases = [(gear, flasks) for gear in gears for flasks in kinds]
    cache = Path(gettempdir()) / "asterion_trios.json"
    known = json.loads(cache.read_text()) if cache.exists() else {}
    missing = [(p, n) for n in TRIO_LEVELS for p in PATHS if f"{p}:{n}" not in known]
    if missing:
        with ProcessPoolExecutor(args.processos) as pool:
            known |= {f"{p}:{n}": arts for (p, n), arts in pool.map(pick, missing)}
        cache.write_text(json.dumps(known))
    builds = {(p, n): trios(known, p, n) for n in levels for p in PATHS}
    with ProcessPoolExecutor(args.processos, initializer=start, initargs=(builds,)) as pool:
        for level in levels:
            title = f"{mode} {size}x{size} Nv.{level}"
            if not args.calibrar:
                for gear, flasks in cases:
                    rows = play(pool, mode, size, level, gear, args.lutas, args.semente,
                                flasks=flasks)
                    report(rows, f"{title} {gear} frascos={flasks}", args.pares and size == 1)
                continue
            if mode == "pvpve":
                now = {p: float(balance.pvpve_damage(p, level, size)) for p in PATHS}
            else:
                now = {p: float(balance.pvp_damage(None, p, level, guild=mode == "guilda",
                                                   team=size)) for p in PATHS}
            seen = []
            for step in range(args.calibrar):
                found = dict.fromkeys(PATHS, 0.0)
                for gear, flasks in cases:
                    rows = play(pool, mode, size, level, gear, args.lutas,
                                f"cal{args.semente}{step}", now, flasks)
                    for path, rate in rates(rows)[0].items():
                        found[path] += rate / len(cases)
                    report(rows, f"{title} {gear} frascos={flasks} passo {step}", False)
                pull = 0.45 * size / (1 + step / 3)
                now = {p: now[p] * exp((0.5 - found[p]) * pull) for p in PATHS}
                center = exp(mean(log(v) for v in now.values()))
                now = {p: v / center for p, v in now.items()}
                seen.append(now)
            tail = seen[len(seen) // 2:]
            best = {p: exp(mean(log(item[p]) for item in tail)) for p in PATHS}
            print(f"{title} fator: " + " ".join(f"{p}={v:.2f}" for p, v in best.items()),
                  flush=True)
            if args.gravar:
                name, anchors = TABLES[mode, size]
                write(name, getattr(balance, anchors), level, best)


if __name__ == "__main__":
    assert sim_pvp.BUILD is BUILD
    main()
