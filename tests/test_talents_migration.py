import os
from uuid import uuid4

import pytest
import pytest_asyncio
from alembic.config import Config
from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import Session

from alembic import command
from asterion.application.belt import _first_fill
from asterion.application.talents import TalentMutationCode, TalentMutationRejected, TalentService
from asterion.infrastructure.db.models import (
    CharacterDoctrine,
    CombatRecord,
    Encounter,
    GameActivity,
)


def _migrate(connection, revision: str, direction: str = "upgrade") -> None:
    config = Config("alembic.ini")
    config.attributes["connection"] = connection
    getattr(command, direction)(config, revision)


async def _insert_character_before_legacy(
    engine,
    *,
    actor: int,
    character_id,
    name: str,
    character_class: str,
    level: int,
    selected_path: str | None = None,
) -> None:
    """Seed a character at a historical revision that predates legacy_level."""
    async with engine.begin() as connection:
        await connection.execute(
            text("INSERT INTO accounts (telegram_id) VALUES (:actor)"),
            {"actor": actor},
        )
        await connection.execute(
            text(
                "INSERT INTO characters (id, telegram_id, server_id, name, race, "
                "character_class, selected_path, stage, ruleset_version, level, xp, "
                "hp, max_hp) VALUES (:id, :actor, 'ocaso', :name, 'remanescente', "
                ":character_class, :selected_path, 'menu:ready', 'test', :level, "
                "0, 1000, 1000)"
            ),
            {
                "id": character_id,
                "actor": actor,
                "name": name,
                "character_class": character_class,
                "selected_path": selected_path,
                "level": level,
            },
        )


@pytest.fixture(autouse=True)
def _schema_without_belt():
    """Estes testes gravam em esquemas antigos, sem as colunas que a primeira montagem lê."""
    event.remove(Session, "after_flush_postexec", _first_fill)
    yield
    event.listen(Session, "after_flush_postexec", _first_fill)


@pytest_asyncio.fixture
async def schema_at_0014():
    url = os.environ.get("ASTERION_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set ASTERION_TEST_DATABASE_URL to run PostgreSQL migration tests")
    schema = "test_talents_" + uuid4().hex
    admin = create_async_engine(url)
    async with admin.begin() as connection:
        await connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    engine = create_async_engine(url, connect_args={"server_settings": {"search_path": schema}})
    try:
        async with engine.begin() as connection:
            await connection.run_sync(lambda sync: _migrate(sync, "20260930_0014"))
        yield engine
    finally:
        await engine.dispose()
        async with admin.begin() as connection:
            await connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        await admin.dispose()


@pytest.mark.asyncio
async def test_0015_talent_choices_upgrade_legacy_defaults_and_safe_downgrade(schema_at_0014):
    engine = schema_at_0014
    actor = 772199
    character_id = uuid4()
    async with engine.begin() as connection:
        assert (
            await connection.scalar(
                text("SELECT to_regclass('character_talent_choices') IS NOT NULL")
            )
            is False
        )
        await connection.execute(
            text("INSERT INTO accounts (telegram_id) VALUES (:actor)"), {"actor": actor}
        )
        await connection.execute(
            text(
                "INSERT INTO characters (id, telegram_id, server_id, name, race, "
                "character_class, stage, ruleset_version, level, xp, hp, max_hp, vigor, "
                "max_vigor, crowns, combat_configuration_version) VALUES (:id, :actor, "
                "'ocaso', 'Existing', 'remanescente', 'sentinela', 'menu:ready', 'test', "
                "10, 0, 1000, 1000, 71, 100, 0, 0)"
            ),
            {"id": character_id, "actor": actor},
        )
        await connection.run_sync(lambda sync: _migrate(sync, "20260930_0015"))
        assert await connection.scalar(text("SELECT version_num FROM alembic_version")) == (
            "20260930_0015"
        )
        assert (
            await connection.scalar(
                text(
                    "SELECT count(*) FROM character_talent_choices WHERE character_id=:character_id"
                ),
                {"character_id": character_id},
            )
            == 0
        )
        await connection.execute(
            text(
                "INSERT INTO character_talent_choices (character_id, point_slot, talent_id) "
                "VALUES (:character_id, 1, 'talent.sentinela.aco_desperto')"
            ),
            {"character_id": character_id},
        )

    with pytest.raises(RuntimeError, match="Cannot downgrade while characters have Talent choices"):
        async with engine.begin() as connection:
            await connection.run_sync(
                lambda sync: _migrate(sync, "20260930_0014", direction="downgrade")
            )

    async with engine.begin() as connection:
        await connection.execute(
            text("DELETE FROM character_talent_choices WHERE character_id=:character_id"),
            {"character_id": character_id},
        )
        await connection.run_sync(
            lambda sync: _migrate(sync, "20260930_0014", direction="downgrade")
        )
        assert await connection.scalar(text("SELECT version_num FROM alembic_version")) == (
            "20260930_0014"
        )
        assert (
            await connection.scalar(
                text("SELECT to_regclass('character_talent_choices') IS NOT NULL")
            )
            is False
        )
        await connection.run_sync(lambda sync: _migrate(sync, "20260930_0015"))
        assert await connection.scalar(text("SELECT version_num FROM alembic_version")) == (
            "20260930_0015"
        )


@pytest.mark.asyncio
async def test_0028_quarantines_pre_release_nv35_rows_and_frozen_talent_ids(database):
    engine, sessions = database
    async with engine.begin() as connection:
        await connection.run_sync(
            lambda sync: _migrate(sync, "20261010_0027", direction="downgrade")
        )

    character_id = uuid4()
    activity_id = uuid4()
    encounter_id = uuid4()
    actor = 772298
    lower_id = "talent.sentinela.aco_desperto"
    closed_id = "talent.sentinela.olho_de_combate"
    await _insert_character_before_legacy(
        engine,
        actor=actor,
        character_id=character_id,
        name="Clegacy",
        character_class="sentinela",
        selected_path="bastiao",
        level=40,
    )
    async with sessions.begin() as session:
        session.add(
            GameActivity(
                id=activity_id,
                character_id=character_id,
                content_id="c1-legacy-talent-snapshot",
                status="active",
                state_version=0,
                ruleset_version="test",
            )
        )
        await session.flush()
        session.add(Encounter(id=encounter_id, game_activity_id=activity_id))
        await session.flush()
        session.add(
            CombatRecord(
                encounter_id=encounter_id,
                snapshot={"fighters": {"player": {"talent_ids": [lower_id, closed_id]}}},
            )
        )
        session.add(
            CharacterDoctrine(
                character_id=character_id,
                name="Antes da abertura",
                configuration={
                    "path": "bastiao",
                    "equipment": {},
                    "arts": {},
                    "talents": [
                        {"point_slot": 1, "talent_id": lower_id},
                        {"point_slot": 7, "talent_id": closed_id},
                    ],
                },
            )
        )

    async with engine.begin() as connection:
        await connection.execute(
            text(
                "INSERT INTO character_talent_choices (character_id, point_slot, talent_id) "
                "VALUES (:character_id, 1, :lower_id), (:character_id, 7, :closed_id)"
            ),
            {"character_id": character_id, "lower_id": lower_id, "closed_id": closed_id},
        )
        await connection.run_sync(lambda sync: _migrate(sync, "head"))

    async with sessions() as session:
        rows = (
            await session.execute(
                text(
                    "SELECT talent_id, publicly_acquired FROM character_talent_choices "
                    "WHERE character_id=:character_id ORDER BY point_slot"
                ),
                {"character_id": character_id},
            )
        ).all()
        assert [(row.talent_id, row.publicly_acquired) for row in rows] == [
            (lower_id, True),
            (closed_id, False),
        ]
        doctrine = await session.scalar(
            text("SELECT configuration FROM character_doctrines WHERE character_id=:id"),
            {"id": character_id},
        )
        assert doctrine["talents"] == [{"point_slot": 1, "talent_id": lower_id}]
        combat = await session.scalar(
            text("SELECT snapshot FROM combats WHERE encounter_id=:id"),
            {"id": encounter_id},
        )
        assert combat["fighters"]["player"]["talent_ids"] == [lower_id]


@pytest.mark.asyncio
async def test_0029_quarantines_pre_release_nv45_without_revoking_nv35_provenance(database):
    engine, sessions = database
    async with engine.begin() as connection:
        await connection.run_sync(
            lambda sync: _migrate(sync, "20261023_0028", direction="downgrade")
        )

    character_id = uuid4()
    activity_id = uuid4()
    encounter_id = uuid4()
    actor = 772299
    lower_id = "talent.luminar.luz_incisiva"
    legitimate_35 = "talent.luminar.veredito_ardente"
    closed_45 = "talent.luminar.punicao_da_fraqueza"
    await _insert_character_before_legacy(
        engine,
        actor=actor,
        character_id=character_id,
        name="Legacy",
        character_class="luminar",
        level=60,
    )
    async with sessions.begin() as session:
        session.add(
            GameActivity(
                id=activity_id,
                character_id=character_id,
                content_id="c2-legacy-talent-snapshot",
                status="active",
                state_version=0,
                ruleset_version="test",
            )
        )
        await session.flush()
        session.add(Encounter(id=encounter_id, game_activity_id=activity_id))
        await session.flush()
        session.add(
            CombatRecord(
                encounter_id=encounter_id,
                snapshot={
                    "fighters": {
                        "player": {
                            "talent_ids": [lower_id, legitimate_35, closed_45]
                        }
                    }
                },
            )
        )
        session.add(
            CharacterDoctrine(
                character_id=character_id,
                name="C2 anterior à abertura",
                configuration={
                    "path": None,
                    "equipment": {},
                    "arts": {},
                    "talents": [
                        {"point_slot": 1, "talent_id": lower_id},
                        {"point_slot": 7, "talent_id": legitimate_35},
                        {"point_slot": 9, "talent_id": closed_45},
                    ],
                },
            )
        )

    async with engine.begin() as connection:
        await connection.execute(
            text(
                "INSERT INTO character_talent_choices "
                "(character_id, point_slot, talent_id, publicly_acquired) "
                "VALUES (:character_id, 1, :lower_id, true), "
                "(:character_id, 7, :tier35_id, true), "
                "(:character_id, 9, :tier45_id, true)"
            ),
            {
                "character_id": character_id,
                "lower_id": lower_id,
                "tier35_id": legitimate_35,
                "tier45_id": closed_45,
            },
        )
        await connection.run_sync(lambda sync: _migrate(sync, "head"))

    async with sessions() as session:
        rows = (
            await session.execute(
                text(
                    "SELECT talent_id, publicly_acquired "
                    "FROM character_talent_choices WHERE character_id=:character_id "
                    "ORDER BY point_slot"
                ),
                {"character_id": character_id},
            )
        ).all()
        assert [(row.talent_id, row.publicly_acquired) for row in rows] == [
            (lower_id, True),
            (legitimate_35, True),
            (closed_45, False),
        ]
        doctrine = await session.scalar(
            text("SELECT configuration FROM character_doctrines WHERE character_id=:id"),
            {"id": character_id},
        )
        assert doctrine["talents"] == [
            {"point_slot": 1, "talent_id": lower_id},
            {"point_slot": 7, "talent_id": legitimate_35},
        ]
        combat = await session.scalar(
            text("SELECT snapshot FROM combats WHERE encounter_id=:id"),
            {"id": encounter_id},
        )
        assert combat["fighters"]["player"]["talent_ids"] == [
            lower_id,
            legitimate_35,
        ]


@pytest.mark.asyncio
async def test_0030_quarantines_pre_release_nv55_without_revoking_earlier_tiers(database):
    engine, sessions = database
    async with engine.begin() as connection:
        await connection.run_sync(
            lambda sync: _migrate(sync, "20261023_0029", direction="downgrade")
        )

    character_id = uuid4()
    activity_id = uuid4()
    encounter_id = uuid4()
    actor = 772398
    lower_ids = (
        "talent.luminar.luz_incisiva",
        "talent.luminar.veredito_ardente",
        "talent.luminar.punicao_da_fraqueza",
    )
    stored_nv55_id = "talent.luminar.ultimo_alvorecer"
    nv55_ids = (
        "talent.sentinela.punicao_final",
        "talent.sentinela.persistencia",
        "talent.sentinela.guarda_integra",
        "talent.errante.fim_proximo",
        "talent.errante.primeiro_desvio",
        "talent.errante.instinto_de_fuga",
        "talent.vigia.disparo_implacavel",
        "talent.vigia.ultimo_horizonte",
        "talent.vigia.cacada_metodica",
        "talent.tecelao.sobrecarga_controlada",
        "talent.tecelao.veu_de_emergencia",
        "talent.tecelao.trama_precisa",
        "talent.oraculo.fim_anunciado",
        "talent.oraculo.ultima_visao",
        "talent.oraculo.sinais_convergentes",
        "talent.luminar.sentenca_solar",
        "talent.luminar.ultimo_alvorecer",
        "talent.luminar.contraluz_perfeita",
    )
    await _insert_character_before_legacy(
        engine,
        actor=actor,
        character_id=character_id,
        name="Legacy",
        character_class="luminar",
        level=60,
    )
    async with sessions.begin() as session:
        session.add(
            GameActivity(
                id=activity_id,
                character_id=character_id,
                content_id="c3-legacy-talent-snapshot",
                status="active",
                state_version=0,
                ruleset_version="test",
            )
        )
        await session.flush()
        session.add(Encounter(id=encounter_id, game_activity_id=activity_id))
        await session.flush()
        session.add(
            CombatRecord(
                encounter_id=encounter_id,
                snapshot={"fighters": {"player": {"talent_ids": [*lower_ids, *nv55_ids]}}},
            )
        )
        session.add(
            CharacterDoctrine(
                character_id=character_id,
                name="C3 anterior à abertura",
                configuration={
                    "path": None,
                    "equipment": {},
                    "arts": {},
                    "talents": [
                        {"point_slot": index + 1, "talent_id": talent_id}
                        for index, talent_id in enumerate((*lower_ids, *nv55_ids))
                    ],
                },
            )
        )

    async with engine.begin() as connection:
        await connection.execute(
            text(
                "INSERT INTO character_talent_choices "
                "(character_id, point_slot, talent_id, publicly_acquired) "
                "VALUES (:character_id, :point_slot, :talent_id, true)"
            ),
                [
                    {
                        "character_id": character_id,
                        "point_slot": index + 1,
                        "talent_id": talent_id,
                    }
                    for index, talent_id in enumerate(lower_ids)
                ]
                + [
                    {
                        "character_id": character_id,
                        "point_slot": 12,
                        "talent_id": stored_nv55_id,
                    }
                ],
        )
        await connection.run_sync(lambda sync: _migrate(sync, "head"))

    async with sessions() as session:
        rows = (
            await session.execute(
                text(
                    "SELECT talent_id, publicly_acquired "
                    "FROM character_talent_choices WHERE character_id=:character_id "
                    "ORDER BY point_slot"
                ),
                {"character_id": character_id},
            )
        ).all()
        assert [(row.talent_id, row.publicly_acquired) for row in rows] == [
            *((talent_id, True) for talent_id in lower_ids),
            (stored_nv55_id, False),
        ]
        doctrine = await session.scalar(
            text("SELECT configuration FROM character_doctrines WHERE character_id=:id"),
            {"id": character_id},
        )
        assert [choice["talent_id"] for choice in doctrine["talents"]] == list(lower_ids)
        combat = await session.scalar(
            text("SELECT snapshot FROM combats WHERE encounter_id=:id"),
            {"id": encounter_id},
        )
        assert combat["fighters"]["player"]["talent_ids"] == list(lower_ids)
    with pytest.raises(TalentMutationRejected) as invalid_legacy:
        await TalentService(sessions, "ocaso").view(actor)
    assert invalid_legacy.value.code == TalentMutationCode.INVALID_CURRENT_CONFIGURATION
