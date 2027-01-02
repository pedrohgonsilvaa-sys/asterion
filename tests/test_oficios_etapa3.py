"""Etapa 3 dos itens: Ofício até o 30, componentes, venda livre, Runas, Encantamentos e Mestria."""

from decimal import Decimal

import pytest
from sqlalchemy import select

from asterion.application.belt import BeltError
from asterion.application.craft_services import CraftServiceService
from asterion.application.crafting import CraftingRejected, CraftingService
from asterion.bot.combat_duel_hud import history_lines
from asterion.bot.combat_ui import event_line
from asterion.bot.professions_ui import (
    parse_recipe_filter,
    render_craft_result,
    render_recipe_detail,
    render_recipe_list,
)
from asterion.domain.consumables import CONSUMABLE_CATALOG, definition
from asterion.domain.craft_services import recipe_offerable
from asterion.domain.equipment_modifications import (
    ENCHANTMENT_GRADE_VI,
    ENCHANTMENT_RARITIES,
    RUNE_GRADE_VI,
    RUNE_RARITIES,
    EquipmentModificationError,
    component_potency,
    enchantment_potency_for,
    parse_component_potency,
    rune_compatible,
    rune_potency_for,
)
from asterion.domain.equipment_stats import (
    equipment_stat_contribution,
    item_snapshot_from_persisted,
)
from asterion.domain.item_names import rune_family_of, rune_title
from asterion.domain.npc_shop import (
    material_buyback_price,
    recipe_fee,
    recipe_sale_price,
    stack_buyback_price,
)
from asterion.domain.professions import (
    ALCHEMIC_BATH,
    BASIC_MATERIALS,
    COMPONENT_MADE_BY,
    COMPONENT_NAMES,
    COMPONENT_USED_BY,
    IRON,
    IRON_ALLOY,
    RECIPE_BY_ID,
    RECIPE_DEFINITIONS,
    RESIDUE,
    basics_saved,
    fee_discount,
    is_mastery,
    recipe_materials,
)
from asterion.infrastructure.db.models import (
    Character,
    ConsumableStack,
    EquipmentItem,
    MaterialStack,
    RuneStack,
)
from tests.test_belt import _setup as _belt
from tests.test_misturas import _combat, _use
from tests.test_professions_crafting_integration import (
    _add_materials,
    _seed_active_professions,
    _set_profession_level,
)

D = Decimal
SWORD = "recipe.tdo.blacksmith.weapon_espada.comum"
ALLOY = "recipe.tdo.blacksmith.componente.liga_temperada"
DOUBLE = "recipe.mestria.artificer.tdo.0_1"  # Brasa (ATQ) + Pedra (DEF)
GRAND = "consumable.grand.bs_wr.tdo.i"


# ---------------------------------------------------------------- regras puras


def test_five_rarities_with_the_level_of_each_one():
    wanted = {"Comum": 1, "Raro": 5, "Épico": 12, "Lendário": 22, "Mítico": 28}
    same = {"Rara": "Raro", "Épica": "Épico", "Lendária": "Lendário", "Mítica": "Mítico"}
    seen = {"rune": set(), "enchantment": set()}
    for recipe in RECIPE_DEFINITIONS:
        if recipe.output_kind not in seen or recipe.unlock_id or is_mastery(recipe):
            continue
        rarity = same.get(recipe.rarity, recipe.rarity)
        seen[recipe.output_kind].add((recipe.grade, rarity))
        if recipe.grade == 1:
            assert recipe.required_level == wanted[rarity]
        assert recipe.required_level >= wanted[rarity]
    everything = {(grade, rarity) for grade in range(1, 7) for rarity in wanted}
    assert seen == {"rune": everything, "enchantment": everything}


def test_approved_costs_of_runes_and_enchantments():
    def cost(recipe_id):
        recipe = RECIPE_BY_ID[recipe_id]
        return [row.quantity for row in recipe.fixed_materials], recipe.fixed_crown_cost

    rune = next(
        r.recipe_id.rpartition(".")[0]
        for r in RECIPE_DEFINITIONS
        if r.output_kind == "rune" and r.grade == 6 and r.rarity == "Rara"
    )
    assert cost(f"{rune}.comum") == ([3, 1], 20)
    # O último é o componente, pedido do Ofício 18 em diante.
    assert cost(f"{rune}.lendaria") == ([10, 4, 2, 8, 1], 100)
    assert cost(f"{rune}.mitica") == ([14, 6, 4, 14, 1], 200)
    enchantment = "recipe.confins.artificer.enchantment.fio_presente"
    assert cost(f"{enchantment}.comum") == ([2, 1], 14)
    assert cost(f"{enchantment}.lendario") == ([8, 3, 2, 3, 1], 70)
    assert cost(f"{enchantment}.mitico") == ([12, 4, 4, 5, 1], 140)


def test_components_are_made_by_one_profession_and_used_by_another():
    made = [r for r in RECIPE_DEFINITIONS if r.output_kind == "material"]
    assert len(made) == 5 * 6
    assert [
        r.fixed_crown_cost for r in made if r.profession_id == "blacksmith"
    ] == [13, 20, 28, 35, 43, 50]
    for recipe in made:
        assert recipe.required_level == 16
        assert recipe.output_id == COMPONENT_MADE_BY[recipe.profession_id]
        basics = [m for m in recipe.fixed_materials if m.material_id in BASIC_MATERIALS]
        assert sum(m.quantity for m in basics) == 10
        assert recipe.fixed_materials[-1].quantity == 2
        assert recipe_sale_price(recipe, 10) is None
        assert material_buyback_price(recipe.output_id) is None
        # 2026-12-31: Componentes passaram a ser vendidos como Serviço.
        assert recipe_offerable(recipe)
    for recipe in RECIPE_DEFINITIONS:
        needed = [m for m in recipe.fixed_materials if m.material_id in COMPONENT_NAMES]
        if recipe.required_level < 18:
            assert not needed
        else:
            component = COMPONENT_USED_BY[recipe.profession_id]
            assert [(m.material_id, m.quantity) for m in needed] == [(component, 1)]
            assert COMPONENT_MADE_BY[recipe.profession_id] != component


def test_no_recipe_gives_profit_at_the_npc_shop_even_with_every_discount():
    for recipe in RECIPE_DEFINITIONS:
        level = 10 * recipe.grade
        sale = recipe_sale_price(recipe, level)
        if sale is None:
            continue
        materials = sum(
            m.quantity * (material_buyback_price(m.material_id) or 0)
            for m in recipe_materials(recipe, level)
        )
        assert sale <= recipe_fee(recipe, level, 40) + materials, recipe.recipe_id
    assert stack_buyback_price("Brasa", "Comum", 1) < stack_buyback_price("Brasa", "Rara", 1)
    assert stack_buyback_price("Brasa", "Mítica", 1) is None


def test_values_grow_with_rarity_and_never_fall_with_grade():
    families = {"ATQ": ("Fio Cinéreo", {}), "Esquiva": ("Véu de Desvio", {})}
    for attribute, (family, _) in families.items():
        before = [D(0)] * 5
        for grade in range(1, 7):
            row = [
                parse_component_potency(enchantment_potency_for(family, r, grade), attribute)
                for r in ENCHANTMENT_RARITIES
            ]
            assert row == sorted(set(row))
            assert all(now >= old for now, old in zip(row, before, strict=True))
            before = row
    for table in (RUNE_GRADE_VI, ENCHANTMENT_GRADE_VI):
        assert all(row == tuple(sorted(set(row))) for row in table.values())
    assert rune_potency_for("Brasa", "Mítica", 6) == "7.50%"
    assert len(RUNE_RARITIES) == 5


def test_a_stored_value_from_the_old_table_uses_the_current_one():
    rune = {"family": "Guarda", "rarity": "Rara", "grade": 1, "potency": "0.25 p.p.",
            "bound": False}
    assert component_potency(rune) == "1.10 p.p."
    assert component_potency({"family": "Brasa", "potency": "9%"}) == "9%"
    item = item_snapshot_from_persisted(
        item_instance_id="old", equipped_slot="Principal", item_slot="Principal", item_level=10,
        rarity="Comum",
        payload={"slot": "Principal", "enhancement": 0, "core": {"ATQ": "10"},
                 "secondaries": [], "enchantment": None, "rune": rune},
    )
    assert equipment_stat_contribution(item).rune_points[7] == D("1.10")


def test_double_rune_gives_the_first_attribute_whole_and_the_second_by_half():
    assert rune_title("Brasa+Pedra", 1) == "Ferrão de Brasa e Lápide Cinzenta"
    assert rune_family_of("Ferrão de Brasa e Lápide Cinzenta", 1) == "Brasa+Pedra"
    assert rune_family_of("Ferrão de Brasa", 2) == "Brasa"  # Runa antiga: nome do Grau I
    assert rune_potency_for("Brasa+Pedra", "Mítica", 1) == "4.20% + 3.125%"
    assert rune_compatible("Torso", "Brasa+Pedra")
    assert not rune_compatible("Torso", "Brasa+Nada")
    with pytest.raises(EquipmentModificationError):
        rune_potency_for("Brasa+Pedra", "Épica", 1)
    item = item_snapshot_from_persisted(
        item_instance_id="double", equipped_slot="Principal", item_slot="Principal",
        item_level=10, rarity="Comum",
        payload={
            "slot": "Principal", "enhancement": 0, "core": {"ATQ": "10"}, "secondaries": [],
            "enchantment": None,
            "rune": {"family": "Brasa+Pedra", "rarity": "Mítica", "grade": 1,
                     "potency": "", "bound": False},
        },
    )
    contribution = equipment_stat_contribution(item)
    assert contribution.rune_percent[1] == D("0.042")
    assert contribution.rune_percent[2] == D("0.03125")


def test_perks_by_profession_level():
    assert [fee_discount(level) for level in (19, 20, 30)] == [0, 10, 10]
    assert not any(basics_saved(17, f"s{n}") for n in range(200))
    saved = sum(basics_saved(18, f"s{n}") for n in range(4000))
    assert 320 <= saved <= 480
    assert parse_recipe_filter("0g3r4") is not None and parse_recipe_filter("0r5") is None


# ---------------------------------------------------------------- Grande Mistura em luta


def test_grand_mixture_does_both_at_three_quarters():
    grands = [item for item in CONSUMABLE_CATALOG.values() if item.parts]
    assert len(grands) == 14 * 6
    assert not any({"war", "fury"} <= {p.family.value for p in i.parts} for i in grands)
    last = definition("consumable.grand.bs_wr.confins.vi")
    assert last.recipe.crown_cost == 100 and last.is_healing
    assert last.parts[0].heal_fraction == D("0.19") * D("0.75")

    state, event = _use(_combat("500"), GRAND)
    assert event.healed == pytest.approx(D("97.5"), abs=1)  # 13% × 75% de 1.000
    assert event.barrier_value == D("90")
    stats = {effect.stat: effect.magnitude for effect in state.fighters["player"].effects}
    assert stats["attack"] == stats["defense"] == D("0.075")
    line = event_line(state, event)
    assert "Barreira" in line and "+7,5% ATQ e DEF" in line
    assert history_lines(state, "player")


def test_grand_mixture_with_last_breath_only_works_below_thirty_percent():
    from asterion.domain.combat import combat_consumable_usable

    flask = "consumable.grand.wr_lb.tdo.i"
    assert not combat_consumable_usable(_combat("300"), flask)
    assert combat_consumable_usable(_combat("299"), flask)


# ---------------------------------------------------------------- fabricação com banco


async def _artisan(database, actor, profession, level, *, second="jeweler"):
    character_id = await _seed_active_professions(database, actor, profession, second)
    await _set_profession_level(database, character_id, profession, level)
    return CraftingService(database[1], "ocaso"), character_id


async def _craft(service, actor, recipe_id):
    preview = await service.preview(actor, recipe_id)
    result = await service.commit(actor, preview.receipt_id)
    recipe = await service.recipe(actor, recipe_id)
    assert render_craft_result(result, "all", 0).text
    if recipe is not None:
        assert render_recipe_detail(recipe, "all", 0).text
    return result


async def _rows(database, model, character_id):
    async with database[1]() as session:
        return list(await session.scalars(select(model).where(model.character_id == character_id)))


@pytest.mark.asyncio
async def test_crafted_item_leaves_free_and_signed_even_with_bound_materials(database):
    actor = 993001
    service, character_id = await _artisan(database, actor, "blacksmith", 25)
    await _add_materials(database, character_id, {IRON: 50, RESIDUE: 50}, bound=True)
    result = await _craft(service, actor, SWORD)
    assert result.result_bound is False
    (item,) = await _rows(database, EquipmentItem, character_id)
    character = await _character(database, character_id)
    assert item.bound is False and item.payload["crafted_by"] == character.name
    assert all(row.bound for row in await _rows(database, MaterialStack, character_id))


async def _character(database, character_id):
    async with database[1]() as session:
        return await session.get(Character, character_id)


@pytest.mark.asyncio
async def test_below_twenty_five_there_is_no_signature(database):
    actor = 993002
    service, character_id = await _artisan(database, actor, "blacksmith", 24)
    await _add_materials(database, character_id, {IRON: 50, RESIDUE: 50})
    await _craft(service, actor, SWORD)
    (item,) = await _rows(database, EquipmentItem, character_id)
    assert "crafted_by" not in item.payload


@pytest.mark.asyncio
async def test_component_enters_the_bag_and_the_discount_applies(database):
    actor = 993003
    service, character_id = await _artisan(database, actor, "blacksmith", 16)
    recipe = RECIPE_BY_ID[ALLOY]
    await _add_materials(
        database, character_id, {m.material_id: 3 * m.quantity for m in recipe.fixed_materials}
    )
    assert (await service.recipe(actor, ALLOY)).crown_cost == 13
    await _craft(service, actor, ALLOY)
    await _set_profession_level(database, character_id, "blacksmith", 20)
    assert (await service.recipe(actor, ALLOY)).crown_cost == 12  # 13 com 10% a menos
    await _craft(service, actor, ALLOY)
    stacks = {r.material_id: r.quantity for r in await _rows(database, MaterialStack, character_id)}
    assert stacks[IRON_ALLOY] == 2


@pytest.mark.asyncio
async def test_saved_basics_stay_in_the_bag_but_the_catalyst_is_spent(database, monkeypatch):
    actor = 993004
    service, character_id = await _artisan(database, actor, "blacksmith", 18)
    monkeypatch.setattr("asterion.application.crafting.basics_saved", lambda *_: True)
    recipe = RECIPE_BY_ID[ALLOY]
    await _add_materials(
        database, character_id, {m.material_id: m.quantity for m in recipe.fixed_materials}
    )
    result = await _craft(service, actor, ALLOY)
    assert result.basics_saved
    assert "poupou" in render_craft_result(result, "all", 0).text
    left = {r.material_id: r.quantity for r in await _rows(database, MaterialStack, character_id)}
    basics = {m.material_id: m.quantity for m in recipe.fixed_materials[:2]}
    assert left == {**basics, IRON_ALLOY: 1}


@pytest.mark.asyncio
async def test_double_rune_spends_the_two_runes_and_only_then_shows_up(database):
    actor = 993005
    service, character_id = await _artisan(database, actor, "artificer", 30)
    _, recipes = await service.known_recipes(actor)
    assert not any(is_mastery(recipe) for recipe in recipes)
    async with database[1].begin() as session:
        for family, rarity in (("Brasa", "Mítica"), ("Pedra", "Épica")):
            session.add(
                RuneStack(
                    character_id=character_id, family=family, rarity=rarity, grade=1,
                    potency=rune_potency_for(family, rarity, 1), quantity=1, bound=True,
                )
            )
    with pytest.raises(CraftingRejected):
        await service.preview(actor, DOUBLE)  # falta o Banho Alquímico
    await _add_materials(database, character_id, {ALCHEMIC_BATH: 1})
    active, recipes = await service.known_recipes(actor)
    assert [r.recipe_id for r in recipes if is_mastery(r)] == [DOUBLE]
    assert render_recipe_list(active, recipes, "all", 0).text
    await _craft(service, actor, DOUBLE)
    (rune,) = [r for r in await _rows(database, RuneStack, character_id) if r.quantity]
    assert (rune.family, rune.rarity, rune.bound) == ("Brasa+Pedra", "Mítica", False)
    assert not await _rows(database, MaterialStack, character_id)


@pytest.mark.asyncio
async def test_grand_mixture_spends_the_two_mixtures_and_only_one_fits_the_belt(database):
    actor = 993006
    service, character_id = await _artisan(database, actor, "alchemist", 30)
    recipe = next(r for r in RECIPE_DEFINITIONS if r.output_id == GRAND)
    async with database[1].begin() as session:
        for part in definition(GRAND).parts:
            session.add(
                ConsumableStack(character_id=character_id, consumable_id=part.id, quantity=1)
            )
    await _add_materials(database, character_id, {COMPONENT_USED_BY["alchemist"]: 1})
    await _craft(service, actor, recipe.recipe_id)
    stacks = {
        r.consumable_id: r.quantity for r in await _rows(database, ConsumableStack, character_id)
    }
    assert stacks[GRAND] == 1
    assert not any(stacks.get(part.id) for part in definition(GRAND).parts)


@pytest.mark.asyncio
async def test_belt_takes_one_grand_mixture(database):
    from tests.test_belt import ACTOR

    other = "consumable.grand.dw_wr.tdo.i"
    belt, _ = await _belt(database, {GRAND: 2, other: 1}, level=10)
    await belt.change(ACTOR, GRAND, 1)
    for item_id, amount in ((GRAND, 2), (other, 1)):
        with pytest.raises(BeltError) as error:
            await belt.change(ACTOR, item_id, amount)
        assert error.value.code == "grand"


@pytest.mark.asyncio
async def test_services_offer_components_but_not_mastery(database):
    actor = 993007
    await _artisan(database, actor, "artificer", 30)
    offered = await CraftServiceService(database[1], "ocaso").offerable_recipes(actor, "artificer")
    assert offered and not any(is_mastery(row.recipe) for row in offered)
    assert any(row.recipe.output_kind == "material" for row in offered)


@pytest.fixture(autouse=True)
def _recipes_already_known(monkeypatch):
    """Aqui o assunto é a fabricação: o aprendizado é de ``test_recipe_gate.py``."""
    monkeypatch.setattr("asterion.domain.recipe_gate.needs_learning", lambda recipe: False)
