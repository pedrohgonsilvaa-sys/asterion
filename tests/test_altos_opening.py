
from sqlalchemy import select

from asterion.application.road import (
    VARZEAS_CAMARA_LABEL,
)
from asterion.domain.road import (
    ALTOS_ESCARPA_EXPLORE_UNLOCK,
    ALTOS_ESCARPA_HUNT_UNLOCK,
    ALTOS_ESCARPA_PROFILE,
    ALTOS_ESCARPA_ROUND_UNLOCK,
    ALTOS_QUEBRA_ESCARPAS,
    VARIANT_POOL,
    VARZEAS_CAMARA_ACCESS_UNLOCK,
    VARZEAS_REGION,
    VARZEAS_REGION_ENTRY_UNLOCK,
)
from asterion.infrastructure.db.models import (
    Character,
    Quest,
    Unlock,
    WorldState,
)
from tests.test_road_integration import _seed_road


def test_altos_escarpa_hunt_profile_matches_the_final_opening_pool():
    assert ALTOS_ESCARPA_PROFILE.creature_weights == (
        ("creature.altos.lobo_escarpa", 31),
        ("creature.altos.abutre_fuligem", 29),
        ("creature.altos.escaravelho_basalto", 20),
        ("creature.altos.carneiro_peso", 17),
        (ALTOS_QUEBRA_ESCARPAS, 3),
    )
    assert sum(weight for _, weight in ALTOS_ESCARPA_PROFILE.creature_weights) == 100
    assert ALTOS_ESCARPA_PROFILE.variant_chance == 11
    assert VARIANT_POOL[ALTOS_QUEBRA_ESCARPAS] == ()
    assert ALTOS_ESCARPA_PROFILE.hunt_unlock == ALTOS_ESCARPA_HUNT_UNLOCK
    assert ALTOS_ESCARPA_PROFILE.explore_unlock == ALTOS_ESCARPA_EXPLORE_UNLOCK
    assert ALTOS_ESCARPA_PROFILE.round_familiarity == ALTOS_ESCARPA_ROUND_UNLOCK






async def _seed_altos_exit(database, actor: int, *, level: int, p24_status: str):
    actor, road = await _seed_road(database, actor=actor)
    _, sessions = database
    async with sessions.begin() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == actor)
        )
        assert character is not None
        character.level = level
        world = await session.get(WorldState, character.id)
        assert world is not None
        world.region = VARZEAS_REGION
        world.location = VARZEAS_CAMARA_LABEL
        session.add(
            Quest(
                character_id=character.id,
                quest_id="P24",
                title="A Câmara da Matriz",
                status=p24_status,
                step=1,
                content_version="varzeas-1.0.3",
                progress={"completed": p24_status == "completed"},
            )
        )
        session.add_all(
            (
                Unlock(character_id=character.id, unlock_id=VARZEAS_REGION_ENTRY_UNLOCK),
                Unlock(character_id=character.id, unlock_id=VARZEAS_CAMARA_ACCESS_UNLOCK),
            )
        )
    return actor, road, sessions






