"""9ª fase: Pressão dos Chefes (luta longa fica mais perigosa) e taxa do Arquivo do Véu."""

from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from asterion.domain.balance import BOSS_PRESSURE, apply_boss_pressure
from asterion.domain.equipment_modifications import dismantle_quantities
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.guild_works import VEIL_ARCHIVE_RECIPE_DISCOUNT_PERCENT, discounted
from asterion.domain.npc_shop import (
    CATALYST_PRICE_MULTIPLIER,
    FRAGMENT_PRICE_MULTIPLIER,
    buyback_price,
    material_buyback_price,
    material_price,
    recipe_fee,
    recipe_sale_price,
    region_of_level,
)
from asterion.domain.professions import RECIPE_BY_ID, recipe_crown_cost, recipe_materials
from asterion.domain.road import PlayerCombatantSpec
from asterion.domain.story_lair import (
    COLOSSO_LAIR_ID,
    MATRIZ_LAIR_ID,
    REGENCIA_LAIR_ID,
    create_lair_combat,
)
from asterion.infrastructure.db.combat_codec import decode, encode

D = Decimal
EMPTY = EquipmentConfigurationSnapshot(1, (), None, ())


def _lair(family_id: str, size: int):
    party = tuple(
        PlayerCombatantSpec(
            f"p{seat}", f"id-{seat}", f"p{seat}", "sentinela", "humano", 50, D(400), EMPTY, ()
        )
        for seat in range(1, size + 1)
    )
    return create_lair_combat(
        uuid4(), family_id=family_id, environment="Covil", name="p1",
        character_class="sentinela", race="humano", hp=D(400), level=50, equipment=EMPTY,
        active_art_ids=(), run_seed="t", initial_group_size=size,
        party=party if size > 1 else None,
    )


@pytest.mark.parametrize(
    ("family_id", "size"), [(COLOSSO_LAIR_ID, 1), (COLOSSO_LAIR_ID, 4), (REGENCIA_LAIR_ID, 4)]
)
def test_lair_pressure_is_set_and_survives_the_database(family_id, size):
    combat = _lair(family_id, size)
    found = (combat.pressure_start_opportunity, combat.pressure_cap, combat.pressure_step)
    assert found == BOSS_PRESSURE[family_id, size]
    again = decode(encode(combat), combat.id, combat.ruleset, combat.version)
    assert (
        again.pressure_start_opportunity, again.pressure_cap, again.pressure_step
    ) == found


@pytest.mark.parametrize(
    ("family_id", "size"), [(COLOSSO_LAIR_ID, 2), (REGENCIA_LAIR_ID, 1), (MATRIZ_LAIR_ID, 4)]
)
def test_other_lairs_have_no_pressure(family_id, size):
    combat = _lair(family_id, size)
    assert (combat.pressure_start_opportunity, combat.pressure_cap) == (0, 0)


def test_dungeon_pressure_only_changes_in_the_listed_cases():
    state = SimpleNamespace(
        pressure_start_opportunity=12, pressure_cap=5, pressure_step=D("0.03")
    )
    apply_boss_pressure(state, "nareth.galerias", 3)
    assert (state.pressure_cap, state.pressure_step) == (5, D("0.03"))
    apply_boss_pressure(state, "confins.contradicoes", 1)
    assert (
        state.pressure_start_opportunity, state.pressure_cap, state.pressure_step
    ) == BOSS_PRESSURE["confins.contradicoes", 1]


def _cases():
    for recipe in RECIPE_BY_ID.values():
        for level in range(10 * recipe.grade - 9, 10 * recipe.grade + 1):
            materials = sum(
                item.quantity * (material_buyback_price(item.material_id) or 0)
                for item in recipe_materials(recipe, level)
            )
            for percent in VEIL_ARCHIVE_RECIPE_DISCOUNT_PERCENT:
                yield recipe, level, percent, materials


def test_crafting_with_the_guild_discount_never_profits_in_the_shop():
    for recipe, level, percent, materials in _cases():
        cost = recipe_fee(recipe, level, percent) + materials
        sale = recipe_sale_price(recipe, level)
        assert sale is None or sale <= cost, (recipe.recipe_id, level, percent)
        if recipe.output_kind == "equipment":
            parts = dismantle_quantities(recipe.output_slot, recipe.rarity)
            price = material_price(region_of_level(level))
            dismantled = (
                parts.basics * buyback_price(price)
                + parts.catalysts * buyback_price(CATALYST_PRICE_MULTIPLIER * price)
                + parts.fragments * buyback_price(FRAGMENT_PRICE_MULTIPLIER * price)
            )
            assert dismantled <= cost, (recipe.recipe_id, level, percent)


def test_the_guild_discount_is_only_cut_where_it_would_profit():
    for recipe, level, percent, materials in _cases():
        full = recipe_crown_cost(recipe, level)
        plain, fee = discounted(full, percent), recipe_fee(recipe, level, percent)
        assert plain <= fee <= full
        if fee != plain:
            assert recipe_sale_price(recipe, level) == fee + materials
            assert (recipe.output_kind, recipe.rarity, recipe.grade) == ("equipment", "Épico", 4)
