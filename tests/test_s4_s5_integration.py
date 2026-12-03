from copy import deepcopy
from decimal import Decimal

from asterion.infrastructure.db.models import (
    WorldState,
)


def _terminal(result: str):
    def finish(combat, action, *, effect_id: str | None = None, **_kwargs):
        assert effect_id is None
        updated = deepcopy(combat)
        updated.version += 1
        updated.result = result
        if result == "defeat":
            updated.fighters["player"].hp = Decimal(0)
        return updated

    return finish




async def _set_location(sessions, character_id, location: str):
    async with sessions.begin() as session:
        world = await session.get(WorldState, character_id)
        assert world is not None
        world.region = "Terras do Ocaso"
        world.location = location






















