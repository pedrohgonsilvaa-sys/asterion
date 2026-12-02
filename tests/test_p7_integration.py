# ruff: noqa: E501,I001,F401
from copy import deepcopy
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from asterion.infrastructure.db.models import (
    Achievement,
    BestiaryEntry,
    Brazier,
    Character,
    CodexEntry,
    LocationDiscovery,
    Quest,
    RewardComponent,
    RewardEvent,
    Unlock,
    WorldState,
)


def _terminal(result: str):
    def finish(combat, action, **kwargs):
        updated = deepcopy(combat)
        updated.version += 1
        updated.result = result
        if result == "defeat":
            player = next(
                fighter
                for fighter in updated.fighters.values()
                if (fighter.side or ("player" if fighter.id == "player" else "enemy")) == "player"
            )
            player.hp = Decimal(0)
        return updated

    return finish










