import sys
from pathlib import Path

import pytest
from sqlalchemy import func, select, update

from asterion.infrastructure.db.models import Character, RuneStack
from tests.test_road_integration import _seed_road

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import beta_give_malethra as give  # noqa: E402


@pytest.mark.asyncio
async def test_script_is_dry_run_by_default_then_gives_items_and_crowns_once(database):
    actor, _ = await _seed_road(database, 773099)
    sessions = database[1]
    async with sessions.begin() as session:
        await session.execute(
            update(Character)
            .where(Character.telegram_id == actor)
            .values(name="Malethra", crowns=5)
        )

    assert await give.run(sessions, False) == 0
    async with sessions() as session:
        assert await session.scalar(select(func.count(RuneStack.id))) == 0

    assert await give.run(sessions, True) == 0
    assert await give.run(sessions, True) == 0
    async with sessions() as session:
        total = await session.scalar(select(func.sum(RuneStack.quantity)))
        crowns = await session.scalar(
            select(Character.crowns).where(Character.telegram_id == actor)
        )
    assert total == sum(q for *_, q in give.wanted())
    assert crowns == give.CROWNS_TARGET
