

from asterion.application.knowledge_catalog import CODEX_BY_ID, CODEX_FRAGMENTS
from asterion.domain.road import (
    ALTOS_DEVORADOR_ESCORIA,
    ALTOS_LAGARTO_ESCORIA,
    ALTOS_PONTES_BRAZIER,
    ALTOS_PONTES_EXPLORATION_PROFILE,
    ALTOS_PONTES_EXPLORE_UNLOCK,
    ALTOS_PONTES_HUNT_UNLOCK,
    ALTOS_PONTES_LOCATION,
    ALTOS_PONTES_PROFILE,
    ALTOS_PONTES_ROUND_UNLOCK,
    ALTOS_QUEBRA_CABOS,
    EXPLORATION_CATEGORY_WEIGHTS,
    EXPLORATION_PROFILES,
    MATERIAL_POOLS,
    VARIANT_POOL,
    creature_for,
)


def test_altos_pontes_profiles_match_the_final_source():
    assert ALTOS_PONTES_PROFILE.creature_weights == (
        ("creature.altos.lobo_escarpa", 15),
        ("creature.altos.abutre_fuligem", 18),
        ("creature.altos.carneiro_peso", 20),
        (ALTOS_QUEBRA_CABOS, 25),
        (ALTOS_LAGARTO_ESCORIA, 17),
        ("elite.altos.quebra_escarpas", 2),
        (ALTOS_DEVORADOR_ESCORIA, 3),
    )
    assert sum(weight for _, weight in ALTOS_PONTES_PROFILE.creature_weights) == 100
    assert ALTOS_PONTES_PROFILE.variant_chance == 13
    assert ALTOS_PONTES_PROFILE.hunt_unlock == ALTOS_PONTES_HUNT_UNLOCK
    assert ALTOS_PONTES_PROFILE.explore_unlock == ALTOS_PONTES_EXPLORE_UNLOCK
    assert ALTOS_PONTES_PROFILE.round_familiarity == ALTOS_PONTES_ROUND_UNLOCK
    assert (
        creature_for(ALTOS_LAGARTO_ESCORIA).unlock_level,
        creature_for(ALTOS_LAGARTO_ESCORIA).max_level,
    ) == (43, 47)
    assert (
        creature_for(ALTOS_QUEBRA_CABOS).unlock_level,
        creature_for(ALTOS_QUEBRA_CABOS).max_level,
    ) == (43, 49)
    assert (
        creature_for(ALTOS_DEVORADOR_ESCORIA).unlock_level,
        creature_for(ALTOS_DEVORADOR_ESCORIA).max_level,
    ) == (46, 48)
    assert VARIANT_POOL[ALTOS_LAGARTO_ESCORIA] == ("furious", "resistant", "agile")
    assert VARIANT_POOL[ALTOS_QUEBRA_CABOS] == ("agile", "resistant")
    assert VARIANT_POOL[ALTOS_DEVORADOR_ESCORIA] == ()
    assert MATERIAL_POOLS[ALTOS_LAGARTO_ESCORIA] == (
        ("material.altos.couro_escarpa", 70),
        ("material.altos.cinza_basalto", 30),
    )
    assert MATERIAL_POOLS[ALTOS_QUEBRA_CABOS] == (
        ("material.altos.liquen_pedreira", 65),
        ("material.altos.couro_escarpa", 35),
    )
    assert MATERIAL_POOLS[ALTOS_DEVORADOR_ESCORIA] == (
        ("material.altos.couro_escarpa", 70),
        ("material.altos.cinza_basalto", 30),
    )

    profile = EXPLORATION_PROFILES[ALTOS_PONTES_LOCATION]
    assert dict(profile.category_weights) == EXPLORATION_CATEGORY_WEIGHTS
    assert profile is ALTOS_PONTES_EXPLORATION_PROFILE
    great_discoveries = {
        result.result_id: (result.weight, result.unique)
        for result in profile.results
        if result.category == "great_discovery"
    }
    assert great_discoveries == {
        "explore.altos.pontes.braseiro_ponte_alta": (50, True),
        "explore.altos.pontes.plataforma_contrapeso": (50, True),
    }
    assert CODEX_BY_ID["codex.altos.regencia_continuidade"].location_id == ALTOS_PONTES_LOCATION
    assert CODEX_FRAGMENTS["codex.altos.regencia_continuidade"].text.endswith(
        "Sua cadeia integral de decisões permanece desconhecida."
    )
    assert ALTOS_PONTES_BRAZIER == "bonfire.altos.ponte_alta"






