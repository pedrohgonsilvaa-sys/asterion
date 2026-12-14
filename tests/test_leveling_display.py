from asterion.domain.leveling import MAX_LEVEL, level_xp, xp_display


def test_xp_display_at_max_level_is_full_bar_not_zero():
    assert xp_display(MAX_LEVEL, 0) == (990, 990)
    assert xp_display(MAX_LEVEL, 5) == (990, 990)


def test_xp_display_below_max_level_uses_current_and_required():
    assert xp_display(1, 50) == (50, level_xp(1))
    assert xp_display(59, 100) == (100, 990)


def test_rarity_order_runs_from_common_to_mythic_and_matches_game_rarities():
    from asterion.application.item_order import RARITY_ORDER, pending_rarity_rank
    from asterion.domain.equipment_stats import RARITY_SECONDARY_COUNTS

    assert RARITY_ORDER == tuple(RARITY_SECONDARY_COUNTS)
    ranked = sorted(["Mítico", "Comum", "Lendário", "Raro", "Épico"], key=pending_rarity_rank)
    assert ranked == ["Comum", "Raro", "Épico", "Lendário", "Mítico"]


def test_percent_text_replaces_percentage_points_for_display():
    from asterion.bot.ui_format import percent_text

    assert percent_text("+0,50 p.p.") == "+0,50%"
    assert percent_text("0.50 p.p.") == "0.50%"
    assert percent_text("0.45%") == "0.45%"
