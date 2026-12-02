from uuid import uuid4

from asterion.application.road import CHARNECA, REFUGE, ROAD, RoadView
from asterion.bot.road_ui import (
    _location_copy,
    render_current_local,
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


def test_refuge_keeps_oren_accessible_after_p1():
    screen = render_road(RoadView("refuge", uuid4(), "Refúgio do Ocaso"))
    labels = [
        button.text
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]
    callbacks = [
        button.callback_data
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]
    assert "Oren" in labels
    assert "world:oren" in callbacks


def test_invalid_persisted_location_has_only_safe_menu_recovery():
    view = RoadView(
        "invalid_location",
        uuid4(),
        "corrupt.location.not_registered",
        hunt_enabled=False,
        explore_enabled=False,
        explore_available=False,
    )
    for screen in (render_road(view), render_current_local(view)):
        assert "⚠️ Local indisponível" in screen.text
        assert "não foi possível reconstruir este local" in screen.text.lower()
        assert "Refúgio do Ocaso" not in screen.text
        assert "Terras do Ocaso" not in screen.text
        assert "Caçar" not in screen.text
        assert "Desbravar" not in screen.text
        assert "Ronda" not in screen.text
        assert _callbacks(screen) == ["menu:back"]

    # The location-label helper also has no generic TDO fallback.
    title, subtitle = _location_copy("corrupt.location.not_registered")
    assert title == "📍 Local indisponível"
    assert "Terras do Ocaso" not in subtitle


def test_charneca_local_has_no_round_and_keeps_regional_route():
    locked = render_road(
        RoadView(
            "charneca",
            uuid4(),
            CHARNECA,
            familiar=False,
            route_available=True,
        )
    )
    assert "📍 Local Atual\n🌑 Charneca da Fuligem" in locked.text
    assert "Terras do Ocaso · Nv. 3–5" in locked.text
    assert "Ronda" not in locked.text
    # The Refuge hub has a direct return route from each discovered Local.
    assert "world:map:fromlocal" not in _callbacks(locked)
    assert "road:route:refuge" in _callbacks(locked)
    assert not any(value.startswith("road:round:new:") for value in _callbacks(locked))
    assert not any("Cripta" in value for value in _callbacks(locked))

    familiar = render_road(
        RoadView(
            "charneca",
            uuid4(),
            CHARNECA,
            familiar=True,
            route_available=True,
            brazier_id="tdo.brazier.vento_morto",
            brazier_label="Braseiro do Vento Morto",
            brazier_destinations=(
                ("tdo.brazier.refugio_do_ocaso", "Braseiro do Refúgio", REFUGE),
            ),
        )
    )
    assert "Ronda" not in familiar.text
    assert "Braseiro do Vento Morto · Descoberto" in familiar.text
    assert "world:round" not in _callbacks(familiar)
    assert "road:round:new:5" not in _callbacks(familiar)
    assert "world:map:fromlocal" not in _callbacks(familiar)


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
        "tdo:explore",
        "tdo:explore:back",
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
    assert _callbacks(estrada_defeat) == ["tdo:explore", "tdo:explore:back", "menu:back"]
