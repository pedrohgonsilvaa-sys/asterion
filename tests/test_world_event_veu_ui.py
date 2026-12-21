"""Telas de A Ruptura do Véu: texto e botões da especificação v1.3.0 (sem banco)."""

from __future__ import annotations

from datetime import UTC, datetime

from asterion.application.world_event_veu_views import (
    EnemyBar,
    HistoryLine,
    NucleusLine,
    NucleusScreen,
    PanelView,
    ParticipantRow,
    ParticipantsPage,
)
from asterion.bot import world_event_veu_ui as ui


def _callbacks(screen) -> list[str]:
    return [b.callback_data for row in screen.keyboard.inline_keyboard for b in row]


def _screen(**over) -> NucleusScreen:
    base = dict(
        key="A",
        name="O Primeiro Rasgo",
        state="ATIVA",
        round_number=12,
        seconds_left=8,
        enemies=(EnemyBar("VEU-01", "Mandíbula de Vigília", 6840, 9000, False),),
        self_name="Ardan",
        self_hp=842,
        self_max_hp=1180,
        art_slots=(1, 2),
        acted=False,
        waiting=False,
        removed=False,
        telegraphs=(),
        history=(),
    )
    base.update(over)
    return NucleusScreen(**base)


def test_panel_lists_active_nuclei_without_recommending_any():
    view = PanelView(
        "active",
        datetime(2026, 11, 24, 15, tzinfo=UTC),
        None,
        "EM_ANDAMENTO",
        2,
        1122,
        True,
        None,
        (
            NucleusLine("D", "A Coluna", "derrubar uma manifestação vertical", 7, "ATIVA"),
            NucleusLine("E", "O Interior", "romper a casca de uma manifestação", 3, "ATIVA"),
        ),
    )
    screen = ui.render_panel(view)
    assert "⚔️ Fase atual · <code>2/3</code>" in screen.text
    assert "⏳ Tempo restante · <code>18:42</code>" in screen.text
    assert "Escolha um Núcleo para participar." in screen.text
    assert "👥 7 participantes" in screen.text and "<code>7" not in screen.text
    assert _callbacks(screen) == ["veu:n:D", "veu:n:E", "wev:hub"]
    assert "recomend" not in screen.text.lower()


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
        ["🏠 Menu Principal"],
    ]
    assert _callbacks(screen) == ["veu:hub", "flg:hub", "menu:back"]
    # Arte própria do menu Eventos (assets/menu/menu_eventos), não a arte genérica.
    assert screen.image_key == "menu.eventos"


CALENDAR_INTRO = (
    "<i>Os horários em que Asterion desperta, no fuso de Brasília. Acompanhe o ritmo da "
    "jornada e esteja presente quando as portas se abrirem — porque quem chega na hora certa "
    "encontra o caminho livre.</i>"
)
DAY_KEYBOARD = [
    ["📆 Segunda-feira"],
    ["📆 Terça-feira"],
    ["📆 Quarta-feira"],
    ["📆 Quinta-feira"],
    ["📆 Sexta-feira"],
    ["📆 Sábado"],
    ["📆 Domingo"],
]


def test_calendar_shows_today_in_time_order_with_the_current_state():
    """Fase C3 §22.2 (Alterações 2 §10.2): dia de hoje, eventos por horário, estado agora."""
    tuesday_noon = datetime(2026, 12, 1, 15, 30, tzinfo=UTC)  # terça, 12:30 em Brasília
    screen = ui.render_calendar(tuesday_noon)
    assert screen.text == (
        "📅 <b>Calendário</b>\n\n"
        f"{CALENDAR_INTRO}\n\n"
        "📆 <b>Terça-feira</b>\n\n"
        "<b>🕕 06:00</b>\n<code>🌅 Novo Dia</code>\n\n"
        "<b>🕚 11:00 às 12:00</b>\n<code>🏆 Arena da Vigília</code>\n\n"
        "<b>🕛 12:00 às 13:00</b>\n<code>🕳️ Ruptura do Véu</code>\n\n"
        "<b>🕖 19:00 às 20:00</b>\n<code>🏆 Arena da Vigília</code>\n\n"
        "<b>🕗 20:00 às 21:00</b>\n<code>🕳️ Ruptura do Véu</code>"
    )
    assert screen.image_key == "menu.calendario"
    assert _callbacks(screen) == [
        "wev:cal:0", "wev:cal:1", "wev:cal:2", "wev:cal:3",
        "wev:cal:4", "wev:cal:5", "wev:cal:6", "menu:back",
    ]  # fmt: skip
    labels = [[b.text for b in row] for row in screen.keyboard.inline_keyboard]
    assert labels == DAY_KEYBOARD + [["🏠 Menu Principal"]]
    wednesday = ui.render_calendar(datetime(2026, 12, 2, 23, 40, tzinfo=UTC))  # 20:40
    assert "📆 <b>Quarta-feira</b>" in wednesday.text
    assert "🕳️ <b>Ruptura" not in wednesday.text  # Ruptura só terça, quinta e sábado
    assert wednesday.text.endswith(
        "<code>⚔️ Batalha de Guildas</code>\n"
        "📝 Inscrição às 20:30 até 21:00\n<code>🟡 Abertas</code>"
    )


def test_calendar_other_day_lists_its_events_without_state():
    """Botão de dia: mostra o dia escolhido, em ordem de horário, sem Aberta/Fechada."""
    screen = ui.render_calendar(datetime(2026, 12, 1, 15, 30, tzinfo=UTC), weekday=0)
    assert screen.text == (
        "📅 <b>Calendário</b>\n\n"
        f"{CALENDAR_INTRO}\n\n"
        "📆 <b>Segunda-feira</b>\n\n"
        "<b>🕕 06:00</b>\n<code>🌅 Novo Dia</code>\n\n"
        "<b>🕚 11:00 às 12:00</b>\n<code>🏆 Arena da Vigília</code>\n\n"
        "<b>🕖 19:00 às 20:00</b>\n<code>🏆 Arena da Vigília</code>"
    )
    assert "Aberta" not in screen.text and "Fechada" not in screen.text
    sunday = ui.render_calendar(datetime(2026, 12, 1, 15, 30, tzinfo=UTC), weekday=6)
    assert sunday.text.endswith(
        "21:00 às 22:00</b>\n<code>⚔️ Batalha de Guildas</code>\n📝 Inscrição às 20:30 até 21:00"
    )


def test_nucleus_screen_follows_the_closed_combat_pattern():
    screen = ui.render_nucleus(
        _screen(
            history=(
                HistoryLine("enemy_damaged", "Mandíbula de Vigília", 312),
                HistoryLine("barrier_absorbed", "", 72),
            )
        )
    )
    text = screen.text
    assert "<code>Turno 12</code> · ⏱️ <code>00:08</code>" in text
    assert "❤️ <code>6.840/9.000</code>" in text
    assert "🟥🟥🟥🟥🟥🟥🟥⬜⬜⬜" in text
    assert "❤️ <code>842/1.180</code>" in text  # HP próprio sempre visível
    assert "📜 <b>Histórico:</b>" in text
    assert "⚔️ Mandíbula de Vigília sofreu <b>312 de dano</b>." in text
    assert "🛡️ A barreira absorveu <b>72 de dano</b>." in text
    assert "🤝" not in text  # sem suporte: seção omitida
    assert "Sua Ação" not in text and "Alterar" not in text
    assert "🧪 Consumíveis: 0/3" in text
    assert _callbacks(screen) == [
        "veu:a:atk:A:12",
        "veu:a:def:A:12",
        "veu:a:art1:A:12",
        "veu:a:art2:A:12",
        "veu:a:con:A:12",
        "veu:p:A:0",
        "veu:r:A",
        "veu:back",
    ]
    labels = [b.text for row in screen.keyboard.inline_keyboard for b in row]
    assert labels == [
        "⚔️ Atacar",
        "🛡️ Defender",
        "✨ Arte 1",
        "✨ Arte 2",
        "🧪 Consumíveis",
        "👥 Participantes",
        "🔄 Atualizar",
        "↩️ Núcleos",
    ]


def test_actions_stay_visible_after_acting_and_while_waiting():
    always = [
        "veu:a:atk:A:12",
        "veu:a:def:A:12",
        "veu:a:art1:A:12",
        "veu:a:art2:A:12",
        "veu:a:con:A:12",
        "veu:p:A:0",
        "veu:r:A",
        "veu:back",
    ]
    acted = ui.render_nucleus(_screen(acted=True, consumables_used=2))
    assert ui.ACTION_REGISTERED in acted.text and "🧪 Consumíveis: 2/3" in acted.text
    assert _callbacks(acted) == always
    waiting = ui.render_nucleus(_screen(waiting=True))
    assert "⏳ Você age a partir do próximo turno." in waiting.text
    assert _callbacks(waiting) == always
    between_rounds = ui.render_nucleus(_screen(seconds_left=0))
    assert _callbacks(between_rounds) == always


def test_removed_or_defeated_player_gets_no_actions_and_a_way_back_in():
    removed = ui.render_nucleus(_screen(removed=True, in_fight=False))
    assert _callbacks(removed) == ["veu:n:A", "veu:r:A", "veu:back"]
    assert "Entrar de novo" in removed.keyboard.inline_keyboard[0][0].text
    defeated = ui.render_nucleus(_screen(in_fight=False, reentry_seconds=75))
    assert "Reentrada em <code>01:15</code>" in defeated.text
    assert defeated.keyboard.inline_keyboard[0][0].text == "🔁 Entrar de novo · 01:15"
    assert _callbacks(defeated) == ["veu:n:A", "veu:r:A", "veu:back"]


def test_inactive_nucleus_only_offers_the_way_back():
    screen = ui.render_nucleus(_screen(state="RESOLVIDA"))
    assert _callbacks(screen) == ["veu:back"]


def test_consumable_screen_lists_items_and_returns_without_reentering():
    screen = ui.render_consumables(
        [("consumable.heal", "Poção de Cura", 2), ("consumable.warding.iv", "Resguardo", 1)],
        "A",
        12,
    )
    assert _callbacks(screen) == [
        "veu:c:A:12:consumable.heal",
        "veu:c:A:12:consumable.warding.iv",
        "veu:r:A",
    ]
    assert screen.keyboard.inline_keyboard[0][0].text == "❤️‍🩹 Poção de Cura 2"
    assert all(len(cb.encode()) <= 64 for cb in _callbacks(screen))
    empty = ui.render_consumables([], "A", 12)
    assert "não tem Consumíveis" in empty.text and _callbacks(empty) == ["veu:r:A"]


def test_consumable_errors_use_the_flagelo_texts():
    for code in (
        "consumable_limit",
        "consumable_cooldown",
        "consumable_useless",
        "consumable_no_target",
        "no_consumable",
    ):
        assert ui.error_text(code) != ui.error_text("unknown_code")
    assert "3" in ui.error_text("consumable_limit")


def test_targets_are_listed_only_for_living_enemies():
    view = _screen(
        enemies=(
            EnemyBar("VEU-01", "Mandíbula de Vigília", 10, 9000, False),
            EnemyBar("VEU-02", "Oito-Pulsos", 0, 9000, True),
            EnemyBar("VEU-03", "Costela Andante", 50, 9000, False),
        )
    )
    screen = ui.render_targets(view, "atk")
    assert "🎯 <b>Escolha o alvo</b>" in screen.text
    assert _callbacks(screen) == ["veu:t:atk:A:12:VEU-01", "veu:t:atk:A:12:VEU-03", "veu:n:A"]


def test_participants_page_has_hp_bar_and_pagination_without_effects():
    rows = tuple(ParticipantRow(f"Nome{i}", "tecelao", 390, 980) for i in range(5))
    first = ui.render_participants(ParticipantsPage("A", 0, 2, rows))
    assert first.text.count("❤️") == 5 and "🟥🟥🟥⬜⬜⬜⬜⬜⬜⬜" in first.text
    assert _callbacks(first) == ["veu:p:A:1", "veu:n:A"]
    last = ui.render_participants(ParticipantsPage("A", 1, 2, rows[:2]))
    assert _callbacks(last) == ["veu:p:A:0", "veu:n:A"]
    assert "debuff" not in first.text.lower()
    assert "· Tecelão" in first.text  # nome canônico da Classe, com acento


def test_pre_event_notices_use_the_closed_texts():
    ten = ui.render_notice(10)
    assert "Algo desconhecido está atravessando para este lado." in ten.text
    assert "⏰ O evento começa em <code>10 minutos</code>." in ten.text
    assert _callbacks(ten) == ["veu:hub"]
    assert ten.keyboard.inline_keyboard[0][0].text == "🌫️ Ver Evento"
    five = ui.render_notice(5)
    assert "O Véu está cedendo. A manifestação se aproxima." in five.text
    assert five.keyboard.inline_keyboard[0][0].text == "🌫️ Entrar no Evento"


def test_final_screens_use_victory_and_failure_texts():
    won = ui.render_panel(
        PanelView(
            "final",
            None,
            None,
            "ENCERRADO",
            3,
            0,
            True,
            victory=True,
            reward={"crowns": 1200, "xp": 300, "items": []},
            eligible=True,
        )
    )
    assert "O Véu permanece. Por enquanto." in won.text and "1.200" in won.text
    lost = ui.render_panel(PanelView("final", None, None, "ENCERRADO", 2, 0, True, victory=False))
    assert "A ruptura não foi contida a tempo." in lost.text
    assert "Coroas" not in lost.text


def test_router_registers_every_callback_family_used_by_the_screens():
    from asterion.bot.world_event_veu_handlers import veu_event_router

    router = veu_event_router(object(), object(), {})
    # wev:hub, wev:cal, hub, back, n, r, c, a, ta, t, p
    assert len(router.callback_query.handlers) == 11
