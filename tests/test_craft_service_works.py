"""Forja Pública paga e Serviços de trabalho na peça (decisões do autor, 2026-12-31)."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from asterion.application.craft_services import CraftServiceError, CraftServiceService
from asterion.application.equipment_modifications import (
    FORGE_ENCHANT_FACTOR,
    FORGE_RUNE_INSTALL_FACTOR,
    FORGE_RUNE_REMOVE_FACTOR,
    EquipmentModificationRejected,
    EquipmentModificationService,
    forge_cost,
)
from asterion.domain.craft_services import recipe_offerable, work_level
from asterion.domain.professions import (
    COMPONENT_NAMES,
    RECIPE_DEFINITIONS,
    canonical_recipe,
    recipe_materials,
)
from asterion.infrastructure.db.models import (
    Character,
    CharacterProfession,
    EquipmentItem,
    MaterialStack,
    RuneStack,
)
from tests.test_equipment_modifications_integration import _item, _rune, _seed


@pytest.fixture(autouse=True)
def _recipes_already_known(monkeypatch):
    """Aqui o assunto é o Serviço: o aprendizado é de ``test_recipe_gate.py``."""
    monkeypatch.setattr("asterion.domain.recipe_gate.needs_learning", lambda recipe: False)


def _enchant_recipe():
    return next(
        r
        for r in RECIPE_DEFINITIONS
        if r.output_kind == "enchantment" and r.grade == 1 and r.creation_enabled
    )


async def _artisan(database, actor: int, *, level: int, profession="artificer"):
    character_id = await _seed(database, actor, crowns=0)
    async with database[1].begin() as session:
        session.add(
            CharacterProfession(
                character_id=character_id, slot="primary", profession_id=profession, level=level
            )
        )
    return character_id


async def _get(database, model, key):
    async with database[1]() as session:
        return await session.get(model, key)


async def _code(awaitable) -> str:
    with pytest.raises(CraftServiceError) as error:
        await awaitable
    return error.value.code


def test_forge_prices_follow_the_item_level():
    # C(10) = 25.
    assert forge_cost(FORGE_RUNE_INSTALL_FACTOR, 10) == 25
    assert forge_cost(FORGE_RUNE_REMOVE_FACTOR, 10) == 13
    assert forge_cost(FORGE_ENCHANT_FACTOR, 10) == 38


def test_components_can_be_offered_and_work_level_comes_from_the_recipe():
    components = [r for r in RECIPE_DEFINITIONS if r.output_id in COMPONENT_NAMES]
    assert components and all(recipe_offerable(r) for r in components)
    recipe = _enchant_recipe()
    assert work_level(recipe.name, recipe.rarity, recipe.grade) == recipe.required_level


@pytest.mark.asyncio
async def test_public_forge_charges_for_runes_and_refuses_without_crowns(database):
    actor = 871101
    character_id = await _seed(database, actor, crowns=25)
    item_id = await _item(database, character_id, "w:forge", "Principal", equipped=True)
    brasa = await _rune(database, character_id, "Brasa", "1.10%")
    service = EquipmentModificationService(database[1], "ocaso")

    preview = await service.rune_preview(actor, item_id, "A", brasa)
    assert preview.available and preview.details["crown_cost"] == 25
    installed = await service.install_rune(
        actor, item_id, "A", brasa,
        expected_item_version=preview.item_version,
        expected_configuration_version=preview.combat_configuration_version,
    )  # fmt: skip
    assert (await _get(database, Character, character_id)).crowns == 0
    with pytest.raises(EquipmentModificationRejected, match="CROWNS"):
        await service.remove_rune(
            actor, item_id, "A",
            expected_item_version=installed.item_version,
            expected_configuration_version=installed.combat_configuration_version,
        )  # fmt: skip
    item = await _get(database, EquipmentItem, item_id)
    assert service._installed_rune(item, "A")["family"] == "Brasa"


@pytest.mark.asyncio
async def test_rune_services_move_the_rune_and_pay_the_artisan_once(database):
    artisan_actor, client_actor = 871201, 871202
    artisan_id = await _artisan(database, artisan_actor, level=5)
    client_id = await _seed(database, client_actor, crowns=1000)
    item_id = await _item(database, client_id, "w:install", "Principal", equipped=True)
    brasa = await _rune(database, client_id, "Brasa", "1.10%")
    service = CraftServiceService(database[1], "ocaso")

    install = await service.create_work_offer(artisan_actor, "work.rune_install", 100)
    remove = await service.create_work_offer(artisan_actor, "work.rune_remove", 40)
    mine = await service.my_services(artisan_actor)
    assert [row.title for row in mine.offers] == ["Instalar Runa", "Remover Runa"]
    assert await _code(service.work_pieces(artisan_actor, install.offer_id)) == "own_service"

    _, pieces = await service.work_pieces(client_actor, install.offer_id)
    assert [p.item_id for p in pieces] == [item_id]
    options = await service.work_options(client_actor, install.offer_id, item_id)
    assert [o.stack_id for o in options] == [brasa]
    preview = await service.prepare_work(
        client_actor, install.offer_id, item_id, stack_id=brasa
    )
    assert (preview.price, preview.recipe_cost, preview.mode) == (100, 0, "bag")
    done = await service.confirm_order(client_actor, preview.order_id)
    again = await service.confirm_order(client_actor, preview.order_id)
    assert again.already_committed and done.work.title == "Instalar Runa"
    assert (await _get(database, Character, client_id)).crowns == 900
    assert (await _get(database, Character, artisan_id)).crowns == done.net
    assert done.net == 100 - done.fee

    preview = await service.prepare_work(client_actor, remove.offer_id, item_id)
    assert preview.mode == "remove"
    done = await service.confirm_order(client_actor, preview.order_id)
    assert done.output_payload["piece_name"]
    assert (await _get(database, Character, client_id)).crowns == 860
    async with database[1]() as session:
        stacks = (
            await session.scalars(select(RuneStack).where(RuneStack.character_id == client_id))
        ).all()
    assert [(s.family, s.quantity) for s in stacks] == [("Brasa", 1)]


@pytest.mark.asyncio
async def test_rune_above_the_artisan_level_is_not_offered(database):
    await _artisan(database, 871301, level=4)
    client_id = await _seed(database, 871302, crowns=1000)
    item_id = await _item(database, client_id, "w:level", "Principal")
    brasa = await _rune(database, client_id, "Brasa", "1.10%")
    service = CraftServiceService(database[1], "ocaso")
    offer = await service.create_work_offer(871301, "work.rune_install", 10)

    assert await service.work_options(871302, offer.offer_id, item_id) == ()
    code = await _code(service.prepare_work(871302, offer.offer_id, item_id, stack_id=brasa))
    assert code == "artisan_level"


@pytest.mark.asyncio
async def test_enchant_service_creates_on_client_materials_and_gives_pxp(database):
    recipe = _enchant_recipe()
    artisan_id = await _artisan(database, 871401, level=recipe.required_level)
    client_id = await _seed(database, 871402, crowns=5000)
    item_id = await _item(database, client_id, "w:enchant", "Principal", equipped=True)
    async with database[1].begin() as session:
        session.add_all(
            MaterialStack(
                character_id=client_id,
                material_id=line.material_id,
                quantity=line.quantity,
                bound=False,
            )
            for line in recipe_materials(recipe, 10)
        )
    service = CraftServiceService(database[1], "ocaso")
    offer = await service.create_work_offer(871401, "work.enchant", 50)

    options = await service.work_options(871402, offer.offer_id, item_id, create=True)
    assert recipe.recipe_id in {o.recipe.recipe_id for o in options}
    preview = await service.prepare_work(
        871402, offer.offer_id, item_id, recipe_id=recipe.recipe_id
    )
    assert preview.mode == "create" and preview.recipe_cost > 0 and preview.ingredients
    await service.confirm_order(871402, preview.order_id)

    item = await _get(database, EquipmentItem, item_id)
    assert item.payload["enchantment"]["name"] == recipe.name
    client = await _get(database, Character, client_id)
    assert client.crowns == 5000 - 50 - preview.recipe_cost
    async with database[1]() as session:
        row = await session.scalar(
            select(CharacterProfession).where(CharacterProfession.character_id == artisan_id)
        )
        left = (
            await session.scalars(
                select(MaterialStack).where(
                    MaterialStack.character_id == client_id, MaterialStack.quantity > 0
                )
            )
        ).all()
    assert row.pxp > 0 and not left


@pytest.mark.asyncio
async def test_component_service_delivers_the_component_to_the_client(database):
    recipe = canonical_recipe("recipe.tdo.blacksmith.componente.liga_temperada")
    await _artisan(database, 871501, level=recipe.required_level, profession="blacksmith")
    client_id = await _seed(database, 871502, crowns=5000)
    async with database[1].begin() as session:
        session.add_all(
            MaterialStack(
                character_id=client_id,
                material_id=line.material_id,
                quantity=line.quantity,
                bound=False,
            )
            for line in recipe_materials(recipe, 10)
        )
    service = CraftServiceService(database[1], "ocaso")
    offer = await service.create_offer(871501, recipe.recipe_id, 30)
    preview = await service.prepare_order(871502, offer.offer_id)
    await service.confirm_order(871502, preview.order_id)
    async with database[1]() as session:
        made = await session.scalar(
            select(MaterialStack.quantity).where(
                MaterialStack.character_id == client_id,
                MaterialStack.material_id == recipe.output_id,
            )
        )
    assert made and made > 0
