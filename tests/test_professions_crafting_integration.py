import json
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

import asterion.application.crafting as crafting_module
from asterion.application.crafting import (
    CraftingRejected,
    CraftingService,
    is_crafting_location,
)
from asterion.application.inventory import InventoryService
from asterion.application.professions import (
    ProfessionMutationRejected,
    ProfessionService,
)
from asterion.domain.professions import (
    FRAGMENT_I,
    IRON,
    RECIPE_DEFINITIONS,
    RESIDUE,
    VARZEAS_ESSENCE,
    VARZEAS_REAGENT,
    recipe_materials,
)
from asterion.infrastructure.db.models import (
    BlockedDelivery,
    Brazier,
    Character,
    CharacterProfession,
    ConsumableStack,
    CraftingReceipt,
    EquipmentItem,
    GameActivity,
    MaterialStack,
    RuneStack,
    Unlock,
    WarehouseMaterialStack,
    WorldState,
)
from tests.test_road_integration import _seed_road


def _fixed_capacity(value: int):
    async def capacity(_session, _character_id) -> int:
        return value

    return capacity


async def _seed_character(database, actor: int, *, level: int = 10, crowns: int = 5000):
    actor, _road = await _seed_road(database, actor=actor)
    async with database[1].begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        character.level = level
        suffix = "".join(chr(ord("a") + int(digit)) for digit in str(actor))
        character.name = f"Craft{suffix}"
        character.crowns = crowns
        character.hp = Decimal("527")
        character.max_hp = Decimal("702")
        character.combat_configuration_version = 0
        character.delivery_blocked = False
        return character.id


async def _seed_active_professions(database, actor: int, primary: str, secondary: str):
    character_id = await _seed_character(database, actor)
    service = ProfessionService(database[1], "ocaso")
    result = await service.initial_selection(actor, primary, secondary)
    assert result is not None
    return character_id


async def _add_materials(database, character_id, amounts, *, bound=False):
    async with database[1].begin() as session:
        session.add_all(
            [
                MaterialStack(
                    character_id=character_id,
                    material_id=material_id,
                    quantity=quantity,
                    bound=bound,
                )
                for material_id, quantity in amounts.items()
            ]
        )


async def _set_profession_level(database, character_id, profession_id, level, pxp=0):
    async with database[1].begin() as session:
        row = await session.scalar(
            select(CharacterProfession).where(
                CharacterProfession.character_id == character_id,
                CharacterProfession.profession_id == profession_id,
            )
        )
        row.level = level
        row.pxp = pxp


@pytest.mark.parametrize(
    ("location", "expected"),
    (
        ("Refúgio do Ocaso", True),
        ("Vigília do Vale", True),
        ("Porto da Salmoura", True),
        ("Último Refúgio", True),
        ("Diques Rubros", False),
        ("Brejos do Pulso", False),
        ("Câmara da Matriz", False),
        (None, False),
    ),
)
def test_crafting_location_policy_is_explicitly_scoped(location, expected):
    assert is_crafting_location(location) is expected


@pytest.mark.asyncio
async def test_confins_alchemy_recipe_can_be_crafted_at_last_refuge(database):
    actor = 840115
    character_id = await _seed_active_professions(database, actor, "alchemist", "artificer")
    await _set_profession_level(database, character_id, "alchemist", 13)
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        character.level = 60
        character.crowns = 55580
        world = await session.get(WorldState, character_id)
        world.region = "Confins do Véu"
        world.location = "Último Refúgio"
        session.add(
            Brazier(character_id=character_id, brazier_id="bonfire.confins.testemunha")
        )
        session.add_all(
            [
                MaterialStack(
                    character_id=character_id,
                    material_id=VARZEAS_REAGENT,
                    quantity=3,
                    bound=True,
                ),
                MaterialStack(
                    character_id=character_id,
                    material_id=VARZEAS_ESSENCE,
                    quantity=1,
                    bound=True,
                ),
            ]
        )

    service = CraftingService(database[1], "ocaso")
    recipe_id = "recipe.varzeas.alchemist.heal.varzeas.iv"
    recipe = await service.recipe(actor, recipe_id)
    assert recipe is not None and recipe.available is True and recipe.reason is None
    preview = await service.preview(actor, recipe_id)
    assert preview is not None and preview.delivery == "Inventário"
    committed = await service.commit(actor, preview.receipt_id)
    repeated = await service.commit(actor, preview.receipt_id)
    assert committed is not None and repeated is not None
    assert committed.status == repeated.status == "committed"

    async with database[1]() as session:
        character = await session.get(Character, character_id)
        consumable = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == "consumable.heal.varzeas.iv",
            )
        )
        receipt = await session.get(CraftingReceipt, preview.receipt_id)
        assert character.crowns == 55573
        assert consumable is not None and consumable.quantity == 1
        assert receipt is not None and receipt.status == "committed"


@pytest.mark.asyncio
async def test_varzeas_alchemy_preview_and_commit_at_porto_preserve_inventory_and_warehouse(
    database,
):
    actor = 840112
    character_id = await _seed_active_professions(database, actor, "alchemist", "artificer")
    await _set_profession_level(database, character_id, "alchemist", 12)
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        character.level = 40
        character.crowns = 41310
        world = await session.get(WorldState, character_id)
        world.region = "Várzeas Carmesins"
        world.location = "Porto da Salmoura"
        session.add(Brazier(character_id=character_id, brazier_id="varzeas.brazier.porto"))
        session.add(
            MaterialStack(
                character_id=character_id,
                material_id=VARZEAS_REAGENT,
                quantity=2,
                bound=False,
            )
        )
        session.add_all(
            [
                WarehouseMaterialStack(
                    id=uuid4(),
                    character_id=character_id,
                    material_id=VARZEAS_REAGENT,
                    quantity=1,
                    bound=False,
                ),
                WarehouseMaterialStack(
                    id=uuid4(),
                    character_id=character_id,
                    material_id=VARZEAS_ESSENCE,
                    quantity=1,
                    bound=False,
                ),
            ]
        )

    service = CraftingService(database[1], "ocaso")
    recipe_id = "recipe.varzeas.alchemist.heal.varzeas.iv"
    recipe = await service.recipe(actor, recipe_id)
    assert recipe is not None and recipe.available is True and recipe.reason is None
    assert {item.required: item.owned for item in recipe.ingredients} == {3: 3, 1: 1}
    assert any(
        stack_id.startswith("warehouse:")
        for ingredient in recipe.ingredients
        for stack_id, _quantity, _bound in ingredient.consumed_stacks
    )

    preview = await service.preview(actor, recipe_id)
    assert preview is not None and preview.delivery == "Inventário"
    committed = await service.commit(actor, preview.receipt_id)
    repeated = await service.commit(actor, preview.receipt_id)
    assert committed is not None and repeated is not None
    assert committed.status == repeated.status == "committed"
    assert json.loads(json.dumps(committed.output_payload)) == repeated.output_payload

    async with database[1]() as session:
        character = await session.get(Character, character_id)
        consumable = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == "consumable.heal.varzeas.iv",
            )
        )
        inventory_reagent = await session.scalar(
            select(MaterialStack).where(
                MaterialStack.character_id == character_id,
                MaterialStack.material_id == VARZEAS_REAGENT,
            )
        )
        warehouse_materials = (
            await session.scalars(
                select(WarehouseMaterialStack).where(
                    WarehouseMaterialStack.character_id == character_id
                )
            )
        ).all()
        receipt = await session.get(CraftingReceipt, preview.receipt_id)
        assert character.crowns == 41303
        assert consumable is not None and consumable.quantity == 1
        assert inventory_reagent is None
        assert warehouse_materials == []
        assert receipt is not None and receipt.status == "committed"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("location", "profession_level", "expected_reason"),
    (
        ("Hortos Hemaris", 12, "wrong_location"),
        ("Porto da Salmoura", 8, "profession_level"),
    ),
)
async def test_varzeas_alchemy_rejects_ineligible_location_or_profession_without_consuming(
    database, location, profession_level, expected_reason
):
    actor = 840113 if location == "Hortos Hemaris" else 840114
    character_id = await _seed_active_professions(database, actor, "alchemist", "artificer")
    await _set_profession_level(database, character_id, "alchemist", profession_level)
    await _add_materials(database, character_id, {VARZEAS_REAGENT: 3, VARZEAS_ESSENCE: 1})
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        character.crowns = 500
        world = await session.get(WorldState, character_id)
        world.region = "Várzeas Carmesins"
        world.location = location
        if location == "Porto da Salmoura":
            session.add(Brazier(character_id=character_id, brazier_id="varzeas.brazier.porto"))

    service = CraftingService(database[1], "ocaso")
    recipe_id = "recipe.varzeas.alchemist.heal.varzeas.iv"
    recipe = await service.recipe(actor, recipe_id)
    assert recipe is not None and recipe.available is False
    assert recipe.reason == expected_reason
    with pytest.raises(CraftingRejected, match=expected_reason):
        await service.preview(actor, recipe_id)
    async with database[1]() as session:
        character = await session.get(Character, character_id)
        stacks = (
            await session.scalars(
                select(MaterialStack).where(MaterialStack.character_id == character_id)
            )
        ).all()
        receipts = (
            await session.scalars(
                select(CraftingReceipt).where(CraftingReceipt.character_id == character_id)
            )
        ).all()
        assert character.crowns == 500
        assert {stack.material_id: stack.quantity for stack in stacks} == {
            VARZEAS_REAGENT: 3,
            VARZEAS_ESSENCE: 1,
        }
        assert receipts == []


@pytest.mark.asyncio
async def test_profession_selection_swap_truncation_and_replacement_reset(database):
    actor = 840101
    character_id = await _seed_character(database, actor, level=10, crowns=5000)
    service = ProfessionService(database[1], "ocaso")
    with pytest.raises(ProfessionMutationRejected):
        await service.initial_selection(actor, "blacksmith", "blacksmith")
    assert await service.view(actor) is not None
    assert not (await service.view(actor)).configured

    selected = await service.initial_selection(actor, "blacksmith", "alchemist")
    assert selected is not None
    assert selected.primary.level == selected.secondary.level == 1
    await _set_profession_level(database, character_id, "blacksmith", 20, 145)
    await _set_profession_level(database, character_id, "alchemist", 5, 21)

    preview = await service.change_preview(actor, "swap")
    assert preview is not None and preview.valid and preview.cost == 13
    assert preview.lost_level == 5
    assert preview.lost_pxp == 145
    swapped = await service.confirm_change(actor, preview.token, "swap")
    assert swapped is not None
    assert (swapped.primary.profession_id, swapped.primary.level, swapped.primary.pxp) == (
        "alchemist",
        5,
        21,
    )
    assert (swapped.secondary.profession_id, swapped.secondary.level, swapped.secondary.pxp) == (
        "blacksmith",
        15,
        0,
    )

    async with database[1].begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        session.add(Unlock(character_id=character.id, unlock_id="recipe.tdo.vigia_partido.eco"))
    replacement_preview = await service.change_preview(
        actor, "replace", slot="primary", profession_id="jeweler"
    )
    assert replacement_preview is not None and replacement_preview.valid
    assert replacement_preview.lost_level == 4
    assert replacement_preview.lost_pxp == 21
    replaced = await service.confirm_change(
        actor,
        replacement_preview.token,
        "replace",
        slot="primary",
        profession_id="jeweler",
    )
    assert replaced is not None
    assert replaced.primary.profession_id == "jeweler"
    assert replaced.primary.level == 1 and replaced.primary.pxp == 0
    async with database[1]() as session:
        assert (
            await session.scalar(
                select(CharacterProfession).where(
                    CharacterProfession.character_id == character_id,
                    CharacterProfession.profession_id == "alchemist",
                )
            )
            is None
        )
        assert (
            await session.scalar(
                select(CharacterProfession).where(
                    CharacterProfession.character_id == character_id,
                    CharacterProfession.profession_id == "jeweler",
                )
            )
            is not None
        )
        assert (
            await session.scalar(
                select(Unlock.id).where(
                    Unlock.character_id == character_id,
                    Unlock.unlock_id == "recipe.tdo.vigia_partido.eco",
                )
            )
            is not None
        )
        character = await session.get(Character, character_id)
        assert character.crowns == 4962
        assert character.combat_configuration_version == 0


@pytest.mark.asyncio
async def test_swap_preview_blocks_insufficient_crowns(database):
    actor = 840109
    await _seed_active_professions(database, actor, "blacksmith", "alchemist")
    async with database[1].begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        character.crowns = 0
    preview = await ProfessionService(database[1], "ocaso").change_preview(actor, "swap")
    assert preview is not None
    assert preview.valid is False
    assert preview.reason == "insufficient_crowns"


@pytest.mark.asyncio
async def test_persisted_secondary_profession_cap_is_enforced(database):
    actor = 840110
    character_id = await _seed_active_professions(database, actor, "blacksmith", "alchemist")
    with pytest.raises(IntegrityError):
        async with database[1].begin() as session:
            row = await session.scalar(
                select(CharacterProfession).where(
                    CharacterProfession.character_id == character_id,
                    CharacterProfession.slot == "secondary",
                )
            )
            row.level = 16


@pytest.mark.asyncio
async def test_equipment_craft_uses_previewed_stacks_and_is_idempotent(database):
    actor = 840102
    character_id = await _seed_active_professions(database, actor, "blacksmith", "alchemist")
    await _add_materials(
        database,
        character_id,
        {IRON: 7, RESIDUE: 3},
        bound=True,
    )
    service = CraftingService(database[1], "ocaso")
    recipe_id = "recipe.tdo.blacksmith.weapon_espada.comum"
    preview = await service.preview(actor, recipe_id)
    assert preview is not None
    assert preview.item_level == 10
    assert preview.crown_cost == 8
    assert preview.result_bound is False  # o fabricado sai livre
    assert all(item.required == item.owned for item in preview.ingredients)

    committed = await service.commit(actor, preview.receipt_id)
    repeated = await service.commit(actor, preview.receipt_id)
    assert committed is not None and repeated is not None
    assert (
        committed.output_payload["equipment_item_id"]
        == repeated.output_payload["equipment_item_id"]
    )
    item_id = UUID(committed.output_payload["equipment_item_id"])
    assert committed.output_payload["equipment"]["enhancement"] == 0
    assert committed.output_payload["equipment"]["rune"] is None
    assert committed.output_payload["equipment"]["enchantment"] is None

    async with database[1]() as session:
        character = await session.get(Character, character_id)
        equipment = await session.get(EquipmentItem, item_id)
        receipt = await session.get(CraftingReceipt, preview.receipt_id)
        mats = (
            await session.scalars(
                select(MaterialStack).where(MaterialStack.character_id == character_id)
            )
        ).all()
        profession = await session.scalar(
            select(CharacterProfession).where(
                CharacterProfession.character_id == character_id,
                CharacterProfession.profession_id == "blacksmith",
            )
        )
        assert character.crowns == 4992
        assert equipment.item_name == "Espada do Ocaso"
        assert equipment.slot == "Principal" and equipment.item_level == 10
        assert equipment.bound is False
        assert not mats
        assert receipt.status == "committed"
        assert (profession.level, profession.pxp) == (1, 10)
        assert (
            await session.scalar(
                select(EquipmentItem.id).where(
                    EquipmentItem.character_id == character_id,
                    EquipmentItem.source_key.like("craft:%:equipment"),
                )
            )
            == item_id
        )


@pytest.mark.asyncio
async def test_old_powder_and_catalyst_ids_still_craft(database):
    recipe = next(
        item
        for item in RECIPE_DEFINITIONS
        if item.output_kind == "equipment"
        and item.creation_enabled
        and item.unlock_id is None
        and item.profession_id == "blacksmith"
        and (item.grade, item.rarity) == (2, "Épico")
    )
    actor = 840121
    character_id = await _seed_active_professions(database, actor, "blacksmith", "alchemist")
    await _set_profession_level(database, character_id, "blacksmith", recipe.required_level)
    async with database[1].begin() as session:
        (await session.get(Character, character_id)).level = 15
    old = {
        "material.vde.fragmento_aprimoramento_ii": "material.tdo.fragmento_aprimoramento_ii",
        "material.vde.catalisador_elite_ii": "material.tdo.catalisador_elite_ii",
    }
    needed = {
        old.get(entry.material_id, entry.material_id): entry.quantity
        for entry in recipe_materials(recipe, 15)
    }
    assert set(old.values()) <= set(needed)
    await _add_materials(database, character_id, needed)
    service = CraftingService(database[1], "ocaso")
    preview = await service.preview(actor, recipe.recipe_id)
    committed = await service.commit(actor, preview.receipt_id)
    assert committed.status == "committed"
    async with database[1]() as session:
        left = await session.scalars(
            select(MaterialStack).where(MaterialStack.character_id == character_id)
        )
        assert not left.all()


@pytest.mark.asyncio
async def test_stale_material_preview_consumes_nothing(database):
    actor = 840103
    character_id = await _seed_active_professions(database, actor, "blacksmith", "alchemist")
    await _add_materials(database, character_id, {IRON: 7, RESIDUE: 3})
    service = CraftingService(database[1], "ocaso")
    preview = await service.preview(actor, "recipe.tdo.blacksmith.weapon_espada.comum")
    assert preview is not None
    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        character.crowns -= 1
    with pytest.raises(CraftingRejected, match="stale_preview"):
        await service.commit(actor, preview.receipt_id)
    async with database[1]() as session:
        character = await session.get(Character, character_id)
        receipt = await session.get(CraftingReceipt, preview.receipt_id)
        items = (
            await session.scalars(
                select(EquipmentItem).where(EquipmentItem.character_id == character_id)
            )
        ).all()
        mats = (
            await session.scalars(
                select(MaterialStack).where(MaterialStack.character_id == character_id)
            )
        ).all()
        assert character.crowns == 4999
        assert receipt.status == "preview"
        assert not items
        assert {row.material_id: row.quantity for row in mats} == {IRON: 7, RESIDUE: 3}


@pytest.mark.asyncio
async def test_alchemy_and_tdo_rune_crafts_use_existing_stack_models(database):
    actor = 840104
    character_id = await _seed_active_professions(database, actor, "alchemist", "artificer")
    await _add_materials(
        database,
        character_id,
        {
            "material.tdo.erva_cinzenta": 3,
            RESIDUE: 5,
            IRON: 2,
            FRAGMENT_I: 2,
        },
    )
    await _set_profession_level(database, character_id, "artificer", 5)
    service = CraftingService(database[1], "ocaso")

    potion = await service.preview(actor, "recipe.tdo.alchemist.heal")
    assert potion is not None and potion.crown_cost == 3
    await service.commit(actor, potion.receipt_id)

    rune = await service.preview(actor, "recipe.tdo.artificer.rune.brasa.rara")
    assert rune is not None and rune.crown_cost == 8
    assert rune.result_bound is False
    await service.commit(actor, rune.receipt_id)

    async with database[1]() as session:
        consumable = await session.scalar(
            select(ConsumableStack).where(
                ConsumableStack.character_id == character_id,
                ConsumableStack.consumable_id == "consumable.heal",
            )
        )
        rune_stack = await session.scalar(
            select(RuneStack).where(
                RuneStack.character_id == character_id,
                RuneStack.family == "Brasa",
                RuneStack.rarity == "Rara",
                RuneStack.grade == 1,
            )
        )
        assert consumable is not None and consumable.quantity == 1
        assert rune_stack is not None and rune_stack.quantity == 1
        assert rune_stack.potency == "0.35%"
        assert rune_stack.bound is False


@pytest.mark.asyncio
async def test_crafting_requires_inventory_space_before_preview(database, monkeypatch):
    actor = 840105
    character_id = await _seed_active_professions(database, actor, "blacksmith", "alchemist")
    await _add_materials(database, character_id, {IRON: 7, RESIDUE: 3})
    monkeypatch.setattr(crafting_module, "inventory_capacity", _fixed_capacity(0))
    service = CraftingService(database[1], "ocaso")

    with pytest.raises(CraftingRejected, match="inventory_full"):
        await service.preview(actor, "recipe.tdo.blacksmith.weapon_espada.comum")

    async with database[1]() as session:
        character = await session.get(Character, character_id)
        mats = (
            await session.scalars(
                select(MaterialStack).where(MaterialStack.character_id == character_id)
            )
        ).all()
        receipts = (
            await session.scalars(
                select(CraftingReceipt).where(CraftingReceipt.character_id == character_id)
            )
        ).all()
        assert character.crowns == 5000
        assert {row.material_id: row.quantity for row in mats} == {IRON: 7, RESIDUE: 3}
        assert receipts == []


@pytest.mark.asyncio
async def test_pending_and_blocked_delivery_recover_capacity_race_after_preview(
    database, monkeypatch
):
    service = CraftingService(database[1], "ocaso")

    actor = 840106
    character_id = await _seed_active_professions(database, actor, "blacksmith", "alchemist")
    await _add_materials(database, character_id, {IRON: 7, RESIDUE: 3})
    preview = await service.preview(actor, "recipe.tdo.blacksmith.weapon_espada.comum")
    assert preview is not None and preview.delivery == "Inventário"

    monkeypatch.setattr(crafting_module, "inventory_capacity", _fixed_capacity(0))
    result = await service.commit(actor, preview.receipt_id)
    assert result is not None and result.delivery == "Pending"
    pending_view = await InventoryService(database[1], "ocaso").pending(actor)
    assert pending_view is not None and pending_view.pending_count == 1
    assert pending_view.entries[0].title == "Espada do Ocaso"

    actor = 840109
    character_id = await _seed_active_professions(database, actor, "blacksmith", "alchemist")
    await _add_materials(database, character_id, {IRON: 7, RESIDUE: 3})
    monkeypatch.setattr(crafting_module, "inventory_capacity", _fixed_capacity(60))
    preview = await service.preview(actor, "recipe.tdo.blacksmith.weapon_espada.comum")
    assert preview is not None and preview.delivery == "Inventário"

    monkeypatch.setattr(crafting_module, "inventory_capacity", _fixed_capacity(0))
    monkeypatch.setattr(crafting_module, "pending_capacity", _fixed_capacity(0))
    result = await service.commit(actor, preview.receipt_id)
    assert result is not None and result.delivery == "BlockedDelivery"
    async with database[1]() as session:
        held = await session.scalar(
            select(BlockedDelivery).where(BlockedDelivery.character_id == character_id)
        )
        character = await session.get(Character, character_id)
        assert held is not None and held.kind == "equipment"
        assert character.delivery_blocked is True


@pytest.mark.asyncio
async def test_enchantment_is_crafted_as_an_item_in_the_bag(database):
    """v1.4: o Artífice cria o Encantamento como item; ele cai na pilha da bolsa."""
    actor = 840107
    character_id = await _seed_active_professions(database, actor, "blacksmith", "artificer")
    await _set_profession_level(database, character_id, "artificer", 10)
    await _add_materials(database, character_id, {RESIDUE: 3, IRON: 1})
    service = CraftingService(database[1], "ocaso")
    recipe_id = "recipe.tdo.artificer.enchantment.pele_de_pedra.raro"
    view = await service.recipes(actor, "artificer")
    row = next(row for row in view.recipes if row.recipe.recipe_id == recipe_id)
    assert row.available is True
    preview = await service.preview(actor, recipe_id)
    assert preview is not None
    await service.commit(actor, preview.receipt_id)
    async with database[1]() as session:
        stack = await session.scalar(
            select(RuneStack).where(
                RuneStack.character_id == character_id, RuneStack.family == "Pele de Pedra"
            )
        )
    assert stack is not None and stack.quantity == 1
    assert (stack.rarity, stack.grade, stack.potency) == ("Raro", 1, "0.20%")


@pytest.mark.asyncio
async def test_recipe_list_hides_unknown_specials_and_foreground_blocks_mutations(database):
    actor = 840108
    character_id = await _seed_active_professions(database, actor, "jeweler", "alchemist")
    service = CraftingService(database[1], "ocaso")
    recipes = await service.recipes(actor, "jeweler")
    assert recipes is not None
    assert all(row.recipe.unlock_id is None for row in recipes.recipes)
    assert all(
        row.recipe.recipe_id != "recipe.tdo.cripta.relicario_sem_nome" for row in recipes.recipes
    )

    async with database[1].begin() as session:
        character = await session.get(Character, character_id)
        session.add(
            GameActivity(
                character_id=character.id,
                content_id="test:crafting-lock",
                status="active",
                state_version=0,
                ruleset_version="test",
            )
        )
    blocked_swap = await ProfessionService(database[1], "ocaso").change_preview(actor, "swap")
    assert blocked_swap is not None
    assert blocked_swap.valid is False and blocked_swap.reason == "foreground"
    with pytest.raises(CraftingRejected, match="foreground"):
        await service.preview(actor, "recipe.tdo.jeweler.blackened_seal.comum")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("recipe_id", "profession", "slot", "template_id", "armor_class"),
    [
        ("recipe.tdo.blacksmith.armor_elmo_medio_do_ultimo_posto.comum", "blacksmith", "Cabeça",
         "equipment.tdo.armor.cabeca.elmo_medio_do_ultimo_posto", "media"),
        ("recipe.tdo.blacksmith.armor_couraca_media_da_estrada.comum", "blacksmith", "Torso",
         "equipment.tdo.armor.torso.couraca_media_da_estrada", "media"),
        ("recipe.tdo.blacksmith.armor_manoplas_medias_do_poente.comum", "blacksmith", "Mãos",
         "equipment.tdo.armor.maos.manoplas_medias_do_poente", "media"),
        ("recipe.tdo.blacksmith.armor_grevas_medias_da_fuligem.comum", "blacksmith", "Pés",
         "equipment.tdo.armor.pes.grevas_medias_da_fuligem", "media"),
        ("recipe.tdo.leatherworker.ash_hood.comum", "leatherworker", "Cabeça",
         "equipment.tdo.armor.cabeca.capuz_das_cinzas", "veste"),
        ("recipe.tdo.leatherworker.walker_vest.comum", "leatherworker", "Torso",
         "equipment.tdo.armor.torso.veste_do_caminhante", "veste"),
        ("recipe.tdo.leatherworker.fuligem_gloves.comum", "leatherworker", "Mãos",
         "equipment.tdo.armor.maos.luvas_de_fuligem", "veste"),
        ("recipe.tdo.leatherworker.road_boots.comum", "leatherworker", "Pés",
         "equipment.tdo.armor.pes.botas_da_estrada", "veste"),
    ],
)
async def test_tdo_armor_craft_stamps_a_template_id_and_class(
    database, recipe_id, profession, slot, template_id, armor_class
):
    from asterion.domain.professions import RECIPE_BY_ID
    from asterion.domain.regional_equipment import armor_class_of

    recipe = RECIPE_BY_ID[recipe_id]
    assert recipe.output_id == template_id
    actor = 840200 + list(RECIPE_BY_ID).index(recipe_id) % 1000
    character_id = await _seed_active_professions(database, actor, profession, "alchemist")
    await _add_materials(
        database,
        character_id,
        {recipe.primary_material_id: 60, recipe.secondary_material_id: 60},
        bound=True,
    )
    service = CraftingService(database[1], "ocaso")
    preview = await service.preview(actor, recipe_id)
    assert preview is not None
    committed = await service.commit(actor, preview.receipt_id)
    assert committed is not None
    item_id = UUID(committed.output_payload["equipment_item_id"])
    async with database[1]() as session:
        item = await session.get(EquipmentItem, item_id)
    assert item.slot == slot
    assert item.payload["template_id"] == template_id
    assert (
        armor_class_of(slot=item.slot, template_id=item.payload["template_id"]) == armor_class
    )


@pytest.fixture(autouse=True)
def _recipes_already_known(monkeypatch):
    """Aqui o assunto é a fabricação: o aprendizado é de ``test_recipe_gate.py``."""
    monkeypatch.setattr("asterion.domain.recipe_gate.needs_learning", lambda recipe: False)
