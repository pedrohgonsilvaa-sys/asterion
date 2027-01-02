"""Caminho dos botões de cada trabalho na peça, do anúncio ao Serviço concluído."""

from __future__ import annotations

import pytest
from aiogram import Dispatcher

from asterion.application.craft_services import CraftServiceService
from asterion.bot.craft_service_handlers import craft_service_router
from asterion.bot.guilds_ui import pack
from asterion.domain.craft_services import TRANSMUTABLE
from asterion.domain.professions import canonical_recipe, elevation_materials, elevation_recipe
from asterion.infrastructure.db.models import EquipmentItem, MaterialStack
from tests.test_craft_service_works import (
    SWORD,
    _artisan,
    _enchant_recipe,
    _fragments,
    _get,
    _maker_piece,
)
from tests.test_creation_ui import callback_update
from tests.test_equipment_modification_telegram import _telegram
from tests.test_equipment_modifications_integration import _item, _rune, _seed


@pytest.fixture(autouse=True)
def _recipes_already_known(monkeypatch):
    monkeypatch.setattr("asterion.domain.recipe_gate.needs_learning", lambda recipe: False)


def _labels(screen) -> list[str]:
    return [b.text for row in screen.reply_markup.inline_keyboard for b in row]


def _data(screen, start: str) -> str:
    for row in screen.reply_markup.inline_keyboard:
        for button in row:
            if button.text.startswith(start):
                return button.callback_data
    raise AssertionError(f"sem botão {start!r}: {_labels(screen)}")


class _Walk:
    def __init__(self, service, actor):
        self.dispatcher = Dispatcher()
        self.dispatcher.include_router(craft_service_router(service, {}))
        self.bot = _telegram()
        self.actor = actor
        self.count = 0
        self.screen = None

    async def __call__(self, data: str):
        self.count += 1
        assert len(data.encode("utf-8")) <= 64, data
        self.bot.session.make_request.reset_mock()
        await self.dispatcher.feed_raw_update(
            self.bot, callback_update(data, actor=self.actor, update_id=self.count)
        )
        sent = [call.args[1] for call in self.bot.session.make_request.call_args_list]
        # O aviso ao artesão não tem botão: a tela do cliente é a última com teclado.
        screens = [m for m in sent if getattr(m, "reply_markup", None) is not None]
        assert screens, f"{data}: {[getattr(m, 'text', None) for m in sent]}"
        self.screen = screens[-1]
        assert "🏠 Menu Principal" in _labels(self.screen)
        return self.screen

    async def press(self, label: str):
        return await self(_data(self.screen, label))

    async def finish(self):
        await self.press("✅ Contratar")
        assert "Serviço Concluído" in (self.screen.text or self.screen.caption)


async def _materials(database, character_id, lines):
    async with database[1].begin() as session:
        session.add_all(
            MaterialStack(
                character_id=character_id, material_id=material, quantity=quantity, bound=False
            )
            for material, quantity in lines
        )


@pytest.mark.asyncio
async def test_maker_works_by_buttons(database):
    await _artisan(database, 872101, level=30, profession="blacksmith")
    client_id = await _seed(database, 872102, crowns=100_000)
    item_id = await _maker_piece(database, client_id, "w:clicks")
    async with database[1].begin() as session:
        item = await session.get(EquipmentItem, item_id)
        item.rarity = "Raro"
        item.payload = dict(item.payload) | {
            "rarity": "Raro",
            "secondaries": [{"attribute": "CRIT", "value": "1.00"}],
        }
    await _fragments(database, client_id, 50)
    recipe = canonical_recipe(SWORD)
    target = elevation_recipe(recipe.output_name, recipe.output_id, "Principal", 10, "Épico")
    await _materials(
        database, client_id, [(m.material_id, m.quantity) for m in elevation_materials(target, 10)]
    )
    service = CraftServiceService(database[1], "ocaso")
    walk = _Walk(service, 872102)
    for work in ("enhance", "reroll", "elevate"):
        offer = await service.create_work_offer(872101, f"work.{work}", 5, "blacksmith")
        await walk(f"svc:o:{pack(offer.offer_id)}")
        await walk.press("🔵")
        if work == "reroll":
            await walk.press("🎲 CRIT")
        await walk.finish()
    item = await _get(database, EquipmentItem, item_id)
    assert item.rarity == "Épico" and item.payload["enhancement"] == 1
    assert item.payload["reroll_count"] == 1


@pytest.mark.asyncio
async def test_artificer_and_alchemist_works_by_buttons(database):
    await _artisan(database, 872201, level=30)
    client_id = await _seed(database, 872202, crowns=100_000)
    item_id = await _item(database, client_id, "w:art", "Principal")
    await _rune(database, client_id, "Brasa", "1.10%")
    recipe = _enchant_recipe()
    from asterion.domain.professions import recipe_materials

    await _materials(
        database, client_id, [(m.material_id, m.quantity) for m in recipe_materials(recipe, 10)]
    )
    service = CraftServiceService(database[1], "ocaso")
    walk = _Walk(service, 872202)

    offer = await service.create_work_offer(872201, "work.rune_install", 5)
    await walk(f"svc:o:{pack(offer.offer_id)}")
    await walk.press("⚪")
    await walk(walk.screen.reply_markup.inline_keyboard[0][0].callback_data)
    await walk.finish()
    offer = await service.create_work_offer(872201, "work.rune_remove", 5)
    await walk(f"svc:o:{pack(offer.offer_id)}")
    await walk.press("⚪")
    await walk.finish()
    offer = await service.create_work_offer(872201, "work.enchant", 5)
    await walk(f"svc:o:{pack(offer.offer_id)}")
    await walk.press("⚪")
    await walk.press("📜 Criar e aplicar")
    await walk(walk.screen.reply_markup.inline_keyboard[0][0].callback_data)
    await walk.finish()
    assert (await _get(database, EquipmentItem, item_id)).payload["enchantment"]

    await _artisan(database, 872203, level=1, profession="alchemist")
    await _materials(database, client_id, [(TRANSMUTABLE[0][1], 30)])
    offer = await service.create_work_offer(872203, "work.transmute", 2)
    await walk(f"svc:o:{pack(offer.offer_id)}")
    await walk(walk.screen.reply_markup.inline_keyboard[0][0].callback_data)
    await walk(walk.screen.reply_markup.inline_keyboard[0][0].callback_data)
    await walk.press("5")
    await walk.finish()
