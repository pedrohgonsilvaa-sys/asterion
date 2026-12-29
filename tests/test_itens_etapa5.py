"""Etapa 5 dos itens: bônus dos sets especiais e drops novos."""

from decimal import Decimal
from uuid import uuid4

import pytest

from asterion.bot.combat_duel_hud import history_lines
from asterion.bot.item_lines import passive_text
from asterion.domain import item_passives as ip
from asterion.domain import veu_combat as vc
from asterion.domain.combat import act, apply_dot_stacks, healing_received_multiplier
from asterion.domain.consumables import (
    CONSUMABLE_CATALOG,
    ConsumableFamily,
    boss_mixture_drop,
    elite_flask_drop,
)
from asterion.domain.equipment_stats import (
    equipment_configuration_from_data,
    item_snapshot_from_persisted,
)
from asterion.domain.regional_equipment import CONTENT_TEMPLATES, MISSION_TEMPLATES
from asterion.domain.road import materialize_regional_equipment
from tests.test_itens_etapa4 import _damage, _events, _fighting

D = Decimal


def _piece(set_key, index):
    slot = ("Cabeça", "Torso", "Mãos", "Pés")[index]
    template = next(t for t in CONTENT_TEMPLATES[set_key] if getattr(t, "slot", None) == slot)
    payload = materialize_regional_equipment(
        f"set:{set_key}:{index}", "Épico", 30, template.template_id, bound=True
    )
    return item_snapshot_from_persisted(
        item_instance_id=str(uuid4()), equipped_slot=slot, item_slot=slot,
        item_level=30, rarity="Épico", payload=payload,
    )


class _Worn:
    passive = None

    def __init__(self, set_key):
        self.set_key = set_key


def _bonuses(*sets):
    return set(ip.active_passives([_Worn(key) for key in sets]))


def test_bonus_needs_two_and_four_pieces_and_two_sets_can_be_worn():
    assert _bonuses("veu") == set()
    assert _bonuses("veu", "veu") == {ip.SET_VEU_2}
    assert _bonuses("veu", "veu", "veu") == {ip.SET_VEU_2}
    assert _bonuses(*["vigilia"] * 4) == {ip.SET_VIGILIA_2, ip.SET_VIGILIA_4}
    assert _bonuses(*["estandarte"] * 4, "veu", "veu") == {
        ip.SET_ESTANDARTE_2, ip.SET_ESTANDARTE_4, ip.SET_VEU_2,
    }


def test_only_the_three_special_sets_count_and_the_snapshot_keeps_it():
    piece = _piece("vigilia", 0)
    assert piece.set_key == "vigilia"
    assert ip.set_of(MISSION_TEMPLATES["vigia"][0].template_id) is None
    assert ip.set_of(None) is None
    frozen = equipment_configuration_from_data(
        {"combat_configuration_version": 1, "equipment": [piece.to_data()]}
    )
    assert frozen.items[0].set_key == "vigilia"


def test_item_screen_shows_the_set():
    template = CONTENT_TEMPLATES["estandarte"][0]
    text = passive_text(
        item_id="x", slot="Principal", rarity="Épico",
        payload={"template_id": template.template_id},
    )
    assert "Conjunto do Estandarte" in text and "4 peças" in text


def test_banner_raises_healing_and_gives_the_whole_group_one_barrier():
    state = _fighting(ip.SET_ESTANDARTE_2, "0.05")
    assert healing_received_multiplier(state) == D("1.05")


def test_veil_two_hits_harder_on_a_weakened_target():
    combat_id = uuid4()
    damage = []
    for passive_id in (None, ip.SET_VEU_2):
        state = _fighting(passive_id, "0.50")
        state.id = combat_id
        apply_dot_stacks(
            state, state.fighters["enemy"], kind="poison", snapshots=[D(10)], source="player",
            duration=3, application_event="t",
        )
        damage.append(_damage(state)[0])
    assert abs(D(damage[1]) - D(damage[0]) * D("1.5")) <= 2


def test_veil_four_ignores_only_the_first_negative_effect_and_not_in_pvp():
    def poison(state, event):
        return apply_dot_stacks(
            state, state.fighters["player"], kind="poison", snapshots=[D(10)], source="enemy",
            duration=3, application_event=event,
        )

    state = _fighting(ip.SET_VEU_4, "1")
    assert not poison(state, "a")
    assert poison(state, "b")
    assert len(_events(state, ip.SET_VEU_4)) == 1

    state = _fighting(ip.SET_VEU_4, "1")
    state.pvp_mode = True
    assert poison(state, "a")


def test_vigil_two_bleeds_and_vigil_four_is_spent_on_the_next_hit():
    state = _fighting(ip.SET_VIGILIA_2, "1")
    _, after = _damage(state)
    assert _events(after, ip.SET_VIGILIA_2)
    assert any("Conjunto da Vigília" in line for line in history_lines(after, "player"))

    state = _fighting(ip.SET_VIGILIA_4, "0.15")
    state.fighters["player"].path_state["passives"] = {ip.SET_VIGILIA_4: True}
    after = act(state, "attack")
    assert not after.fighters["player"].path_state["passives"].get(ip.SET_VIGILIA_4)


# ---------------------------------------------------------------- Flagelo e Ruptura


def _unit(**passives):
    unit = vc.PlayerUnit(uuid4(), D(1000), D(1000), D(10))
    unit.passives = {getattr(ip, key): D(value) for key, value in passives.items()}
    return unit


def test_round_fights_use_banner_and_veil():
    unit = _unit(SET_ESTANDARTE_2="0.05")
    assert unit.heal_received() == D("1.05")
    # Quem não tem o set recebe a Barreira do dono, uma vez só.
    ally = _unit()
    assert ally.passive_barrier(ip.SET_ESTANDARTE_4, D("0.06")) == 60
    assert ally.passive_barrier(ip.SET_ESTANDARTE_4, D("0.06")) == 0

    unit = _unit(SET_VEU_4="1")
    outcome = vc.resolve_batch({}, {unit.character_id: unit}, [], {})
    assert not unit.passive_flags.get(ip.SET_VEU_4)
    assert not outcome.history


# ---------------------------------------------------------------- drops


@pytest.mark.parametrize("grade", range(1, 7))
def test_elite_and_boss_flasks_come_from_the_region(grade):
    elite = [elite_flask_drop(grade, chance, chance) for chance in range(100)]
    assert sum(item is not None for item in elite) == 10
    items = [CONSUMABLE_CATALOG[item] for item in elite if item]
    assert {item.grade for item in items} == {grade}
    assert {item.rarity for item in items} == {"Raro"}
    assert {item.family for item in items} <= {ConsumableFamily.OIL, ConsumableFamily.BOMB}

    boss = [boss_mixture_drop(grade, chance, chance) for chance in range(100)]
    drops = [CONSUMABLE_CATALOG[item] for item in boss if item]
    assert len(drops) == 20
    assert sorted(item.rarity for item in drops).count("Épico") == 6
    assert {item.family for item in drops} == {
        ConsumableFamily.BLOOD_STONE, ConsumableFamily.DEW,
        ConsumableFamily.WAR, ConsumableFamily.PURITY,
    }


def test_banner_barrier_reaches_the_whole_party_through_the_real_combat():
    from asterion.domain import road
    from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot

    banner = EquipmentConfigurationSnapshot(1, tuple(_piece("estandarte", n) for n in range(4)))
    empty = EquipmentConfigurationSnapshot(1)
    specs = tuple(
        road.PlayerCombatantSpec(key, str(uuid4()), key, "sentinela", "remanescente", 30, D(500),
                                 equipment, ())
        for key, equipment in (("p1", banner), ("p2", empty))
    )
    combat = road.create_creature_party_combat(
        uuid4(), "p1", "sentinela", "remanescente", D(500),
        (road.CreatureCombatantSpec(road.CREATURES[0], 30, "enemy"),),
        player_level=30, equipment_configuration=banner, party=specs,
    )
    granted = [e for e in combat.mechanic_events if e.action == f"passive:{ip.SET_ESTANDARTE_4}"]
    assert [e.target for e in granted] == [combat.fighters[k].id for k in ("p1", "p2")]
    assert not combat.fighters["enemy"].passives


def test_round_boss_effect_is_ignored_once_by_the_veil():
    from tests.test_itens_etapa4 import _boss_hit

    plain = _unit()
    _boss_hit(plain)
    hurt = [e for e in plain.effects if e.kind == "debuff"] or plain.dots
    assert hurt, "o golpe do teste precisa aplicar um efeito negativo"

    unit = _unit(SET_VEU_4="1")
    _, _, rows = _boss_hit(unit)
    assert [row["passive"] for row in rows] == [ip.SET_VEU_4]
    assert unit.passive_flags[ip.SET_VEU_4]
    assert len([e for e in unit.effects if e.kind == "debuff"]) + len(unit.dots) == (
        len([e for e in plain.effects if e.kind == "debuff"]) + len(plain.dots) - 1
    )
    _, _, rows = _boss_hit(unit)
    assert not rows
