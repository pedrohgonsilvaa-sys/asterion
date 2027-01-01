"""Primeiros Passos: quatro coisas que ensinam a sobreviver, cada uma com uma Poção de prêmio.

Pedido do Pedro, 2027-01-01. Cada passo vale uma vez por personagem e fica gravado como ``Unlock``,
então não precisa de tabela própria.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select

from asterion.infrastructure.db.models import ConsumableStack, Unlock

UNLOCK_PREFIX = "first_step."
REWARD_ID = "consumable.heal"
STACK_LIMIT = 99


@dataclass(frozen=True, slots=True)
class FirstStep:
    key: str
    title: str
    hint: str


USE_ART, REST, EQUIP, CONTRACT = "arte", "descanso", "equipar", "contrato"
FIRST_STEPS = (
    FirstStep(USE_ART, "Vença uma luta usando uma Arte", "Arte pronta bate mais que o Ataque."),
    FirstStep(REST, "Descanse em um Braseiro", "Descansar devolve toda a vida, de graça."),
    FirstStep(EQUIP, "Equipe um item que você achou", "Veja o Inventário depois de cada luta."),
    FirstStep(CONTRACT, "Conclua um Contrato", "O registrador do refúgio guarda o Quadro."),
)
STEP_BY_KEY = {step.key: step for step in FIRST_STEPS}


async def complete_first_step(session, character, key: str) -> str | None:
    """Grava o passo e entrega o prêmio. Devolve a linha de recibo, ou None se já tinha feito."""
    step = STEP_BY_KEY[key]
    unlock_id = UNLOCK_PREFIX + key
    found = await session.scalar(
        select(Unlock.id).where(
            Unlock.character_id == character.id, Unlock.unlock_id == unlock_id
        )
    )
    if found is not None:
        return None
    session.add(Unlock(character_id=character.id, unlock_id=unlock_id))
    stack = await session.scalar(
        select(ConsumableStack)
        .where(
            ConsumableStack.character_id == character.id,
            ConsumableStack.consumable_id == REWARD_ID,
        )
        .with_for_update()
    )
    if stack is None:
        session.add(
            ConsumableStack(character_id=character.id, consumable_id=REWARD_ID, quantity=1)
        )
    else:
        stack.quantity = min(STACK_LIMIT, stack.quantity + 1)
    await session.flush()
    return f"🧭 Primeiro Passo: {step.title} · 1 Poção de Cura"


async def done_first_steps(session, character_id) -> frozenset[str]:
    rows = await session.scalars(
        select(Unlock.unlock_id).where(
            Unlock.character_id == character_id,
            Unlock.unlock_id.in_([UNLOCK_PREFIX + step.key for step in FIRST_STEPS]),
        )
    )
    return frozenset(value.removeprefix(UNLOCK_PREFIX) for value in rows)


def used_an_art(combat, fighter_key: str = "player") -> bool:
    return any(
        event.actor == fighter_key and event.action.startswith(("class_art.", "path_art."))
        for event in combat.events
    )
