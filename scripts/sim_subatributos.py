"""Subatributos: tetos, valor tipico, maximo possivel e builds extremas. Sem banco, so leitura.

``--modo tetos``: Precisao, Critico, Esquiva e Bloqueio do personagem tipico e do maximo possivel
(secundarias, Aprimoramento, 1 Runa por peca e 2 na arma de duas maos, 1 Encantamento por peca,
classe de armadura e Talentos). ``--modo builds``: o mesmo personagem com todos os espacos livres
num so atributo, contra monstros (Desbravar e Elite) e contra o personagem tipico na Arena.
Todas as builds usam o mesmo nivel, raridade e grau: so muda onde os pontos foram gastos.

Uso: python scripts/sim_subatributos.py LUTAS [--modo builds] [--niveis 30,60] [--semente b]
     [--raridade Epico] [--processos 8]
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from decimal import Decimal
from functools import cache
from statistics import mean
from uuid import NAMESPACE_URL, uuid5

from sim_caminhos import ELITE
from sim_desbravar import RACE, play, potions_for, region_of, road
from sim_jogador_real import loadout, pick_arts, stats_of, talents
from sim_pvp import fight, set_build

from asterion.domain.combat_math import resolve_combat_stats
from asterion.domain.equipment_modifications import (
    ENCHANTMENT_FAMILIES,
    ENCHANTMENT_RARITIES,
    RARITY_MULT,
    RUNE_FAMILIES,
    RUNE_RARITIES,
    SECONDARY_POOLS,
    SECONDARY_SCALE,
    SLOT_WEIGHTS,
    enchantment_potency_for,
    equipment_grade,
    rune_family_attribute,
    rune_potency_for,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot, InstalledComponent
from asterion.domain.growth import growth, point_secondary_scale
from asterion.domain.paths import PATH_CLASS
from asterion.domain.rounding import game_ceil
from asterion.domain.talents import TALENTS_BY_CLASS, talent_points_at_level

D = Decimal
POINTS = ("PER", "CRIT", "Esquiva", "Bloqueio")
FOCUS = ("ATQ", "HP", "DEF", "AGI", *POINTS)
STAT = {"PER": "per", "CRIT": "crit", "Esquiva": "evasion", "Bloqueio": "block"}
# Ordem do que sobra em cada peca quando o atributo escolhido nao cabe nela.
FILL = ("ATQ", "HP", "DEF", "CRIT", "PER", "AGI", "Bloqueio", "Esquiva")


def secondary_value(slot: str, attribute: str, level: int, rarity: str, count: int) -> Decimal:
    """A mesma conta de ``road.materialize_equipment``."""
    budget = D(SLOT_WEIGHTS[slot]) * (RARITY_MULT[rarity] - 1) / max(1, count)
    if attribute not in POINTS:
        return game_ceil(budget * SECONDARY_SCALE[attribute] * growth(level))
    raw = budget * SECONDARY_SCALE[attribute] * point_secondary_scale(level)
    return max(D("0.25"), (raw / D("0.25")).quantize(D(1)) * D("0.25"))


@cache
def component(kind: str, attribute: str, rarity: str, grade: int) -> InstalledComponent:
    if kind == "rune":
        family = next(f for f in RUNE_FAMILIES if rune_family_attribute(f, grade) == attribute)
        names, potency = RUNE_RARITIES, rune_potency_for
    else:
        family = next(f for f, value in ENCHANTMENT_FAMILIES.items() if value == attribute)
        names, potency = ENCHANTMENT_RARITIES, enchantment_potency_for
    name = names[ENCHANTMENT_RARITIES.index(rarity)]
    return InstalledComponent(
        family, attribute, name, grade, potency(family, name, grade), True
    )


COUNT = {"Comum": 0, "Raro": 1, "Épico": 2, "Lendário": 3, "Mítico": 4}


def reshape(item, focus: str, rarity: str, enhancement: int, parts: str | None):
    """A peca com as secundarias, a Runa e o Encantamento no atributo ``focus``."""
    slot = "Principal" if item.item_slot == "2H" else item.item_slot
    pool = SECONDARY_POOLS[slot]
    count = min(COUNT[rarity], len(pool))
    order = [name for name in dict.fromkeys((focus, *FILL)) if name in pool][:count]
    weight = item.item_slot
    secondaries = tuple(
        (name, secondary_value(weight, name, item.item_level, rarity, COUNT[rarity]))
        for name in order
    )
    changes = {"secondaries": secondaries, "rarity": rarity, "enhancement": enhancement}
    if parts:
        grade = equipment_grade(item.item_level)
        rune = component("rune", focus, parts, grade)
        changes["enchantment"] = component("enchantment", focus, parts, grade)
        if item.item_slot == "2H":
            changes["runes"] = (("A", rune), ("B", rune))
        else:
            changes["rune"] = rune
    return replace(item, **changes)


def focus_talents(cls: str, level: int, focus: str):
    """Os Talentos que dao o atributo primeiro; depois a ordem do personagem tipico."""
    key = {"ATQ": "attack_percent", "HP": "hp_percent", "DEF": "defense_percent",
           "AGI": "agility_percent", "PER": "per_points", "CRIT": "crit_points",
           "Esquiva": "evasion_points", "Bloqueio": "block_points"}[focus]
    mine = [t.talent_id for t in TALENTS_BY_CLASS[cls] if t.level <= level and getattr(t, key)]
    rest = [name for _, name in talents(cls, level, 0) if name not in mine]
    others = [t.talent_id for t in TALENTS_BY_CLASS[cls] if t.level <= level]
    names = list(dict.fromkeys((*mine, *rest, *others)))[: talent_points_at_level(level)]
    return tuple(enumerate(names, 1))


@cache
def build(path: str, level: int, focus: str, rarity: str = "Raro", grade: int = 3,
          parts: str | None = "Raro", armor: str | None = None):
    """O personagem tipico com todos os espacos em ``focus``; ``misto`` alterna ATQ, HP e DEF."""
    base = loadout(path, level)
    items = []
    for index, item in enumerate(base.items):
        choice = ("ATQ", "HP", "DEF")[index % 3] if focus == "misto" else focus
        piece = reshape(item, choice, rarity, grade, parts)
        if armor and item.armor_class:
            piece = replace(piece, armor_class=armor)
        items.append(piece)
    cls = PATH_CLASS[path]
    picks = base.talent_choices if focus == "misto" else focus_talents(cls, level, focus)
    return EquipmentConfigurationSnapshot(1, tuple(items), base.selected_path, picks)


ARMOR_FOR = {"Esquiva": "veste", "Bloqueio": "pesada"}


def ceilings(levels) -> None:
    print("Nv. | atributo | tipico (min a max entre Caminhos) | maximo possivel | Caminho")
    for level in levels:
        for name in POINTS:
            usual = [
                getattr(stats_of(PATH_CLASS[p], level, loadout(p, level)), STAT[name])
                for p in PATH_CLASS
            ]
            best = []
            for path, cls in PATH_CLASS.items():
                equipment = build(path, level, name, "Lendário", 10, "Lendário",
                                  ARMOR_FOR.get(name))
                items = [replace(i, item_level=level) for i in equipment.items]
                items = [reshape(i, name, "Lendário", 10, "Lendário") for i in items]
                if not any(i.item_slot in ("2H", "Secundária") for i in items):
                    sample = next(i for i in items if i.item_slot == "Principal")
                    core = (("DEF", D(1)), ("HP", D(1)))
                    extra = replace(sample, slot="Secundária", item_slot="Secundária", core=core,
                                    item_instance_id=f"{sample.item_instance_id}:2")
                    items.append(reshape(extra, name, "Lendário", 10, "Lendário"))
                found = resolve_combat_stats(
                    cls, level, RACE, replace(equipment, items=tuple(items)).contribution(),
                    equipment.selected_path, tuple(t for _, t in equipment.talent_choices),
                )
                best.append((getattr(found, STAT[name]), path))
            top, path = max(best)
            print(f"{level:3} | {name:8} | {mean(map(float, usual)):4.1f} "
                  f"({min(usual):.1f} a {max(usual):.1f}) | {top:.1f} | {path}")


def pve(path, level, equipment, arts, seed, elite):
    cls = PATH_CLASS[path]
    hp = stats_of(cls, level, equipment).hp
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
        uuid5(NAMESPACE_URL, seed), "Sim", cls, RACE, hp, creature, foe_level, variant,
        player_level=level, equipment_configuration=equipment, active_art_ids=arts, rarity=rarity,
    )
    end, actions = play(combat, "bom", potions)
    me, foe = end.fighters["player"], end.fighters["enemy"]
    return float(me.hp / me.stats.hp - foe.hp / foe.stats.hp), end.result == "victory", actions


def pvp(path, level, mine, other, arts, seed, index):
    cls = PATH_CLASS[path]

    def side(name, equipment):
        return road.PlayerCombatantSpec(
            name, f"id-{name}", name, cls, RACE, level, stats_of(cls, level, equipment).hp,
            equipment, arts,
        )

    first, second = (mine, other) if index % 2 == 0 else (other, mine)
    combat = road.create_player_versus_player_combat(
        uuid5(NAMESPACE_URL, f"sub:{seed}"), (side("player", first),), (side("enemy", second),),
        full_hp=True,
    )
    score = fight(combat)[0]
    return score if index % 2 == 0 else 1 - score


def job(args):
    path, level, focus, runs, tag, rarity, grade, parts = args
    set_build({})
    # O Critico tipico conta como 5 pontos fixos; a armadura segue a build de Esquiva ou Bloqueio.
    equipment = build(path, level, focus, rarity, grade, parts, ARMOR_FOR.get(focus))
    usual = build(path, level, "misto", rarity, grade, parts)
    arts = pick_arts(path, level, loadout(path, level), "bom")
    rows = []
    for index in range(runs):
        seed = f"{tag}:{path}:{level}:{index}"
        rows.append((
            pve(path, level, equipment, arts, seed, index % 2 == 0),
            pvp(path, level, equipment, usual, arts, seed, index),
        ))
    return focus, level, rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--modo", choices=("tetos", "builds"), default="builds")
    parser.add_argument("--niveis", default="15,30,45,60")
    parser.add_argument("--raridade", default="Raro")
    parser.add_argument("--grau", type=int, default=3)
    parser.add_argument("--partes", default="Raro", help="raridade das Runas e Encantamentos")
    parser.add_argument("--so", default="")
    parser.add_argument("--semente", default="a")
    parser.add_argument("--processos", type=int, default=8)
    args = parser.parse_args()
    levels = [int(value) for value in args.niveis.split(",")]
    if args.modo == "tetos":
        ceilings(levels)
        return
    chosen = args.so.split(",") if args.so else ("misto", *FOCUS)
    jobs = [
        (path, level, focus, args.lutas, args.semente, args.raridade, args.grau,
         args.partes or None)
        for level in levels for focus in chosen for path in PATH_CLASS
    ]
    table: dict = {}
    with ProcessPoolExecutor(args.processos) as pool:
        for focus, level, rows in pool.map(job, jobs):
            table.setdefault((level, focus), []).extend(rows)
    print(f"{args.raridade} +{args.grau}, partes {args.partes}: build | PvE derrota, folga de HP, "
          "acoes | Arena contra a mista")
    for (level, focus), rows in table.items():
        solo = [row[0] for row in rows]
        print(f"Nv.{level} {focus:8} n={len(rows)} | {100 * mean(not r[1] for r in solo):3.0f}% "
              f"{100 * mean(r[0] for r in solo):+4.0f} {mean(r[2] for r in solo):4.1f} | "
              f"{100 * mean(r[1] for r in rows):3.0f}%", flush=True)


if __name__ == "__main__":
    main()
