"""Balanceamento geral: números centrais, nível do inimigo, Contra-ataque, passivas e PvP."""

from __future__ import annotations

from decimal import Decimal
from decimal import Decimal as D
from types import SimpleNamespace
from uuid import UUID

import pytest

from asterion.application.road import RoadService
from asterion.domain import (
    altos_pedreira_dungeon,
    balance,
    expeditions,
    nareth_dungeons,
    oaths,
    road,
    tdo_crypt,
    tdo_galleries,
    world_events,
)
from asterion.domain.combat import Action, act, allowed_actions, contra_ataque_ready
from asterion.domain.combat_math import CombatRng, enemy_stats
from asterion.domain.consumables import HEALING_POTION_BY_REGION
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.equipment_stats import _enhanced_line
from asterion.domain.gear_threat import shift_blows


def test_new_event_gets_ready_stats_from_level_category_and_players():
    solo = balance.encounter_stats(20, "elite")
    assert solo == enemy_stats(20, balance.CATEGORY["elite"], balance.ARCHETYPE["balanced"])
    group = balance.encounter_stats(20, "elite", players=4)
    assert group.hp > 3 * solo.hp
    # +40% de ATQ por jogador extra: com 4 jogadores, 2,2 vezes o do Solo.
    assert Decimal("2.1") * solo.attack < group.attack < Decimal("2.3") * solo.attack


@pytest.mark.parametrize("players", [5, 20, 60])
def test_event_scale_is_the_same_used_by_world_events(players):
    assert balance.player_scale(players) == world_events.phase_scale(players)


def test_encounter_without_players_is_refused():
    with pytest.raises(ValueError):
        balance.player_scale(0)


@pytest.mark.parametrize("player_level", range(1, 11))
def test_enemy_never_passes_the_level_gap(player_level):
    gap = balance.enemy_level_gap(player_level)
    assert gap == {1: 0, 2: 1, 3: 1, 4: 1}.get(player_level, 2)
    for profile in (road.BOSQUE_PROFILE, road.ROAD_PROFILE):
        for index in range(60):
            seed = f"gap:{index}"
            creature = road.select_creature(seed, player_level, profile=profile)
            level = road.hunt_enemy_level(profile, creature, player_level, seed=seed)
            assert 1 <= level <= player_level + gap


def test_damage_factors_are_real_creatures_and_only_soften():
    for creature_id, factors in balance.CREATURE_DAMAGE.items():
        assert road.creature_for(creature_id)
        assert all(Decimal("0.5") <= factor <= 1 for factor in factors)


def test_each_region_has_its_healing_potion():
    assert len(set(HEALING_POTION_BY_REGION.values())) == 6
    for potion_id in HEALING_POTION_BY_REGION.values():
        assert consumable_definition(potion_id).name
    assert balance.POTION_DROP_CHANCE == {"common": 10, "uncommon": 16, "elite": 50, "boss": 100}


def test_defending_a_prepared_blow_makes_the_next_hit_stronger():
    creature = road.creature_for("alfa_cinereo")
    for index in range(40):
        state = road.create_road_combat(
            UUID(int=index + 1), "Teste", "sentinela", "Humano", Decimal(9999), creature, 4, None,
            player_level=30,
        )
        for _ in range(12):
            if state.result:
                break
            prepared = state.prepared_action is not None and state.response_window_seen
            if not prepared or "defend" not in allowed_actions(state):
                state = act(state, "attack", target_id="enemy")
                continue
            state = act(state, "defend", target_id="player")
            if state.result or not contra_ataque_ready(state.fighters["player"]):
                break
            state = act(state, "attack", target_id="enemy")
            hit = [e for e in state.events if e.actor == "player" and e.action == "attack"][-1]
            assert "contra_ataque.consumido" in hit.path_triggers
            assert hit.path_power_multiplier >= 1 + balance.CONTRA_ATAQUE_BONUS
            assert not contra_ataque_ready(state.fighters["player"])
            return
    pytest.fail("nenhuma luta chegou a um golpe preparado defendido")


@pytest.mark.asyncio
@pytest.mark.parametrize("room", [True, False])
async def test_potion_drop_follows_the_chance_and_never_disappears(room):
    pending = []

    class Service:
        _travel_region = staticmethod(RoadService._travel_region)

        async def _deliver_consumable_to_inventory(self, s, c, potion_id, quantity):
            return 0 if room else quantity

        async def _pending(self, *args):
            pending.append(args)

        def _travel_region(self, label):
            return "vde"

    drops = 0
    for index in range(2000):
        context = SimpleNamespace(
            seed=f"pocao:{index}",
            category="elite",
            local_id=road.ROAD_PROFILE.local_id,
            enemy_level=15,
            game_activity_id=index,
        )
        components = []
        await RoadService._drop_healing_potion(
            Service(), None, SimpleNamespace(id=1), context, components, False
        )
        assert len(components) <= 1
        drops += len(components)
    assert 0.47 < drops / 2000 < 0.53
    assert len(pending) == (0 if room else drops)


def test_contra_ataque_expires_after_the_next_turn():
    class Actor:
        opportunity = 4
        path_state = {"contra_ataque": {"expires_opportunity": 5}}

    assert contra_ataque_ready(Actor)
    Actor.opportunity = 6
    assert not contra_ataque_ready(Actor)


def test_each_enhancement_step_is_worth_something_from_the_first_weapon():
    gains = [_enhanced_line(Decimal(4), Decimal(1), step) for step in range(11)]
    assert gains[0] == 4
    assert all(after > before for before, after in zip(gains, gains[1:], strict=False))
    # Numa peça forte vale a porcentagem, não o mínimo.
    assert _enhanced_line(Decimal(100), Decimal("1.5"), 10) == 150


def test_enemies_grow_inside_each_region_and_reset_at_the_next():
    for start in range(1, 60, 10):
        factors = [balance.region_damage_factor(level) for level in range(start, start + 10)]
        # Tira o reforço do personagem montado (FIELD_DAMAGE) para medir só a rampa da Região.
        ramp = [
            factor / balance._by_level(balance.FIELD_DAMAGE, balance.FIELD_LEVELS, level)
            for level, factor in enumerate(factors, start)
        ]
        assert ramp[0] == 1
        assert ramp == sorted(ramp)
        assert ramp[-1] == pytest.approx(1 + balance.REGION_END_DAMAGE)


def test_pvp_factor_uses_the_level_and_the_path():
    for index, level in enumerate(balance.PVP_LEVELS):
        for name, values in balance.PVP_CLASS_DAMAGE.items():
            assert balance.pvp_damage(name, None, level) == values[index]
    first, last = balance.PVP_CLASS_DAMAGE["vigia"][:2]
    assert min(first, last) <= balance.pvp_damage("vigia", None, 5) <= max(first, last)
    for index, level in enumerate(balance.PVP_PATH_LEVELS):
        for path, values in balance.PVP_PATH_DAMAGE.items():
            assert balance.pvp_damage(None, path, level) == values[index]
    assert balance.pvp_damage(None, None, 30) == 1
    # Com Caminho, vale só o fator do Caminho, e a Batalha de Guildas tem a tabela dela.
    assert balance.pvp_damage("vigia", "atirador", 30) == balance.pvp_damage(None, "atirador", 30)
    for index, level in enumerate(balance.GUILD_PATH_LEVELS):
        for path, values in balance.GUILD_PATH_DAMAGE.items():
            assert balance.pvp_damage(None, path, level, guild=True) == values[index]
    assert set(balance.GUILD_PATH_DAMAGE) == set(balance.PVP_PATH_DAMAGE)
    for index, level in enumerate(balance.PVP_PATH_LEVELS):
        for path, values in balance.GUILD_DUEL_DAMAGE.items():
            assert balance.pvp_damage(None, path, level, guild=True, team=1) == values[index]
    assert set(balance.GUILD_DUEL_DAMAGE) == set(balance.PVP_PATH_DAMAGE)
    assert balance.pvp_damage("vigia", None, 5, guild=True) == balance.pvp_damage("vigia", None, 5)


def test_veu_small_groups_and_solo_dungeons_have_their_own_scale():
    assert balance.veu_small_group_hp(20) == balance.veu_small_group_hp(200) == 1
    assert balance.veu_small_group_hp(5) == D("0.60")
    sizes = [balance.veu_small_group_hp(size) for size in range(1, 21)]
    assert sizes == sorted(sizes) and sizes[0] > D("0.45")
    crypt = [tdo_crypt.encounter_specs(5, size)[0].stat_multipliers for size in (1, 2)]
    easier = balance.solo_scale(balance.CRYPT_SOLO, 1)
    assert easier.hp < 1 and easier.attack < 1
    assert balance.solo_scale(balance.CRYPT_SOLO, 2).values() == (1, 1, 1, 1)
    assert crypt[0].hp < crypt[1].hp and crypt[0].attack < crypt[1].attack
    for rooms in (
        [tdo_galleries.gallery_encounter_specs(3, size, 9) for size in (1, 2)],
        [altos_pedreira_dungeon.altos_pedreira_encounter_specs(3, n) for n in (1, 2)],
        [
            nareth_dungeons.nareth_dungeon_encounter_specs(
                nareth_dungeons.NARETH_OBSERVATORY_FAMILY_ID, 3, size, 29)
            for size in (1, 2)
        ],
    ):
        alone, together = (room[0].stat_multipliers for room in rooms)
        assert (alone.hp, alone.attack) == balance.HARD_DUNGEON_SOLO
        assert (together.hp, together.attack) == (1, 1)


def test_dungeon_enemies_grow_with_the_party_and_are_lighter_alone():
    for boss in (True, False):
        scales = [balance.dungeon_scale(size, boss=boss) for size in range(1, 5)]
        assert scales[0].hp < 1 and scales[0].attack < 1
        assert [s.hp for s in scales] == sorted(s.hp for s in scales)
        assert [s.attack for s in scales] == sorted(s.attack for s in scales)


def test_field_reinforcement_starts_after_the_first_levels():
    assert balance.field_hp_factor(1) == balance.region_damage_factor(1) == 1
    assert balance.field_hp_factor(12) > 1
    assert balance.region_damage_factor(12) > 1


def test_pvpve_has_its_own_factor_and_only_there():
    paths = set(balance.PVP_PATH_DAMAGE)
    for table, levels in (
        (balance.PVPVE_DUEL_DAMAGE, balance.PVPVE_LEVELS),
        (balance.PVPVE_PAIR_DAMAGE, balance.PVPVE_TEAM_LEVELS),
        (balance.PVPVE_TEAM_DAMAGE, balance.PVPVE_TEAM_LEVELS),
    ):
        assert set(table) == paths
        assert all(len(row) == len(levels) for row in table.values())
    for team in (1, 2, 3, 4):
        assert balance.pvpve_damage(None, 30, team) == 1
        assert balance.pvpve_damage("bastiao", 30, team) > 1
    assert balance.pvpve_damage("bastiao", 30, 3) == balance.pvpve_damage("bastiao", 30, 4)


def test_expedition_boss_level_leans_to_the_strongest_member():
    assert expeditions.boss_level((30, 30, 30)) == 30
    assert oaths.enemy_level((25, 37, 16)) == 26
    assert expeditions.boss_level((25, 37, 16)) == 28


def test_pvp_comeback_only_helps_whoever_is_behind():
    assert balance.pvp_comeback(D("0.5"), D(1)) == 1 + balance.PVP_COMEBACK / 2
    assert balance.pvp_comeback(D(1), D("0.5")) == 1
    assert balance.pvp_comeback(D(1), D(1)) == 1


def test_pvp_spread_stays_in_range_and_keeps_the_other_rolls():
    combat_id = UUID(int=7)
    factors = []
    for cursor in range(400):
        rng = CombatRng(combat_id, cursor)
        factors.append(rng.spread(D("0.20"), "golpe"))
        assert rng.cursor == cursor
    assert min(factors) >= D("0.80") and max(factors) <= D("1.20")
    assert abs(sum(factors) / len(factors) - 1) < D("0.02")


def test_bosses_grow_with_the_belt_slots_the_level_opens():
    """Ajuste mínimo da etapa 2: 2% de ATQ por espaço que o nível abre, além dos 3 do começo."""
    assert balance.belt_attack(1) == 1
    assert balance.belt_attack(5) == D("1.02")
    assert balance.belt_attack(5, "0.5") == D("1.01")
    healing = balance.belt_attack(60) / (1 + 7 * balance.BELT_SLOT_ATTACK)
    assert round(healing, 2) == D("1.18")


def test_group_blows_shift_only_group_end_game_content() -> None:
    """Grupo no fim do jogo: o golpe sem aviso sobe e o avisado desce; o resto não muda."""

    def fight(level: int):
        return SimpleNamespace(
            fighters={"enemy": SimpleNamespace(character_class=None, level=level)},
            enemy_actions={
                "leve": Action("leve", "Leve", D("1.00")),
                "forte": Action("forte", "Forte", D("2.00"), prepared=True),
            },
        )

    for content, size, level, expected in (
        ("juramento", 3, 58, (D("1.25"), D("1.20"))),
        ("covil", 2, 60, (D("1.10"), D("1.20"))),
        ("juramento", 1, 58, (D("1"), D("2"))),
        ("juramento", 3, 40, (D("1"), D("2"))),
        ("covil", 3, 60, (D("1"), D("2"))),
        ("covil", 2, 50, (D("1"), D("2"))),
        ("masmorra", 2, 60, (D("1"), D("2"))),
    ):
        combat = fight(level)
        shift_blows(combat, content, size)
        found = tuple(combat.enemy_actions[key].coefficient for key in ("leve", "forte"))
        assert found == expected, (content, size, level)


def test_early_solo_desbravar_relief_only_between_levels_2_and_10() -> None:
    for level in (1, 11, 30, 60):
        assert balance.early_solo_factors(level) == (1, 1)
    for level in range(2, 11):
        hp, attack = balance.early_solo_factors(level)
        assert attack < hp < 1
