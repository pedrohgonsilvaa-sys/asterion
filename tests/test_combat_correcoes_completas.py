"""Correções completas de combate (ASTERION_CORRECOES_COMBATE_COMPLETAS)."""

from dataclasses import replace
from decimal import Decimal
from uuid import uuid4

from asterion.application.prologue import CombatView
from asterion.application.road import RoadView
from asterion.bot import combat_duel_hud as duel
from asterion.bot.combat_ui import art_cooldown_notice, render_combat
from asterion.bot.road_ui import render_road
from asterion.domain.arts import SENTINEL_ART_IDS
from asterion.domain.combat import (
    CombatEvent,
    DotState,
    act,
    allowed_actions,
)
from asterion.domain.road import (
    CREATURES,
    create_road_combat,
    creature_for,
    eligible_creature_weights,
    hunt_profile_for_location,
)

D = Decimal
ART = SENTINEL_ART_IDS["quebra_postura"]  # Arte de recarga explícita (CD2)
ART_IDS = (
    SENTINEL_ART_IDS["golpe_de_guarda"],
    ART,
    SENTINEL_ART_IDS["muralha_breve"],
)


def _road(arts=()):
    return create_road_combat(
        uuid4(), "Oblek", "sentinela", "remanescente", D(700), CREATURES[0], 3, None,
        player_level=3, active_art_ids=arts,
    )


def _road_with_arts():
    profile = hunt_profile_for_location("Estrada das Cinzas")
    creature = creature_for(eligible_creature_weights(profile, 5)[0][0])
    combat = create_road_combat(
        uuid4(), "Oblek", "sentinela", "remanescente", D(700), creature, 5, None,
        player_level=5, active_art_ids=ART_IDS,
    )
    combat.configuration_snapshot = {
        "active_arts": [{"slot": i, "art_id": art} for i, art in enumerate(ART_IDS, 1)]
    }
    return combat


def _view(combat, context="road"):
    return CombatView(uuid4(), uuid4(), uuid4(), combat, "road", 0, context=context)


def _labels(screen):
    return [b.text for row in screen.keyboard.inline_keyboard for b in row]


# ------------------------------------------------------------------ cooldown de Arte


def test_art_cd_counts_2_then_1_then_available_on_t4():
    combat = _road_with_arts()
    combat.player_actions[ART] = replace(combat.player_actions[ART], cooldown=2)
    combat = act(combat, ART, target_id="enemy")  # T1
    player = combat.fighters["player"]
    shown = []
    for _ in range(3):
        shown.append(player.cooldowns[ART] - player.opportunity)
        if ART in allowed_actions(combat):
            break
        combat = act(combat, "attack")
        player = combat.fighters["player"]
    # T2 mostra (2), T3 mostra (1), T4 já pode usar: contagem visível == bloqueio real.
    assert shown == [2, 1, 0]
    assert ART in allowed_actions(combat)
    assert player.opportunity == 4


def test_cooldown_notice_punctuation_and_plural():
    combat = _road_with_arts()
    player = combat.fighters["player"]
    player.cooldowns[ART] = player.opportunity + 1
    assert ", falta 1 turno." in art_cooldown_notice(combat, "a2")
    player.cooldowns[ART] = player.opportunity + 2
    assert ", faltam 2 turnos." in art_cooldown_notice(combat, "a2")
    assert "·" not in art_cooldown_notice(combat, "a2")


def test_art_in_cooldown_stays_as_button_in_class_trial_and_chronicle():
    for context in ("class_trial", "chronicle"):
        combat = _road_with_arts()
        combat = act(combat, ART, target_id="enemy")
        remaining = combat.fighters["player"].cooldowns[ART] - combat.fighters[
            "player"
        ].opportunity
        assert remaining > 0
        labels = _labels(render_combat(_view(combat, context=context)))
        assert any("⏳" in label and str(remaining) in label for label in labels), (
            context,
            labels,
        )


# ----------------------------------------------------------------------- Defender


def test_defender_stays_visible_as_cooldown_and_returns():
    combat = _road_with_arts()
    assert "🛡️ Defender" in _labels(render_combat(_view(combat)))
    combat = act(combat, "defend")
    assert "defend" not in allowed_actions(combat)
    labels = _labels(render_combat(_view(combat)))
    assert "⏳🛡️ Defender (1)" in labels
    assert art_cooldown_notice(combat, "defend") == (
        "Defender está em tempo de recarga, falta 1 turno."
    )
    combat = act(combat, "attack")
    assert "defend" in allowed_actions(combat)
    labels = _labels(render_combat(_view(combat)))
    assert "🛡️ Defender" in labels and "⏳🛡️ Defender (1)" not in labels
    assert art_cooldown_notice(combat, "defend") is None


# ----------------------------------------------------------------------- Histórico


def _event(combat, **fields):
    fields.setdefault("actor_entity_id", combat.fighters["player"].id)
    combat.events.append(
        CombatEvent(sequence=len(combat.events), round=1, **fields)
    )


def _history(combat):
    text = render_combat(_view(combat)).text
    return text.split("Histórico", 1)[1]


def test_history_names_the_art_and_marks_defend():
    combat = _road_with_arts()
    _event(combat, actor="player", action=ART, target="enemy", damage=79)
    _event(combat, actor="player", action="defend", target="player")
    history = _history(combat)
    assert "🛡️ Oblek usou <b>Quebra-Postura</b> e causou <b>79 de dano.</b>" in history
    assert "🛡️ Oblek se defendeu até o próximo turno." in history


def test_history_enemy_uses_its_own_emoji_never_the_sword():
    combat = _road()
    enemy = combat.fighters["enemy"]
    _event(
        combat, actor="enemy", action="bite", target="player", damage=73,
        actor_entity_id=enemy.id,
    )
    _event(combat, actor="player", action="attack", target="enemy", damage=10)
    history = _history(combat)
    line = next(row for row in history.split("\n") if enemy.name in row)
    assert line.startswith("🐺") and "⚔️" not in line


def test_history_hides_enemy_hold_and_prepare_never_names_the_art():
    combat = _road()
    enemy = combat.fighters["enemy"]
    _event(combat, actor="enemy", action="hold", actor_entity_id=enemy.id)
    _event(
        combat, actor="enemy", action="prepare:leap", target="player",
        actor_entity_id=enemy.id,
    )
    _event(combat, actor="player", action="attack", target="enemy", damage=10)
    history = _history(combat)
    assert "aguarda" not in history
    assert "prepara um golpe pesado" in history
    assert "leap" not in history.lower()


def test_player_lost_opportunity_is_reported():
    combat = _road()
    _event(combat, actor="player", action="hold")
    assert "perdeu a oportunidade" in _history(combat)


def test_dot_tick_appears_once_after_the_affected_actors_turn():
    combat = _road()
    player = combat.fighters["player"]
    _event(combat, actor="player", action="attack", target="enemy", damage=10)
    for index in range(2):  # dois ticks da mesma rodada em vítimas diferentes
        combat.mechanic_events.append(
            CombatEvent(
                sequence=index, round=1, actor="enemy" if index else "player",
                action="dot:poison:tick", target=player.id if index == 0 else "enemy",
                damage=12, internal=True, dot_kind="poison",
            )
        )
    lines = duel.history_lines(combat, "player")
    ticks = [line for line in lines if line.startswith("☣️ Oblek recebeu")]
    assert len(ticks) == len(set(ticks))
    assert "☣️ Oblek recebeu <b>12 de dano</b> por <b>Veneno</b>." in lines


def test_bleed_recoil_is_a_separate_mechanic_event():
    combat = _road()
    player = combat.fighters["player"]
    player.stats  # noqa: B018 - garante o lutador carregado
    combat.dot_states[player.id] = [
        DotState("bleed", 2, 2, D(1000), "enemy", [D(1000)] * 2, instance_id="d1")
    ]
    combat = act(combat, "attack")
    recoil = [e for e in combat.mechanic_events if e.action == "dot:bleed:recoil"]
    assert len(recoil) == 1 and recoil[0].damage > 0 and recoil[0].internal
    # O recuo não é um segundo tick do DoT.
    ticks = [e for e in combat.mechanic_events if e.action == "dot:bleed:tick"]
    assert len(ticks) <= 1


def test_dot_application_is_explained_in_the_history():
    combat = _road()
    enemy = combat.fighters["enemy"]
    _event(
        combat, actor="enemy", action="bite", target="player", damage=20,
        actor_entity_id=enemy.id, dot_kind="burn", dot_application_event_id="burn:x",
    )
    # Dano e aplicação da mesma ação numa única linha, com o emoji do ator.
    assert (
        f"🐺 {enemy.name} usou <b>Mordida Faminta</b> e causou <b>20 de dano</b> e aplicou "
        "<b>Queimadura</b> por 2 turnos com o ataque."
    ) in _history(combat)


# -------------------------------------------------------------- Barreira x ataque


def test_existing_barrier_absorbs_an_attack_before_hp():
    combat = _road()
    enemy = combat.fighters["enemy"]
    enemy.barrier = D(500)
    enemy.barrier_remaining = 3
    hp_before = enemy.hp
    combat = act(combat, "attack")
    enemy = combat.fighters["enemy"]
    event = next(e for e in combat.events if e.action == "attack")
    assert event.barrier_absorbed > 0
    assert enemy.hp == hp_before - (event.damage - event.barrier_absorbed)
    # Barreira criada depois não reescreve o ataque já resolvido.
    absorbed = event.barrier_absorbed
    combat.fighters["enemy"].barrier = D(900)
    assert next(e for e in combat.events if e.action == "attack").barrier_absorbed == absorbed


# ------------------------------------------------------------------- Resultados


def _victory(**kwargs):
    base = dict(
        activity_id=uuid4(), creature="Cão Cinéreo",
        reward_lines=(
            "✨ <code>480 XP</code>",
            "🪙 <code>30 Coroas</code>",
            "📖 <b>Aranha de Cinza</b> · <code>Estudado</code>",
        ),
    )
    base.update(kwargs)
    return RoadView("hunt_victory", uuid4(), "Charneca da Fuligem", **base)


def _buttons(screen):
    return [(b.text, b.callback_data) for row in screen.keyboard.inline_keyboard for b in row]


def test_victory_shell():
    screen = render_road(_victory())
    assert screen.text.startswith("🏆 <b>Vitória</b>\n\n<i>")
    assert "🎁 <b>Recompensas:</b>\n\n✨ <code>480 XP</code>" in screen.text
    assert "📖 <b>Aranha de Cinza</b> · <code>Estudado</code>" in screen.text
    assert "O resultado da caçada é registrado" not in screen.text
    assert screen.image_key == "local:Charneca da Fuligem"
    assert _buttons(screen) == [
        ("⚔️ Desbravar", "tdo:explore"),
        ("↩️ Retornar", "tdo:explore:back"),
        ("🏠 Menu Principal", "menu:back"),
    ]


def test_defeat_shell_is_immersive_and_keeps_adventure_open():
    screen = render_road(
        RoadView(
            "hunt_defeat", uuid4(), "Charneca da Fuligem", activity_id=uuid4(),
            recovery_brazier="Braseiro do Vento Morto", recovery_location="Charneca da Fuligem",
        )
    )
    assert screen.text.startswith("💀 <b>Derrota</b>\n\n<i>")
    assert "A exploração foi interrompida" not in screen.text
    assert screen.image_key == "tdo.brazier.vento_morto"
    assert _buttons(screen) == [
        ("🔥 Descansar", "world:rest:tdo.brazier.vento_morto"),
        ("🏠 Menu Principal", "menu:back"),
    ]


def test_crypt_discovery_screen_is_exact():
    view = RoadView(
        "exploration", uuid4(), "Charneca da Fuligem", attempt_id=uuid4(),
        result_id="explore.tdo.charneca.cripta",
        result_text="Entrada da Cripta do Ocaso encontrada.\n\n✨ XP · 616",
    )
    screen = render_road(view)
    assert screen.text == (
        "⛓️ <b>Cripta do Ocaso</b>\n\n"
        "<i>Entre pedras úmidas e corredores onde a fuligem parece ter sido enterrada junto "
        "com os mortos, uma abertura esquecida surge sob as ruínas. O ar que escapa da "
        "passagem é frio e antigo, carregando a sensação de que aquele lugar permaneceu "
        "oculto por muito tempo.</i>\n\n"
        "🎁 <b>Recompensas:</b>\n\n✨ <code>616 XP</code>\n"
        "🗝️ <b>Descoberta</b> · <code>Cripta do Ocaso</code>"
    )
    assert screen.image_key == "dungeon.tdo.cripta_ocaso"
    assert "Descoberta</b>\n" not in screen.text.split("\n\n")[0]
    labels = [label for label, _ in _buttons(screen)]
    assert labels == ["⚔️ Desbravar", "↩️ Retornar", "🏠 Menu Principal"]


def test_each_dot_instance_ticks_once_per_affected_opportunity():
    combat = _road()
    player = combat.fighters["player"]
    combat.dot_states[player.id] = [
        DotState("poison", 1, 3, D(1000), "enemy", [D(1000)], instance_id="d1")
    ]
    ticks_before = len([e for e in combat.mechanic_events if e.action == "dot:poison:tick"])
    combat = act(combat, "attack")
    ticks = [e for e in combat.mechanic_events if e.action == "dot:poison:tick"]
    assert len(ticks) - ticks_before == 1
    assert combat.dot_states[player.id][0].remaining == 2
    assert all(not e.internal or e.dot_kind for e in ticks)
    # Cada tick carrega a origem da aplicação (fonte + instância de ataque).
    assert ticks[-1].dot_source_id == "enemy"
