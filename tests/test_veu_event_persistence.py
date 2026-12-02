"""PostgreSQL persistence of A Ruptura do Véu (Etapa 3): schema, constraints, migration."""

from __future__ import annotations

import os
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

import pytest
import pytest_asyncio
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from alembic import command
from asterion.infrastructure.db.models import (
    Account,
    Character,
    VeuEventParticipant,
)

SLOT = datetime(2026, 11, 24, 15, 0, tzinfo=UTC)  # terça 12:00 em São Paulo
OTHER_SLOT = datetime(2026, 11, 24, 23, 0, tzinfo=UTC)  # terça 20:00
A, B = 880001, 880002
VEU_TABLES = {
    "veu_event_occurrences",
    "veu_event_phase_snapshots",
    "veu_event_nuclei",
    "veu_event_participants",
    "veu_event_rounds",
    "veu_event_actions",
    "veu_event_enemy_decisions",
}








def _participant(occurrence_id: UUID, character_id: UUID, **override) -> VeuEventParticipant:
    values = {
        "occurrence_id": occurrence_id,
        "character_id": character_id,
        "joined_at": SLOT,
        "voluntary_exit": False,
        "afk_streak": 0,
        "significant_actions": 0,
        "major_contributions": 0,
        "phases": [],
    }
    values.update(override)
    return VeuEventParticipant(**values)




async def _characters(database) -> tuple[UUID, UUID]:
    async with database[1].begin() as session:
        for actor, name in ((A, "Alfa"), (B, "Beta")):
            session.add(Account(telegram_id=actor))
            session.add(
                Character(
                    telegram_id=actor,
                    server_id="ocaso",
                    name=name,
                    race="remanescente",
                    character_class="sentinela",
                    stage="menu",
                    ruleset_version="tdo-1.0.15",
                    level=30,
                    hp=Decimal("50"),
                    max_hp=Decimal("500"),
                    vigor=100,
                    max_vigor=100,
                )
            )
    async with database[1]() as session:
        rows = (
            await session.scalars(select(Character).order_by(Character.telegram_id))
        ).all()
        return rows[0].id, rows[1].id




async def _rejected(database, *rows) -> None:
    with pytest.raises(IntegrityError):
        async with database[1].begin() as session:
            session.add_all(rows)


# ------------------------------------------------------------------ ocorrência












# ------------------------------------------------------------ N global por fase






# ------------------------------------------------------------------- Núcleos










# --------------------------------------------------------------------- rodadas












# ----------------------------------------------------------------------- ações








# ------------------------------------------------------------------- decisões




# ---------------------------------------------------------------- participação


















# ------------------------------------------------------------------- migration


def _config(connection=None) -> Config:
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    if connection is not None:
        config.attributes["connection"] = connection
    return config


def test_alembic_has_a_single_head_and_it_chains_the_veu_migrations():
    script = ScriptDirectory.from_config(_config())
    # O Despertar dos Flagelos (0060) e o Título persistido (0061) entraram depois do Véu:
    # a cabeça única continua encadeando as migrations do Véu.
    assert script.get_heads() == ["20261130_0069"]
    assert script.get_revision("20261130_0069").down_revision == "20261130_0068"
    assert script.get_revision("20261130_0068").down_revision == "20261130_0067"
    assert script.get_revision("20261130_0067").down_revision == "20261129_0067"
    assert script.get_revision("20261129_0067").down_revision == "20261129_0066"
    assert script.get_revision("20261129_0066").down_revision == "20261128_0065"
    assert script.get_revision("20261128_0065").down_revision == "20261128_0064"
    assert script.get_revision("20261128_0064").down_revision == "20261126_0063"
    assert script.get_revision("20261126_0063").down_revision == "20261126_0062"
    assert script.get_revision("20261126_0062").down_revision == "20261126_0061"
    assert script.get_revision("20261126_0061").down_revision == "20261125_0060"
    assert script.get_revision("20261125_0060").down_revision == "20261123_0059"
    assert script.get_revision("20261123_0059").down_revision == "20261123_0058"
    assert script.get_revision("20261123_0058").down_revision == "20261123_0057"
    assert script.get_revision("20261122_0056").down_revision == "20261120_0055"


@pytest_asyncio.fixture
async def raw_schema():
    url = os.environ.get("ASTERION_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set ASTERION_TEST_DATABASE_URL to run real PostgreSQL migration tests")
    schema = "test_veu_" + uuid4().hex
    admin = create_async_engine(url)
    async with admin.begin() as connection:
        await connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    engine = create_async_engine(url, connect_args={"server_settings": {"search_path": schema}})
    try:
        yield engine, async_sessionmaker(engine, expire_on_commit=False)
    finally:
        await engine.dispose()
        async with admin.begin() as connection:
            await connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        await admin.dispose()


async def _veu_tables(connection) -> set[str]:
    rows = await connection.execute(text(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = current_schema() AND table_name LIKE 'veu\\_%'"))
    return {row[0] for row in rows}


@pytest.mark.asyncio
async def test_migration_upgrades_downgrades_and_upgrades_again(raw_schema):
    engine, _ = raw_schema
    async with engine.begin() as connection:
        await connection.run_sync(lambda c: command.upgrade(_config(c), "20261120_0055"))
        assert await _veu_tables(connection) == set()
        await connection.run_sync(lambda c: command.upgrade(_config(c), "head"))
        assert await _veu_tables(connection) == VEU_TABLES
        regional = await connection.scalar(text(
            "SELECT count(*) FROM information_schema.tables WHERE table_schema = "
            "current_schema() AND table_name IN ('world_event_occurrences',"
            "'world_event_participations')"))
        assert regional == 2  # o modelo regional antigo segue intacto
        await connection.run_sync(lambda c: command.downgrade(_config(c), "20261120_0055"))
        assert await _veu_tables(connection) == set()
        await connection.run_sync(lambda c: command.upgrade(_config(c), "head"))
        assert await _veu_tables(connection) == VEU_TABLES


@pytest.mark.asyncio
async def test_models_and_migration_agree(raw_schema):
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext

    from asterion.infrastructure.db.base import Base

    engine, _ = raw_schema
    async with engine.begin() as connection:
        await connection.run_sync(lambda c: command.upgrade(_config(c), "head"))

        def diff(sync_connection):
            context = MigrationContext.configure(sync_connection, opts={"compare_type": True})
            return [
                d for d in compare_metadata(context, Base.metadata)
                if "veu_event" in repr(d)
            ]

        assert await connection.run_sync(diff) == []
