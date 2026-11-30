import pytest
from alembic.config import Config
from sqlalchemy import select, text

from alembic import command
from asterion.infrastructure.db.models import Character
from tests.test_road_integration import _seed_road


@pytest.mark.asyncio
async def test_0021_upgrade_preserves_existing_vigor_and_backfills_anchor(database):
    actor = 772806
    _actor, _service = await _seed_road(database, actor=actor, vigor=24)
    engine, sessions = database

    async with engine.begin() as connection:
        def downgrade(sync_connection):
            config = Config("alembic.ini")
            config.attributes["connection"] = sync_connection
            command.downgrade(config, "20261003_0020")

        await connection.run_sync(downgrade)

    async with engine.connect() as connection:
        existing_vigor = await connection.scalar(
            text("SELECT vigor FROM characters WHERE telegram_id = :actor"),
            {"actor": actor},
        )
        assert existing_vigor == 24

    async with engine.begin() as connection:
        def upgrade(sync_connection):
            config = Config("alembic.ini")
            config.attributes["connection"] = sync_connection
            command.upgrade(config, "head")

        await connection.run_sync(upgrade)

    async with sessions() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == actor)
        )
        assert character is not None
        assert character.vigor == 24
        assert character.vigor_regen_at is not None
        assert character.vigor_regen_at.tzinfo is not None

def _run_alembic(sync_connection, action, revision):
    config = Config("alembic.ini")
    config.attributes["connection"] = sync_connection
    getattr(command, action)(config, revision)


@pytest.mark.asyncio
async def test_0067_recalculates_max_vigor_per_class_and_level(database):
    nv1, nv60 = 772901, 772902
    await _seed_road(database, actor=nv1, vigor=100)
    await _seed_road(database, actor=nv60, vigor=60)
    engine, sessions = database

    async with engine.begin() as connection:
        await connection.run_sync(_run_alembic, "downgrade", "20261129_0066")
        await connection.execute(
            text(
                "UPDATE characters SET character_class = 'tecelao', level = 60 "
                "WHERE telegram_id = :actor"
            ),
            {"actor": nv60},
        )
        assert await connection.scalar(
            text("SELECT max_vigor FROM characters WHERE telegram_id = :a"), {"a": nv1}
        ) == 100
        await connection.run_sync(_run_alembic, "upgrade", "head")

    async with sessions() as session:
        low = await session.scalar(select(Character).where(Character.telegram_id == nv1))
        high = await session.scalar(select(Character).where(Character.telegram_id == nv60))
    # Sentinela Nv.1: 35. Vigor 100 é reduzido ao novo máximo.
    assert (low.max_vigor, low.vigor) == (35, 35)
    # Tecelão Nv.60: 121. Vigor 60 já cabia e é preservado.
    assert (high.max_vigor, high.vigor) == (121, 60)


@pytest.mark.asyncio
async def test_0067_check_allows_variable_max_but_not_overflow(database):
    from sqlalchemy.exc import IntegrityError

    await _seed_road(database, actor=772903, vigor=10)
    engine, _ = database
    async with engine.begin() as connection:
        await connection.execute(
            text("UPDATE characters SET max_vigor = 140, vigor = 140 WHERE telegram_id = 772903")
        )
    with pytest.raises(IntegrityError):
        async with engine.begin() as connection:
            await connection.execute(
                text("UPDATE characters SET vigor = 141 WHERE telegram_id = 772903")
            )
    with pytest.raises(IntegrityError):
        async with engine.begin() as connection:
            await connection.execute(
                text("UPDATE characters SET max_vigor = 0, vigor = 0 WHERE telegram_id = 772903")
            )
