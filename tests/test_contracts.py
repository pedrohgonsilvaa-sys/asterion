"""Contratos Regionais: caça diária por região (direção aprovada em 2026-12-09).

Regras testadas: pool de Caça por região; no máximo 3 aceites por dia no total;
cada criatura derrotada conta; pagamento único na conclusão (só XP e Coroas);
dia de jogo vira às 06h em America/Sao_Paulo; abandono sem recompensa.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy import func, select

from asterion.application import contracts as contracts_module
from asterion.application.contracts import (
    ContractError,
    ContractService,
    count_defeated,
    record_hunt_victory,
)
from asterion.application.road import RoadService
from asterion.domain import contracts_config as cfg
from asterion.domain.chronicle_content import REGIONS_BY_NAME
from asterion.domain.contracts_catalog import BY_ID, CATALOG, definitions_for
from asterion.infrastructure.db.models import (
    Account,
    Character,
    ContractInstance,
    MaterialStack,
    RewardEvent,
    WorldState,
)

# 2026-12-09 12:00 UTC = 09:00 em São Paulo: dia de jogo 09/12 06h -> 10/12 06h.
NOW = datetime(2026, 12, 9, 12, 0, tzinfo=UTC)
A, B = 851001, 851002
OCASO = REGIONS_BY_NAME["Terras do Ocaso"]
VALES = REGIONS_BY_NAME["Vales dos Enforcados"]
TDO_LOCAL = OCASO.locals[0]
VDE_LOCAL = VALES.locals[0]


@pytest.fixture(autouse=True)
def enabled():
    contracts_module.set_enabled(True)
    yield
    contracts_module.set_enabled(False)


async def _seed(database, *actors: int, level: int = 5) -> None:
    async with database[1].begin() as session:
        for actor in actors:
            session.add(Account(telegram_id=actor))
            character = Character(
                telegram_id=actor,
                server_id="ocaso",
                name="Cacador" if actor == A else "Vizinho",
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


async def _hunt(database, *, kills: int, local: str = TDO_LOCAL, now: datetime = NOW, actor=A):
    char = await _char(database, actor)
    async with database[1].begin() as session:
        character = await session.get(Character, char.id)
        return await record_hunt_victory(
            session,
            character,
            local_id=local,
            action_started_at=now,
            kills=kills,
            now=now,
        )


async def complete_caca(database, service, actor: int = A):
    """Aceita o primeiro contrato do quadro e cumpre todas as criaturas na região."""
    offer = (await service.board(actor, now=NOW)).offers[0]
    view = await service.accept(actor, offer.instance_id, offer.version, now=NOW)
    await _hunt(database, kills=cfg.TARGET_CREATURES, actor=actor)
    return view


# ------------------------------------------------------------------ regras puras


def test_catalog_is_six_caca_contracts_per_region():
    assert len(CATALOG) == 6 * len(cfg.REGION_CODES)
    for region in cfg.REGION_CODES:
        items = definitions_for(region)
        assert len(items) == cfg.BOARD_OFFERS
        assert all(item.contract_type == "CACA" for item in items)
    assert cfg.ACTIVE_TYPES == ("CACA",)


def test_daily_limit_and_target_are_the_decided_values():
    assert cfg.DAILY_ACCEPT_LIMIT == 3
    assert cfg.TARGET_CREATURES == 3
    assert cfg.TARGET_BY_TYPE == {"CACA": 3}


def test_day_cuts_at_six_in_sao_paulo():
    # 05:59 em SP (08:59 UTC) ainda é o dia anterior; 06:00 em SP (09:00 UTC) já é o novo.
    before = datetime(2026, 12, 9, 8, 59, tzinfo=UTC)
    at = datetime(2026, 12, 9, 9, 0, tzinfo=UTC)
    _, end_before = cfg.day_bounds(before)
    start_at, end_at = cfg.day_bounds(at)
    assert end_before == at
    assert start_at == at
    assert end_at - start_at == timedelta(days=1)


def test_reward_profiles_are_xp_and_crowns_without_material():
    for region in cfg.REGION_CODES:
        reward = cfg.reward_profile(f"REWARD_{region}_CACA")
        assert reward.xp > 0 and reward.crowns > 0
    assert all(materials == 0 for _, _, materials in cfg.REWARD_PROFILES.values())


def test_count_defeated_counts_each_enemy_and_ignores_the_player():
    fighters = {
        "player": SimpleNamespace(hp=Decimal("10")),
        "enemy_1": SimpleNamespace(hp=Decimal("0")),
        "enemy_2": SimpleNamespace(hp=Decimal("-3")),
        "enemy_3": SimpleNamespace(hp=Decimal("5")),
    }
    assert count_defeated(fighters) == 2
    assert count_defeated({"player": SimpleNamespace(hp=Decimal("0"))}) == 0


# ------------------------------------------------------------------ comportamento


async def test_board_offers_six_caca_contracts_of_the_current_region(database):
    await _seed(database, A)
    board = await _service(database).board(A, now=NOW)
    assert board.eligible
    assert len(board.offers) == cfg.BOARD_OFFERS
    assert {item.definition.region for item in board.offers} == {"R1"}
    assert board.accepted_today == 0
    assert board.daily_limit == 3


async def test_level_below_region_minimum_blocks_the_board(database):
    await _seed(database, A, level=5)  # Vales exige nível 11
    async with database[1].begin() as session:
        char = await _char(database, A)
        world = await session.get(WorldState, char.id)
        world.region = "Vales dos Enforcados"
    board = await _service(database).board(A, now=NOW)
    assert not board.eligible
    assert board.reason == "level_low"
    assert board.offers == ()


async def test_accept_limits_three_per_day_across_regions(database):
    await _seed(database, A)
    service = _service(database)
    ids = [item.definition.definition_id for item in (await service.board(A, now=NOW)).offers]
    for definition_id in ids[:3]:
        await _accept(service, definition_id)
    with pytest.raises(ContractError) as exc:
        await _accept(service, ids[3])
    assert exc.value.code == "limit"
    board = await service.board(A, now=NOW)
    assert board.accepted_today == 3


async def test_same_offer_cannot_be_accepted_twice(database):
    await _seed(database, A)
    service = _service(database)
    first = (await service.board(A, now=NOW)).offers[0]
    await service.accept(A, first.instance_id, first.version, now=NOW)
    with pytest.raises(ContractError) as exc:
        await service.accept(A, first.instance_id, first.version, now=NOW)
    assert exc.value.code == "state_changed"


async def test_limit_resets_at_six_the_next_day(database):
    await _seed(database, A)
    service = _service(database)
    ids = [item.definition.definition_id for item in (await service.board(A, now=NOW)).offers]
    for definition_id in ids[:3]:
        await _accept(service, definition_id)
    next_day = NOW + timedelta(hours=24)
    board = await service.board(A, now=next_day)
    assert board.accepted_today == 0
    await _accept(service, board.offers[0].definition.definition_id, now=next_day)


async def test_hunt_kills_advance_progress_by_each_creature(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept(service, definitions_for("R1")[0].definition_id)
    assert await _hunt(database, kills=2)
    row = await _row(database, view.instance_id)
    assert row.progress == 2
    assert row.state == "EM_ANDAMENTO"


async def test_completion_pays_xp_and_crowns_once_and_leaves_no_material(database):
    await _seed(database, A)
    service = _service(database)
    definition_id = definitions_for("R1")[0].definition_id
    view = await _accept(service, definition_id)
    reward = cfg.reward_profile(BY_ID[definition_id].reward_profile)
    before = await _char(database, A)
    assert await _hunt(database, kills=cfg.TARGET_CREATURES)
    assert await _hunt(database, kills=1) is False  # já concluído: não paga de novo
    row = await _row(database, view.instance_id)
    assert row.state == "RESGATADO"
    char = await _char(database, A)
    assert char.crowns == before.crowns + reward.crowns
    async with database[1]() as session:
        events = await session.scalar(
            select(func.count(RewardEvent.id)).where(
                RewardEvent.character_id == char.id,
                RewardEvent.source_id == f"contract:{view.instance_id.hex}",
            )
        )
        materials = await session.scalar(
            select(func.count(MaterialStack.id)).where(MaterialStack.character_id == char.id)
        )
    assert events == 1
    assert materials == 0


async def test_kills_in_another_region_do_not_count(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept(service, definitions_for("R1")[0].definition_id)
    assert await _hunt(database, kills=3, local=VDE_LOCAL) is False
    assert (await _row(database, view.instance_id)).progress == 0


async def test_hunt_started_before_expiry_may_finish_after_it(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept(service, definitions_for("R1")[0].definition_id)
    row = await _row(database, view.instance_id)
    expiry = row.expires_at
    started = expiry - timedelta(minutes=5)
    char = await _char(database, A)
    async with database[1].begin() as session:
        character = await session.get(Character, char.id)
        assert await record_hunt_victory(
            session,
            character,
            local_id=TDO_LOCAL,
            action_started_at=started,
            kills=1,
            now=expiry + timedelta(minutes=1),
        )


async def test_hunt_started_after_expiry_does_not_count(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept(service, definitions_for("R1")[0].definition_id)
    expiry = (await _row(database, view.instance_id)).expires_at
    char = await _char(database, A)
    async with database[1].begin() as session:
        character = await session.get(Character, char.id)
        assert not await record_hunt_victory(
            session,
            character,
            local_id=TDO_LOCAL,
            action_started_at=expiry + timedelta(minutes=1),
            kills=1,
            now=expiry + timedelta(minutes=2),
        )


async def test_unfinished_contract_expires_at_the_six_oclock_cut(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept(service, definitions_for("R1")[0].definition_id)
    row = await _row(database, view.instance_id)
    _, cut = cfg.day_bounds(NOW)
    assert row.expires_at == cut
    board = await service.board(A, now=cut + timedelta(seconds=1))
    assert all(item.instance_id != view.instance_id for item in board.offers)
    assert (await _row(database, view.instance_id)).state == "EXPIRADO"


async def test_abandon_pays_nothing(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept(service, definitions_for("R1")[0].definition_id)
    before = await _char(database, A)
    await service.abandon(A, view.instance_id, view.version, now=NOW)
    char = await _char(database, A)
    assert (await _row(database, view.instance_id)).state == "ABANDONADO"
    assert char.crowns == before.crowns


async def test_disabled_system_records_nothing(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept(service, definitions_for("R1")[0].definition_id)
    contracts_module.set_enabled(False)
    assert await _hunt(database, kills=3) is False
    contracts_module.set_enabled(True)
    assert (await _row(database, view.instance_id)).progress == 0


async def test_daily_contracts_do_not_leak_into_other_characters(database):
    await _seed(database, A, B)
    service = _service(database)
    view = await _accept(service, definitions_for("R1")[0].definition_id, actor=A)
    assert await _hunt(database, kills=3, actor=B) is False
    assert (await _row(database, view.instance_id)).progress == 0


