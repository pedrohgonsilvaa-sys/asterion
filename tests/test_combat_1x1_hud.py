"""Molde do combate 1x1 (ASTERION_COMBATE_1X1_MOLDES_E_REGRAS_CLAUDE_v1.0)."""

from decimal import Decimal
from uuid import uuid4

import pytest

from asterion.application.prologue import CombatView
from asterion.bot import combat_duel_hud as duel
from asterion.bot.combat_ui import render_combat
from asterion.domain.combat import (
    Action,
    CombatEvent,
    DotState,
    Effect,
    act,
    active_player_key,
)
from asterion.domain.equipment_stats import EquipmentConfigurationSnapshot
from asterion.domain.road import (
    CREATURES,
    PlayerCombatantSpec,
    create_player_versus_player_combat,
    create_road_combat,
)

D = Decimal


def _road(name="Oblek"):
    return create_road_combat(
        uuid4(), name, "sentinela", "remanescente", D(700), CREATURES[0], 3, None,
        player_level=3, active_art_ids=(),
    )


def _view(combat, context="road"):
    return CombatView(uuid4(), uuid4(), uuid4(), combat, "combat", 0, context=context)


def _resolved(combat, **fields):
    combat.events.append(
        CombatEvent(
            sequence=len(combat.events), round=1, actor="player", action="attack",
            target="enemy", **fields,
        )
    )
    return combat


def _pvp(name_a="[AST] Oblek", name_b="[VEX] Rival"):
    def roster(side, name):
        return (
            PlayerCombatantSpec(
                fighter_key=f"{side}1", character_id=f"{side}-1", name=name,
                character_class="sentinela", race="remanescente", level=5, hp=D(5000),
                equipment_configuration=EquipmentConfigurationSnapshot(0), active_art_ids=(),
            ),
        )

    return create_player_versus_player_combat(
        uuid4(), roster("l", name_a), roster("r", name_b), full_hp=True
    )


def _pvp_view(combat, context):
    key = active_player_key(combat)
    return CombatView(
        uuid4(), uuid4(), uuid4(), combat, "combat", 0, context=context, combat_actor_key=key
    )


# --------------------------------------------------------------- Estado A


def test_pve_pairing_screen_is_clean_and_player_acts_first():
    combat = _road()
    assert active_player_key(combat) == "player"
    assert not combat.events  # a criatura não ataca antes do jogador
    screen = render_combat(_view(combat))
    text = screen.text
    assert "Histórico" not in text and "Turno" not in text
    assert "Causa Dano" not in text and "Reduz Dano" not in text
    assert "<b>Oblek</b>" in text and "🟩" in text
    labels = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert labels[:2] == ["⚔️ Atacar", "🛡️ Defender"]
    # ordem do molde: narrativa -> inimigo -> jogador
    assert text.index(CREATURES[0].name) < text.index("Oblek")


def test_player_action_is_the_first_resolved_event_in_desbravar():
    combat = act(_road(), "attack")
    assert combat.events[0].actor == "player"


# --------------------------------------------------------------- Estado B


def test_state_b_shows_unified_history_header_after_first_action():
    combat = act(_road(), "attack")
    text = render_combat(_view(combat)).text
    assert "📜 <b>Histórico</b>" not in text
    assert "<b>📜 Histórico</b> · 🌐 <code>Turno " in text
    assert "Histórico de Combate" not in text
    assert text.count("🌐") == 1


def test_normal_attack_and_critical_use_the_closed_conventions():
    combat = _resolved(_road(), damage=63)
    text = render_combat(_view(combat)).text
    # Ataque normal usa o emoji do botão "Atacar" (decisão do Pedro), não o da classe.
    assert "⚔️ Oblek causou <b>63 de dano.</b>" in text

    combat = _resolved(_road(), damage=110, critical=True)
    text = render_combat(_view(combat)).text
    assert "💥 <b>Crítico!</b> Oblek causou <b>110 de dano!</b>" in text
    line = next(row for row in text.split("\n") if "Crítico!" in row)
    assert "⚔️" not in line and "Crítico." not in line


def test_creature_basic_attack_uses_its_own_emoji_without_clan_tag():
    combat = _road()
    combat.events.append(
        CombatEvent(1, 1, "enemy", "bite", "player", damage=63, actor_entity_id="enemy")
    )
    combat.events.append(CombatEvent(0, 1, "player", "attack", "enemy", damage=10))
    text = render_combat(_view(combat)).text
    # O emoji do inimigo é o da criatura (nunca o ⚔️ genérico do jogador).
    name = combat.fighters["enemy"].name
    assert f"🐺 {name} usou <b>Mordida Faminta</b> e causou <b>63 de dano.</b>" in text


def test_clan_tag_comes_from_the_fighter_name_and_npcs_have_none():
    combat = _road("[AST] Oblek")
    text = render_combat(_view(combat)).text
    assert "<b>[AST] Oblek</b>" in text
    assert f"<b>{CREATURES[0].name}</b>" in text and f"[AST] {CREATURES[0].name}" not in text
    assert "<b>Oblek</b>" in render_combat(_view(_road("Oblek"))).text


# ------------------------------------------------------- barra de efeitos


def test_effect_bar_has_four_per_line_compact_format_and_no_pp():
    combat = _resolved(_road())
    enemy = combat.fighters["enemy"]
    enemy.barrier = D(63)
    enemy.barrier_remaining = 2
    enemy.effects += [
        Effect("a", "defense", D("0.12"), 2, 0, kind="buff"),
        Effect("b", "attack", D("0.10"), 2, 0, kind="debuff"),
        Effect("c", "agility", D("0.10"), 2, 0, kind="buff"),
        Effect(
            "d", "evasion", D(10), 2, 0, kind="buff", stat_modifier_mode="percentage_points"
        ),
    ]
    text = render_combat(_view(combat)).text
    assert "🔰 63 (2) 🛡️ +12% (2) ⚔️ -10% (2) 💨 +10% (2)" in text
    assert "⚡️ +10% (2)" in text
    assert "p.p." not in text and "+ " not in text.replace("<b>+", "")
    assert duel.chunk_effects(["a", "b", "c", "d", "e"]) == ["a b c d", "e"]


def test_dots_use_compact_format():
    combat = _resolved(_road())
    enemy = combat.fighters["enemy"]
    combat.dot_states[enemy.id] = [
        DotState("poison", 2, 3, D(5), "p"),
        DotState("bleed", 3, 2, D(5), "p"),
        DotState("burn", 1, 2, D(5), "p"),
    ]
    text = render_combat(_view(combat)).text
    assert "☣️ 2 (3) 🩸 3 (2) 🔥 1 (2)" in text


# ------------------------------------------------------------- Histórico


def test_history_lines_for_buffs_debuffs_barrier_heal_and_dot():
    combat = _road()
    combat.player_actions["buff"] = Action("buff", "Postura", D(0))
    combat.player_actions["heal"] = Action("heal", "Cura", D(0), heal_coefficient=D(1))
    combat.events += [
        CombatEvent(
            0, 1, "player", "buff", "player",
            applied_effect_stat="defense", applied_effect_magnitude=D("0.12"),
            applied_effect_duration=2, applied_effect_kind="buff",
        ),
        CombatEvent(
            1, 1, "player", "buff", "enemy",
            applied_effect_stat="defense", applied_effect_magnitude=D("0.10"),
            applied_effect_duration=2, applied_effect_kind="debuff",
        ),
        CombatEvent(2, 1, "player", "buff", "player", barrier_value=D(63), barrier_duration=2),
        CombatEvent(3, 1, "player", "heal", "player", effective_healing=D(95), healed=D(95)),
    ]
    combat.mechanic_events.append(
        CombatEvent(
            0, 1, "player", "dot:poison:tick", "player", 12, internal=True, dot_kind="poison"
        )
    )
    text = render_combat(_view(combat)).text
    # v1.14: Arte sem dano diz o que foi usado e o efeito, em uma linha.
    assert "⚔️ Oblek usou <b>Postura</b> e recebeu <b>+12% DEF</b> por 2 turnos." in text
    assert "⚔️ Oblek usou <b>Postura</b> e aplicou <b>-10% DEF</b> por 2 turnos." in text
    assert (
        "⚔️ Oblek usou <b>Postura</b> e recebeu <b>63 de Barreira</b> por 2 turnos."
    ) in text
    assert "✨ Oblek usou <b>Cura</b> e recuperou <b>95 de HP</b>." in text
    # Tick de DoT é evento próprio, com o dano real.
    assert "☣️ <b>Veneno</b> causou <b>12 de dano</b> em Oblek." in text


# ----------------------------------------------------------- narrativas


@pytest.mark.parametrize("kind", ["pve_fallback", "pvpve", "pvp_arena", "pvp_duel"])
def test_every_context_has_at_least_three_distinct_narratives(kind):
    assert len(set(duel.NARRATIVES[kind])) >= 3


def test_narrative_is_stable_per_combat_and_varies_between_combats():
    seen = {duel.choose_narrative("pvp_arena", uuid4()) for _ in range(60)}
    assert len(seen) >= 3
    seed = uuid4()
    assert duel.choose_narrative("pvp_arena", seed) == duel.choose_narrative("pvp_arena", seed)


@pytest.mark.parametrize(
    ("context", "marker", "forbidden"),
    [
        ("pvp_arena", "Arena da Vigília", "sem rancor"),
        ("pvp_duel", "duelo", "Arena"),
        ("pvpve", "aventureiro", "Arena"),
    ],
)
def test_pvp_contexts_use_their_own_narrative_and_clean_pairing(context, marker, forbidden):
    combat = _pvp()
    text = render_combat(_pvp_view(combat, context)).text
    assert marker in text and forbidden not in text
    assert "Histórico" not in text and "Turno" not in text
    assert "[AST] Oblek" in text and "[VEX] Rival" in text


def test_pvp_state_b_shows_history_with_turn():
    combat = _pvp()
    key = active_player_key(combat)
    combat = act(combat, "attack", actor_key=key)
    text = render_combat(_pvp_view(combat, "pvp_arena")).text
    assert "<b>📜 Histórico</b> · 🌐 <code>Turno " in text


# ------------------------------------------------- decisões do autor (v1.0+)


def test_art_lines_never_expose_the_art_name_and_critical_only_the_explosion():
    combat = _road()
    combat.player_actions["art"] = Action("art", "🏹 Disparo Preciso", D(1))
    combat.events.append(CombatEvent(0, 1, "player", "art", "enemy", damage=84))
    text = render_combat(_view(combat)).text
    assert "🏹 Oblek usou <b>Disparo Preciso</b> e causou <b>84 de dano.</b>" in text
    combat.events.append(CombatEvent(1, 1, "player", "art", "enemy", damage=140, critical=True))
    text = render_combat(_view(combat)).text
    assert (
        "💥 <b>Crítico!</b> Oblek usou <b>Disparo Preciso</b> e causou <b>140 de dano!</b>"
    ) in text


def test_aim_gain_line_and_interpor_token():
    combat = _road()
    combat.events.append(
        CombatEvent(
            0, 1, "player", "attack", "enemy", damage=10,
            path_triggers=("vigia.mira_gerada",), aim_gained=2,
        )
    )
    combat.fighters["player"].effects.append(
        Effect("interpor", "interpor_next_direct", D("0.3"), 2, 0, kind="buff")
    )
    text = render_combat(_view(combat)).text
    assert "🎯 Oblek ganhou <b>2 cargas de Mira</b>." in text
    assert "🧱 1 (2)" in text


def test_every_creature_has_three_narratives_without_local_opening():
    from asterion.bot.road_combat_text import ROAD_CREATURE_TEXT, road_narrations_for_name
    from asterion.domain.road import CREATURE_CATALOG

    for creature in CREATURE_CATALOG:
        if creature.creature_id in ROAD_CREATURE_TEXT:
            options = road_narrations_for_name(creature.name, "")
            assert len(options) == 3, creature.creature_id  # v1.24: base + 2 variantes
            assert all(not text.startswith("Em ") for text in options), creature.creature_id


def test_pvp_room_uses_the_molde_with_duel_narrative():
    combat = _pvp()
    text = render_combat(_pvp_view(combat, "pvp_room")).text
    assert "🤝" in text and "Histórico" not in text and "Turno" not in text


def test_turn_window_is_thirty_seconds():
    from asterion.domain import turn_clock

    assert turn_clock.TURN_SECONDS == 30


def test_opportunism_has_no_duration_so_it_never_enters_the_effect_bar():
    combat = _resolved(_road())
    combat.fighters["player"].character_class = "errante"
    combat.fighters["enemy"].effects.append(
        Effect("slow", "agility", D("0.10"), 2, 0, kind="debuff")
    )
    text = render_combat(_view(combat)).text
    assert "🥷" not in text and "💨 -10% (2)" in text  # só o debuff, com duração


def test_potions_in_history_say_who_used_which_potion_and_what_it_did():
    combat = _road()
    player = combat.fighters["player"].id
    combat.events.append(
        CombatEvent(
            0, 1, "player", "consumable:consumable.heal", "player", healed=D(16),
        )
    )
    combat.events.append(
        CombatEvent(
            1, 1, "player", "consumable:consumable.protection.vde.ii", "player",
            barrier_value=D(40), barrier_duration=2,
        )
    )
    text = render_combat(_view(combat)).text.split("Histórico")[1]
    assert "Oblek usou <b>Poção de Cura</b> e recuperou <b>16 de HP</b>." in text
    assert (
        "Oblek usou <b>Preparado de Proteção Enredada</b> e recebeu "
        "<b>40 de Barreira</b> por 2 turnos."
    ) in text
    assert text.count("40 de Barreira") == 1
    assert player is not None
