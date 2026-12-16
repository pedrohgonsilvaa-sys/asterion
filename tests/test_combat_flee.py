"""v1.x: Fugir do combate solo do Desbravar, parágrafos de Vitória/Derrota e /start."""

from dataclasses import replace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from aiogram import Dispatcher

from asterion.application.road import RoadView
from asterion.bot.combat_ui import CombatCallback
from asterion.bot.creation_handlers import creation_router
from asterion.bot.road_ui import render_road
from asterion.domain.combat import FLEE_ACTION, flee
from asterion.domain.road import creature_for
from tests.helpers.pvpve import start_manual_hunt_after_no_match
from tests.test_bosque_integration import _seed_bosque
from tests.test_creation_ui import message_update, telegram  # noqa: F401


def _buttons(screen):
    return [b for row in screen.keyboard.inline_keyboard for b in row]


@pytest.mark.asyncio
async def test_flee_button_is_shown_and_flee_ends_the_fight_without_reward(
    database, monkeypatch
):
    import asterion.application.road as road_module

    actor = 998601
    _, service, _ = await _seed_bosque(database, actor, level=5)
    monkeypatch.setattr(
        road_module, "select_creature", lambda *_a, **_k: creature_for("carnical_fuligem")
    )
    combat = await start_manual_hunt_after_no_match(service, actor, monkeypatch)

    # O botão 🏃 Fugir aparece na tela de combate.
    labels = [b.text for b in _buttons(render_road(combat))]
    assert "🏃 Fugir" in labels
    flee_button = next(b for b in _buttons(render_road(combat)) if b.text == "🏃 Fugir")
    assert CombatCallback.unpack(flee_button.callback_data).action == FLEE_ACTION

    before = combat.combat.fighters["player"].hp
    view = await service.action(actor, combat.activity_id, combat.combat.version, FLEE_ACTION)
    if view.kind == "hunt_defeat":
        pytest.skip("o inimigo derrubou o personagem na ação dele: é derrota, não fuga")
    assert view.kind == "hunt_fled"
    assert view.hp <= before  # o inimigo age antes de o jogador sair
    screen = render_road(view)
    assert screen.text.startswith("🏃 <b>Fuga</b>")
    assert "não há recompensa" in screen.text
    assert [b.callback_data for b in _buttons(screen)] == [
        "tdo:explore",
        "tdo:explore:back",
        "menu:back",
    ]
    # Nada fica pendente: nem Vitória nem Derrota para confirmar.
    current = await service.resume(actor)
    assert current is None or current.kind not in {"hunt_victory", "hunt_defeat", "combat"}
    # Clique repetido no botão antigo não vira recompensa nem outra fuga.
    again = await service.action(actor, combat.activity_id, combat.combat.version, FLEE_ACTION)
    assert again is None or again.kind != "hunt_victory"


@pytest.mark.asyncio
async def test_flee_domain_is_noop_after_the_fight_ended(database, monkeypatch):
    import asterion.application.road as road_module

    actor = 998602
    _, service, _ = await _seed_bosque(database, actor, level=5)
    monkeypatch.setattr(
        road_module, "select_creature", lambda *_a, **_k: creature_for("carnical_fuligem")
    )
    combat = await start_manual_hunt_after_no_match(service, actor, monkeypatch)
    state = combat.combat
    fled = flee(state)
    if fled.result == "fled":
        assert flee(fled) is fled
    assert state.result is None  # não altera o estado original


def test_victory_and_defeat_narrations_are_split_in_paragraphs():
    from asterion.bot.road_ui import _defeat_narration, _victory_narration

    for seed in range(3):
        view = RoadView(
            "hunt_victory",
            uuid4(),
            "Estrada das Cinzas",
            activity_id=__import__("uuid").UUID(int=seed),
            creature="Cão Cinéreo",
        )
        assert "\n\n" in _victory_narration(view)
    assert "\n\n" in _defeat_narration(replace(view, kind="hunt_defeat"))


@pytest.mark.asyncio
async def test_start_opens_main_menu_not_the_pending_victory(telegram):  # noqa: F811
    victory = RoadView(
        "hunt_victory",
        uuid4(),
        "Estrada das Cinzas",
        activity_id=uuid4(),
        creature="Cão Cinéreo",
        reward_lines=("✨ <code>1 XP</code>",),
    )
    service = AsyncMock()
    service.has_character.return_value = True
    service.start.return_value = MagicMock(step="menu", screen_message_id=None)
    road = AsyncMock()
    road.resume.return_value = victory
    world = AsyncMock()
    world.resume.return_value = None
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(creation_router(service, {}, world=world, road=road))
    await dispatcher.feed_raw_update(telegram, message_update("/start"))
    sent = telegram.session.make_request.call_args.args[1]
    text = getattr(sent, "text", None) or getattr(sent, "caption", "")
    assert "Vitória" not in text


@pytest.mark.asyncio
async def test_menu_command_opens_menu_not_the_pending_victory(telegram):  # noqa: F811
    from asterion.bot.world_handlers import world_router

    victory = RoadView(
        "hunt_victory",
        uuid4(),
        "Estrada das Cinzas",
        activity_id=uuid4(),
        creature="Cão Cinéreo",
        reward_lines=("✨ <code>1 XP</code>",),
    )
    road = AsyncMock()
    road.resume.return_value = victory
    service = AsyncMock()
    service.resume.return_value = None
    prologue = AsyncMock()
    prologue.resume.return_value = None
    dispatcher = Dispatcher(disable_fsm=True)
    dispatcher.include_router(world_router(service, {}, road=road, prologue=prologue))
    await dispatcher.feed_raw_update(telegram, message_update("/menu"))
    for call in telegram.session.make_request.call_args_list:
        sent = call.args[1]
        text = getattr(sent, "text", None) or getattr(sent, "caption", "") or ""
        assert "Vitória" not in text


def test_desbravar_victory_stacks_equal_items_in_one_line():
    from asterion.bot.road_ui import _desbravar_combat_victory

    view = RoadView(
        "exploration",
        uuid4(),
        "Bosque Calcinado",
        activity_id=uuid4(),
        exploration_category="combat",
        result_text=(
            "Combate · Carniçal de Fuligem\n✨ XP · 1\n🪙 Coroas · 4\n"
            "📦 Ferro de Fuligem · 1\n📦 Ferro de Fuligem · 1"
        ),
    )
    text = _desbravar_combat_victory(view).text
    assert text.count("Ferros de Fuligem") == 1
    assert "<code>2 Ferros de Fuligem</code>" in text


def test_consumable_screen_paginates_five_per_page_one_button_per_row():
    import dataclasses

    from asterion.bot.combat_ui import render_combat
    from asterion.domain.consumables import CONSUMABLE_CATALOG
    from tests.test_combat_ui import _combat_view_with_consumables

    ids = tuple(
        item_id
        for item_id, item in CONSUMABLE_CATALOG.items()
        if item.use_context.value == "combat_pve"
    )
    base = _combat_view_with_consumables(ids, screen="items")
    base = dataclasses.replace(
        base, consumable_quantities=tuple((item_id, 5) for item_id in ids)
    )
    first = render_combat(dataclasses.replace(base, consumable_page=0))
    second = render_combat(dataclasses.replace(base, consumable_page=1))
    assert "📄 <b>Página</b> · <code>1/" in first.text
    assert "<code>2/" in second.text
    rows = first.keyboard.inline_keyboard
    assert all(len(row) == 1 for row in rows[:5])  # um botão por linha
    assert rows[-1][0].text == "↩️ Retornar"
    assert "📦 <code>5 unidades</code>" in first.text
    assert "⚕" not in first.text and "Proteção Enredada" not in first.text


def test_codex_updates_use_one_standard_line_and_descobertas_follow_the_mold():
    from asterion.bot.road_ui import CODEX_UPDATED_LINE, render_road

    ocidental = RoadView(
        "exploration",
        uuid4(),
        "Bosque Calcinado",
        attempt_id=uuid4(),
        result_id="explore.tdo.bosque.caminho_ocidental",
        exploration_category="knowledge",
        result_text="✨ XP · 5",
    )
    text = render_road(ocidental).text
    assert "Uma trilha a oeste do Bosque foi registrada." in text
    assert "✨ <code>5 XP</code>" in text and CODEX_UPDATED_LINE in text
    assert "Descoberta" not in text

    altos = RoadView(
        "exploration",
        uuid4(),
        "Estrada das Cinzas",
        attempt_id=uuid4(),
        result_id="explore.altos.x",
        exploration_category="knowledge",
        result_text="Algo foi registrado.\n📖 Códice · Caderno de Resgate Rasgado",
    )
    text = render_road(altos).text
    assert CODEX_UPDATED_LINE in text and "Caderno de Resgate" not in text
    assert "Recompensas" in text  # v1.16: Conhecimento mostra Recompensas com o Códice Atualizado


def test_brazier_discovery_uses_monospace_name_and_the_braziers_own_art():
    from asterion.bot.road_ui import render_brazier_discovery

    view = RoadView(
        "exploration",
        uuid4(),
        "Charneca da Fuligem",
        attempt_id=uuid4(),
        result_id="explore.tdo.charneca.braseiro",
        exploration_category="great_discovery",
        result_text="✨ XP · 3",
        hp=10,
        max_hp=100,
    )
    screen = render_brazier_discovery(view)
    assert "🔥 <code>Braseiro do Vento Morto</code>" in screen.text
    assert "✨ <code>3 XP</code>" in screen.text
    assert screen.image_key == "tdo.brazier.vento_morto"


def test_marco_dos_viajantes_shows_rewards_with_codex_updated_line():
    from asterion.bot.road_ui import CODEX_UPDATED_LINE, render_road

    view = RoadView(
        "exploration",
        uuid4(),
        "Estrada das Cinzas",
        attempt_id=uuid4(),
        result_id="explore.tdo.estrada.marco_viajantes",
        exploration_category="great_discovery",
        result_text="✨ XP · 456",
    )
    text = render_road(view).text
    assert "🎁 <b>Recompensas:</b>" in text and "✨ <code>456 XP</code>" in text
    assert "Marco dos Viajantes" in text and CODEX_UPDATED_LINE in text


def test_knowledge_screen_has_two_paragraphs_and_rewards_with_codex_updated():
    view = RoadView(
        "exploration",
        uuid4(),
        "Estrada das Cinzas",
        attempt_id=uuid4(),
        result_id="explore.tdo.charneca.vestigios_fuligem",
        exploration_category="knowledge",
        result_text=(
            "Primeira frase do achado. Segunda frase do achado. Terceira frase do achado. "
            "Quarta frase do achado.\n\n"
            "Os sinais combinam com Aranha de Cinza, que costuma frequentar este lugar."
            "\n\n📖 <code>Códice Atualizado</code>"
        ),
    )
    text = render_road(view).text
    assert text.count("<i>") == 2
    assert "🎁 <b>Recompensas:</b>" in text
    assert "📖 <code>Códice Atualizado</code>" in text
