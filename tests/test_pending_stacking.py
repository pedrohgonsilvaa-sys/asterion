"""Entregas pendentes iguais empilham numa linha (pedido do Pedro, 19/12)."""

from types import SimpleNamespace
from uuid import uuid4

from asterion.application.inventory import pending_group_key, stack_pending_entries


def _row(kind, payload, quantity=1, source="combat:1"):
    return SimpleNamespace(
        id=uuid4(), kind=kind, payload=payload, quantity=quantity, source_key=source
    )


def test_identical_materials_from_different_battles_stack_into_one_entry():
    rows = [
        _row("material", {"material_id": "material.tdo.couro_escoriado", "origin": "a"}, 1, "a"),
        _row("material", {"material_id": "material.tdo.couro_escoriado", "origin": "b"}, 1, "b"),
        _row("material", {"material_id": "material.tdo.couro_escoriado", "origin": "c"}, 2, "c"),
    ]
    (entry,) = stack_pending_entries(rows)
    assert entry.quantity == 4
    assert entry.payload["group_rows"] == 3
    assert entry.key == str(rows[0].id)


def test_different_items_and_equipment_stay_on_their_own_lines():
    rows = [
        _row("material", {"material_id": "material.tdo.couro_escoriado"}),
        _row("material", {"material_id": "material.tdo.ferro_de_fuligem"}),
        _row("equipment", {"item_instance_id": str(uuid4()), "item_name": "Adaga"}),
        _row("equipment", {"item_instance_id": str(uuid4()), "item_name": "Adaga"}),
    ]
    entries = stack_pending_entries(rows)
    assert len(entries) == 4
    assert all(entry.payload["group_rows"] == 1 for entry in entries)


def test_group_key_ignores_origin_but_not_material():
    a = _row("material", {"material_id": "m1", "origin": "x"})
    b = _row("material", {"material_id": "m1", "origin": "y"})
    c = _row("material", {"material_id": "m2", "origin": "x"})
    assert pending_group_key(a) == pending_group_key(b)
    assert pending_group_key(a) != pending_group_key(c)
