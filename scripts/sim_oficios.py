"""Tempo até o Ofício 30 (Principal), por perfil de jogador. Sem banco e sem sorteio.

Junta o ritmo de nível de ``sim_progressao.py`` com o que cai nas lutas. A cada dia o jogador
gasta no Ofício uma parte dos materiais e das Coroas, sempre na receita que dá mais PXP.

Premissas (suposições do simulador, não regras do jogo):
- perfis, derrotas e Coroas do dia iguais aos de ``sim_progressao.py``;
- material básico: 1,2 por vitória, mais 8 por Masmorra; Catalisador e Pó pelas chances reais;
- o jogador caça na Região, até a do próprio nível, que rende mais PXP naquele dia;
- o componente pedido do Ofício 18 em diante vem de troca: custa os materiais de fabricar um;
- receitas especiais, de Flagelo e de Mestria não entram; nada é vendido nem comprado.

Uso:
    python scripts/sim_oficios.py
"""

from __future__ import annotations

from functools import cache

from sim_progressao import (
    MIXES,
    PROFILES,
    days_per_level,
    rarity_average,
)

from asterion.application import road as app_road
from asterion.domain.dungeons import DUNGEON_RULES, dungeon_crowns
from asterion.domain.economy import ceil_crowns
from asterion.domain.professions import (
    COMPONENT_NAMES,
    PROFESSION_BY_ID,
    RECIPE_DEFINITIONS,
    RECIPES_BY_PROFESSION,
    apply_profession_pxp,
    is_mastery,
    recipe_crown_cost,
    recipe_materials,
    recipe_pxp,
)

DEFEAT = 0.15
MILESTONES = (12, 18, 22, 28, 30)


def kind(material_id: str) -> str | None:
    if "catalisador" in material_id:
        return "catalyst"
    if "fragmento_aprimoramento" in material_id:
        return "powder"
    return None if ".core." in material_id or "nucleo" in material_id else "basic"


@cache
def component_cost(material_id: str, grade: int) -> tuple:
    recipe = next(
        r for r in RECIPE_DEFINITIONS if r.output_id == material_id and r.grade == grade
    )
    return cost(recipe, 10 * grade)


@cache
def cost(recipe, item_level: int) -> tuple | None:
    """``(básicos, Catalisadores, Pós, Coroas)``; ``None`` se pede algo que não cai em luta."""
    fee = recipe_crown_cost(recipe, item_level)
    total = {"basic": 0, "catalyst": 0, "powder": 0, "crowns": fee}
    for row in recipe_materials(recipe, item_level):
        if row.material_id in COMPONENT_NAMES:
            part = component_cost(row.material_id, recipe.grade)
            for name, value in zip(total, part, strict=True):
                total[name] += value * row.quantity
            continue
        name = kind(row.material_id)
        if name is None:
            return None
        total[name] += row.quantity
    return tuple(total.values())


@cache
def income(level: int, profile) -> tuple:
    index = min(5, (level - 1) // 10)
    wins = profile.fights * (1 - DEFEAT)
    mix = MIXES[index]
    elite, uncommon = mix.get("elite", 0), mix.get("uncommon", 0)
    dungeons = profile.dungeons / profile.days_per_week
    crowns = (
        wins * rarity_average(ceil_crowns(app_road.EXPLORATION_COMBAT_CROWNS, level))
        + dungeons * dungeon_crowns(level)
    )
    return (
        wins * 1.2 + dungeons * DUNGEON_RULES.basic_materials,
        wins * elite + dungeons * DUNGEON_RULES.catalysts,
        wins * (0.40 * elite + 0.05 * uncommon) + dungeons * DUNGEON_RULES.fragments,
        crowns,
    )


def best_pxp(profession: str, level: int, character: int, profile, share: float) -> float:
    """PXP de um dia na melhor receita, limitado pelo recurso que acabar primeiro."""
    best = 0.0
    for grade in range(1, min(6, (character - 1) // 10 + 1) + 1):
        item_level = min(character, 10 * grade)
        budget = [value * share for value in income(item_level, profile)]
        for recipe in RECIPES_BY_PROFESSION[profession]:
            if (
                not recipe.creation_enabled or recipe.grade != grade or recipe.unlock_id
                or recipe.required_level > level or is_mastery(recipe)
            ):
                continue
            price = cost(recipe, item_level)
            if price is None:
                continue
            crafts = min(have / need for have, need in zip(budget, price, strict=True) if need)
            best = max(best, crafts * recipe_pxp(recipe.required_level, level, recipe.grade))
    return best


def simulate(profession: str, profile, share: float) -> dict[int, tuple[int, int]]:
    """``{nível do Ofício: (dia, nível do personagem)}`` com ``share`` do que o dia rende."""
    pace = days_per_level(profile, DEFEAT)
    ends, total = [], 0.0
    for days in pace:
        total += days
        ends.append(total)
    level, pxp, reached = 1, 0, {}
    spare, played = 0.0, 0.0
    for day in range(1, 2001):
        character = 1 + sum(end <= day for end in ends)
        played += profile.days_per_week / 7
        if played < 1:
            continue
        played -= 1
        spare += best_pxp(profession, level, character, profile, share)
        gained, spare = int(spare), spare - int(spare)
        level, pxp = apply_profession_pxp(level, pxp, gained, 30)
        for mark in MILESTONES:
            if level >= mark:
                reached.setdefault(mark, (day, character))
        if level == 30:
            break
    return reached


def main() -> None:
    for profile in PROFILES:
        days = days_per_level(profile, DEFEAT)
        print(f"\n{profile.name}: Nv.51 no dia {sum(days[:50]):.0f}, Nv.60 no dia {sum(days):.0f}")
        for share in (0.5, 0.25):
            print(f"  {share:.0%} dos materiais e das Coroas do dia no Ofício")
            for profession in PROFESSION_BY_ID:
                marks = simulate(profession, profile, share)
                row = "  ".join(
                    f"{mark}: dia {marks[mark][0]:>3} (Nv.{marks[mark][1]})"
                    if mark in marks else f"{mark}: mais de 2000 dias"
                    for mark in MILESTONES
                )
                print(f"    {PROFESSION_BY_ID[profession].name:<11} {row}")


if __name__ == "__main__":
    main()
