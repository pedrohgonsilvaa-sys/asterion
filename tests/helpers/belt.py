"""Frascos já no cinto, para testes de luta que não tratam da montagem."""

from asterion.infrastructure.db.models import ConsumableStack

OWNED = ConsumableStack.quantity + ConsumableStack.belt_quantity


def belted(character_id, item_id: str, on_belt: int = 3, in_bag: int = 0) -> ConsumableStack:
    """O alvo da montagem é o que já está no cinto: a reposição devolve só isso."""
    return ConsumableStack(
        character_id=character_id,
        consumable_id=item_id,
        quantity=in_bag,
        belt_quantity=on_belt,
        belt_target=on_belt,
    )
