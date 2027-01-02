"""Drop da Poção e do Odre de Vigor (autor, 2027-01-02)."""

from sqlalchemy import select

from asterion.application.vigor_drops import drop_vigor_items, vigor_drop_title
from asterion.domain.consumables import VIGOR_DROP_PERMILLE, definition, vigor_potion_id
from asterion.infrastructure.db.models import Character, ConsumableStack
from tests.test_road_integration import _seed_road


def test_odre_is_always_rarer_than_potion():
    for potion, odre in VIGOR_DROP_PERMILLE.values():
        assert 0 < odre < potion <= 1000
    assert [definition(vigor_potion_id(grade)).grade for grade in range(1, 7)] == [*range(1, 7)]


async def _drop(database, actor, source, seeds):
    found = []
    async with database[1].begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        for seed in seeds:
            found += await drop_vigor_items(
                session, character, source, 1, seed, False, f"test:{seed}"
            )
    return found


async def test_potion_repeats_and_held_odre_does_not_drop_again(database):
    actor = 770901
    await _seed_road(database, actor=actor)
    found = await _drop(database, actor, "dungeon", [f"s{n}" for n in range(200)])
    ids = [item_id for kind, item_id in found if kind == "consumable"]
    assert ids.count("consumable.vigor.tdo.i") > 40
    assert ids.count("consumable.odre.2") == 1
    assert not [kind for kind, _ in found if kind == "unlock"]


async def test_events_also_drop_both_recipes_and_road_does_not(database):
    actor = 770902
    await _seed_road(database, actor=actor)
    async with database[1].begin() as session:
        character = await session.scalar(select(Character).where(Character.telegram_id == actor))
        session.add(
            ConsumableStack(character_id=character.id, consumable_id="consumable.odre.2", quantity=1
            )
        )
    found = await _drop(database, actor, "flagelo", [f"e{n}" for n in range(300)])
    names = {vigor_drop_title(kind, item_id) for kind, item_id in found}
    assert "Poção de Vigor" in names
    assert len([name for name in names if "Receita" in name]) == 2
    assert ("consumable", "consumable.odre.2") not in found
