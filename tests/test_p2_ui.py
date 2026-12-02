from uuid import uuid4

from asterion.application.road import RoadView
from asterion.bot.road_ui import render_road


def _buttons(screen):
    return [
        button
        for row in screen.keyboard.inline_keyboard
        for button in row
    ]












def test_refuge_keeps_oren_and_adds_local_alda_interaction():
    screen = render_road(RoadView("refuge", uuid4(), "Refúgio do Ocaso"))
    callbacks = {button.text: button.callback_data for button in _buttons(screen)}

    assert callbacks["Alda"] == "p2:alda"
    assert callbacks["Oren"] == "world:oren"








