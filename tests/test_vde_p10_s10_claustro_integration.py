

from asterion.application.road import (
    VDE_CLAUSTRO,
)
from asterion.domain.road import (
    EXPLORATION_PROFILES,
    HUNT_PROFILES,
    LOCATION_LEVEL_BANDS,
    MATERIAL_POOLS,
    VDE_CLAUSTRO_EXPLORATION_PROFILE,
    VDE_CLAUSTRO_LOCATION,
    VDE_CLAUSTRO_PROFILE,
    VDE_ROOTED_WATCHER,
    creature_for,
)


def test_claustro_hunt_round_and_exploration_profiles_match_v104():
    assert HUNT_PROFILES[VDE_CLAUSTRO_LOCATION] is VDE_CLAUSTRO_PROFILE
    assert VDE_CLAUSTRO_PROFILE.creature_weights == (
        ("broto_estrangulador", 35),
        ("casca_errante", 22),
        ("mariposa_breu_verde", 19),
        ("vigia_enraizado", 21),
        ("carrasco_casca", 3),
    )
    assert sum(weight for _, weight in VDE_CLAUSTRO_PROFILE.creature_weights) == 100
    assert VDE_CLAUSTRO_PROFILE.variant_chance == 18
    assert all(
        creature_id in MATERIAL_POOLS
        for creature_id, _ in VDE_CLAUSTRO_PROFILE.creature_weights
    )
    assert VDE_ROOTED_WATCHER.category == "uncommon"
    assert LOCATION_LEVEL_BANDS[VDE_CLAUSTRO] == (18, 20)

    profile = EXPLORATION_PROFILES[VDE_CLAUSTRO_LOCATION]
    assert profile is VDE_CLAUSTRO_EXPLORATION_PROFILE

    def weights(category):
        return {item.key: item.weight for item in profile.results if item.category == category}

    assert weights("great_discovery") == {"brazier_pedras_enlacadas": 50, "santuario_no_antigo": 50}
    assert weights("knowledge") == {"tracado_no": 60, "passos_vigia": 40}
    assert weights("narrative") == {"pedra_sob_madeira": 55, "corredores_persistem": 45}
    assert weights("combat") == {
        "broto_estrangulador": 35,
        "casca_errante": 23,
        "mariposa_breu_verde": 19,
        "vigia_enraizado": 23,
    }
    assert sum(weights("combat").values()) == 100
    assert weights("resource") == {"ferro": 35, "resina": 35, "erva": 20, "couro": 10}
    assert weights("atmospheric") == {
        "colunas_estranguladas": 34,
        "portas_sem_passagem": 33,
        "raizes_dentro_pedra": 33,
    }
    assert not any(
        creature_for(item.creature_id).category == "elite"
        for item in profile.results
        if item.category == "combat" and item.creature_id is not None
    )










