

from asterion.application.knowledge_catalog import (
    ALTOS_REGION_ID,
    CREATURE_PRESENTATION,
    LOCATION_LABELS,
)
from asterion.application.road import (
    ALTOS_BASTILHA_LABEL,
)
from asterion.domain.road import (
    ALTOS_BASTILHA,
    ALTOS_BASTILHA_EXPLORE_UNLOCK,
    ALTOS_BASTILHA_HUNT_UNLOCK,
    ALTOS_BASTILHA_LOCATION,
    ALTOS_BASTILHA_PROFILE,
    ALTOS_BASTILHA_ROUND_UNLOCK,
    ALTOS_CARCACA_MINERAL,
    ALTOS_DEVORADOR_ESCORIA,
    ALTOS_MORCEGO_CHAMINE,
    ALTOS_POMBO_SELO,
    ALTOS_QUEBRA_CABOS,
    ALTOS_SUPERVISOR_CARGA,
    ALTOS_VIGIA_CARGA,
    LOCATION_LEVEL_BANDS,
    VARIANT_POOL,
    creature_for,
)


def test_p28_bastilha_profiles_catalog_and_screen_match_final_source():
    assert ALTOS_BASTILHA_PROFILE.creature_weights == (
        (ALTOS_POMBO_SELO, 24),
        (ALTOS_MORCEGO_CHAMINE, 11),
        (ALTOS_CARCACA_MINERAL, 16),
        (ALTOS_QUEBRA_CABOS, 18),
        (ALTOS_VIGIA_CARGA, 25),
        (ALTOS_DEVORADOR_ESCORIA, 2),
        (ALTOS_SUPERVISOR_CARGA, 4),
    )
    assert sum(weight for _, weight in ALTOS_BASTILHA_PROFILE.creature_weights) == 100
    assert ALTOS_BASTILHA_PROFILE.variant_chance == 18
    assert ALTOS_BASTILHA_PROFILE.hunt_unlock == ALTOS_BASTILHA_HUNT_UNLOCK
    assert ALTOS_BASTILHA_PROFILE.explore_unlock == ALTOS_BASTILHA_EXPLORE_UNLOCK
    assert ALTOS_BASTILHA_PROFILE.round_familiarity == ALTOS_BASTILHA_ROUND_UNLOCK
    assert LOCATION_LEVEL_BANDS[ALTOS_BASTILHA] == (47, 50)
    vigia = creature_for(ALTOS_VIGIA_CARGA)
    supervisor = creature_for(ALTOS_SUPERVISOR_CARGA)
    assert (vigia.unlock_level, vigia.max_level) == (47, 50)
    assert (supervisor.unlock_level, supervisor.max_level) == (48, 50)
    assert VARIANT_POOL[ALTOS_SUPERVISOR_CARGA] == ()
    assert LOCATION_LABELS[ALTOS_BASTILHA_LOCATION] == ALTOS_BASTILHA_LABEL
    assert CREATURE_PRESENTATION[ALTOS_VIGIA_CARGA].habitats == (ALTOS_BASTILHA_LOCATION,)
    assert CREATURE_PRESENTATION[ALTOS_SUPERVISOR_CARGA].region_id == ALTOS_REGION_ID










