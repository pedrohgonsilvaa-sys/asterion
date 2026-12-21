import asyncio
from decimal import Decimal
from uuid import uuid4

from asterion.application.round import RoundService
from asterion.domain.arts import ORACULO_ART_IDS
from asterion.domain.class_trials import class_player_actions
from asterion.domain.combat import (
    DotState,
    Effect,
    act,
    consumable_available,
    effective_heal_amount,
    use_heal_consumable,
    use_purification_consumable,
)
from asterion.domain.combat_math import Stats, dot_damage
from asterion.domain.road import CREATURES, create_creature_combat

D = Decimal


# Cenário de meio de combate: a criatura já abriu (o Desbravar real abre com o jogador).
def _combat():
    state = create_creature_combat(
        uuid4(),
        "Heroa",
        "sentinela",
        "remanescente",
        D("500"),
        CREATURES[0],
        1,
        None,
    )
    state.fighters["player"].stats = Stats(D("1000"), D("100"), D("0"), D("100"))
    state.fighters["player"].hp = D("400")
    state.fighters["enemy"].stats = Stats(D("1000"), D("100"), D("0"), D("50"))
    state.fighters["enemy"].hp = D("1000")
    return state


def _service():
    return RoundService(None, "ocaso")


def test_dot_damage_uses_half_effective_defense_and_no_rng():
    snapshots = [D("100"), D("120")]
    low_def = dot_damage(snapshots, D("0.12"), D("0"), 1)
    defended = dot_damage(snapshots, D("0.12"), D("100"), 1)
    assert low_def == 27
    assert 0 < defended < low_def
    assert dot_damage(snapshots, D("0.12"), D("100"), 1) == defended


def test_heal_consumable_is_22_percent_floor_and_shares_cd2():
    state = _combat()
    before_version = state.version
    healed = use_heal_consumable(state)
    assert healed.version == before_version + 1
    # Regra v1.92: o inimigo age logo depois da cura (um ataque por rodada). O golpe pode
    # ser crítico (sorteio), então o valor esperado sai do próprio evento do golpe.
    bite = healed.events[-1]
    assert healed.fighters["player"].hp == D("620") - D(bite.effective_damage)
    assert healed.events[-2].action == "consumable:heal"
    assert consumable_available(healed) is False

    advanced = use_heal_consumable(healed)
    assert advanced is healed

    advanced = act(healed, "attack")
    assert consumable_available(advanced) is True


def test_round_heal_estimate_and_manual_heal_share_burn_modifier():
    state = _combat()
    state.dot_states["player"] = [
        DotState(
            "burn", 2, 2, D("100"), "enemy", [D("100"), D("120")], stack_cap=2
        )
    ]
    service = _service()
    assert service._effective_heal(state) == D("198")
    assert service._effective_heal(state) == effective_heal_amount(state)

    class FakeSession:
        async def scalar(self, _statement):
            return 1

    selected = asyncio.run(
        service._choose_round_action(
            FakeSession(),
            type("Character", (), {"id": uuid4()})(),
            type("Round", (), {"prepared_heal": True, "prepared_purify": False})(),
            state,
            consumable_uses=0,
            consumable_limit=1,
        )
    )
    assert selected == ("heal", None)

    healed = use_heal_consumable(state)
    assert healed.events[-2].healed == D("198")


def test_purification_removes_only_oldest_dot_stack():
    state = _combat()
    state.dot_states["player"] = [
        DotState(
            "poison",
            3,
            3,
            D("100"),
            "enemy",
            [D("100"), D("200"), D("300")],
        )
    ]
    purified = use_purification_consumable(state, dot_index=0)
    dot = purified.dot_states["player"][0]
    assert dot.stacks == 2
    assert dot.stack_snapshots == [D("200"), D("300")]
    assert dot.snapshot_attack == D("200")


def test_purification_tiers_match_approved_thresholds():
    service = _service()
    state = _combat()

    state.dot_states["player"] = [
        DotState("poison", 2, 1, D("100"), "enemy", [D("100"), D("100")])
    ]
    assert service._purification_candidate(state, "critical") is None
    assert service._purification_candidate(state, "high") == ("purify_dot", 0)

    state.dot_states["player"] = [
        DotState("poison", 1, 3, D("500"), "enemy", [D("500")])
    ]
    assert service._purification_candidate(state, "critical") == ("purify_dot", 0)

    state.dot_states["player"] = []
    state.fighters["player"].effects = [
        Effect("antiheal", "healing_received", D("0.20"), 1, 0)
    ]
    state.fighters["player"].hp = D("400")
    assert service._purification_candidate(state, "critical") == ("purify_effect", 0)

    state.fighters["player"].hp = D("700")
    state.fighters["player"].effects = [
        Effect("slow", "agility", D("0.18"), 2, 0)
    ]
    assert service._purification_candidate(state, "critical") is None
    assert service._purification_candidate(state, "high") == ("purify_effect", 0)


def test_purification_selection_prioritizes_dot_without_rng():
    service = _service()
    state = _combat()
    state.dot_states["player"] = [
        DotState("poison", 2, 1, D("100"), "enemy", [D("100"), D("100")])
    ]
    state.fighters["player"].effects = [
        Effect("antiheal", "healing_received", D("0.40"), 3, 0)
    ]
    state.fighters["player"].hp = D("700")

    first = service._purification_candidate(state, "high")
    second = service._purification_candidate(state, "high")
    assert first == second == ("purify_dot", 0)


def test_predictable_lethal_dot_is_purified_before_other_priorities():
    service = _service()
    state = _combat()
    state.fighters["player"].hp = D("10")
    state.dot_states["player"] = [
        DotState("poison", 1, 2, D("100"), "enemy", [D("100")])
    ]
    assert service._lethal_purification_candidate(state) == ("purify_dot", 0)



def test_predictable_lethal_dot_uses_full_next_tick_pressure():
    service = _service()
    state = _combat()
    state.fighters["player"].hp = D("20")
    state.dot_states["player"] = [
        DotState("poison", 2, 2, D("100"), "enemy", [D("100"), D("100")])
    ]
    # Full next tick is 24, while removing the oldest stack reduces it to 12.
    assert service._lethal_purification_candidate(state) == ("purify_dot", 0)


def test_bleed_aggressive_rider_uses_each_stack_snapshot():
    state = _combat()
    state.fighters["player"].hp = D("400")
    state.fighters["enemy"].hp = D("1")
    state.dot_states["player"] = [
        DotState("bleed", 2, 2, D("100"), "enemy", [D("100"), D("300")])
    ]
    result = act(state, "attack")
    # Rider = floor((100 + 300) * 3%) = 12; enemy dies before responding.
    assert result.fighters["player"].hp == D("388")


def test_consumable_budget_gates_automatic_choice_even_when_heal_is_critical():
    service = _service()
    state = _combat()
    state.fighters["player"].hp = D("250")

    class FakeSession:
        async def scalar(self, _statement):
            return 9

    import asyncio

    allowed = asyncio.run(
        service._choose_round_action(
            FakeSession(),
            type("Character", (), {"id": uuid4()})(),
            type("Round", (), {"prepared_heal": True, "prepared_purify": False})(),
            state,
            consumable_uses=0,
            consumable_limit=1,
        )
    )
    exhausted = asyncio.run(
        service._choose_round_action(
            FakeSession(),
            type("Character", (), {"id": uuid4()})(),
            type("Round", (), {"prepared_heal": True, "prepared_purify": False})(),
            state,
            consumable_uses=1,
            consumable_limit=1,
        )
    )
    assert allowed == ("heal", None)
    assert exhausted != ("heal", None)


def test_round_does_not_automatically_select_augurio_favoravel_buff():
    state = _combat()
    state.fighters["enemy"].takes_turn = False
    state.player_actions = class_player_actions(
        "oraculo", (ORACULO_ART_IDS["augurio_favoravel"],)
    )
    state = act(state, "defend")

    selected = asyncio.run(
        _service()._choose_round_action(
            object(),
            type("Character", (), {"id": uuid4()})(),
            type("Round", (), {"prepared_heal": False, "prepared_purify": False})(),
            state,
            consumable_uses=0,
            consumable_limit=0,
        )
    )

    assert selected == ("action", "attack")
