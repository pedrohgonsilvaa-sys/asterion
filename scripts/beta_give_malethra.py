"""Dá encantamentos, receitas especiais e Coroas à personagem Malethra (SÓ NO BETA).

Uso (no servidor do beta, dentro da pasta do projeto):
    python scripts/beta_give_malethra.py            # só mostra o que faria (nada é gravado)
    python scripts/beta_give_malethra.py --confirm  # grava

Só soma itens e Coroas; não apaga nada. Pode rodar de novo sem duplicar os itens
(ele completa até a quantidade combinada).
"""

from __future__ import annotations

import argparse
import asyncio
import sys

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from asterion.config import get_settings
from asterion.domain.equipment_modifications import (
    ENCHANTMENT_FAMILIES,
    enchantment_potency_for,
)
from asterion.domain.recipe_items import _by_unlock, recipe_item_payload
from asterion.infrastructure.db.models import Character, RuneStack

NAME = "Malethra"
ENCHANTMENT_QUANTITY = 3
CROWNS_TARGET = 10_000_000
ENCHANTMENT_RARITIES = ("Raro", "Épico", "Lendário")
GRADES = range(1, 7)


def wanted() -> list[tuple[str, str, int, str, int]]:
    """(família, raridade, grau, potência, quantidade) de cada pilha desejada."""
    stacks = []
    for family in ENCHANTMENT_FAMILIES:
        for rarity in ENCHANTMENT_RARITIES:
            for grade in GRADES:
                potency = enchantment_potency_for(family, rarity, grade)
                stacks.append((family, rarity, grade, potency, ENCHANTMENT_QUANTITY))
    for unlock_id in _by_unlock():
        payload = recipe_item_payload(unlock_id)
        stacks.append((payload["family"], payload["rarity"], payload["grade"], "-", 1))
    return stacks


async def main(confirm: bool) -> int:
    settings = get_settings()
    engine = create_async_engine(settings.database_url)
    try:
        return await run(async_sessionmaker(engine, expire_on_commit=False), confirm)
    finally:
        await engine.dispose()


async def run(sessions, confirm: bool) -> int:
    async with sessions.begin() as session:
        rows = (
            await session.scalars(
                select(Character).where(func.lower(Character.name) == NAME.lower())
            )
        ).all()
        if len(rows) != 1:
            print(f"Achei {len(rows)} personagens chamados {NAME}. Esperava exatamente 1. Parei.")
            return 1
        character = rows[0]
        added_items = 0
        for family, rarity, grade, potency, quantity in wanted():
            stack = await session.scalar(
                select(RuneStack).where(
                    RuneStack.character_id == character.id,
                    RuneStack.family == family,
                    RuneStack.rarity == rarity,
                    RuneStack.grade == grade,
                    RuneStack.bound.is_(False),
                )
            )
            if stack is None:
                session.add(
                    RuneStack(
                        character_id=character.id,
                        family=family,
                        rarity=rarity,
                        grade=grade,
                        potency=potency,
                        quantity=quantity,
                        bound=False,
                    )
                )
                added_items += quantity
            elif stack.quantity < quantity:
                added_items += quantity - stack.quantity
                stack.quantity = quantity
        added_crowns = max(0, CROWNS_TARGET - int(character.crowns))
        character.crowns = int(character.crowns) + added_crowns
        print(f"Personagem: {character.name} (servidor {character.server_id})")
        print(f"Itens a somar: {added_items} | Coroas a somar: {added_crowns}")
        if not confirm:
            print("Teste apenas: nada foi gravado. Rode com --confirm para gravar.")
            await session.rollback()
        else:
            print("Gravado.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirm", action="store_true")
    sys.exit(asyncio.run(main(parser.parse_args().confirm)))
