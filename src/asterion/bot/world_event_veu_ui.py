"""Telegram: telas de A Ruptura do Véu (textos e leiaute da especificação v1.3.0 §18–§22)."""

from __future__ import annotations

from datetime import UTC, datetime, time, timedelta
from decimal import Decimal
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.world_event_veu_views import (
    NucleusScreen,
    PanelView,
    ParticipantsPage,
)
from asterion.bot.action_history import action_line
from asterion.bot.character_surfaces_ui import CLASS_NAMES
from asterion.bot.combat_ui import hp_bar
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import back_home, home, mono
from asterion.domain import world_event_veu as ev
from asterion.domain.arena import ARENA_WINDOWS
from asterion.domain.calendar_cycles import RESET_TIME
from asterion.domain.guild_battle import (
    BATTLE_START_TIME,
    BATTLE_WEEKDAYS,
    open_registration,
)
from asterion.domain.item_names import consumable_emoji, material_emoji

IMAGE = "world_events"
OPENING_TEXT = "Uma ruptura surgiu no Véu.\nAlgo está atravessando."
CHOOSE_TEXT = "Uma ruptura surgiu no Véu.\nEscolha um Núcleo para participar."
SPECIAL_ICONS = {"A": "🌫️", "D": "🦴", "E": "🕳️"}
ACTION_REGISTERED = "✅ Ação registrada."
# Entrada de O Despertar dos Flagelos (evento permanente) na mesma tela de Eventos.
FLAGELO_ENTRY = ("🔥 Despertar dos Flagelos", "flg:hub")

_ERRORS = {
    "no_character": "Crie um personagem antes de participar do Evento.",
    "event_not_running": "O Evento não está em andamento.",
    "event_not_open": "O Evento não está aberto.",
    "entry_window_closed": "A entrada neste Evento já foi encerrada.",
    "participant_left": "Você encerrou sua participação neste Evento.",
    "nucleus_not_active": "Este Núcleo não está mais ativo.",
    "nucleus_not_available": "Este Núcleo não está disponível.",
    "reentry_pending": "Sua reentrada ainda não abriu.",
    "decision_window_closed": "A janela desta rodada já fechou.",
    "waiting_next_round": "Você poderá agir na próxima rodada.",
    "not_in_nucleus": "Você não está neste Núcleo.",
    "action_already_registered": "Sua ação desta rodada já foi registrada.",
    "no_ally_target": "Não há aliado disponível para essa Arte.",
    # Consumíveis (spec do Véu §8): mesmos textos do Flagelo.
    "no_consumable": "Esse Consumível não está mais disponível.",
    "consumable_cooldown": "Consumível em recarga: aguarde uma oportunidade.",
    "consumable_useless": "Sua vida já está cheia.",
    "consumable_no_target": "Esse Consumível não tem efeito para remover agora.",
    "consumable_limit": "Limite de 3 Consumíveis nesta luta atingido.",
}


def error_text(code: str) -> str:
    return _ERRORS.get(code, "Não foi possível concluir essa ação.")


def _fmt(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _clock(seconds: int) -> str:
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def _bar(hp: int, max_hp: int) -> str:
    return hp_bar(Decimal(hp), Decimal(max_hp), color="🟥")


def _enemy_cards(enemies) -> list[str]:
    lines: list[str] = []
    for enemy in enemies:
        lines.extend(
            [
                "",
                f"🕳️ <b>{escape(enemy.name)}</b>",
                f"❤️ <code>{_fmt(enemy.hp)}/{_fmt(enemy.max_hp)}</code>",
                _bar(enemy.hp, enemy.max_hp),
            ]
        )
    return lines


def _button(text: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback)


def _class_name(character_class: str) -> str:
    return CLASS_NAMES.get(character_class, character_class)


def _icon(key: str) -> str:
    return SPECIAL_ICONS.get(key, "🌫️")


def render_panel(view: PanelView, *, now: datetime | None = None) -> Screen:
    if view.kind == "scheduled":
        return _render_scheduled(view)
    if view.kind == "final":
        return _render_final(view)
    return _render_active(view)


# Fase C3 §20 e §22 (Alterações §H, §K e §L; Alterações 2 §10.2).
EVENTS_TEXT = (
    "Há dias em que Asterion não espera por ninguém. Flagelos despertam quando uma Região é "
    "pisada demais, e o Véu se rasga em horas marcadas. Quem estiver por perto decide se "
    "luta ou se assiste."
)
RUPTURE_TEXT = (
    "Em horas marcadas, o Véu que separa Asterion do que existe por trás dele se rasga. A "
    "fenda fica aberta por uma hora e se divide em três Fases; em cada Fase, três Núcleos de "
    "Ruptura precisam ser contidos, e quando dois deles caem, a fenda avança para a Fase "
    "seguinte.\n\n"
    "Os aventureiros entram juntos, cada ação custa Vigor e as decisões são rápidas: o Véu não "
    "espera quem hesita. Quem cai pode voltar à luta depois de dois minutos, e quem ajuda a "
    "conter pelo menos duas Fases leva a sua parte da recompensa.\n\n"
    "Se a hora acabar antes, a Ruptura se fecha sozinha, e o que atravessou fica por aqui."
)
# Molde 22 (texto copiado sem alteração).
CALENDAR_TEXT = (
    "Os horários em que Asterion desperta, no fuso de Brasília. Acompanhe o ritmo da jornada "
    "e esteja presente quando as portas se abrirem — porque quem chega na hora certa encontra "
    "o caminho livre."
)
# Calendário (Alterações 2 §10.2): fim exibido da Batalha de Guildas. O código ainda não
# encerra a Batalha às 22:00; a regra entra em PR próprio (decisão do autor 2026-12-04).
BATTLE_DISPLAY_END = time(22, 0)
# Inscrição: abre 30 min antes do início e fecha às 21:00 (regra v1.40, PR próprio).
REGISTRATION_OPENS = time(20, 30)
_CLOCKS = "🕛🕐🕑🕒🕓🕔🕕🕖🕗🕘🕙🕚"
_BACK_EVENTS = [InlineKeyboardButton(text="↩️ Retornar", callback_data="wev:hub")]


def render_events_menu() -> Screen:
    """Menu de Eventos (Fase C3 §20 e Alterações §H): um botão por linha."""
    return Screen(
        f"🌌 <b>Eventos</b>\n\n<i>{escape(EVENTS_TEXT)}</i>",
        "menu.eventos",
        InlineKeyboardMarkup(
            inline_keyboard=[
                [_button("🕳️ Ruptura do Véu", "veu:hub")],
                [_button(*FLAGELO_ENTRY)],
                home(),
            ]
        ),
        "HTML",
    )


def _render_scheduled(view: PanelView) -> Screen:
    """Ruptura do Véu fora do horário (Fase C3 §22.1 e §K): os horários ficam no Calendário."""
    return Screen(
        f"🕳️ <b>Ruptura do Véu</b>\n\n<i>{escape(RUPTURE_TEXT)}</i>",
        "menu.ruptura",
        InlineKeyboardMarkup(inline_keyboard=back_home("wev:hub")),
        "HTML",
    )


def _clock_emoji(moment: time) -> str:
    return _CLOCKS[moment.hour % 12]


_DAY_NAMES = (
    "Segunda-feira",
    "Terça-feira",
    "Quarta-feira",
    "Quinta-feira",
    "Sexta-feira",
    "Sábado",
    "Domingo",
)


def _day_events(day: int, now: datetime) -> list[tuple[time, str]]:
    """Eventos de um dia da semana (``0`` = Segunda), com horário de início para ordenar."""
    local = now.astimezone(ev.EVENT_TIMEZONE)
    is_today = local.weekday() == day
    # Molde 22: hora em negrito numa linha e o nome do evento em monoespaçado na seguinte.
    events: list[tuple[time, str]] = [
        (
            RESET_TIME,
            f"<b>{_clock_emoji(RESET_TIME)} {RESET_TIME:%H:%M}</b>\n🌅 {mono('Novo Dia')}",
        )
    ]
    if day in ev.SCHEDULE_WEEKDAYS:
        for start in ev.SCHEDULE_TIMES:
            end = _end_of(start, ev.DEADLINE)
            events.append(
                (
                    start,
                    f"<b>{_clock_emoji(start)} {_window(start, end)}</b>\n"
                    f"🕳️ {mono('Ruptura do Véu')}",
                )
            )
    for start, end in ARENA_WINDOWS:
        events.append(
            (
                start,
                f"<b>{_clock_emoji(start)} {_window(start, end)}</b>\n"
                f"🏆 {mono('Arena da Vigília')}",
            )
        )
    if day in BATTLE_WEEKDAYS:
        inscription = f"📝 Inscrição às {REGISTRATION_OPENS:%H:%M} até {BATTLE_START_TIME:%H:%M}"
        if is_today:
            is_open = open_registration(now) is not None
            dot, status = ("🟡", "Abertas") if is_open else ("🔴", "Fechadas")
            inscription += f"\n{dot} {mono(status)}"
        events.append(
            (
                BATTLE_START_TIME,
                f"<b>{_clock_emoji(BATTLE_START_TIME)} "
                f"{_window(BATTLE_START_TIME, BATTLE_DISPLAY_END)}</b>\n"
                f"⚔️ {mono('Batalha de Guildas')}\n{inscription}",
            )
        )
    return events


def _window(start: time, end: time) -> str:
    return f"{start:%H:%M} às {end:%H:%M}"


def _end_of(start: time, length: timedelta) -> time:
    return (datetime.combine(datetime.min.date(), start) + length).time()


def render_calendar(now: datetime | None = None, weekday: int | None = None) -> Screen:
    """Calendário (Fase C3 §22.2; Alterações 2 §10.2): um dia da semana por tela.

    ``weekday`` (0 = Segunda) vem dos botões do teclado; sem ele, mostra o dia de hoje.
    Os eventos saem em ordem de horário. O estado (Aberta/Fechada) só aparece no dia de hoje.
    """
    now = now or datetime.now(UTC)
    today = now.astimezone(ev.EVENT_TIMEZONE).weekday()
    day = today if weekday is None else weekday
    events = sorted(_day_events(day, now), key=lambda event: event[0])
    sections = [
        "📅 <b>Calendário</b>",
        f"<i>{escape(CALENDAR_TEXT)}</i>",
        f"📆 <b>{_DAY_NAMES[day]}</b>\n\n" + "\n\n".join(text for _, text in events),
    ]
    # Um botão por linha, com o nome completo do dia (pedido do autor, 2026-12-18).
    day_rows = [[_button(f"📆 {_DAY_NAMES[index]}", f"wev:cal:{index}")] for index in range(7)]
    return Screen(
        "\n\n".join(sections),
        "menu.calendario",
        # Molde 22: o Calendário não tem ↩️ Retornar, só 🏠 Menu Principal.
        InlineKeyboardMarkup(inline_keyboard=[*day_rows, home()]),
        "HTML",
    )


def _render_active(view: PanelView) -> Screen:
    running = view.state == ev.EventState.EM_ANDAMENTO.value
    lines = [
        "🌫️ <b>A Ruptura do Véu</b>",
        "",
        "⏱️ Evento em andamento" if running else "⏱️ Evento aberto",
        f"⚔️ Fase atual · <code>{view.phase}/{ev.PHASE_COUNT}</code>",
        f"⏳ Tempo restante · <code>{_clock(view.seconds_left)}</code>",
        "",
        *escape(CHOOSE_TEXT if running else OPENING_TEXT).split("\n"),
    ]
    rows: list[list[InlineKeyboardButton]] = []
    if view.nuclei:
        lines.extend(["", "🌫️ Núcleos Ativos"])
        for line in view.nuclei:
            lines.extend(
                [
                    "",
                    f"{_icon(line.key)} {escape(line.name)}",
                    f"👥 {line.participants} participantes",
                    f"🎯 {escape(line.objective.capitalize())}",
                ]
            )
            rows.append([_button(f"{_icon(line.key)} {line.name}", f"veu:n:{line.key}")])
    rows.append(_BACK_EVENTS)
    return Screen(
        "\n".join(lines),
        "menu.ruptura",
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
    )


def _render_final(view: PanelView) -> Screen:
    victory = view.victory
    lines = ["🌫️ <b>A Ruptura do Véu</b>", ""]
    if victory:
        lines.extend(
            [
                "A abertura começa a se fechar.",
                "",
                "As criaturas que ainda estavam do outro lado desaparecem da margem da ruptura.",
                "",
                "Por alguns instantes, o lugar parece normal.",
                "",
                "Então uma última fissura se fecha como uma ferida.",
                "",
                "<b>O Véu permanece. Por enquanto.</b>",
            ]
        )
    else:
        lines.extend(
            [
                "A ruptura não foi contida a tempo.",
                "",
                "A manifestação desaparece da vista, mas não se fecha completamente.",
                "",
                "<b>O Véu permanece aberto em algum lugar que vocês não conseguem alcançar.</b>",
            ]
        )
    reward = view.reward or {}
    if view.eligible and reward:
        lines.extend(["", f"🪙 Coroas · <code>{_fmt(int(reward.get('crowns', 0)))}</code>"])
        lines.append(f"✨ XP · <code>{_fmt(int(reward.get('xp', 0)))}</code>")
        for item in reward.get("items", ()):
            name = str(item["name"])
            lines.append(f"{material_emoji(name, '📦')} {escape(name)} {item['quantity']}")
    rows = [_BACK_EVENTS]
    return Screen(
        "\n".join(lines),
        "menu.ruptura",
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
    )


def render_nucleus(view: NucleusScreen) -> Screen:
    lines = [
        f"{_icon(view.key)} <b>{escape(view.name)}</b>",
        "",
        f"🌐 <code>Turno {view.round_number}</code> · ⏱️ <code>{_clock(view.seconds_left)}</code>",
    ]
    lines.extend(_enemy_cards(view.enemies))
    lines.extend(
        [
            "",
            f"🧙 <b>{escape(view.self_name)}</b>",
            f"❤️ <code>{_fmt(view.self_hp)}/{_fmt(view.self_max_hp)}</code>",
            _bar(view.self_hp, view.self_max_hp),
        ]
    )
    if view.telegraphs:
        names = ", ".join(escape(_enemy_name(view, code)) for code in view.telegraphs)
        lines.extend(["", f"⚠️ <i>{names} prepara um ataque.</i>"])
    if view.support:
        lines.extend(["", "🤝 <b>Suporte:</b>"])
        for entry in view.support:
            lines.append(_support_line(entry))
    if view.history:
        lines.extend(["", "📜 <b>Histórico:</b>"])
        for entry in view.history:
            lines.append(_history_line(entry))
    rows: list[list[InlineKeyboardButton]] = []
    active = view.state == ev.NucleusState.ATIVA.value
    key = view.key
    rn = view.round_number
    if active and view.in_fight:
        # Spec do Véu §10: quem está na luta vê sempre os botões (inclusive depois de agir).
        if view.waiting:
            lines.extend(["", "⏳ Você age a partir do próximo turno."])
        elif view.acted:
            lines.extend(["", ACTION_REGISTERED])
        lines.extend(["", f"🧪 Consumíveis: {view.consumables_used}/{view.consumable_limit}"])
        rows.append([_button("⚔️ Atacar", f"veu:a:atk:{key}:{rn}")])
        rows.append([_button("🛡️ Defender", f"veu:a:def:{key}:{rn}")])
        for slot in view.art_slots:
            rows.append([_button(f"✨ Arte {slot}", f"veu:a:art{slot}:{key}:{rn}")])
        rows.append([_button("🧪 Consumíveis", f"veu:a:con:{key}:{rn}")])
        rows.append([_button("👥 Participantes", f"veu:p:{key}:0")])
        rows.append([_button("🔄 Atualizar", f"veu:r:{key}")])
    elif active:
        # Removido por AFK ou derrotado: sem ação; "Entrar de novo" (derrotado: com a contagem).
        label = "🔁 Entrar de novo"
        if view.reentry_seconds > 0:
            clock = _clock(view.reentry_seconds)
            label += f" · {clock}"
            lines.extend(["", f"💀 Você caiu. Reentrada em <code>{clock}</code>."])
        rows.append([_button(label, f"veu:n:{key}")])
        rows.append([_button("🔄 Atualizar", f"veu:r:{key}")])
    rows.append([_button("↩️ Núcleos", "veu:back")])
    return Screen("\n".join(lines), IMAGE, InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


def render_consumables(options, key: str, number: int) -> Screen:
    """Escolha do Consumível (id, nome, quantidade): ``veu:c:<chave>:<rodada>:<item>``."""
    rows = [
        [
            _button(
                f"{consumable_emoji(name)} {name} {quantity}",
                f"veu:c:{key}:{number}:{item_id}",
            )
        ]
        for item_id, name, quantity in options
    ]
    rows.append([_button("↩️ Retornar", f"veu:r:{key}")])
    text = (
        "🧪 <b>Escolha o Consumível</b>" if options else "🧪 Você não tem Consumíveis de combate."
    )
    return Screen(text, IMAGE, InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


_SUPPORT_TEXT = {
    "heal": ("✨", "cura", ""),
    "barrier": ("🕸️", "ergue barreira", "em "),
    "protection": ("🛡️", "protege", ""),
}


def _support_line(entry) -> str:
    """Só o que foi registrado; sem valores (adendo C: o resultado vai ao Histórico)."""
    who = escape(entry.source)
    if entry.kind == "attack":
        return f"⚔️ {who} <b>ataca</b>."
    if entry.kind == "defend":
        return f"🛡️ {who} <b>defende</b>."
    if entry.kind == "consumable":
        item = f" {escape(entry.target)}" if entry.target else ""
        icon = consumable_emoji(entry.target) if entry.target else "🧪"
        return f"{icon} {who} <b>usa</b>{item}."
    icon, verb, preposition = _SUPPORT_TEXT[entry.kind]
    target = escape(entry.target) if entry.target else "todos os aliados"
    return f"{icon} {escape(entry.source)} <b>{verb}</b> {preposition}{target}."


def _enemy_name(view: NucleusScreen, code: str) -> str:
    return next((enemy.name for enemy in view.enemies if enemy.code == code), code)


def _history_line(entry) -> str:
    if entry.kind == "player_action":
        return action_line(entry.name, entry.action, entry.label, entry.amount, entry.effects) or ""
    if entry.kind == "barrier_absorbed":
        return f"🛡️ A barreira absorveu <b>{_fmt(entry.amount)} de dano</b>."
    return f"⚔️ {escape(entry.name)} sofreu <b>{_fmt(entry.amount)} de dano</b>."


def render_targets(view: NucleusScreen, action: str) -> Screen:
    """Alvo só quando há dois ou mais válidos (§21)."""
    rows = [
        [_button(f"🕳️ {enemy.name}", f"veu:t:{action}:{view.key}:{view.round_number}:{enemy.code}")]
        for enemy in view.enemies
        if not enemy.defeated
    ]
    rows.append([_button("↩️ Retornar", f"veu:n:{view.key}")])
    text = "\n".join(
        [
            "🕳️ <i>As frestas do Véu se agitam, e cada forma do Núcleo busca uma brecha. "
            "Escolha qual delas vai receber o golpe.</i>",
            *_enemy_cards([enemy for enemy in view.enemies if not enemy.defeated]),
        ]
    )
    return Screen(text, IMAGE, InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


def render_ally_targets(page: ParticipantsPage, kind: str, round_number: int) -> Screen:
    """Alvo aliado de uma Arte de suporte: participantes do Núcleo, 5 por página (§20, §21)."""
    key = page.key
    rows = [
        [
            _button(
                f"{row.name} · {_fmt(row.hp)}/{_fmt(row.max_hp)}",
                f"veu:t:{kind}:{key}:{round_number}:c{row.character_id.hex}",
            )
        ]
        for row in page.rows
        if row.character_id is not None
    ]
    nav = []
    if page.page > 0:
        nav.append(_button("⬅️ Anterior", f"veu:ta:{kind}:{key}:{round_number}:{page.page - 1}"))
    if page.page < page.pages - 1:
        nav.append(_button("➡️ Próxima", f"veu:ta:{kind}:{key}:{round_number}:{page.page + 1}"))
    if nav:
        rows.append(nav)
    rows.append([_button("↩️ Retornar", f"veu:n:{key}")])
    text = (
        "✨ <i>Seus companheiros resistem em volta do Núcleo. Escolha quem vai receber a sua "
        "Arte antes que a brecha se feche.</i>"
    )
    return Screen(text, IMAGE, InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


def render_participants(page: ParticipantsPage) -> Screen:
    lines = ["👥 <b>Participantes</b>"]
    for row in page.rows:
        lines.extend(
            [
                "",
                f"🌫️ {escape(row.name)} · {escape(_class_name(row.character_class))}",
                f"❤️ {_fmt(row.hp)}/{_fmt(row.max_hp)}",
                _bar(row.hp, row.max_hp),
            ]
        )
    nav = []
    if page.page > 0:
        nav.append(_button("⬅️ Anterior", f"veu:p:{page.key}:{page.page - 1}"))
    if page.page < page.pages - 1:
        nav.append(_button("➡️ Próxima", f"veu:p:{page.key}:{page.page + 1}"))
    rows = [nav] if nav else []
    rows.append([_button("↩️ Retornar", f"veu:n:{page.key}")])
    return Screen("\n".join(lines), IMAGE, InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


def render_notice(minutes: int) -> Screen:
    """Avisos pré-evento (adendo B): informam, não recomendam."""
    if minutes == 10:
        quote = "Uma ruptura surgiu no Véu. Algo desconhecido está atravessando para este lado."
        button = "🌫️ Ver Evento"
    else:
        quote = "O Véu está cedendo. A manifestação se aproxima."
        button = "🌫️ Entrar no Evento"
    text = (
        "🌫️ <b>A Ruptura do Véu</b>\n\n"
        f"<i>{escape(quote)}</i>\n\n"
        f"⏰ O evento começa em <code>{minutes} minutos</code>."
    )
    return Screen(
        text,
        IMAGE,
        InlineKeyboardMarkup(inline_keyboard=[[_button(button, "veu:hub")]]),
        "HTML",
    )
