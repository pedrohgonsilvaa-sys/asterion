"""Bloco 4: tela de Vitória da luta com resultado real do serviço."""

import pytest

from asterion.bot.road_ui import render_road
from asterion.domain.road import creature_for
from tests.helpers.pvpve import start_manual_hunt_after_no_match
from tests.test_bosque_integration import _seed_bosque, _terminal


@pytest.mark.asyncio
async def test_real_hunt_victory_screen(database, monkeypatch):
    import asterion.application.road as road_module

    actor = 998477
    _, service, _ = await _seed_bosque(database, actor, level=5)
    monkeypatch.setattr(
        road_module, "select_creature", lambda *_a, **_k: creature_for("carnical_fuligem")
    )
    combat = await start_manual_hunt_after_no_match(service, actor, monkeypatch)
    monkeypatch.setattr(road_module, "act", _terminal("victory"))
    victory = await service.action(actor, combat.activity_id, combat.combat.version, "attack")
    assert victory.kind == "hunt_victory"

    screen = render_road(victory)
    # Bloco UI 1 §4: Vitória → narrativa → Recompensas → Caçar novamente / Voltar.
    assert screen.text.startswith("🏆 <b>Vitória</b>\n\n<i>")
    assert ("🎁 <b>Recompensas:</b>" in screen.text) == bool(victory.reward_lines)
    rows = [(b.text, b.callback_data) for r in screen.keyboard.inline_keyboard for b in r]
    assert rows == [
        ("⚔️ Desbravar", "tdo:explore"),
        ("↩️ Retornar", "tdo:explore:back"),
        ("🏠 Menu Principal", "menu:back"),
    ]

    await service.acknowledge_result(actor)
    assert (await service.resume(actor)).kind != "hunt_victory"
