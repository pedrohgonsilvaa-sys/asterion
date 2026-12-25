"""Mede Juramento, Expedição, covil da história e Desbravar em grupo no motor real. Sem banco.

Juramento e Expedição usam a rodada simultânea do jogo (``oath_rounds``); covil e Desbravar em
grupo usam turnos um a um. O Juramento é medido inteiro (3 etapas, vida e Poções seguem).
Personagem de ``sim_jogador_real`` (``--equip`` troca por fraco ou forte), 12 Caminhos em rodízio,
até 3 Poções por personagem (limite do jogo).

Jogadores simulados:
- normal: Poção com HP <= 45%, Arte de dano quando pronta, senão Atacar. Ignora o golpe avisado.
- bom: Defende golpe avisado, bebe Poção com HP <= 50% e escolhe a ação (e o alvo) que mais vale.

Uso: python scripts/sim_chefes.py LUTAS --modo juramento,expedicao,covil,grupo
         [--niveis 10,30,60] [--tamanhos 1,3,4] [--equip fraco] [--processos 5]
     Em --modo masmorra, --niveis e o numero da Masmorra (1 a 12).
"""

from __future__ import annotations

import argparse
import inspect
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from functools import cache
from uuid import NAMESPACE_URL, uuid5

from sim_desbravar import RACE, region_of, road, value
from sim_jogador_real import loadout, pick_arts, stats_of

from asterion.application.group_hunts import group_hunt_scaling
from asterion.domain import (
    altos_bastilha_dungeon,
    altos_pedreira_dungeon,
    confins_arquivo_dungeon,
    confins_contradictions_dungeon,
    expeditions,
    nareth_dungeons,
    oaths,
    story_lair,
    tdo_crypt,
    tdo_galleries,
    varzeas_dungeons,
    vde_fosso,
    vde_santuario,
)
from asterion.domain.combat import (
    act,
    active_player_key,
    allowed_actions,
    consumable_available,
    pass_turn,
    use_heal_consumable,
)
from asterion.domain.oath_rounds import resolve_round, viewer_combat
from asterion.domain.paths import PATH_CLASS

D = Decimal
POTIONS = 3
MODES = ("juramento", "expedicao", "covil", "grupo", "masmorra")
ENEMY = "enemy"


# Equipamento do grupo: "tipico" é a referência das metas (sim_jogador_real).
GEAR = {"tipico": (), "fraco": ("Comum", 0), "forte": ("Épico", 6)}
PATHS = tuple(PATH_CLASS)


@cache
def build_of(path: str, level: int, gear: str, policy: str):
    equipment = loadout(path, level, *GEAR[gear])
    return equipment, pick_arts(path, level, equipment, policy)


MIXED = {"on": False}
# Diferenca de nivel de cada jogador para o do meio, com --mistura.
SPREAD = (0, 12, -9, 5, -5, 16, -3)


def set_mixed(on: bool) -> None:
    MIXED["on"] = on


def party_levels(size: int, level: int) -> tuple[int, ...]:
    if not MIXED["on"]:
        return (level,) * size
    return tuple(min(60, max(10, level + SPREAD[seat % len(SPREAD)])) for seat in range(size))


def party_specs(size: int, level: int, policy: str, index: int, hp=None, gear="tipico"):
    specs = []
    for seat, own_level in enumerate(party_levels(size, level)):
        # Passo 5 nos 12 Caminhos: os grupos vizinhos misturam as Classes.
        path = PATHS[(index * 5 + seat * 3 + index // 12) % len(PATHS)]
        cls = PATH_CLASS[path]
        equipment, arts = build_of(path, own_level, gear, policy)
        full = stats_of(cls, own_level, equipment).hp
        key = "player" if size == 1 else f"p{seat + 1}"
        current = full if hp is None else min(hp[seat], full)
        specs.append(
            road.PlayerCombatantSpec(
                key, f"id-{seat}", key, cls, RACE, own_level, current if current > 0 else full,
                equipment, arts, active=current > 0,
            )
        )
    return tuple(specs)


def build(tag: str, specs, enemies, level: int, **extra):
    lead = specs[0]
    return road.create_creature_party_combat(
        uuid5(NAMESPACE_URL, tag), lead.name, lead.character_class, RACE, lead.hp, enemies,
        player_level=level, equipment_configuration=lead.equipment_configuration,
        active_art_ids=lead.active_art_ids if len(specs) == 1 else None,
        party=specs if len(specs) > 1 else None, **extra,
    )


def allies(combat, keys):
    return [k for k in keys if combat.fighters[k].hp > 0]


def team_value(before, after, key, keys, foe) -> float:
    total = value(before, after, key, foe)
    if after.result:
        return total
    for other in keys:
        if other != key:
            old, new = before.fighters[other], after.fighters[other]
            shield = sum(float(x.value) for x in new.barrier_layers) - sum(
                float(x.value) for x in old.barrier_layers
            )
            total += (float(new.hp - old.hp) + 0.8 * shield) / float(new.stats.hp)
    return total


def choose(combat, key, keys, policy: str, potions: int):
    """Devolve (intenção, combate resultante) para o personagem da vez."""
    me = combat.fighters[key]
    foes = [
        k for k, f in combat.fighters.items() if k not in keys and f.hp > 0
    ]
    foe = min(foes, key=lambda k: combat.fighters[k].hp) if foes else ENEMY
    allowed = allowed_actions(combat, key)
    low = D("0.50") if policy == "bom" else D("0.45")
    if policy == "bom" and combat.prepared_action and "defend" in allowed:
        after = act(combat, "defend", target_id=key, actor_key=key)
        if after is combat:
            after = act(combat, "defend", target_id=foe, actor_key=key)
            return {"action": "defend", "target": foe}, after
        return {"action": "defend", "target": key}, after
    if potions and me.hp / me.stats.hp <= low and consumable_available(combat, key):
        healed = use_heal_consumable(combat, actor_key=key)
        if healed is not combat:
            return {"item": "consumable.heal", "target": key}, healed
    if policy == "normal":
        arts = [a for a in allowed if a not in ("attack", "defend")]
        arts = [a for a in arts if combat.player_actions[a].coefficient >= 1] if arts else []
        arts.sort(key=lambda a: -combat.player_actions[a].coefficient)
        for action in (*arts, "attack"):
            after = act(combat, action, target_id=foe, actor_key=key)
            if after is not combat:
                return {"action": action, "target": foe}, after
    best = None
    hurt = [k for k in allies(combat, keys) if k != key]
    hurt.sort(key=lambda k: combat.fighters[k].hp / combat.fighters[k].stats.hp)
    for action in allowed:
        for target in (foe, key, *hurt[:1]):
            after = act(combat, action, target_id=target, actor_key=key)
            if after is combat:
                continue
            score = team_value(combat, after, key, keys, foe)
            if best is None or score > best[0]:
                best = score, {"action": action, "target": target}, after
    if best is None:
        return None, combat
    return best[1], best[2]


def fight_rounds(combat, keys, policy, potions):
    """Rodada simultânea do Juramento e da Expedição."""
    rounds = 0
    while not combat.result and rounds < 80:
        rounds += 1
        intents = {}
        for key in allies(combat, keys):
            seen = viewer_combat(combat, key, can_act=True)
            intent, _ = choose(seen, key, keys, policy, potions[key])
            if intent:
                intents[key] = intent
        outcome = resolve_round(combat, intents, potions)
        for key in outcome.consumed:
            potions[key] -= 1
        if outcome.combat.version == combat.version:
            break
        combat = outcome.combat
    return combat, rounds


def fight_turns(combat, keys, policy, potions):
    """Turnos um a um (covil e Desbravar)."""
    turns = 0
    while not combat.result and turns < 500:
        key = active_player_key(combat)
        if key is None:
            break
        turns += 1
        _, after = choose(combat, key, keys, policy, potions[key])
        if after.consumable_uses > combat.consumable_uses:
            potions[key] -= 1
        if after is combat:
            after = pass_turn(combat, key)
        if after is combat:
            break
        combat = after
    return combat, round(turns / len(keys))


def summary(combat, keys, won: bool, rounds: int):
    dead = sum(combat.fighters[k].hp <= 0 for k in keys) / len(keys)
    return won, dead, rounds


def oath(size, level, policy, index, gear):
    trial = oaths.OATH_TRIAL_CATALOG[index % len(oaths.OATH_TRIAL_CATALOG)]
    hp = None
    potions, total, middle = {}, 0, level
    for stage in (1, 2, 3):
        creature = trial.encounter(stage).creature
        specs = party_specs(size, middle, policy, index, hp, gear)
        level = oaths.enemy_level(tuple(spec.level for spec in specs))
        keys = [s.fighter_key for s in specs]
        potions = potions or dict.fromkeys(keys, POTIONS)
        enemy = road.CreatureCombatantSpec(
            creature, level, ENEMY, stat_multipliers=oaths.engine_multipliers(creature, size)
        )
        combat = build(f"jur:{size}:{level}:{index}:{stage}", specs, (enemy,), level)
        boss = combat.fighters[ENEMY]
        boss.stats = oaths.encounter_stats(creature, level, size)
        boss.hp = boss.stats.hp
        for spec in specs:
            fighter = combat.fighters[spec.fighter_key]
            fighter.hp = min(spec.hp, fighter.stats.hp) if spec.active else D(0)
        combat, rounds = fight_rounds(combat, keys, policy, potions)
        total += rounds
        if combat.result != "victory":
            return summary(combat, keys, False, round(total / stage))
        hp = [combat.fighters[k].hp for k in keys]
    return summary(combat, keys, True, round(total / 3))


def expedition(size, level, policy, index, gear):
    creature = oaths.OATH_TRIAL_CATALOG[index % len(oaths.OATH_TRIAL_CATALOG)].encounter(3).creature
    specs = party_specs(size, level, policy, index, gear=gear)
    level = expeditions.boss_level(tuple(spec.level for spec in specs))
    keys = [s.fighter_key for s in specs]
    enemy = road.CreatureCombatantSpec(
        creature, level, ENEMY, stat_multipliers=expeditions.boss_engine_multipliers(size)
    )
    combat = build(
        f"exp:{size}:{level}:{index}", specs, (enemy,), level, max_party=expeditions.ROSTER_MAX
    )
    combat.fighters[ENEMY].stats = expeditions.boss_stats(creature, level, size)
    for fighter in combat.fighters.values():
        fighter.hp = fighter.stats.hp
    combat, rounds = fight_rounds(combat, keys, policy, dict.fromkeys(keys, POTIONS))
    return summary(combat, keys, combat.result == "victory", rounds)


def lair(size, level, policy, index, gear):
    specs = party_specs(size, level, policy, index, gear=gear)
    keys = [s.fighter_key for s in specs]
    enemies = story_lair.lair_encounter_specs(story_lair.CAMARA_LAIR_ID, size)
    combat = build(f"covil:{size}:{level}:{index}", specs, enemies, level, player_first=True)
    combat, rounds = fight_turns(combat, keys, policy, dict.fromkeys(keys, POTIONS))
    return summary(combat, keys, combat.result == "victory", rounds)


def group(size, level, policy, index, gear):
    """Desbravar em grupo (``application/group_hunts``); com 1 jogador é o solo, para comparar."""
    seed = f"grupo:{level}:{index}"
    profiles = region_of(level)
    profile = profiles[index % len(profiles)]
    creature = road.select_creature(seed, level, profile=profile, group_levels=[level] * size)
    enemy_level = road.hunt_enemy_level(profile, creature, level, seed=seed)
    specs = party_specs(size, level, policy, index, gear=gear)
    keys = [s.fighter_key for s in specs]
    enemy = road.CreatureCombatantSpec(
        creature, enemy_level, ENEMY, road.select_variant(seed, creature, profile=profile),
        stat_multipliers=group_hunt_scaling(size) if size > 1 else None,
    )
    combat = build(f"{seed}:{size}", specs, (enemy,), level, field=True)
    combat, rounds = fight_turns(combat, keys, policy, dict.fromkeys(keys, POTIONS))
    return summary(combat, keys, combat.result == "victory", rounds)


REFERENCE_LEVEL = {
    varzeas_dungeons.VARZEAS_INFIRMARY_FAMILY_ID: 37,
    varzeas_dungeons.VARZEAS_CISTERN_FAMILY_ID: 40,
}
DUNGEONS = (
    (tdo_crypt, "encounter_specs", None),
    (tdo_galleries, "gallery_encounter_specs", None),
    (vde_fosso, "fosso_encounter_specs", None),
    (vde_santuario, "sanctuary_encounter_specs", None),
    (nareth_dungeons, "nareth_dungeon_encounter_specs",
     nareth_dungeons.NARETH_GALLERIES_FAMILY_ID),
    (nareth_dungeons, "nareth_dungeon_encounter_specs",
     nareth_dungeons.NARETH_OBSERVATORY_FAMILY_ID),
    (varzeas_dungeons, "varzeas_dungeon_encounter_specs",
     varzeas_dungeons.VARZEAS_INFIRMARY_FAMILY_ID),
    (varzeas_dungeons, "varzeas_dungeon_encounter_specs",
     varzeas_dungeons.VARZEAS_CISTERN_FAMILY_ID),
    (altos_pedreira_dungeon, "altos_pedreira_encounter_specs", None),
    (altos_bastilha_dungeon, "altos_bastilha_encounter_specs", None),
    (confins_arquivo_dungeon, "confins_arquivo_encounter_specs", None),
    (confins_contradictions_dungeon, "confins_contradicoes_encounter_specs", None),
)


DIFFICULTY = {"now": "stable"}


def set_options(name: str, mixed: bool) -> None:
    DIFFICULTY["now"] = name
    set_mixed(mixed)


def dungeon_specs(module, function, family, ordinal, size):
    build_specs = getattr(module, function)
    values = {
        "ordinal": ordinal, "difficulty": DIFFICULTY["now"], "initial_group_size": size,
        "group_size": size, "reference_level": REFERENCE_LEVEL.get(family, 1),
        "run_seed": "sim", "level": 1,
        "family_id": family,
    }
    wanted = inspect.signature(build_specs).parameters
    return build_specs(**{key: values[key] for key in wanted if key in values})


def dungeon(size, level, policy, index, gear):
    """Masmorra inteira: vida e 3 Poções seguem de sala em sala; o Braseiro cura depois da
    3ª sala. ``level`` é o número da Masmorra, de 1 a 12, na ordem de ``DUNGEONS``."""
    choice = DUNGEONS[level - 1]
    rooms = [dungeon_specs(*choice, n, size) for n in range(1, 6)]
    level = max(spec.level for spec in rooms[-1])
    hp, potions, total, combat, keys = None, {}, 0, None, []
    for number, enemies in enumerate(rooms):
        specs = party_specs(size, level, policy, index, None if number == 3 else hp, gear)
        keys = [s.fighter_key for s in specs]
        potions = potions or dict.fromkeys(keys, POTIONS)
        tag = f"mas:{choice[0].__name__}:{choice[2]}:{size}:{index}:{number}"
        combat = build(tag, specs, enemies, level, player_first=True, dungeon_size=size)
        for spec in specs:
            fighter = combat.fighters[spec.fighter_key]
            fighter.hp = min(spec.hp, fighter.stats.hp) if spec.active else D(0)
        combat, rounds = fight_turns(combat, keys, policy, potions)
        total += rounds
        if combat.result != "victory":
            return summary(combat, keys, False, round(total / (number + 1)))
        hp = [combat.fighters[k].hp for k in keys]
    return summary(combat, keys, True, round(total / len(rooms)))


FIGHTS = {
    "juramento": oath, "expedicao": expedition, "covil": lair, "grupo": group, "masmorra": dungeon,
}
SIZES = {
    "juramento": (1, 2, 3, 4), "expedicao": (1, 3, 4, 5, 6),
    "covil": (1, 2, 3, 4), "grupo": (1, 2, 3, 4), "masmorra": (1, 2, 3, 4),
}
LEVELS = {
    "juramento": (10, 30, 60), "expedicao": (10, 30, 60),
    "covil": (7, 8, 10), "grupo": (3, 13, 33, 53), "masmorra": tuple(range(1, 13)),
}


def job(args):
    mode, size, level, policy, runs, gear = args
    rows = [FIGHTS[mode](size, level, policy, i, gear) for i in range(runs[0], runs[1])]
    return (mode, size, level, policy), rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--modo", default=",".join(MODES))
    parser.add_argument("--niveis", default="")
    parser.add_argument("--tamanhos", default="")
    parser.add_argument("--inicio", type=int, default=0, help="outro sorteio")
    parser.add_argument("--equip", choices=tuple(GEAR), default="tipico")
    parser.add_argument("--politicas", default="normal,bom")
    parser.add_argument("--processos", type=int, default=5)
    parser.add_argument("--mistura", action="store_true",
                        help="niveis diferentes no grupo (Juramento e Expedicao)")
    parser.add_argument(
        "--dificuldade", choices=("stable", "fractured", "rupture"), default="stable",
        help="so Masmorra; o jogo abre apenas a stable, as outras servem a entradas antigas",
    )
    args = parser.parse_args()
    runs = (args.inicio, args.inicio + args.lutas)
    jobs = []
    for mode in args.modo.split(","):
        sizes = [int(x) for x in args.tamanhos.split(",") if x] or SIZES[mode]
        levels = [int(x) for x in args.niveis.split(",") if x] or LEVELS[mode]
        jobs += [
            (mode, s, level, p, runs, args.equip)
            for s in sizes for level in levels for p in args.politicas.split(",")
        ]
    totals: dict = {}
    print("vitória | mortos | rodadas", flush=True)
    with ProcessPoolExecutor(
        args.processos, initializer=set_options, initargs=(args.dificuldade, args.mistura)
    ) as pool:
        for (mode, size, level, policy), rows in pool.map(job, jobs):
            win, dead, rounds = (sum(column) / len(rows) for column in zip(*rows, strict=True))
            totals.setdefault((mode, size, policy), []).extend(rows)
            print(
                f"{mode:10} {size}j Nv.{level:02} {policy:6} {100 * win:4.0f}% {100 * dead:3.0f}%"
                f" {rounds:5.1f}", flush=True,
            )
    print("\nTOTAL por modo e tamanho")
    for (mode, size, policy), rows in totals.items():
        win, dead, rounds = (sum(column) / len(rows) for column in zip(*rows, strict=True))
        print(
            f"{mode:10} {size}j {policy:6} n={len(rows):4} vitória {100 * win:4.0f}%"
            f" mortos {100 * dead:3.0f}% rodadas {rounds:5.1f}"
        )


if __name__ == "__main__":
    main()
