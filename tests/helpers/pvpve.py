"""Atalhos de teste para a luta de rastro e para a busca do Desbravar."""

from uuid import uuid4


async def start_hunt(service, actor: int):
    """Abre direto a luta contra a presa (a mesma que o vencedor do PvPvE recebe)."""
    from sqlalchemy import select

    from asterion.application.road import TRAVEL_LOCATIONS
    from asterion.infrastructure.db.models import GameActivity

    async with service.sessions.begin() as session:
        character, world = await service._locked_world(session, actor)
        if character is None or world is None:
            return None
        if world.location not in TRAVEL_LOCATIONS:
            return service._invalid_location_view(character, world)
        blocking = await service._road_blocking_view(session, character)
        if blocking is not None:
            return blocking
        profile = await service._available_local_profile(session, character, world, "hunt")
        if profile is None:
            return None
        await service._retry_blocked_deliveries(session, character)
        busy = await session.scalar(
            select(GameActivity.id).where(
                GameActivity.character_id == character.id, GameActivity.status == "active"
            )
        )
        if character.delivery_blocked or busy is not None:
            return await service._view_for_world(session, character, world)
        return await service._materialize_manual_hunt(session, character, world, profile)


async def start_manual_hunt_after_no_match(service, actor: int, _monkeypatch=None):
    return await start_hunt(service, actor)


async def open_search(service, actor: int):
    """Abre a busca por rival como o Desbravar abre, com alguém por perto."""

    async def nearby(*_args):
        return True

    service.pvpve._rival_nearby = nearby
    async with service.sessions.begin() as session:
        character, world = await service._locked_world(session, actor)
        profile = await service._pvpve_local_profile(session, character, world, "manual")
        return await service.pvpve.open_search(
            session, character, world, profile, uuid4().hex
        )
