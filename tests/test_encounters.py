"""Encontros do Desbravar: catálogo, sorteio, prêmios, luta e botões."""

import asyncio
import random
import re
from collections import Counter
from html import unescape
from unittest.mock import AsyncMock

import pytest
from aiogram import Bot, Dispatcher
from sqlalchemy import select

from asterion.application.encounters import EncounterService, EncounterView, Gains, _goods
from asterion.application.knowledge_catalog import CODEX_BY_ID, CODEX_FRAGMENTS
from asterion.application.road import REFUGE, VDE_VIGILIA
from asterion.bot.encounter_handlers import EncounterFind, encounter_router
from asterion.bot.encounter_ui import render_encounter, render_ware
from asterion.bot.explore_event_texts import EVENT_TEXTS
from asterion.bot.road_ui import _RECORD_TEXTS
from asterion.bot.ui_format import blocks
from asterion.domain import encounters as enc
from asterion.domain.consumables import CONSUMABLE_CATALOG
from asterion.domain.encounters import EncounterError
from asterion.domain.vigor import vigor_xp
from asterion.infrastructure.db.models import (
    Character,
    CodexFragment,
    ConsumableStack,
    EncounterProgress,
    EquipmentItem,
    GameActivity,
    MaterialStack,
    RewardEvent,
    WorldState,
)
from scripts.check_encounters import check
from tests.test_creation_ui import callback_update
from tests.test_story_act1 import ACTOR, _finish, _start


@pytest.mark.parametrize("region", enc.REGIONS)
def test_catalog_follows_the_format_and_every_screen_fits(region):
    assert check(region) == []
    for row in enc.of_region(region):
        for truth, data in enumerate(row["truths"]):
            prices = (99_999, 99_999) if row["kind"] == "mercador" else None
            goods = ()
            if prices:
                open_ = {"id": row["id"], "truth": truth, "seed": "a" * 32}
                goods = _goods(open_)
            view = EncounterView(
                row["id"], truth, 1, REFUGE, prices=prices, goods=goods, crowns=10**7
            )
            screens = [render_encounter(view)]
            screens += [render_ware(view, index) for index in (0, 1)] if prices else []
            assert data["clue"] in unescape(screens[0].text)
            assert all(_caption(screen.text) <= 1024 for screen in screens)
            for index, result in enumerate(data["results"]):
                gains = Gains(
                    xp=9999,
                    crowns=9999,
                    items=[("material", f"material.x.{n}", 1) for n in range(3)],
                    equipment=("Nome Comprido de Equipamento", "Lendário"),
                    paid=9999 if prices else 0,
                    hurt=9999,
                    toll=9999,
                    level=60,
                )
                view = EncounterView(row["id"], truth, 1, REFUGE, index, gains=gains)
                shown = render_encounter(view).text
                assert _caption(shown) <= 1024 and "{" not in shown
                if result["type"] == "codex":
                    assert result["fragment"] in CODEX_FRAGMENTS
                    assert enc.CODEX_ENTRY[result["fragment"]] in CODEX_BY_ID


def _caption(text: str) -> int:
    """Tamanho da legenda como o Telegram conta: sem as marcas e em UTF-16."""
    return len(unescape(re.sub(r"<[^>]+>", "", text)).encode("utf-16-le")) // 2


def test_a_loss_is_told_in_the_narration_and_disappears_when_it_is_zero():
    for kind, field, words in (("hurt", "hurt", "de HP"), ("toll", "toll", "Coroas")):
        encounter, truth, index, _ = _where("tdo", kind)[0]
        lost = EncounterView(encounter, truth, 1, REFUGE, index, gains=Gains(**{field: 1234}))
        assert f"Você perdeu 1.234 {words}.</i>" in render_encounter(lost).text
        spared = EncounterView(encounter, truth, 1, REFUGE, index, gains=Gains())
        assert "Você perdeu" not in render_encounter(spared).text


def test_every_screen_of_a_scene_keeps_the_same_art():
    """Tocar num botão não pode trocar a versão da arte."""
    encounter, truth, index, _ = _where("tdo", "buy_potion")[0]
    view = EncounterView(
        encounter,
        truth,
        1,
        REFUGE,
        prices=(10, 5),
        goods=(("consumable", next(iter(CONSUMABLE_CATALOG)), 1),),
        seed="abc",
    )
    screens = [render_encounter(view), render_ware(view, 0), render_ware(view, 1)]
    assert {screen.media_seed for screen in screens} == {"abc"}


def test_every_rewritten_event_still_exists():
    assert set(_RECORD_TEXTS) == set(EVENT_TEXTS)


def test_draw_follows_the_weights_and_the_guarantee():
    assert not enc.found(8, 15) and enc.found(0, 14) and enc.found(9, 99)
    rng = random.Random(7)
    kinds = Counter(enc.pick("tdo", (), (), (), rng)[0]["kind"] for _ in range(20_000))
    for kind, weight in enc.KIND_WEIGHTS.items():
        assert abs(kinds[kind] / 200 - weight) < 2


def test_draw_never_runs_dry_and_respects_once_only_recent_and_reunion():
    rng = random.Random(3)
    for region in enc.REGIONS:
        done, recent, marks, seen = [], [], [], []
        reunion = next(row for row in enc.of_region(region) if "requires" in row)
        for step in range(400):
            if step == 200:
                assert reunion["id"] not in seen
                marks = reunion["requires"]
            row, truth = enc.pick(region, marks, done, recent, rng)
            assert row["id"] not in seen[-enc.RECENT_LIMIT :]
            assert truth < len(row["truths"])
            if enc.once_only(row):
                assert row["id"] not in seen
                done.append(row["id"])
            recent = enc.remember(recent, row["id"])
            seen.append(row["id"])
        assert set(seen) == {row["id"] for row in enc.of_region(region)}


def test_losses_have_a_floor():
    assert enc.toll(10, 3) == 3 and enc.toll(10, 0) == 0
    assert enc.hurt(500, 1000) == 100
    assert enc.hurt(40, 1000) == 39 and enc.hurt(1, 1000) == 0 and enc.hurt(0, 1000) == 0


async def _setup(database, level=8):
    character_id, sessions, _story, road = await _start(database, level=level)
    async with sessions.begin() as session:
        (await session.get(Character, character_id)).crowns = 1000
    return character_id, sessions, EncounterService(sessions, "ocaso"), road


async def _open(sessions, character_id, encounter, truth, *, penalized=False, seed="a" * 32):
    async with sessions.begin() as session:
        row = await session.get(EncounterProgress, character_id)
        if row is None:
            row = EncounterProgress(
                character_id=character_id, misses=0, marks=[], done=[], recent={}, state_version=0
            )
            session.add(row)
        row.open = {
            "id": encounter,
            "truth": truth,
            "seed": seed,
            "penalized": penalized,
            "choice": None,
        }


def _where(region, kind):
    """(id, verdade, opção, resultado) de todo resultado de um tipo na Região."""
    return [
        (row["id"], truth, index, result)
        for row in enc.of_region(region)
        for truth, data in enumerate(row["truths"])
        for index, result in enumerate(data["results"])
        if result["type"] == kind
    ]


@pytest.mark.asyncio
async def test_search_spends_vigor_keeps_the_scene_and_guarantees_the_tenth(database):
    character_id, sessions, _service, _road = await _setup(database)

    class Unlucky(random.Random):
        def randrange(self, *args):
            return 99 if args == (100,) else super().randrange(*args)

    service = EncounterService(sessions, "ocaso", rng=Unlucky(1))
    async with sessions() as session:
        vigor = (await session.get(Character, character_id)).vigor
    found = [await service.search(ACTOR) for _ in range(10)]
    assert [view is not None for view in found] == [False] * 9 + [True]
    async with sessions() as session:
        assert (await session.get(Character, character_id)).vigor == vigor - 1
    again = await service.reopen(ACTOR)
    assert (again.encounter, again.truth) == (found[-1].encounter, found[-1].truth)
    assert again.seed == found[-1].seed != ""
    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = VDE_VIGILIA
    assert await service.reopen(ACTOR) is None
    with pytest.raises(EncounterError, match="far_away"):
        await service.choose(ACTOR, again.version, 0)


@pytest.mark.asyncio
async def test_two_clicks_pay_once(database):
    character_id, sessions, service, _road = await _setup(database)
    encounter, truth, index, result = next(
        item for item in _where("tdo", "medium") if "mark" in item[3]
    )
    await _open(sessions, character_id, encounter, truth)
    done = await asyncio.gather(
        *(service.choose(ACTOR, 0, index) for _ in range(2)), return_exceptions=True
    )
    assert sorted(isinstance(item, EncounterError) for item in done) == [False, True]
    gains = next(item for item in done if isinstance(item, EncounterView)).gains
    async with sessions() as session:
        character = await session.get(Character, character_id)
        assert character.crowns == 1000 + gains.crowns and gains.crowns > 0
        assert len((await session.scalars(select(RewardEvent))).all()) == 1
        row = await session.get(EncounterProgress, character_id)
        assert row.open is None and row.marks == [result["mark"]]
        stacks = (await session.scalars(select(MaterialStack))).all()
        assert sum(stack.quantity for stack in stacks) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("region", enc.REGIONS)
async def test_every_outcome_is_delivered_in_every_region(database, region):
    character_id, sessions, service, _road = await _setup(
        database, level=enc.REGION_LEVELS[region][0]
    )
    from asterion.domain.region_hubs import REGION_HUBS

    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = (
            REFUGE if region == "tdo" else REGION_HUBS[region].hub
        )
    kinds = ("calm", "small", "medium", "great", "toll", "hurt", "codex")
    kinds += ("buy_potion", "buy_materials", "buy_mystery")
    for step, kind in enumerate(kinds):
        for encounter, truth, index, _result in _where(region, kind)[:1]:
            await _open(sessions, character_id, encounter, truth, seed=f"{step:032x}")
            async with sessions() as session:
                row = await session.get(EncounterProgress, character_id)
                before = await session.get(Character, character_id)
            view = await service.choose(ACTOR, row.state_version, index)
            assert view.seed == f"{step:032x}"
            async with sessions() as session:
                after = await session.get(Character, character_id)
            gains = view.gains
            assert after.crowns == before.crowns + gains.crowns - gains.paid - gains.toll
            if gains.level is None:
                assert after.hp == before.hp - gains.hurt
            if kind == "codex":
                assert gains.codex
            if kind in {"calm", "small", "medium", "great", "codex"}:
                assert gains.xp > 0
            render_encounter(view)
    async with sessions() as session:
        assert len((await session.scalars(select(CodexFragment))).all()) == 1


@pytest.mark.asyncio
async def test_merchant_stall_shows_the_ware_before_charging(database, monkeypatch):
    character_id, sessions, service, road = await _setup(database)
    shown = []

    async def capture(_message, screen, _images, **_kwargs):
        shown.append(screen)

    monkeypatch.setattr("asterion.bot.encounter_handlers.present", capture)
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    dispatcher = Dispatcher()
    dispatcher.include_router(encounter_router(service, road, {}))

    async def press(screen, row, update_id):
        data = screen.keyboard.inline_keyboard[row][0].callback_data
        update = callback_update(data, update_id=update_id, actor=ACTOR)
        await dispatcher.feed_raw_update(bot, update)

    async def crowns():
        async with sessions() as session:
            return (await session.get(Character, character_id)).crowns

    kinds = ("buy_potion", "buy_materials")
    encounter, truth, _, _ = next(item for kind in kinds for item in _where("tdo", kind))
    await _open(sessions, character_id, encounter, truth)
    stall = await EncounterFind(service).reopen(ACTOR)
    view = await service.reopen(ACTOR)
    await press(stall, 0, 1)
    assert await crowns() == 1000 and "✅ Confirmar" in str(shown[-1].keyboard)
    await press(shown[-1], 1, 2)
    assert shown[-1].text == stall.text
    await press(stall, 0, 3)
    confirm = shown[-1]
    await press(confirm, 0, 4)
    assert await crowns() == 1000 - view.prices[0]
    assert "Compra" not in shown[-1].text
    await press(confirm, 0, 5)  # toque repetido não cobra de novo
    assert await crowns() == 1000 - view.prices[0]


@pytest.mark.asyncio
async def test_equipment_of_the_region_reaches_the_inventory(database):
    character_id, sessions, service, _road = await _setup(database)
    seed = next(
        s for n in range(500)
        if random.Random(f"{(s := f'{n:032x}')}:equipment").randrange(100) < 15
    )
    encounter, truth, index, _ = _where("tdo", "great")[0]
    await _open(sessions, character_id, encounter, truth, seed=seed)
    gains = (await service.choose(ACTOR, 0, index)).gains
    async with sessions() as session:
        names = [
            item.item_name for item in (await session.scalars(select(EquipmentItem))).all()
        ]
    assert gains.equipment[0] in names


@pytest.mark.asyncio
async def test_no_vigor_halves_and_no_crowns_refuses_the_purchase(database):
    character_id, sessions, service, _road = await _setup(database)
    encounter, truth, index, _ = _where("tdo", "calm")[0]
    await _open(sessions, character_id, encounter, truth, penalized=True)
    gains = (await service.choose(ACTOR, 0, index)).gains
    assert gains.xp == vigor_xp(enc.xp_for("calm", 8), True)

    encounter, truth, index, _ = _where("tdo", "buy_mystery")[0]
    await _open(sessions, character_id, encounter, truth)
    async with sessions.begin() as session:
        (await session.get(Character, character_id)).crowns = 1
    with pytest.raises(EncounterError, match="crowns"):
        await service.choose(ACTOR, 1, index)
    assert (await service.reopen(ACTOR)).encounter == encounter  # a cena continua aberta


@pytest.mark.asyncio
@pytest.mark.parametrize("win", [True, False])
async def test_fight_closes_the_scene_when_it_starts(database, win):
    character_id, sessions, service, road = await _setup(database)
    encounter, truth, index, _ = _where("tdo", "fight")[0]
    await _open(sessions, character_id, encounter, truth)
    view = await service.choose(ACTOR, 0, index)
    assert view.fight is not None and view.gains is None
    assert (await service.reopen(ACTOR)).fight == view.fight  # ainda não lutou
    fight = await service.fight(ACTOR, view.version)
    started = await road.explore(ACTOR, scene=fight)
    assert started.kind == "combat"
    with pytest.raises(EncounterError):
        await service.fight(ACTOR, view.version)
    done = await _finish(sessions, road, win=win)
    if win:
        await road.acknowledge_result(ACTOR, done.attempt_id)
        assert await road.explore(ACTOR, scene=fight) is None  # clique antigo
    async with sessions() as session:
        assert (await session.get(EncounterProgress, character_id)).open is None
        assert len((await session.scalars(select(GameActivity))).all()) == 1


@pytest.mark.asyncio
async def test_buttons_from_the_scene_to_the_fight(database, monkeypatch):
    character_id, sessions, service, road = await _setup(database)
    shown = []

    async def capture(_message, screen, _images, **_kwargs):
        shown.append(screen)

    monkeypatch.setattr("asterion.bot.encounter_handlers.present", capture)
    bot = Bot("123456:local-test-token")
    bot.session.make_request = AsyncMock(return_value=True)
    dispatcher = Dispatcher()
    dispatcher.include_router(encounter_router(service, road, {}))
    encounter, truth, index, _ = _where("tdo", "fight")[0]
    await _open(sessions, character_id, encounter, truth)
    screen = await EncounterFind(service).reopen(ACTOR)
    assert enc.get(encounter)["name"] in screen.text and "🔎" not in screen.text
    data = screen.keyboard.inline_keyboard[index][0].callback_data
    await dispatcher.feed_raw_update(bot, callback_update(data, update_id=1, actor=ACTOR))
    button = shown[-1].keyboard.inline_keyboard[0][0]
    assert button.text == "⚔️ Lutar"
    await dispatcher.feed_raw_update(bot, callback_update(data, update_id=2, actor=ACTOR))
    assert len(shown) == 1  # clique repetido só avisa
    await dispatcher.feed_raw_update(
        bot, callback_update(button.callback_data, update_id=3, actor=ACTOR)
    )
    assert len(shown) == 2
    assert blocks(shown[-1].text)


@pytest.mark.asyncio
async def test_merchant_sells_one_elixir_without_ending_the_scene(database):
    character_id, sessions, service, _road = await _setup(database)
    encounter, truth, _, _ = _where("tdo", "buy_potion")[0]
    await _open(sessions, character_id, encounter, truth)
    view = await service.reopen(ACTOR)
    assert view.elixir and view.elixir.startswith("consumable.elixir_")

    after = await service.buy_elixir(ACTOR, view.version)

    assert after.elixir is None and after.prices
    async with sessions() as session:
        assert (await session.get(Character, character_id)).crowns == 965
        stack = await session.scalar(
            select(ConsumableStack).where(ConsumableStack.consumable_id == view.elixir)
        )
    assert stack.quantity == 1
    with pytest.raises(EncounterError):
        await service.buy_elixir(ACTOR, after.version)
