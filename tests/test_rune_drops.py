"""Runa de Flagelo e Ruptura do Véu (fase 4 da revisão de drops)."""

from collections import Counter

from asterion.domain.rune_drops import DROP_TABLES, event_rune


def test_event_rune_weights_add_up_and_drop_is_deterministic():
    for _source, (_chance, bands) in DROP_TABLES.items():
        assert sum(weight for weight, _ in bands) == 100
    assert event_rune("flagelo", "tdo", "seed-1") == event_rune("flagelo", "tdo", "seed-1")


def test_event_rune_chance_grade_and_rarities():
    found = [event_rune("flagelo", "confins", f"s{i}") for i in range(4000)]
    runes = [rune for rune in found if rune]
    assert 0.10 < len(runes) / len(found) < 0.14
    assert {rune["grade"] for rune in runes} == {6}
    assert set(Counter(rune["rarity"] for rune in runes)) == {
        "Épica", "Lendária", "Mítica", "Épico", "Lendário", "Mítico",
    }


def test_drop_is_half_rune_half_enchantment_with_effect_families_from_epic():
    from asterion.domain.equipment_modifications import ENCHANTMENT_FAMILIES
    from asterion.domain.special_components import BY_FAMILY

    found = [d for i in range(8000) if (d := event_rune("ruptura", "tdo", f"h{i}"))]
    enchantments = [d for d in found if d["family"] in ENCHANTMENT_FAMILIES]
    assert 0.4 < len(enchantments) / len(found) < 0.6
    special = [d for d in found if d["family"] in BY_FAMILY]
    assert special and all(d["rarity"] not in {"Rara", "Raro"} for d in special)


def test_barrier_squares_fill_from_the_right():
    from decimal import Decimal

    from asterion.bot.combat_ui import hp_bar

    assert hp_bar(Decimal(50), Decimal(100), barrier=20) == "🟩" * 5 + "⬜" * 3 + "🟦" * 2
    assert hp_bar(Decimal(100), Decimal(100), barrier=20) == "🟩" * 8 + "🟦" * 2


def test_effect_components_change_damage_only_where_they_should():
    from decimal import Decimal
    from types import SimpleNamespace

    from asterion.domain import combat
    from asterion.domain import special_components as sc

    def fighter(name, **extra):
        values = {
            "id": name, "passives": {}, "path_state": {}, "effects": [], "elite": False,
            "boss": False, "character_class": "", "hp": Decimal(100),
            "stats": SimpleNamespace(hp=Decimal(100)),
        }
        return SimpleNamespace(**(values | extra))

    hero = fighter("a", character_class="vigia", passives={sc.RUNE_HUNTER: Decimal("0.07")})
    elite = fighter("b", elite=True)
    rival = fighter("b", character_class="vigia", passives={sc.RUNE_CUIRASS: Decimal("0.04")})
    for target, expected in ((elite, 107), (fighter("b"), 100), (rival, 96)):
        state = SimpleNamespace(fighters={"player": hero, "enemy": target})
        original = combat._resolve_fighter_key, combat._fighter_side
        combat._resolve_fighter_key = lambda _s, _i: "enemy"
        combat._fighter_side = lambda _s, key: key
        try:
            assert combat._component_damage(state, "player", target, 100) == expected
        finally:
            combat._resolve_fighter_key, combat._fighter_side = original
