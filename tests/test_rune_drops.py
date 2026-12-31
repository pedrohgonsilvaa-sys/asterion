"""Runa de Flagelo e Ruptura do Véu (fase 4 da revisão de drops)."""

from collections import Counter

from asterion.domain.rune_drops import EVENT_RUNE_DROPS, event_rune


def test_event_rune_weights_add_up_and_drop_is_deterministic():
    for _source, (_chance, bands) in EVENT_RUNE_DROPS.items():
        assert sum(weight for weight, _ in bands) == 100
    assert event_rune("flagelo", "tdo", "seed-1") == event_rune("flagelo", "tdo", "seed-1")


def test_event_rune_chance_grade_and_rarities():
    found = [event_rune("flagelo", "confins", f"s{i}") for i in range(4000)]
    runes = [rune for rune in found if rune]
    assert 0.22 < len(runes) / len(found) < 0.28
    assert {rune["grade"] for rune in runes} == {6}
    assert set(Counter(rune["rarity"] for rune in runes)) == {"Épica", "Lendária", "Mítica"}
