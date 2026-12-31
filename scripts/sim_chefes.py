"""Mede Juramento, Expedição, covil da história e Desbravar em grupo no motor real. Sem banco.

Juramento e Expedição usam a rodada simultânea do jogo (``oath_rounds``); covil e Desbravar em
grupo usam turnos um a um. O Juramento é medido inteiro (3 etapas, vida e Poções seguem: a
Provação é uma luta só para o cinto).
Personagem de ``sim_jogador_real`` (``--equip`` troca por fraco ou forte), 12 Caminhos em rodízio,
cinto só com Poções de Cura da Região: 3, ou o que ``SIM_CINTO`` disser (até 10, ou ``nivel``:
todos os espaços que o nível abre). ``SIM_MISTURAS`` troca o conteúdo do cinto: ``vida`` (Orvalho,
Sangue e Pedra e Último Fôlego) ou ``ataque`` (Fúria, óleo, Quebra-Guarda e frasco de dano, com o
resto em cura).

Jogadores simulados:
- normal: Poção com HP <= 45%, Arte de dano quando pronta, senão Atacar. Ignora o golpe avisado.
- bom: Defende golpe avisado, bebe Poção com HP <= 50% e escolhe a ação (e o alvo) que mais vale.

Modos da história:
- cronica: os 8 Encontros da Crônica I (--niveis e o numero do Encontro + 10 x o nivel: 305 e o
  Encontro 5 no Nv.30); so os Chefes (4 e 8) aceitam grupo;
- regioes: Chefes de Campanha que estao no catalogo, no nivel deles (Matriarca, Arconte...);
- prologo: 1 e a primeira luta do prologo (tutorial), 2 e o Cao de P1 (aceita grupo);
- evento: Eventos Mundiais comuns (1 a 6); cada um luta na propria cena contra a mesma vida.
  "rodadas" sao as acoes por jogador nas 3 fases e "mortos" as quedas por jogador;
- compasso: o mesmo, com as versoes da Cronica (1 a 12).

Uso: python scripts/sim_chefes.py LUTAS --modo juramento,expedicao,covil,grupo
         [--niveis 10,30,60] [--tamanhos 1,3,4] [--equip fraco] [--processos 5]
     Em --modo masmorra, --niveis e o numero da Masmorra (1 a 12).
"""

from __future__ import annotations

import argparse
import inspect
import os
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from decimal import Decimal
from functools import cache, partial
from uuid import NAMESPACE_URL, uuid5

from sim_desbravar import CLASSES, RACE, region_of, road, value
from sim_jogador_real import loadout, pick_arts, stats_of

from asterion.application.group_hunts import (
    group_hunt_enemies,
    group_hunt_pack_size,
    pack_escort,
)
from asterion.domain import (
    altos_bastilha_dungeon,
    altos_pedreira_dungeon,
    chronicle_encounters,
    chronicle_events,
    confins_arquivo_dungeon,
    confins_contradictions_dungeon,
    expeditions,
    nareth_dungeons,
    oaths,
    prologue,
    story_lair,
    tdo_crypt,
    tdo_galleries,
    varzeas_dungeons,
    vde_fosso,
    vde_santuario,
)
from asterion.domain import world_events as event_rules
from asterion.domain.combat import (
    act,
    active_player_key,
    allowed_actions,
    coated_oil,
    consumable_available,
    pass_turn,
    use_combat_consumable,
)
from asterion.domain.consumables import (
    BELT_START_SLOTS,
    BELT_UPGRADES,
    CONSUMABLE_CATALOG,
    ConsumableFamily,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.gear_threat import raise_enemies
from asterion.domain.oath_rounds import resolve_round, viewer_combat
from asterion.domain.paths import PATH_CLASS

D = Decimal
if os.environ.get("SIM_ESCALA"):
    from asterion.domain import gear_threat

    extra = (D(os.environ["SIM_ESCALA"]),)
    gear_threat.CONTENT_SCALE = dict.fromkeys(gear_threat.CONTENT_SCALE, extra)
# Frascos no cinto: 3 no começo, até 10; ``nivel`` abre todos os espaços que o nível permite.
SLOTS = os.environ.get("SIM_CINTO", "3")
MODES = ("juramento", "expedicao", "covil", "grupo", "masmorra", "cronica", "regioes",
         "prologo", "evento", "compasso")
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


HEALS = {
    item.grade: item.id
    for item in CONSUMABLE_CATALOG.values()
    if item.family is ConsumableFamily.HEALING
}
# Conteúdo do cinto, na ordem em que os espaços se enchem (10 posições).
BELTS = {
    "": ("heal",) * 10,
    "vida": ("dew", "last_breath", "blood_stone", "dew", "blood_stone", "dew", "last_breath",
             "blood_stone", "dew", "dew"),
    "ataque": ("fury", "dew", "last_breath", "oil_bleed", "fury", "guard_break", "dew",
               "bomb_poison", "fury", "last_breath"),
}
BELT = BELTS[os.environ.get("SIM_MISTURAS", "")]


def full_belt(level: int) -> Counter:
    if SLOTS == "nivel":
        opened = [slot for slot, (needed, *_) in BELT_UPGRADES.items() if level >= needed]
        return Counter(BELT[: max(opened, default=BELT_START_SLOTS)])
    return Counter(BELT[: int(SLOTS)])


def belts(specs) -> dict[str, Counter]:
    return {spec.fighter_key: full_belt(spec.level) for spec in specs}


def grow(combat, content, specs, potions) -> None:
    """O Chefe cresce com o equipamento e o cinto, como no jogo."""
    raise_enemies(combat, content, [
        (spec.equipment_configuration,
         {flask_id(c, spec.level): n for c, n in potions[spec.fighter_key].items() if n > 0})
        for spec in specs
    ])


def flask_id(code: str, level: int) -> str:
    grade = max(1, min(6, (level + 9) // 10))
    if code == "heal":
        return HEALS[grade]
    prefix = f"consumable.{code}."
    return next(
        item.id for item in CONSUMABLE_CATALOG.values()
        if item.grade == grade and item.id.startswith(prefix)
    )


def wanted_flasks(me, foe, low):
    """Frascos que valem a vez agora, do mais urgente para o menos."""
    active = {effect.id for effect in me.effects if effect.remaining > 0}
    hp = me.hp / me.stats.hp
    if hp < D("0.30"):
        yield "last_breath"
    if hp <= low:
        yield from ("blood_stone", "heal")
    if hp <= D("0.70") and "consumable.orvalho" not in active:
        yield "dew"
    if hp <= D("0.50") or foe is None or foe.hp < foe.stats.hp * D("0.30"):
        return
    if "consumable.mistura.attack" not in active:
        yield "fury"
    if not coated_oil(me):
        yield "oil_bleed"
    if not any(effect.id == "consumable.quebra_guarda" for effect in foe.effects):
        yield "guard_break"
    yield "bomb_poison"


def drink(combat, key, foe, low, belt):
    """``(intenção, combate)`` do primeiro frasco útil do cinto, ou ``None``."""
    me = combat.fighters[key]
    for code in wanted_flasks(me, combat.fighters.get(foe), low):
        if belt[code] <= 0:
            continue
        item_id = flask_id(code, me.level)
        target = foe if CONSUMABLE_CATALOG[item_id].targets_enemy else key
        after = use_combat_consumable(combat, item_id, target_id=target, actor_key=key)
        if after is not combat:
            return {"item": item_id, "target": target}, after
    return None


def spend(belt: Counter, intent) -> None:
    code = intent["item"].split(".")[1]
    belt[code] -= 1


def threatened(combat, key: str) -> bool:
    """O golpe avisado pega ``key``: é o alvo dele, ou o golpe acerta o grupo todo."""
    action = combat.enemy_actions.get(combat.prepared_action or "")
    if action is None:
        return bool(combat.prepared_action)
    return (
        action.target_mode == "all_opponents"
        or combat.prepared_target == combat.fighters[key].id
    )


def choose(combat, key, keys, policy: str, belt: Counter):
    """Devolve (intenção, combate resultante) para o personagem da vez."""
    combat.fighters[key]
    foes = [
        k for k, f in combat.fighters.items() if k not in keys and f.hp > 0
    ]
    # Raizes, Nos e afins nao contam para a vitoria: o alvo e quem precisa cair.
    foes = [k for k in foes if combat.fighters[k].required_for_victory is not False] or foes
    foe = min(foes, key=lambda k: combat.fighters[k].hp) if foes else ENEMY
    allowed = allowed_actions(combat, key)
    low = D("0.50") if policy == "bom" else D("0.45")
    if policy == "bom" and threatened(combat, key) and "defend" in allowed:
        after = act(combat, "defend", target_id=key, actor_key=key)
        if after is combat:
            after = act(combat, "defend", target_id=foe, actor_key=key)
            return {"action": "defend", "target": foe}, after
        return {"action": "defend", "target": key}, after
    if belt.total() and consumable_available(combat, key):
        used = drink(combat, key, foe, low, belt)
        if used:
            return used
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
        outcome = resolve_round(combat, intents)
        for key in outcome.consumed:
            spend(potions[key], intents[key])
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
        intent, after = choose(combat, key, keys, policy, potions[key])
        if after.consumable_uses > combat.consumable_uses:
            spend(potions[key], intent)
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
        potions = potions or belts(specs)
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
        grow(combat, "juramento", specs, potions)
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
    potions = belts(specs)
    grow(combat, "expedicao", specs, potions)
    combat, rounds = fight_rounds(combat, keys, policy, potions)
    return summary(combat, keys, combat.result == "victory", rounds)


def lair(size, level, policy, index, gear):
    specs = party_specs(size, level, policy, index, gear=gear)
    keys = [s.fighter_key for s in specs]
    # O covil do Ato que esse nivel joga: 7 a 17 e o Ato 1, 18 a 27 o Ato 2, e assim por diante.
    act_number = max(1, min(6, (level + 2) // 10))
    family = next(key for key, value in story_lair.LAIR_ACT.items() if value == act_number)
    lead = specs[0]
    combat = story_lair.create_lair_combat(
        uuid5(NAMESPACE_URL, f"covil:{size}:{level}:{index}"), family_id=family,
        environment="Covil", name=lead.name, character_class=lead.character_class, race=RACE,
        hp=lead.hp, level=level, equipment=lead.equipment_configuration,
        active_art_ids=lead.active_art_ids, run_seed=str(index), initial_group_size=size,
        party=specs if size > 1 else None,
    )
    potions = belts(specs)
    grow(combat, "covil", specs, potions)
    combat, rounds = fight_turns(combat, keys, policy, potions)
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
    variant = road.select_variant(seed, creature, profile=profile)
    if size > 1:
        # SIM_BANDO fixa o número de monstros, para medir cada caso.
        count = int(os.environ.get("SIM_BANDO", 0)) or group_hunt_pack_size(
            seed, size, creature.category
        )
        escort = None
        if count > 1 and creature.category == "elite":
            add = pack_escort(seed, level, profile, [level] * size)
            if add is None:
                count = 1
            else:
                escort = (add, road.hunt_enemy_level(profile, add, level, seed=seed))
        enemies = group_hunt_enemies(creature, enemy_level, variant, size, count, escort)
    else:
        enemies = (road.CreatureCombatantSpec(creature, enemy_level, ENEMY, variant),)
    combat = build(f"{seed}:{size}", specs, enemies, level, field=True)
    combat, rounds = fight_turns(combat, keys, policy, belts(specs))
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


def dungeon_specs(module, function, family, ordinal, size):
    build_specs = getattr(module, function)
    values = {
        "ordinal": ordinal, "initial_group_size": size,
        "group_size": size, "reference_level": REFERENCE_LEVEL.get(family, 1),
        "run_seed": "sim", "level": 1,
        "family_id": family,
    }
    wanted = inspect.signature(build_specs).parameters
    return build_specs(**{key: values[key] for key in wanted if key in values})


def dungeon_combat(choice, tag, specs, level, ordinal, size):
    """A luta como ``application/dungeons`` a monta, com fases, Pressao e apoios do Chefe."""
    module, _, family = choice
    create = next(value for name, value in vars(module).items()
                  if name.startswith("create_") and name.endswith("_combat")
                  and value.__module__ == module.__name__)
    lead = specs[0]
    values = {
        "family_id": family, "reference_level": REFERENCE_LEVEL.get(family, level),
        "name": lead.name, "character_class": lead.character_class, "race": RACE, "hp": lead.hp,
        "level": level, "equipment": lead.equipment_configuration,
        "active_art_ids": lead.active_art_ids, "ordinal": ordinal, "run_seed": "sim",
        "initial_group_size": size, "party": specs if size > 1 else None,
    }
    wanted = inspect.signature(create).parameters
    return create(
        uuid5(NAMESPACE_URL, tag), **{key: values[key] for key in wanted if key in values}
    )


def dungeon(size, level, policy, index, gear):
    """Masmorra inteira: a vida segue de sala em sala e o cinto se enche; o Braseiro cura depois da
    3ª sala. ``level`` é o número da Masmorra, de 1 a 12, na ordem de ``DUNGEONS``."""
    choice = DUNGEONS[level - 1]
    rooms = [dungeon_specs(*choice, n, size) for n in range(1, 6)]
    level = max(spec.level for spec in rooms[-1])
    hp, total, combat, keys = None, 0, None, []
    for number in range(len(rooms)):
        specs = party_specs(size, level, policy, index, None if number == 3 else hp, gear)
        keys = [s.fighter_key for s in specs]
        potions = belts(specs)
        tag = f"mas:{choice[0].__name__}:{choice[2]}:{size}:{index}:{number}"
        combat = dungeon_combat(choice, tag, specs, level, number + 1, size)
        for spec in specs:
            fighter = combat.fighters[spec.fighter_key]
            fighter.hp = min(spec.hp, fighter.stats.hp) if spec.active else D(0)
        grow(combat, "masmorra", specs, potions)
        combat, rounds = fight_turns(combat, keys, policy, potions)
        total += rounds
        if combat.result != "victory":
            return summary(combat, keys, False, round(total / (number + 1)))
        hp = [combat.fighters[k].hp for k in keys]
    return summary(combat, keys, True, round(total / len(rooms)))


def chronicle_fight(size, code, policy, index, gear):
    level, number = code // 10, code % 10
    encounter = chronicle_encounters.ENCOUNTERS[number - 1]
    size = size if encounter.boss else 1
    specs = party_specs(size, level, policy, index, gear=gear)
    keys = [s.fighter_key for s in specs]
    combat = build(
        f"cronica:{number}:{size}:{level}:{index}", specs,
        chronicle_encounters.enemy_specs(encounter.creature, level, size), level,
        configure_combat=chronicle_encounters.configure_encounter,
    )
    combat, rounds = fight_turns(combat, keys, policy, belts(specs))
    return summary(combat, keys, combat.result == "victory", rounds)


CAMPAIGN = (
    road.VDE_MATRIARCH, road.NARETH_CUSTODIO_SEM_NORTE,
    road.NARETH_ARCONTE_INVERTIDO,
    *(item for item in vars(road).values() if isinstance(item, road.Creature)
      and item.creature_id.startswith("boss.confins.")),
)


def campaign(size, number, policy, index, gear):
    creature = CAMPAIGN[number - 1]
    level = creature.max_level
    specs = party_specs(size, level, policy, index, gear=gear)
    keys = [s.fighter_key for s in specs]
    enemy = road.CreatureCombatantSpec(creature, level, ENEMY, campaign_boss_group_size=size)
    combat = build(f"regiao:{number}:{size}:{index}", specs, (enemy,), level)
    combat, rounds = fight_turns(combat, keys, policy, belts(specs))
    return summary(combat, keys, combat.result == "victory", rounds)


def prologue_fight(size, number, policy, index, gear):
    """Personagem recem-criado: Nv.1, sem equipamento e sem Pocao."""
    seats = [CLASSES[(index + seat) % len(CLASSES)] for seat in range(size)]
    empty = EquipmentConfigurationSnapshot(1, (), None, ())
    tag = uuid5(NAMESPACE_URL, f"prologo:{number}:{size}:{index}")
    hp = [stats_of(cls, 1, empty).hp for cls in seats]
    if number == 1:
        enemy = prologue.PROLOGUE_ENEMY_IDS[index % len(prologue.PROLOGUE_ENEMY_IDS)]
        combat = prologue.PROFILE.create(tag, "Sim", seats[0], RACE, hp[0], enemy_id=enemy)
        keys = ["player"]
    else:
        keys = ["player"] if size == 1 else [f"p{seat + 1}" for seat in range(size)]
        combat = prologue.p1_party_combat_profile(tag, tuple(
            prologue.P1PartyMember(key, uuid5(tag, key), key, cls, RACE, 1, full, empty)
            for key, cls, full in zip(keys, seats, hp, strict=True)
        ))
    combat, rounds = fight_turns(combat, keys, policy, {key: Counter() for key in keys})
    return summary(combat, keys, combat.result == "victory", rounds)


ACTION_SECONDS = 10  # leitura da tela e toque; o jogo nao impoe tempo nesta luta


def shared_event(definitions):
    """Tres fases; a vida do Chefe e de todos, a luta de cada um e separada (world_events)."""

    def run(size, number, policy, index, gear):
        definition = definitions[number - 1]
        level = definition.reference_level
        specs = party_specs(size, level, policy, index, gear=gear)
        actions = falls = 0
        clock = [0] * size  # quando cada um volta a agir, em segundos
        hp: list = [None] * size
        potions = [full_belt(spec.level) for spec in specs]
        for number_phase in (1, 2, 3):
            phase = definition.phase(number_phase)
            stats = event_rules.boss_stats(phase.creature, level, size)
            shared = stats.hp
            fights: list = [None] * size
            while shared > 0 and min(clock) < event_rules.DEADLINE.total_seconds():
                seat = min(range(size), key=lambda at: clock[at])
                spec = replace(specs[seat], fighter_key="player")
                combat = fights[seat]
                if combat is None:
                    boss = road.CreatureCombatantSpec(
                        phase.creature, level, ENEMY,
                        stat_multipliers=event_rules.boss_engine_multipliers(size),
                    )
                    enemies, extra = (boss,), {}
                    if definition.family:
                        enemies = chronicle_events.enemy_specs(definition, number_phase, boss)
                        extra["configure_combat"] = partial(
                            chronicle_events.configure_compasso, phase=number_phase,
                            resonance=True,
                        )
                    tag = f"ev:{number}:{size}:{index}:{number_phase}:{seat}:{falls}"
                    combat = build(tag, (spec,), enemies, level, **extra)
                    combat.fighters[ENEMY].stats = stats
                    me = combat.fighters["player"]
                    me.hp = me.stats.hp if hp[seat] is None else min(hp[seat], me.stats.hp)
                combat.fighters[ENEMY].hp = shared
                intent, after = choose(combat, "player", ["player"], policy, potions[seat])
                if after.consumable_uses > combat.consumable_uses:
                    spend(potions[seat], intent)
                if after is combat:
                    after = pass_turn(combat, "player")
                shared = min(shared, max(D(0), after.fighters[ENEMY].hp))
                actions += 1
                clock[seat] += ACTION_SECONDS
                fights[seat], hp[seat] = after, after.fighters["player"].hp
                if hp[seat] <= 0 or (after.result and shared > 0):
                    falls += 1
                    fights[seat] = hp[seat] = None
                    potions[seat] = full_belt(specs[seat].level)
                    clock[seat] += int(event_rules.REENTRY_DELAY.total_seconds())
            if shared > 0:
                return False, falls / size, round(actions / size)
        return True, falls / size, round(actions / size)

    return run


FIGHTS = {
    "cronica": chronicle_fight, "regioes": campaign, "prologo": prologue_fight,
    "evento": shared_event(event_rules.WORLD_EVENT_CATALOG),
    "compasso": shared_event(chronicle_events.ALL_DEFINITIONS),
    "juramento": oath, "expedicao": expedition, "covil": lair, "grupo": group, "masmorra": dungeon,
}
SIZES = {
    "cronica": (1, 2, 4), "regioes": (1, 2), "prologo": (1, 2), "evento": (1, 3, 5, 10),
    "compasso": (3, 5),
    "juramento": (1, 2, 3, 4), "expedicao": (1, 3, 4, 5, 6),
    "covil": (1, 2, 3, 4), "grupo": (1, 2, 3, 4), "masmorra": (1, 2, 3, 4),
}
LEVELS = {
    "cronica": tuple(10 * level + n for level in (10, 30, 60) for n in range(1, 9)),
    "regioes": tuple(range(1, len(CAMPAIGN) + 1)), "prologo": (1, 2),
    "evento": tuple(range(1, 7)),
    "compasso": tuple(range(1, len(chronicle_events.ALL_DEFINITIONS) + 1)),
    "juramento": (10, 30, 60), "expedicao": (10, 30, 60),
    "covil": (8, 18, 28, 38, 48, 58), "grupo": (3, 13, 33, 53), "masmorra": tuple(range(1, 13)),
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
        args.processos, initializer=set_mixed, initargs=(args.mistura,)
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
