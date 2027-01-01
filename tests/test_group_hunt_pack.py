"""Caçada em Grupo: de 1 monstro até 1 por jogador (pedido do autor 2026-12-31)."""

from decimal import Decimal
from types import SimpleNamespace

from asterion.application.group_hunts import (
    group_hunt_enemies,
    group_hunt_pack_size,
    group_hunt_scaling,
)
from asterion.bot.asset_catalog import with_creature_art
from asterion.bot.creation_ui import Screen
from asterion.domain.combat import slot_action_id
from asterion.domain.road import creature_for


def test_pack_size_goes_from_one_to_the_roster_and_is_stable():
    for roster in (2, 3, 4):
        sizes = {group_hunt_pack_size(f"s{i}", roster, "common") for i in range(200)}
        assert sizes == set(range(1, roster + 1))
    assert group_hunt_pack_size("s1", 4, "common") == group_hunt_pack_size("s1", 4, "common")


def test_boss_comes_alone():
    assert {group_hunt_pack_size(f"s{i}", 4, "boss") for i in range(50)} == {1}


def test_elite_brings_commons_and_keeps_more_hp():
    elite = creature_for("dog_cinereo")
    add = creature_for("dog_cinereo")
    specs = group_hunt_enemies(elite, 10, None, 4, 3, (add, 9))
    assert [s.level for s in specs] == [10, 9, 9]
    assert specs[0].stat_multipliers.hp == 2 * specs[1].stat_multipliers.hp
    assert sum(s.stat_multipliers.hp for s in specs) == group_hunt_scaling(4).hp


def test_numbered_pack_keeps_its_art_and_changes_it_each_turn():
    fighters = {
        key: SimpleNamespace(
            id=f"dungeon:dog_cinereo:{n}", name=f"Cão {n}", side="enemy", hp=1
        )
        for n, key in enumerate(("enemy", "pack_2"), start=1)
    }
    screen = Screen("x", "road", None)
    for turn in (1, 2):
        combat = SimpleNamespace(fighters=fighters, round=turn, id="c", variant=None)
        shown = with_creature_art(screen, combat, "road")
        assert shown.image_key.startswith("creature:dog_cinereo")
        assert shown.media_variant == turn


def test_pack_splits_total_hp_and_keeps_one_enemy_key():
    scale = group_hunt_scaling(4)
    specs = group_hunt_enemies(creature_for("dog_cinereo"), 10, None, 4, 4)
    assert [s.fighter_key for s in specs] == ["enemy", "pack_2", "pack_3", "pack_4"]
    assert sum(s.stat_multipliers.hp for s in specs) == scale.hp
    assert specs[0].stat_multipliers.attack < scale.attack
    alone = group_hunt_enemies(creature_for("dog_cinereo"), 10, None, 4, 1)
    assert alone[0].stat_multipliers.values()[:2] == (scale.hp, Decimal("2.75"))


def test_group_art_slot_resolves_to_the_actors_own_art():
    combat = SimpleNamespace(
        party_mode=True,
        configuration_snapshot={"active_arts": [{"slot": 1, "art_id": "class_art.leader"}]},
        player_configuration_snapshots={
            "p2": {"active_arts": [{"slot": 1, "art_id": "class_art.mine"}]}
        },
    )
    assert slot_action_id(combat, "a1", "p2") == "class_art.mine"
    assert slot_action_id(combat, "attack", "p2") == "attack"
