"""Mede os Chefes de Masmorra com 1 a 4 jogadores no motor real. Somente leitura, sem banco.

Cada jogador usa kit Comum do nivel, Arte de dano e ate 3 Pocoes (o jogador "normal" de
``sim_desbravar.py``). O Grupo gira entre as seis Classes. ``--passo`` testa outro aumento de
ATQ do Chefe por jogador extra sem mudar o jogo.

Uso: python scripts/sim_grupo.py LUTAS [--passo 0.07,0.20,0.30]
"""

from __future__ import annotations

import argparse
import inspect
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

from sim_desbravar import (
    CLASSES,
    RACE,
    act,
    allowed_actions,
    damage_arts,
    kit,
    road,
    use_heal_consumable,
)

from asterion.domain import altos_bastilha_dungeon, tdo_galleries, vde_fosso
from asterion.domain.combat import active_player_key
from asterion.domain.combat_math import resolve_combat_stats

BOSSES = {
    "Galerias": (tdo_galleries, "gallery_encounter_specs"),
    "Fosso": (vde_fosso, "fosso_encounter_specs"),
    "Bastilha": (altos_bastilha_dungeon, "altos_bastilha_encounter_specs"),
}


def boss_specs(name: str, size: int, step: Decimal | None):
    module, function = BOSSES[name]
    if step is not None:
        module.GROUP_ATTACK_STEP = step
    build = getattr(module, function)
    values = {
        "ordinal": 5, "initial_group_size": size, "group_size": size,
        "reference_level": 1, "run_seed": "sim", "level": 1,
    }
    wanted = inspect.signature(build).parameters
    specs = build(**{key: values[key] for key in wanted if key in values})
    return specs, max(spec.level for spec in specs)


def fight(name: str, size: int, index: int, step: Decimal | None):
    specs, level = boss_specs(name, size, step)
    party = []
    for seat in range(size):
        cls = CLASSES[(index + seat) % len(CLASSES)]
        equipment = kit(cls, level)
        hp = resolve_combat_stats(cls, level, RACE, equipment.contribution(), None, ()).hp
        key = "player" if seat == 0 else f"player_{seat + 1}"
        party.append(
            road.PlayerCombatantSpec(
                key, f"id-{key}", key, cls, RACE, level, hp, equipment, damage_arts(cls, level)
            )
        )
    lead = party[0]
    combat = road.create_creature_party_combat(
        uuid5(NAMESPACE_URL, f"grupo:{name}:{size}:{index}"),
        lead.name, lead.character_class, RACE, lead.hp, specs,
        player_level=level, equipment_configuration=lead.equipment_configuration,
        active_art_ids=lead.active_art_ids, party=tuple(party), player_first=True,
    )
    potions = {spec.fighter_key: 3 for spec in party}
    boss = specs[0].fighter_key
    for _ in range(600):
        key = active_player_key(combat)
        if combat.result or key is None:
            break
        me = combat.fighters[key]
        if potions[key] and me.hp / me.stats.hp <= Decimal("0.45"):
            healed = use_heal_consumable(combat)
            if healed is not combat:
                combat, potions[key] = healed, potions[key] - 1
                continue
        allowed = allowed_actions(combat)
        arts = [art for art in damage_arts(me.character_class, level) if art in allowed]
        for action in (*arts, "attack", *allowed):
            for target in (boss, key):
                after = act(combat, action, target_id=target)
                if after is not combat:
                    break
            if after is not combat:
                break
        if after is combat:
            break
        combat = after
    dead = sum(combat.fighters[spec.fighter_key].hp <= 0 for spec in party) / size
    return combat.result != "victory", dead, combat.round


def job(args):
    name, size, runs, step = args
    return name, size, step, [fight(name, size, index, step) for index in range(runs)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--passo", default="")
    args = parser.parse_args()
    steps = [Decimal(value) for value in args.passo.split(",") if value] or [None]
    jobs = [(n, size, args.lutas, step) for step in steps for n in BOSSES for size in (1, 2, 3, 4)]
    with ProcessPoolExecutor(4) as pool:
        for name, size, step, rows in pool.map(job, jobs):
            columns = zip(*rows, strict=True)
            loss, dead, rounds = (100 * sum(column) / len(rows) for column in columns)
            print(
                f"passo {step or 'atual'}  {name:9} {size} jogador(es): derrota {loss:3.0f}%"
                f"  mortos {dead:3.0f}%  rodadas {rounds / 100:4.1f}"
            )


if __name__ == "__main__":
    main()
