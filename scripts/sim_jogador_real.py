"""Mede o Desbravar com o personagem como o jogador o monta. Somente leitura, sem banco.

``sim_desbravar.py`` usa a base: kit Comum +0, sem Caminho nem Talento. Aqui o personagem tem:
- Caminho (Nv.10+) com as Artes dele, e um Talento por ponto ganho;
- arma, armadura, Acessorio e Artefato. O padrao e o personagem tipico de ``typical``: pecas
  alguns niveis atras do personagem, Raro +3 a partir do Nv.11; ``--raridade`` e ``--grau``
  trocam (e ai as pecas sao do nivel exato).
Joga nos estilos "normal" e "bom" de ``sim_desbravar.py``, contra os inimigos reais do sorteio.

``SIM_RUNAS`` (``Raro``, ``Épico``, ``Lendário``, ``Mítico``) poe em cada peca uma Runa e um
Encantamento dessa raridade, no Grau da peca, alternando ATQ, HP e DEF. Vazio: nenhum.
``SIM_PASSIVAS`` (``Lendário`` ou ``Mítico``) poe uma passiva dessa raridade em cada peca, sem mudar
os atributos dela. ``SIM_ESTILO`` escolhe quais: ``vida`` (padrao), ``dano`` ou ``alquimia``.
``SIM_SET`` marca pecas como de um set especial, sem mudar atributos: ``vigilia:4`` ou
``veu:4,estandarte:2``.

Uso: python scripts/sim_jogador_real.py LUTAS [--niveis 12,16,...] [--raridade Épico] [--grau 6]
"""

from __future__ import annotations

import argparse
import os
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import cache
from itertools import combinations
from uuid import NAMESPACE_URL, uuid5

from sim_criaturas_morte import _snapshot
from sim_desbravar import RACE, damage_arts, play, potions_for, region_of, road

from asterion.domain import item_passives as ip
from asterion.domain.arts import ACTIVE_ART_DEFINITIONS
from asterion.domain.combat_math import resolve_combat_stats
from asterion.domain.equipment_modifications import (
    ENCHANTMENT_FAMILIES,
    RUNE_FAMILIES,
    enchantment_potency_for,
    equipment_grade,
    rune_family_attribute,
    rune_potency_for,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot, InstalledComponent
from asterion.domain.paths import PATH_CLASS
from asterion.domain.road import materialize_equipment
from asterion.domain.talents import TALENT_POINT_LEVELS, TALENTS_BY_CLASS, talent_points_at_level
from asterion.domain.weapon_proficiency import STARTING_WEAPON_TYPE_IDS

WARMUP = 5


def typical(level: int) -> tuple[str, int, int, int]:
    """(raridade, grau, niveis de atraso das pecas, joias) de quem joga sem perseguir o melhor."""
    if level < 5:
        return "Comum", 0, min(1, level - 1), 0
    if level < 8:
        return "Comum", 1, 2, 1
    if level < 11:
        return "Raro", 1, 3, 2
    return "Raro", 3, 3, 2


def gear(cls: str, level: int, rarity: str, grade: int, jewels: int = 2, roll: int = 0):
    """As mesmas pecas de ``kit``, na raridade e no grau pedidos, mais as joias.

    ``roll`` troca o sorteio dos atributos secundarios.
    """
    draw = f":{roll}" if roll else ""
    items = []
    seeds = [("weapon", {"weapon_type_id": STARTING_WEAPON_TYPE_IDS[cls]})]
    seeds += [(slot, {"forced_slot": slot}) for slot in ("Cabeça", "Torso", "Mãos", "Pés")]
    seeds += [(slot, {"forced_slot": slot}) for slot in ("Acessório", "Artefato")[:jewels]]
    from asterion.domain.armor_proficiency import STARTING_ARMOR_CLASS, STARTING_ARMOR_REGION
    from asterion.domain.regional_equipment import regional_armor_templates

    armor = {
        t.slot: t for t in regional_armor_templates(STARTING_ARMOR_REGION)
        if t.armor_class == STARTING_ARMOR_CLASS[cls]
    }
    for tag, extra in seeds:
        if tag in armor:
            extra = {**extra, "forced_name": armor[tag].display_name}
        payload = materialize_equipment(
            f"real:{cls}:{level}:{tag}{draw}", rarity, level, bound=True, **extra
        )
        if tag in armor:
            payload["template_id"] = armor[tag].template_id
        payload["enhancement"] = grade
        items.append(_snapshot(payload))
    return tuple(items)


PARTS = os.environ.get("SIM_RUNAS", "")
PASSIVES = os.environ.get("SIM_PASSIVAS", "")
SETS = tuple(
    key
    for part in os.environ.get("SIM_SET", "").split(",") if part
    for key, pieces in [part.split(":")]
    for _ in range(int(pieces))
)
_ARMOR = (ip.MURALHA, ip.VIGOR_DA_CARNE, ip.COURO_GROSSO, ip.PASSO_LEVE, ip.GUARDA_ALTA)
STYLES = {
    "vida": {
        ip.WEAPON: (ip.SEDE, ip.ALGOZ), ip.ARMOR: _ARMOR,
        ip.ACCESSORY: (ip.PRIMEIRO_SANGUE,), ip.ARTIFACT: (ip.ULTIMO_SUSPIRO,),
    },
    "dano": {
        ip.WEAPON: (ip.SANGRIA, ip.ALGOZ), ip.ARMOR: (ip.ESPINHOS, *_ARMOR),
        ip.ACCESSORY: (ip.CARNICEIRO,), ip.ARTIFACT: (ip.ECO,),
    },
    # Passiva, mistura e oleo juntos: usar com SIM_MISTURAS=ataque ou vida.
    "alquimia": {
        ip.WEAPON: (ip.ALGOZ, ip.BRASA), ip.ARMOR: _ARMOR,
        ip.ACCESSORY: (ip.MAO_DO_ALQUIMISTA,), ip.ARTIFACT: (ip.CALICE,),
    },
}
STYLE = STYLES[os.environ.get("SIM_ESTILO", "vida")]
RUNE_RARITY = {"Raro": "Rara", "Épico": "Épica", "Lendário": "Lendária", "Mítico": "Mítica"}


def with_parts(items, rarity: str):
    """As pecas com uma Runa (duas na arma de duas maos) e um Encantamento cada."""
    out = []
    for index, item in enumerate(items):
        attribute = ("ATQ", "HP", "DEF")[index % 3]
        grade = equipment_grade(item.item_level)
        family = next(f for f in RUNE_FAMILIES if rune_family_attribute(f, grade) == attribute)
        name = RUNE_RARITY[rarity]
        rune = InstalledComponent(
            family, attribute, name, grade, rune_potency_for(family, name, grade), True
        )
        family = next(f for f, stat in ENCHANTMENT_FAMILIES.items() if stat == attribute)
        enchantment = InstalledComponent(
            family, attribute, rarity, grade, enchantment_potency_for(family, rarity, grade), True
        )
        spot = {"runes": (("A", rune), ("B", rune))} if item.item_slot == "2H" else {"rune": rune}
        out.append(replace(item, enchantment=enchantment, **spot))
    return tuple(out)


def with_passives(items, rarity: str):
    """Uma passiva por peca, na ordem do estilo; os atributos continuam os da peca original."""
    used: Counter = Counter()
    out = []
    for item in items:
        kind = ip.passive_kind(item.item_slot, dict(item.core))
        options = STYLE[kind]
        out.append(replace(item, passive=options[used[kind] % len(options)], rarity=rarity))
        used[kind] += 1
    return tuple(out)


def with_sets(items):
    """As primeiras pecas viram as do(s) set(s) de ``SIM_SET``."""
    marked = tuple(
        replace(item, set_key=key) for item, key in zip(items, SETS, strict=False)
    )
    return (*marked, *items[len(marked):])


def talents(cls: str, level: int, style: int):
    """Um Talento por ponto; ``style`` gira a preferencia entre as tres categorias."""
    order = sorted(
        (item for item in TALENTS_BY_CLASS[cls] if item.level <= level),
        key=lambda item: ((("Pressão", "Resistência", "Técnica").index(item.category) - style) % 3,
                          item.level),
    )
    points = talent_points_at_level(level)
    slots = range(1, len(TALENT_POINT_LEVELS) + 1)
    return tuple(zip(slots, (item.talent_id for item in order[:points]), strict=False))


@cache
def loadout(path: str, level: int, rarity: str | None = None, grade: int = 0, style: int = 0,
            roll: int = 0):
    """Sem ``rarity``, o personagem tipico do nivel."""
    cls = PATH_CLASS[path]
    lag, jewels = 0, 2
    if rarity is None:
        rarity, grade, lag, jewels = typical(level)
    items = gear(cls, level - lag, rarity, grade, jewels, roll)
    if PARTS:
        items = with_parts(items, PARTS)
    if PASSIVES:
        items = with_passives(items, PASSIVES)
    if SETS:
        items = with_sets(items)
    return EquipmentConfigurationSnapshot(
        1, items, path if level >= 10 else None,
        talents(cls, level, style),
    )


def stats_of(cls: str, level: int, equipment):
    return resolve_combat_stats(
        cls, level, RACE, equipment.contribution(), equipment.selected_path,
        tuple(talent for _, talent in equipment.talent_choices),
    )


def start(path: str, level: int, equipment, arts, seed: str):
    cls = PATH_CLASS[path]
    profiles = region_of(level)
    profile = profiles[int(uuid5(NAMESPACE_URL, seed).int % len(profiles))]
    creature = road.select_creature(seed, level, profile=profile)
    enemy_level = road.hunt_enemy_level(profile, creature, level, seed=seed)
    combat = road.create_road_combat(
        uuid5(NAMESPACE_URL, seed), "Sim", cls, RACE, stats_of(cls, level, equipment).hp,
        creature, enemy_level, road.select_variant(seed, creature, profile=profile),
        player_level=level, equipment_configuration=equipment, active_art_ids=arts,
        rarity=road.select_rarity(seed),
    )
    return combat, creature


def pick_arts(path: str, level: int, equipment, policy: str):
    """Tres Artes: as mais fortes no papel (normal) ou as que mais rendem lutando (bom)."""
    return best_arts(path, level, equipment, policy)[0]


def best_arts(path: str, level: int, equipment, policy: str):
    """Todos os trios possiveis, do que mais rende ao que menos rende."""
    cls = PATH_CLASS[path]
    prefix = f"path_art.{cls}.{path}."
    own = [
        art for art, item in ACTIVE_ART_DEFINITIONS.items()
        if level >= 10 and art.startswith(prefix) and item.min_level <= level
    ]
    options = (*own, *damage_arts(cls, level)[: 2 if own else 3])
    sets = list(combinations(options, min(3, len(options))))

    def margin(arts):
        total = 0.0
        for index in range(WARMUP if policy == "bom" else 3):
            combat, creature = start(path, level, equipment, arts, f"escolha:{level}:{index}")
            end, _ = play(combat, policy, potions_for(creature.category))
            me, foe = end.fighters["player"], end.fighters["enemy"]
            total += float(me.hp / me.stats.hp - foe.hp / foe.stats.hp)
        return total

    return sorted(sets, key=margin, reverse=True)


def job(args):
    path, level, runs, rarity, grade = args
    out = []
    equipment = loadout(path, level, rarity, grade or 0)
    for policy in ("normal", "bom"):
        arts = pick_arts(path, level, equipment, policy)
        for index in range(runs):
            combat, creature = start(path, level, equipment, arts, f"real:{path}:{level}:{index}")
            end, actions = play(combat, policy, potions_for(creature.category))
            me = end.fighters["player"]
            category = creature.category
            out.append((level, path, policy, category, end.result != "victory", actions,
                        float(me.hp / me.stats.hp)))
    return out


def table(rows, title, key):
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[key(row)][row[2]].append(row)
    print(f"\n{title}: % de derrota (acoes | HP que sobra na vitoria)")
    for name in sorted(groups):
        cells = []
        for policy, found in groups[name].items():
            wins = [row for row in found if not row[4]]
            left = 100 * sum(row[6] for row in wins) / max(1, len(wins))
            turns = sum(row[5] for row in found) / len(found)
            loss = 100 * (1 - len(wins) / len(found))
            cells.append(f"{policy} {loss:5.1f}% ({turns:4.1f} | {left:3.0f}%)")
        print(f"  {name:12} n={len(found):4}  " + "   ".join(cells))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lutas", type=int)
    parser.add_argument("--niveis", default="1,3,5,8,10,12,16,20,24,30,34,40,44,50,54,60")
    parser.add_argument("--raridade", default=None)
    parser.add_argument("--grau", type=int, default=None)
    parser.add_argument("--processos", type=int, default=4)
    args = parser.parse_args()
    levels = [int(value) for value in args.niveis.split(",")]
    jobs = [(p, n, args.lutas, args.raridade, args.grau) for n in levels for p in PATH_CLASS]
    with ProcessPoolExecutor(args.processos) as pool:
        rows = [row for chunk in pool.map(job, jobs) for row in chunk]
    table(rows, "Por nivel", lambda r: f"Nv.{r[0]:02}")
    table(rows, "Por Caminho", lambda r: r[1])
    table(rows, "Por categoria", lambda r: r[3])


if __name__ == "__main__":
    main()
