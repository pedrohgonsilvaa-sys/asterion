"""Combate do Desbravar no molde do Prólogo: toda criatura de caça tem texto próprio."""

from decimal import Decimal
from uuid import uuid4

from asterion.application.prologue import CombatView
from asterion.bot.combat_ui import render_combat
from asterion.bot.road_combat_text import (
    ROAD_CREATURE_TEXT,
    road_creature_text,
    road_creature_text_for_name,
)
from asterion.domain.road import (
    HUNT_PROFILES,
    create_road_combat,
    creature_for,
)


def _hunt_creature_ids() -> list[str]:
    ids = {
        creature_id
        for profile in HUNT_PROFILES.values()
        for creature_id, _ in profile.creature_weights
    }
    return sorted(ids)


def _combat(creature_id: str):
    creature = creature_for(creature_id)
    return create_road_combat(
        uuid4(), "T", "sentinela", "remanescente", Decimal(700), creature, 5, None,
        player_level=5, active_art_ids=(),
    )


def test_every_hunt_creature_has_its_own_text():
    missing = [cid for cid in _hunt_creature_ids() if cid not in ROAD_CREATURE_TEXT]
    assert missing == []
    for cid in _hunt_creature_ids():
        text = road_creature_text(cid)
        assert text.emoji and text.narration and text.opening, cid


def test_enemy_name_resolves_back_to_the_creature_id():
    for cid in _hunt_creature_ids():
        combat = _combat(cid)
        enemy = combat.fighters["enemy"]
        assert road_creature_text_for_name(enemy.name) == road_creature_text(cid), cid


def test_road_screen_opens_clean_with_narration_and_no_history():
    combat = _combat("alfa_cinereo")
    view = CombatView(uuid4(), uuid4(), uuid4(), combat, "road", 0, context="road")
    text = render_combat(view).text

    from asterion.bot.road_combat_text import road_narrations_for_name

    variants = road_narrations_for_name(combat.fighters["enemy"].name, "")
    assert len(variants) == 3  # v1.24: narração base + 2 variantes
    assert sum(variant in text for variant in variants) == 1  # só uma por luta
    # Estado A (pareamento): tela limpa, sem Histórico e sem Turno.
    assert "Histórico" not in text
    assert "Turno" not in text
    assert "A Estrada guarda ameaças" not in text  # texto de cena antigo saiu da luta
