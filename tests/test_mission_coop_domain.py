"""Coop de Missão exclusivo de Chefes (Ação × Consequência v1.0.0 §5)."""

from pathlib import Path

from asterion.domain.mission_coop import mission_coop_allowed

APPLICATION = Path(__file__).resolve().parents[1] / "src/asterion/application"






def test_only_bosses_of_the_72_missions_accept_a_group():
    assert mission_coop_allowed("P6") and mission_coop_allowed("S36")
    for quest_id in ("P1", "P2", "P7", "S1", "S5", "P21", "S31", "P35"):
        assert not mission_coop_allowed(quest_id)
    # Outside the 72 missions (Crônica, Masmorras, Caçada) the old rules stay.
    assert mission_coop_allowed(None)
    assert mission_coop_allowed("cr01")
