"""Telas de A Ruptura do Véu: texto e botões da especificação v1.3.0 (sem banco)."""

from __future__ import annotations

from asterion.application.world_event_veu_views import (
    EnemyBar,
    NucleusScreen,
)


def _callbacks(screen) -> list[str]:
    return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


def _screen(**over) -> NucleusScreen:
    base = dict(
        key="A", name="O Primeiro Rasgo", state="ATIVA", round_number=12, seconds_left=8,
        enemies=(EnemyBar("VEU-01", "Mandíbula de Vigília", 6840, 9000, False),),
        self_name="Ardan", self_hp=842, self_max_hp=1180, art_slots=(1, 2),
        acted=False, waiting=False, removed=False, telegraphs=(), history=(),
    )
    base.update(over)
    return NucleusScreen(**base)


















def test_router_registers_every_callback_family_used_by_the_screens():
    from asterion.bot.world_event_veu_handlers import veu_event_router

    router = veu_event_router(object(), object(), {})
    assert len(router.callback_query.handlers) == 8  # wev:hub, hub, back, n, a, ta, t, p
