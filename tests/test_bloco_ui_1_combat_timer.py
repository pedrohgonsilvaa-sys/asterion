"""Bloco UI 1 §7: turno + timer real de 30 s, lido do prazo autoritativo do motor."""

from types import SimpleNamespace

from asterion.bot.combat_timer import TIMEOUT_ACTION, CombatTicker, Tick
from asterion.bot.creation_ui import Screen


class Clock:
    def __init__(self):
        self.now = 1_000.0

    def __call__(self):
        return self.now


class FakeBot:
    def __init__(self):
        self.captions: list[str] = []

    async def edit_message_caption(self, *, caption, **_):
        self.captions.append(caption)

    async def edit_message_text(self, *, text, **_):  # pragma: no cover - caption path
        self.captions.append(text)








async def test_ticker_stops_when_combat_has_no_open_timed_turn(clock):
    state = SimpleNamespace(result=None, turn_deadline=None)
    calls = []

    async def refresh():
        calls.append(1)
        return Tick(Screen("x", "combat", None), state)

    async def expire():  # pragma: no cover - must not run
        raise AssertionError("no timeout without a deadline")

    bot = FakeBot()
    await CombatTicker(sleep=lambda _: None)._run(bot, 1, 1, refresh, expire)
    assert calls == [1] and bot.captions == ["x"]


def test_timeout_action_is_a_noop_while_turn_is_open_and_a_timeout_after(_frozen_turn_clock):
    """The countdown never forges a player choice: the engine decides by the deadline."""
    from uuid import uuid4

    from asterion.domain.combat import act
    from asterion.domain.combat_math import resolve_combat_stats
    from asterion.domain.prologue import PROFILE

    stats = resolve_combat_stats("vigia", 1, "velado")
    combat = PROFILE.create(uuid4(), "Heroa", "vigia", "velado", stats.hp)
    assert combat.turn_deadline is not None
    assert act(combat, TIMEOUT_ACTION).version == combat.version
    _frozen_turn_clock["t"] = combat.turn_deadline + 0.5
    timed_out = act(combat, TIMEOUT_ACTION)
    assert timed_out.version == combat.version + 1
    assert any(event.action == "hold" for event in timed_out.events)
