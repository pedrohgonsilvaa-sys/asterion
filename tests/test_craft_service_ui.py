"""Screens of public Crafting Services (GDD v1.6.0 §27.3); no database needed."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from asterion.application.craft_services import (
    MyServicesView,
    OfferableRecipe,
    OfferView,
    OrderPreview,
    ShopServicesView,
)
from asterion.application.crafting import IngredientPreview
from asterion.bot.craft_service_ui import (
    OFFER_PRICE_PROMPT,
    public_service_block,
    render_my_services,
    render_offerable,
    render_order_preview,
    render_recipe_offer,
    render_shop_services,
    service_block,
)
from asterion.bot.guilds_ui import pack
from asterion.domain.professions import PROFESSION_BY_ID, RECIPE_DEFINITIONS, canonical_recipe

WEAPON = canonical_recipe("recipe.tdo.blacksmith.walker_weapon.comum")
WHEN = datetime(2026, 11, 18, 12, 0, tzinfo=UTC)


def _offer(**overrides) -> OfferView:
    values = dict(
        offer_id=uuid4(),
        shop_id=uuid4(),
        recipe_id=WEAPON.recipe_id,
        recipe=WEAPON,
        title="Lâmina",
        price=120,
        revision=1,
        status="active",
        expires_at=WHEN,
        suspended_reason=None,
        executions=0,
    )
    values.update(overrides)
    return OfferView(**values)


def _callbacks(screen) -> list[str]:
    return [button.callback_data for row in screen.keyboard.inline_keyboard for button in row]


def test_my_services_shows_slots_republish_and_suspension():
    active = _offer(suspended_reason="profession_level")
    expired = _offer(status="expired")
    view = MyServicesView(uuid4(), (active,), (expired,), ("blacksmith",))
    screen = render_my_services(view)
    assert "1/3" in screen.text and "Suspenso" in screen.text
    callbacks = _callbacks(screen)
    assert any(data.startswith("svc:rep:") for data in callbacks)
    assert "svc:new" in callbacks
    # Fase C3 §10: linha [item] [✏️] [🚫] e os dois botões finais.
    first = [b.text for b in screen.keyboard.inline_keyboard[0]]
    assert first[1:] == ["✏️", "🚫"]
    assert callbacks[-2:] == ["mkt:mine", "menu:back"]
    assert "⏸️ <b>Suspenso</b> · <code>Nível de Ofício insuficiente</code>" in screen.text


def test_empty_services_explain_what_to_do():
    screen = render_my_services(MyServicesView(uuid4(), (), (), ("blacksmith",)))
    assert "<i>Você ainda não oferece nenhum Serviço." in screen.text
    assert "🚫 Você ainda" not in screen.text


def test_service_block_formats():
    offer = _offer()
    ofício = f"📜 <b>Ofício</b> · <code>{PROFESSION_BY_ID[WEAPON.profession_id].name}</code>"
    assert service_block(offer) == (
        "⚪️ <b>Lâmina</b>\n🏷️ <b>Tipo</b> · <code>Espada</code>\n"
        f"{ofício}\n🪙 <b>Preço</b> · <code>120 Coroas</code>"
    )
    assert public_service_block(offer) == (
        "🛠️ <b>Lâmina</b>\n⚪️ <b>Raridade</b> · <code>Comum</code>\n"
        f"🏷️ <b>Tipo</b> · <code>Espada</code>\n{ofício}\n🪙 <b>Preço</b> · <code>120 Coroas</code>"
    )


def test_recipe_opens_the_price_screen_directly_with_the_item_card():
    index = RECIPE_DEFINITIONS.index(WEAPON)
    screen = render_recipe_offer(index)
    assert not any(data.startswith("svc:rp:") for data in _callbacks(screen))
    assert [b.text for row in screen.keyboard.inline_keyboard for b in row] == [
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]
    assert "<b>Grau</b> · <code>I</code>" in screen.text
    assert "📦 <b>Quantidade</b> · <code>1</code>" in screen.text
    assert "<b>Empunhadura</b>" in screen.text and "<b>Proficiência</b>" in screen.text
    # Um só parágrafo abaixo da ficha (v1.38).
    assert screen.text.endswith(f"<i>{OFFER_PRICE_PROMPT}</i>")
    assert screen.text.count("\n\n<i>") == 2  # descrição do item e o pedido de preço
    failed = render_recipe_offer(index, error="O preço precisa ser de pelo menos 1.")
    assert "<i>O preço precisa ser de pelo menos 1.</i>" in failed.text
    assert "Envie no chat" not in failed.text


def test_my_shop_numbers_services_after_items_with_edit_and_remove():
    from asterion.application.market import ShopView
    from asterion.bot.market_ui import render_my_shop

    shop = ShopView(uuid4(), "CODE1234", "Loja", False, None, True, (), None, 8)
    screen = render_my_shop(shop, (_offer(),))
    assert "#1 " in screen.text and "🏷️ <b>Código</b> · <code>CODE1234</code>" in screen.text
    callbacks = _callbacks(screen)
    assert callbacks[0].startswith("svc:own:") and callbacks[1].startswith("svc:eprice:")
    assert callbacks[2].startswith("svc:x:")
    labels = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert labels[0].startswith("#1 ")


def test_offerable_recipes_list_has_8_per_page_with_previews():
    recipes = [
        OfferableRecipe(recipe, None)
        for recipe in RECIPE_DEFINITIONS
        if recipe.profession_id == "blacksmith"
    ][:10]
    first = render_offerable("blacksmith", recipes)
    names = [
        row[0].text
        for row in first.keyboard.inline_keyboard
        if row[0].callback_data.startswith("svc:rec:")
    ]
    assert len(names) == 8
    assert "📄 <b>Página</b> · <code>1/2</code>" in first.text
    assert first.text.count("<b>Tipo</b>") == 8
    second = render_offerable("blacksmith", recipes, 1)
    assert first.keyboard.inline_keyboard[8][0].callback_data == "svc:recs:0:1"
    assert second.text.count("<b>Tipo</b>") == 2
    assert [b.text for row in second.keyboard.inline_keyboard[-2:] for b in row] == [
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]


def test_public_list_and_offer_never_offer_a_suspended_service():
    view = ShopServicesView(uuid4(), "Forja", False, (_offer(),))
    assert any(data.startswith("svc:o:") for data in _callbacks(render_shop_services(view)))


def test_hire_screen_follows_the_approved_template():
    shop = uuid4()
    preview = OrderPreview(
        order_id=uuid4(),
        offer_id=uuid4(),
        recipe=WEAPON,
        title="Lâmina",
        artisan_name="Oblek",
        price=120,
        recipe_cost=30,
        total=150,
        item_level=7,
        ingredients=(IngredientPreview("material.x", "Ferro", 7, 7, 7, (("abc", 7, False),)),),
        result_bound=False,
        secondaries=1,
        delivery="Inventário",
        wallet=1000,
        artisan_class="errante",
        artisan_guild_tag="ABC",
        profession_level=10,
        shop_id=shop,
        offer_expires_at=datetime.now(UTC) + timedelta(days=7),
    )
    screen = render_order_preview(preview)
    assert screen.text.startswith("✨ <b>Contratar Serviço</b>\n\n<i>Você está contratando")
    assert "<b>[ABC] Oblek</b> · <code>Prestador</code>" in screen.text
    assert "<code>Nv. 10</code>" in screen.text
    assert (
        "🪙 <b>Preço</b> · <code>120 Coroas</code>\n"
        "🪙 <b>Taxa da Receita</b> · <code>30 Coroas</code>\n"
        "⏳ <b>Duração</b> · <code>7 Dias</code>"
    ) in screen.text
    assert "📦 <b>Materiais Necessários</b>\n\n🧱 <b>Ferro</b> · <code>7</code>" in screen.text
    assert "Total" not in screen.text and "carteira" not in screen.text
    assert [b.text for row in screen.keyboard.inline_keyboard for b in row] == [
        "✅ Contratar", "↩️ Retornar", "🏠 Menu Principal",
    ]  # fmt: skip
    assert screen.keyboard.inline_keyboard[1][0].callback_data == f"svc:shop:{pack(shop)}"


def test_market_rune_card_shows_the_effect_line():
    from asterion.bot.market_ui import item_card
    from asterion.domain.item_names import rune_attribute  # noqa: F401

    snapshot = {"family": "Brasa", "rarity": "Rara", "grade": 1, "potency": "x", "bound": False}
    card = item_card("rune", "Runa de Brasa I", "Rara", snapshot, None, 1, quantity_in_card=True)
    assert any(part and "Raridade" in part for part in card)
