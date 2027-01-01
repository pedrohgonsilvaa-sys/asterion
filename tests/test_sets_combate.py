"""Fase 7: cada bônus dos 18 sets ligado numa luta de verdade (motor do Desbravar)."""

from decimal import Decimal
from uuid import uuid4

import pytest

from asterion.domain import item_passives as ip
from asterion.domain.class_trials import LUMINAR_ART_IDS
from asterion.domain.combat import (
    PASSIVE_STATE_KEY,
    Effect,
    act,
    apply_dot_stacks,
    player_actions_for,
    use_combat_consumable,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import (
    CREATURES,
    CreatureCombatantSpec,
    PlayerCombatantSpec,
    create_creature_party_combat,
)
from tests.test_itens_etapa4 import _events, _fighting

D = Decimal


def _bonus(key, pieces):
    passive = ip.PASSIVE_BY_ID[f"conjunto_{key}_{pieces}"]
    return passive.id, passive.values[ip.SET]


def _state(key=None, pieces=2, **options):
    state = _fighting(**options)
    if key:
        passive_id, value = _bonus(key, pieces)
        state.fighters["player"].passives = {passive_id: value}
    return state


def _flags(state):
    return state.fighters["player"].path_state.setdefault(PASSIVE_STATE_KEY, {})


def _art(state):
    """Uma Arte de dano que dá para usar agora."""
    for action_id, action in player_actions_for(state, "player").items():
        if action_id != "attack" and action.coefficient > 0 and action.target_mode == "opponent":
            if act(state, action_id) is not state:
                return action_id
    raise AssertionError("sem Arte de dano")


def _damage(key, pieces, setup, action="attack"):
    """Dano do mesmo golpe (mesmo sorteio) sem e com o bônus."""
    combat_id = uuid4()
    totals = []
    for chosen in (None, key):
        state = _state(chosen, pieces)
        state.id = combat_id
        setup(state)
        action_id = _art(state) if action == "art" else action
        first = len(state.events)
        after = act(state, action_id)
        totals.append(sum(e.damage for e in after.events[first:] if e.actor == "player"))
    return D(totals[0]), D(totals[1])


def _poison(state, stacks=2):
    for index in range(stacks):
        apply_dot_stacks(
            state, state.fighters["enemy"], kind="poison", snapshots=[D(10)], source="player",
            duration=3, application_event=f"t{index}",
        )


def _weaken(state):
    enemy = state.fighters["enemy"]
    enemy.effects.append(
        Effect("t.weak", "attack", D("0.1"), 3, enemy.opportunity, kind="debuff")
    )


def _hurt_enemy(state):
    state.fighters["enemy"].hp = D("50000")


def _low_hp(state):
    state.fighters["player"].hp = D("400")


def _barrier(state):
    player = state.fighters["player"]
    player.barrier, player.barrier_remaining = D("1000"), 2


def _flag(name, value=True):
    def setup(state):
        _flags(state)[name] = value

    return setup


def _nothing(state):
    pass


STRIKES = [
    ("nharvek", 2, _weaken, "attack", "1.08"),
    ("korvann", 4, _barrier, "attack", "1.12"),
    ("vaelith", 4, _flag("set_last_kind", "art"), "attack", "1.10"),
    ("cripta", 4, _flag("set_kill_ready"), "attack", "1.20"),
    ("sentinela_vigia", 4, _flag("set_defend_ready"), "attack", "1.20"),
    ("fosso", 4, _poison, "attack", "1.10"),
    ("meridiano", 2, _nothing, "attack", "1.10"),
    ("meridiano", 4, _nothing, "attack", "1.10"),
    ("bastilha", 2, _low_hp, "attack", "1.06"),
    ("arquivo", 2, _nothing, "art", "1.04"),
    ("arquivo", 4, _flag("set_arts", 2), "art", "1.25"),
    ("camara", 2, _nothing, "attack", "1.04"),
    ("camara", 4, _nothing, "attack", "1.08"),
]


@pytest.mark.parametrize(("key", "pieces", "setup", "action", "factor"), STRIKES)
def test_strike_bonus(key, pieces, setup, action, factor, monkeypatch):
    from asterion.domain import combat

    for name in ("SET_LAST_KIND", "SET_KILL_READY", "SET_DEFEND_READY", "SET_ARTS", "SET_HURT"):
        assert getattr(combat, name)
    base, boosted = _damage(key, pieces, setup, action)
    assert base > 0 and abs(boosted - base * D(factor)) <= 2, (base, boosted)


# ---------------------------------------------------------------- outros bônus


def _wear(state, *bonuses, **values):
    player = state.fighters["player"]
    player.passives = dict(_bonus(key, pieces) for key, pieces in bonuses)
    player.passives.update({name: D(value) for name, value in values.items()})
    return player


def _enemy_hits(state, attack="100"):
    enemy = state.fighters["enemy"]
    enemy.stats = type(enemy.stats)(D("100000"), D(attack), D("100"), D("50"))


def _until(happened, *bonuses, hits=False, action="attack", setup=_nothing, **values):
    """Repete a ação com sorteios diferentes até a luta mostrar o que se espera (chance baixa)."""
    for _ in range(2000):
        state = _state()
        _wear(state, *bonuses, **values)
        if hits:
            _enemy_hits(state)
        setup(state)
        action_id = _art(state) if action == "art" else action
        after = act(state, action_id)
        if happened(after):
            return after, action_id
    raise AssertionError("não aconteceu em 2000 lutas")


def _dots(state, fighter="enemy"):
    target = state.fighters[fighter]
    return [d for d in state.dot_states.get(target.id, ()) if d.remaining > 0]


def test_varkhenn_two_burns_harder():
    totals = []
    combat_id = uuid4()
    for chosen in (None, "varkhenn"):
        state = _state(chosen)
        state.id = combat_id
        apply_dot_stacks(
            state, state.fighters["enemy"], kind="burn", snapshots=[D(1000)], source="player",
            duration=3, application_event="t",
        )
        hp = state.fighters["enemy"].hp
        first = len(state.events)
        after = act(state, "attack")
        direct = sum(e.damage for e in after.events[first:] if e.actor == "player")
        totals.append(hp - after.fighters["enemy"].hp - direct)
    assert totals[0] > 0 and abs(totals[1] - totals[0] * D("1.10")) <= 2, totals


def test_varkhenn_four_art_burns():
    burned = []
    for _ in range(60):
        state = _state("varkhenn", 4)
        after = act(state, _art(state))
        burned.append(any(d.kind == "burn" for d in _dots(after)))
    # 50% de chance: queima às vezes, não sempre (autor, 2027-01-01).
    assert 10 < sum(burned) < 50


def test_nharvek_four_block_weakens_the_attacker():
    after, _ = _until(
        lambda s: any(e.id.startswith("conjunto.nharvek") for e in s.fighters["enemy"].effects),
        ("nharvek", 4), ("pedreira", 2), hits=True,
    )
    assert after


def test_pedreira_four_block_gives_barrier_and_two_adds_block():
    after, _ = _until(
        lambda s: _events(s, "conjunto_pedreira_4"), ("pedreira", 2), ("pedreira", 4), hits=True
    )
    assert _events(after, "conjunto_pedreira_4")[0].barrier_value == 40


@pytest.mark.parametrize(
    ("key", "stat", "extra"), [("azharel", "crit", 3), ("observatorio", "evasion", "1.5"),
                               ("pedreira", "block", 2)],
)
def test_stat_bonus(key, stat, extra):
    player = _state().fighters["player"]
    base = player.stat(stat)
    _wear(_state(), (key, 2))
    state = _state(key, 2)
    assert state.fighters["player"].stat(stat) - base == D(str(extra))


def test_observatorio_four_dodge_guarantees_crit():
    after, _ = _until(
        lambda s: _flags(s).get("set_sure_crit"),
        ("observatorio", 4), ("observatorio", 2), hits=True,
    )
    second = act(after, "attack")
    assert [e for e in second.events[len(after.events):] if e.actor == "player"][0].critical


def test_azharel_four_crit_hastens_another_art():
    state = _state()
    player = _wear(state, ("azharel", 4))
    player.stats = type(player.stats)(D("1000"), D("100"), D("0"), D("100"))
    art = _art(state)
    hastened = False
    for _ in range(2000):
        state = _state()
        player = _wear(state, ("azharel", 4), conjunto_azharel_2="100")
        other = next(k for k in player_actions_for(state, "player") if k != "attack")
        player.cooldowns[other] = player.opportunity + 5
        after = act(state, "attack")
        if _events(after, "conjunto_azharel_4"):
            assert after.fighters["player"].cooldowns[other] == player.opportunity + 4
            hastened = True
            break
    assert art and hastened


def _kill(state):
    state.fighters["enemy"].hp = D("1")


def test_hemrath_two_and_cripta_two_and_four_on_kill():
    state = _state()
    player = _wear(state, ("hemrath", 2), ("cripta", 2), ("cripta", 4))
    player.hp = D("500")
    _kill(state)
    after = act(state, "attack")
    fighter = after.fighters["player"]
    assert fighter.hp == 540
    assert _flags(after)["set_kill_ready"]
    assert [e for e in fighter.effects if "hemrath" in e.id and e.magnitude == D("0.08")]


def test_hemrath_four_overheal_becomes_barrier():
    state = _state()
    _wear(state, ("hemrath", 4), ("cripta", 2))
    state.fighters["player"].hp = D("990")
    _kill(state)
    state.fighters["player"].passives["conjunto_cripta_2"] = D("0.04")
    after = act(state, "attack")
    (event,) = _events(after, "conjunto_hemrath_4")
    assert event.barrier_value == 30


def test_korvann_two_defend_gives_barrier_and_sentinela_four_arms():
    state = _state()
    _wear(state, ("korvann", 2), ("sentinela_vigia", 4))
    after = act(state, "defend")
    (event,) = _events(after, "conjunto_korvann_2")
    assert event.barrier_value == 40
    assert _flags(after)["set_defend_ready"]


def test_sentinela_two_defend_takes_less():
    totals = []
    combat_id = uuid4()
    for chosen in (None, "sentinela_vigia"):
        state = _state(chosen, hp="1000")
        state.id = combat_id
        _enemy_hits(state, "1000")
        first = len(state.events)
        after = act(state, "defend")
        totals.append(sum(e.damage for e in after.events[first:] if e.actor == "enemy"))
    assert 0 < totals[1] < totals[0], totals


def test_vaelith_two_critical_hits_harder():
    totals = []
    combat_id = uuid4()
    for bonus in ((), (("vaelith", 2),)):
        state = _state()
        state.id = combat_id
        _wear(state, *bonus, conjunto_azharel_2="100")
        first = len(state.events)
        after = act(state, "attack")
        event = next(e for e in after.events[first:] if e.actor == "player")
        assert event.critical
        totals.append(D(event.damage))
    assert abs(totals[1] - totals[0] * D("1.12")) <= 2, totals


def test_fosso_two_poison_lasts_longer():
    durations = []
    for chosen in (None, "fosso"):
        state = _state(chosen)
        _poison(state, 1)
        durations.append(_dots(state)[0].remaining)
    assert durations[1] == durations[0] + 1


def test_bastilha_four_drains_below_half():
    state = _state()
    _wear(state, ("bastilha", 4))
    state.fighters["player"].hp = D("300")
    state.fighters["enemy"].stats = type(state.fighters["enemy"].stats)(
        D("100000"), D("0"), D("0"), D("50")
    )
    state.fighters["player"].stats = type(state.fighters["player"].stats)(
        D("1000"), D("1000"), D("0"), D("100")
    )
    after = act(state, "attack")
    (event,) = _events(after, "conjunto_bastilha_4")
    damage = next(e.damage for e in after.events if e.actor == "player")
    assert abs(event.healed - D(damage) * D("0.04")) <= 1 and event.healed > 0


@pytest.mark.parametrize(("pieces", "factor"), [((2,), "1.03"), ((2, 4), "1.08")])
def test_camara_takes_more(pieces, factor):
    totals = []
    combat_id = uuid4()
    for chosen in ((), tuple(("camara", p) for p in pieces)):
        state = _state()
        state.id = combat_id
        _wear(state, *chosen)
        _enemy_hits(state, "3000")
        player = state.fighters["player"]
        player.stats = type(player.stats)(D("100000"), D("100"), D("0"), D("100"))
        player.hp = D("100000")
        after = act(state, "attack")
        totals.append(D("100000") - after.fighters["player"].hp)
    assert totals[0] > 0 and abs(totals[1] - totals[0] * D(factor)) <= 3, totals


# ---------------------------------------------------------------- frascos


def test_enfermaria_heal_flask_cleanses_and_gives_barrier():
    state = _state()
    _wear(state, ("enfermaria", 2), ("enfermaria", 4))
    state.fighters["player"].hp = D("500")
    _weaken_player(state)
    after = use_combat_consumable(state, "consumable.heal")
    assert not [e for e in after.fighters["player"].effects if e.id == "t.weak"]
    (event,) = _events(after, "conjunto_enfermaria_4")
    assert event.barrier_value == 60


def _weaken_player(state):
    player = state.fighters["player"]
    player.effects.append(
        Effect("t.weak", "attack", D("0.1"), 3, player.opportunity, kind="debuff")
    )


def test_cisterna_two_bomb_hits_harder():
    totals = []
    combat_id = uuid4()
    for chosen in (None, "cisterna"):
        state = _state(chosen)
        state.id = combat_id
        hp = state.fighters["enemy"].hp
        after = use_combat_consumable(state, "consumable.bomb_bleed.tdo.i", target_id="enemy")
        assert after.version != state.version
        totals.append(hp - after.fighters["enemy"].hp)
    assert totals[0] > 0 and abs(totals[1] - totals[0] * D("1.10")) <= 2, totals


def test_cisterna_four_flask_hastens_arts():
    state = _state()
    player = _wear(state, ("cisterna", 4))
    player.hp = D("500")
    art = next(k for k in player_actions_for(state, "player") if k != "attack")
    plain = []
    combat_id = uuid4()
    for bonus in ((), (("cisterna", 4),)):
        state = _state()
        state.id = combat_id
        player = _wear(state, *bonus)
        player.hp = D("500")
        player.cooldowns[art] = player.opportunity + 5
        after = use_combat_consumable(state, "consumable.heal")
        plain.append(after.fighters["player"].cooldowns[art])
    assert plain[1] == plain[0] - 1, plain


# ---------------------------------------------------------------- aliado (Santuário)


def _duo(*bonuses):
    renew = LUMINAR_ART_IDS["renovacao"]
    specs = tuple(
        PlayerCombatantSpec(
            f"p{i}", f"c{i}", f"J{i}", "luminar", "remanescente", 50, D("500"),
            EquipmentConfigurationSnapshot(0), (renew,),
        )
        for i in (1, 2)
    )
    state = create_creature_party_combat(
        uuid4(), "J1", "luminar", "remanescente", D("500"),
        (CreatureCombatantSpec(CREATURES[0], 1, "enemy"),),
        player_level=50, party=specs, player_first=True,
    )
    state.fighters["p1"].passives = dict(_bonus("santuario", p) for p in bonuses)
    state.fighters["p2"].hp = D("10")
    enemy = state.fighters["enemy"]
    enemy.stats = type(enemy.stats)(D("100000"), D("0"), D("100"), D("1"))
    enemy.hp = D("100000")
    state.order, state.turn_index = ("p1", "p2", "enemy"), 0
    return state, renew


def test_santuario_heals_more_and_empowers_the_ally():
    healed = []
    for bonuses in ((), (2,), (4,)):
        state, renew = _duo(*bonuses)
        after = act(state, renew, actor_key="p1", target_id="p2")
        event = next(e for e in after.events if e.actor == "p1")
        healed.append(D(event.healed))
        buffs = [e for e in after.fighters["p2"].effects if "santuario" in e.id]
        assert bool(buffs) == (bonuses == (4,))
    assert healed[0] > 0 and abs(healed[1] - healed[0] * D("1.08")) <= 2, healed
