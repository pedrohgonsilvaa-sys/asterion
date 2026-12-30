from asterion.application import road
from asterion.domain.leveling import level_xp


def test_discovery_xp_never_exceeds_eight_percent_of_a_level():
    """Regressão: descoberta única dava vários níveis (tabela na curva antiga)."""
    tables = [v for k, v in vars(road).items() if k.endswith("_EXPLORATION_UNIQUE_XP")]
    assert len(tables) == 5
    for table in tables:
        for result_id, xp in table.items():
            assert xp <= level_xp(60) * 8 // 100, result_id
    assert road.VDE_EXPLORATION_UNIQUE_XP["explore.vde.mata.entrada_fosso_raizes"] == 25
