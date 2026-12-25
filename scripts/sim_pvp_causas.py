"""Por que um confronto de PvP e desigual? Desliga uma mecanica por vez. Sem banco.

Para cada par pedido, repete as mesmas lutas com uma mecanica desligada para os dois lados e
mostra quanto o resultado muda, mais o que cada lado fez por rodada (em % do proprio HP).

Uso: python scripts/sim_pvp_causas.py LUTAS PAR[,PAR...] [--semente b] [--motor guilda]
PAR = esquerda:direita:nivel, com Classes (sem Caminho) ou Caminhos.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from decimal import Decimal

import sim_pvp
from sim_caminhos import BUILDS, pick, pvp_spec
from sim_pvp import ARTS, duel, pick_arts, set_build, spec

from asterion.domain import combat as engine
from asterion.domain import road
from asterion.domain.paths import PATH_CLASS

D = Decimal
ORIGINAL = {
    name: getattr(engine, name)
    for name in ("_pvp_adjusted_healing", "_apply_barrier", "apply_dot_stacks", "apply_effect",
                 "apply_effect_batch", "pvp_damage")
}
CREATE = road.create_player_versus_player_combat
LOG: list = []


def equal_stat(name: str):
    """Os dois lados ficam com a media do atributo."""

    def create(*args, **extra):
        combat = CREATE(*args, **extra)
        a, b = combat.fighters["player"], combat.fighters["enemy"]
        mean = (getattr(a.stats, name) + getattr(b.stats, name)) / 2
        for fighter in (a, b):
            fighter.stats = replace(fighter.stats, **{name: mean})
            if name == "hp":
                fighter.hp = mean
        return combat

    return create


def without_debuffs(state, target, effect, **extra):
    return False if effect.kind == "debuff" else ORIGINAL["apply_effect"](
        state, target, effect, **extra)


def without_debuff_batch(state, target, effects, **extra):
    kept = tuple(effect for effect in effects if effect.kind != "debuff")
    return bool(kept) and ORIGINAL["apply_effect_batch"](state, target, kept, **extra)


SWITCHES = {
    "tudo ligado": {},
    "sem Cura": {"_pvp_adjusted_healing": lambda state, amount: D(0)},
    "sem Barreira": {"_apply_barrier": lambda *a, **k: D(0)},
    "sem DoT": {"apply_dot_stacks": lambda *a, **k: False},
    "sem debuff": {
        "apply_effect": without_debuffs, "apply_effect_batch": without_debuff_batch,
    },
    "sem fator PvP": {"pvp_damage": lambda *a, **k: D(1)},
    "DEF igual": {"create": equal_stat("defense")},
    "HP igual": {"create": equal_stat("hp")},
    "AGI igual": {"create": equal_stat("agility")},
    "sem Esquiva": {"create": equal_stat("evasion"), "evasion": True},
    "Critico igual": {"create": equal_stat("crit")},
}


def switch(name: str) -> None:
    for key, original in ORIGINAL.items():
        setattr(engine, key, SWITCHES[name].get(key, original))
    road.create_player_versus_player_combat = SWITCHES[name].get("create", CREATE)


def share(arts, builds) -> None:
    ARTS.update(arts)
    BUILDS.update(builds)
    set_build({})
    original = sim_pvp.fight

    def fight(combat, motor="arena"):
        before = {key: item.stats.hp for key, item in combat.fighters.items()}
        final = {}
        resolve = sim_pvp.resolve

        def spy(state, choices, name):
            after = resolve(state, choices, name)
            if state.rng_cursor < sim_pvp.POLICY_RNG_OFFSET:
                final["combat"] = after
            return after

        sim_pvp.resolve = spy
        try:
            out = original(combat, motor)
        finally:
            sim_pvp.resolve = resolve
        end = final["combat"]
        LOG.append((end, before, out))
        return out

    sim_pvp.fight = fight


def numbers(end, before, rounds: int, key: str):
    """% do HP do alvo (ou proprio) por rodada: dano direto, HP perdido, cura, barreira."""
    foe = "enemy" if key == "player" else "player"
    got = defaultdict(float)
    for event in (*end.events, *end.mechanic_events):
        if event.actor != key:
            continue
        if event.target in (foe, end.fighters[foe].id):
            got["dano"] += float(event.damage or 0) / float(before[foe])
            got["esquivado"] += bool(event.dodged)
        got["cura"] += float(event.healed or 0) / float(before[key])
    got["golpes"] = sum(e.actor == key and bool(e.damage) for e in end.events)
    return {name: 100 * value / rounds if name in ("dano", "cura") else value / rounds
            for name, value in got.items()}


def job(args):
    left, right, level, name, runs, motor, seed = args
    switch(name)
    make = pvp_spec if left in PATH_CLASS else spec
    points, rounds, detail = [], [], defaultdict(list)
    for index in range(runs):
        LOG.clear()
        score, length, _, used = duel(left, right, level, index, motor, seed, make)
        points.append(score)
        rounds.append(length)
        end, before, _ = LOG[-1]
        sides = ("player", "enemy") if index % 2 == 0 else ("enemy", "player")
        for who, key in zip((left, right), sides, strict=True):
            for item, value in numbers(end, before, length, key).items():
                detail[who, item].append(value)
            for actor, action in used:
                if actor == key:
                    detail[who, "ação " + action.rsplit(".", 1)[-1]].append(1)
    return args, sum(points) / runs, sum(rounds) / runs, {
        key: sum(values) / runs for key, values in detail.items()
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("pares")
    parser.add_argument("--semente", default="a")
    parser.add_argument("--motor", choices=("arena", "guilda"), default="arena")
    parser.add_argument("--processos", type=int, default=5)
    args = parser.parse_args()
    pairs = [(a, b, int(n)) for a, b, n in (item.split(":") for item in args.pares.split(","))]
    sides = {(name, n) for a, b, n in pairs for name in (a, b)}
    with ProcessPoolExecutor(args.processos) as pool:
        arts = dict(pool.map(pick_arts, [item for item in sides if item[0] not in PATH_CLASS]))
        builds = dict(pool.map(pick, [item for item in sides if item[0] in PATH_CLASS]))
    with ProcessPoolExecutor(args.processos, initializer=share, initargs=(arts, builds)) as pool:
        jobs = [(*pair, name, args.lutas, args.motor, args.semente)
                for pair in pairs for name in SWITCHES]
        for (left, right, level, name, *_), score, rounds, detail in pool.map(job, jobs):
            if name == "tudo ligado":
                print(f"\n{left} x {right} Nv.{level}", flush=True)
                for who in (left, right):
                    print(f"  {who}: " + ", ".join(
                        f"{key[1]} {value:.1f}" for key, value in detail.items()
                        if key[0] == who))
            print(f"    {name:14} {left} {100 * score:3.0f}%  ({rounds:.0f} rodadas)", flush=True)


if __name__ == "__main__":
    main()
