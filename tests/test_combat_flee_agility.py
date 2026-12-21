from decimal import Decimal
from uuid import UUID

from asterion.domain.combat import flee
from asterion.domain.road import CREATURES, create_road_combat


def _combat():
    return create_road_combat(
        UUID(int=9), "Heroa", "sentinela", "remanescente", Decimal(38), CREATURES[0], 1, None,
        player_level=1,
    )


def test_faster_player_flees_without_taking_damage(monkeypatch):
    state = _combat()
    player_id = state.fighters["player"].id
    original_stat = type(state.fighters["player"]).stat

    def slow_enemies(self, name):
        if name == "agility" and self.id != player_id:
            return Decimal(0)
        return original_stat(self, name)

    monkeypatch.setattr(type(state.fighters["player"]), "stat", slow_enemies)
    out = flee(state)
    assert out.result == "fled"
    assert out.fighters["player"].hp == Decimal(38)
    assert not [e for e in out.events if e.actor == "enemy"]


def test_slower_player_takes_enemy_hits_at_half_damage_then_flees():
    state = _combat()
    player = state.fighters["player"]
    assert state.fighters["enemy"].stat("agility") > player.stat("agility")
    out = flee(state)
    assert out.result == "fled"
    hits = [e for e in out.events if e.actor == "enemy" and e.target == player.id]
    assert hits
    for hit in hits:
        assert 0 < hit.effective_damage <= (hit.calculated_damage + 1) // 2
    assert out.fighters["player"].hp < Decimal(38)
