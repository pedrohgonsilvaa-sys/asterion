"""Ganchos reais de contribuição do Despertar dos Flagelos (Caçada, Desbravar, Contrato)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from asterion.application import contracts as contracts_module
from asterion.domain.combat import allowed_actions
from asterion.infrastructure.db.models import Character, FlageloContribution
from tests.helpers.pvpve import start_hunt
from tests.test_contracts import A, _seed, _service, complete_caca
from tests.test_road_integration import ROAD, _seed_road


@pytest.fixture(autouse=True)
def _contracts_on():
    contracts_module.set_enabled(True)
    yield
    contracts_module.set_enabled(False)


async def _contributions(database, telegram_id: int, kind: str):
    async with database[1]() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == telegram_id)
        )
        rows = await session.scalars(
            select(FlageloContribution).where(
                FlageloContribution.character_id == character.id, FlageloContribution.kind == kind
            )
        )
        return [(row.kind, row.region_id, row.points) for row in rows.all()]


def _harmless_road_enemy(monkeypatch) -> None:
    """O alvo é o gancho de contribuição, não a taxa de vitória: o inimigo não causa
    dano relevante, senão o sorteio do combate às vezes vira derrota (teste instável)."""
    import asterion.application.road as road_module
    from asterion.domain.combat_math import Stats

    original = road_module.create_road_combat

    def safe_combat(*args, **kwargs):
        state = original(*args, **kwargs)
        enemy = state.fighters["enemy"]
        enemy.stats = Stats(enemy.stats.hp, 1, enemy.stats.defense, enemy.stats.agility)
        return state

    monkeypatch.setattr(road_module, "create_road_combat", safe_combat)


async def test_manual_hunt_victory_contributes_one_in_the_current_region(database, monkeypatch):
    _harmless_road_enemy(monkeypatch)
    actor, service = await _seed_road(database, 771301)
    await service.travel(actor, ROAD)
    view = await start_hunt(service, actor)
    for _ in range(100):
        if view.kind != "combat":
            break
        action = "art" if "art" in allowed_actions(view.combat) else "attack"
        view = await service.action(actor, view.activity_id, view.combat.version, action)
    assert view.kind == "hunt_victory"
    await service.resume(actor)  # reconexão não conta de novo
    assert await _contributions(database, actor, "hunt") == [("hunt", "tdo", 1)]


async def test_desbravar_contributes_once_per_attempt(database, monkeypatch):
    _harmless_road_enemy(monkeypatch)
    actor, service = await _seed_road(database, 771302)
    await service.travel(actor, ROAD)
    view = await service.explore(actor)
    for _ in range(100):
        if view.kind != "combat":
            break
        action = "art" if "art" in allowed_actions(view.combat) else "attack"
        view = await service.action(actor, view.activity_id, view.combat.version, action)
    assert await _contributions(database, actor, "desbravar") == [("desbravar", "tdo", 1)]
    # O cenário já traz a Missão P1 concluída: o ouvinte de Missão gravou +4 nas Terras do Ocaso.
    assert await _contributions(database, actor, "mission") == [("mission", "tdo", 4)]


async def test_contract_completion_contributes_two_in_the_contract_region(database):
    await _seed(database, A)
    service = _service(database)
    view = await complete_caca(database, service)
    assert await _contributions(database, A, "contract") == []  # só ao tocar em Concluir
    done = (await service.mine(A, now=datetime.now(UTC)))[0]
    await service.claim(A, done.instance_id, done.version)
    assert await _contributions(database, A, "contract") == [("contract", "tdo", 2)]
