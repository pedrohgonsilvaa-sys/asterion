from decimal import Decimal

from sqlalchemy import select

from asterion.application.road import (
    ALTOS_REGION_LABEL,
    BRAZIER_DETAILS,
    BRAZIER_FOR_LOCATION,
    CONFINS_REGION_LABEL,
    NARETH_REGION,
    REFUGE,
    REGION,
    VARZEAS_REGION,
    VDE_REGION,
    RoadService,
    RoadView,
)
from asterion.bot.road_ui import render_current_local
from asterion.domain.road import LOCATION_LEVEL_BANDS
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    WorldState,
)

REGION_LEVEL = {
    REGION: 1,
    VDE_REGION: 11,
    NARETH_REGION: 21,
    VARZEAS_REGION: 31,
    ALTOS_REGION_LABEL: 41,
    CONFINS_REGION_LABEL: 51,
}
REGION_GATE_QUEST = {
    REGION: "P1",
    VDE_REGION: "P7",
    NARETH_REGION: "P12",
    VARZEAS_REGION: "P18",
    ALTOS_REGION_LABEL: "P24",
    CONFINS_REGION_LABEL: "P30",
}




async def _move_seeded_character_to_brazier(database, actor, location, brazier_id):
    region = RoadService._travel_region(location)
    region_name = {
        "tdo": REGION,
        "vde": VDE_REGION,
        "nareth": NARETH_REGION,
        "varzeas": VARZEAS_REGION,
        "altos": ALTOS_REGION_LABEL,
        "confins": CONFINS_REGION_LABEL,
    }[region]
    level = max(
        REGION_LEVEL[region_name],
        LOCATION_LEVEL_BANDS.get(location, (REGION_LEVEL[region_name], 60))[0],
    )
    async with database[1].begin() as session:
        c = await session.scalar(select(Character).where(Character.telegram_id == actor))
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == c.id)
        )
        c.level = level
        c.hp = Decimal("17.5")
        c.max_hp = Decimal("100")
        world.region = region_name
        world.location = location
        session.add(Brazier(character_id=c.id, brazier_id=brazier_id))


















def test_current_local_offers_rest_only_for_its_discovered_permanent_brazier():
    view = RoadView(
        kind="local",
        character_id="00000000-0000-0000-0000-000000000001",
        location=REFUGE,
        name="Heroa",
        hp=Decimal("17.5"),
        max_hp=Decimal("100"),
        brazier_id=BRAZIER_FOR_LOCATION[REFUGE],
        brazier_label=BRAZIER_DETAILS[BRAZIER_FOR_LOCATION[REFUGE]][1],
    )
    screen = render_current_local(view)
    rest_buttons = [
        button
        for row in screen.keyboard.inline_keyboard
        for button in row
        if button.text == "Descansar"
    ]
    assert len(rest_buttons) == 1
    assert rest_buttons[0].callback_data == f"world:rest:{view.brazier_id}"
    assert "Descansar · Restaura HP" in screen.text




