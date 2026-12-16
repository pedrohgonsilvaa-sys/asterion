"""Narrações de virada de fase dos chefes de Masmorra."""

from types import SimpleNamespace

from asterion.bot.boss_phase_texts import PHASE_TEXTS
from asterion.bot.dungeon_texts import combat_narration, phase_narration

TRIGGERS = ("galleries.order_of_containment", "galleries.last_order")


def _view(triggered, solo=True, triggers=TRIGGERS):
    combat = SimpleNamespace(
        phase_triggers=tuple(SimpleNamespace(trigger_id=t) for t in triggers),
        phase_triggered_ids=set(triggered),
        fighters={},
    )
    group_size = 1 if solo else 3
    return SimpleNamespace(
        combat=combat, family_id="dungeon.tdo.galerias_vigia", ordinal=5, group_size=group_size,
        environment="x",
    )


def test_texts_have_solo_and_group_italic():
    assert len(PHASE_TEXTS) == 24
    for solo, group in PHASE_TEXTS.values():
        assert solo.startswith("<i>") and solo.endswith("</i>")
        assert group.startswith("<i>") and group.endswith("</i>")
        assert solo != "" and group != ""


def test_no_phase_yet_returns_empty():
    assert phase_narration(_view([])) == ""


def test_last_triggered_phase_wins():
    view = _view(["galleries.order_of_containment", "galleries.last_order"])
    assert "Última Ordem" in phase_narration(view)
    assert combat_narration(view) == phase_narration(view)
    first = _view(["galleries.order_of_containment"])
    assert "fragmentos de guarda despertam" in phase_narration(first)
