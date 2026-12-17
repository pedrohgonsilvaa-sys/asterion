"""Masmorras: combate no molde do Desbravar, alvos e abertura sem trava de local."""

import pytest
from sqlalchemy import select

from asterion.application.dungeons import DungeonService
from asterion.bot.combat_ui import class_trial_action_ids
from asterion.bot.dungeon_texts import combat_narration
from asterion.bot.dungeon_ui import render_dungeon_targets, render_dungeons
from asterion.infrastructure.db.models import DungeonRun, WorldState
from tests.test_dungeon_multiplayer import _form_matchmade_party, _seed_party
from tests.test_masmorras_v1 import CRYPT, _callbacks, _labels, _seed, _win_current_encounter


@pytest.mark.asyncio
async def test_start_solo_works_from_any_location_and_enters_combat(database):
    actor = 791000
    character_id, sessions = await _seed(database, actor=actor)
    async with sessions.begin() as session:
        (await session.get(WorldState, character_id)).location = "Mata Suspensa"
    service = DungeonService(sessions, "ocaso")

    entered = await service.start_solo(actor, CRYPT)

    assert entered.kind == "combat" and entered.ordinal == 1


@pytest.mark.asyncio
async def test_solo_combat_screen_follows_the_desbravar_mold(database):
    actor = 791010
    _character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")

    view = await service.start_solo(actor, CRYPT)
    screen = render_dungeons(view)

    assert "Masmorra ·" not in screen.text
    # Emoji do monstro principal no início da narração (decisão do autor 2026-12-15).
    assert " <i>" in screen.text.split("\n")[0] and not screen.text.startswith("<i>")
    assert "🟥" * 10 in screen.text
    # Sem ação resolvida ainda, o Histórico não aparece (o nome da sala saiu da tela).
    assert "✨" not in screen.text and "👉" not in screen.text
    assert screen.image_key == "creature:profanador_calcinado:map:cripta"
    assert screen.fallback_image_key == CRYPT
    labels = _labels(screen)
    assert labels[0] == "⚔️ Atacar" and labels[-1] == "🚪 Abandonar"
    assert "🚪 Abandonar Masmorra" not in labels
    assert _callbacks(screen)[-1].startswith("dungeon:confirm:")


@pytest.mark.asyncio
async def test_target_screen_has_cards_buttons_and_return(database):
    actor = 791020
    _character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")
    first = await service.start_solo(actor, CRYPT)

    second = await _win_current_encounter(service, sessions, actor, first)
    assert second.kind == "combat" and second.ordinal == 2
    actions = class_trial_action_ids(second.combat, actor_key=second.combat_actor_key)
    screen = render_dungeon_targets(second, actions.index("attack"))

    narration = combat_narration(second)
    assert narration.startswith("<i>") and narration in render_dungeons(second).text
    assert screen.text.startswith("🎯 <b>Escolha o Alvo</b>")
    # v1.23: a tela de alvo não repete a narração, só título e cartões dos oponentes.
    assert narration not in screen.text
    assert screen.text.count("🟥" * 10) >= 1 and screen.text.count("❤️") == 2
    labels = _labels(screen)
    assert len(labels) == 3 and labels[-1] == "↩️ Retornar"
    assert all(" · " not in label for label in labels)
    assert any("Profanador Calcinado" in label for label in labels)
    assert any("Carniçal de Fuligem" in label for label in labels)
    assert screen.image_key.startswith("creature:") and screen.image_key.endswith(":map:cripta")


@pytest.mark.asyncio
async def test_solo_abandon_during_combat_ends_the_run(database):
    actor = 791030
    _character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")
    view = await service.start_solo(actor, CRYPT)

    result = await service.abandon(actor, view.run_id, view.state_version)

    assert result.kind == "failed"
    async with sessions() as session:
        run = await session.scalar(select(DungeonRun).where(DungeonRun.id == view.run_id))
        assert run.status == "failed"
    assert await service.resume(actor) is None


@pytest.mark.asyncio
async def test_group_leader_abandon_during_combat_hands_combat_to_next_member(database):
    actors = (791040, 791041)
    sessions, _ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    entered = await _form_matchmade_party(service, actors, CRYPT)
    assert entered.kind == "combat"

    left = await service.abandon(actors[0], entered.run_id, entered.state_version)

    assert left.kind == "left"
    assert await service.resume(actors[0]) is None
    heir = await service.resume(actors[1])
    assert heir.kind == "combat" and heir.run_id == entered.run_id
    assert heir.combat.fighters["member_1"].hp == 0
    assert heir.combat.fighters["member_2"].hp > 0
    async with sessions() as session:
        run = await session.get(DungeonRun, entered.run_id)
        assert run.status == "active"
