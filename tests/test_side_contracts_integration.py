"""Secundárias e Contratos juntos: as duas chaves ligadas, pelos botões e pelo Desbravar real."""

import asyncio
from datetime import timedelta
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application import contracts as module
from asterion.application import side_missions as side_app
from asterion.application.contracts import ContractError, ContractService
from asterion.application.road import RoadService
from asterion.application.side_missions import SideMissionService
from asterion.application.world import WorldService
from asterion.bot.contracts_handlers import ContractFind, contracts_router
from asterion.bot.desbravar_finds import SideFind
from asterion.bot.road_ui import render_road
from asterion.bot.side_handlers import side_router
from asterion.bot.world_handlers import world_router
from asterion.domain import contracts_config as cfg
from asterion.infrastructure.db.models import (
    Character,
    ContractInstance,
    ExplorationAttempt,
    HuntContext,
    RewardEvent,
    SideMissionProgress,
)
from tests.test_contracts import A, _char, _row, _seed, _service
from tests.test_contracts_new_types import _give
from tests.test_creation_ui import callback_update
from tests.test_road_integration import _weak_enemy


@pytest.fixture(autouse=True)
def _keys_on():
    module.set_enabled(True)
    module.set_types_enabled(True)
    side_app.set_enabled(True)
    yield
    module.set_enabled(False)
    module.set_types_enabled(False)
    side_app.set_enabled(False)


def _now():
    return module.datetime.now(module.UTC)


async def _fight_to_end(road, actor=A):
    view = await road.resume(actor)
    for _ in range(100):
        if view.kind != "combat":
            return view
        view = await road.action(actor, view.activity_id, view.combat.version, "attack")
    raise AssertionError("a luta não terminou")


class _Bot:
    """Dispatcher com os três roteadores e a última tela mostrada."""

    def __init__(self, database, monkeypatch):
        self.sessions = database[1]
        self.road = RoadService(self.sessions, "ocaso")
        self.contracts = ContractService(self.sessions, "ocaso", self.road)
        self.side = SideMissionService(self.sessions, "ocaso", roll=lambda: 0)
        self.shown = []

        async def capture(_message, screen, _images, **_kwargs):
            self.shown.append(screen)

        for name in ("world_handlers", "side_handlers", "contracts_handlers"):
            monkeypatch.setattr(f"asterion.bot.{name}.present", capture)
        self.bot = Bot("123456:local-test-token")
        self.bot.session.make_request = AsyncMock(return_value=True)
        self.dispatcher = Dispatcher()
        self.dispatcher.include_router(side_router(self.side, self.road, {}, None))
        self.dispatcher.include_router(contracts_router(self.contracts, {}))
        self.dispatcher.include_router(
            world_router(
                WorldService(self.sessions, "ocaso"),
                {},
                self.road,
                side=self.side,
                finds=(SideFind(self.side), ContractFind(self.contracts)),
            )
        )
        self.updates = 0

    async def tap(self, data):
        self.updates += 1
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, update_id=self.updates, actor=A)
        )

    def data(self, label=None, suffix=None):
        return next(
            item.callback_data
            for row in self.shown[-1].keyboard.inline_keyboard
            for item in row
            if (label is None or item.text == label)
            and (suffix is None or item.callback_data.endswith(suffix))
        )

    def labels(self):
        return [b.text for row in self.shown[-1].keyboard.inline_keyboard for b in row]


async def _attempts(sessions):
    async with sessions() as session:
        return len((await session.scalars(select(ExplorationAttempt))).all())


async def test_one_result_per_desbravar_in_the_documented_order(database, monkeypatch):
    monkeypatch.setattr(cfg, "STORY_PERCENT", 100)
    monkeypatch.setattr(cfg, "SEARCH_PERCENT", 100)
    await _seed(database, A)
    bot = _Bot(database, monkeypatch)
    search = await _give(database, bot.contracts, "CON_R1_CARTA", now=_now())
    story = await _give(database, bot.contracts, "CON_R1_SINO", now=_now())
    await bot.side.accept(A, "S1.1", 0)

    await bot.tap("tdo:explore:solo")  # Secundária primeiro
    assert "A Alça" in bot.shown[-1].text
    vigor = (await _char(database, A)).vigor
    assert vigor < 100
    assert (await _row(database, story.instance_id)).progress == 0
    assert (await _row(database, search.instance_id)).progress == 0
    first = bot.shown[-1].text
    await bot.tap("tdo:explore:solo")  # cena parada: reabre sem gastar
    assert bot.shown[-1].text == first
    assert (await _char(database, A)).vigor == vigor
    await bot.tap(bot.data("👣 Seguir o Rastro"))
    await bot.tap(bot.data("👣 Continuar"))
    await bot.tap("tdo:explore:solo")  # agora o Narrativo, antes da Busca
    assert len(bot.labels()) == 3
    assert (await _row(database, search.instance_id)).progress == 0
    assert (await _char(database, A)).vigor < vigor
    assert await _attempts(bot.sessions) == 0

    # Narrativo sem luta: conclui na escolha; botão repetido não muda nada.
    option = next(i for i, a in enumerate(story.definition.answers) if not a.fight)
    pick = bot.data(suffix=f":{option}")
    await bot.tap(pick)
    await bot.tap(pick)
    assert (await _row(database, story.instance_id)).state == module.COMPLETED
    await bot.tap("tdo:explore:solo")  # só então o achado da Busca
    assert (await _row(database, search.instance_id)).state == module.COMPLETED
    assert await _attempts(bot.sessions) == 0


async def test_keys_off_desbravar_and_old_buttons_behave_as_before(database, monkeypatch):
    await _seed(database, A)
    bot = _Bot(database, monkeypatch)
    story = await _give(database, bot.contracts, "CON_R1_SINO", now=_now())
    await bot.side.accept(A, "S1.1", 0)
    module.set_types_enabled(False)
    side_app.set_enabled(False)
    await bot.tap("tdo:explore:solo")
    assert "A Alça" not in bot.shown[-1].text
    shown = len(bot.shown)
    await bot.tap("side:talk:S1.1")
    assert len(bot.shown) == shown
    async with bot.sessions() as session:
        row = (await session.scalars(select(SideMissionProgress))).one()
        assert (row.node, row.misses) == ("find:1", 0)
    assert (await _row(database, story.instance_id)).progress == 0


@pytest.mark.parametrize(
    ("contract", "first_creature"),
    [("CON_R1_RESTOS", None), ("CON_R1_LIMPEZA", None), ("CON_R1_ALFA", "alfa_cinereo")],
)
async def test_real_desbravar_advances_the_new_hunts(
    database, monkeypatch, contract, first_creature
):
    monkeypatch.setattr(cfg, "TRACK_PERCENT", 100)
    monkeypatch.setattr(cfg, "ELITE_TRACK_PERCENT", 0)
    monkeypatch.setattr("asterion.application.road.REGION_PASSAGE_PERCENT", 0)
    monkeypatch.setattr("asterion.application.road.DESBRAVAR_ENCOUNTER_PERCENT", 0)
    monkeypatch.setattr(RoadService, "_roll_hub_discoveries", AsyncMock(return_value=[]))
    _weak_enemy(monkeypatch)
    await _seed(database, A)
    service = _service(database)
    road = service.road
    view = await _give(database, service, contract, now=_now())
    if first_creature:  # garantia: depois de 12 Desbravares
        async with database[1].begin() as session:
            row = await session.get(ContractInstance, view.instance_id)
            row.eligibility_snapshot = {**row.eligibility_snapshot, "explored": 13}
    for _ in range(80):
        state = (await _row(database, view.instance_id)).state
        if state == module.COMPLETED:
            break
        seen = await road.explore(A)
        if seen is None or seen.kind != "combat":
            if seen is not None and seen.attempt_id:
                await road.acknowledge_result(A, seen.attempt_id)
            continue
        if first_creature:
            async with database[1]() as session:
                context = (await session.scalars(select(HuntContext))).all()[-1]
                assert context.creature_id == first_creature
        done = await _fight_to_end(road)
        await road.acknowledge_result(A, done.attempt_id)
    row = await _row(database, view.instance_id)
    assert (row.state, row.progress) == (module.COMPLETED, row.target)


@pytest.mark.parametrize("win", [True, False])
async def test_story_contract_fight_defeat_and_expiry(database, monkeypatch, win):
    monkeypatch.setattr(cfg, "STORY_PERCENT", 100)
    if win:
        _weak_enemy(monkeypatch)
    await _seed(database, A)
    bot = _Bot(database, monkeypatch)
    view = await _give(database, bot.contracts, "CON_R1_SINO", now=_now())
    await bot.tap("tdo:explore:solo")
    option = next(i for i, a in enumerate(view.definition.answers) if a.fight)
    await bot.tap(bot.data(suffix=f":{option}"))
    go = bot.data("👣 Continuar")
    await asyncio.gather(bot.tap(go), bot.tap(go))
    assert await _attempts(bot.sessions) == 1
    if not win:
        from tests.test_story_act1 import _finish

        monkeypatch.setattr("tests.test_story_act1.ACTOR", A)
        done = await _finish(bot.sessions, bot.road, win=False)
        assert done.kind != "combat" and "Contrato Concluído" not in render_road(done).text
        row = await _row(database, view.instance_id)
        assert (row.state, row.eligibility_snapshot["node"]) == (module.IN_PROGRESS, "answer")
        return
    # Expira (06h) durante a luta: quem começou antes ainda conclui.
    async with bot.sessions.begin() as session:
        attempt = (await session.scalars(select(ExplorationAttempt))).one()
        row = await session.get(ContractInstance, view.instance_id)
        row.expires_at = attempt.created_at + timedelta(milliseconds=1)
    done = await _fight_to_end(bot.road)
    assert "Contrato Concluído" in render_road(done).text
    assert (await _row(database, view.instance_id)).state == module.COMPLETED


async def test_expired_scene_disappears_and_its_old_button_pays_nothing(database, monkeypatch):
    monkeypatch.setattr(cfg, "STORY_PERCENT", 100)
    await _seed(database, A)
    service = _service(database)
    view = await _give(database, service, "CON_R1_SINO", now=_now())
    scene = await service.search(A)
    later = view.expires_at + timedelta(seconds=1)
    assert await service.reopen(A, now=later) is None
    with pytest.raises(ContractError) as exc:
        await service.choose(A, view.instance_id, scene.view.version, 0, now=later)
    assert exc.value.code == "expired"


async def test_daily_limit_and_single_payment_with_simultaneous_clicks(database):
    await _seed(database, A)
    service = _service(database)
    board = await service.board(A)
    offers = [o for o in board.offers if o.definition.contract_type not in cfg.DAILY_TYPE_LIMIT]
    offers = offers[:5]
    results = await asyncio.gather(
        *(service.accept(A, o.instance_id, o.version) for o in offers), return_exceptions=True
    )
    taken = [r for r in results if not isinstance(r, Exception)]
    assert len(taken) == min(3, len(offers))
    assert all(r.code == "limit" for r in results if isinstance(r, Exception))
    async with database[1].begin() as session:
        row = await session.get(ContractInstance, taken[0].instance_id)
        row.state, row.progress = module.COMPLETED, row.target
    view = await service.get(A, taken[0].instance_id)
    paid = await asyncio.gather(
        *(service.claim(A, view.instance_id, view.version) for _ in range(3)),
        return_exceptions=True,
    )
    assert sum(not isinstance(r, Exception) for r in paid) == 1
    async with database[1]() as session:
        assert len((await session.scalars(select(RewardEvent))).all()) == 1
        assert (await session.scalar(select(Character.crowns))) == 100 + view.crowns


async def test_victory_of_a_side_scene_fight_offers_continue(database, monkeypatch):
    _weak_enemy(monkeypatch)
    await _seed(database, A)
    bot = _Bot(database, monkeypatch)
    await bot.side.accept(A, "S1.1", 0)
    await bot.tap("tdo:explore:solo")
    await bot.tap(bot.data("🧺 Virar a Caixa"))
    await bot.tap(bot.data("👣 Continuar"))
    done = await _fight_to_end(bot.road)
    labels = [b.text for row in render_road(done).keyboard.inline_keyboard for b in row]
    assert "👣 Continuar" in labels, labels


@pytest.mark.parametrize("mission", ["S1.1", "S1.2"])
async def test_continue_after_the_fight_follows_the_mission(database, monkeypatch, mission):
    """Com segunda cena, ela abre sem outro Desbravar; sem ela, volta à Aventura."""
    from asterion.domain import side_missions as side

    _weak_enemy(monkeypatch)
    await _seed(database, A)
    bot = _Bot(database, monkeypatch)
    await bot.side.accept(A, mission, 0)
    await bot.tap("tdo:explore:solo")
    scenes = side.catalog()[mission]["scenes"]
    await bot.tap(bot.data(next(o["label"] for o in scenes["2"] if o["fight"])))
    await bot.tap(bot.data("👣 Continuar"))
    assert "side:next" in {
        b.callback_data
        for row in render_road(await _fight_to_end(bot.road)).keyboard.inline_keyboard
        for b in row
    }
    await bot.tap("side:next")
    attempts = await _attempts(bot.sessions)
    if "3" in scenes:
        assert set(bot.labels()) >= {o["label"] for o in scenes["3"]}
    else:
        assert not any(o["label"] in bot.labels() for o in scenes["2"])
    assert attempts == 1


async def test_trainer_menu_after_accepting_keeps_the_training_state(database, monkeypatch):
    from asterion.bot.refuge_ui import render_darian

    calls = []

    async def menu(_trainers, _professions, actor, region_key):
        calls.append((actor, region_key))
        return render_darian(region_key=region_key)

    monkeypatch.setattr("asterion.bot.side_handlers.trainer_menu", menu)
    await _seed(database, A)
    bot = _Bot(database, monkeypatch)
    await bot.tap("side:accept:S1.2:0")
    assert calls == [(A, "tdo")]


async def test_story_contract_fight_uses_the_normal_draw(database, monkeypatch):
    """O Narrativo não fixa o inimigo: a luta é a normal da Região."""
    monkeypatch.setattr(cfg, "STORY_PERCENT", 100)
    await _seed(database, A)
    bot = _Bot(database, monkeypatch)
    view = await _give(database, bot.contracts, "CON_R1_SINO", now=_now())
    scenes = []
    explore = bot.road.explore

    async def spy(actor, **kwargs):
        scenes.append(kwargs.get("scene"))
        return await explore(actor, **kwargs)

    monkeypatch.setattr(bot.road, "explore", spy)
    await bot.tap("tdo:explore:solo")
    option = next(i for i, a in enumerate(view.definition.answers) if a.fight)
    await bot.tap(bot.data(suffix=f":{option}"))
    await bot.tap(bot.data("👣 Continuar"))
    assert scenes[-1].owner == "contract" and scenes[-1].creature_id is None
