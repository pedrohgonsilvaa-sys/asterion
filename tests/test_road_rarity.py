"""v1.0 — Raridades de criatura no Desbravar solo."""

from decimal import Decimal
from uuid import uuid4

import pytest

from asterion.domain.road import (
    CREATURES,
    RARITY_CHANCE_PERMILLE,
    RARITY_REWARD,
    RARITY_STATS,
    create_road_combat,
    scale_reward_by_rarity,
    select_rarity,
)
from asterion.infrastructure.db.combat_codec import decode, encode

DOG = CREATURES[0]


def _combat(rarity):
    return create_road_combat(
        uuid4(), "Heroa", "sentinela", "remanescente", Decimal(702), DOG, 10, None,
        rarity=rarity,
    )


def test_rarity_chances_sum_to_100_percent():
    assert sum(RARITY_CHANCE_PERMILLE.values()) == 1000
    assert RARITY_CHANCE_PERMILLE["common"] == 740
    assert RARITY_CHANCE_PERMILLE["mythic"] == 2


def test_select_rarity_is_deterministic_and_matches_chances():
    assert select_rarity("abc") == select_rarity("abc")
    draws = [select_rarity(f"seed-{i}") for i in range(20000)]
    assert draws.count(None) / len(draws) == pytest.approx(0.74, abs=0.02)
    assert draws.count("rare") / len(draws) == pytest.approx(0.18, abs=0.02)
    assert "common" not in draws


def test_rarity_scales_hp_and_attack_as_approved():
    base = _combat(None).fighters["enemy"].stats
    for rarity, hp_factor, atk_factor in (
        ("rare", "1.10", "1.06"),
        ("epic", "1.22", "1.12"),
        ("legendary", "1.40", "1.20"),
        ("mythic", "1.70", "1.35"),
    ):
        stats = _combat(rarity).fighters["enemy"].stats
        assert stats.hp >= base.hp * Decimal(hp_factor) - 2
        assert stats.hp <= base.hp * Decimal(hp_factor) + 2
        assert stats.attack >= base.attack * Decimal(atk_factor) - 2
        assert stats.attack <= base.attack * Decimal(atk_factor) + 2
        assert stats.defense == base.defense
    assert RARITY_STATS["common"].hp == 1


def test_reward_bonus_is_applied_and_common_is_untouched():
    assert scale_reward_by_rarity(100, None) == 100
    assert scale_reward_by_rarity(100, "rare") == 120
    assert scale_reward_by_rarity(100, "epic") == 150
    assert scale_reward_by_rarity(100, "legendary") == 200
    assert scale_reward_by_rarity(100, "mythic") == 300
    assert scale_reward_by_rarity(0, "mythic") == 0
    assert RARITY_REWARD["common"] == 1


def test_rarity_survives_snapshot_and_old_snapshots_still_load():
    state = _combat("epic")
    restored = decode(encode(state), state.id, state.ruleset, state.version)
    assert restored.rarity == "epic"
    old = encode(_combat(None))
    old.pop("rarity")  # combate salvo antes da v1.0
    assert decode(old, uuid4(), state.ruleset, 1).rarity is None


def test_trait_narrations_cover_every_variant_and_rarity_with_three_texts():
    from asterion.bot.creature_trait_texts import (
        RARITY_NARRATIONS,
        VARIANT_NARRATIONS,
        creature_trait_narrations,
    )
    from asterion.domain.road import RARITY_STATS, VARIANTS

    assert set(VARIANT_NARRATIONS) == set(VARIANTS)
    assert set(RARITY_NARRATIONS) == set(RARITY_STATS) - {"common"}
    assert all(len(v) == 3 for v in (*VARIANT_NARRATIONS.values(), *RARITY_NARRATIONS.values()))
    assert creature_trait_narrations(None, None, 7) == []
    assert len(creature_trait_narrations("furious", "rare", 7)) == 2
    assert creature_trait_narrations("furious", None, 7)


def test_combat_screen_shows_variant_and_rarity_texts():
    from types import SimpleNamespace

    from asterion.bot.combat_ui import _duel_hud_lines
    from asterion.bot.creature_trait_texts import creature_trait_narrations

    state = create_road_combat(
        uuid4(), "Heroa", "sentinela", "remanescente", Decimal(702), DOG, 10, "furious",
        rarity="mythic",
    )
    view = SimpleNamespace(context="road", location="Estrada das Cinzas")
    text = "\n".join(_duel_hud_lines(view, state, "player", state.fighters["player"]))
    for extra in creature_trait_narrations("furious", "mythic", state.id.int):
        assert extra.split(".")[0][:20] in text
    assert "Criatura Mítica" not in text
    assert "mais forte e mais valiosa" not in text
    common = create_road_combat(
        uuid4(), "Heroa", "sentinela", "remanescente", Decimal(702), DOG, 10, None
    )
    plain = "\n".join(_duel_hud_lines(view, common, "player", common.fighters["player"]))
    assert "Criatura" not in plain
