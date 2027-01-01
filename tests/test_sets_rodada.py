"""Fase 7: os bônus de set nas lutas por rodada (Flagelo e Ruptura do Véu), sem banco."""

import math
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID, uuid4

import pytest

from asterion.application import world_event_veu_combat as sim_module
from asterion.application.battle_recharge import remaining_turns
from asterion.application.flagelo_combat import BossEffects, FlageloRoundSimulator, tick_boss
from asterion.domain import item_passives as ip
from asterion.domain import veu_combat as vc
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.veu_bestiary import creature

D = Decimal
HERO, ALLY = UUID(int=1), UUID(int=2)
ENEMY = "VEU-01"


class _Session:
    def __init__(self, rows):
        self.rows = rows

    async def scalars(self, _query):
        return SimpleNamespace(all=lambda: self.rows)


def _worn(*sets):
    ids = [f"conjunto_{key}_{pieces}" for key, pieces in sets]
    return {passive: ip.PASSIVE_BY_ID[passive].values[ip.SET] for passive in ids}


class Fight:
    """Rodadas de verdade: simulador do motor mais o lote, com o estado guardado entre elas."""

    def __init__(self, monkeypatch, *sets, flagelo=False, enemy_hp=100000, attack=0):
        self.worn = _worn(*sets)

        async def equipment(_session, _character):
            return EquipmentConfigurationSnapshot(1)

        async def arts(_session, _character):
            return SimpleNamespace(art_ids=("class_art.sentinela.golpe_de_guarda",), slots=())

        monkeypatch.setattr(sim_module, "load_equipment_configuration", equipment)
        monkeypatch.setattr(sim_module, "load_active_art_configuration", arts)
        monkeypatch.setattr(
            EquipmentConfigurationSnapshot, "passives", property(lambda _: dict(self.worn))
        )
        self.character = SimpleNamespace(
            id=HERO, name="Teste", character_class="sentinela", race="valeno",
            max_hp=1000, level=30, selected_path=None,
        )
        self.participant = SimpleNamespace(character_id=HERO, hp=None, combat_state={})
        self.flagelo = flagelo
        self.boss = BossEffects()
        self.enemies = {
            ENEMY: vc.EnemyUnit(ENEMY, D(enemy_hp), D(100000), D(attack), D(1), agility=D(10))
        }
        self.round = 0
        self.key = str(uuid4())

    async def turn(
        self, kind="attack", target=ENEMY, *, hit=False, evasion_seed=None, set_seed=None
    ):
        self.round += 1
        sim = FlageloRoundSimulator(30, self.boss) if self.flagelo else (
            sim_module.EngineRoundSimulator()
        )
        action = SimpleNamespace(
            id=uuid4(), character_id=HERO, action_type=kind, target_ref=target,
            art_slot=1 if kind == "art" else None, flask_id=None,
        )
        inputs = await sim.prepare(
            _Session([self.character]), [self.participant], [action], self.enemies,
            f"{self.key}|{self.round}",
        )
        decisions = []
        if hit:
            blow = next(
                a for a in creature(ENEMY).actions if a.coefficient and a.kind.name == "DAMAGE"
            )
            decisions = [vc.EnemyDecisionData(ENEMY, blow.key, (HERO,), False)]
        outcome = vc.resolve_batch(
            self.enemies, inputs.players, inputs.intents, decisions,
            evasion_seed=evasion_seed, set_seed=set_seed,
        )
        self.unit = inputs.players[HERO]
        self.participant.hp = int(self.unit.hp)
        self.participant.combat_state = self.unit.state_data()
        if self.flagelo:
            self.boss = sim.merged()
        self.intent = inputs.intents[0] if inputs.intents else None
        self.action = action
        return outcome

    def flags(self):
        return self.participant.combat_state.get("passives", {})

    def damage(self):
        return self.intent.damage


async def _pair(monkeypatch, sets, steps, **options):
    """Dano do último golpe, mesmo sorteio, sem e com o bônus."""
    totals = []
    key = str(uuid4())
    for chosen in ((), sets):
        fight = Fight(monkeypatch, *chosen, **options)
        fight.key = key
        for kind, extra in steps:
            extra = dict(extra)
            if setup := extra.pop("setup", None):
                setup(fight)
            await fight.turn(kind, **extra)
        totals.append(D(fight.damage()))
    return totals


def _part(fight, fraction):
    return math.ceil(fight.unit.max_hp * D(fraction))


def _near(boosted, base, factor):
    assert base > 0 and abs(boosted - base * D(factor)) <= 2, (base, boosted)


def _with_barrier(fight):
    fight.participant.combat_state = {"barrier": "100", "barrier_turns": 3}


async def test_vaelith_four_alternating(monkeypatch):
    base, boosted = await _pair(monkeypatch, [("vaelith", 4)], [("art", {}), ("attack", {})])
    _near(boosted, base, "1.10")


async def test_arquivo_four_third_art(monkeypatch):
    base, boosted = await _pair(monkeypatch, [("arquivo", 4)], [("art", {})] * 3)
    _near(boosted, base, "1.25")


async def test_korvann_four_with_barrier(monkeypatch):
    base, boosted = await _pair(
        monkeypatch, [("korvann", 4)], [("attack", {"setup": _with_barrier})]
    )
    _near(boosted, base, "1.12")


async def test_sentinela_four_after_defend(monkeypatch):
    base, boosted = await _pair(
        monkeypatch, [("sentinela_vigia", 4)], [("defend", {}), ("attack", {})]
    )
    _near(boosted, base, "1.20")


async def test_korvann_two_defend_barrier(monkeypatch):
    fight = Fight(monkeypatch, ("korvann", 2))
    await fight.turn("defend")
    assert fight.unit.barrier == _part(fight, "0.04")


async def test_sentinela_two_defend_reduces_more(monkeypatch):
    taken = []
    for sets in ((), [("sentinela_vigia", 2)]):
        fight = Fight(monkeypatch, *sets, attack=300)
        outcome = await fight.turn("defend", hit=True)
        taken.append(outcome.damage_taken[HERO])
    assert taken[1] < taken[0], taken


async def test_meridiano_four_turns_off_after_damage(monkeypatch):
    base, boosted = await _pair(
        monkeypatch, [("meridiano", 4)], [("attack", {"hit": True}), ("attack", {})], attack=200
    )
    assert abs(boosted - base) <= 1, (base, boosted)
    base, boosted = await _pair(monkeypatch, [("meridiano", 4)], [("attack", {})] * 2)
    _near(boosted, base, "1.10")


@pytest.mark.parametrize(("pieces", "factor"), [(2, "1.03"), (4, "1.08")])
async def test_camara_takes_more(monkeypatch, pieces, factor):
    taken = []
    sets = [("camara", n) for n in (2, 4) if n <= pieces]
    for chosen in ((), sets):
        fight = Fight(monkeypatch, *chosen, attack=300)
        outcome = await fight.turn("defend", hit=True)
        taken.append(D(outcome.damage_taken[HERO]))
    _near(taken[1], taken[0], factor)


async def test_hemrath_two_and_cripta_on_kill(monkeypatch):
    fight = Fight(monkeypatch, ("hemrath", 2), ("cripta", 2), ("cripta", 4), enemy_hp=1)
    fight.participant.hp = 50
    await fight.turn()
    assert fight.unit.hp == 50 + int(fight.unit.max_hp * D("0.04"))
    assert fight.flags()["set_kill_ready"]
    assert [e for e in fight.unit.effects if e.stat == "attack" and e.magnitude == D("0.08")]


async def test_cripta_four_next_strike(monkeypatch):
    def ready(fight):
        fight.participant.combat_state = {"passives": {"set_kill_ready": True}}

    base, boosted = await _pair(monkeypatch, [("cripta", 4)], [("attack", {"setup": ready})])
    _near(boosted, base, "1.20")


async def test_hemrath_four_overheal(monkeypatch):
    fight = Fight(monkeypatch, ("hemrath", 4), ("cripta", 2), enemy_hp=1)
    await fight.turn()
    assert fight.unit.hp == fight.unit.max_hp
    assert fight.unit.barrier == int(fight.unit.max_hp * D("0.04"))


async def test_bastilha_four_lifesteal(monkeypatch):
    fight = Fight(monkeypatch, ("bastilha", 4))
    fight.participant.hp = 50
    await fight.turn()
    expected = D(fight.damage()) * D("0.04")
    assert fight.unit.hp > 50 and abs(fight.unit.hp - 50 - expected) <= 2, (fight.unit.hp, expected)


async def test_azharel_and_cisterna_hasten(monkeypatch):
    fight = Fight(monkeypatch, ("azharel", 4))
    fight.worn["conjunto_azharel_2"] = D(1000)  # crítico certo
    await fight.turn()
    assert fight.flags()["haste"] == {str(fight.action.id): "one"}
    fight = Fight(monkeypatch, ("cisterna", 4))
    await fight.turn("consumable", "consumable.bomb_poison.tdo.i")
    assert fight.flags()["haste"] == {str(fight.action.id): "all"}


def test_recharge_hastened():
    blocked = {"defend": 1, "art1": 3, "art2": 3, "art3": 3}
    used = [("art", 1, 1), ("art", 2, 1)]
    assert remaining_turns(blocked, used, 3) == {"art1": 2, "art2": 2}
    assert remaining_turns(blocked, used, 3, [(2, "one", None)]) == {"art1": 1, "art2": 2}
    assert remaining_turns(blocked, used, 3, [(2, "all", None)]) == {"art1": 1, "art2": 1}
    assert remaining_turns(blocked, used, 3, [(2, "one", "art1")]) == {"art1": 2, "art2": 1}


@pytest.mark.parametrize("flagelo", [True, False])
async def test_enfermaria(monkeypatch, flagelo):
    fight = Fight(monkeypatch, ("enfermaria", 2), ("enfermaria", 4), flagelo=flagelo)
    fight.participant.hp = 50
    fight.participant.combat_state = {
        "dots": [{"kind": "bleed", "snapshots": ["10"], "remaining": 3, "source": ENEMY}]
    }
    await fight.turn("consumable", "consumable.heal")
    assert fight.unit.barrier == _part(fight, "0.06")
    assert not fight.unit.dots


async def test_varkhenn_two_ruptura_and_fosso_two(monkeypatch):
    for sets, limit in (([("varkhenn", 2)], D("1.10")), ([("fosso", 2)], None)):
        base, boosted = await _pair(
            monkeypatch, sets, [("consumable", {"target": "consumable.bomb_poison.tdo.i"})]
        )
        # Varkhenn só aumenta o Veneno da bomba, não o impacto dela.
        assert boosted > base, (base, boosted)
        if limit:
            assert boosted <= base * limit + 2, (base, boosted)


async def test_varkhenn_two_flagelo_ticks(monkeypatch):
    # O bônus de 4 peças é sorteio (50%); aqui a Queimadura precisa sair.
    monkeypatch.setattr("asterion.domain.combat._passive_chance", lambda *_: True)
    totals = []
    for sets in ((), [("varkhenn", 2)]):
        fight = Fight(monkeypatch, *sets, ("varkhenn", 4), flagelo=True)
        await fight.turn("art")
        assert fight.boss.dots
        for dot in fight.boss.dots:
            dot.state.stack_snapshots = [D(10000)]
        totals.append(tick_boss(fight.boss, D(0))[1][0][1])
    assert totals[1] > totals[0], totals
    _near(D(totals[1]), D(totals[0]), "1.10")


def _marked(fight):
    enemy = fight.enemies[ENEMY]
    enemy.weak_turns, enemy.poison_stacks, enemy.poison_turns = 3, 2, 3


@pytest.mark.parametrize("key", [("nharvek", 2), ("fosso", 4)])
async def test_ruptura_marks_on_enemy(monkeypatch, key):
    base, boosted = await _pair(monkeypatch, [key], [("attack", {"setup": _marked})])
    _near(boosted, base, "1.08" if key[0] == "nharvek" else "1.10")


async def test_ruptura_venom_bomb_leaves_mark(monkeypatch):
    fight = Fight(monkeypatch)
    await fight.turn("consumable", "consumable.bomb_poison.tdo.i")
    assert fight.enemies[ENEMY].poison_stacks >= 2


async def test_observatorio_four_flagelo_dodge_then_crit(monkeypatch):
    fight = Fight(monkeypatch, ("observatorio", 4), flagelo=True, attack=100)
    fight.worn["conjunto_observatorio_2"] = D(1000)  # esquiva certa (até o teto do motor)
    for attempt in range(60):
        await fight.turn("attack", hit=True, evasion_seed=f"s{attempt}")
        if fight.flags().get("set_sure_crit"):
            break
    assert fight.flags()["set_sure_crit"]
    await fight.turn()
    assert fight.intent.critical and not fight.flags()["set_sure_crit"]


async def _until(fight, kind, flag, seed_name):
    for attempt in range(80):
        fight.participant.hp = None
        outcome = await fight.turn("attack", hit=True, **{seed_name: f"s{attempt}"})
        if any(item["kind"] == kind for item in outcome.history):
            return outcome
    raise AssertionError(flag)


@pytest.mark.parametrize("flagelo", [True, False])
async def test_block_only_for_set_wearers(monkeypatch, flagelo):
    seed = "evasion_seed" if flagelo else "set_seed"
    fight = Fight(
        monkeypatch, ("pedreira", 2), ("pedreira", 4), ("nharvek", 4),
        flagelo=flagelo, attack=100,
    )
    fight.worn["conjunto_pedreira_2"] = D(1000)  # Bloqueio no teto de 30%
    await _until(fight, "player_blocked", "bloqueio", seed)
    assert fight.unit.barrier > 0
    enemy = fight.enemies[ENEMY]
    assert enemy.block_weak == D("0.10") and enemy.block_weak_turns == 2
    assert enemy.effective_attack == D(90)
    plain = Fight(monkeypatch, flagelo=flagelo, attack=100)
    with pytest.raises(AssertionError):
        await _until(plain, "player_blocked", "bloqueio", seed)


async def test_dodge_in_ruptura_only_for_observatorio(monkeypatch):
    fight = Fight(monkeypatch, ("observatorio", 2), ("observatorio", 4), attack=100)
    fight.worn["conjunto_observatorio_2"] = D(1000)
    await _until(fight, "player_dodged", "esquiva", "set_seed")
    await fight.turn()
    assert fight.intent.critical
    plain = Fight(monkeypatch, attack=100)
    with pytest.raises(AssertionError):
        await _until(plain, "player_dodged", "esquiva", "set_seed")
