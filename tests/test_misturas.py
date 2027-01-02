"""Misturas, óleos, arremessáveis, Frasco Reforçado e Odre de Vigor (spec v0.2.0 §1 e §2)."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import select

from asterion.application.consumables import ConsumableService
from asterion.application.inventory import InventoryService
from asterion.bot.combat_duel_hud import class_tokens, effect_tokens, history_lines
from asterion.bot.combat_ui import event_line
from asterion.domain.combat import (
    DotState,
    Effect,
    act,
    apply_dot_stacks,
    apply_effect,
    coated_oil,
    combat_consumable_options,
    combat_consumable_usable,
    consumable_effect_options,
    consumables_used,
    pure_against,
    use_combat_consumable,
)
from asterion.domain.combat_math import Stats, direct_damage
from asterion.domain.consumables import (
    BELT_UPGRADES,
    CONSUMABLE_CATALOG,
    VIGOR_UPGRADES,
    definition,
)
from asterion.domain.road import CREATURES, VIGIA_PARTIDO, create_creature_combat
from asterion.infrastructure.db.combat_codec import decode, encode
from asterion.infrastructure.db.models import Character, ConsumableStack
from tests.test_belt import ACTOR, _activity, _setup, _stock

D = Decimal


def _combat(hp="500", *, boss=False):
    """Meio de combate: o inimigo não morre nem ataca forte, para medir só o frasco."""
    state = create_creature_combat(
        uuid4(), "Luiken", "sentinela", "remanescente", D("500"), CREATURES[0], 1, None
    )
    player, enemy = state.fighters["player"], state.fighters["enemy"]
    player.stats = Stats(D("1000"), D("100"), D("0"), D("100"))
    player.hp = D(hp)
    enemy.stats = Stats(D("100000"), D("0"), D("100"), D("50"))
    enemy.hp, enemy.boss = D("100000"), boss
    return state


def _use(state, item_id, target=None, effect=None):
    updated = use_combat_consumable(state, item_id, target_id=target, effect_id=effect)
    assert updated is not state, item_id
    event = next(e for e in updated.events if e.action == f"consumable:{item_id}")
    return updated, event


def _effects(fighter):
    return {effect.id: effect for effect in fighter.effects}


def test_scale_goes_from_first_to_last_region_in_equal_steps():
    def values(code, read):
        prefix = f"consumable.{code}."
        return [read(i) for i in CONSUMABLE_CATALOG.values() if i.id.startswith(prefix)]

    heals = values("blood_stone", lambda i: i.heal_fraction)
    assert (heals[0], heals[-1]) == (D("0.13"), D("0.19"))
    assert {b - a for a, b in zip(heals, heals[1:], strict=False)} == {D("0.012")}
    assert values("blood_stone", lambda i: i.barrier_fraction)[::5] == [D("0.12"), D("0.18")]
    assert values("dew", lambda i: i.regeneration_fraction)[::5] == [D("0.10"), D("0.14")]
    assert values("war", lambda i: i.attack_bonus)[::5] == [D("0.10"), D("0.15")]
    assert values("war", lambda i: i.defense_change)[::5] == [D("0.10"), D("0.15")]
    assert values("fury", lambda i: i.attack_bonus)[::5] == [D("0.20"), D("0.30")]
    assert values("last_breath", lambda i: i.heal_fraction)[::5] == [D("0.35"), D("0.45")]


def test_approved_crafting_costs():
    fees = {
        code: [
            i.recipe.crown_cost
            for i in CONSUMABLE_CATALOG.values()
            if i.id.startswith(f"consumable.{code}.")
        ]
        for code in ("dew", "war", "fury", "last_breath")
    }
    assert {code: (row[0], row[-1]) for code, row in fees.items()} == {
        "dew": (8, 30),
        "war": (12, 45),
        "fury": (18, 70),
        "last_breath": (25, 100),
    }
    assert [definition(f"consumable.belt.{n}").recipe.crown_cost for n in range(4, 11)] == [
        25, 40, 55, 70, 85, 100, 200,
    ]
    assert [definition(f"consumable.odre.{n}").recipe.crown_cost for n in range(2, 11)] == [
        25, 40, 40, 55, 55, 70, 70, 85, 100,
    ]
    for step, (level, profession, _) in {**BELT_UPGRADES}.items():
        item = definition(f"consumable.belt.{step}")
        assert (item.required_level, item.recipe.profession_level) == (level, profession)
    for step, (level, profession, _) in {**VIGOR_UPGRADES}.items():
        item = definition(f"consumable.odre.{step}")
        assert (item.required_level, item.recipe.profession_level) == (level, profession)


def test_blood_stone_heals_and_shields():
    state, event = _use(_combat(), "consumable.blood_stone.tdo.i")
    assert (event.healed, event.barrier_value, event.barrier_duration) == (130, 120, 2)
    # Com a vida cheia ainda vale pela Barreira.
    state, event = _use(_combat("1000"), "consumable.blood_stone.confins.vi")
    assert (event.healed, event.barrier_value) == (0, 180)


def test_dew_heals_exactly_three_turns():
    state, _ = _use(_combat("100"), "consumable.dew.tdo.i")
    for _ in range(4):
        state = act(state, "attack")
    ticks = [e.healed for e in state.mechanic_events if e.action == "regeneration:tick"]
    assert ticks == [100, 100, 100]


def test_war_and_fury_replace_each_other():
    state, _ = _use(_combat(), "consumable.war.tdo.i")
    player = state.fighters["player"]
    assert player.stat("attack") == D("110.0")
    player.cooldowns.clear()
    state, _ = _use(state, "consumable.fury.tdo.i")
    player = state.fighters["player"]
    effects = _effects(player)
    assert set(effects) == {"consumable.mistura.attack", "consumable.mistura.defense"}
    assert player.stat("attack") == D("120.0")
    price = effects["consumable.mistura.defense"]
    assert (price.kind, price.magnitude) == ("debuff", D("0.15"))
    # A DEF perdida é o preço da Fúria: nenhuma Purificação a tira.
    assert consumable_effect_options(state, "consumable.purification") == ()
    assert consumable_effect_options(state, "consumable.purity.tdo.i") == ()


def test_purity_removes_the_whole_dot_and_blocks_only_that_kind():
    state = _combat()
    state.dot_states["player"] = [
        DotState("bleed", 3, 3, D(10), "enemy", stack_snapshots=[D(10)] * 3)
    ]
    (choice, _), = consumable_effect_options(state, "consumable.purity.tdo.i")
    state, _ = _use(state, "consumable.purity.tdo.i", effect=choice)
    player = state.fighters["player"]
    assert not state.dot_states.get("player")
    assert pure_against(player)[0] == "dot:bleed"
    for kind, allowed in (("bleed", False), ("poison", True)):
        assert (
            apply_dot_stacks(
                state, player, kind=kind, snapshots=[D(10)], source="enemy", duration=2,
                application_event=f"teste:{kind}",
            )
            is allowed
        )
    restored = decode(encode(state), state.id, state.ruleset, state.version)
    assert pure_against(restored.fighters["player"]) == pure_against(player)


def test_purity_blocks_the_same_stat_and_expires():
    state = _combat()
    player = state.fighters["player"]
    apply_effect(state, player, Effect("mordida", "defense", D("0.2"), 3, player.opportunity))
    (choice, _), = consumable_effect_options(state, "consumable.purity.tdo.i")
    state, _ = _use(state, "consumable.purity.tdo.i", effect=choice)
    player = state.fighters["player"]
    again = Effect("outra", "defense", D("0.1"), 3, player.opportunity)
    apply_effect(state, player, again)
    assert "outra" not in _effects(player)
    apply_effect(state, player, Effect("lenta", "agility", D("0.1"), 3, player.opportunity))
    assert "lenta" in _effects(player)
    for _ in range(4):
        state = act(state, "attack")
    assert pure_against(state.fighters["player"]) is None


def test_last_breath_only_opens_below_thirty_percent():
    item = "consumable.last_breath.tdo.i"
    assert not combat_consumable_usable(_combat("300"), item)
    assert combat_consumable_options(_combat("300"), (item,)) == ()
    _, event = _use(_combat("299"), item)
    assert event.healed == 350


@pytest.mark.parametrize("kind", ["bleed", "poison", "burn"])
def test_oil_stacks_on_the_next_three_hits(kind):
    state, _ = _use(_combat(), f"consumable.oil_{kind}.tdo.i")
    assert coated_oil(state.fighters["player"]) == (kind, 3)
    for left in (2, 1, 0):
        state = act(state, "attack")
        oil = coated_oil(state.fighters["player"])
        assert (oil[1] if oil else 0) == left
    applied = state.dot_states[state.fighters["enemy"].id][0]
    assert applied.kind == kind and applied.stacks == min(3, 2 if kind == "burn" else 3)


@pytest.mark.parametrize("kind", ["bleed", "poison", "burn"])
def test_bomb_deals_half_attack_and_two_stacks(kind):
    state = _combat()
    before = state.fighters["enemy"].hp
    expected = direct_damage(D(100), D("0.50"), D(100), state.fighters["player"].level)
    (option,) = combat_consumable_options(state, (f"consumable.bomb_{kind}.tdo.i",))
    assert option.target_id == "enemy" and option.effect_id is None
    state, event = _use(state, option.item_id, target="enemy")
    assert event.effective_damage == expected > 0
    assert before - state.fighters["enemy"].hp >= expected
    (dot,) = state.dot_states[state.fighters["enemy"].id]
    assert (dot.kind, dot.stacks) == (kind, 2)


def test_bomb_can_finish_the_fight():
    state = _combat()
    state.fighters["enemy"].hp = D(1)
    state, _ = _use(state, "consumable.bomb_bleed.tdo.i", target="enemy")
    assert state.result == "victory"


@pytest.mark.parametrize(("boss", "factor"), [(False, D(1)), (True, D("0.5"))])
def test_weakening_flasks_are_halved_on_bosses(boss, factor):
    for code, stat, amount in (
        ("guard_break", "defense", D("0.15")),
        ("blinding_ash", "attack", D("0.12")),
    ):
        state, _ = _use(_combat(boss=boss), f"consumable.{code}.tdo.i", target="enemy")
        found = [e for e in state.fighters["enemy"].effects if e.id.startswith("consumable.")]
        assert [(e.stat, e.magnitude) for e in found] == [(stat, amount * factor)]


def test_bosses_are_marked_by_the_encounter():
    state = create_creature_combat(
        uuid4(), "Luiken", "sentinela", "remanescente", D("500"), VIGIA_PARTIDO, 10, None
    )
    assert state.fighters["enemy"].boss
    restored = decode(encode(state), state.id, state.ruleset, state.version)
    assert restored.fighters["enemy"].boss


def test_healing_mixtures_count_for_the_pvp_limit():
    for code, healing in (
        ("blood_stone", True), ("dew", True), ("last_breath", True),
        ("war", False), ("oil_burn", False), ("bomb_burn", False),
    ):
        assert definition(f"consumable.{code}.tdo.i").is_healing is healing
    state, _ = _use(_combat(), "consumable.dew.tdo.i")
    assert consumables_used(state, "player") == 1


def test_screens_name_what_each_flask_did():
    targets = {"bomb_burn", "guard_break", "blinding_ash"}
    for code in ("blood_stone", "dew", "war", "fury", "oil_burn", *sorted(targets)):
        state, event = _use(
            _combat(), f"consumable.{code}.nareth.iii", target="enemy" if code in targets else None
        )
        line = event_line(state, event)
        assert definition(event.action.removeprefix("consumable:")).name in line, code
        history = "\n".join(history_lines(state, "player"))
        assert history and "consumable." not in history + line, code
        player = state.fighters["player"]
        effect_tokens(state, player, class_tokens(state, "player", "player"))


async def _service(database):
    belt, character_id = await _setup(
        database,
        {
            "consumable.belt.4": 1, "consumable.belt.5": 1, "consumable.odre.2": 1,
            "consumable.odre.3": 1, "consumable.vigor.tdo.i": 5,
        },
        level=11,
    )
    return belt, character_id, ConsumableService(database[1], belt.server_id)


async def test_reinforced_flasks_open_slots_in_order(database):
    belt, character_id, service = await _service(database)
    assert await service.use_upgrade(ACTOR, "consumable.belt.5") == "order"
    assert await service.use_upgrade(ACTOR, "consumable.heal") == "unavailable"
    inventory = InventoryService(database[1], belt.server_id)
    view = await inventory.consumable_detail(ACTOR, "consumable.belt.4")
    assert view.upgrade_usable and "3/10" in view.daily_line
    assert await service.use_upgrade(ACTOR, "consumable.belt.4") == "used"
    assert await service.use_upgrade(ACTOR, "consumable.belt.4") == "done"
    assert (await belt.view(ACTOR)).slots == 4
    assert (await _stock(database, character_id))["consumable.belt.4"] == (0, 0)
    async with database[1].begin() as session:
        (await session.get(Character, character_id)).level = 10
    assert await service.use_upgrade(ACTOR, "consumable.belt.5") == "level"
    async with database[1].begin() as session:
        (await session.get(Character, character_id)).level = 11
        session.add(_activity(character_id))
    assert await service.use_upgrade(ACTOR, "consumable.belt.5") == "busy"


async def test_vigor_skin_raises_the_daily_limit(database):
    _, character_id, service = await _service(database)
    now = datetime(2026, 12, 28, 15, 0, tzinfo=UTC)

    async def drink(moment=now):
        async with database[1].begin() as session:
            character = await session.get(Character, character_id)
            character.vigor, character.vigor_regen_at = 0, moment
        return await service.use_vigor_potion(ACTOR, "consumable.vigor.tdo.i", now=moment)

    assert await drink() is not None
    assert await drink() is None, "sem Odre, 1 por dia"
    assert await service.use_upgrade(ACTOR, "consumable.odre.2") == "used"
    assert await drink() is not None, "a segunda abre no mesmo dia"
    assert await drink() is None
    assert await drink(now + timedelta(days=1)) is not None
    async with database[1]() as session:
        character = await session.get(Character, character_id)
        assert (character.vigor_slots, character.vigor_potions_used) == (2, 1)
        left = await session.scalar(
            select(ConsumableStack.quantity).where(
                ConsumableStack.consumable_id == "consumable.vigor.tdo.i"
            )
        )
    assert left == 2


def test_end_turn_keeps_old_snapshots_readable():
    """Lutas abertas antes desta versão não têm a marca de Chefe."""
    state = _combat()
    data = encode(state)
    for fighter in data["fighters"].values():
        fighter.pop("boss")
    restored = decode(data, state.id, state.ruleset, state.version)
    assert not restored.fighters["enemy"].boss
    assert act(restored, "attack") is not restored


def test_wind_gaze_and_wall_raise_their_stats_and_replace_each_other():
    """Misturas de 2027-01-01: Grau I, +10% no atributo percentual e +5 pontos."""
    from asterion.domain.combat import _drink_mixture
    from asterion.domain.consumables import CONSUMABLE_CATALOG

    state = _combat()
    stats = state.fighters["player"].stats
    base = {name: state.fighters["player"].stat(name) for name in ("agility", "evasion", "crit")}

    windy, _ = _use(state, "consumable.wind.tdo.i")
    player = windy.fighters["player"]
    assert player.stat("agility") == base["agility"] * D("1.10")
    assert player.stat("evasion") == base["evasion"] + 5

    # A nova mistura tira a antiga.
    _drink_mixture(windy, player, CONSUMABLE_CATALOG["consumable.gaze.tdo.i"])
    assert player.stat("agility") == base["agility"]
    assert player.stat("crit") == base["crit"] + 5

    walled, _ = _use(_combat(), "consumable.wall.tdo.i")
    player = walled.fighters["player"]
    assert player.stat("block") == stats.block + 5
    assert player.stat("defense") == stats.defense * D("1.10")


def test_colossus_grants_a_barrier_of_max_hp_for_three_turns():
    drunk, event = _use(_combat(), "consumable.colossus.tdo.i")

    assert event.barrier_value == 100  # 10% de 1000 no Grau I
    assert event.barrier_duration == 3
    assert drunk.fighters["player"].barrier == 100
