import re
from uuid import uuid4

from asterion.application.inventory import (
    InventoryEntry,
    InventoryView,
    consumable_inventory_entry,
)
from asterion.bot.inventory_ui import (
    render_inventory,
    upgrade_notice,
    vigor_potion_notice,
)
from asterion.domain.consumables import CONSUMABLE_CATALOG, grade_label
from asterion.domain.item_descriptions import MIXTURE_TEXTS
from asterion.domain.item_names import consumable_emoji


def _callbacks(screen):
    return [
        button.callback_data
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]


def test_protection_detail_matches_player_facing_source_without_floor():
    item_id = "consumable.protection.vde.ii"
    screen = render_inventory(
        InventoryView(
            "inventory_consumable_detail",
            uuid4(),
            used_slots=1,
            entries=(consumable_inventory_entry(item_id, 4),),
        )
    )
    assert "🕸️ <b>Preparado de Proteção Enredada</b>" in screen.text
    assert "✨ <b>Grau</b> · <code>II</code>" in screen.text
    assert "<i>" in screen.text
    assert "🏷️ <b>Tipo</b> · <code>Consumível</code>" in screen.text
    # v1.4: efeito e alvo vivem só na descrição, com o efeito em negrito.
    assert "<b>cria em você uma Barreira de 22% do seu HP Máximo por 2 turnos</b>" in screen.text
    assert "🔰 <b>Barreira</b>" not in screen.text and "🎯 <b>Alvo</b>" not in screen.text
    assert "📦 <b>Quantidade</b> · <code>4</code>" in screen.text
    assert "⚔️ <b>Uso</b> · <code>Combate</code>" in screen.text
    assert "📈 <b>Nível</b> · <code>11</code>" in screen.text
    assert "floor(" not in screen.text
    labels = [button.text for row in screen.keyboard.inline_keyboard for button in row]
    assert "✅ Usar" not in labels
    assert _callbacks(screen) == ["belt:root", "inventory:back", "menu:back"]


def test_all_seven_families_resolve_names_grades_and_context_in_details():
    expected_family_lines = {
        "healing": "Consumível · Cura",
        "purification": "Consumível · Purificação",
        "antidote": "Consumível · Antídoto",
        "vigor": "Consumível · Vigor",
        "protection": "Consumível · Proteção",
        "dispeller": "Consumível · Dissipador",
        "warding": "Consumível · Resguardo",
    }
    families = set()
    for item_id, item in CONSUMABLE_CATALOG.items():
        families.add(item.family.value)
        screen = render_inventory(
            InventoryView(
                "inventory_consumable_detail",
                uuid4(),
                used_slots=1,
                entries=(consumable_inventory_entry(item_id, 2),),
            )
        )
        shown = item.name.split(" (")[0] if item.family.value == "vigor_upgrade" else item.name
        assert f"{consumable_emoji(item.name)} <b>{shown}</b>" in screen.text
        assert f"✨ <b>Grau</b> · <code>{grade_label(item.grade)}</code>" in screen.text
        assert "🏷️ <b>Tipo</b> · <code>Consumível</code>" in screen.text
        assert "<b>Alvo</b>" not in screen.text and "☣️" not in screen.text
        assert "{" not in screen.text
        assert "📦 <b>Quantidade</b> · <code>2</code>" in screen.text
        assert "consumable." not in screen.text
        # Poção e melhorias mostram Usar sempre: o pop-up explica quando não dá.
        assert any(
            button.text == "✅ Usar"
            for row in screen.keyboard.inline_keyboard
            for button in row
        ) is (item.family.value in ("vigor", "belt_upgrade", "vigor_upgrade"))
    assert families == set(expected_family_lines) | set(MIXTURE_TEXTS) | {"elixir"}


def test_vigor_detail_keeps_use_button_so_the_popup_can_explain():
    entry = consumable_inventory_entry("consumable.vigor.tdo.i", 1)
    usable = render_inventory(
        InventoryView(
            "inventory_consumable_detail",
            uuid4(),
            used_slots=1,
            entries=(entry,),
            vigor=60,
            vigor_usable=True,
        )
    )
    assert "🥤 <b>Poção de Vigor</b>" in usable.text
    assert "<b>recupera 25% do seu Vigor máximo</b>" in usable.text
    assert "🌙 <b>Uso</b> · <code>Fora de Combate</code>" in usable.text
    assert [button.text for row in usable.keyboard.inline_keyboard for button in row] == [
        "✅ Usar",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]
    assert _callbacks(usable)[0] == "consumable:vigor:consumable.vigor.tdo.i"

    unavailable = render_inventory(
        InventoryView(
            "inventory_consumable_detail",
            uuid4(),
            used_slots=1,
            entries=(entry,),
            vigor=90,
            vigor_usable=False,
            use_problem="limit",
        )
    )
    assert [button.text for row in unavailable.keyboard.inline_keyboard for button in row] == [
        "✅ Usar",
        "↩️ Retornar",
        "🏠 Menu Principal",
    ]


def test_use_popups_say_what_happened():
    assert vigor_potion_notice(65, "", 100) == "⚡ Vigor recuperado (65/100)."
    assert vigor_potion_notice(None, "full", 100) == "❌ Seu Vigor já está cheio."
    for problem in ("level", "busy", "limit"):
        assert vigor_potion_notice(None, problem, 100).startswith("❌ ")
    assert upgrade_notice("consumable.odre.2", "used").startswith("🏺 ")
    for result in ("done", "order", "level", "busy", "unavailable"):
        assert upgrade_notice("consumable.belt.4", result).startswith("❌ ")


def _warehouse_entries(count, **overrides):
    from asterion.application.warehouse import WarehouseEntry

    values = {
        "kind": "equipment",
        "title": "X" * 120,
        "bound": True,
        "rarity": "Mítico",
        "slot": "main_hand",
        "item_level": 60,
        "source_key": "test:warehouse",
        "payload": {"enhancement": 15, "favorite": True, "locked": True, "runes": [1, 2, 3]},
    }
    values.update(overrides)
    return tuple(WarehouseEntry(id=str(uuid4()), **values) for _ in range(count))


def test_empty_warehouse_source_list_keeps_the_requested_title():
    from asterion.application.warehouse import WarehouseView
    from asterion.bot.warehouse_ui import render_warehouse

    for kind, title in (
        ("equipment", "Equipamentos"),
        ("material", "Materiais"),
        ("consumable", "Consumíveis"),
        ("rune", "Runas"),
    ):
        screen = render_warehouse(
            WarehouseView(
                "warehouse_inventory_sources",
                uuid4(),
                True,
                "Refúgio do Ocaso",
                0,
                0,
                item_kind=kind,
            )
        )
        assert f"🗄️ <b>{title} disponíveis para guardar</b>" in screen.text


def _quantity_view(quantity, kind="consumable", direction="withdraw"):
    from asterion.application.warehouse import WarehouseView

    return WarehouseView(
        "warehouse_quantity",
        uuid4(),
        True,
        "Refúgio do Ocaso",
        1,
        1,
        direction=direction,
        item_kind=kind,
        title="Poção",
        quantity=quantity,
        source_id=uuid4(),
    )


def _button_texts(screen):
    return [button.text for row in screen.keyboard.inline_keyboard for button in row]


def test_quantity_screen_offers_only_steps_that_make_sense():
    from asterion.bot.warehouse_ui import render_warehouse_quantity

    small = render_warehouse_quantity(_quantity_view(5), 5)
    assert _button_texts(small) == ["−1", "Continuar", "← Armazém"]

    middle = render_warehouse_quantity(_quantity_view(999, "material", "deposit"), 500)
    assert {"−100", "−10", "−1", "+1", "+10", "+100", "Tudo", "Continuar"} <= set(
        _button_texts(middle)
    )

    lowest = render_warehouse_quantity(_quantity_view(50), 1)
    assert not any(text.startswith("−") for text in _button_texts(lowest))
    assert "+100" not in _button_texts(lowest)


def test_quantity_screen_clamps_stale_amounts():
    from asterion.bot.warehouse_ui import render_warehouse_quantity

    view = _quantity_view(5)
    assert "<b>Quantidade</b> · <code>5</code>" in render_warehouse_quantity(view, 99).text
    assert "<b>Quantidade</b> · <code>1</code>" in render_warehouse_quantity(view, 0).text


def test_quantity_callbacks_fit_telegram_and_round_trip():
    from asterion.bot.warehouse_ui import parse_quantity_callback, render_warehouse_quantity

    view = _quantity_view(999_999, "consumable", "withdraw")
    screen = render_warehouse_quantity(view, 500_000)
    for callback in _callbacks(screen):
        assert len(callback.encode()) <= 64
    token = next(item for item in _callbacks(screen) if item.startswith("warehouse:go:"))
    assert parse_quantity_callback(token) == ("withdraw", "consumable", view.source_id, 500_000)


def test_quantity_callback_rejects_malformed_data():
    import pytest

    from asterion.bot.warehouse_ui import parse_quantity_callback

    for data in (
        "warehouse:go:d:m",
        "warehouse:go:x:m:" + "0" * 32 + ":1",
        "warehouse:go:d:equipment:" + "0" * 32 + ":1",
        "warehouse:go:d:m:nao-e-uuid:1",
        "warehouse:go:d:m:" + "0" * 32 + ":muitos",
    ):
        with pytest.raises(ValueError):
            parse_quantity_callback(data)


def test_delivery_origins_use_the_five_official_categories():
    from asterion.application.inventory import origin_label

    expected = {
        "activity:6f1c:equipment": "Loot",
        "explore:6f1c:material:1": "Loot",
        "dungeon:6f1c:7a2b:rune": "Loot",
        "dungeon.tdo.cripta_ocaso.run.6f1c:material:x": "Loot",
        "craft:6f1c:equipment": "Crafting",
        "market:return:6f1c": "Mercado",
        "service:repair:6f1c": "Serviço",
        "mission:P18:choice": "Recompensa",
        "P30:equipment:1": "Recompensa",
        "pvpvd:6f1c:7a2b:m": "Recompensa",
        "bestiary.first_victory:cao": "Recompensa",
        "": "Recompensa",
    }
    assert {key: origin_label(key) for key in expected} == expected


def test_pending_claim_preview_shows_the_category_not_the_internal_key():
    from asterion.application.warehouse import WarehouseView
    from asterion.bot.warehouse_ui import render_warehouse

    screen = render_warehouse(
        WarehouseView(
            "warehouse_operation",
            uuid4(),
            True,
            None,
            1,
            0,
            operation_id=uuid4(),
            direction="claim_pending",
            item_kind="equipment",
            title="Lâmina",
            quantity=1,
            status="preview",
            origin="craft:6f1c:equipment",
        )
    )
    assert "Origem · Crafting" in screen.text
    assert "craft:6f1c" not in screen.text


def _longest_equipment(count):
    return tuple(
        InventoryEntry(
            kind="equipment",
            key=str(uuid4()),
            title="X" * 120,
            rarity="Mítico",
            slot="main_hand",
            item_level=60,
            bound=True,
            payload={"enhancement": 15, "favorite": True, "locked": True, "runes": [1, 2, 3]},
        )
        for _ in range(count)
    )


def _category_view(category, entries):
    return InventoryView(
        kind="inventory_category",
        character_id=uuid4(),
        used_slots=len(entries),
        category=category,
        entries=entries,
    )




# ---------------------------------------------------------------------------
# UI aprovada: Inventário, Entregas Pendentes e Armazém.
# ---------------------------------------------------------------------------
import pytest  # noqa: E402

from asterion.bot.ui_format import numeric_row_sizes  # noqa: E402


def _rows(screen):
    return [[button.text for button in row] for row in screen.keyboard.inline_keyboard]


def _numbered(screen):
    return [row for row in _rows(screen) if row and row[0].endswith("️⃣")]


@pytest.mark.parametrize(
    ("count", "expected"),
    [(1, [1]), (2, [2]), (3, [3]), (4, [2, 2]), (5, [3, 2]), (6, [3, 3]), (7, [3, 2, 2])],
)
def test_numeric_buttons_adapt_to_the_item_count(count, expected):
    assert numeric_row_sizes(count) == expected


def _materials(count):
    return tuple(
        InventoryEntry(
            kind="material",
            key="material.tdo.ferro_de_fuligem",
            title="Ferro de Fuligem",
            quantity=7,
            payload={"warehouse_source_id": str(uuid4())},
        )
        for _ in range(count)
    )


@pytest.mark.parametrize("count", [1, 2, 4, 6])
def test_inventory_item_buttons_are_one_per_row_with_the_item_name(count):
    screen = render_inventory(_category_view("all", _materials(count)))
    assert _rows(screen)[:count] == [["🧲 Ferro de Fuligem"]] * count
    assert "#" not in screen.text


def test_inventory_opens_on_the_listing_with_filters_and_approved_layout():
    entries = (
        InventoryEntry(
            kind="consumable", key="consumable.cura.i", title="Poção de Vida", quantity=4,
            grade=1, payload={"family": "healing"},
        ),
        InventoryEntry(
            kind="material", key="material.tdo.ferro_de_fuligem", title="Ferro de Fuligem",
            quantity=7, payload={"warehouse_source_id": str(uuid4())},
        ),
        InventoryEntry(
            kind="rune", key=str(uuid4()), title="Runa Cinérea", quantity=2, rarity="Comum",
            grade=1, payload={"warehouse_source_id": str(uuid4())},
        ),
    )
    view = InventoryView(
        "inventory_category", uuid4(), used_slots=8, category="all", entries=entries
    )
    screen = render_inventory(view)
    assert screen.text.startswith(
        "<b>💼 Inventário</b>\n\n<i>Tudo o que você leva pela estrada ocupa um espaço"
    )
    assert "🔎 <b>Filtro</b> · <code>Todos</code>" in screen.text
    assert "🗳️ <b>Espaço</b> · <code>8/60</code>" in screen.text
    assert "Página" not in screen.text
    assert (
        "🧪 <b>Poção de Vida</b>\n"
        "✨ <b>Grau</b> · <code>I</code>\n"
        "📦 <b>Quantidade</b> · <code>4</code>\n"
        "🏷️ <b>Tipo</b> · <code>Consumível</code>\n\n"
        "🧲 <b>Ferro de Fuligem</b>\n"
        "🌘 <code>Terras do Ocaso</code>\n"
        "📦 <b>Quantidade</b> · <code>7</code>\n"
        "🏷️ <b>Tipo</b> · <code>Material</code>\n\n"
        "⚪️ <b>Runa Cinérea</b>\n"
        "📦 <b>Quantidade</b> · <code>2</code>\n"
        "🏷️ <b>Tipo</b> · <code>Runa</code>"
    ) in screen.text
    assert "4 un." not in screen.text and "[×" not in screen.text
    # Itens um por linha; o filtro ativo (Todos) não tem botão; demais em duas colunas.
    assert _rows(screen) == [
        ["🧪 Poção de Vida"],
        ["🧲 Ferro de Fuligem"],
        ["⚪️ Runa Cinérea"],
        ["🛡️ Equipamentos", "🧪 Consumíveis"],
        ["🧱 Materiais", "🔷 Runas"],
        ["✨ Encantamentos", "📖 Receitas"],
        ["👝 Cinto de Frascos"],
        ["📦 Entregas", "🗄️ Armazém"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    callbacks = _callbacks(screen)
    assert "inventory:noop" not in callbacks
    assert "inventory:category:all" not in callbacks
    for expected in (
        "inventory:category:equipment",
        "inventory:category:consumables",
        "inventory:category:materials",
        "inventory:category:runes",
        "inventory:category:enchantments",
        "inventory:category:recipes",
        "pending:root",
        "warehouse:root",
    ):
        assert expected in callbacks
    assert callbacks[-2:] == ["character:root", "menu:back"]


def test_inventory_consumable_line_shows_catalog_effect_and_stable_ids():
    entries = tuple(
        consumable_inventory_entry(item_id, index)
        for index, item_id in enumerate(list(CONSUMABLE_CATALOG)[:6], start=1)
    )
    screen = render_inventory(_category_view("consumables", entries))
    assert "❤️‍🩹 <b>Poção de Cura</b>\n" in screen.text
    assert "📦 <b>Quantidade</b> · <code>1</code>" in screen.text
    callbacks = _callbacks(screen)
    for entry in entries:
        assert f"inventory:consumable:{entry.key}" in callbacks
    assert all(len(value.encode("utf-8")) <= 64 for value in callbacks)


def test_unknown_legacy_consumable_does_not_break_inventory_renderer():
    screen = render_inventory(
        _category_view(
            "consumables",
            (InventoryEntry(kind="consumable", key="legacy.unknown", title="legacy.unknown", quantity=2),),  # noqa: E501
        )
    )
    assert "🧪 <b>legacy.unknown</b>\n📦 <b>Quantidade</b> · <code>2</code>" in screen.text


def test_inventory_paginates_seven_items_per_page_with_nav_above_return():
    view = _category_view("all", _materials(24))
    first = render_inventory(view)
    assert "📄 <b>Página</b> · <code>1/4</code>" in first.text
    assert _rows(first)[-3:] == [["▶️ Próxima"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    middle = render_inventory(view, 1)
    assert _rows(middle)[-3:] == [
        ["◀️ Anterior", "▶️ Próxima"],
        ["↩️ Retornar"],
        ["🏠 Menu Principal"],
    ]
    assert "inventory:category:all:0" in _callbacks(middle)
    assert "inventory:category:all:2" in _callbacks(middle)
    last = render_inventory(view, 3)
    assert _rows(last)[-3:] == [["◀️ Anterior"], ["↩️ Retornar"], ["🏠 Menu Principal"]]
    assert len(_rows(last)) == 3 + 5 + 3  # 3 itens restantes, 5 filas de filtros, navegação, retorno e menu  # noqa: E501
    assert render_inventory(view, 99).text == last.text
    assert all(len(render_inventory(view, page).text) <= 4096 for page in range(4))
    # Legenda de foto: até 1024 caracteres visíveis, senão a aparência do personagem some.
    assert all(
        len(re.sub(r"<[^>]+>", "", render_inventory(view, page).text)) <= 1024
        for page in range(4)
    )


def test_inventory_numeric_buttons_open_each_item_detail():
    item = uuid4()
    entries = (
        InventoryEntry(kind="equipment", key=str(item), title="Adaga", rarity="Comum", slot="main_hand"),  # noqa: E501
        *_materials(1),
        InventoryEntry(
            kind="rune", key="r", title="Runa Cinérea", quantity=1,
            payload={"warehouse_source_id": str(uuid4())},
        ),
    )
    callbacks = _callbacks(render_inventory(_category_view("all", entries)))
    assert callbacks[0] == f"eq:v:{item.hex}"
    assert callbacks[1].startswith("inventory:material:")
    assert callbacks[2].startswith("inventory:rune:")


def test_equipment_shows_name_without_zero_enhancement_and_with_real_enhancement():
    plain = InventoryEntry(
        kind="equipment", key=str(uuid4()), title="Adaga", rarity="Comum", slot="main_hand",
        payload={"enhancement": 0},
    )
    refined = InventoryEntry(
        kind="equipment", key=str(uuid4()), title="Espada Curta", rarity="Raro", slot="main_hand",
        payload={"enhancement": 1},
    )
    screen = render_inventory(_category_view("equipment", (plain, refined)))
    assert "⚪️ <b>Adaga</b>" in screen.text and "+0" not in screen.text
    assert "🔵 <b>Espada Curta +1</b>" in screen.text


def _pending_view(entries, pending_count=None, blocked=0):
    return InventoryView(
        "pending_root", uuid4(), used_slots=60, entries=entries,
        pending_count=len(entries) if pending_count is None else pending_count,
        blocked_delivery_count=blocked,
    )


def test_pending_deliveries_use_the_approved_layout_and_claim_buttons():
    entries = (
        InventoryEntry(kind="material", key="pending-1", title="Ferro de Fuligem", quantity=7,
                       payload={"material_id": "material.tdo.ferro_de_fuligem"}),
        InventoryEntry(kind="consumable", key="pending-2", title="Poção de Cura", quantity=4,
                       payload={"consumable_id": next(iter(CONSUMABLE_CATALOG))}),
    )
    screen = render_inventory(_pending_view(entries))
    assert screen.text.startswith("<b>📦 Entregas Pendentes</b>\n\n<i>Itens recebidos")
    assert "🗳️ <b>Espaço</b> · <code>2/20</code>" in screen.text
    assert "Página" not in screen.text
    assert "🧲 <b>Ferro de Fuligem</b>\n🌘 <code>Terras do Ocaso</code>\n📦 <b>Quantidade</b> · <code>7</code>" in screen.text  # noqa: E501
    assert "#1" not in screen.text and "Origem" not in screen.text and "⚠️" not in screen.text
    assert _rows(screen) == [["🧲 Ferro de Fuligem"], ["❤️‍🩹 Poção de Cura"], ["↩️ Retornar"]]
    assert _callbacks(screen) == ["pending:claim:pending1", "pending:claim:pending2", "inventory:root"]  # noqa: E501


def test_pending_buttons_show_item_names_without_numbers():
    entries = tuple(
        InventoryEntry(kind="material", key=f"pending-{n}", title="Ferro", quantity=1)
        for n in range(3)
    )
    screen = render_inventory(_pending_view(entries))
    assert [len(row) for row in _rows(screen)[:3]] == [1, 1, 1]
    assert not any("️⃣" in text for row in _rows(screen) for text in row)


def test_pending_paginates_and_keeps_capacity():
    entries = tuple(
        InventoryEntry(kind="material", key=f"pending-{n}", title="Ferro", quantity=1)
        for n in range(20)
    )
    view = _pending_view(entries)
    first = render_inventory(view)
    assert "<code>20/20</code>" in first.text
    assert "📄 <b>Página</b> · <code>1/4</code>" in first.text
    assert "pending:root:1" in _callbacks(first)
    assert _rows(first)[-2:] == [["▶️ Próxima"], ["↩️ Retornar"]]


def test_blocked_deliveries_stay_visible_and_only_expose_retry():
    entries = (
        InventoryEntry(
            kind="blocked_delivery", key="blocked-1", title="Guarda da Câmara", rarity="Épico",
            slot="main_hand", item_level=30, bound=True,
            payload={"delivery_kind": "equipment", "enhancement": 2, "origin": "mission:P18:choice"},  # noqa: E501
        ),
    )
    screen = render_inventory(_pending_view(entries, pending_count=20, blocked=1))
    assert "⚠️ <b>Entregas aguardando espaço</b> · <code>1</code>" in screen.text
    assert "⚠️ 🟣 <b>Guarda da Câmara +2</b>" in screen.text
    assert "mission:P18:choice" not in screen.text
    assert _callbacks(screen) == ["pending:retry", "inventory:root"]


def _warehouse_view(entries, kind="warehouse_root", **extra):
    from asterion.application.warehouse import WarehouseView

    return WarehouseView(kind, uuid4(), True, "Refúgio do Ocaso", 8, len(entries), tuple(entries), **extra)  # noqa: E501


def test_warehouse_uses_the_approved_layout_and_withdraw_buttons():
    from asterion.application.warehouse import WarehouseEntry
    from asterion.bot.warehouse_ui import render_warehouse

    entries = [
        WarehouseEntry(id=str(uuid4()), kind="material", title="Ferro de Fuligem", quantity=7,
                       payload={"material_id": "material.tdo.ferro_de_fuligem"}),
        WarehouseEntry(id=str(uuid4()), kind="rune", title="Runa Cinérea", quantity=2,
                       rarity="Comum", grade=1),
    ]
    screen = render_warehouse(_warehouse_view(entries))
    assert screen.text.startswith("<b>🗄️ Armazém</b>\n\n<i>Itens armazenados permanecem")
    assert "🗳️ <b>Espaço</b> · <code>2/100</code>" in screen.text
    assert "Página" not in screen.text
    assert "🧲 <b>Ferro de Fuligem</b>\n🌘 <code>Terras do Ocaso</code>\n📦 <b>Quantidade</b> · <code>7</code>" in screen.text  # noqa: E501
    assert "⚪️ <b>Runa Cinérea</b>\n📦 <b>Quantidade</b> · <code>2</code>" in screen.text
    assert "#1" not in screen.text and "#2" not in screen.text
    assert "Braseiro" not in screen.text
    callbacks = _callbacks(screen)
    assert callbacks[0].startswith("warehouse:withdraw:material:")
    assert callbacks[1].startswith("warehouse:withdraw:rune:")
    assert "warehouse:store" in callbacks and callbacks[-1] == "inventory:root"


def test_warehouse_paginates_every_item_with_nav_above_return():
    from asterion.bot.warehouse_ui import render_warehouse

    view = _warehouse_view(_warehouse_entries(100))
    withdraw = []
    for page in range(17):
        screen = render_warehouse(view, page)
        assert len(screen.text) <= 4096
        assert f"📄 <b>Página</b> · <code>{page + 1}/17</code>" in screen.text
        withdraw.extend(c for c in _callbacks(screen) if c.startswith("warehouse:withdraw:"))
    assert len(set(withdraw)) == 100
    first, second, last = (render_warehouse(view, page) for page in (0, 1, 16))
    assert "warehouse:page:1" in _callbacks(first)
    assert {"warehouse:page:0", "warehouse:page:2"} <= set(_callbacks(second))
    assert "warehouse:page:17" not in _callbacks(last)
    assert _rows(second)[-2:] == [["◀️ Anterior", "▶️ Próxima"], ["↩️ Retornar"]]
    assert render_warehouse(view, 99).text == last.text


def test_warehouse_sources_keep_deposit_buttons_and_explain_unavailable_items():
    from asterion.bot.warehouse_ui import render_warehouse, render_warehouse_store_menu

    entries = _warehouse_entries(59) + _warehouse_entries(1, eligible=False, reason="EQUIPPED")
    view = _warehouse_view(entries, "warehouse_inventory_sources", item_kind="equipment")
    first, last = render_warehouse(view), render_warehouse(view, 9)
    assert "warehouse:inventory:equipment:1" in _callbacks(first)
    assert any(c.startswith("warehouse:deposit:equipment:") for c in _callbacks(first))
    assert "Equipado" in last.text and "EQUIPPED" not in last.text
    assert _callbacks(last)[5] == "warehouse:inventory:equipment"  # item indisponível não deposita
    assert _callbacks(last)[-1] == "warehouse:store"
    menu = render_warehouse_store_menu()
    assert {"warehouse:inventory:equipment", "warehouse:inventory:consumable",
            "warehouse:inventory:material", "warehouse:inventory:rune"} <= set(_callbacks(menu))


def test_every_consumable_has_its_own_emoji():
    # Misturas, óleos, arremessáveis e melhorias têm um emoji por tipo, igual em toda Região.
    kinds = {}
    for item in CONSUMABLE_CATALOG.values():
        new = item.family.value in MIXTURE_TEXTS or item.family.value == "elixir"
        kind = (item.family, item.dot_kind) if new else item.id
        kinds.setdefault(kind, set()).add(consumable_emoji(item.name))
    assert all(len(found) == 1 for found in kinds.values())
    assert len({min(found) for found in kinds.values()}) == len(kinds)
