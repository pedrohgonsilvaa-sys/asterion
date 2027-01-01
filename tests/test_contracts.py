"""Contratos Regionais: caça diária por criatura (aprovado em 2026-12-23).

Regras testadas: até 6 contratos no quadro da região; no máximo 3 aceites por dia no total;
só a criatura pedida conta; Rastro no Desbravar; pagamento único na conclusão (só XP e Coroas);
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
    hunting_grounds,
    reachable_definitions,
    record_hunt_victory,
    tracked_creatures,
)
from asterion.application.road import RoadService
from asterion.domain import contracts_config as cfg
from asterion.domain.chronicle_content import REGIONS_BY_NAME
from asterion.domain.contracts_catalog import CATALOG, definitions_for
from asterion.domain.road import creature_for
from asterion.infrastructure.db.models import (
    Account,
    Character,
    ContractInstance,
    HuntContext,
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


async def _hunt(
    database,
    *,
    kills: int,
    creature: str,
    local: str = TDO_LOCAL,
    now: datetime = NOW,
    actor=A,
):
    char = await _char(database, actor)
    async with database[1].begin() as session:
        character = await session.get(Character, char.id)
        return await record_hunt_victory(
            session,
            character,
            local_id=local,
            creature_id=creature,
            action_started_at=now,
            kills=kills,
            now=now,
        )


async def _accept_first(service, actor: int = A, now: datetime = NOW):
    offer = (await service.board(actor, now=now)).offers[0]
    return await service.accept(actor, offer.instance_id, offer.version, now=now)


async def complete_caca(database, service, actor: int = A):
    """Aceita o primeiro contrato do quadro e derrota todas as criaturas pedidas."""
    view = await _accept_first(service, actor)
    await _hunt(
        database, kills=view.target, creature=view.definition.creature_id, actor=actor
    )
    return view


# ------------------------------------------------------------------ regras puras


def test_catalog_has_one_contract_per_common_and_uncommon_creature():
    assert len(CATALOG) == 64
    for region in cfg.REGION_CODES:
        items = definitions_for(region)
        profiles = contracts_module._PROFILES_BY_REGION[region]
        expected = {
            creature_id
            for profile in profiles
            for creature_id, _ in profile.creature_weights
            if creature_for(creature_id).category in ("common", "uncommon")
        }
        assert len(profiles) == 4
        assert {item.creature_id for item in items} == expected
        assert all(item.contract_type == "CACA" and hunting_grounds(item) for item in items)
        assert all(item.description for item in items)


def test_daily_limit_target_and_track_are_the_approved_values():
    assert cfg.DAILY_ACCEPT_LIMIT == 3
    assert cfg.TRACK_PERCENT == 50
    for item in CATALOG:
        category = creature_for(item.creature_id).category
        assert item.target == {"common": 3, "uncommon": 2}[category]


@pytest.mark.parametrize(
    ("region", "level", "xp", "crowns"),
    [
        ("R1", 5, 23, 13),
        ("R2", 15, 26, 24),
        ("R3", 25, 38, 36),
        ("R4", 35, 50, 47),
        ("R5", 45, 62, 58),
        ("R6", 55, 74, 69),
    ],
)
def test_reward_is_the_approved_option_c(region, level, xp, crowns):
    assert cfg.contract_reward(region, level) == cfg.Reward(xp, crowns)


def test_reward_level_stops_at_the_region_maximum():
    assert cfg.contract_reward("R1", 60) == cfg.contract_reward("R1", 10)


def test_every_region_opens_with_contracts_at_its_minimum_level():
    for region, (minimum, _) in cfg.LEVEL_BAND.items():
        assert len(reachable_definitions(region, minimum)) >= cfg.DAILY_ACCEPT_LIMIT


def test_day_cuts_at_six_in_sao_paulo():
    # 05:59 em SP (08:59 UTC) ainda é o dia anterior; 06:00 em SP (09:00 UTC) já é o novo.
    before = datetime(2026, 12, 9, 8, 59, tzinfo=UTC)
    at = datetime(2026, 12, 9, 9, 0, tzinfo=UTC)
    _, end_before = cfg.day_bounds(before)
    start_at, end_at = cfg.day_bounds(at)
    assert end_before == at
    assert start_at == at
    assert end_at - start_at == timedelta(days=1)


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
    assert len(board.offers) == cfg.BOARD_OFFERS
    assert {item.definition.region for item in board.offers} == {"R1"}
    assert board.accepted_today == 0
    assert board.daily_limit == 3


async def test_board_is_open_at_any_level(database):
    await _seed(database, A, level=5)
    async with database[1].begin() as session:
        char = await _char(database, A)
        world = await session.get(WorldState, char.id)
        world.region = "Vales dos Enforcados"
    service = _service(database)
    board = await service.board(A, now=NOW)
    assert len(board.offers) >= cfg.DAILY_ACCEPT_LIMIT
    offer = board.offers[0]
    assert offer.definition.region == "R2"
    view = await service.accept(A, offer.instance_id, offer.version, now=NOW)
    assert (view.xp, view.crowns) == (offer.xp, offer.crowns)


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


async def test_board_stays_the_same_all_day_and_only_shows_reachable_creatures(database):
    await _seed(database, A, level=1)
    service = _service(database)
    first = [item.instance_id for item in (await service.board(A, now=NOW)).offers]
    async with database[1].begin() as session:
        (await session.get(Character, (await _char(database, A)).id)).level = 10
    second = (await service.board(A, now=NOW)).offers
    assert [item.instance_id for item in second] == first
    reachable = {item.definition_id for item in reachable_definitions("R1", 1)}
    assert {item.definition.definition_id for item in second} <= reachable


async def test_only_the_requested_creature_advances_progress(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept_first(service)
    wanted = view.definition.creature_id
    other = next(i.creature_id for i in definitions_for("R1") if i.creature_id != wanted)
    assert await _hunt(database, kills=1, creature=other) == ()
    assert (await _row(database, view.instance_id)).progress == 0
    lines = await _hunt(database, kills=1, creature=wanted)
    assert lines == (f"📜 1/{view.target} {view.definition.creature_name}",)
    row = await _row(database, view.instance_id)
    assert (row.progress, row.state) == (1, "EM_ANDAMENTO")


async def test_completion_pays_once_what_the_contract_showed_and_no_material(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept_first(service)
    assert (view.xp, view.crowns) == (23, 13)
    async with database[1].begin() as session:  # subir de nível depois não muda o combinado
        (await session.get(Character, (await _char(database, A)).id)).level = 10
    before = await _char(database, A)
    creature = view.definition.creature_id
    lines = await _hunt(database, kills=view.target, creature=creature)
    assert lines == ("📜 Contrato Concluído",)
    assert await _hunt(database, kills=1, creature=creature) == ()  # não paga de novo
    # Sem tocar em Concluir nada é pago, e o contrato não some na virada do dia.
    done = await _row(database, view.instance_id)
    assert done.state == "CONCLUIDO"
    assert (await _char(database, A)).crowns == before.crowns
    later = await service.mine(A, now=NOW + timedelta(days=2))
    assert [v.instance_id for v in later] == [view.instance_id]
    await service.claim(A, view.instance_id, done.version, now=NOW)
    with pytest.raises(ContractError):
        await service.claim(A, view.instance_id, done.version, now=NOW)  # não paga de novo
    row = await _row(database, view.instance_id)
    assert row.state == "RESGATADO"
    char = await _char(database, A)
    assert char.crowns == before.crowns + 13
    assert char.xp == before.xp + 23
    paid = next(v for v in await service.mine(A, now=NOW) if v.instance_id == view.instance_id)
    assert (paid.xp, paid.crowns) == (23, 13)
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
    view = await _accept_first(service)
    creature = view.definition.creature_id
    assert await _hunt(database, kills=3, creature=creature, local=VDE_LOCAL) == ()
    assert (await _row(database, view.instance_id)).progress == 0


@pytest.mark.parametrize(("offset", "counts"), [(-5, True), (1, False)])
async def test_expiry_looks_at_when_the_fight_started(database, offset, counts):
    await _seed(database, A)
    service = _service(database)
    view = await _accept_first(service)
    expiry = (await _row(database, view.instance_id)).expires_at
    char = await _char(database, A)
    async with database[1].begin() as session:
        lines = await record_hunt_victory(
            session,
            await session.get(Character, char.id),
            local_id=TDO_LOCAL,
            creature_id=view.definition.creature_id,
            action_started_at=expiry + timedelta(minutes=offset),
            kills=1,
            now=expiry + timedelta(minutes=2),
        )
    assert bool(lines) is counts


async def test_unfinished_contract_expires_at_the_six_oclock_cut(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept_first(service)
    row = await _row(database, view.instance_id)
    _, cut = cfg.day_bounds(NOW)
    assert row.expires_at == cut
    board = await service.board(A, now=cut + timedelta(seconds=1))
    assert all(item.instance_id != view.instance_id for item in board.offers)
    assert (await _row(database, view.instance_id)).state == "EXPIRADO"


async def test_abandon_pays_nothing_and_frees_the_slot(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept_first(service)
    before = await _char(database, A)
    await service.abandon(A, view.instance_id, view.version, now=NOW)
    char = await _char(database, A)
    assert (await _row(database, view.instance_id)).state == "ABANDONADO"
    assert char.crowns == before.crowns
    assert (await service.board(A, now=NOW)).accepted_today == 0


async def test_disabled_system_records_nothing(database):
    await _seed(database, A)
    service = _service(database)
    view = await _accept_first(service)
    contracts_module.set_enabled(False)
    assert await _hunt(database, kills=3, creature=view.definition.creature_id) == ()
    contracts_module.set_enabled(True)
    assert (await _row(database, view.instance_id)).progress == 0


async def test_daily_contracts_do_not_leak_into_other_characters(database):
    await _seed(database, A, B)
    service = _service(database)
    view = await _accept_first(service, A)
    creature = view.definition.creature_id
    assert await _hunt(database, kills=3, creature=creature, actor=B) == ()
    assert (await _row(database, view.instance_id)).progress == 0


async def test_contracts_from_the_old_catalog_do_not_break_the_screens(database):
    """Linhas do formato antigo (qualquer criatura) somem das telas e não travam o dia."""
    await _seed(database, A)
    service = _service(database)
    char = await _char(database, A)
    start, end = cfg.day_bounds(NOW)
    async with database[1].begin() as session:
        for index, state in ((1, "DISPONIVEL"), (2, "EM_ANDAMENTO")):
            session.add(
                ContractInstance(
                    character_id=char.id,
                    contract_definition_id=f"CON_R1_CACA_0{index}",
                    region_id="R1",
                    contract_type="CACA",
                    state=state,
                    accepted_at=start if index == 2 else None,
                    expires_at=end,
                    target=3,
                    reward_profile="REWARD_R1_CACA",
                    source_refresh_id=f"{start.astimezone(cfg.DAY_ZONE).date()}:R1",
                )
            )
    assert len((await service.board(A, now=NOW)).offers) == cfg.BOARD_OFFERS
    assert await service.mine(A, now=NOW) == ()
    assert await _hunt(database, kills=1, creature="dog_cinereo") == ()


# ------------------------------------------------------------------ Rastro


async def test_tracked_creatures_follow_active_contracts_of_the_region(database):
    await _seed(database, A)
    service = _service(database)
    char = await _char(database, A)

    async def tracked(local, now=NOW):
        async with database[1].begin() as session:
            return await tracked_creatures(
                session, await session.get(Character, char.id), local, now
            )

    assert await tracked(TDO_LOCAL) == ()
    view = await _accept_first(service)
    assert await tracked(TDO_LOCAL) == (view.definition.creature_id,)
    assert await tracked(VDE_LOCAL) == ()
    assert await tracked(TDO_LOCAL, NOW + timedelta(days=1)) == ()


@pytest.mark.parametrize("creature_id", [item.creature_id for item in definitions_for("R1")][:9])
async def test_track_brings_the_contract_creature_from_any_local_of_the_region(
    database, monkeypatch, creature_id
):
    """Na vila, o Rastro acha a criatura mesmo quando o Local sorteado não a tem."""
    import asterion.application.road as road_module

    await _seed(database, A)
    monkeypatch.setattr(cfg, "TRACK_PERCENT", 100)
    monkeypatch.setattr(
        road_module,
        "_explore_result",
        lambda *args: ("combat", "explore.tdo.estrada.combat.dog_cinereo", "Cão"),
    )

    async def track(*args, **kwargs):
        return (creature_id,)

    monkeypatch.setattr(road_module, "rastro_targets", track)
    view = await RoadService(database[1], "ocaso").explore(A)
    assert view.kind == "combat"
    async with database[1]() as session:
        context = await session.scalar(select(HuntContext))
    assert context.creature_id == creature_id
    profile = road_module.HUNT_PROFILES[context.local_id]
    assert creature_id in {key for key, _ in profile.creature_weights}


async def test_contract_progress_reaches_the_victory_screen(database, monkeypatch):
    """Fluxo inteiro: aceita, o Rastro traz a criatura, vence e vê o progresso."""
    import asterion.application.road as road_module
    from asterion.bot.road_ui import render_road
    from asterion.domain.combat import allowed_actions
    from tests.test_road_integration import _weak_enemy

    await _seed(database, A)
    _weak_enemy(monkeypatch)
    monkeypatch.setattr(cfg, "TRACK_PERCENT", 100)
    monkeypatch.setattr(
        road_module,
        "_explore_result",
        lambda *args: ("combat", "explore.tdo.estrada.combat.dog_cinereo", "Cão"),
    )
    service = _service(database)
    contract = await _accept_first(service, now=datetime.now(UTC))
    road = service.road
    view = await road.explore(A)
    for _ in range(100):
        if view.kind != "combat":
            break
        action = "art" if "art" in allowed_actions(view.combat) else "attack"
        view = await road.action(A, view.activity_id, view.combat.version, action)
    assert view.kind == "exploration"
    row = await _row(database, contract.instance_id)
    assert row.progress == 1
    assert (await _char(database, A)).road_kills == 1
    line = f"📜 <code>1/{contract.target} {contract.definition.creature_name}</code>"
    assert line in render_road(view).text


# ------------------------------------------------------------------ telas


async def test_screens_render_for_every_state(database):
    from asterion.bot import contracts_ui as ui
    from asterion.bot.story_ui import render_diary_contracts

    await _seed(database, A)
    service = _service(database)
    board = await service.board(A, now=NOW)
    screen = ui.render_board(board)
    assert "📜 <b>Contratos</b>" in screen.text
    assert screen.keyboard.inline_keyboard[-2][0].callback_data == "refuge:alda"
    offer = board.offers[0]
    for each in board.offers:
        assert f"🎯 <code>{each.target} {each.definition.target_name}</code>" in screen.text
    detail = ui.render_detail(offer)
    assert detail.keyboard.inline_keyboard[0][0].text == "✍️ Aceitar Missão"
    assert offer.definition.target_name in detail.text
    view = await service.accept(A, offer.instance_id, offer.version, now=NOW)
    taken = ui.render_contract(view)
    assert taken.text == detail.text  # mesmo molde: só o botão muda
    assert taken.keyboard.inline_keyboard[0][0].text == "❌ Abandonar"
    assert f"<code>0/{view.target}</code>" in ui.render_mine((view,)).text
    await _hunt(database, kills=view.target, creature=view.definition.creature_id)
    done = (await service.mine(A, now=NOW))[0]
    finished = ui.render_contract(done)
    assert f"<b>{done.definition.name}</b>" in finished.text
    assert finished.keyboard.inline_keyboard[0][0].text == "✅ Concluir"
    listed = ui.render_mine((done,))
    assert "🎁 <code>Conclua o Contrato</code>" in listed.text
    diary = render_diary_contracts((done,))
    opener = diary.keyboard.inline_keyboard[0][0]
    assert opener.callback_data.startswith("ctr:o:") and opener.callback_data.endswith(":d")
    assert ui.region_line(done) in diary.text
    back = ui.render_contract(view, "story:diary:ctr").keyboard.inline_keyboard[-2][0]
    assert back.callback_data == "story:diary:ctr"
    assert "✅" not in listed.keyboard.inline_keyboard[0][0].text
    assert "⬜️ <code>Contrato em Andamento</code>" in ui.render_mine((view,)).text
    empty = ui.render_mine(())
    assert ui.MINE_EMPTY_TEXT in empty.text
    for each in (screen, detail, taken, finished, ui.render_mine((done,)), empty):
        assert each.keyboard.inline_keyboard[-1][0].text == "🏠 Menu Principal"


async def test_abandon_button_abandons_at_once(database):
    from unittest.mock import AsyncMock

    from asterion.bot.contracts_handlers import contracts_router
    from asterion.bot.contracts_ui import render_contract

    await _seed(database, A)
    service = _service(database)
    view = await _accept_first(service, now=datetime.now(UTC))
    data = render_contract(view).keyboard.inline_keyboard[0][0].callback_data
    query = SimpleNamespace(
        data=data, from_user=SimpleNamespace(id=A), message=None, answer=AsyncMock()
    )
    handler = contracts_router(service, {}).callback_query.handlers[0].callback
    await handler(query)
    assert (await _row(database, view.instance_id)).state == "ABANDONADO"
    query.answer.assert_awaited_once_with("Contrato abandonado.")


def test_mission_text_names_quantity_creature_places_and_region():
    from asterion.bot.contracts_ui import _contract_screen, mission_text

    for item in CATALOG:
        text = mission_text(item)
        assert f"{item.target} {item.target_name}" in text
        assert cfg.REGION_NAMES[item.region] in text
        assert all(place in text for place in hunting_grounds(item))
        view = SimpleNamespace(definition=item, xp=1, crowns=1)
        assert len(_contract_screen(view).text) <= 1024  # limite da legenda com imagem


def test_the_leader_of_each_refuge_gives_the_contracts():
    """Alda no Ocaso; nas outras Regiões, o NPC equivalente (decisão do autor 2026-12-25)."""
    from asterion.bot.refuge_ui import render_alda, render_region_npc
    from asterion.bot.world_ui import render_adventure, render_campaign
    from asterion.domain.region_hubs import NpcRole

    def callbacks(screen):
        return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]

    assert "ctr:root" in callbacks(render_alda())
    assert "ctr:root" not in callbacks(render_adventure("tdo"))
    assert "ctr:root" not in callbacks(render_campaign())
    for region in ("vde", "nareth", "varzeas", "altos", "confins"):
        assert "ctr:root" in callbacks(render_region_npc(region, NpcRole.LEADER))
        assert "ctr:root" not in callbacks(render_adventure(region))
    contracts_module.set_enabled(False)
    assert "ctr:root" not in callbacks(render_alda())
    assert "ctr:root" not in callbacks(render_region_npc("vde", NpcRole.LEADER))
