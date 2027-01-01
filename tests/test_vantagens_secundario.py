"""Vantagens do Ofício Secundário (autor, 2027-01-01)."""

from asterion.domain.professions import (
    RECIPE_DEFINITIONS,
    basics_saved,
    fee_discount,
    profession_perks,
    required_profession_level,
)


def test_secondary_fee_and_component_level():
    assert [fee_discount(level, "secondary") for level in (11, 12, 15)] == [0, 5, 5]
    assert [fee_discount(level) for level in (12, 19, 20)] == [0, 0, 10]
    component = next(r for r in RECIPE_DEFINITIONS if ".componente." in r.recipe_id)
    assert required_profession_level(component, "secondary") == 15
    assert required_profession_level(component) == 16


def test_secondary_saving_starts_at_8_with_half_the_chance():
    seeds = [str(number) for number in range(4000)]
    assert not any(basics_saved(7, seed, "secondary") for seed in seeds)
    assert 0.035 < sum(basics_saved(8, seed, "secondary") for seed in seeds) / 4000 < 0.065
    assert not any(basics_saved(17, seed) for seed in seeds)


def test_secondary_perks_fit_under_the_cap():
    assert [level for level, _ in profession_perks("leatherworker", "secondary")] == [8, 12, 15]
