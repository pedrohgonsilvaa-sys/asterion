"""Molduras e skin dos Altos Cinéreos (v1.28)."""

from asterion.application.cosmetic_catalog import COSMETIC_BY_ACHIEVEMENT, COSMETICS_BY_ID
from asterion.application.knowledge_catalog import ACHIEVEMENTS
from asterion.domain.achievement_texts import ACHIEVEMENT_DESCRIPTIONS

EXPECTED = {
    "achievement.altos.pedreira_primeira": ("Contrapeso Partido", "frame", "Raro"),
    "achievement.altos.bastilha_primeira": ("Ponte de Fuligem", "frame", "Épico"),
    "achievement.altos.regiao": ("Altos Cinéreos", "frame", "Lendário"),
    "achievement.altos.colosso_silenciado": ("Sobrevivente dos Altos", "appearance", "Lendário"),
}


def test_altos_cosmetics_are_linked_to_existing_feats() -> None:
    feat_ids = {item.achievement_id for item in ACHIEVEMENTS}
    for achievement_id, (name, kind, rarity) in EXPECTED.items():
        cosmetic = COSMETIC_BY_ACHIEVEMENT[achievement_id]
        assert (cosmetic.name, cosmetic.cosmetic_type, cosmetic.rarity) == (name, kind, rarity)
        assert cosmetic.description
        assert achievement_id in feat_ids
        assert achievement_id in ACHIEVEMENT_DESCRIPTIONS
        assert COSMETICS_BY_ID[cosmetic.cosmetic_id] is cosmetic


def test_altos_has_one_appearance_and_three_frames() -> None:
    altos = [c for c in COSMETICS_BY_ID.values() if ".altos." in c.cosmetic_id]
    assert sorted(c.cosmetic_type for c in altos) == ["appearance", "frame", "frame", "frame"]
