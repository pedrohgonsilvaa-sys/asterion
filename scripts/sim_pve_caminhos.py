"""PvE de cada Caminho no Desbravar: derrota, turnos, Pocoes e curas. Sem banco, so leitura.

Personagem tipico de ``sim_jogador_real`` nas lutas do Desbravar do seu nivel. "cura" e o HP
recuperado por luta fora das Pocoes (Artes, Talentos, vampirismo), em % do HP Maximo; "inimigo" e
o que o inimigo recuperou, em % do HP dele. Com ``--raca hemario`` entra o vampirismo racial.

Uso: python scripts/sim_pve_caminhos.py LUTAS [--niveis 15,30,60] [--raca velado]
     [--politica normal] [--semente b] [--processos 6]
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from statistics import mean
from uuid import NAMESPACE_URL, uuid5

import sim_desbravar as sd
from sim_desbravar import play, potions_for, region_of, road
from sim_jogador_real import loadout, pick_arts
from sim_variantes import hp_of

from asterion.domain.paths import PATH_CLASS


def fight(path, level, race, policy, tag):
    cls, seed = PATH_CLASS[path], f"{tag}:{path}:{level}"
    equipment = loadout(path, level)
    profiles = region_of(level)
    profile = profiles[int(uuid5(NAMESPACE_URL, seed).int % len(profiles))]
    creature = road.select_creature(seed, level, profile=profile)
    combat = road.create_road_combat(
        uuid5(NAMESPACE_URL, seed), "Sim", cls, race, hp_of(cls, level, equipment, race),
        creature, road.hunt_enemy_level(profile, creature, level, seed=seed),
        road.select_variant(seed, creature, profile=profile), player_level=level,
        equipment_configuration=equipment,
        active_art_ids=pick_arts(path, level, equipment, policy),
        rarity=road.select_rarity(seed),
    )
    used = [0]
    drink = sd.use_heal_consumable

    def counted(state, **extra):
        after = drink(state, **extra)
        used[0] += policy == "normal" and after is not state
        return after

    sd.use_heal_consumable = counted
    try:
        end, actions = play(combat, policy, potions_for(creature.category))
    finally:
        sd.use_heal_consumable = drink
    healed = {"player": 0.0, "enemy": 0.0}
    for event in end.events:
        if event.actor in healed and event.healed and event.action != "consumable:heal":
            healed[event.actor] += float(event.healed)
    share = {key: 100 * healed[key] / float(end.fighters[key].stats.hp) for key in healed}
    left = 100 * float(end.fighters["player"].hp / end.fighters["player"].stats.hp)
    return end.result != "victory", actions, used[0], left, share["player"], share["enemy"]


def job(args):
    path, level, runs, race, policy, tag = args
    return path, level, [fight(path, level, race, policy, f"{tag}{i}") for i in range(runs)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="15,30,60")
    parser.add_argument("--raca", default="velado")
    parser.add_argument("--politica", default="normal", choices=("normal", "bom"))
    parser.add_argument("--semente", default="a")
    parser.add_argument("--processos", type=int, default=6)
    args = parser.parse_args()
    jobs = [
        (path, int(level), args.lutas, args.raca, args.politica, args.semente)
        for level in args.niveis.split(",") for path in PATH_CLASS
    ]
    print(f"{args.politica}, {args.raca}, {args.lutas} lutas por linha: "
          "derrota | turnos | Pocoes | HP no fim | cura | inimigo")
    with ProcessPoolExecutor(args.processos) as pool:
        for path, level, rows in pool.map(job, jobs):
            lost, turns, potions, left, own, foe = (mean(c) for c in zip(*rows, strict=True))
            print(f"Nv.{level} {PATH_CLASS[path]:10}{path:12}{100 * lost:3.0f}% | {turns:4.1f} | "
                  f"{potions:4.2f} | {left:3.0f}% | {own:4.1f}% | {foe:4.1f}%")


if __name__ == "__main__":
    main()
