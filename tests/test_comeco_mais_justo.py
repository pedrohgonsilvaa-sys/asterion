"""Começo mais justo (Pedro, 2027-01-01): Defender, XP protegido, drops, Braseiro e Passos."""

from dataclasses import replace
from types import SimpleNamespace
from uuid import uuid4

import pytest
from sqlalchemy import func, select

from asterion.application.contracts import complete_first_step as contract_step
from asterion.application.fallen_xp import apply_pve_death
from asterion.application.first_steps import FIRST_STEPS, USE_ART, complete_first_step
from asterion.application.road import RoadView
from asterion.bot.combat_duel_hud import WARNED_BLOW_TIP, history_lines
from asterion.bot.road_ui import DEFEAT_TIP, LOW_HP_NOTICE, render_road
from asterion.bot.world_ui import render_adventure, render_first_steps
from asterion.domain import balance
from asterion.domain.balance import D, contra_ataque_bonus, defend_reduction
from asterion.domain.combat import act, contra_ataque_ready
from asterion.domain.creation import CLASSES
from asterion.domain.hub_discovery import is_wounded, wounded_brazier_percent
from asterion.domain.road import (
    equipment_suits_class,
    favors_class,
    materialize_equipment,
)
from asterion.infrastructure.db.models import Character, ConsumableStack, Unlock
from tests.test_combat_engine import battle
from tests.test_pvpve_integration import ACTORS, _seed_hunters
from tests.test_regioes_hub_integration import _finish_prologue, _Player

ACTOR = ACTORS[0]


# ------------------------------------------------------------------ Defender


def test_defender_pays_for_its_turn():
    # Cortar um golpe custa um ataque: corte + bônus tem de valer pelo menos um golpe.
    assert defend_reduction(creature=False, pvp=False) + contra_ataque_bonus(False) >= 1
    assert defend_reduction(creature=False, pvp=True, art=True) + contra_ataque_bonus(True) >= 1


def test_defender_cuts_arts_more_than_attacks_between_players():
    assert defend_reduction(creature=False, pvp=True, art=True) == D("0.60")
    assert defend_reduction(creature=False, pvp=True) == D("0.45")
    assert defend_reduction(creature=False, pvp=True, art=True, round_=25) == D("0.30")
    assert defend_reduction(creature=True, pvp=False) == D("0.45")


def _road_fight():
    state = battle()
    state.tutorial = None
    for fighter in state.fighters.values():
        fighter.stats = replace(fighter.stats, hp=D(9000), crit=D(0), evasion=D(0), block=D(0))
        fighter.hp = D(9000)
    return state


def test_holding_a_plain_blow_opens_the_counter_and_the_next_blow_spends_it():
    state = _road_fight()
    plain = act(state, "attack").events[0].damage
    defended = act(state, "defend")
    hit = next(e for e in defended.events if e.actor == "enemy" and e.damage)
    assert hit.defender_prevented_damage > 0 and not hit.prepared_resolution
    assert contra_ataque_ready(defended.fighters["player"])
    assert any("Contra-ataque" in line for line in history_lines(defended, "player"))
    answered = act(defended, "attack")
    blow = [e for e in answered.events if e.actor == "player" and e.action == "attack"][-1]
    assert blow.damage >= plain * D("1.55")
    assert not contra_ataque_ready(answered.fighters["player"])


def test_history_teaches_the_warned_blow_only_at_low_level():
    state = _road_fight()
    state = act(state, "attack")
    state.prepared_action, state.prepared_source = "bite", "enemy"
    assert WARNED_BLOW_TIP in history_lines(state, "player")
    state.fighters["player"].level = 12
    assert WARNED_BLOW_TIP not in history_lines(state, "player")


# ------------------------------------------------------------------ XP


def _dying(level):
    return SimpleNamespace(
        level=level, xp=100, fallen_xp=0, fallen_xp_level=None, fallen_xp_scope_kind=None,
        fallen_xp_scope_id=None, fallen_xp_source=None,
    )


@pytest.mark.parametrize(("level", "left"), [(1, 100), (4, 100), (5, 90), (30, 90)])
def test_defeat_takes_xp_only_from_level_five(level, left):
    character = _dying(level)
    apply_pve_death(character, "region", "Terras do Ocaso", "road:1")
    assert character.xp == left and character.fallen_xp == 100 - left
    assert not apply_pve_death(character, "region", "Terras do Ocaso", "road:1").applied


# ------------------------------------------------------------------ Drops


@pytest.mark.parametrize("character_class", CLASSES)
def test_most_early_drops_suit_the_class(character_class):
    useful = 0
    for index in range(600):
        seed = f"drop:{character_class}:{index}"
        item = materialize_equipment(
            seed, "Comum", 5, region_key="tdo",
            usable_by=character_class if favors_class(seed, 5) else None,
        )
        useful += equipment_suits_class(item, character_class)
    assert 0.60 <= useful / 600 <= 0.80


def test_class_drops_stop_after_level_ten():
    assert not any(favors_class(f"s{i}", 11) for i in range(200))
    for index in range(200):
        item = materialize_equipment(f"g{index}", "Raro", 5, region_key="tdo", usable_by="vigia")
        assert equipment_suits_class(item, "vigia")


# ------------------------------------------------------------------ Braseiro e telas


def test_wounded_chance_is_certain_on_the_fourth_try():
    assert [wounded_brazier_percent(n) for n in range(5)] == [25, 50, 75, 100, 100]
    assert is_wounded(49, 100) and not is_wounded(50, 100)


def _victory(**changes):
    view = RoadView(
        "exploration", uuid4(), "Estrada das Cinzas", attempt_id=uuid4(),
        exploration_category="combat", result_text="Combate · Cão Cinéreo\n✨ XP · 6",
        hp=D(100), max_hp=D(500),
    )
    return render_road(replace(view, **changes))


def _buttons(screen):
    return [b.text for row in screen.keyboard.inline_keyboard for b in row]


def test_victory_offers_rest_only_when_wounded():
    hurt = _victory()
    assert LOW_HP_NOTICE in hurt.text and "🔥 Descansar" in _buttons(hurt)
    fine = _victory(hp=D(400))
    assert LOW_HP_NOTICE not in fine.text and "🔥 Descansar" not in _buttons(fine)


def test_defeat_teaches_while_xp_is_protected():
    assert DEFEAT_TIP in _victory(combat_outcome="defeat", level=2).text
    assert DEFEAT_TIP not in _victory(combat_outcome="defeat", level=5).text


def test_first_steps_screen_and_button():
    text = render_first_steps(frozenset({USE_ART})).text
    assert text.count("✅") == 1 and text.count("⬜") == 3
    assert "🧭 Primeiros Passos (1/4)" in _buttons(render_adventure("tdo", None, 1))
    assert not any("Passos" in b for b in _buttons(render_adventure("tdo", None, 4)))


def test_balance_keeps_the_counter_weaker_between_players():
    assert balance.CONTRA_ATAQUE_PVP_BONUS < balance.CONTRA_ATAQUE_BONUS


# ------------------------------------------------------------------ Banco


@pytest.mark.asyncio
async def test_each_first_step_pays_one_potion_once(database):
    characters, _road = await _seed_hunters(database, 1)
    async with database[1].begin() as session:
        character = await session.get(Character, characters[ACTOR])

        async def potions():
            return await session.scalar(
                select(func.coalesce(func.sum(ConsumableStack.quantity), 0)).where(
                    ConsumableStack.character_id == character.id,
                    ConsumableStack.consumable_id == "consumable.heal",
                )
            )

        before = await potions()
        for step in FIRST_STEPS:
            assert await complete_first_step(session, character, step.key)
            assert await contract_step(session, character, step.key) is None
        assert await potions() == before + len(FIRST_STEPS)


@pytest.mark.asyncio
async def test_wounded_desbravar_reaches_a_brazier_by_the_fourth_try(database, monkeypatch):
    monkeypatch.setattr(
        "asterion.application.road.wounded_brazier_percent", wounded_brazier_percent
    )
    characters, road = await _seed_hunters(database, 1)
    character_id = characters[ACTOR]
    await _finish_prologue(database, character_id)
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        character.hp, character.wounded_explores = D(1), 3
    view = await road.explore(ACTOR)
    assert view.result_id.startswith("explore.hub.brazier.")
    async with database[1]() as session:
        assert (await session.get(Character, character_id)).wounded_explores == 0


@pytest.mark.asyncio
async def test_healthy_desbravar_forgets_the_wounded_tries(database, monkeypatch):
    monkeypatch.setattr(
        "asterion.application.road.wounded_brazier_percent", wounded_brazier_percent
    )
    characters, road = await _seed_hunters(database, 1)
    character_id = characters[ACTOR]
    await _finish_prologue(database, character_id)
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        character.hp, character.wounded_explores = character.max_hp, 3
    view = await road.explore(ACTOR)
    assert not (view.result_id or "").startswith("explore.hub.brazier.")
    async with database[1]() as session:
        assert (await session.get(Character, character_id)).wounded_explores == 0


@pytest.mark.asyncio
async def test_rest_button_of_the_victory_heals_and_counts_the_step(database):
    characters, road = await _seed_hunters(database, 1)
    character_id = characters[ACTOR]
    await _finish_prologue(database, character_id)
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        character.hp = D(1)
        # A Vitória com vida baixa grava o Braseiro da cidade.
        await road._ensure_hub_brazier(session, character, "Refúgio do Ocaso")
    button = next(
        b
        for row in _victory().keyboard.inline_keyboard
        for b in row
        if b.text == "🔥 Descansar"
    )
    player = _Player(database, road)
    await player.tap(button.callback_data)
    async with database[1]() as session:
        character = await session.get(Character, character_id)
        assert character.hp == character.max_hp
        assert await session.scalar(
            select(Unlock.id).where(
                Unlock.character_id == character_id, Unlock.unlock_id == "first_step.descanso"
            )
        )
    text, buttons, _ = await player.tap("steps:root")
    assert "✅ <b>Descanse" in text and buttons["📖 Como Sobreviver"] == "help:survive"
