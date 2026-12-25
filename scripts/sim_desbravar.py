"""Mede o Desbravar solo como o jogo o monta: Local, criatura, nivel, variante e raridade sorteados.

Somente leitura: nao usa banco nem altera nada. Reusa o motor real e o kit de
``sim_criaturas_morte.py``.

Jogadores simulados:
- basico: so Atacar.
- normal: Pocao com HP <= 45% (1 em Comum/Incomum, 3 em Elite/Chefe), Arte de dano quando pronta,
  senao Atacar. Nao reage ao golpe avisado.
- bom: a cada vez escolhe a melhor entre todas as acoes (inclui Defender, apoio e Pocao),
  comparando a vida que tira com a que perde ate a proxima vez.

Uso:
    python scripts/sim_desbravar.py LUTAS [--niveis 1,2,R3] [--kit inicial] [--por local|criatura]
"""

from __future__ import annotations

import argparse
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from functools import cache
from itertools import combinations
from uuid import NAMESPACE_URL, uuid5

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from sim_criaturas_morte import RACE, kit  # noqa: E402

from asterion.domain import road  # noqa: E402
from asterion.domain.arts import ACTIVE_ART_DEFINITIONS, ART_IDS_BY_CLASS  # noqa: E402
from asterion.domain.combat import (  # noqa: E402
    act,
    allowed_actions,
    consumable_available,
    use_heal_consumable,
)
from asterion.domain.combat_math import resolve_combat_stats  # noqa: E402
from asterion.domain.creation import CLASSES  # noqa: E402
from asterion.domain.road import Creature, class_player_actions  # noqa: E402

# Regiao -> (Locais que o Desbravar da vila sorteia, niveis medidos).
REGIONS = {
    "R1": ("ROAD CHARNECA BOSQUE RUINS", (1, 2, 3, 5, 8, 10)),
    "R2": ("VDE_GARGANTA VDE_MATA VDE_BAIXIOS VDE_CLAUSTRO", (11, 13, 16, 20)),
    "R3": ("NARETH_CAMPINAS NARETH_CANAIS NARETH_CAMPOS NARETH_OBSERVATORIO", (21, 23, 26, 30)),
    "R4": ("VARZEAS_DIQUES VARZEAS_BREJOS VARZEAS_HORTOS VARZEAS_GALERIAS", (31, 33, 36, 40)),
    "R5": ("ALTOS_ESCARPA ALTOS_PONTES ALTOS_PEDREIRAS ALTOS_BASTILHA", (41, 43, 46, 50)),
    "R6": (
        "CONFINS_MARCHA CONFINS_ESTRADAS CONFINS_FRATURAS CONFINS_NO_CENTRAL", (51, 53, 56, 60)
    ),
}
POLICIES = ("basico", "normal", "bom")
MAX_ACTIONS = 300


def region_of(level: int) -> tuple:
    names = REGIONS[f"R{min(6, (level - 1) // 10 + 1)}"][0]
    return tuple(getattr(road, f"{name}_PROFILE") for name in names.split())


def known_arts(cls: str, level: int) -> tuple[str, ...]:
    return tuple(i for i in ART_IDS_BY_CLASS[cls] if ACTIVE_ART_DEFINITIONS[i].min_level <= level)


@cache
def damage_arts(cls: str, level: int) -> tuple[str, ...]:
    """As tres Artes gerais de maior dano: a escolha simples do jogador "normal"."""
    known = known_arts(cls, level)
    power = {art: class_player_actions(cls, (art,))[art].coefficient for art in known}
    return tuple(sorted(known, key=lambda art: -power[art])[:3])


@cache
def arts_for(cls: str, level: int) -> tuple[str, ...]:
    """As tres Artes gerais que mais vencem com o jogador "bom" (como quem monta a build).

    Alvo do teste: a criatura Comum Equilibrada do nivel, um pouco reforcada.
    """
    known = known_arts(cls, level)
    if len(known) <= 3:
        return known
    dummy = Creature(
        "sim_alvo", "Alvo", "common", "balanced", 1, 60, 0, ("golpe", "golpe", "forte"),
        (
            ("golpe", "Golpe", Decimal("1.10"), 0, Decimal(0), 0),
            ("forte", "Forte", Decimal("1.80"), 0, Decimal(0), 0, None, 0, True),
        ),
    )

    def score(arts):
        total = 0.0
        for index in range(6):
            end, _ = play(setup(cls, level, dummy, level, f"arts:{index}", arts=arts), "bom", 1)
            me, foe = end.fighters["player"], end.fighters["enemy"]
            total += float(me.hp / me.stats.hp - foe.hp / foe.stats.hp)
        return total

    return max(combinations(known, 3), key=score)


def use(combat, key: str, foe: str = "enemy", me: str = "player"):
    result = act(combat, key, target_id=foe)
    return act(combat, key, target_id=me) if result is combat else result


def value(before, after, me: str = "player", foe: str = "enemy") -> float:
    """Vida tirada menos vida perdida (em fracao), contando Barreira e DoT que ainda vai agir."""
    if after.result:
        return 9.0 if after.fighters[foe].hp <= 0 else -9.0

    def side(state, key):
        fighter = state.fighters[key]
        pending = sum(
            float(dot.snapshot_attack) * 0.1 * dot.stacks * max(0, dot.remaining)
            for dot in state.dot_states.get(fighter.id, ())
        )
        shield = 0.8 * float(sum(layer.value for layer in fighter.barrier_layers))
        return (float(fighter.hp) + shield - pending) / float(fighter.stats.hp)

    return side(before, foe) - side(after, foe) + side(after, me) - side(before, me)


PLAN_KEEP = 3


def plan(combat, options, depth: int):
    """Melhor opção olhando ``depth`` ações à frente; ``options``: [(estado, custo)].

    Sem isso o jogador simulado nunca escolhia uma Arte de preparação (Marca, debuff, Selo):
    ela só rende na ação seguinte. Em cada passo seguem as ``PLAN_KEEP`` melhores.
    """
    ranked = sorted(
        ((value(combat, after) - 0.05 * spent, after, spent) for after, spent in options),
        key=lambda item: -item[0],
    )
    if depth <= 1:
        return ranked[0]
    kept = {id(item[1]): item for item in ranked[:PLAN_KEEP]}
    # A preparação perde no primeiro passo: toda Arte segue para o passo seguinte.
    if depth >= PLAN_DEPTH:
        kept = {id(item[1]): item for item in ranked}
    best = None
    for now, after, spent in kept.values():
        later = 0.0
        if not after.result:
            follow = [(use(after, key), 0) for key in allowed_actions(after)]
            follow = [item for item in follow if item[0] is not after]
            if follow:
                later = plan(after, follow, depth - 1)[0]
        if best is None or now + later > best[0]:
            best = (now + later, after, spent)
    return best


PLAN_DEPTH = 3


def play(combat, policy: str, potions: int):
    actions = 0
    while not combat.result and actions < MAX_ACTIONS:
        actions += 1
        player = combat.fighters["player"]
        allowed = allowed_actions(combat)
        if not allowed:
            break
        arts = [key for key in allowed if key not in ("attack", "defend")]
        can_heal = potions > 0 and policy != "basico" and consumable_available(combat)
        if policy in ("bom", "plano"):
            options = [(use(combat, key), 0) for key in allowed]
            if can_heal and player.hp / player.stats.hp <= Decimal("0.75"):
                options.append((use_heal_consumable(combat), 1))
            valid = [item for item in options if item[0] is not combat]
            depth = PLAN_DEPTH if policy == "plano" else 1
            _, best, spent = plan(combat, valid, depth)
            combat, potions = best, potions - spent
            continue
        if can_heal and player.hp / player.stats.hp <= Decimal("0.45"):
            healed = use_heal_consumable(combat)
            if healed is not combat:
                combat, potions = healed, potions - 1
                continue
        if policy == "normal":
            ready = [k for k in arts if combat.player_actions[k].coefficient >= 1]
            if ready:
                ready.sort(key=lambda k: -combat.player_actions[k].coefficient)
                used = use(combat, ready[0])
                if used is not combat:
                    combat = used
                    continue
        combat = act(combat, "attack", target_id="enemy")
    return combat, actions


def setup(cls, level, creature, enemy_level, tag, *, arts=None, kit_level=None, **extra):
    equipment = kit(cls, kit_level or level)
    stats = resolve_combat_stats(cls, level, RACE, equipment.contribution(), None, ())
    return road.create_road_combat(
        uuid5(NAMESPACE_URL, f"{tag}:{cls}:{level}:{creature.creature_id}:{enemy_level}"),
        "Sim", cls, RACE, stats.hp, creature, enemy_level, extra.get("variant"),
        player_level=level,
        equipment_configuration=equipment,
        active_art_ids=arts_for(cls, level) if arts is None else arts,
        rarity=extra.get("rarity"),
    )


def potions_for(category: str) -> int:
    return 3 if category in ("elite", "boss") else 1

def fight(cls: str, level: int, policy: str, index: int, kit_mode: str):
    seed = f"desbravar:{cls}:{level}:{index}"
    profiles = region_of(level)
    profile = profiles[index % len(profiles)]
    creature = road.select_creature(seed, level, profile=profile)
    enemy_level = road.hunt_enemy_level(profile, creature, level, seed=seed)
    combat = setup(
        cls, level, creature, enemy_level, f"{seed}:{policy}",
        arts=None if policy == "bom" else damage_arts(cls, level),
        kit_level=1 if kit_mode == "inicial" else level,
        variant=road.select_variant(seed, creature, profile=profile),
        rarity=road.select_rarity(seed),
    )
    stats = combat.fighters["player"].stats
    combat, actions = play(combat, policy, potions_for(creature.category))
    left = combat.fighters["player"].hp / stats.hp
    lost = combat.result != "victory"
    return profile.label, creature.name, enemy_level, lost, actions, float(left)


def job(args):
    cls, level, runs, kit_mode = args
    return [
        (cls, level, policy, *fight(cls, level, policy, i, kit_mode))
        for policy in POLICIES
        for i in range(runs)
    ]


def table(rows, key, title):
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[key(row)][row[2]].append(row)
    print(f"\n{title}: % de derrota (acoes do jogador | HP que sobra na vitoria)")
    for name in sorted(groups):
        cells = []
        for policy in POLICIES:
            found = groups[name].get(policy)
            if not found:
                continue
            wins = [r for r in found if not r[6]]
            left = sum(r[8] for r in wins) / len(wins) if wins else 0
            loss = 100 * (len(found) - len(wins)) / len(found)
            turns = sum(r[7] for r in found) / len(found)
            cells.append(f"{policy} {loss:5.1f}% ({turns:4.1f} | {100 * left:3.0f}%)")
        print(f"  {str(name):34} n={len(found):5}  " + "   ".join(cells))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="1,2,3,5,8,10")
    parser.add_argument("--kit", choices=("nivel", "inicial"), default="nivel")
    parser.add_argument("--por", choices=("resumo", "local", "criatura"), default="resumo")
    args = parser.parse_args()
    levels = [
        n
        for value in args.niveis.split(",")
        for n in (REGIONS[value][1] if value in REGIONS else (int(value),))
    ]
    jobs = [(c, n, args.lutas, args.kit) for c in CLASSES for n in levels]
    with ProcessPoolExecutor() as pool:
        rows = [row for chunk in pool.map(job, jobs) for row in chunk]
    table(rows, lambda r: f"Nv.{r[1]:02}", "Por nivel")
    table(rows, lambda r: r[0], "Por Classe")
    if args.por == "local":
        table(rows, lambda r: f"Nv.{r[1]:02} {r[3]}", "Por Local")
    if args.por == "criatura":
        table(rows, lambda r: f"Nv.{r[1]:02} {r[4]} {r[5]}", "Por criatura")


if __name__ == "__main__":
    main()
