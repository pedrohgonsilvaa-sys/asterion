

from asterion.application.knowledge_catalog import (
    ACHIEVEMENT_BY_ID,
    CODEX_BY_ID,
    CODEX_FRAGMENTS,
)
from asterion.application.road import (
    CONFINS_CARTOGRAPHER_UNIQUE_IDS,
    CONFINS_EXPLORATION_UNIQUE_XP,
    CONFINS_LOCATION_CATALOG,
    CONFINS_LOCATIONS,
    CONFINS_REGION_LABEL,
    TRAVEL_LOCATIONS,
)
from asterion.domain.road import (
    CONFINS_CAO_NEVOA,
    CONFINS_CERVO_PASSO_DUPLO,
    CONFINS_GRALHA_DUAS_SOMBRAS,
    CONFINS_MARCHA_LOCATION,
    CONFINS_MARCHA_PROFILE,
    CONFINS_PREDADOR_DUAS_PEGADAS,
    EXPLORATION_PROFILES,
    HUNT_PROFILES,
    MATERIAL_POOLS,
    creature_for,
)


def test_confins_catalog_and_activity_pools_match_the_opening_contract():
    assert CONFINS_REGION_LABEL == "Confins do Véu"
    assert CONFINS_LOCATION_CATALOG == (
        "Marcha Nebulosa",
        "Último Refúgio",
        "Estradas Ausentes",
        "Fraturas do Limiar",
        "Nó Central",
        "Câmara da Regência",
    )
    assert CONFINS_LOCATIONS == frozenset(CONFINS_LOCATION_CATALOG[:5])
    assert CONFINS_LOCATION_CATALOG[5] in TRAVEL_LOCATIONS
    assert HUNT_PROFILES[CONFINS_MARCHA_LOCATION] is CONFINS_MARCHA_PROFILE
    assert CONFINS_MARCHA_PROFILE.creature_weights == (
        (CONFINS_CAO_NEVOA, 50),
        (CONFINS_GRALHA_DUAS_SOMBRAS, 26),
        (CONFINS_CERVO_PASSO_DUPLO, 15),
        (CONFINS_PREDADOR_DUAS_PEGADAS, 9),
    )
    assert CONFINS_MARCHA_PROFILE.variant_chance == 14
    assert creature_for(CONFINS_CERVO_PASSO_DUPLO).unlock_level > 51
    assert creature_for(CONFINS_PREDADOR_DUAS_PEGADAS).unlock_level > 51
    assert MATERIAL_POOLS[CONFINS_CAO_NEVOA] == (("material.confins.couro_marcha", 100),)
    assert MATERIAL_POOLS[CONFINS_GRALHA_DUAS_SOMBRAS] == (
        ("material.confins.musgo_limiar", 60),
        ("material.confins.po_referencia", 40),
    )
    assert MATERIAL_POOLS[CONFINS_CERVO_PASSO_DUPLO] == (
        ("material.confins.couro_marcha", 90),
        ("material.confins.musgo_limiar", 10),
    )
    assert MATERIAL_POOLS[CONFINS_PREDADOR_DUAS_PEGADAS] == (
        ("material.confins.couro_marcha", 85),
        ("material.confins.po_referencia", 15),
    )
    exploration = EXPLORATION_PROFILES[CONFINS_MARCHA_LOCATION]
    assert {
        row.result_id for row in exploration.results
    } == {
        "explore.confins.marcha.duas_balizas",
        "explore.confins.marcha.caderno_marcha",
        "explore.confins.marcha.giz_apagado",
        "explore.confins.marcha.marca_repetida",
        "explore.confins.marcha.sino_distante",
        "explore.confins.marcha.combate",
        "explore.confins.marcha.recurso",
        "explore.confins.marcha.atmos.nevoa_sem_vento",
        "explore.confins.marcha.atmos.pedra_volta",
        "explore.confins.marcha.atmos.passo_umido",
    }
    assert {
        result_id: CONFINS_EXPLORATION_UNIQUE_XP[result_id]
        for result_id in (
            "explore.confins.marcha.duas_balizas",
            "explore.confins.marcha.caderno_marcha",
        )
    } == {
        "explore.confins.marcha.duas_balizas": 12_744,
        "explore.confins.marcha.caderno_marcha": 3_983,
    }
    assert len(CONFINS_CARTOGRAPHER_UNIQUE_IDS) == 11
    assert CONFINS_CARTOGRAPHER_UNIQUE_IDS[:2] == tuple(
        row.result_id for row in exploration.results if row.unique
    )
    assert "codex.confins.duas_leituras_rota" in CODEX_BY_ID
    assert CODEX_FRAGMENTS["codex.confins.duas_leituras_rota"].title == "Dois marcos honestos"
    assert ACHIEVEMENT_BY_ID["achievement.confins.primeira_marcha"].name == "Primeira Marcha"


