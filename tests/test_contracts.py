"""Contratos Regionais (Documento B): criterios de aceitacao AC-01 a AC-24 e guardas estaticas."""

from __future__ import annotations

import asyncio
import re
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy import func, select

from asterion.application.contracts import (
    ContractError,
    ContractService,
    record_hunt_victory,
    record_material_gain,
)
from asterion.application.road import RoadService
from asterion.domain.chronicle_content import REGIONS_BY_NAME
from asterion.domain.contracts_catalog import BY_ID
from asterion.infrastructure.db.models import (
    Account,
    Character,
    ContractInstance,
    Quest,
    WorldState,
)

NOW = datetime(2026, 11, 14, 12, 0, tzinfo=UTC)
A, B = 851001, 851002
OCASO = REGIONS_BY_NAME["Terras do Ocaso"]
VALES = REGIONS_BY_NAME["Vales dos Enforcados"]
COLETA = "CON_TDO_03"  # Couro Escoriado
CACA = "CON_TDO_01"
ENTREGA = "CON_TDO_04"
SRC = Path(__file__).resolve().parents[1] / "src" / "asterion"




async def _seed(database, *actors: int, gate: bool = True, level: int = 5) -> None:
    async with database[1].begin() as session:
        for actor in actors:
            session.add(Account(telegram_id=actor))
            character = Character(
                telegram_id=actor,
                server_id="ocaso",
                name="Contratante" if actor == A else "Mensageiro",
                race="remanescente",
                character_class="sentinela",
                stage="menu",
                ruleset_version="tdo-1.0.15",
                hp=Decimal("100"),
                max_hp=Decimal("100"),
                vigor=100,
                max_vigor=100,
                crowns=100,
                level=level,
            )
            session.add(character)
            await session.flush()
            session.add(
                WorldState(character_id=character.id, region="Terras do Ocaso", location=OCASO.hub)
            )
            if gate:
                session.add(
                    Quest(character_id=character.id, quest_id="P1", title="P1", status="completed")
                )


def _service(database) -> ContractService:
    return ContractService(database[1], "ocaso", RoadService(database[1], "ocaso"))


async def _char(database, actor: int) -> Character:
    async with database[1]() as session:
        return await session.scalar(select(Character).where(Character.telegram_id == actor))


async def _offer(service, definition_id: str, actor: int = A, now: datetime = NOW):
    board = await service.board(actor, now=now)
    return next(item for item in board.offers if item.definition.definition_id == definition_id)


async def _accept(service, definition_id: str, actor: int = A, now: datetime = NOW):
    offer = await _offer(service, definition_id, actor, now)
    return await service.accept(actor, offer.instance_id, offer.version, now=now)


async def _row(database, instance_id) -> ContractInstance:
    async with database[1]() as session:
        return await session.get(ContractInstance, instance_id)




# ---------------------------------------------------------------- guardas estaticas






def test_game_numbers_live_only_in_the_config_file():
    """§38: nenhum outro modulo de Contratos repete recompensa, duracao ou limite."""
    names = ("contracts.py", "contracts_catalog.py", "contracts_ui.py", "contracts_handlers.py")
    for path in SRC.rglob("*.py"):
        if path.name not in names:
            continue
        text = path.read_text(encoding="utf-8")
        for value in re.findall(r"\b(?:REWARD_R\d_[A-Z_]+\"\s*:\s*\()", text):
            raise AssertionError(f"{path.name} repeats reward values: {value}")
        assert "timedelta(hours" not in text, path.name








def test_material_gain_hook_is_never_reachable_from_trade_or_market():
    """Fechamento §4.4: transferencia/comercio entre jogadores nunca conta para Coleta."""
    forbidden = ("market.py", "trades.py")
    for path in SRC.rglob("*.py"):
        if path.name not in forbidden:
            continue
        text = path.read_text(encoding="utf-8")
        assert "record_material_gain" not in text, path.name
        assert "deliver_material" not in text, path.name


# ------------------------------------------------------------------- AC-01 a AC-24




async def test_ac_02_ineligible_character_cannot_accept(database):
    await _seed(database, A, gate=False)
    service = _service(database)
    board = await service.board(A, now=NOW)
    assert not board.eligible and board.offers == ()
    async with database[1].begin() as session:
        char = (await session.scalars(select(Character))).one()
        session.add(Quest(character_id=char.id, quest_id="P1", title="P1", status="completed"))
    offer = await _offer(service, CACA)
    async with database[1].begin() as session:
        await session.execute(Quest.__table__.delete())
    with pytest.raises(ContractError) as error:
        await service.accept(A, offer.instance_id, offer.version, now=NOW)
    assert error.value.code == "not_eligible"
    assert (await _row(database, offer.instance_id)).state == "DISPONIVEL"




async def test_ac_04_duplicate_accept_keeps_one_accepted_instance(database):
    await _seed(database, A)
    service = _service(database)
    offer = await _offer(service, CACA)
    results = await asyncio.gather(
        service.accept(A, offer.instance_id, offer.version, now=NOW),
        service.accept(A, offer.instance_id, offer.version, now=NOW),
        return_exceptions=True,
    )
    assert sum(isinstance(r, ContractError) for r in results) == 1
    async with database[1]() as session:
        count = await session.scalar(
            select(func.count())
            .select_from(ContractInstance)
            .where(ContractInstance.state == "ACEITO")
        )
    assert count == 1


async def test_ac_05_matching_action_records_progress(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept(service, COLETA)
    char = await _char(database, A)
    async with database[1].begin() as session:
        await record_material_gain(
            session,
            await session.get(Character, char.id),
            BY_ID[COLETA].material_id,
            1,
            "t:1",
            now=NOW,
        )
    row = await _row(database, view.instance_id)
    assert row.progress == 1 and row.state == "EM_ANDAMENTO"


async def test_ac_06_non_matching_action_does_not_change_progress(database):
    await _seed(database, A)
    service = _service(database)
    coleta = await _accept(service, COLETA)
    caca = await _accept(service, CACA)
    char = await _char(database, A)
    async with database[1].begin() as session:
        character = await session.get(Character, char.id)
        await record_material_gain(
            session, character, "material.tdo.erva_cinzenta", 5, "t:1", now=NOW
        )
        await record_hunt_victory(
            session, character, local_id=VALES.locals[0], action_started_at=NOW, now=NOW
        )
        await record_material_gain(
            session, character, BY_ID[COLETA].material_id, 2, "contract:own-reward", now=NOW
        )
    assert (await _row(database, coleta.instance_id)).progress == 0
    assert (await _row(database, caca.instance_id)).state == "ACEITO"








async def test_ac_10_confirmed_abandon_sets_abandoned(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept(service, CACA)
    await service.abandon(A, view.instance_id, view.version, now=NOW)
    row = await _row(database, view.instance_id)
    assert row.state == "ABANDONADO" and row.abandoned_at == NOW
    with pytest.raises(ContractError):
        await service.abandon(A, view.instance_id, row.version, now=NOW)














async def test_ac_17_blocked_region_rejects_action_without_bypassing_gate(database):
    await _seed(database, A)
    service = _service(database)
    caca = await _accept(service, CACA)
    entrega = await _accept(service, ENTREGA)
    char = await _char(database, A)
    async with database[1].begin() as session:
        await session.execute(Quest.__table__.delete())
    with pytest.raises(ContractError) as error:
        await service.act(A, entrega.instance_id, entrega.version, now=NOW)
    assert error.value.code == "not_eligible"
    async with database[1].begin() as session:
        await record_hunt_victory(
            session,
            await session.get(Character, char.id),
            local_id=OCASO.locals[0],
            action_started_at=NOW,
            now=NOW,
        )
    row = await _row(database, caca.instance_id)
    assert row.state == "ACEITO" and row.progress == 0














async def test_ac_24_stale_buttons_are_revalidated_before_any_mutation(database):
    await _seed(database, A)
    service = _service(database)
    offer = await _offer(service, CACA)
    accepted = await service.accept(A, offer.instance_id, offer.version, now=NOW)
    with pytest.raises(ContractError):
        await service.accept(A, offer.instance_id, offer.version, now=NOW)
    with pytest.raises(ContractError) as error:
        await service.abandon(A, offer.instance_id, offer.version, now=NOW)
    assert error.value.code == "stale"
    with pytest.raises(ContractError):
        await service.claim(A, offer.instance_id, accepted.version, now=NOW)
    row = await _row(database, offer.instance_id)
    assert row.state == "ACEITO" and row.version == accepted.version
