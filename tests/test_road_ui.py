from uuid import uuid4

from asterion.application.road import CHARNECA, REFUGE, ROAD, RoadView
from asterion.bot.road_ui import (
    render_road,
)


def _callbacks(screen):
    if screen.keyboard is None:
        return []
    return [
        button.callback_data
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]


def test_charneca_hunt_and_explore_recovery_never_offer_retry():
    hunt = render_road(
        RoadView(
            "hunt_defeat",
            uuid4(),
            CHARNECA,
            recovery_brazier="Braseiro do Refúgio",
            recovery_location=REFUGE,
            route_available=True,
        )
    )
    # Bloco UI 1 §4: Derrota de Caçada nas Terras do Ocaso.
    assert hunt.text.startswith("💀 <b>Derrota</b>")
    assert _callbacks(hunt) == [
        "world:rest:tdo.brazier.refugio_do_ocaso",
        "menu:back",
    ]
    assert "road:prepare" not in _callbacks(hunt)

    explore = render_road(
        RoadView(
            "exploration",
            uuid4(),
            CHARNECA,
            result_text="A tentativa terminou em derrota.",
            recovery_brazier="Braseiro do Vento Morto",
            recovery_location=CHARNECA,
        )
    )
    assert "💀 Desbravar · Derrota" in explore.text
    assert "🔥 Braseiro do Vento Morto" in explore.text
    assert "road:explore" not in _callbacks(explore)
    assert "road:route:charneca" not in _callbacks(explore)

    estrada_defeat = render_road(
        RoadView("hunt_defeat", uuid4(), ROAD, recovery_brazier=None)
    )
    # Bloco UI 1 §4: "Tentar novamente" é um novo sorteio de Caçada, nunca a mesma luta.
    assert "road:prepare" not in _callbacks(estrada_defeat)
    assert _callbacks(estrada_defeat) == ["menu:back"]
