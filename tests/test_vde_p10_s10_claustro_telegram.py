from uuid import uuid4

from asterion.application.road import VDE_BAIXIOS, VDE_BERCO, VDE_CLAUSTRO, RoadView
from asterion.bot.road_ui import render_current_local


def _callbacks(screen):
    return [
        button.callback_data
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]




def test_claustro_local_navigation_uses_existing_route_callback():
    view = RoadView(
        "vde_claustro",
        uuid4(),
        location=VDE_CLAUSTRO,
        route_destinations=(VDE_BAIXIOS,),
    )
    screen = render_current_local(view)
    assert "Claustro das Raízes" in screen.text
    assert "Seguir para os Baixios" not in screen.text
    assert "road:route:vde_baixios" in _callbacks(screen)
    assert all(len(callback.encode("utf-8")) < 64 for callback in _callbacks(screen))




def test_berco_local_only_offers_return_route():
    view = RoadView(
        "vde_berco",
        uuid4(),
        location=VDE_BERCO,
        route_destinations=(VDE_CLAUSTRO,),
        brazier_destinations=(("ignored", "Ignorado", VDE_CLAUSTRO),),
    )
    screen = render_current_local(view)
    callbacks = _callbacks(screen)
    assert "Local de clímax" in screen.text
    assert "road:route:vde_claustro" in callbacks
    assert not any(
        label in screen.text for label in ("Caçada", "Ronda", "Desbravar", "Braseiro")
    )
    assert not any("brazier" in callback for callback in callbacks)
