"""Telas de A Ruptura do Véu: texto e botões da especificação v1.3.0 (sem banco)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from asterion.application.flagelos import GroupMember, RankingLine
from asterion.application.world_event_veu_views import (
    EnemyBar,
    NucleusLine,
    NucleusScreen,
    PanelView,
)
from asterion.bot import world_event_veu_ui as ui
from asterion.bot.flagelo_ui import visible_length
from asterion.domain import veu_lore as lore
from asterion.domain import world_event_veu as ev
from asterion.domain.veu_bestiary import creature

ME = UUID(int=1)


def _callbacks(screen) -> list[str]:
    return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


def _enemies(key="A"):
    return tuple(
        EnemyBar(code, creature(code).name, 6840, 9000, False)
        for code in ev.NUCLEI_BY_KEY[key].creature_codes
    )


def _group(size: int):
    return tuple(
        GroupMember(UUID(int=i), f"Nome{i}", "tecelao", 390, 980, i % 2 == 0)
        for i in range(1, size + 1)
    )


def _screen(**over) -> NucleusScreen:
    base = dict(
        event_id=UUID(int=99),
        key="A",
        phase=1,
        round_number=12,
        seconds_left=8,
        enemies=_enemies(),
        self_id=ME,
        self_name="Nome1",
        self_class="tecelao",
        self_hp=390,
        self_max_hp=980,
        art_slots=((1, "Impacto Resoluto"),),
        acted=False,
        waiting=False,
        telegraphs=(),
        history=(),
        group=_group(1),
    )
    base.update(over)
    return NucleusScreen(**base)


def test_open_panel_describes_the_only_nucleus_and_has_one_way_in():
    view = PanelView(
        "active",
        state="EM_ANDAMENTO",
        phase=1,
        seconds_left=1122,
        nuclei=(NucleusLine("A", "O Primeiro Rasgo", "estabilizar", 7, "ATIVA"),),
    )
    screen = ui.render_panel(view)
    assert lore.OPEN_FIRST in screen.text and lore.NUCLEUS_TEXTS["A"] in screen.text
    # Correção do autor (2026-12-23): sem o nome do Núcleo, a Fase e o relógio em linhas soltas.
    assert "O Primeiro Rasgo" not in screen.text and "18:42" not in screen.text
    assert _callbacks(screen) == ["veu:enter", "wev:hub", "menu:back"]


def test_every_nucleus_has_its_texts_and_the_fight_names_the_phase():
    words = {1: "primeira Fase", 2: "segunda Fase", 3: "última Fase"}
    for nucleus in ev.NUCLEI:
        assert lore.NUCLEUS_TEXTS[nucleus.key]
        assert words[nucleus.phase] in lore.FIGHT_TEXTS[nucleus.key]


def test_scheduled_panel_matches_the_list_layout():
    """Fase C3 §K: descrição da Ruptura, sem Próxima Ruptura; horários no Calendário."""
    view = PanelView("scheduled", datetime(2026, 11, 24, 23, tzinfo=UTC))
    screen = ui.render_panel(view)
    assert screen.text.startswith("🕳️ <b>Ruptura do Véu</b>\n\n<i>Em horas marcadas, o Véu")
    assert "Próxima Ruptura" not in screen.text
    assert screen.image_key == "menu.ruptura"
    assert _callbacks(screen) == ["wev:hub", "menu:back"]


def test_events_menu_lists_calendar_rupture_and_awakening_one_per_line():
    screen = ui.render_events_menu()
    assert screen.text.startswith("🌌 <b>Eventos</b>\n\n<i>Há dias em que Asterion")
    # Calendário saiu de Eventos e foi para o HUD principal.
    assert [[b.text for b in row] for row in screen.keyboard.inline_keyboard] == [
        ["🕳️ Ruptura do Véu"],
        ["🔥 Despertar dos Flagelos"],
        ["🔔 Crônica"],
        ["🏠 Menu Principal"],
    ]
    assert _callbacks(screen) == ["veu:hub", "flg:hub", "cr:root", "menu:back"]
    # Arte própria do menu Eventos (assets/menu/menu_eventos), não a arte genérica.
    assert screen.image_key == "menu.eventos"


CALENDAR_INTRO = (
    "<i>Os horários em que Asterion desperta, no fuso de Brasília. Acompanhe o ritmo da "
    "jornada e esteja presente quando as portas se abrirem — porque quem chega na hora certa "
    "encontra o caminho livre.</i>"
)
DAY_KEYBOARD = [
    ["📆 Segunda", "📆 Terça"],
    ["📆 Quarta", "📆 Quinta"],
    ["📆 Sexta", "📆 Sábado"],
    ["📆 Domingo"],
]


def test_calendar_shows_today_in_time_order_with_the_current_state():
    """Fase C3 §22.2 (Alterações 2 §10.2): dia de hoje, eventos por horário, estado agora."""
    tuesday_noon = datetime(2026, 12, 1, 15, 30, tzinfo=UTC)  # terça, 12:30 em Brasília
    screen = ui.render_calendar(tuesday_noon)
    assert screen.text == (
        "📅 <b>Calendário</b>\n\n"
        f"{CALENDAR_INTRO}\n\n"
        "📆 <b>Terça:</b>\n\n"
        "<b>🕕 06:00</b>\n🌅 <code>Novo Dia</code>\n\n"
        "<b>🕚 11:00 às 12:00</b>\n🏆 <code>Arena da Vigília</code>\n\n"
        "<b>🕛 12:00 às 13:00</b>\n🕳️ <code>Ruptura do Véu</code>\n\n"
        "<b>🕖 19:00 às 20:00</b>\n🏆 <code>Arena da Vigília</code>\n\n"
        "<b>🕗 20:00 às 21:00</b>\n🕳️ <code>Ruptura do Véu</code>"
    )
    assert screen.image_key == "menu.calendario"
    assert _callbacks(screen) == [
        "wev:cal:0", "wev:cal:1", "wev:cal:2", "wev:cal:3",
        "wev:cal:4", "wev:cal:5", "wev:cal:6", "menu:back",
    ]  # fmt: skip
    labels = [[b.text for b in row] for row in screen.keyboard.inline_keyboard]
    assert labels == DAY_KEYBOARD + [["🏠 Menu Principal"]]
    wednesday = ui.render_calendar(datetime(2026, 12, 2, 23, 40, tzinfo=UTC))  # 20:40
    assert "📆 <b>Quarta:</b>" in wednesday.text
    assert "🕳️ <b>Ruptura" not in wednesday.text  # Ruptura só terça, quinta e sábado
    assert wednesday.text.endswith("⚔️ <code>Batalha de Guildas</code>")
    assert "Inscrição" not in wednesday.text and "Aberta" not in wednesday.text


def test_calendar_other_day_lists_its_events_without_state():
    """Botão de dia: mostra o dia escolhido, em ordem de horário, sem Aberta/Fechada."""
    screen = ui.render_calendar(datetime(2026, 12, 1, 15, 30, tzinfo=UTC), weekday=0)
    assert screen.text == (
        "📅 <b>Calendário</b>\n\n"
        f"{CALENDAR_INTRO}\n\n"
        "📆 <b>Segunda:</b>\n\n"
        "<b>🕕 06:00</b>\n🌅 <code>Novo Dia</code>\n\n"
        "<b>🕚 11:00 às 12:00</b>\n🏆 <code>Arena da Vigília</code>\n\n"
        "<b>🕖 19:00 às 20:00</b>\n🏆 <code>Arena da Vigília</code>"
    )
    assert "Aberta" not in screen.text and "Fechada" not in screen.text
    sunday = ui.render_calendar(datetime(2026, 12, 1, 15, 30, tzinfo=UTC), weekday=6)
    assert sunday.text.endswith("21:00 às 22:00</b>\n⚔️ <code>Batalha de Guildas</code>")
    assert "Inscrição" not in sunday.text


def test_fight_follows_the_flagelo_format():
    screen = ui.render_fight(
        _screen(
            group=_group(5),
            telegraphs=("VEU-03",),
            history=(
                {"kind": "player_action", "character": str(ME), "action": "attack",
                 "damage": 312, "critical": True},
                {"kind": "player_damaged", "enemy": "VEU-01", "action": "x",
                 "character": str(ME), "amount": 53},
                {"kind": "player_damaged", "enemy": "VEU-01", "action": "x",
                 "character": str(UUID(int=2)), "amount": 40},
                {"kind": "enemy_defeated", "enemy": "VEU-02"},
            ),
        ),
        {str(ME): "Nome1", str(UUID(int=2)): "Nome2"},
    )  # fmt: skip
    text = screen.text
    assert "📜 <b>Histórico</b> · 🌐 <code>Turno 12</code>\n\n☄️ Costela Andante prepara" in text
    assert "❤️ <code>6.840/9.000</code>\n🟥🟥🟥🟥🟥🟥🟥⬜⬜⬜" in text
    assert text.count("🟩🟩🟩⬜⬜⬜⬜⬜⬜⬜") == 5  # todos com barra
    assert "💥 Nome1 causou crítico <b>312!</b>" in text
    assert "🕳️ Mandíbula de Vigília causou <b>53</b> em Nome1 e <b>40</b> em Nome2." in text
    assert "💀 Oito-Pulsos caiu." in text
    assert visible_length(text) <= 1024
    assert _callbacks(screen) == [
        "veu:a:atk:A:12", "veu:a:def:A:12", "veu:a:art1:A:12", "veu:a:con:A:12", "veu:leave",
    ]  # fmt: skip


def test_actions_stay_after_acting_and_leave_when_the_turn_closes():
    acted = _callbacks(ui.render_fight(_screen(acted=True)))
    assert acted == _callbacks(ui.render_fight(_screen()))
    for over in ({"waiting": True}, {"seconds_left": 0}):
        assert _callbacks(ui.render_fight(_screen(**over))) == ["veu:leave"]


def test_big_groups_use_pages_and_then_the_summary():
    first = ui.render_fight(_screen(group=_group(7)))
    assert "veu:pg:1" in _callbacks(first)
    second = ui.render_fight(_screen(group=_group(7)), page=1)
    assert "veu:pg:0" in _callbacks(second) and "Nome7" in second.text
    crowd = ui.render_fight(
        _screen(
            group=_group(20),
            history=tuple(
                {"kind": "player_action", "character": str(UUID(int=i)), "action": "attack",
                 "damage": 10}
                for i in range(1, 21)
            ),
        )
    )  # fmt: skip
    assert "<b>Você</b>" in crowd.text and "➕ e mais <code>14</code>" in crowd.text
    assert "⚔️ O grupo causou <b>200.</b>" in crowd.text


def test_the_picture_alternates_between_monsters_and_then_variants():
    enemies = _enemies()
    shown = [ui.turn_art(enemies, n) for n in range(1, 7)]
    assert len({a["image_key"] for a in shown[:3]}) == 3
    assert [a["media_variant"] for a in shown] == [0, 0, 0, 1, 1, 1]
    boss = [ui.turn_art(_enemies("I"), n)["media_variant"] for n in range(1, 5)]
    assert boss == [0, 1, 2, 3]


def test_a_beaten_nucleus_is_told_by_the_narration_without_a_title():
    screen = ui.render_fight(_screen(key="D", phase=2, advanced=(2, True), enemies=_enemies("D")))
    assert screen.text.startswith("🕳️ <i>A ferida se fecha com um som de osso partido")
    assert "caiu</b>" not in screen.text


def test_consumable_screen_lists_items_in_pages():
    options = [(f"consumable.heal.{i}", "Poção de Cura", 2) for i in range(6)]
    screen = ui.render_consumables(_screen(), options, 12)
    assert _callbacks(screen)[0] == "veu:c:A:12:consumable.heal.0"
    assert "veu:cp:A:12:1" in _callbacks(screen) and _callbacks(screen)[-1] == "veu:fight"
    assert all(len(cb.encode()) <= 64 for cb in _callbacks(screen))
    empty = ui.render_consumables(_screen(), [], 12)
    assert "não tem Consumíveis" in empty.text and _callbacks(empty) == ["veu:fight"]


def test_consumable_errors_use_the_flagelo_texts():
    for code in (
        "consumable_cooldown",
        "consumable_useless",
        "consumable_no_target",
        "no_consumable",
    ):
        assert ui.error_text(code) != ui.error_text("unknown_code")


def test_targets_are_listed_only_for_living_enemies():
    view = _screen(
        enemies=(
            EnemyBar("VEU-01", "Mandíbula de Vigília", 10, 9000, False),
            EnemyBar("VEU-02", "Oito-Pulsos", 0, 9000, True),
            EnemyBar("VEU-03", "Costela Andante", 50, 9000, False),
        )
    )
    screen = ui.render_targets(view, "atk")
    assert "Escolha qual delas" in screen.text and "Oito-Pulsos" not in screen.text
    assert _callbacks(screen) == ["veu:t:atk:A:12:VEU-01", "veu:t:atk:A:12:VEU-03", "veu:fight"]


def test_final_screens_use_victory_and_failure_texts():
    won = PanelView(
        "final",
        victory=True,
        reward={"crowns": 1200, "xp": 300, "items": []},
        eligible=True,
        rankings=(RankingLine("offensive", 1, "Bruno", 1150, "LUA", "vigia"),),
    )
    screen = ui.render_panel(won)
    assert "O Véu permanece. Por enquanto." in screen.text and "1.200 Coroas" in screen.text
    assert "🥇🏹 <b>[LUA] Bruno</b> · <code>1.150</code>" in screen.text
    empty = ui.render_panel(PanelView("final", victory=True, reward={}, eligible=False))
    assert lore.NO_REWARD_TEXT in empty.text and "Recompensas" not in empty.text
    lost = ui.render_panel(PanelView("final", victory=False))
    assert lost.text == f"🕳️ <b>Fenda Colapsada</b>\n\n<i>{lore.COLLAPSE_TEXT}</i>"
