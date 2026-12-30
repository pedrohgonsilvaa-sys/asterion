"""Entrada limpa, luta simultânea e queda com o botão Reerguer (pedido do autor, 2026-12-24)."""

from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest
from aiogram.methods import AnswerCallbackQuery
from sqlalchemy import select

from asterion.application.flagelos import FlageloError
from asterion.bot.character_progression_ui import ART_EMOJI
from asterion.bot.flagelo_handlers import (
    OUTCOME_POLL_SECONDS,
    REVIVE_POLL_SECONDS,
    _combat_timer,
    poll_seconds,
)
from asterion.bot.flagelo_ui import recharge_notice, render_combat
from asterion.bot.prologue_ui import art_label
from asterion.domain import flagelos as fl
from asterion.domain.arts import ACTIVE_ART_DEFINITIONS, SENTINEL_ART_IDS
from asterion.domain.class_trials import class_player_actions
from asterion.infrastructure.db.models import (
    Character,
    CharacterActiveArtSlot,
    FlageloParticipant,
    FlageloRound,
)
from tests.flagelo_open_round import open_or_current
from tests.test_flagelos_entry import _callbacks, _Client, _labels
from tests.test_flagelos_service import (
    T0,
    _active,
    _characters,
    _fill,
    _spawn,
    service,  # noqa: F401 (fixture)
)
from tests.test_flagelos_ui import _fight


async def _fall(database, service, victim, others=(), now=T0):  # noqa: F811
    """O golpe do Flagelo derruba ``victim`` na rodada aberta, em que todos atacam."""
    actor, character_id = victim
    round_ = await open_or_current(service, now)
    async with database[1].begin() as session:
        row = await session.get(FlageloRound, round_.id)
        row.decision = {
            "action_key": "golpe_de_cinza",
            "targets": [str(character_id)],
            "seed": 0,
        }
        participant = await session.scalar(
            select(FlageloParticipant).where(FlageloParticipant.character_id == character_id)
        )
        participant.hp = Decimal(1)
    for who in (actor, *others):
        await service.register_action(who, round_.round_number, "attack", now=now)
    return round_


# ------------------------------------------------------------------ A: entrada limpa


async def test_newcomer_never_sees_an_action_they_did_not_take(service, database):  # noqa: F811
    (ana, ana_id), (bia, _) = await _characters(database, 2)
    await _spawn(database, service)
    await service.enter(ana, now=T0)
    await service.enter(bia, now=T0)
    await service.register_action(ana, 1, "attack", now=T0)
    after = T0 + fl.DECISION_WINDOW
    async with database[1]() as session:
        round_id = await session.scalar(select(FlageloRound.id))
    assert await service.resolve_round(round_id, now=after)

    names = await service.names([str(ana_id)])
    mine = await service.combat_screen(ana, now=after)
    assert "atacou <b>100.</b>" in render_combat(mine, names).text
    # Bia estava na mesma rodada, mas ainda não agiu: Histórico vazio.
    fresh = await service.combat_screen(bia, now=after)
    assert fresh.history == ()
    assert "atacou" not in render_combat(fresh, names).text

    # Depois que ela age, o Histórico mostra os dois.
    await service.open_round(now=after)
    for actor in (ana, bia):
        await service.register_action(actor, 2, "attack", now=after)
    acted = await service.combat_screen(bia, now=after)
    assert sum(item["kind"] == "player_action" for item in acted.history) == 2


# ------------------------------------------------------------------ B: luta simultânea


async def test_joining_an_open_round_acts_in_it_with_the_others(service, database):  # noqa: F811
    (ana, ana_id), (bia, bia_id) = await _characters(database, 2)
    await _spawn(database, service)
    await service.enter(ana, now=T0)
    joined = T0 + timedelta(seconds=10)
    await service.enter(bia, now=joined)
    view = await service.combat_screen(bia, now=joined)
    assert (view.round_number, view.waiting, view.seconds_left) == (1, False, 20)
    await service.register_action(ana, 1, "attack", now=joined)
    await service.register_action(bia, 1, "attack", now=joined)
    async with database[1]() as session:
        round_ = await session.scalar(
            select(FlageloRound).where(FlageloRound.round_number == 1)
        )
        damage = {
            row.character_id: row.effective_damage
            for row in await session.scalars(select(FlageloParticipant))
        }
    assert round_.state == "RESOLVED"
    assert damage == {ana_id: 100, bia_id: 100}


async def test_joining_after_the_deadline_opens_a_round_for_everyone(service, database):  # noqa: F811
    (ana, _), (bia, _) = await _characters(database, 2)
    await _spawn(database, service)
    await service.enter(ana, now=T0)
    # Prazo vencido e o job de 2 s ainda não passou: a rodada 1 não aceita mais ação.
    late = T0 + fl.DECISION_WINDOW + timedelta(seconds=1)
    await service.enter(bia, now=late)
    for actor in (ana, bia):
        view = await service.combat_screen(actor, now=late)
        assert (view.round_number, view.waiting, view.seconds_left) == (2, False, 30)
        assert await service.register_action(actor, 2, "attack", now=late)


# ------------------------------------------------------------------ C: queda e Reerguer


async def test_fallen_player_stays_on_the_combat_screen_until_revived(service, database):  # noqa: F811
    victim, (bia, _) = await _characters(database, 2)
    await _spawn(database, service)
    actor, character_id = victim
    await service.enter(actor, now=T0)
    await service.enter(bia, now=T0)
    await _fall(database, service, victim, (bia,))

    view = await service.combat_screen(actor, now=T0)
    assert (view.revive_seconds, view.self_hp, view.waiting) == (60, 0, False)
    assert view.history  # o golpe que derrubou continua visível
    screen = render_combat(view)
    assert _callbacks(SimpleNamespace(reply_markup=screen.keyboard)) == [
        "flg:revive",
        "flg:f:tdo",
        "menu:back",
        "flg:fight",
    ]

    # Quem caiu some da luta; quem continua lutando aparece.
    names = {m.character_id: m.name for m in view.group}
    assert names.pop(character_id) not in screen.text
    assert all(name in screen.text for name in names.values())

    # A luta segue sem ele, e a tela dele acompanha turno a turno.
    next_round = T0 + timedelta(seconds=2)
    await service.open_round(now=next_round)
    await service.register_action(bia, 2, "attack", now=next_round)
    later = await service.combat_screen(actor, now=T0 + timedelta(seconds=30))
    assert later.history != view.history and later.personal_turn > view.personal_turn
    assert later.boss_hp < view.boss_hp

    # Fração de segundo ainda conta como espera (arredonda para cima).
    almost = T0 + fl.REENTRY_DELAY - timedelta(milliseconds=300)
    assert (await service.combat_screen(actor, now=almost)).revive_seconds == 1
    with pytest.raises(FlageloError) as wait:
        await service.enter(actor, now=almost)
    assert (wait.value.code, wait.value.seconds) == ("reentry_wait", 1)

    ready = T0 + fl.REENTRY_DELAY
    assert (await service.combat_screen(actor, now=ready)).revive_seconds == 0
    await service.enter(actor, now=ready)
    back = await service.combat_screen(actor, now=ready)
    assert (back.revive_seconds, back.self_hp, back.history) == (None, back.self_max_hp, ())
    async with database[1]() as session:
        # Reerguer não cobra Vigor de novo.
        assert (await session.get(Character, character_id)).vigor == 99


async def test_leaving_alive_does_not_offer_revive(service, database):  # noqa: F811
    ((actor, _),) = await _characters(database, 1)
    await _spawn(database, service)
    await service.enter(actor, now=T0)
    await service.leave(actor, now=T0)
    with pytest.raises(FlageloError) as error:
        await service.combat_screen(actor, now=T0)
    assert error.value.code == "not_in_combat"


async def test_revive_button_shows_the_popup_and_then_returns_to_the_fight(database):
    victim, _ = await _characters(database, 2)
    actor, character_id = victim
    client = _Client(database)
    await _fill(database, client.flagelos, "tdo")
    await client.flagelos.apply_contributions(now=datetime.now(UTC))
    assert await _active(database) is not None

    def alerts():
        return [
            call.args[1].text
            for call in client.bot.session.make_request.call_args_list
            if isinstance(call.args[1], AnswerCallbackQuery) and call.args[1].show_alert
        ]

    # Quem nunca entrou (botão de uma luta antiga) não entra nem paga Vigor.
    client.bot.session.make_request.reset_mock()
    with pytest.raises(AssertionError):
        await client.click(actor, "flg:revive")
    assert alerts() == ["Você não está em combate contra o Flagelo."]

    await client.click(actor, "flg:enter")
    await _fall(database, client.flagelos, victim, now=datetime.now(UTC))
    fallen = await client.click(actor, "flg:fight")
    assert "você se levanta outra vez" in fallen.text and "minuto" not in fallen.text
    assert "Derrota" not in fallen.text
    labels = _labels(fallen)
    assert labels[0].startswith("⏳⚔️ Reerguer (") and labels[0].endswith("s)")
    assert labels[1:] == ["↩️ Retornar", "🏠 Menu Principal", "🔄 Atualizar"]

    await client.click(actor, "flg:revive")
    assert alerts()[-1].startswith("Você ainda não se recuperou. Faltam ")

    async with database[1].begin() as session:
        participant = await session.scalar(
            select(FlageloParticipant).where(FlageloParticipant.character_id == character_id)
        )
        participant.reentry_available_at = datetime.now(UTC)
    assert _labels(await client.click(actor, "flg:fight"))[0] == "⚔️ Reerguer"
    fighting = await client.click(actor, "flg:revive")
    assert "💀" not in fighting.text
    assert "⚔️ Atacar" in _labels(fighting)


def test_countdown_redraws_until_the_button_opens():
    event_id = uuid4()
    views = [replace(_fight(2), event_id=event_id, revive_seconds=n) for n in (60, 3, 0)]

    class Service:
        async def combat_screen(self, actor):
            return views.pop(0)

        async def names(self, ids):
            return {}

    async def ticks():
        message = SimpleNamespace(chat=SimpleNamespace(id=5))
        refresh, _ = _combat_timer(Service())(message, event_id)
        return [await refresh() for _ in range(3)]

    first, second, last = asyncio.run(ticks())
    assert (first.seconds, second.seconds, last.seconds) == (
        REVIVE_POLL_SECONDS,
        3,
        REVIVE_POLL_SECONDS,
    )
    # Sem ninguém lutando não há o que acompanhar: só espera a queda do Flagelo.
    alone = _fight(1, revive_seconds=0)
    assert poll_seconds(alone) == OUTCOME_POLL_SECONDS
    # Já pode se reerguer, mas segue vigiada: se o Flagelo cair, vira Flagelo Derrotado.
    assert last.screen.timer
    assert first.screen.keyboard.inline_keyboard[0][0].text == "⏳⚔️ Reerguer (60s)"
    assert last.screen.keyboard.inline_keyboard[0][0].text == "⚔️ Reerguer"


def test_fallen_in_a_big_group_keeps_only_the_three_buttons():
    screen = render_combat(_fight(8, revive_seconds=42), page=1)
    labels = [button.text for row in screen.keyboard.inline_keyboard for button in row]
    assert labels == ["⏳⚔️ Reerguer (42s)", "↩️ Retornar", "🏠 Menu Principal", "🔄 Atualizar"]


def test_fallen_screen_lists_only_who_is_still_fighting():
    small = render_combat(_fight(8, revive_seconds=42)).text
    assert "<b>J0</b>" not in small and "<b>J1</b>" in small
    assert "➕ e mais <code>2</code>" in small
    big = render_combat(_fight(30, revive_seconds=42)).text
    assert "Você" not in big and "J1" in big
    assert "🟩" not in render_combat(_fight(1, revive_seconds=42)).text


# ------------------------------------------------------------------ recarga


async def test_used_art_and_defend_recharge_like_in_desbravar(service, database):  # noqa: F811
    ((actor, character_id),) = await _characters(database, 1)
    art_id = SENTINEL_ART_IDS["muralha_breve"]
    cooldown = class_player_actions("sentinela", (art_id,))[art_id].cooldown
    assert cooldown and cooldown >= 2
    async with database[1].begin() as session:
        session.add(CharacterActiveArtSlot(character_id=character_id, slot=1, art_id=art_id))
    await _spawn(database, service)
    await service.enter(actor, now=T0)

    async def labels():
        view = await service.combat_screen(actor, now=T0)
        keyboard = render_combat(view).keyboard.inline_keyboard
        return view, [row[0].text for row in keyboard]

    view, shown = await labels()
    assert view.recharge == {} and not any("⏳" in text for text in shown)
    await service.register_action(actor, view.round_number, "art", art_slot=1, now=T0)
    # CD N: mostra (N) no turno seguinte, conta até (1) e então libera.
    for left in range(cooldown, 0, -1):
        view, shown = await labels()
        assert view.recharge["art1"] == left
        assert any(t.startswith("⏳") and t.endswith(f"Muralha Breve ({left})") for t in shown)
        assert "Muralha Breve está em tempo de recarga" in recharge_notice(view, "art1")
        with pytest.raises(FlageloError) as error:
            await service.register_action(actor, view.round_number, "art", art_slot=1, now=T0)
        assert (error.value.code, error.value.seconds) == ("recharging", left)
        await service.register_action(actor, view.round_number, "attack", now=T0)
    view, _ = await labels()
    assert view.recharge == {}

    await service.register_action(actor, view.round_number, "defend", now=T0)
    view, shown = await labels()
    assert "⏳🛡️ Defender (1)" in shown
    assert recharge_notice(view, "def") == "Defender está em tempo de recarga, falta 1 turno."
    with pytest.raises(FlageloError):
        await service.register_action(actor, view.round_number, "defend", now=T0)
    await service.register_action(actor, view.round_number, "attack", now=T0)
    assert (await labels())[0].recharge == {}


# ------------------------------------------------------------------ D: emojis das Artes


def test_every_active_art_has_its_own_emoji():
    assert set(ART_EMOJI) == set(ACTIVE_ART_DEFINITIONS)
    for art_id, definition in ACTIVE_ART_DEFINITIONS.items():
        action = class_player_actions(
            definition.character_class, (art_id,), definition.path_id
        )[art_id]
        # Só pelo nome, como no Flagelo e na Ruptura do Véu, e também pela Arte.
        assert not art_label(action.name).startswith("✨"), art_id
        assert not art_label(action.name, art_id, action).startswith("✨"), art_id
