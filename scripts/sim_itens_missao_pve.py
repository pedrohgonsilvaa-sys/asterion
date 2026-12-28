"""Mede cada item de Missao Principal contra monstros, sozinho. Somente leitura, sem banco.

O mesmo personagem tipico joga as mesmas lutas (mesmo sorteio) com e sem o efeito; so o efeito
muda, os atributos da peca nao. Metade das lutas e do Desbravar e metade contra um Elite (luta
longa). O "ganho" e a margem a mais no fim (HP que sobra menos o HP do inimigo, em pontos de %).

Uso: python scripts/sim_itens_missao_pve.py LUTAS [--niveis 20,35,50] [--politica bom]
     [--so vigia,regente] [--semente b] [--processos 4]
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from statistics import mean, stdev
from uuid import NAMESPACE_URL, uuid5

from sim_caminhos import ELITE
from sim_desbravar import RACE, play, potions_for, road
from sim_jogador_real import loadout, pick_arts, start, stats_of

from asterion.domain import mission_effects as missions
from asterion.domain.paths import PATH_CLASS

EFFECTS = {
    name.lower(): (value,) for name, value in vars(missions).items()
    if name.isupper() and isinstance(value, str) and value.startswith("missao:")
}
EFFECTS["todos"] = tuple(effect for (effect,) in EFFECTS.values())


def with_effects(equipment, effects):
    items = list(equipment.items)
    for index, effect in enumerate(effects):
        items[index] = replace(items[index], mission_effect=effect)
    return replace(equipment, items=tuple(items))


def one(path, level, equipment, arts, policy, seed, elite):
    cls = PATH_CLASS[path]
    if elite:
        combat = road.create_road_combat(
            uuid5(NAMESPACE_URL, seed), "Sim", cls, RACE, stats_of(cls, level, equipment).hp,
            ELITE, level, None, player_level=level, equipment_configuration=equipment,
            active_art_ids=arts,
        )
        potions = 1
    else:
        combat, creature = start(path, level, equipment, arts, seed)
        potions = potions_for(creature.category)
    end, _ = play(combat, policy, potions)
    me, foe = end.fighters["player"], end.fighters["enemy"]
    return float(me.hp / me.stats.hp - foe.hp / foe.stats.hp), end.result == "victory"


def job(args):
    path, level, runs, policy, chosen, tag = args
    base = loadout(path, level)
    arts = pick_arts(path, level, base, policy)
    rows = []
    for index in range(runs):
        seed, elite = f"{tag}:{path}:{level}:{index}", index % 2 == 0
        plain = one(path, level, base, arts, policy, seed, elite)
        for name in chosen:
            other = one(path, level, with_effects(base, EFFECTS[name]), arts, policy, seed, elite)
            rows.append((name, elite, other[0] - plain[0], other[1], plain[1]))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="20,35,50")
    parser.add_argument("--politica", choices=("normal", "bom"), default="bom")
    parser.add_argument("--processos", type=int, default=4)
    parser.add_argument("--so", default="")
    parser.add_argument("--semente", default="missao")
    args = parser.parse_args()
    chosen = [n for n in EFFECTS if not args.so or any(n.startswith(x) for x in args.so.split(","))]
    jobs = [
        (path, int(level), args.lutas, args.politica, chosen, args.semente)
        for level in args.niveis.split(",") for path in PATH_CLASS
    ]
    with ProcessPoolExecutor(args.processos) as pool:
        rows = [row for chunk in pool.map(job, jobs) for row in chunk]
    print(f"politica {args.politica}, niveis {args.niveis}: ganho de margem (erro) | derrotas")
    for name in chosen:
        found = [row for row in rows if row[0] == name]
        cells = []
        for elite in (False, True):
            gain = [100 * row[2] for row in found if row[1] == elite]
            cells.append(f"{'Elite' if elite else 'Desbravar'} {mean(gain):+5.1f} "
                         f"({stdev(gain) / len(gain) ** 0.5:.1f})")
        lost = [100 * (1 - mean(row[at] for row in found)) for at in (4, 3)]
        print(f"  {name:16} n={len(found):4} " + "  ".join(cells)
              + f"  derrota {lost[0]:.0f}% -> {lost[1]:.0f}%")


if __name__ == "__main__":
    main()
