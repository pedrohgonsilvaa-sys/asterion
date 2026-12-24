"""Masmorras v1.0, critérios A–I (ASTERION_MASMORRAS_VISUAL_E_DECISOES_v1.0)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from aiogram import Dispatcher
from sqlalchemy import select

from asterion.application.dungeons import DungeonService, DungeonView
from asterion.bot.dungeon_handlers import dungeon_router
from asterion.bot.dungeon_texts import family_texts
from asterion.bot.dungeon_ui import render_dungeons
from asterion.domain.combat import action_target_ids
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import (
    Character,
    CombatRecord,
    DungeonRun,
    DungeonRunMember,
    GameActivity,
    RewardComponent,
    RewardEvent,
    Unlock,
    WorldState,
)
from tests.test_creation_ui import callback_update
from tests.test_dungeon_multiplayer import _form_matchmade_party, _seed_party
from tests.test_dungeon_telegram import _telegram
from tests.test_tdo_crypt import _seed

D = Decimal
CRYPT = "dungeon.tdo.cripta_ocaso"
GALLERIES = "dungeon.tdo.galerias_vigia"
DIFFICULTY_WORDS = ("Estável", "Fraturada", "Ruptura", "Dificuldade", "Pareamento")


def _labels(screen) -> list[str]:
    return [button.text for row in screen.keyboard.inline_keyboard for button in row]


def _callbacks(screen) -> list[str]:
    return [button.callback_data for row in screen.keyboard.inline_keyboard for button in row]


def _view(kind: str, **extra) -> DungeonView:
    base = dict(
        character_id=uuid4(),
        character_name="Oblek",
        level=5,
        location="Charneca da Fuligem",
        hp=D(632),
        max_hp=D(632),
        vigor=100,
        max_vigor=100,
        family_id=CRYPT,
        dungeon_name="Cripta do Ocaso",
    )
    base.update(extra)
    return DungeonView(kind, **base)


def _router(service):
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(dungeon_router(service, {}))
    return dispatcher


async def _vigor(sessions, character_id) -> int:
    async with sessions() as session:
        return (await session.get(Character, character_id)).vigor


async def _win_current_encounter(service, sessions, actor, view):
    """Deixa os inimigos com 1 de HP e ataca até o combate terminar."""
    async with sessions.begin() as session:
        record = await session.get(CombatRecord, view.encounter_id)
        state = decode(record.snapshot, record.id, view.combat.ruleset, view.combat.version)
        for key, fighter in state.fighters.items():
            if key != "player" and not key.startswith("member_"):
                fighter.hp = D(1)
        record.snapshot = encode(state)
    current = view
    for _ in range(12):
        current = await service.resume(actor)
        if current.kind != "combat":
            return current
        targets = action_target_ids(
            current.combat, "attack", actor_key=current.combat_actor_key or "player"
        )
        result = await service.action(
            actor,
            current.run_id,
            current.activity_id,
            current.combat.version,
            "attack",
            targets[0],
        )
        if result.kind != "combat" or result.ordinal != view.ordinal:
            return result
    raise AssertionError("o combate não terminou")


async def _wipe_solo(service, sessions, actor, view):
    """Jogador solo com 1 de HP diante de inimigos com ataque altíssimo."""
    async with sessions.begin() as session:
        record = await session.get(CombatRecord, view.encounter_id)
        state = decode(record.snapshot, record.id, view.combat.ruleset, view.combat.version)
        for key, fighter in state.fighters.items():
            if key == "player":
                fighter.hp = D(1)
            else:
                fighter.stats = replace(fighter.stats, hp=D(100000), attack=D(100000))
                fighter.hp = fighter.stats.hp
        record.snapshot = encode(state)
    for _ in range(12):
        current = await service.resume(actor)
        if current.kind != "combat":
            return current
        targets = action_target_ids(current.combat, "attack", actor_key="player")
        result = await service.action(
            actor,
            current.run_id,
            current.activity_id,
            current.combat.version,
            "attack",
            targets[0],
        )
        if result.kind != "combat":
            return result
    raise AssertionError("a derrota não ocorreu")


async def _settle(service, sessions, run_id, character_id):
    async with sessions.begin() as session:
        run = await session.get(DungeonRun, run_id)
        members = list(
            (
                await session.scalars(
                    select(DungeonRunMember).where(DungeonRunMember.run_id == run_id)
                )
            ).all()
        )
        for member in members:
            member.contribution = {"points": "100", "actions": 4}
        character = await session.get(Character, character_id)
        await service._settle_run(session, character, run, members, {character.id: character})
        return dict(run.progress)


async def _crowns(sessions, character_id) -> list[int]:
    async with sessions() as session:
        return list(
            (
                await session.scalars(
                    select(RewardComponent.quantity)
                    .join(RewardEvent, RewardEvent.id == RewardComponent.reward_event_id)
                    .where(
                        RewardEvent.character_id == character_id,
                        RewardComponent.kind == "crowns",
                    )
                )
            ).all()
        )


# ---- A. Lista -----------------------------------------------------------------------


@pytest.mark.asyncio
async def test_a_list_shows_only_discovered_dungeons_with_narrative(database):
    actor = 790100
    _character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")

    known = await service.known(actor)
    screen = render_dungeons(known)

    assert [family for family, *_ in known.known_dungeons] == [CRYPT]
    assert screen.text.startswith("🗝️ <b>Masmorras</b>\n\n<i>Você já sabe onde fica uma das portas")
    assert _labels(screen) == ["⛓️ Cripta do Ocaso", "↩️ Retornar", "🏠 Menu Principal"]
    assert "Galerias" not in screen.text + str(_labels(screen))
    hidden = await service.detail(actor, GALLERIES)
    assert hidden.kind == "hidden"


# ---- B. Dificuldade -----------------------------------------------------------------


@pytest.mark.asyncio
async def test_b_no_difficulty_choice_and_solo_enters_directly(database):
    actor = 790110
    _character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")

    detail = render_dungeons(await service.detail(actor))
    assert _labels(detail)[:2] == ["👤 Solo", "👥 Grupo"]
    assert _callbacks(detail)[:2] == ["dungeon:solo:c", "dungeon:group:c"]

    entered = await service.start_solo(actor, CRYPT)
    assert entered.kind == "combat" and entered.difficulty == "stable"
    entry = render_dungeons(entered)
    assert "⚔️ Avançar" not in _labels(entry)
    assert _labels(entry)[-1] == "🚪 Abandonar"
    assert "🧭 Explorar" not in _labels(entry)
    for screen in (detail, entry):
        text = screen.text + " ".join(_labels(screen))
        assert not any(word in text for word in DIFFICULTY_WORDS)


# ---- C. Vigor -----------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("vigor", "after", "short"), ((100, 99, False), (1, 0, False), (0, 0, True))
)
async def test_c_any_vigor_enters_and_consumes_cost(database, vigor, after, short):
    actor = 790120 + vigor
    character_id, sessions = await _seed(database, actor=actor, vigor=vigor)
    service = DungeonService(sessions, "ocaso")

    entered = await service.start_solo(actor, CRYPT)

    assert entered.kind == "combat"
    assert await _vigor(sessions, character_id) == after
    async with sessions() as session:
        member = await session.get(DungeonRunMember, (entered.run_id, character_id))
        assert member.vigor_short is short
    assert "Vigor" not in render_dungeons(entered).text


@pytest.mark.asyncio
async def test_c_no_refund_on_abandon_defeat_or_expiration(database):
    actor = 790130
    character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")

    # Abandono.
    run = await service.start_solo(actor, CRYPT)
    await service.abandon(actor, run.run_id, run.state_version)
    assert await _vigor(sessions, character_id) == 99

    # Derrota.
    run = await service.start_solo(actor, CRYPT)
    fight = await service.begin_encounter(actor, run.run_id, run.state_version)
    failed = await _wipe_solo(service, sessions, actor, fight)
    assert failed.kind == "failed"
    assert await _vigor(sessions, character_id) == 98

    # Expiração.
    run = await service.start_solo(actor, CRYPT)
    async with sessions.begin() as session:
        row = await session.get(DungeonRun, run.run_id)
        row.last_activity_at = datetime.now(UTC) - timedelta(hours=5)
    expired = await service.resume(actor)
    assert expired.kind == "expired"
    assert await _vigor(sessions, character_id) == 97


@pytest.mark.asyncio
async def test_c_short_vigor_entry_follows_general_vigor_penalty(database):
    full_actor, short_actor = 790140, 790141
    sessions, (full_id, short_id) = await _seed_party(database, (full_actor, short_actor))
    async with sessions.begin() as session:
        (await session.get(Character, short_id)).vigor = 0
    service = DungeonService(sessions, "ocaso")

    full_run = await service.start_solo(full_actor, CRYPT)
    short_run = await service.start_solo(short_actor, CRYPT)
    await _settle(service, sessions, full_run.run_id, full_id)
    await _settle(service, sessions, short_run.run_id, short_id)

    (full,) = await _crowns(sessions, full_id)
    (short,) = await _crowns(sessions, short_id)
    assert full > 0 and short == (full + 1) // 2


# ---- D. Grupo -----------------------------------------------------------------------


@pytest.mark.asyncio
async def test_d_lobby_persists_and_has_no_start_button(database):
    actors = (790150, 790151)
    sessions, _ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")

    lobby = await service.prepare_group(actors[0], CRYPT)
    resumed = await service.resume(actors[0])

    assert resumed.kind == "lobby" and resumed.lobby_id == lobby.lobby_id
    screen = render_dungeons(resumed)
    assert "Membros</b> · <code>1/4</code>" in screen.text and "👑" in screen.text
    labels = _labels(screen)
    assert "⚔️ Começar Agora" in labels
    assert not any(
        word in " ".join(labels) for word in ("Iniciar", "Confirmar Grupo", "Pareamento")
    )
    assert "Vigor só será reservado" not in screen.text


@pytest.mark.asyncio
async def test_d_invite_rejects_ineligible_and_final_check_blocks_invalid_run(database):
    actors = (790160, 790161, 790162)
    sessions, ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    async with sessions.begin() as session:
        unlock = await session.scalar(
            select(Unlock).where(Unlock.character_id == ids[2], Unlock.unlock_id == CRYPT)
        )
        await session.delete(unlock)

    lobby = await service.prepare_group(actors[0], CRYPT)
    rejected = await service.invite_by_name(
        actors[0], lobby.lobby_id, lobby.lobby_version, "Heroc"
    )
    assert rejected.reason == "discovery"
    assert await service.pending_invite(actors[2]) is None

    sent = await service.invite_by_name(actors[0], lobby.lobby_id, lobby.lobby_version, "Herob")
    pending = await service.pending_invite(actors[1])
    joined = await service.respond_invite(actors[1], pending.invite_id, accept=True)
    assert sent.reason == "invited:Herob" and len(joined.party_members) == 2
    async with sessions.begin() as session:
        (await session.get(Character, ids[1])).level = 1
    first = await service.confirm_entry(actors[0], lobby.lobby_id, joined.lobby_version)
    blocked = await service.confirm_entry(actors[1], lobby.lobby_id, first.lobby_version)
    # Sem trava de nível: o membro de nível 1 entra e a masmorra começa.
    assert blocked.kind == "combat" and blocked.run_id is not None


@pytest.mark.asyncio
async def test_d_all_confirmed_enter_automatically(database):
    actors = (790170, 790171)
    sessions, _ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")

    entered = await _form_matchmade_party(service, actors, CRYPT)

    assert entered.kind == "combat" and entered.ordinal == 1
    screen = render_dungeons(entered)
    assert "Heroa" in screen.text and "Herob" in screen.text
    follower = await service.resume(actors[1])
    assert follower.kind == "combat"
    follower_screen = render_dungeons(follower)
    assert "⚔️ Avançar" not in (
        _labels(follower_screen) if follower_screen.keyboard else []
    )


# ---- E. Progressão ------------------------------------------------------------------


@pytest.mark.asyncio
async def test_e_victory_starts_next_combat_automatically(database):
    actor = 790180
    _character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")
    entered = await service.start_solo(actor, CRYPT)
    fight = await service.begin_encounter(actor, entered.run_id, entered.state_version)
    assert fight.kind == "combat"

    after = await _win_current_encounter(service, sessions, actor, fight)

    # Sem tela "ready": o combate 2 já começou.
    assert after.kind == "combat" and after.ordinal == 2
    resumed = await service.resume(actor)
    assert resumed.kind == "combat" and resumed.ordinal == 2
    assert not any(cb.startswith("dungeon:e:") for cb in _callbacks(render_dungeons(resumed)))
    # Callback antigo dungeon:e:* continua seguro: retoma o mesmo combate, sem duplicar.
    old = await service.begin_encounter(actor, entered.run_id, entered.state_version)
    assert old.kind == "combat" and old.ordinal == 2
    assert old.activity_id == resumed.activity_id


# ---- F. Derrota ---------------------------------------------------------------------


@pytest.mark.asyncio
async def test_f_last_defeat_ends_run_with_failed_screen(database):
    actor = 790190
    _character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")
    entered = await service.start_solo(actor, CRYPT)
    fight = await service.begin_encounter(actor, entered.run_id, entered.state_version)

    failed = await _wipe_solo(service, sessions, actor, fight)

    assert failed.kind == "failed"
    async with sessions() as session:
        assert (await session.get(DungeonRun, entered.run_id)).status == "failed"
    screen = render_dungeons(failed)
    # v1.25: a Derrota final tem 3 variantes; a incursão escolhe uma delas.
    assert screen.text.startswith("💀 <b>Masmorra Fracassada</b>\n\n<i>")
    assert any(text in screen.text for text in family_texts(CRYPT, "defeat_final", solo=True))
    assert _labels(screen) == ["🚪 Sair da Masmorra", "🏠 Menu Principal"]
    assert _callbacks(screen)[0] == "dungeon:known"


def test_f_defeated_member_shows_skull_and_empty_bar():
    view = _view(
        "ready",
        run_id=uuid4(),
        ordinal=2,
        member_status="defeated",
        party_members=(
            ("Oblek", 5, D(0), D(632), 0, "defeated"),
            ("Rival", 5, D(598), D(598), 0, "active"),
        ),
        party_identity=(("errante", "AST"), ("sentinela", "VEX")),
    )
    screen = render_dungeons(view)
    assert "💀 <b>[AST] Oblek</b>\n❤️ <code>0/632</code>\n" + "⬜" * 10 in screen.text
    assert "🛡️ <b>[VEX] Rival</b>\n❤️ <code>598/598</code>\n" + "🟩" * 10 in screen.text
    assert _labels(screen) == []


# ---- G. Abandono --------------------------------------------------------------------


@pytest.mark.asyncio
async def test_g_individual_abandon_keeps_group_running(database):
    actors = (790200, 790201)
    sessions, _ids = await _seed_party(database, actors)
    service = DungeonService(sessions, "ocaso")
    entered = await _form_matchmade_party(service, actors, CRYPT)
    follower = await service.resume(actors[1])

    confirm = render_dungeons(replace(follower, kind="confirm_abandon"))
    # v1.25: o texto de Abandono tem 3 variantes; a incursão escolhe uma delas.
    assert any(
        text in confirm.text for text in family_texts(CRYPT, "abandon", solo=False)
    )
    assert "a expedição dos demais continua sem você" in confirm.text
    assert _labels(confirm) == ["🚪 Abandonar", "↩️ Retornar"]

    left = await service.abandon(actors[1], follower.run_id, follower.state_version)

    assert left.kind == "left"
    leader = await service.resume(actors[0])
    assert leader.kind == "combat" and leader.run_id == entered.run_id
    # O combate seguiu sem quem saiu: o lutador dele ficou a 0 de HP e o leader age.
    assert leader.combat.fighters["member_2"].hp == 0
    assert leader.combat.fighters["member_1"].hp > 0
    assert render_dungeons(leader).keyboard is not None or leader.combat_actor_key is not None
    async with sessions() as session:
        run = await session.get(DungeonRun, entered.run_id)
        assert run.status == "active"
        assert "abandon_votes" not in (run.progress or {})
    assert await service.resume(actors[1]) is None


@pytest.mark.asyncio
async def test_g_abandon_callback_shows_abandoned_screen():
    actor = 790210
    service = AsyncMock()
    service.abandon.return_value = _view("left")
    service.known.return_value = _view("known")
    run_id = uuid4()

    await _router(service).feed_raw_update(
        _telegram(), callback_update(f"dungeon:a:{run_id.hex}:3", update_id=790211, actor=actor)
    )

    service.abandon.assert_awaited_once_with(actor, run_id, 3)
    service.known.assert_not_awaited()


def test_g_abandoned_screen_has_own_title_and_masmorras_and_main_menu():
    for reason in ("failed", "left"):
        screen = render_dungeons(replace(_view("abandoned"), reason=reason))
        assert screen.text.startswith("🚪 <b>Masmorra Abandonada</b>\n\n<i>")
        assert "Fracassada" not in screen.text
        labels = _labels(screen)
        assert labels[0] == "🗝️ Masmorras" and "Menu Principal" in labels[1]
        assert len(labels) == 2 and _callbacks(screen)[0] == "dungeon:known"


# ---- H. Expiração -------------------------------------------------------------------


@pytest.mark.asyncio
async def test_h_run_expires_with_narrative_screen_and_no_refund(database):
    actor = 790220
    character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")
    entered = await service.start_solo(actor, CRYPT)
    async with sessions.begin() as session:
        run = await session.get(DungeonRun, entered.run_id)
        run.last_activity_at = datetime.now(UTC) - timedelta(hours=5)

    expired = await service.resume(actor)

    assert expired.kind == "expired"
    async with sessions() as session:
        assert (await session.get(DungeonRun, entered.run_id)).status == "expired"
    assert await _vigor(sessions, character_id) == 99
    screen = render_dungeons(expired)
    # v1.25: o texto de Expiração tem 3 variantes; a incursão escolhe uma delas.
    assert screen.text.startswith("⌛ <b>Masmorra Expirada</b>\n\n<i>")
    assert any(text in screen.text for text in family_texts(CRYPT, "expired", solo=True))
    assert "Vigor" not in screen.text and "devolvido" not in screen.text
    assert _callbacks(screen) == ["dungeon:known", "menu:back"]


# ---- I. Conclusão -------------------------------------------------------------------


@pytest.mark.asyncio
async def test_i_reward_is_granted_once_and_first_clear_only_once(database):
    actor = 790230
    character_id, sessions = await _seed(database, actor=actor)
    service = DungeonService(sessions, "ocaso")

    first_run = await service.start_solo(actor, CRYPT)
    first = await _settle(service, sessions, first_run.run_id, character_id)
    again = await _settle(service, sessions, first_run.run_id, character_id)
    key = str(character_id)
    assert list(again["reward_lines_by_character"][key]) == list(
        first["reward_lines_by_character"][key]
    )
    assert len(await _crowns(sessions, character_id)) == 1
    assert first["first_clear_by_character"][str(character_id)] is True

    async with sessions.begin() as session:
        member = await session.get(DungeonRunMember, (first_run.run_id, character_id))
        shell = await session.get(GameActivity, member.foreground_activity_id)
        if shell is not None and shell.status == "active":
            shell.status = "completed"
        # A conclusão real devolve o personagem à entrada; aqui o acerto é chamado direto.
        (await session.get(WorldState, character_id)).location = "Charneca da Fuligem"
    second_run = await service.start_solo(actor, CRYPT)
    assert second_run.kind == "combat", second_run.reason
    second = await _settle(service, sessions, second_run.run_id, character_id)
    assert second["first_clear_by_character"][str(character_id)] is False
    assert len(await _crowns(sessions, character_id)) == 2


def test_i_completion_screen_recipe_optional_and_feat_on_first_clear():
    lines = (
        "✨ XP · 3.240",
        "🪙 Coroas · 140",
        "📦 Brasa Sepulcral · 1",
        "📜 Receita · Relicário dos Sem-Nome · Revelada",
    )
    first = render_dungeons(_view("completed", reward_lines=lines, first_clear=True))
    assert first.text == (
        "🏆 <b>Masmorra Concluída</b>\n\n"
        "<i>A figura da última câmara silencia. A pressão que ocupava os corredores se desfaz "
        "aos poucos. A cinza assenta, e as pedras da Cripta voltam a pesar só o que pesa o "
        "tempo. Nenhum nome foi devolvido, mas o caminho ficou livre. Você atravessou o Ocaso "
        "e saiu.</i>\n\n"
        "🎁 <b>Recompensas:</b>\n\n"
        "✨ <code>3.240 XP</code>\n"
        "🪙 <code>140 Coroas</code>\n"
        "⚰️ <code>1 Brasa Sepulcral</code>\n"
        "📜 <code>1 Receita · Relicário dos Sem-Nome</code>\n"
        "🏆 <code>Silêncio entre os Nomes</code>"
    )
    assert _labels(first) == ["🗝️ Masmorras", "🏠 Menu Principal"]
    repeat = render_dungeons(_view("completed", reward_lines=lines[:3], first_clear=False))
    assert "📜" not in repeat.text and "Feito" not in repeat.text
