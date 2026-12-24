"""Simula progressão (dias por nível) e Coroas do Nv.1 ao 60. Sem banco.

Usa as fórmulas reais do jogo. O valor esperado de cada luta é calculado (não sorteado), por isso
o resultado é o mesmo em toda execução.

Premissas (suposições do simulador, não regras do jogo):
- ação = luta; o casual faz 15 ações e 70% delas viram luta (Desbravar);
- derrota em 15% das lutas: perde a recompensa (a luta Solo não tira XP);
- inimigo no mesmo nível do personagem;
- semana: Eventos (8% do nível), Masmorras Estáveis e missões do Ato 1 conforme o perfil;
- Feitos e primeiras vitórias do Bestiário diluídos pelos níveis da Região.

Uso:
    python scripts/sim_progressao.py [--derrota 0.15]
"""

from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from asterion.application import road as app_road  # noqa: E402
from asterion.domain import contracts_config as contracts  # noqa: E402
from asterion.domain.achievement_rewards import ACHIEVEMENT_REWARDS  # noqa: E402
from asterion.domain.dungeons import dungeon_completion_xp, dungeon_crowns  # noqa: E402
from asterion.domain.economy import ceil_crowns  # noqa: E402
from asterion.domain.equipment_modifications import enhancement_crown_cost  # noqa: E402
from asterion.domain.leveling import level_xp  # noqa: E402
from asterion.domain.npc_shop import (  # noqa: E402
    REGION_ORDER,
    material_buyback_price,
    potion_price,
    shop_equipment,
)
from asterion.domain.road import (  # noqa: E402
    RARITY_CHANCE_PERMILLE,
    creature_for,
    enemy_xp,
    scale_reward_by_rarity,
)
from asterion.domain.story import mission_rewards  # noqa: E402


@dataclass(frozen=True)
class Profile:
    name: str
    fights: float  # lutas por dia jogado
    days_per_week: int
    contracts: float  # contratos concluídos por dia jogado
    events: float  # Eventos / Flagelos / Expedição por semana
    dungeons: float  # Masmorras Estáveis por semana
    one_time: float  # fração dos Feitos e do Bestiário que o perfil conclui
    potions: int  # Poções compradas por dia


PROFILES = (
    Profile("casual", 15 * 0.70, 7, 2, 1, 0.5, 0.35, 1),
    Profile("ativo", 40, 6, 3, 3, 3, 0.6, 3),
    Profile("dedicado", 100, 7, 3, 5, 7, 0.8, 5),
)


def region_index(level: int) -> int:
    return (level - 1) // 10


def category_mix(index: int) -> dict[str, float]:
    """Média das categorias nos Locais da Região, com os pesos reais de criatura."""
    prefix = REGION_ORDER[index]
    mix: dict[str, float] = {}
    profiles = []
    for local_id, profile in app_road.HUNT_PROFILES.items():
        region = next((name for name in ("altos", "confins") if f".{name}." in local_id), None)
        region = region or local_id.split(".", 1)[0]
        if region == prefix and profile.creature_weights:
            profiles.append(profile)
    for profile in profiles:
        total = sum(weight for _, weight in profile.creature_weights)
        for creature_id, weight in profile.creature_weights:
            category = creature_for(creature_id).category
            mix[category] = mix.get(category, 0) + weight / total / len(profiles)
    if not mix:
        raise RuntimeError(f"Região sem criaturas: {prefix}")
    return mix


MIXES = tuple(category_mix(index) for index in range(6))


def rarity_average(value: int) -> float:
    return sum(
        chance / 1000 * scale_reward_by_rarity(value, None if rarity == "common" else rarity)
        for rarity, chance in RARITY_CHANCE_PERMILLE.items()
    )


def fight_xp(level: int) -> float:
    return sum(
        share * rarity_average(enemy_xp(level, category))
        for category, share in MIXES[region_index(level)].items()
    )


def one_time_xp(level: int) -> float:
    """Feitos da Região e primeiras vitórias/observações do Bestiário, por nível da Região."""
    index = region_index(level)
    references = {0: (1, 10), 1: (20,), 2: (30,), 3: (40,), 4: (50,), 5: (59,)}[index]
    feats = sum(
        reward.xp
        for reward in ACHIEVEMENT_REWARDS.values()
        if any(reward.xp == -(-size * level_xp(ref) // 100)
               for ref in references for size in (8, 15, 30))
    )
    creatures = {
        creature_id
        for local_id, profile in app_road.HUNT_PROFILES.items()
        for creature_id, _ in profile.creature_weights
        if (".altos." in local_id and index == 4)
        or (".confins." in local_id and index == 5)
        or local_id.startswith(REGION_ORDER[index] + ".")
    }
    bestiary = len(creatures) * 0.07 * level_xp(10 * index + 5)
    return (feats + bestiary) / (9 if index == 5 else 10)


def story_xp(level: int) -> int:
    """Missões do Ato 1 (Terras do Ocaso), nos níveis de referência delas."""
    return {1: mission_rewards(1, 1)[0], 7: mission_rewards(1, 2)[0],
            10: mission_rewards(1, 3)[0]}.get(level, 0)


def daily_xp(level: int, p: Profile, defeat: float) -> tuple[float, dict[str, float]]:
    """XP por dia jogado, por fonte."""
    week = p.days_per_week
    contract = contracts.contract_reward(f"R{region_index(level) + 1}", level)
    event = -(-8 * level_xp(level) // 100)
    dungeon = 0.0
    if level >= 4:
        internal = 4 * enemy_xp(level, "uncommon") + enemy_xp(level, "boss")
        dungeon = dungeon_completion_xp(level, "stable") + 0.25 * internal
    sources = {
        "lutas": p.fights * (1 - defeat) * fight_xp(level),
        "contratos": p.contracts * contract.xp,
        "eventos": p.events / week * event,
        "masmorras": p.dungeons / week * dungeon,
    }
    return sum(sources.values()), sources


def days_per_level(p: Profile, defeat: float) -> list[float]:
    """Dias de calendário gastos em cada nível (índice 0 = Nv.1 para 2)."""
    result = []
    for level in range(1, 60):
        need = level_xp(level) - story_xp(level) - p.one_time * one_time_xp(level)
        per_day, _ = daily_xp(level, p, defeat)
        result.append(max(0.0, need) / per_day * 7 / p.days_per_week)
    return result


def crowns_by_region(p: Profile, defeat: float, days: list[float]) -> list[dict[str, float]]:
    rows = []
    for index, region in enumerate(REGION_ORDER):
        levels = [n for n in range(10 * index + 1, 10 * index + 11) if n <= 59]
        income = 0.0
        played = 0.0
        material = material_buyback_price(app_road_material(index))
        for level in levels:
            stay = days[level - 1] * p.days_per_week / 7
            played += stay
            wins = p.fights * (1 - defeat)
            per_day = (
                wins * rarity_average(ceil_crowns(app_road.EXPLORATION_COMBAT_CROWNS, level))
                + wins * 1.2 * (material or 0)
                + p.contracts * contracts.contract_reward(f"R{index + 1}", level).crowns
                + p.events / p.days_per_week * ceil_crowns("0.50", level)
                + p.dungeons / p.days_per_week * dungeon_crowns(level, "stable")
                + 50 / 7  # Dádiva Diária
            )
            income += stay * per_day
        shop = shop_equipment(region)
        cheapest = {}
        for item in shop:
            cheapest[item.slot] = min(item.price, cheapest.get(item.slot, item.price))
        top = 10 * index + 10
        equipment = sum(cheapest.values())
        upgrade = sum(
            enhancement_crown_cost(top, slot, "Comum", target)
            for slot in cheapest
            for target in range(1, 6)
        )
        # Depois do +5, o resto do caminho até o +10 é o gasto opcional que absorve a sobra.
        extra = sum(
            enhancement_crown_cost(top, slot, "Comum", target)
            for slot in cheapest
            for target in range(6, 11)
        )
        training = (0, 100, 250, 500, 750, 1000)[index]  # escada de Arma adicional
        potions = played * p.potions * potion_price(region)
        spend = equipment + upgrade + training + potions
        rows.append(
            {"income": income, "potions": potions, "equipment": equipment,
             "upgrade": upgrade, "training": training, "balance": income - spend,
             "extra": extra}
        )
    return rows


def app_road_material(index: int) -> str:
    return (
        "material.tdo.ferro_de_fuligem",
        "material.vde.ferro_enredado",
        "material.nareth.bronze_de_marco",
        "material.varzeas.ferro_de_salmoura",
        "material.altos.ferro_contrapeso",
        "material.confins.ferro_baliza",
    )[index]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--derrota", type=float, default=0.15)
    args = parser.parse_args()
    print(f"Derrota: {args.derrota:.0%}")
    print("\nDias de calendário até chegar ao nível")
    print(f"{'perfil':10}{'Nv10':>7}{'Nv20':>7}{'Nv30':>7}{'Nv40':>7}{'Nv50':>7}{'Nv60':>7}"
          f"{'pior nível':>18}{'maior salto':>13}")
    results = {}
    for p in PROFILES:
        days = days_per_level(p, args.derrota)
        results[p.name] = days
        totals = [sum(days[: target - 1]) for target in (10, 20, 30, 40, 50, 60)]
        worst = max(range(59), key=days.__getitem__)
        # salto entre vizinhos depois do Nv.10 (antes disso, missões zeram níveis)
        jump = max(abs(days[i + 1] - days[i]) / max(days[i], 0.01) for i in range(10, 58))
        print(f"{p.name:10}" + "".join(f"{value:7.1f}" for value in totals)
              + f"{days[worst]:10.1f} (Nv.{worst + 1}){jump:12.0%}")

    print("\nXP por luta (média) e parte de cada fonte no XP diário do perfil ativo")
    for level in (1, 5, 10, 20, 30, 40, 50, 59):
        total, sources = daily_xp(level, PROFILES[1], args.derrota)
        shares = "  ".join(f"{name} {value / total:.0%}" for name, value in sources.items())
        print(f"Nv.{level:<3} luta {fight_xp(level):5.1f} XP  dia {total:6.0f} XP  {shares}")

    print("\nCoroas por Região (perfil ativo e casual)")
    for p in PROFILES[:2]:
        print(f"-- {p.name}")
        print(f"{'Região':9}{'renda':>8}{'Poções':>8}{'equip.':>8}{'+5':>7}{'armas':>7}{'saldo':>8}{'+6a10':>8}")
        for region, row in zip(REGION_ORDER, crowns_by_region(p, args.derrota, results[p.name]),
                               strict=True):
            print(f"{region:9}" + f"{row['income']:8.0f}{row['potions']:8.0f}"
                  f"{row['equipment']:8.0f}{row['upgrade']:7.0f}{row['training']:7.0f}"
                  f"{row['balance']:8.0f}{row['extra']:8.0f}")


if __name__ == "__main__":
    main()
