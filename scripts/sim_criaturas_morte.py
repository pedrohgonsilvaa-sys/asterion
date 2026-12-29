"""Mede a taxa de morte do personagem de referencia contra cada criatura do catalogo.

Somente leitura: nao altera nada no repositorio. Reusa o motor real.
Personagem de referencia (escala FINAL, tabelas 2.5 e 3.5): arma inicial da Classe e 4 pecas
da classe de armadura inicial, todas Comum +0 no nivel da luta, raca remanescente, HP cheio,
Arte inicial equipada e 3 Pocoes de Cura.

Politicas (v0.2.0 secao 3.1):
- basico: so Atacar.
- recursos: Poção com HP <= 45% (ate 3); Arte quando pronta; Defender com HP <= 30%
  quando nao ha Arte pronta; senao Atacar.

Uso:
    .venv\\Scripts\\python.exe -I scripts\\sim_criaturas_morte.py RUNS SAIDA.json [calibra]
Com "calibra", mede so as criaturas Comuns nos niveis 1, 10, 30 e 60.
"""
from __future__ import annotations

import json
import os  # noqa: E402
import sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from asterion.domain import combat as combat_engine  # noqa: E402
from asterion.domain.armor_proficiency import (  # noqa: E402
    STARTING_ARMOR_CLASS,
    STARTING_ARMOR_REGION,
)
from asterion.domain.arts import FIRST_CLASS_ART_IDS  # noqa: E402
from asterion.domain.combat import (  # noqa: E402
    act,
    allowed_actions,
    consumable_available,
)
from asterion.domain.combat_math import resolve_combat_stats  # noqa: E402
from asterion.domain.consumables import HEAL_BY_GRADE  # noqa: E402
from asterion.domain.creation import CLASSES  # noqa: E402
from asterion.domain.equipment import assign_equipment_instance_id, assignment_for_item_slot  # noqa: E402
from asterion.domain.equipment_stats import (  # noqa: E402
    EquipmentConfigurationSnapshot,
    item_snapshot_from_persisted,
)
from asterion.domain.regional_equipment import ARMOR_SLOTS, regional_armor_templates  # noqa: E402
from asterion.domain.road import CREATURE_CATALOG, create_road_combat, materialize_equipment  # noqa: E402
from asterion.domain.weapon_proficiency import STARTING_WEAPON_TYPE_IDS  # noqa: E402

# Raça neutra (decisão 2026-12-10): nenhuma raça é 100% neutra. "velado" não tem bônus de
# atributo (só 25% de chance de encurtar debuff recebido); "cinereo" mexeria no Defender e
# "hemario" na cura, por isso ficam de fora. Remanescente (+1,5% em tudo) não é usada.
RACE = os.environ.get("SIM_RACE", "velado")
KIT_MODE = os.environ.get("SIM_KIT", "full")  # full | weapon | none
MAX_ACTIONS = 300
POTIONS = int(os.environ.get("SIM_POTIONS", "1"))  # 1 = limite da Escala §2.10; 3 = medição antiga
SEED = "asterion:sim:criaturas:v2"
_KIT_CACHE: dict = {}


def use_heal_consumable(combat, *, actor_key: str | None = None):
    """Poção de Cura da Região do personagem: a força vem do Grau (cinto, 2026-12-28)."""
    key = actor_key or combat_engine.active_player_key(combat) or "player"
    grade = max(1, min(6, (combat.fighters[key].level + 9) // 10))
    return combat_engine.use_heal_consumable(
        combat, actor_key=key, fraction=HEAL_BY_GRADE[grade - 1]
    )


def _snapshot(payload: dict):
    _, payload = assign_equipment_instance_id(payload)
    assignment = assignment_for_item_slot(payload["slot"])
    return item_snapshot_from_persisted(
        item_instance_id=payload["item_instance_id"],
        equipped_slot=assignment.slot.value,
        item_slot=payload["slot"],
        item_level=payload["item_level"],
        rarity=payload["rarity"],
        payload=payload,
    )


def kit(cls: str, level: int) -> EquipmentConfigurationSnapshot:
    key = (cls, level)
    if key in _KIT_CACHE:
        return _KIT_CACHE[key]
    items = [_snapshot(materialize_equipment(
        f"sim:{cls}:{level}:weapon", "Comum", level, bound=True,
        weapon_type_id=STARTING_WEAPON_TYPE_IDS[cls],
    ))]
    pieces = {
        t.slot: t for t in regional_armor_templates(STARTING_ARMOR_REGION)
        if t.armor_class == STARTING_ARMOR_CLASS[cls]
    }
    for slot in ARMOR_SLOTS:
        template = pieces[slot]
        piece = materialize_equipment(
            f"sim:{cls}:{level}:{slot}", "Comum", level, bound=True,
            forced_name=template.display_name, forced_slot=slot,
        )
        piece["template_id"] = template.template_id
        items.append(_snapshot(piece))
    if KIT_MODE == "none":
        config = None
    elif KIT_MODE == "weapon":
        config = EquipmentConfigurationSnapshot(1, tuple(items[:1]))
    else:
        config = EquipmentConfigurationSnapshot(1, tuple(items))
    _KIT_CACHE[key] = config
    return config


USO = {"arte": 0, "defender": 0, "pocao": 0}  # contadores por processo (zerados em job)


def fight(cid: str, cls: str, level: int, policy: str, i: int, creature=None) -> int:
    if creature is None:
        creature = next(c for c in CREATURE_CATALOG if c.creature_id == cid)
    equipment = kit(cls, level)
    contribution = equipment.contribution() if equipment is not None else None
    hp = Decimal(resolve_combat_stats(cls, level, RACE, contribution, None, ()).hp)
    combat = create_road_combat(
        uuid5(NAMESPACE_URL, f"{SEED}:{cid}:{cls}:{level}:{policy}:{i}"),
        "Sim", cls, RACE, hp, creature, level, None, player_level=level,
        equipment_configuration=equipment,
        active_art_ids=(FIRST_CLASS_ART_IDS[cls],),
    )
    potions = POTIONS
    n = 0
    while not combat.result and n < MAX_ACTIONS:
        n += 1
        player = combat.fighters["player"]
        allowed = allowed_actions(combat)
        if not allowed:
            break
        art_key = next((k for k in allowed if k not in ("attack", "defend")), None)
        if policy == "recursos":
            ratio = player.hp / player.stats.hp
            if ratio <= Decimal("0.45") and potions > 0 and consumable_available(combat):
                new = use_heal_consumable(combat)
                if new is not combat:
                    combat = new
                    potions -= 1
                    USO["pocao"] += 1
                    continue
            if art_key is not None:
                combat = act(combat, art_key, target_id="enemy")
                USO["arte"] += 1
                continue
            if ratio <= Decimal("0.30") and "defend" in allowed:
                combat = act(combat, "defend", target_id="enemy")
                USO["defender"] += 1
                continue
        combat = act(combat, "attack", target_id="enemy")
    return 1 if combat.result == "defeat" else 0


def job(args):
    cid, level, policy, runs = args
    deaths = total = 0
    for key in USO:
        USO[key] = 0
    for cls in CLASSES:
        for i in range(runs):
            try:
                deaths += fight(cid, cls, level, policy, i)
                total += 1
            except Exception as exc:  # noqa: BLE001
                return (cid, level, policy, None, repr(exc)[:200], dict(USO))
    return (cid, level, policy, deaths / total, "", dict(USO))


def main() -> None:
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    out = sys.argv[2]
    calibrate = len(sys.argv) > 3 and sys.argv[3] in ("calibra", "calibra_todas")
    jobs = []
    if calibrate:
        # Doc v0.2.0 3.3: criaturas Comuns da Regiao, forcadas ao nivel do personagem
        # (Nv.1 e 10: Terras do Ocaso; Nv.30: Nareth; Nv.60: Confins).
        import asterion.domain.road as road

        tdo = (*road.CREATURES, road.SPIDER, road.CERVO, road.GHOUL, road.MOTH, road.WIDOW)
        confins = (*road.CONFINS_CREATURES, *road.CONFINS_ESTRADAS_CREATURES,
                   *road.CONFINS_FRATURAS_CREATURES)
        pools = {1: tdo, 10: tdo, 30: road.NARETH_CREATURES, 60: confins}
        if sys.argv[3] == "calibra_todas":
            # Todas as Comuns do catalogo, no nivel forcado (sem recorte por Regiao).
            every = tuple(c for c in CREATURE_CATALOG if c.category == "common")
            pools = dict.fromkeys((1, 10, 30, 60), every)
        for level, pool in pools.items():
            for c in pool:
                if c.category == "common":
                    for policy in ("basico", "recursos"):
                        jobs.append((c.creature_id, level, policy, runs))
    elif len(sys.argv) > 4 and sys.argv[3] == "ids":
        # Mede so as criaturas pedidas (ids separados por virgula), nos niveis de
        # unlock_level e max_level de cada uma. Ex.: ... SAIDA.json ids id1,id2
        wanted = sys.argv[4].split(",")
        by_id = {c.creature_id: c for c in CREATURE_CATALOG}
        for cid in wanted:
            c = by_id[cid]
            for level in sorted({max(1, c.unlock_level), min(60, c.max_level)}):
                for policy in ("basico", "recursos"):
                    jobs.append((c.creature_id, level, policy, runs))
    else:
        for c in CREATURE_CATALOG:
            for level in sorted({max(1, c.unlock_level), min(60, c.max_level)}):
                for policy in ("basico", "recursos"):
                    jobs.append((c.creature_id, level, policy, runs))
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(job, jobs, chunksize=2))
    meta = {c.creature_id: (c.name, c.category, c.archetype) for c in CREATURE_CATALOG}
    rows = [
        {"id": r[0], "name": meta[r[0]][0], "cat": meta[r[0]][1], "arch": meta[r[0]][2],
         "level": r[1], "policy": r[2], "death": r[3], "err": r[4], "usos": r[5]}
        for r in results
    ]
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False)
    print("jobs", len(rows), "erros", sum(1 for r in rows if r["err"]))


if __name__ == "__main__":
    main()
