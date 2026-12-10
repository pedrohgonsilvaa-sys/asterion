

from asterion.domain.road import (
    MATERIAL_POOLS,
    NARETH_BASIC_MATERIAL_CREATURE_IDS,
    material_for,
)


def test_nareth_material_table_matches_authority_and_uses_independent_ordinals():
    expected = {
        "galgo_meridiano": (("material.nareth.couro_de_horizonte", 100),),
        "abutre_marco": (("material.nareth.erva_de_vento", 65), ("material.nareth.po_de_eixo", 35)),
        "errante_valas": (
            ("material.nareth.bronze_de_marco", 65),
            ("material.nareth.po_de_eixo", 35),
        ),
        "escaravelho_canal": (
            ("material.nareth.erva_de_vento", 55),
            ("material.nareth.po_de_eixo", 45),
        ),
        "cervo_horizonte": (("material.nareth.couro_de_horizonte", 100),),
        "serpe_campinas": (
            ("material.nareth.erva_de_vento", 75),
            ("material.nareth.couro_de_horizonte", 25),
        ),
        "casco_invertido": (
            ("material.nareth.couro_de_horizonte", 80),
            ("material.nareth.po_de_eixo", 20),
        ),
        "mariposa_eixo": (
            ("material.nareth.po_de_eixo", 70),
            ("material.nareth.erva_de_vento", 30),
        ),
        "vigia_meridiano": (
            ("material.nareth.bronze_de_marco", 90),
            ("material.nareth.po_de_eixo", 10),
        ),
        "alfa_horizonte": (
            ("material.nareth.couro_de_horizonte", 85),
            ("material.nareth.po_de_eixo", 15),
        ),
        "serpe_eixo": (("material.nareth.erva_de_vento", 60), ("material.nareth.po_de_eixo", 40)),
        "custodio_invertido": (
            ("material.nareth.bronze_de_marco", 75),
            ("material.nareth.po_de_eixo", 25),
        ),
    }
    # As criaturas de entrada dos Locais vazios copiam o pool do Errante das Valas.
    entry_creatures = {"lebre_marco_torto", "aferidor_solto"}
    assert NARETH_BASIC_MATERIAL_CREATURE_IDS == frozenset(expected) | entry_creatures
    for creature_id in entry_creatures:
        assert MATERIAL_POOLS[creature_id] == expected["errante_valas"]
    assert {creature_id: MATERIAL_POOLS[creature_id] for creature_id in expected} == expected

    seed = "persisted-economic-seed"
    creature_id = "abutre_marco"
    results = tuple(
        material_for(creature_id, f"{seed}:material.basic.{ordinal}") for ordinal in range(4)
    )
    assert results == tuple(
        material_for(creature_id, f"{seed}:material.basic.{ordinal}") for ordinal in range(4)
    )
    assert all(
        item_id in {material for material, _ in expected[creature_id]} for item_id in results
    )


