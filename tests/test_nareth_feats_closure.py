
from asterion.application.cosmetic_catalog import COSMETIC_BY_ACHIEVEMENT


def test_nareth_cosmetic_catalog_matches_the_eight_published_entitlements():
    actual = {
        (definition.cosmetic_type, definition.name)
        for achievement_id, definition in COSMETIC_BY_ACHIEVEMENT.items()
        if achievement_id.startswith("feat.nareth.")
    }
    assert actual == {
        ("title", "Andarilho de Nareth"),
        ("title", "Sobrevivente do Eixo"),
        ("frame", "Eixo Fraturado"),
        ("title", "Caçador de Nareth"),
        ("appearance", "Sobrevivente de Nareth"),
        ("title", "Sem Norte"),
        ("frame", "Meridiano Antigo"),
        ("frame", "Planícies de Nareth"),
    }
