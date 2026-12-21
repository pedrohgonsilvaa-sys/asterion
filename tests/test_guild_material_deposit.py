"""Depósito de materiais não vinculados na Tesouraria da Guilda."""

from __future__ import annotations

import pytest

from asterion.application.guilds import GuildService
from asterion.infrastructure.db.models import MaterialStack
from tests.test_guild_upkeep import NOW, _code, _guild_with, _seed

FERRO = "material.tdo.ferro_de_fuligem"
ERVA = "material.tdo.erva_cinzenta"


@pytest.mark.asyncio
async def test_only_unbound_materials_go_to_the_guild_stock(database):
    a = await _seed(database)
    service = GuildService(database[1], "ocaso")
    _guild, ids = await _guild_with(service, a)
    async with database[1]() as session, session.begin():
        session.add(MaterialStack(character_id=ids["Bravo"], material_id=FERRO, quantity=7, bound=False))  # noqa: E501
        session.add(MaterialStack(character_id=ids["Bravo"], material_id=ERVA, quantity=3, bound=True))  # noqa: E501

    assert await service.my_unbound_materials(a["Bravo"], now=NOW) == ((FERRO, 7),)
    view = await service.deposit_material(a["Bravo"], FERRO, now=NOW)
    assert dict(view.material_stock)[FERRO] == 7
    assert await service.my_unbound_materials(a["Bravo"], now=NOW) == ()
    # Material vinculado não sai do personagem.
    assert await _code(service.deposit_material(a["Bravo"], ERVA, now=NOW)) == "material_missing"


@pytest.mark.asyncio
async def test_material_deposit_takes_only_the_chosen_quantity(database):
    a = await _seed(database)
    service = GuildService(database[1], "ocaso")
    _guild, ids = await _guild_with(service, a)
    async with database[1]() as session, session.begin():
        session.add(MaterialStack(character_id=ids["Bravo"], material_id=FERRO, quantity=7, bound=False))  # noqa: E501

    assert await _code(service.deposit_material(a["Bravo"], FERRO, quantity=8, now=NOW)) == "material_insufficient"  # noqa: E501
    assert await _code(service.deposit_material(a["Bravo"], FERRO, quantity=0, now=NOW)) == "invalid_amount"  # noqa: E501
    view = await service.deposit_material(a["Bravo"], FERRO, quantity=3, now=NOW)
    assert dict(view.material_stock)[FERRO] == 3
    assert await service.my_unbound_materials(a["Bravo"], now=NOW) == ((FERRO, 4),)
