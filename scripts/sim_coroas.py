"""Simula a carteira de Coroas do Nv.1 ao 60, luta a luta, com sorteio. Sem banco.

Diferente de ``sim_progressao.py`` (que so faz a conta media), aqui cada jogador tem uma carteira:
ganha por luta, vende material, compra Pocao quando falta, compra o equipamento da Regiao e
aprimora ate +5; so depois gasta com +6 a +10. As Pocoes por luta vem de lutas reais do motor.

Premissas do simulador (nao sao regras do jogo): perfis e dias por nivel de ``sim_progressao``;
1,2 material por vitoria, vendido na loja; Pocao da Regiao, ate o limite diario da
loja; peca Comum mais barata de cada tipo.

Uso: python scripts/sim_coroas.py JOGADORES [--derrota 0.15] [--semente b]
     [--limite 8] [--queda 2]
"""

from __future__ import annotations

import argparse
import random
from functools import cache
from statistics import mean, quantiles

import sim_desbravar as sd
from sim_jogador_real import loadout, pick_arts, start
from sim_progressao import MIXES, PROFILES, app_road, app_road_material, days_per_level

from asterion.domain import contracts_config as contracts
from asterion.domain.balance import POTION_DROP_CHANCE
from asterion.domain.consumables import ConsumableFamily
from asterion.domain.dungeons import dungeon_crowns
from asterion.domain.economy import ceil_crowns
from asterion.domain.equipment_modifications import enhancement_crown_cost
from asterion.domain.npc_shop import (
    DAILY_PURCHASE_LIMITS,
    REGION_ORDER,
    material_buyback_price,
    potion_price,
    shop_equipment,
)
from asterion.domain.paths import PATH_CLASS
from asterion.domain.road import RARITY_CHANCE_PERMILLE, scale_reward_by_rarity

POTION_STOCK = 6  # quantas o jogador tenta manter
TRAINING = (0, 100, 250, 500, 750, 1000)


@cache
def potions_per_fight(index: int) -> float:
    """Pocoes gastas por luta no Desbravar, com o jogador "normal", no meio da Regiao."""
    level, used = 10 * index + 6, []
    for path in tuple(PATH_CLASS)[::2]:
        equipment = loadout(path, level)
        arts = pick_arts(path, level, equipment, "normal")
        for number in range(10):
            combat, creature = start(path, level, equipment, arts, f"coroas:{path}:{number}")
            end, _ = sd.play(combat, "normal", sd.potions_for(creature.category))
            used.append(end.consumable_uses)
    return mean(used)


@cache
def plan(index: int):
    """(necessario, opcional): listas de precos, na ordem de compra."""
    cheapest: dict[str, int] = {}
    for item in shop_equipment(REGION_ORDER[index]):
        cheapest[item.slot] = min(item.price, cheapest.get(item.slot, item.price))
    top = 10 * index + 10
    needed = [("equipamento", price) for price in sorted(cheapest.values())]
    if TRAINING[index]:
        needed.append(("treino", TRAINING[index]))
    needed += [
        ("ate +5", enhancement_crown_cost(top, slot, "Comum", target))
        for target in range(1, 6) for slot in cheapest
    ]
    extra = [
        ("+6 a +10", enhancement_crown_cost(top, slot, "Comum", target))
        for target in range(6, 11) for slot in cheapest
    ]
    return tuple(needed), tuple(extra)


def rarity_of(dice) -> str | None:
    roll = dice.randrange(1000)
    for rarity, chance in RARITY_CHANCE_PERMILLE.items():
        roll -= chance
        if roll < 0:
            return None if rarity == "common" else rarity
    return None


def live(profile, days, defeat: float, seed: str, limit: int, drop: float):
    """Uma vida inteira. Devolve, por Regiao, renda, gastos, falta de Pocao e saldo."""
    dice, wallet, potions, regions = random.Random(seed), 0.0, 3, []
    bought = today = 0
    for index in range(6):
        row = dict.fromkeys(
            ("renda", "pocoes", "equipamento", "treino", "ate +5", "+6 a +10"), 0.0)
        needed, extra = (list(part) for part in plan(index))
        total_needed = len(needed)
        price, use = potion_price(REGION_ORDER[index]), potions_per_fight(index)
        material = material_buyback_price(app_road_material(index)) or 0
        categories, weights = zip(*MIXES[index].items(), strict=True)
        fights = dry = 0
        done_at = None
        levels = [n for n in range(10 * index + 1, 10 * index + 11) if n <= 59]
        for place, level in enumerate(levels):
            coin = ceil_crowns(app_road.EXPLORATION_COMBAT_CROWNS, level)
            played = days[level - 1] * profile.days_per_week / 7
            quota = played * profile.fights
            count = int(quota) + (dice.random() < quota % 1)
            for _ in range(count):
                fights += 1
                today += 1
                if today > profile.fights:  # outro dia: a loja repoe o estoque
                    today, bought = 1, 0
                wants = int(use) + (dice.random() < use % 1)
                dry += wants > potions
                potions -= min(potions, wants)
                gain = 0.0
                if dice.random() >= defeat:
                    category = dice.choices(categories, weights)[0]
                    gain += scale_reward_by_rarity(coin, rarity_of(dice))
                    gain += material * (1 + (dice.random() < 0.2))
                    potions += dice.random() * 100 < drop * POTION_DROP_CHANCE[category]
                # Contratos, Eventos, Masmorras e Dadiva Diaria, espalhados pelas lutas.
                share = 1 / profile.fights
                gain += share * (
                    profile.contracts * contracts.contract_reward(f"R{index + 1}", level).crowns
                    + profile.events / profile.days_per_week * ceil_crowns("0.50", level)
                    + profile.dungeons / profile.days_per_week * dungeon_crowns(level, "stable")
                    + 50 / 7
                )
                wallet += gain
                row["renda"] += gain
                while potions < POTION_STOCK and bought < limit and wallet >= price:
                    wallet -= price
                    bought += 1
                    potions += 1
                    row["pocoes"] += price
                queue = needed or extra
                while queue and wallet - POTION_STOCK * price >= queue[0][1]:
                    name, cost = queue.pop(0)
                    wallet -= cost
                    row[name] += cost
                    queue = needed or extra
                if not needed and done_at is None:
                    done_at = place + 1
        row |= {
            "saldo": wallet, "sem pocao": 100 * dry / max(1, fights),
            "pronto": 100 * (1 - len(needed) / total_needed),
            "nivel pronto": done_at or 11, "lutas": fights,
        }
        regions.append(row)
    return regions


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("jogadores", type=int)
    parser.add_argument("--derrota", type=float, default=0.15)
    parser.add_argument("--semente", default="a")
    parser.add_argument("--limite", type=int, help="Pocoes por dia na loja",
                        default=DAILY_PURCHASE_LIMITS[ConsumableFamily.HEALING])
    parser.add_argument("--queda", type=float, default=1, help="multiplica a chance de cair Pocao")
    args = parser.parse_args()
    print("Pocoes por luta (motor, jogador normal): "
          + " ".join(f"{potions_per_fight(index):.2f}" for index in range(6)))
    for profile in PROFILES:
        days = days_per_level(profile, args.derrota)
        lives = [
            live(profile, days, args.derrota, f"{args.semente}:{profile.name}:{number}",
                 args.limite, args.queda)
            for number in range(args.jogadores)
        ]
        print(f"\n-- {profile.name} (n={args.jogadores})\n{'Regiao':9}{'lutas':>7}{'renda':>8}"
              f"{'Pocoes':>8}{'equip.':>8}{'treino':>7}{'+5':>7}{'+6a10':>8}"
              f"{'saldo (10% a 90%)':>20}{'sem Pocao':>10}{'pronto':>8}")
        for index, region in enumerate(REGION_ORDER):
            rows = [life[index] for life in lives]
            avg = {key: mean(row[key] for row in rows) for key in rows[0]}
            low, *_, high = quantiles([row["saldo"] for row in rows], n=10)
            print(f"{region:9}{avg['lutas']:7.0f}{avg['renda']:8.0f}{avg['pocoes']:8.0f}"
                  f"{avg['equipamento']:8.0f}{avg['treino']:7.0f}{avg['ate +5']:7.0f}"
                  f"{avg['+6 a +10']:8.0f}{avg['saldo']:8.0f} ({low:.0f} a {high:.0f})"
                  f"{avg['sem pocao']:9.0f}%{avg['pronto']:7.0f}%")


if __name__ == "__main__":
    main()
