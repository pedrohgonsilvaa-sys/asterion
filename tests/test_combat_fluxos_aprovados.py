"""Correções de Combate, Resultados de Desbravar e Fluxos (aprovadas em 2026-12-01)."""

import re
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

from asterion.application.prologue import CombatView
from asterion.application.road import RoadView
from asterion.bot import creation_handlers
from asterion.bot.combat_ui import render_combat
from asterion.bot.road_ui import render_road
from asterion.domain.combat import CombatEvent, act
from asterion.domain.road import CREATURES, create_road_combat, creature_for

D = Decimal


def _road(creature=None, level=7):
    return create_road_combat(
        uuid4(), "Oblek", "sentinela", "remanescente", D(2000), creature or CREATURES[0], level,
        None, player_level=level,
    )


def _view(combat):
    return CombatView(uuid4(), uuid4(), uuid4(), combat, "road", 0, context="road")


def _history(combat):
    return render_combat(_view(combat)).text.split("Histórico", 1)[1]


def _buttons(screen):
    return [(b.text, b.callback_data) for row in screen.keyboard.inline_keyboard for b in row]


THREE_BUTTONS = [
    ("⚔️ Desbravar", "tdo:explore"),
    ("↩️ Retornar", "tdo:explore:back"),
    ("🏠 Menu Principal", "menu:back"),
]
# Derrota (sem Braseiro usado): só Menu Principal.
DEFEAT_BUTTONS = [("🏠 Menu Principal", "menu:back")]


# ------------------------------------------------------------------- Histórico


def test_history_has_a_blank_line_after_the_heading():
    combat = act(_road(), "attack")
    text = render_combat(_view(combat)).text
    assert re.search(r"<b>📜 Histórico</b> · 🌐 <code>Turno \d+</code>\n\n\S", text)


def test_damage_and_debuff_of_one_action_are_a_single_line():
    combat = _road()
    enemy = combat.fighters["enemy"]
    action = next(iter(combat.enemy_actions))
    combat.events.append(
        CombatEvent(
            0, 1, "enemy", action, combat.fighters["player"].id, damage=100,
            actor_entity_id=enemy.id, applied_effect_stat="attack",
            applied_effect_magnitude=D("0.08"), applied_effect_duration=1,
            applied_effect_kind="debuff",
        )
    )
    history = _history(combat)
    assert (
        f"{enemy.name} usou <b>Mordida Faminta</b> e causou <b>100 de dano</b> "
        "e aplicou <b>-8% ATQ</b> por <b>1 turno</b> com o ataque."
    ) in history
    assert history.count(enemy.name) == 1


def test_prepared_resolution_explains_its_origin_and_names_the_action():
    combat = _road()
    enemy = combat.fighters["enemy"]
    action_id, action = next(iter(combat.enemy_actions.items()))
    combat.events.append(
        CombatEvent(
            0, 1, "enemy", action_id, combat.fighters["player"].id, damage=90,
            actor_entity_id=enemy.id, prepared_resolution=True,
        )
    )
    history = _history(combat)
    assert "causou <b>90 de dano</b> com o golpe poderoso preparado." in history
    assert action.name in history


def test_enemy_acting_twice_across_turns_is_explained_by_initiative():
    # Mariposa de Brasa (variante ágil): na rodada 1 o jogador abre; da rodada 2 em
    # diante a iniciativa é recalculada pela Agilidade e ela age primeiro. São duas
    # oportunidades legítimas, não o mesmo golpe resolvido duas vezes.
    # Baseline v2.0: no Nv.7 a AGI empata (7 × 7); no Nv.5 a Mariposa é mais ágil.
    combat = _road(creature_for("mariposa_brasa"), level=5)
    combat = act(combat, "defend")
    enemy_events = [e for e in combat.events if e.actor == "enemy" and not e.internal]
    assert len({e.action_instance_id or e.sequence for e in enemy_events}) == len(enemy_events)
    assert [(e.actor, e.round) for e in combat.events[-2:]] == [("enemy", 1), ("enemy", 2)]
    # Histórico mostra só o último turno: o Turno 1 não aparece mais.
    history = _history(combat)
    assert "<code>Turno 2</code>" in history
    assert "<code>Turno 1</code>" not in history


def test_dot_tick_is_its_own_event_and_never_a_new_creature_attack():
    combat = _road()
    player = combat.fighters["player"]
    combat.events.append(CombatEvent(0, 1, "player", "attack", "enemy", damage=10))
    combat.mechanic_events.append(
        CombatEvent(
            0, 1, "enemy", "dot:burn:tick", player.id, 8, internal=True, dot_kind="burn",
        )
    )
    history = _history(combat)
    assert "🔥 Oblek recebeu <b>8 de dano</b> por <b>Queimadura</b>." in history
    assert history.count("8 de dano") == 1


# ------------------------------------------------------------------- Resultados


def test_victory_and_defeat_use_the_three_button_shell():
    victory = render_road(
        RoadView(
            "hunt_victory", uuid4(), "Charneca da Fuligem", activity_id=uuid4(),
            creature="Cão Cinéreo", reward_lines=("✨ <code>280 XP</code>",),
        )
    )
    defeat = render_road(
        RoadView("hunt_defeat", uuid4(), "Charneca da Fuligem", activity_id=uuid4())
    )
    assert victory.text.startswith("🏆 <b>Vitória</b>")
    assert defeat.text.startswith("💀 <b>Derrota</b>")
    assert _buttons(victory) == THREE_BUTTONS
    assert _buttons(defeat) == DEFEAT_BUTTONS


def test_pvpve_defeat_in_desbravar_uses_the_same_shell():
    defeat = render_road(
        RoadView(
            "hunt_defeat", uuid4(), "Charneca da Fuligem", activity_id=uuid4(),
            combat_context="pvpve", recovery_location="Charneca da Fuligem",
        )
    )
    assert defeat.text.startswith("💀 <b>Derrota</b>")
    assert _buttons(defeat) == DEFEAT_BUTTONS


def test_galleries_discovery_reuses_the_discovery_shell():
    screen = render_road(
        RoadView(
            "exploration", uuid4(), "Ruínas do Vigia", attempt_id=uuid4(),
            result_id="explore.tdo.ruinas.galerias",
            result_text="A entrada das Galerias do Vigia foi descoberta.\n\n✨ XP · 1136",
        )
    )
    assert screen.text.startswith("🏛️ <b>Galerias do Vigia</b>\n\n<i>")
    assert "🎁 <b>Recompensas:</b>\n\n✨ <code>1136 XP</code>\n" in screen.text
    assert "🗝️ <b>Descoberta</b> · <code>Galerias do Vigia</code>" in screen.text
    assert "Cripta do Ocaso" not in screen.text and "Feito" not in screen.text
    assert screen.image_key == "dungeon.tdo.galerias_vigia"
    assert _buttons(screen) == [
        ("⚔️ Desbravar", "tdo:explore"),
        ("↩️ Retornar", "tdo:explore:back"),
        ("🏠 Menu Principal", "menu:back"),
    ]


# ------------------------------------------------------------------- Flicker


def test_same_picture_with_a_new_file_id_only_edits_the_caption():
    key = "test-asset"
    creation_handlers._PHOTO_UNIQUE_IDS[key] = "unique-1"
    message = SimpleNamespace(
        photo=[SimpleNamespace(file_id="old-file-id", file_unique_id="unique-1")]
    )
    try:
        assert creation_handlers._shows_same_photo(message, "new-file-id", key)
        other = SimpleNamespace(
            photo=[SimpleNamespace(file_id="x", file_unique_id="unique-2")]
        )
        assert not creation_handlers._shows_same_photo(other, "new-file-id", key)
    finally:
        creation_handlers._PHOTO_UNIQUE_IDS.pop(key, None)


def test_history_of_enemy_only_turn_keeps_the_player_attack_of_the_previous_turn():
    """Turno 2 sem ação do jogador: o Histórico mostra o golpe dele do Turno anterior."""
    combat = act(_road(), "attack")
    player = combat.fighters["player"]
    last_round = max(event.round for event in combat.events)
    action = next(iter(combat.enemy_actions))
    combat.events.append(
        CombatEvent(
            999, last_round + 1, "enemy", action, player.id, damage=57,
        )
    )
    player_damage = next(e.damage for e in combat.events if e.actor == "player")
    history = _history(combat)
    # Aceita o golpe crítico ("dano!") e o normal ("dano."): o crítico é sorteado.
    assert f"{player.name} causou <b>{player_damage} de dano" in history
    assert "57 de dano" in history
