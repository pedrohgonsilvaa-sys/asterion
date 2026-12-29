from uuid import uuid4

from asterion.application.ranking import LevelBoardRow, LevelBoardView
from asterion.bot.ranking_ui import render_dungeon_board


def test_dungeon_board_lists_completed_dungeons():
    row = LevelBoardRow(1, "Dasto", "tecelao", 15, 3334, None, character_id=uuid4(), dungeons=2)
    screen = render_dungeon_board(LevelBoardView((row,), 0, 1, 1))
    assert "🗝️ <code>2 Masmorras</code>" in screen.text
    assert screen.keyboard.inline_keyboard[0][0].callback_data.endswith(":m")


def test_empty_dungeon_board_keeps_the_empty_text():
    screen = render_dungeon_board(LevelBoardView((), 0, 1, None))
    assert "O ranking permanece vazio" in screen.text
