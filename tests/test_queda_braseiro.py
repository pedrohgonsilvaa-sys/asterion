"""Decisão do autor 2026-12-28: a queda leva ao Braseiro descoberto mais próximo."""

import pytest

from asterion.application.road import (
    BOSQUE_LOCATION,
    BRAZIER_DETAILS,
    CHARNECA_BRAZIER,
    REFUGE,
    RUINS_LOCATION,
    VDE_MATA,
    VDE_MATA_BRAZIER,
    VDE_VIGILIA,
)
from asterion.domain.road import ROAD_LOCATION, VDE_MATA_LOCATION
from asterion.infrastructure.db.models import Brazier, Character
from tests.test_pvpve_integration import ACTORS, _seed_hunters

ESTRADA_BRAZIER = "tdo.brazier.estrada"


@pytest.mark.parametrize(
    "local_id,discovered,expected",
    [
        (ROAD_LOCATION, ESTRADA_BRAZIER, "Estrada das Cinzas"),
        (ROAD_LOCATION, None, REFUGE),
        (BOSQUE_LOCATION, CHARNECA_BRAZIER, BRAZIER_DETAILS[CHARNECA_BRAZIER][0]),
        (RUINS_LOCATION, None, REFUGE),
        (VDE_MATA_LOCATION, VDE_MATA_BRAZIER, VDE_MATA),
        (VDE_MATA_LOCATION, None, VDE_VIGILIA),
    ],
)
@pytest.mark.asyncio
async def test_defeat_goes_to_nearest_discovered_brazier(database, local_id, discovered, expected):
    characters, road = await _seed_hunters(database, 1)
    async with database[1].begin() as session:
        character = await session.get(Character, characters[ACTORS[0]])
        if discovered:
            await road._ensure(session, Brazier, character_id=character.id, brazier_id=discovered)
        label, location = await road._recover_normal_pve_defeat(session, character, local_id)
        assert character.hp == 0
    assert location == expected
    assert label
