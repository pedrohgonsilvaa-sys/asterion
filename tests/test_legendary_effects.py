"""Os 12 efeitos dos Lendários de masmorra, um a um, no motor de combate."""

from dataclasses import replace
from decimal import Decimal
from uuid import UUID

import pytest

from asterion.domain import combat as engine
from asterion.domain import legendary_effects as legendary
from asterion.domain.combat import Action, Combat, Effect, Fighter, start_combat
from asterion.domain.combat_math import CURRENT_COMBAT_RULESET, CombatStats
from asterion.domain.equipment_special import DUNGEON_LEGENDARIES, dungeon_legendary_payload
from asterion.domain.equipment_stats import (
    EquipmentConfigurationSnapshot,
    equipment_configuration_from_data,
    item_snapshot_from_persisted,
)
from asterion.domain.road import materialize_regional_equipment
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal
STATS = CombatStats(D(1000), D(100), D(50), D(100), D(0), D(0), D(0), D(0))
STRIKE = Action("strike", "Golpe", D(1))


def _combat(*player_ids, enemy_ids=(), pvp=False, number=1) -> Combat:
    player = Fighter("p", "Herói", 30, STATS, D(1000), legendary_ids=tuple(player_ids))
    enemy = Fighter(
        "e", "Fera", 30, replace(STATS, agility=D(1)), D(1000), legendary_ids=tuple(enemy_ids)
    )
    state = start_combat(
        Combat(
            UUID(int=number),
            CURRENT_COMBAT_RULESET,
            {"player": player, "enemy": enemy},
            {"strike": STRIKE},
            {"strike": STRIKE},
            ("strike",),
        )
    )
    state.pvp_mode = pvp
    return state


def _entry(state, target="enemy"):
    entry = {"damage_power": D(1), "per_bonus": D(0), "crit_bonus": D(0)}
    engine._apply_legendary_strike(
        state, state.fighters["player"], state.fighters[target], entry
    )
    return entry


def _hit(state, actor="player", target="enemy") -> int:
    before = state.fighters[target].hp
    assert engine._perform(state, actor, "strike", target_id=state.fighters[target].id)
    return int(before - state.fighters[target].hp)


def test_every_dungeon_legendary_has_an_effect_and_reaches_the_fighter():
    assert set(legendary.EFFECT_TEXT) == {f"especial:{key}" for key in DUNGEON_LEGENDARIES}
    for family_id in DUNGEON_LEGENDARIES:
        payload = dungeon_legendary_payload("s", family_id, family_id.split(".")[1], 30)
        slot = "Principal" if payload["slot"] == "2H" else payload["slot"]
        item = item_snapshot_from_persisted(
            item_instance_id="i",
            equipped_slot=slot,
            item_slot=payload["slot"],
            item_level=30,
            rarity="Lendário",
            payload=payload,
        )
        frozen = EquipmentConfigurationSnapshot(1, (item,)).to_data("r")
        # O efeito sobrevive à configuração congelada da atividade.
        restored = equipment_configuration_from_data(frozen)
        assert restored.legendary_ids == (f"especial:{family_id}",)


def test_frozen_configuration_accepts_a_shield():
    payload = materialize_regional_equipment("s", "Raro", 45, "equipment.altos.weapon.escudo")
    assert set(payload["core"]) == {"HP", "DEF"}
    item = item_snapshot_from_persisted(
        item_instance_id="i",
        equipped_slot="Secundária",
        item_slot="Secundária",
        item_level=45,
        rarity="Raro",
        payload=payload,
    )
    original = EquipmentConfigurationSnapshot(1, (item,))
    restored = equipment_configuration_from_data(original.to_data("r"))
    assert restored.contribution() == original.contribution()


def test_codec_keeps_the_effects():
    state = _combat(legendary.PAGINA_VIVA)
    copy = decode(encode(state), state.id, state.ruleset, state.version)
    assert copy.fighters["player"].legendary_ids == (legendary.PAGINA_VIVA,)


def test_old_snapshot_without_effects_still_loads():
    state = _combat()
    payload = encode(state)
    for fighter in payload["fighters"].values():
        del fighter["legendary_ids"]
    copy = decode(payload, state.id, state.ruleset, state.version)
    assert copy.fighters["player"].legendary_ids == ()


def test_sudario_final_gives_one_barrier_at_thirty_percent():
    state = _combat(legendary.SUDARIO_FINAL)
    player = state.fighters["player"]
    engine._deal_combat_damage(state, "player", 600)
    assert player.barrier == 0
    engine._deal_combat_damage(state, "player", 100)
    assert (player.hp, player.barrier) == (300, 100)
    assert player.barrier_layers[0].remaining == 3
    engine._deal_combat_damage(state, "player", 200)
    assert (player.hp, player.barrier) == (200, 0)  # não volta na mesma luta


def test_lanterna_insone_only_in_the_first_five_turns():
    state = _combat(legendary.LANTERNA_INSONE)
    state.fighters["player"].opportunity = 5
    assert _entry(state)["per_bonus"] == 10
    state.fighters["player"].opportunity = 6
    assert _entry(state)["per_bonus"] == 0


def test_garra_funda_grows_with_any_negative_effect():
    state = _combat(legendary.GARRA_FUNDA)
    assert _entry(state)["damage_power"] == D("1.04")
    engine.apply_dot_stacks(
        state, state.fighters["enemy"], kind="poison", snapshots=[D(100)],
        source="p", duration=3, application_event="x",
    )  # fmt: skip
    assert _entry(state)["damage_power"] == D("1.12")

    state = _combat(legendary.GARRA_FUNDA)
    engine.apply_effect(
        state, state.fighters["enemy"], Effect("lento", "agility", D("0.1"), 3, 0))
    assert _entry(state)["damage_power"] == D("1.12")


def test_primeiro_no_shortens_only_the_first_four_negative_effects():
    def slow(name, duration):
        return Effect(name, "agility", D("0.1"), duration, 0)

    state = _combat(legendary.PRIMEIRO_NO)
    player = state.fighters["player"]
    engine.apply_effect(state, player, slow("curto", 1))  # 1 turno não gasta o Nó
    engine.apply_effect(state, player, slow("a", 3))
    for name in ("b", "c", "d", "e"):
        engine.apply_effect(state, player, slow(name, 3))
    assert [effect.remaining for effect in player.effects] == [1, 1, 1, 1, 1, 3]

    state = _combat(legendary.PRIMEIRO_NO)
    for event in ("v", "w", "x", "y", "z"):
        engine.apply_dot_stacks(
            state, state.fighters["player"], kind=event, snapshots=[D(100)],
            source="e", duration=3, application_event=event,
        )  # fmt: skip
    assert [dot.remaining for dot in state.dot_states["p"]] == [1, 1, 1, 1, 3]

    state = _combat(legendary.PRIMEIRO_NO)
    state.pvp_mode = True
    for name in ("a", "b"):
        engine.apply_effect(state, state.fighters["player"], slow(name, 3))
    assert [effect.remaining for effect in state.fighters["player"].effects] == [1, 3]


def test_passos_eternos_grows_to_six_points_of_evasion():
    player = _combat(legendary.PASSOS_ETERNOS).fighters["player"]
    base = player.stats.evasion
    for turn, bonus in ((1, 1), (3, 3), (6, 6), (9, 6)):
        player.opportunity = turn
        assert player.stat("evasion") == base + bonus


def test_olho_submerso_needs_a_healthy_target():
    state = _combat(legendary.OLHO_SUBMERSO)
    assert _entry(state)["crit_bonus"] == 5
    state.fighters["enemy"].hp = D(700)
    assert _entry(state)["crit_bonus"] == 0


def test_queda_funda_needs_a_wounded_target():
    state = _combat(legendary.QUEDA_FUNDA)
    assert _entry(state)["damage_power"] == 1
    state.fighters["enemy"].hp = D(350)
    assert _entry(state)["damage_power"] == D("1.08")


def test_maos_tardias_strengthens_one_hit_after_defending():
    state = _combat(legendary.MAOS_TARDIAS)
    assert _entry(state)["damage_power"] == 1
    engine._perform(state, "player", "defend")
    assert _entry(state)["damage_power"] == D("1.25")
    _hit(state)
    assert _entry(state)["damage_power"] == 1


def test_coracao_salgado_heals_five_times_when_someone_bleeds():
    state = _combat(legendary.CORACAO_SALGADO)
    player = state.fighters["player"]
    player.hp = D(500)
    for _ in range(7):
        engine._heal_salted_hearts(state)
    assert player.hp == 650

    state = _combat(legendary.CORACAO_SALGADO)
    player = state.fighters["player"]
    player.hp = D(500)
    state.turn_index = state.order.index("enemy")
    engine.apply_dot_stacks(
        state, state.fighters["enemy"], kind="bleed", snapshots=[D(100)],
        source="p", duration=2, application_event="x",
    )  # fmt: skip
    engine._end_turn(state)
    assert player.hp == 530


def test_portao_mudo_reduces_only_the_first_hit():
    plain, gated = _combat(), _combat(enemy_ids=(legendary.PORTAO_MUDO,))
    full = _hit(plain)
    first = _hit(gated)
    assert first == engine.game_ceil(D(full) * D("0.85"))
    assert gated.fighters["enemy"].path_state["legendary_silent_gate_used"]
    assert _hit(gated) == _hit(plain)


@pytest.mark.parametrize(("pvp", "expected"), [(False, 150), (True, 0)])
def test_pagina_viva_survives_one_lethal_hit_outside_pvp(pvp, expected):
    state = _combat(legendary.PAGINA_VIVA, pvp=pvp)
    player = state.fighters["player"]
    dealt, _ = engine._deal_combat_damage(state, "player", 5000)
    assert (player.hp, dealt) == (expected, 1000 - expected)
    engine._deal_combat_damage(state, "player", 5000)
    assert player.hp == 0


def test_duas_verdades_repeats_about_one_hit_in_ten():
    base = _hit(_combat())
    hits = [_hit(_combat(legendary.DUAS_VERDADES, number=n)) for n in range(1, 401)]
    repeated = int(engine.game_ceil(D(base) * D("1.25")))
    assert set(hits) == {base, repeated}
    assert 0.05 < hits.count(repeated) / len(hits) < 0.15
