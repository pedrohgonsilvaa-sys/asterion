"""Entrega 2b: o Desbravar é PvPvE na Região (decisões do autor de 2026-11-29)."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest
from aiogram.dispatcher.event.bases import SkipHandler
from sqlalchemy import select

from asterion.application.pvpve import _deadline
from asterion.application.road import CAMARA
from asterion.bot.pvpve_handlers import pvpve_router
from asterion.bot.pvpve_ui import PvpveCombatCallback
from asterion.bot.road_ui import render_road
from asterion.infrastructure.db.models import (
    Character,
    ExplorationAttempt,
    PvpveCollision,
    PvpveQueue,
    WorldState,
)
from tests.test_pvpve_integration import ACTORS, _collision_for, _seed_hunters


def test_pvpve_cooldowns_follow_the_author_decision():
    from asterion.application import pvpve

    assert pvpve.PVP_COOLDOWN == timedelta(minutes=2)
    assert pvpve.REMATCH_COOLDOWN == timedelta(minutes=5)
    assert pvpve.DOMAIN_COOLDOWN == timedelta(minutes=15)
    assert pvpve.SEARCH_WINDOW == timedelta(seconds=20)


def test_desbravar_encounter_chance_is_half_of_the_fights():
    import asterion.application.road as road_module

    # O conftest zera a chance nos testes; o valor do jogo é 50%.
    assert "DESBRAVAR_ENCOUNTER_PERCENT = 50" in open(
        road_module.__file__, encoding="utf-8"
    ).read()


def test_region_locals_group_the_whole_region():
    from asterion.application.pvpve import _region_local_ids
    from asterion.domain.road import (
        BOSQUE_LOCATION,
        CHARNECA_LOCATION,
        ROAD_LOCATION,
        RUINS_LOCATION,
        VDE_GARGANTA_LOCATION,
    )

    tdo = set(_region_local_ids(CHARNECA_LOCATION))
    assert {ROAD_LOCATION, CHARNECA_LOCATION, BOSQUE_LOCATION, RUINS_LOCATION} <= tdo
    assert VDE_GARGANTA_LOCATION not in tdo


@pytest.mark.asyncio
async def test_desbravar_in_different_locals_of_the_region_cross_paths(database, monkeypatch):
    import asterion.application.road as road_module

    monkeypatch.setattr(road_module, "DESBRAVAR_ENCOUNTER_PERCENT", 100)
    monkeypatch.setattr(
        road_module,
        "_explore_result",
        lambda *args: ("combat", "explore.tdo.estrada.combat.dog_cinereo", "Cão"),
    )
    characters, road = await _seed_hunters(database)
    async with database[1].begin() as session:
        (await session.get(WorldState, characters[ACTORS[1]])).location = CAMARA

    # Um rival está na busca; o Desbravar de outro Local da mesma
    # Região (Câmara, com o perfil das Ruínas) cruza caminhos na hora.
    await _someone_nearby(database, characters[ACTORS[1]])
    waiting = await road.explore(ACTORS[0])
    assert waiting is not None and waiting.kind == "pvpve_search"

    second = await road.explore(ACTORS[1])
    assert second is not None and second.kind == "combat"
    assert second.combat_context == "pvpve"
    collision = await _collision_for(database, characters[ACTORS[0]])
    assert collision is not None and collision.status == "active"


def _always_a_fight(monkeypatch):
    import asterion.application.road as road_module

    monkeypatch.setattr(road_module, "DESBRAVAR_ENCOUNTER_PERCENT", 100)
    monkeypatch.setattr(
        road_module,
        "_explore_result",
        lambda *args: ("combat", "explore.tdo.estrada.combat.dog_cinereo", "Cão"),
    )


async def _someone_nearby(database, character_id, *, ago=timedelta(seconds=30)):
    """Registra que este jogador desbravou a Região há pouco."""
    async with database[1].begin() as session:
        session.add(
            ExplorationAttempt(
                character_id=character_id,
                local_id="tdo.location.bosque_calcinado",
                ruleset_version="test",
                seed="nearby",
                category="resource",
                result_id="test.nearby",
                status="completed",
                result_acknowledged=True,
                created_at=datetime.now(UTC) - ago,
            )
        )


async def _clash(database, monkeypatch):
    """Dois jogadores que se encontraram pelo Desbravar."""
    _always_a_fight(monkeypatch)
    characters, road = await _seed_hunters(database)
    await _someone_nearby(database, characters[ACTORS[1]])
    await road.explore(ACTORS[0])
    await road.explore(ACTORS[1])
    collision = await _collision_for(database, characters[ACTORS[0]])
    return road, collision, _deadline(collision.combat_snapshot["pvpve_round"])


@pytest.mark.asyncio
async def test_search_without_rival_continues_the_same_desbravar(database, monkeypatch):
    _always_a_fight(monkeypatch)
    characters, road = await _seed_hunters(database)
    await _someone_nearby(database, characters[ACTORS[1]])

    search = await road.explore(ACTORS[0])
    assert search is not None and search.kind == "pvpve_search"
    screen = render_road(search)
    assert screen.timer == f"pvpve:{search.activity_id.hex}"
    again = await road.explore(ACTORS[0])  # segundo clique não abre outra busca
    assert again.kind == "pvpve_search" and again.activity_id == search.activity_id

    assert [row[0].text for row in screen.keyboard.inline_keyboard] == ["↩️ Retornar"]

    async with database[1].begin() as session:
        queue = await session.get(PvpveQueue, search.pvpve_queue_id)
        queue.created_at -= timedelta(seconds=20)
        queue.expires_at -= timedelta(seconds=20)
    fight = await road.resume(ACTORS[0])
    assert fight.kind == "combat" and fight.combat_context != "pvpve"
    duplicate = await road.resume(ACTORS[0])
    assert duplicate.kind == "combat" and duplicate.activity_id == fight.activity_id
    async with database[1]() as session:
        queue = await session.get(PvpveQueue, search.pvpve_queue_id)
        assert queue.status == "expired"
        attempts = (
            await session.scalars(
                select(ExplorationAttempt).where(ExplorationAttempt.seed != "nearby")
            )
        ).all()
        assert [row.seed for row in attempts] == [search.pvpve_queue_id.hex]


@pytest.mark.asyncio
async def test_expired_search_continues_alone_without_an_open_screen(database, monkeypatch):
    _always_a_fight(monkeypatch)
    characters, road = await _seed_hunters(database)
    await _someone_nearby(database, characters[ACTORS[1]])
    search = await road.explore(ACTORS[0])
    assert await road.pvpve.run_maintenance() == 0
    async with database[1].begin() as session:
        queue = await session.get(PvpveQueue, search.pvpve_queue_id)
        queue.created_at -= timedelta(seconds=30)
        queue.expires_at -= timedelta(seconds=30)
    assert await road.pvpve.run_maintenance() == 1
    view = await road.resume(ACTORS[0])
    assert view.kind == "combat" and view.combat_context != "pvpve"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("levels", "meets"), [((10, 11), False), ((11, 60), True), ((1, 10), True)]
)
async def test_hidden_level_band_separates_who_outgrew_the_region(
    database, monkeypatch, levels, meets
):
    _always_a_fight(monkeypatch)
    characters, road = await _seed_hunters(database)
    async with database[1].begin() as session:
        for actor, level in zip(ACTORS[:2], levels, strict=True):
            (await session.get(Character, characters[actor])).level = level
    await _someone_nearby(database, characters[ACTORS[1]])
    first = await road.explore(ACTORS[0])
    assert first.kind == ("pvpve_search" if meets else "combat")
    second = await road.explore(ACTORS[1])
    assert second.kind == "combat"
    assert (second.combat_context == "pvpve") is meets


@pytest.mark.asyncio
@pytest.mark.parametrize("ago", (None, timedelta(minutes=6)))
async def test_nobody_nearby_means_no_search_at_all(database, monkeypatch, ago):
    _always_a_fight(monkeypatch)
    characters, road = await _seed_hunters(database)
    if ago is not None:
        await _someone_nearby(database, characters[ACTORS[1]], ago=ago)
    view = await road.explore(ACTORS[0])
    assert view.kind == "combat" and view.combat_context != "pvpve"
    async with database[1]() as session:
        assert await session.scalar(select(PvpveQueue)) is None


@pytest.mark.asyncio
async def test_winner_may_leave_without_facing_the_prey(database, monkeypatch):
    road, collision, deadline = await _clash(database, monkeypatch)
    for _ in range(2):
        view = await road.resume(ACTORS[0])
        await road.action(ACTORS[0], view.activity_id, view.state_version, "attack")
        late = deadline + timedelta(seconds=1)
        await road.pvpve.resolve_overdue(collision.id, now=late)
        deadline = late + timedelta(seconds=30)
    won = await road.resume(ACTORS[0])
    assert won.kind == "pvpve_victory"
    assert [row[0].text for row in render_road(won).keyboard.inline_keyboard] == [
        "👣 Seguir o Rastro",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]
    await road.pvpve.leave_prey(ACTORS[1], won.activity_id)  # não é dele: nada muda
    assert (await road.resume(ACTORS[0])).kind == "pvpve_victory"
    # O clique em Menu Principal desta tela larga a presa e deixa o menu abrir normalmente.
    handler = next(
        item.callback
        for item in pvpve_router(road, {}).callback_query.handlers
        if item.callback.__name__ == "leave_prey"
    )
    user = SimpleNamespace(id=ACTORS[0])
    old = SimpleNamespace(from_user=user, message=SimpleNamespace(reply_markup=None))
    with pytest.raises(SkipHandler):  # menu clicado em outra mensagem não larga a presa
        await handler(old)
    assert (await road.resume(ACTORS[0])).kind == "pvpve_victory"
    query = SimpleNamespace(
        from_user=user, message=SimpleNamespace(reply_markup=render_road(won).keyboard)
    )
    for _ in range(2):  # segundo clique não muda nada
        with pytest.raises(SkipHandler):
            await handler(query)
        assert (await road.resume(ACTORS[0])).kind == "refuge"
    async with database[1]() as session:
        winner = await session.get(Character, won.character_id)
        assert winner.vigor == 100 and winner.crowns == 0


@pytest.mark.asyncio
async def test_leaving_is_refused_once_the_prey_fight_started(database, monkeypatch):
    road, collision, deadline = await _clash(database, monkeypatch)
    for _ in range(2):
        view = await road.resume(ACTORS[0])
        await road.action(ACTORS[0], view.activity_id, view.state_version, "attack")
        late = deadline + timedelta(seconds=1)
        await road.pvpve.resolve_overdue(collision.id, now=late)
        deadline = late + timedelta(seconds=30)
    won = await road.resume(ACTORS[0])
    await road.pvpve.begin_prey(ACTORS[0], won.activity_id)
    await road.pvpve.leave_prey(ACTORS[0], won.activity_id)
    assert (await road.resume(ACTORS[0])).kind == "combat"


@pytest.mark.parametrize(
    ("seconds", "filled"), [(0, 0), (1.9, 0), (2, 1), (7, 3), (19.8, 9), (20, 10), (30, 10)]
)
def test_search_bar_has_ten_blocks_and_fills_with_time(seconds, filled):
    from asterion.application.pvpve import SEARCH_WINDOW, PvpveService

    start = datetime(2026, 12, 23, tzinfo=UTC)
    queue = SimpleNamespace(
        id=uuid4(),
        local_id="tdo.location.bosque_calcinado",
        created_at=start,
        expires_at=start + SEARCH_WINDOW,
    )
    someone = SimpleNamespace(id=uuid4(), name="A", vigor=1, max_vigor=1, hp=1, max_hp=1)
    activity = SimpleNamespace(id=uuid4(), state_version=0)
    now = start + timedelta(seconds=seconds)
    view = PvpveService._queue_view(None, someone, activity, queue, now)
    assert render_road(view).text.startswith("🌲 <b>Bosque Calcinado</b>\n")
    assert render_road(view).text.endswith("\n" + "🟦" * filled + "⬜" * (10 - filled))


def test_every_ocaso_local_has_its_own_search_text():
    from asterion.application.pvpve import _location_label, _region_local_ids
    from asterion.bot.pvpve_ui import SEARCH_TEXTS
    from asterion.domain.road import ROAD_LOCATION

    for local_id in _region_local_ids(ROAD_LOCATION):
        label = _location_label(local_id)
        assert len(SEARCH_TEXTS[label]) == 3
        for text in SEARCH_TEXTS[label]:
            assert label in text.split("\n\n")[0]
            assert text.count("\n\n") == 2
            assert 55 <= len(text.split()) <= 90


@pytest.mark.asyncio
async def test_each_player_sees_the_fight_from_their_own_side(database, monkeypatch):
    road, _, _ = await _clash(database, monkeypatch)
    for actor in ACTORS[:2]:
        view = await road.resume(actor)
        assert view.combat.fighters[view.combat_actor_key].id == view.character_id.hex
        screen = render_road(view)
        assert screen.text.count("⏳") == 2
        labels = [row[0].text for row in screen.keyboard.inline_keyboard]
        assert labels[:2] == ["⚔️ Atacar", "🛡️ Defender"]
        for row in screen.keyboard.inline_keyboard:
            PvpveCombatCallback.unpack(row[0].callback_data)
            assert len(row[0].callback_data.encode()) <= 64


@pytest.mark.asyncio
async def test_absent_rival_loses_after_two_missed_rounds(database, monkeypatch):
    road, collision, deadline = await _clash(database, monkeypatch)
    for number in (1, 2):
        view = await road.resume(ACTORS[0])
        assert view.kind == "combat"
        await road.pvpve.action_intent(
            ACTORS[0], view.activity_id, view.state_version, 1, "x"
        )
        assert not await road.pvpve.resolve_overdue(
            collision.id, now=deadline - timedelta(seconds=1)
        )
        late = deadline + timedelta(seconds=1)
        assert await road.pvpve.resolve_overdue(collision.id, now=late)
        deadline = late + timedelta(seconds=30)
        assert number in (1, 2)
    assert (await road.resume(ACTORS[0])).kind == "pvpve_victory"
    assert (await road.resume(ACTORS[1])).kind == "hunt_defeat"


@pytest.mark.asyncio
async def test_both_absent_leave_no_winner(database, monkeypatch):
    road, collision, deadline = await _clash(database, monkeypatch)
    for _ in range(2):
        late = deadline + timedelta(seconds=1)
        assert await road.pvpve.resolve_overdue(collision.id, now=late)
        deadline = late + timedelta(seconds=30)
    for actor in ACTORS[:2]:
        view = await road.resume(actor)
        assert view.kind != "pvpve_victory" and view.kind != "combat"


@pytest.mark.asyncio
async def test_server_downtime_does_not_punish_anyone(database, monkeypatch):
    road, collision, deadline = await _clash(database, monkeypatch)
    assert not await road.pvpve.resolve_overdue(
        collision.id, now=deadline + timedelta(minutes=10)
    )
    async with database[1]() as session:
        row = await session.get(PvpveCollision, collision.id)
        assert row.status == "active"
        assert not row.combat_snapshot["pvpve_round"]["missed"]


@pytest.mark.asyncio
async def test_desbravar_without_encounter_roll_stays_a_plain_exploration_fight(
    database, monkeypatch
):
    import asterion.application.road as road_module

    monkeypatch.setattr(
        road_module,
        "_explore_result",
        lambda *args: ("combat", "explore.tdo.estrada.combat.dog_cinereo", "Cão"),
    )
    _, road = await _seed_hunters(database)
    view = await road.explore(ACTORS[0])
    assert view is not None and view.kind == "combat"
    assert view.combat_context != "pvpve"
    async with database[1]() as session:
        assert await session.scalar(select(PvpveQueue)) is None


@pytest.mark.asyncio
async def test_fight_shows_the_rival_portrait_and_marks_the_chosen_action(database, monkeypatch):
    road, _, _ = await _clash(database, monkeypatch)
    view = await road.resume(ACTORS[0])
    screen = render_road(view)
    assert screen.image_key == "character" and screen.portrait_owner == ACTORS[1]

    button = screen.keyboard.inline_keyboard[0][0]
    data = PvpveCombatCallback.unpack(button.callback_data)
    chosen = await road.pvpve.action_intent(
        ACTORS[0], view.activity_id, data.combat_version, data.action_index, data.target
    )
    labels = [row[0].text for row in render_road(chosen).keyboard.inline_keyboard]
    assert labels[0] == f"{button.text} ✅"
    assert sum("✅" in label for label in labels) == 1
