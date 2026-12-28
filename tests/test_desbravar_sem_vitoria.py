from dataclasses import replace
from uuid import uuid4

from asterion.application.road import RoadView
from asterion.bot.road_combat_text import creature_emoji_for_name
from asterion.bot.road_ui import render_road


def _view(**changes) -> RoadView:
    base = RoadView(
        "exploration",
        uuid4(),
        "Estrada das Cinzas",
        attempt_id=uuid4(),
        exploration_category="combat",
        result_text="A exploração foi interrompida.",
    )
    return replace(base, **changes)


def test_defeat_without_brazier_is_not_shown_as_victory():
    text = render_road(_view(combat_outcome="defeat", side_fight=True)).text
    assert "Derrota" in text
    assert "Vitória" not in text


def test_flight_is_not_shown_as_victory():
    text = render_road(_view(combat_outcome="fled", result_text="Você fugiu do combate.")).text
    assert "Fuga" in text
    assert "Vitória" not in text


def test_victory_without_creature_name_starts_with_capital():
    for _ in range(40):
        narration = render_road(_view(result_text="✨ XP · 1")).text.split("<i>")[1]
        assert narration[0].isupper()


def test_boss_has_own_emoji():
    assert creature_emoji_for_name("Vigia Partido") == "🗿"
