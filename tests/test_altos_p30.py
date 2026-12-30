from decimal import Decimal
from uuid import uuid4

from asterion.domain.altos_colossus import (
    ESCORA_IDS,
    ESCORA_KEYS,
    configure_colossus_encounter,
)
from asterion.domain.combat import (
    Action,
    Combat,
    Fighter,
    _damage_aura_reduction,
    _resolve_phase_triggers,
)
from asterion.domain.combat_math import CombatStats, enemy_stats
from asterion.domain.road import (
    ALTOS_COLOSSO_CINEREO,
    ARCHETYPE,
    CATEGORY,
    creature_for,
)
from asterion.domain.rounding import game_ceil

D = Decimal
P30_HEALING_POTION = "consumable.heal.varzeas.iv"


def _callback_update(data: str, *, actor: int, update_id: int) -> dict:
    return {
        "update_id": update_id,
        "callback_query": {
            "id": str(update_id),
            "from": {"id": actor, "is_bot": False, "first_name": "Player"},
            "chat_instance": "altos-p30-consumable-test",
            "data": data,
            "message": {
                "message_id": update_id,
                "date": 1,
                "from": {"id": 123456, "is_bot": True, "first_name": "Asterion"},
                "chat": {"id": actor, "type": "private"},
                "text": "Asterion",
            },
        },
    }






def _combat_fixture() -> Combat:
    stats = CombatStats(
        hp=D(1000),
        attack=D(100),
        defense=D(100),
        agility=D(50),
    )
    enemy_actions = {
        key: Action(key, key, D(1))
        for key in (
            "golpe_contraforte",
            "marca_carga",
            "placa_sustentacao",
            "varredura_contrapeso",
            "carga_distribuida",
        )
    }
    return Combat(
        id=uuid4(),
        ruleset="test-combat-ruleset",
        fighters={
            "enemy": Fighter(
                ALTOS_COLOSSO_CINEREO,
                "Colosso Cinéreo",
                50,
                stats,
                stats.hp,
                side="enemy",
            ),
            "player": Fighter(
                "character.test",
                "Aventureiro",
                50,
                stats,
                stats.hp,
                side="player",
            ),
        },
        player_actions={},
        enemy_actions=enemy_actions,
        ai_cycle=tuple(enemy_actions),
    )


def test_p30_colossus_phase_machine_matches_final_escora_contract():
    boss_profile = creature_for(ALTOS_COLOSSO_CINEREO)
    assert (
        boss_profile.name,
        boss_profile.category,
        boss_profile.archetype,
        boss_profile.unlock_level,
        boss_profile.max_level,
        boss_profile.weight,
    ) == ("Colosso Cinéreo", "boss", "armored", 50, 50, 0)
    assert tuple(action[0] for action in boss_profile.actions) == (
        "golpe_contraforte",
        "marca_carga",
        "placa_sustentacao",
        "varredura_contrapeso",
        "carga_distribuida",
    )
    assert boss_profile.ai == (
        "golpe_contraforte",
        "marca_carga",
        "placa_sustentacao",
        "varredura_contrapeso",
        "carga_distribuida",
    )
    assert boss_profile.ai_priority == ()
    action_rows = {action[0]: action for action in boss_profile.actions}
    assert action_rows["carga_distribuida"][2] == D("1.45")
    assert action_rows["carga_distribuida"][8] is True
    assert action_rows["carga_distribuida"][9] == 5

    combat = configure_colossus_encounter(_combat_fixture())
    boss = combat.fighters["enemy"]
    reference = enemy_stats(50, CATEGORY["common"], ARCHETYPE["balanced"])
    for key, element_id in zip(ESCORA_KEYS, ESCORA_IDS, strict=True):
        escora = combat.fighters[key]
        assert escora.id == element_id
        assert escora.stats.hp == game_ceil(reference.hp * D("0.25"))
        assert escora.stats.defense == reference.defense * D("0.80")
        assert escora.hp == 0 and escora.encounter_hidden
        assert not escora.takes_turn and escora.required_for_victory is False

    assert _damage_aura_reduction(combat, "enemy") == 0
    boss.hp = boss.stats.hp * D("0.70")
    _resolve_phase_triggers(combat)
    assert combat.phase_id == "phase_ii"
    assert all(combat.fighters[key].hp > 0 for key in ESCORA_KEYS)
    assert all(not combat.fighters[key].encounter_hidden for key in ESCORA_KEYS)
    assert _damage_aura_reduction(combat, "enemy") == D("0.12")

    combat.fighters[ESCORA_KEYS[0]].hp = 0
    boss.hp = boss.stats.hp * D("0.35")
    _resolve_phase_triggers(combat)
    expected_barrier = (boss.stats.hp * D("0.06")).to_integral_value(rounding="ROUND_FLOOR")
    assert combat.phase_id == "phase_iii"
    assert boss.barrier == expected_barrier
    assert boss.barrier_remaining == -1
    assert all(combat.fighters[key].hp == 0 for key in ESCORA_KEYS)
    assert combat.fighters[ESCORA_KEYS[0]].hp == 0
    _resolve_phase_triggers(combat)
    assert boss.barrier == expected_barrier

    actions = combat.enemy_actions
    assert actions["placa_sustentacao"].max_uses_per_combat == 2
    assert actions["placa_sustentacao"].self_barrier_hp_fraction == D("0.08")
    assert "phase_iii" not in actions["placa_sustentacao"].phase_ids
    assert actions["carga_distribuida"].skip_if_actor_last_action == ("carga_distribuida",)
















