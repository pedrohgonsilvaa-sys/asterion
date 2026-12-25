"""Quanto vale cada escolha do personagem, uma de cada vez. Sem banco, so leitura.

O mesmo personagem tipico joga as mesmas lutas (mesmo sorteio) com e sem a escolha. "PvE" e a
folga a mais no fim contra monstros (HP que sobra menos o do inimigo, em pontos de %; metade
Desbravar, metade um Elite). "Arena" e o que muda na % de vitoria e na folga de HP contra
adversarios tipicos dos outros Caminhos; contra o proprio espelho, 1 ponto de Agilidade a mais
decidia a luta.

Modos:
- racas: as cinco Racas contra a Velada (a Raca das outras simulacoes);
- espaco: uma Runa e um Encantamento Raros em todas as pecas, por atributo, contra nenhum;
- evolucao: grau +0 a +10 e Comum a Mitico, contra Raro +3;
- talentos: cada Talento sozinho contra nenhum Talento;
- artes: 48 trios sorteados por Caminho; mostra quanto a luta melhora quando a Arte esta no trio;
- arte: cada Arte conhecida na terceira vaga do trio usual (use SIM_JOGADOR=plano);
- lendarios: cada efeito Lendario na arma, contra nenhum.

Uso: python scripts/sim_variantes.py MODO LUTAS [--niveis 30,60] [--semente b] [--processos 8]
"""

from __future__ import annotations

import argparse
import os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import cache
from itertools import combinations
from random import Random
from statistics import mean, stdev
from uuid import NAMESPACE_URL, uuid5

import sim_pvp
from sim_caminhos import ELITE
from sim_desbravar import damage_arts, known_arts, play, potions_for, region_of, road
from sim_jogador_real import loadout, pick_arts
from sim_lendarios import EFFECTS, with_effect
from sim_pvp import fight, set_build
from sim_subatributos import FOCUS, build, component, reshape

from asterion.domain.arts import ACTIVE_ART_DEFINITIONS
from asterion.domain.combat_math import resolve_combat_stats
from asterion.domain.equipment_modifications import equipment_grade
from asterion.domain.paths import PATH_CLASS
from asterion.domain.talents import TALENTS_BY_CLASS

BASE_RACE = "velado"
RACES = ("remanescente", "velado", "cinereo", "hemario", "alvorano")
RARITIES = ("Comum", "Raro", "Épico", "Lendário", "Mítico")
LAST: dict = {}
# "bom" escolhe a melhor ação do turno; "plano" olha 3 ações à frente (Artes de preparação).
PLAYER = os.environ.get("SIM_JOGADOR", "bom")
ARENA = os.environ.get("SIM_ARENA", "1") == "1"


def hp_of(cls, level, equipment, race):
    return resolve_combat_stats(
        cls, level, race, equipment.contribution(), equipment.selected_path,
        tuple(name for _, name in equipment.talent_choices),
    ).hp


def pve(path, level, equipment, arts, race, seed, elite):
    cls = PATH_CLASS[path]
    if elite:
        creature, foe_level, variant, rarity, potions = ELITE, level, None, None, 1
    else:
        profiles = region_of(level)
        profile = profiles[int(uuid5(NAMESPACE_URL, seed).int % len(profiles))]
        creature = road.select_creature(seed, level, profile=profile)
        foe_level = road.hunt_enemy_level(profile, creature, level, seed=seed)
        variant = road.select_variant(seed, creature, profile=profile)
        rarity, potions = road.select_rarity(seed), potions_for(creature.category)
    combat = road.create_road_combat(
        uuid5(NAMESPACE_URL, seed), "Sim", cls, race, hp_of(cls, level, equipment, race),
        creature, foe_level, variant, player_level=level, equipment_configuration=equipment,
        active_art_ids=arts, rarity=rarity,
    )
    end, _ = play(combat, PLAYER, potions)
    me, foe = end.fighters["player"], end.fighters["enemy"]
    return float(me.hp / me.stats.hp - foe.hp / foe.stats.hp), end.result != "victory"


def watch() -> None:
    resolve = sim_pvp.resolve
    if getattr(resolve, "watching", False):
        return

    def spy(combat, choices, engine):
        after = resolve(combat, choices, engine)
        if after.rng_cursor < sim_pvp.POLICY_RNG_OFFSET:
            LAST["combat"] = after
        return after

    spy.watching = True
    sim_pvp.resolve = spy


@cache
def rival(path, level):
    equipment = loadout(path, level)
    return path, equipment, pick_arts(path, level, equipment, "bom"), BASE_RACE


def pvp(path, level, mine, seed, index):
    """``mine`` e (equipamento, Artes, Raca); o adversario muda a cada luta."""
    if not ARENA:
        return 0.0, 0.0
    others = [name for name in PATH_CLASS if name != path]
    foe = rival(others[index % len(others)], level)
    mine = (path, *mine)

    def side(name, who):
        path, equipment, arts, race = who
        cls = PATH_CLASS[path]
        return road.PlayerCombatantSpec(
            name, f"id-{name}", name, cls, race, level, hp_of(cls, level, equipment, race),
            equipment, arts,
        )

    first, second = (mine, foe) if index % 2 == 0 else (foe, mine)
    combat = road.create_player_versus_player_combat(
        uuid5(NAMESPACE_URL, f"variante:{seed}"), (side("player", first),),
        (side("enemy", second),), full_hp=True,
    )
    score = fight(combat)[0]
    left, right = (LAST["combat"].fighters[key] for key in ("player", "enemy"))
    gap = float(left.hp / left.stats.hp - right.hp / right.stats.hp)
    return (score, gap) if index % 2 == 0 else (1 - score, -gap)


def variants(mode, path, level):
    """(base, {nome: variante}); cada um e (equipamento, Artes, Raca)."""
    cls, usual = PATH_CLASS[path], loadout(path, level)
    arts = pick_arts(path, level, usual, "bom")
    base = (usual, arts, BASE_RACE)
    if mode == "racas":
        return base, {race: (usual, arts, race) for race in RACES}
    if mode == "lendarios":
        return base, {name: (with_effect(usual, value), arts, BASE_RACE)
                      for name, value in EFFECTS.items()}
    if mode == "espaco":
        found = {}
        for name in FOCUS:
            items = []
            for item in usual.items:
                grade = equipment_grade(item.item_level)
                rune = component("rune", name, "Raro", grade)
                extra = {"enchantment": component("enchantment", name, "Raro", grade)}
                extra |= (
                    {"runes": (("A", rune), ("B", rune))} if item.item_slot == "2H"
                    else {"rune": rune}
                )
                items.append(replace(item, **extra))
            found[name] = (replace(usual, items=tuple(items)), arts, BASE_RACE)
        return base, found
    if mode == "evolucao":
        base = (build(path, level, "misto", "Raro", 3, None), arts, BASE_RACE)
        found = {f"Raro +{grade}": (build(path, level, "misto", "Raro", grade, None), arts,
                                   BASE_RACE) for grade in (0, 1, 3, 5, 7, 10)}
        for rarity in RARITIES:
            items = tuple(
                # O jogo aceita uma so peca Mitica: as outras ficam Lendarias.
                reshape(item, ("ATQ", "HP", "DEF")[at % 3],
                        "Lendário" if rarity == "Mítico" and at else rarity, 3, None)
                for at, item in enumerate(usual.items)
            )
            found[f"{rarity} +3"] = (replace(usual, items=items), arts, BASE_RACE)
        return base, found
    if mode == "talentos":
        bare = replace(usual, talent_choices=())
        return (bare, arts, BASE_RACE), {
            item.name: (replace(usual, talent_choices=((1, item.talent_id),)), arts, BASE_RACE)
            for item in TALENTS_BY_CLASS[cls] if item.level <= level
        }
    prefix = f"path_art.{cls}.{path}."
    own = [art for art, item in ACTIVE_ART_DEFINITIONS.items()
           if art.startswith(prefix) and item.min_level <= level]
    known = tuple(dict.fromkeys((*own, *damage_arts(cls, level), *known_arts(cls, level))))
    if mode == "arte":
        found = {}
        for art in known:
            pair = [item for item in arts if item != art][:2]
            found[art.rsplit(".", 1)[-1]] = (usual, (*pair, art), BASE_RACE)
        return (usual, arts[:2], BASE_RACE), found
    trios = list(combinations(known, 3))
    trios = Random(f"{path}:{level}").sample(trios, min(48, len(trios)))
    return base, {
        " ".join(art.rsplit(".", 1)[-1] for art in trio): (usual, trio, BASE_RACE)
        for trio in trios
    }


def job(args):
    mode, path, level, runs, tag, start, step, only = args
    set_build({})
    watch()
    base, found = variants(mode, path, level)
    if only:
        found = {name: value for name, value in found.items()
                 if any(text in name for text in only.split(","))}
    if not found:
        return []
    rows, before = [], {}
    for index in range(runs):
        seed = f"{tag}:{path}:{level}:{index}"
        before[index] = (pve(path, level, *base, seed, index % 2 == 0),
                         pvp(path, level, base, seed, index))
    for name in list(found)[start::step]:
        for index in range(runs):
            seed = f"{tag}:{path}:{level}:{index}"
            plain, usual = before[index]
            other = pve(path, level, *found[name], seed, index % 2 == 0)
            score, gap = pvp(path, level, found[name], seed, index)
            rows.append((name, path, level, other[0] - plain[0], other[1], plain[1],
                         score - usual[0], gap - usual[1]))
    return rows


def line(rows) -> str:
    gain = [100 * row[3] for row in rows]
    error = stdev(gain) / len(gain) ** 0.5 if len(gain) > 1 else 0
    before, after, won, gap = (100 * mean(row[at] for row in rows) for at in (5, 4, 6, 7))
    return (f"PvE {mean(gain):+5.1f} ({error:.1f}) derrota {before:2.0f} -> {after:2.0f}% | "
            f"Arena {won:+4.0f} folga {gap:+5.1f}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("modo", choices=("racas", "espaco", "evolucao", "talentos", "artes", "arte",
                                         "lendarios"))
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="30,60")
    parser.add_argument("--caminhos", default="")
    parser.add_argument("--semente", default="a")
    parser.add_argument("--so", default="", help="so as variantes com estes textos, por virgula")
    parser.add_argument("--processos", type=int, default=8)
    args = parser.parse_args()
    paths = args.caminhos.split(",") if args.caminhos else tuple(PATH_CLASS)
    levels = [int(value) for value in args.niveis.split(",")]
    parts = 8 if args.modo == "artes" else 2
    jobs = [(args.modo, p, n, args.lutas, args.semente, at, parts, args.so)
            for n in levels for p in paths for at in range(parts)]
    with ProcessPoolExecutor(args.processos) as pool:
        rows = [row for chunk in pool.map(job, jobs) for row in chunk]
    if args.modo == "artes":
        for path in paths:
            for level in levels:
                found = [row for row in rows if row[1:3] == (path, level)]
                names = dict.fromkeys(art for row in found for art in row[0].split())
                worth = []
                for art in names:
                    inside = [row for row in found if art in row[0].split()]
                    outside = [row for row in found if art not in row[0].split()]
                    if not outside:
                        continue
                    pve_gain, pvp_gain = (
                        100 * (mean(r[at] for r in inside) - mean(r[at] for r in outside))
                        for at in (3, 7)
                    )
                    worth.append((pve_gain + pvp_gain, art, pve_gain, pvp_gain))
                shown = " | ".join(
                    f"{art} {a:+.0f}/{b:+.0f}" for _, art, a, b in sorted(worth, reverse=True)
                )
                print(f"{path} Nv.{level} n={len(found)} (PvE/Arena): {shown}")
        return
    groups = defaultdict(list)
    for row in rows:
        key = (PATH_CLASS[row[1]], row[0]) if args.modo == "talentos" else (row[0],)
        if args.modo == "arte":
            key = (row[1], row[0])
        groups[(*key, row[2]) if len(levels) > 1 else key].append(row)
    for key, found in groups.items():
        print(f"{' '.join(map(str, key)):40} n={len(found):4} {line(found)}")


if __name__ == "__main__":
    main()
