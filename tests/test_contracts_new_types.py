"""Contratos novos (aprovados em 2026-12-27): catálogo, sorteio diário, progresso e telas."""

from __future__ import annotations

import asyncio
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from asterion.application import contracts as module
from asterion.application.contracts import (
    ContractError,
    draw_board,
    rastro_targets,
    reachable_definitions,
    record_scene_victory,
    reopen_scene,
    search_desbravar,
    tracked_creatures,
)
from asterion.application.road import HUB_DESBRAVAR_DELEGATES
from asterion.bot import contracts_ui as ui
from asterion.domain import contracts_config as cfg
from asterion.domain.contracts_catalog import BY_ID, NEW_CATALOG
from asterion.domain.road import creature_for, eligible_creature_weights
from asterion.infrastructure.db.models import Character, ContractInstance, WorldState
from tests.test_contracts import (
    NOW,
    TDO_LOCAL,
    A,
    _char,
    _hunt,
    _row,
    _seed,
    _service,
)

ALL_LEVELS = range(1, 61)


@pytest.fixture(autouse=True)
def enabled():
    module.set_enabled(True)
    module.set_types_enabled(True)
    yield
    module.set_enabled(False)
    module.set_types_enabled(False)


def _level(region: str, offset: int = 0) -> int:
    return cfg.LEVEL_BAND[region][0] + offset


def _view(definition_id: str, **extra):
    definition = BY_ID[definition_id]
    values = dict(
        definition=definition,
        instance_id=module.uuid4(),
        version=999,
        state=module.ACCEPTED,
        progress=0,
        target=definition.target,
        xp=250,
        crowns=95,
        counts=tuple((key, 0, 2) for key in definition.creatures),
        choice=0,
        node="",
    )
    return SimpleNamespace(**{**values, **extra})


# ------------------------------------------------------------------ regras puras


def test_catalog_has_six_new_contracts_per_region_with_the_approved_texts():
    source = Path("docs/specs/ASTERION_CONTRATOS_NOVOS_CATALOGO_PROPOSTA_2026-12-27.md")
    document = source.read_text(encoding="utf-8")
    for region in cfg.REGION_CODES:
        types = sorted(item.contract_type for item in NEW_CATALOG if item.region == region)
        assert types == sorted(
            [cfg.PAIR, cfg.FREE, cfg.SEARCH, cfg.SEARCH, cfg.ELITE, cfg.STORY]
        )
    for item in NEW_CATALOG:
        texts = [item.name, item.description, item.find_text, item.scene_text, item.scene_speech]
        texts += [part for answer in item.answers for part in (answer.button, answer.text)]
        assert all(text in document for text in texts)
        if item.contract_type == cfg.ELITE:
            assert creature_for(item.creature_id).category == "elite"
        if item.contract_type == cfg.PAIR:
            assert all(creature_for(key).category != "elite" for key in item.creatures)


@pytest.mark.parametrize(
    ("kind", "xp", "crowns", "floor"),
    [
        (cfg.CACA, 74, 69, 23),
        (cfg.PAIR, 93, 88, 29),
        (cfg.FREE, 74, 69, 23),
        (cfg.SEARCH, 84, 79, 26),
        (cfg.ELITE, 84, 83, 26),
        (cfg.STORY, 74, 69, 23),
    ],
)
def test_rewards_follow_table_2_3(kind, xp, crowns, floor):
    assert cfg.contract_reward("R6", 55, kind) == cfg.Reward(xp, crowns)
    assert cfg.contract_reward("R1", 1, kind).xp == floor


def test_no_offer_is_impossible_at_any_level():
    hubs = list(HUB_DESBRAVAR_DELEGATES.values())
    for region, delegates in zip(cfg.REGION_CODES, hubs, strict=True):
        profiles = module._PROFILES_BY_REGION[region]
        assert {p.local_id for p in profiles} == {local for local, _ in delegates}
        for level in ALL_LEVELS:
            seen = {c for p in profiles for c, _ in eligible_creature_weights(p, level)}
            pool = reachable_definitions(region, level)
            assert pool
            assert all(seen.issuperset(item.required_creatures) for item in pool)


@pytest.mark.parametrize("types", [True, False])
@pytest.mark.parametrize("region", cfg.REGION_CODES)
def test_draw_on_many_days_never_repeats_what_it_can_avoid(region, types):
    module.set_types_enabled(types)
    for offset in (0, 2, 9):
        pool = reachable_definitions(region, _level(region, offset))
        assert types or all(item.contract_type == cfg.CACA for item in pool)
        previous: set[str] = set()
        for day in range(40):
            picked = draw_board(pool, previous, f"seed:{region}:{day}")
            ids = {item.definition_id for item in picked}
            fresh = {item.definition_id for item in pool} - previous
            assert len(picked) == len(ids) == min(len(pool), cfg.BOARD_OFFERS)
            assert len(ids & fresh) == min(len(fresh), cfg.BOARD_OFFERS)
            if len(pool) > cfg.BOARD_OFFERS:
                assert ids != previous
            previous = ids


def test_new_screens_fit_the_caption_and_the_button_limit():
    for item in NEW_CATALOG:
        view = _view(item.definition_id)
        screens = [ui.render_detail(view), ui.render_contract(view)]
        if item.contract_type == cfg.STORY:
            screens.append(
                ui.render_sighting(module.ContractSighting("scene", view, (2, 0, 1)))
            )
            for index in range(3):
                screens.append(ui.render_answer(_view(item.definition_id, choice=index)))
        if item.contract_type == cfg.SEARCH:
            screens.append(ui.render_sighting(module.ContractSighting("find", view)))
        assert all(len(screen.text) <= 1024 for screen in screens), item.definition_id
    board = module.BoardView("R6", "Confins do Véu", tuple(), 3, 3)
    longest = sorted(NEW_CATALOG, key=lambda item: -len(item.name))[: cfg.BOARD_OFFERS]
    board = module.BoardView(
        "R6", "Confins do Véu", tuple(_view(item.definition_id) for item in longest), 3, 3
    )
    assert len(ui.render_board(board).text) <= 1024


def test_mine_is_paged_when_the_buttons_do_not_fit():
    views = tuple(_view(item.definition_id) for item in NEW_CATALOG[:12])
    for page in range(3):
        screen = ui.render_mine(views, page)
        buttons = [b for row in screen.keyboard.inline_keyboard for b in row]
        assert len(buttons) <= cfg.MAX_BUTTONS
        assert f"<code>{page + 1}/3</code>" in screen.text
        assert len(screen.text) <= 1024
    assert "ctr:m:1" in [
        b.callback_data for row in ui.render_mine(views).keyboard.inline_keyboard for b in row
    ]


# ------------------------------------------------------------------ banco


async def _give(database, service, definition_id: str, now=NOW, actor=A):
    """Põe o contrato no Quadro do dia (se o sorteio não trouxe) e aceita."""
    definition = BY_ID[definition_id]
    await service.board(actor, now=now)
    char = await _char(database, actor)
    start, end = cfg.day_bounds(now)
    async with database[1].begin() as session:
        row = await session.scalar(
            module.select(ContractInstance).where(
                ContractInstance.character_id == char.id,
                ContractInstance.contract_definition_id == definition_id,
                ContractInstance.expires_at == end,
            )
        )
        if row is None:
            row = ContractInstance(
                character_id=char.id,
                contract_definition_id=definition_id,
                region_id=definition.region,
                contract_type=definition.contract_type,
                state=module.AVAILABLE,
                expires_at=end,
                target=definition.target,
                reward_profile=definition.reward_profile,
                source_refresh_id=f"{start.astimezone(cfg.DAY_ZONE).date()}:{definition.region}",
            )
            session.add(row)
            await session.flush()
        instance_id, version = row.contract_instance_id, row.version
    return await service.accept(actor, instance_id, version, now=now)


async def _call(database, function, *args, actor=A, **kwargs):
    char = await _char(database, actor)
    async with database[1].begin() as session:
        return await function(session, await session.get(Character, char.id), *args, **kwargs)


async def test_board_changes_every_day_and_uses_the_last_board_seen(database):
    await _seed(database, A)
    service = _service(database)
    previous: set[str] = set()
    for day in (0, 1, 2, 5, 9):  # dias pulados também comparam com o último visto
        now = NOW + timedelta(days=day)
        board = await service.board(A, now=now)
        ids = {offer.definition.definition_id for offer in board.offers}
        assert len(ids) == cfg.BOARD_OFFERS
        pool = {item.definition_id for item in reachable_definitions("R1", 5)}
        assert len(ids & previous) == max(0, cfg.BOARD_OFFERS - len(pool - previous))
        again = await service.board(A, now=now + timedelta(minutes=5))
        assert [o.instance_id for o in again.offers] == [o.instance_id for o in board.offers]
        previous = ids
        await service.run_maintenance(now=now + timedelta(days=1))


async def test_one_elite_and_one_free_hunt_a_day_even_with_simultaneous_clicks(database):
    await _seed(database, A)
    service = _service(database)
    await _give(database, service, "CON_R1_ALFA")
    with pytest.raises(ContractError) as exc:
        await _give(database, service, "CON_R2_NO")
    assert exc.value.code == "limit_caca_elite"
    char = await _char(database, A)
    _, end = cfg.day_bounds(NOW)
    ids = []
    async with database[1].begin() as session:
        for definition_id in ("CON_R1_LIMPEZA", "CON_R2_TRILHA"):
            definition = BY_ID[definition_id]
            row = await session.scalar(
                module.select(ContractInstance).where(
                    ContractInstance.character_id == char.id,
                    ContractInstance.contract_definition_id == definition_id,
                )
            )
            if row is None:
                row = ContractInstance(
                    character_id=char.id,
                    contract_definition_id=definition_id,
                    region_id=definition.region,
                    contract_type=definition.contract_type,
                    state=module.AVAILABLE,
                    expires_at=end,
                    target=definition.target,
                    reward_profile=definition.reward_profile,
                    source_refresh_id=f"manual:{definition.region}",
                )
                session.add(row)
                await session.flush()
            ids.append((row.contract_instance_id, row.version))
    results = await asyncio.gather(
        *(service.accept(A, key, version, now=NOW) for key, version in ids),
        return_exceptions=True,
    )
    errors = [item for item in results if isinstance(item, Exception)]
    assert [item.code for item in errors] == ["limit_caca_regiao"]


async def test_pair_keeps_one_quota_per_species_and_a_kill_counts_for_every_contract(database):
    await _seed(database, A)
    service = _service(database)
    pair = await _give(database, service, "CON_R1_RESTOS")
    free = await _give(database, service, "CON_R1_LIMPEZA")
    lines = await _hunt(database, kills=3, creature="dog_cinereo")
    assert set(lines) == {"📜 2/2 Cão Cinéreo", "📜 3/8 Criaturas da Região"}
    assert (await _row(database, pair.instance_id)).progress == 2
    assert await _call(database, tracked_creatures, TDO_LOCAL, NOW) == ("corvo_fuligem",)
    await _hunt(database, kills=1, creature="dog_cinereo")
    assert (await _row(database, pair.instance_id)).progress == 2
    await _hunt(database, kills=2, creature="corvo_fuligem")
    assert (await _row(database, pair.instance_id)).state == module.COMPLETED
    assert (await _row(database, free.instance_id)).progress == 6


async def test_search_is_guaranteed_on_the_18th_desbravar(database, monkeypatch):
    monkeypatch.setattr(cfg, "SEARCH_PERCENT", 0)
    await _seed(database, A)
    service = _service(database)
    assert await _call(database, search_desbravar, TDO_LOCAL, "s", NOW) is None
    view = await _give(database, service, "CON_R1_CARTA")
    for _ in range(17):
        assert await _call(database, search_desbravar, TDO_LOCAL, "s", NOW) is None
    found = await _call(database, search_desbravar, TDO_LOCAL, "s", NOW)
    assert (found.kind, found.view.progress, found.view.state) == ("find", 1, module.COMPLETED)
    assert (await _row(database, view.instance_id)).state == module.COMPLETED


@pytest.mark.parametrize("fight", [False, True])
async def test_story_contract_concludes_on_answer_or_only_on_victory(
    database, monkeypatch, fight
):
    monkeypatch.setattr(cfg, "STORY_PERCENT", 0)
    await _seed(database, A)
    service = _service(database)
    view = await _give(database, service, "CON_R1_SINO")
    for _ in range(14):
        assert await _call(database, search_desbravar, TDO_LOCAL, "s", NOW) is None
    scene = await _call(database, search_desbravar, TDO_LOCAL, "s", NOW)
    assert scene.kind == "scene"
    reopened = await _call(database, reopen_scene, TDO_LOCAL, NOW)
    assert (reopened.kind, reopened.order) == ("scene", scene.order)
    answers = view.definition.answers
    option = next(i for i, answer in enumerate(answers) if answer.fight is fight)
    chosen = await service.choose(A, view.instance_id, scene.view.version, option, now=NOW)
    with pytest.raises(ContractError):
        await service.choose(A, view.instance_id, scene.view.version, option, now=NOW)
    if not fight:
        assert chosen.state == module.COMPLETED
        return
    assert (chosen.state, chosen.node) == (module.IN_PROGRESS, "answer")
    await _hunt(database, kills=1, creature="peregrino_calcinado")
    assert (await _row(database, view.instance_id)).state == module.IN_PROGRESS
    opened = await service.scene_fight(A, view.instance_id, chosen.version, now=NOW)
    assert opened.choice == option
    assert (await _call(database, reopen_scene, TDO_LOCAL, NOW)).kind == "answer"
    lines = await _call(
        database, record_scene_victory, view.instance_id, action_started_at=NOW, now=NOW
    )
    assert lines == ("📜 Contrato Concluído",)
    assert (
        await _call(
            database, record_scene_victory, view.instance_id, action_started_at=NOW, now=NOW
        )
        == ()
    )


async def test_old_button_outside_the_region_changes_nothing(database, monkeypatch):
    monkeypatch.setattr(cfg, "STORY_PERCENT", 100)
    await _seed(database, A)
    service = _service(database)
    view = await _give(database, service, "CON_R1_SINO")
    scene = await _call(database, search_desbravar, TDO_LOCAL, "s", NOW)
    char = await _char(database, A)
    async with database[1].begin() as session:
        (await session.get(WorldState, char.id)).region = "Vales dos Enforcados"
    with pytest.raises(ContractError) as exc:
        await service.choose(A, view.instance_id, scene.view.version, 0, now=NOW)
    assert ui.error_text(exc.value.code) == "Este pedido continua em Terras do Ocaso."


async def test_elite_rastro_never_in_scene_fights_and_is_guaranteed_after_12(
    database, monkeypatch
):
    monkeypatch.setattr(cfg, "ELITE_TRACK_PERCENT", 0)
    await _seed(database, A)
    service = _service(database)
    await _give(database, service, "CON_R1_ALFA")

    async def targets(scene=False):
        return await _call(
            database, rastro_targets, TDO_LOCAL, "s", scene_fight=scene, now=NOW
        )

    for _ in range(12):
        await _call(database, search_desbravar, TDO_LOCAL, "s", NOW)
    assert await targets() == ()
    await _call(database, search_desbravar, TDO_LOCAL, "s", NOW)
    assert await targets() == ("alfa_cinereo",)
    assert await targets(scene=True) == ()
    assert await _call(database, tracked_creatures, TDO_LOCAL, NOW) == ()


async def test_accepted_value_is_paid_and_old_rows_keep_their_reward(database, monkeypatch):
    await _seed(database, A)
    service = _service(database)
    view = await _give(database, service, "CON_R1_RESTOS")
    assert (view.xp, view.crowns) == (29, 17)
    monkeypatch.setitem(cfg.REWARD_FACTORS, cfg.PAIR, (cfg.REWARD_XP_FACTOR, 1))
    assert (await service.get(A, view.instance_id, now=NOW)).xp == 29
    old = await _give(database, service, "CON_R1_LIMPEZA")
    async with database[1].begin() as session:
        row = await session.get(ContractInstance, old.instance_id)
        row.eligibility_snapshot = {"level": 5}
    assert (await service.get(A, old.instance_id, now=NOW)).xp == 23


async def test_switch_off_offers_only_hunts_and_freezes_new_types(database):
    await _seed(database, A)
    service = _service(database)
    view = await _give(database, service, "CON_R1_LIMPEZA")
    module.set_types_enabled(False)
    board = await service.board(A, now=NOW + timedelta(seconds=1))
    assert all(offer.definition.contract_type == cfg.CACA for offer in board.offers)
    assert await _hunt(database, kills=1, creature="dog_cinereo") == ()
    tomorrow = await service.board(A, now=NOW + timedelta(days=1))
    assert len(tomorrow.offers) == cfg.BOARD_OFFERS
    assert all(offer.definition.contract_type == cfg.CACA for offer in tomorrow.offers)
    module.set_types_enabled(True)
    assert (await _row(database, view.instance_id)).progress == 0


async def test_desbravar_scene_buttons_and_fight_conclude_the_story_contract(
    database, monkeypatch
):
    """Fluxo inteiro: acha a cena, escolhe a luta, vence e o contrato conclui."""
    from asterion.bot.contracts_handlers import ContractFind, contracts_router
    from asterion.domain.combat import allowed_actions
    from tests.test_road_integration import _weak_enemy

    monkeypatch.setattr(cfg, "STORY_PERCENT", 100)
    _weak_enemy(monkeypatch)
    await _seed(database, A)
    service = _service(database)
    now = module.datetime.now(module.UTC)
    view = await _give(database, service, "CON_R1_SINO", now=now)
    find = ContractFind(service)
    assert await find.reopen(A) is None
    scene = await find.roll(A)
    assert (await _char(database, A)).vigor < 100
    assert (await find.reopen(A)).text == scene.text
    handler = contracts_router(service, {}).callback_query.handlers[0].callback

    async def tap(data):
        query = SimpleNamespace(
            data=data, from_user=SimpleNamespace(id=A), message=None, answer=AsyncMock()
        )
        await handler(query)

    option = next(i for i, answer in enumerate(view.definition.answers) if answer.fight)
    buttons = scene.keyboard.inline_keyboard
    await tap(next(b.callback_data for (b,) in buttons if b.callback_data.endswith(f":{option}")))
    answer = await find.reopen(A)
    await tap(answer.keyboard.inline_keyboard[0][0].callback_data)
    road = service.road
    fight = await road.resume(A)
    assert fight.kind == "combat"
    for _ in range(100):
        if fight.kind != "combat":
            break
        action = "art" if "art" in allowed_actions(fight.combat) else "attack"
        fight = await road.action(A, fight.activity_id, fight.combat.version, action)
    assert (await _row(database, view.instance_id)).state == module.COMPLETED
