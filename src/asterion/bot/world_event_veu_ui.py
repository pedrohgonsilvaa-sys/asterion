"""Telegram: telas de A Ruptura do Véu.

Luta única no mesmo formato dos Flagelos (modelos aprovados pelo autor em 2026-12-23): as peças
comuns (jogadores, Histórico, ranking, recompensas) vêm de ``flagelo_ui``.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime, time, timedelta
from decimal import Decimal
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.flagelos import GroupMember
from asterion.application.world_event_veu_views import (
    CommunityNoticeView,
    EnemyBar,
    FallView,
    NucleusScreen,
    PanelView,
)
from asterion.bot.action_history import passive_line
from asterion.bot.combat_duel_hud import DOT_EMOJI, DOT_LABEL
from asterion.bot.combat_ui import consumable_block, hp_bar
from asterion.bot.creation_ui import Screen
from asterion.bot.flagelo_ui import (
    CONSUMABLES_PER_PAGE,
    FLEE_LABEL,
    PAGED_GROUP_MAX,
    RETURN_LABEL,
    _action_line,
    _group_blocks,
    _join,
    _ranking_blocks,
    _reward_lines,
    _spectator_blocks,
    _stat_clause,
    _with_history,
    action_rows,
    group_pages,
    ranking_rows,
)
from asterion.bot.prologue_ui import class_emoji
from asterion.bot.ui_format import (
    NEXT_LABEL,
    PREVIOUS_LABEL,
    back_home,
    event_xp_notice,
    home,
    mono,
    page_bounds,
    page_nav,
)
from asterion.bot.ui_format import rewards as rewards_block
from asterion.domain import veu_lore as lore
from asterion.domain import world_event_veu as ev
from asterion.domain.arena import ARENA_WINDOWS
from asterion.domain.calendar_cycles import RESET_TIME
from asterion.domain.guild_battle import BATTLE_START_TIME, BATTLE_WEEKDAYS
from asterion.domain.item_names import consumable_emoji, consumable_short_name
from asterion.domain.veu_bestiary import Category, creature

IMAGE = "world_events"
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
    "recharging": "Essa ação está em tempo de recarga.",
    "no_ally_target": "Não há aliado disponível para essa Arte.",
    # Consumíveis (spec do Véu §8): mesmos textos do Flagelo.
    "no_consumable": "Esse Consumível não está mais disponível.",
    "consumable_cooldown": "Consumível em recarga: aguarde uma oportunidade.",
    "consumable_useless": "Sua vida ainda não pede esse frasco.",
    "consumable_no_target": "Esse Consumível não tem efeito para remover agora.",
}


def error_text(code: str, seconds: int = 0) -> str:
    if code == "reentry_pending" and seconds:
        minutes, rest = divmod(seconds, 60)
        parts = [f"{minutes} min"] if minutes else []
        if rest:
            parts.append(f"{rest} s")
        return f"Você ainda não se recuperou. Faltam {' e '.join(parts)} para voltar à luta."
    return _ERRORS.get(code, "Não foi possível concluir essa ação.")


def _fmt(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _life(hp: int, max_hp: int, color: str, barrier: int = 0) -> str:
    bar = hp_bar(Decimal(hp), Decimal(max_hp), color=color, barrier=barrier)
    return f"❤️ <code>{_fmt(hp)}/{_fmt(max_hp)}</code>\n{bar}"


def enemy_emoji(code: str) -> str:
    return "👑" if creature(code).category is Category.BOSS else "🕳️"


def _enemy_card(enemy: EnemyBar) -> str:
    if enemy.defeated:
        return f"💀 <b>{escape(enemy.name)}</b> · caiu"
    head = f"{enemy_emoji(enemy.code)} <b>{escape(enemy.name)}</b>"
    return f"{head}\n{_life(enemy.hp, enemy.max_hp, '🟥', enemy.barrier)}"


def turn_art(enemies: Sequence[EnemyBar], number: int) -> dict:
    """Arte do turno: alterna entre os inimigos de pé e, a cada volta, entre as variantes."""
    pool = [enemy for enemy in enemies if not enemy.defeated] or list(enemies)
    if not pool:
        return {"image_key": "menu.ruptura"}
    turn = max(0, number - 1)
    enemy = pool[turn % len(pool)]
    return {
        "image_key": f"creature:{creature(enemy.code).creature_id}",
        "media_variant": turn // len(pool),
        "fallback_image_key": "menu.ruptura",
    }


def _button(text: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback)


def render_panel(view: PanelView, *, now: datetime | None = None) -> Screen:
    if view.kind == "scheduled":
        return _render_scheduled(view)
    if view.kind == "final":
        return _render_final(view)
    return _render_active(view)


# Fase C3 §20 (Alterações §H).
EVENTS_TEXT = (
    "Há dias em que Asterion não espera por ninguém. Flagelos despertam quando uma Região é "
    "pisada demais, e o Véu se rasga em horas marcadas. Quem estiver por perto decide se "
    "luta ou se assiste."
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
_CLOCKS = "🕛🕐🕑🕒🕓🕔🕕🕖🕗🕘🕙🕚"


def render_events_menu() -> Screen:
    """Menu de Eventos (Fase C3 §20 e Alterações §H): um botão por linha."""
    return Screen(
        f"🌌 <b>Eventos</b>\n\n<i>{escape(EVENTS_TEXT)}</i>",
        "menu.eventos",
        InlineKeyboardMarkup(
            inline_keyboard=[
                [_button("🕳️ Ruptura do Véu", "veu:hub")],
                [_button(*FLAGELO_ENTRY)],
                [_button("🌌 Crônica", "cr:root")],
                home(),
            ]
        ),
        "HTML",
    )


def _story(title: str, *paragraphs: str) -> str:
    return "\n\n".join([title, *(f"<i>{escape(text)}</i>" for text in paragraphs)])


def _render_scheduled(view: PanelView) -> Screen:
    """Ruptura do Véu fora do horário (Fase C3 §22.1 e §K): os horários ficam no Calendário."""
    return Screen(
        _story("🕳️ <b>Ruptura do Véu</b>", *lore.RUPTURE_TEXTS),
        "menu.ruptura",
        InlineKeyboardMarkup(inline_keyboard=back_home("wev:hub")),
        "HTML",
    )


def _clock_emoji(moment: time) -> str:
    return _CLOCKS[moment.hour % 12]


_DAY_NAMES = (
    "Segunda",
    "Terça",
    "Quarta",
    "Quinta",
    "Sexta",
    "Sábado",
    "Domingo",
)


def _day_events(day: int) -> list[tuple[time, str]]:
    """Eventos de um dia da semana (``0`` = Segunda), com horário de início para ordenar."""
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
        events.append(
            (
                BATTLE_START_TIME,
                f"<b>{_clock_emoji(BATTLE_START_TIME)} "
                f"{_window(BATTLE_START_TIME, BATTLE_DISPLAY_END)}</b>\n"
                f"⚔️ {mono('Batalha de Guildas')}",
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
    events = sorted(_day_events(day), key=lambda event: event[0])
    sections = [
        "📅 <b>Calendário</b>",
        f"<i>{escape(CALENDAR_TEXT)}</i>",
        f"📆 <b>{_DAY_NAMES[day]}:</b>\n\n" + "\n\n".join(text for _, text in events),
    ]
    # Dois botões por linha; domingo fica sozinho na última linha (pedido do autor).
    day_rows = [
        [_button(f"📆 {_DAY_NAMES[index]}", f"wev:cal:{index}")]
        if index == 6
        else [
            _button(f"📆 {_DAY_NAMES[index]}", f"wev:cal:{index}"),
            _button(f"📆 {_DAY_NAMES[index + 1]}", f"wev:cal:{index + 1}"),
        ]
        for index in range(0, 7, 2)
    ]
    return Screen(
        "\n\n".join(sections),
        "menu.calendario",
        # Molde 22: o Calendário não tem ↩️ Retornar, só 🏠 Menu Principal.
        InlineKeyboardMarkup(inline_keyboard=[*day_rows, home()]),
        "HTML",
    )


def _render_active(view: PanelView) -> Screen:
    """Ruptura aberta: a fenda, o Núcleo que espera e um botão só."""
    first = (
        lore.OPEN_FIRST
        if view.first_nucleus
        else lore.OPEN_BY_PHASE.get(view.phase, lore.OPEN_FIRST)
    )
    paragraphs = [first, *(lore.NUCLEUS_TEXTS[line.key] for line in view.nuclei[:1])]
    rows = [[_button("⚔️ Entrar na Luta", "veu:enter")]] if view.nuclei else []
    return Screen(
        _story("🕳️ <b>Ruptura do Véu</b>", *paragraphs),
        "menu.ruptura",
        InlineKeyboardMarkup(inline_keyboard=[*rows, *back_home("wev:hub")]),
        "HTML",
    )


def _render_final(view: PanelView) -> Screen:
    """Ruptura Contida (com ou sem recompensa) ou Fenda Colapsada."""
    if view.victory:
        rewarded = bool(view.eligible and view.reward)
        blocks = [
            _story(
                "🕳️ <b>Ruptura Contida</b>",
                lore.VICTORY_TEXT if rewarded else lore.NO_REWARD_TEXT,
            ),
            *_ranking_blocks(view.rankings),
        ]
        if rewarded:
            blocks.append(rewards_block(_reward_lines(view.reward)))
    else:
        blocks = [_story("🕳️ <b>Fenda Colapsada</b>", lore.COLLAPSE_TEXT)]
    return Screen(
        "\n\n".join(block for block in blocks if block),
        "menu.ruptura",
        InlineKeyboardMarkup(
            inline_keyboard=[
                *ranking_rows(view, "w"),
                *back_home("wev:hub"),
            ]
        ),
        "HTML",
    )


def render_fall(view: FallView, names: dict[str, str] | None = None) -> Screen:
    """Derrota ou Luta Abandonada. Continua vigiada: vira a tela final se o evento acabar."""
    label = RETURN_LABEL
    if view.kind == "defeat":
        # Como no Flagelo: quem caiu assiste à luta até poder voltar.
        blocks = [
            _story("💀 <b>Derrota</b>", lore.DEFEAT_TEXT),
            *([event_xp_notice(view.fallen_xp)] if view.fallen_xp else ()),
            *(_enemy_card(enemy) for enemy in view.enemies),
            *(_spectator_blocks(view) if view.group else ()),
        ]
        lines = history_lines(
            view.history,
            names or {},
            viewer=str(view.self_id or ""),
            large=len(view.group) > PAGED_GROUP_MAX,
        )
        heading = f"📜 <b>Histórico</b> · 🌐 <code>Turno {view.round_number}</code>"
        text = _with_history(blocks, heading, lines)
        if view.reentry_seconds:
            label = f"⏳{RETURN_LABEL} ({view.reentry_seconds}s)"
    else:
        text = _story("🚪 <b>Luta Abandonada</b>", lore.IDLE_TEXT)
    return Screen(
        text=text,
        keyboard=InlineKeyboardMarkup(
            inline_keyboard=[[_button(label, "veu:enter")], *back_home("veu:hub")]
        ),
        parse_mode="HTML",
        timer=f"veu:{view.event_id.hex}",
        **turn_art(view.enemies, view.round_number),
    )


# ------------------------------------------------------------------ Histórico (padrão Desbravar)

_STATS = {"ATQ": "attack", "DEF": "defense", "AGI": "agility", "PER": "perception"}


def _enemy_effects(code: str, action_key: str) -> list[str]:
    """O que o golpe aplicou, pelo kit da criatura (DoT e redução de atributo)."""
    action = next((a for a in creature(code).actions if a.key == action_key), None)
    if action is None:
        return []
    clauses = []
    if action.dot_kind and action.dot_stacks > 0:
        clauses.append(f"aplicou <b>{DOT_LABEL.get(action.dot_kind, 'dano contínuo')}</b>")
    if action.stat in _STATS and action.turns:
        clauses.append(
            _stat_clause("aplicou", _STATS[action.stat], action.magnitude, action.turns, "debuff")
        )
    return clauses


def history_lines(
    history: Sequence[dict], names: dict[str, str], *, viewer: str = "", large: bool = False
) -> list[str]:
    """Último turno. Até 10 jogadores: a ação de cada um. Acima (``large``): a soma do grupo."""

    def name_of(key: str) -> str:
        if large and key == viewer:
            return "você"
        return escape(names.get(key) or "um combatente")

    def subject(key: str) -> str:
        name = name_of(key)
        return name if names.get(key) and name != "você" else name[:1].upper() + name[1:]

    def enemy_of(item: dict) -> tuple[str, str]:
        code = item["enemy"]
        return enemy_emoji(code), escape(creature(code).name)

    actions = [item for item in history if item.get("kind") == "player_action"]
    lines: list[str] = []
    if large:
        if actions:
            total = sum(int(item.get("damage", 0)) for item in actions)
            lines.append(f"⚔️ O grupo causou <b>{_fmt(total)}.</b>")
    else:
        lines.extend(
            line for item in actions if (line := _action_line(item, name_of, "o inimigo"))
        )
    # Um golpe que acerta vários jogadores cabe em uma linha só.
    hits: dict[str, list[dict]] = {}
    for item in history:
        if item.get("kind") == "player_damaged":
            hits.setdefault(item["enemy"], []).append(item)
    for code, items in hits.items():
        items.sort(key=lambda item: item["character"] != viewer)
        icon, enemy = enemy_of(items[0])
        limit = 3 if large else len(items)
        parts = [
            f"<b>{_fmt(int(item['amount']))}</b> em {name_of(item['character'])}"
            for item in items[:limit]
        ]
        if len(items) > limit:
            parts.append(f"mais {len(items) - limit}")
        clauses = _enemy_effects(code, items[0].get("action", ""))
        tail = f" e {_join(clauses)}" if clauses else ""
        prepared = " com o golpe poderoso preparado" if items[0].get("prepared") else ""
        lines.append(f"{icon} {enemy} causou {_join(parts)}{tail}{prepared}.")
    for item in history:
        kind, key = item.get("kind"), item.get("character", "")
        if kind == "enemy_defeated":
            lines.append(f"💀 {enemy_of(item)[1]} caiu.")
        elif kind == "enemy_healed":
            icon, enemy = enemy_of(item)
            lines.append(f"{icon} {enemy} recuperou <b>{_fmt(int(item['amount']))} de HP</b>.")
        elif kind == "enemy_barrier":
            amount = _fmt(int(item.get("amount", 0)))
            lines.append(f"🔰 {enemy_of(item)[1]} recebeu <b>{amount} de Barreira</b>.")
        elif kind == "enemy_buff":
            icon, enemy = enemy_of(item)
            lines.append(f"{icon} {enemy} ficou mais forte.")
        elif large and key != viewer:
            continue
        elif kind == "player_dodged":
            lines.append(f"⚡️ {subject(key)} esquivou do golpe de {enemy_of(item)[1]}.")
        elif kind == "player_blocked":
            lines.append(f"🛡️ {subject(key)} bloqueou parte do golpe de {enemy_of(item)[1]}.")
        elif kind == "player_passive":
            target = enemy_of(item)[1] if item.get("enemy") else subject(item.get("target", key))
            lines.append(
                passive_line(
                    item["passive"], subject(key), _fmt(int(item["amount"])), target=target
                )
            )
        elif kind == "ward_blocked":
            lines.append(f"🛡️ {subject(key)} bloqueou um efeito com Resguardo.")
        elif kind == "player_regen":
            amount = _fmt(int(item["amount"]))
            lines.append(f"💧 {subject(key)} recuperou <b>{amount} de HP</b> por Orvalho.")
        elif kind == "player_dot":
            dot = item.get("dot", "")
            lines.append(
                f"{DOT_EMOJI.get(dot, '🩸')} {subject(key)} sofreu "
                f"<b>{_fmt(int(item['amount']))}</b> por {DOT_LABEL.get(dot, 'dano contínuo')}."
            )
    lines.extend(
        f"💀 {subject(item['character'])} caiu!"
        for item in history
        if item.get("kind") == "player_fallen" and (not large or item["character"] == viewer)
    )
    return lines


# ------------------------------------------------------------------ luta


def render_fight(
    view: NucleusScreen, names: dict[str, str] | None = None, page: int = 0
) -> Screen:
    """Luta em grupo, no formato dos Flagelos: inimigos, jogadores e Histórico."""
    pages = group_pages(len(view.group))
    page = min(max(page, 0), pages - 1)
    narration = lore.FIGHT_TEXTS[view.key]
    if view.advanced is not None:
        narration = lore.ADVANCE_TEXTS.get(view.advanced, narration)
    lead = enemy_emoji(view.enemies[0].code) if view.enemies else "🕳️"
    blocks = [
        f"{lead} <i>{escape(narration)}</i>",
        *(_enemy_card(enemy) for enemy in view.enemies),
        *_group_blocks(view, page),
    ]
    lines = history_lines(
        view.history,
        names or {},
        viewer=str(view.self_id),
        large=len(view.group) > PAGED_GROUP_MAX,
    )
    # Anúncio do golpe primeiro: nunca é cortado pelo limite da legenda.
    lines[0:0] = [
        f"☄️ {escape(creature(code).name)} prepara um golpe pesado." for code in view.telegraphs
    ]
    heading = f"📜 <b>Histórico</b> · 🌐 <code>Turno {view.round_number}</code>"
    rows: list[list[InlineKeyboardButton]] = []
    if view.seconds_left > 0 and not view.waiting and not view.acted:
        rows.extend(action_rows(view, "veu:a", f"{view.key}:{view.round_number}"))
    elif view.seconds_left > 0 and not view.waiting:
        # Ação já escolhida: o frasco ainda vale nesta rodada.
        rows.append(action_rows(view, "veu:a", f"{view.key}:{view.round_number}")[-1])
    if pages > 1:
        nav = [_button(PREVIOUS_LABEL, f"veu:pg:{page - 1}")] if page > 0 else []
        if page < pages - 1:
            nav.append(_button(NEXT_LABEL, f"veu:pg:{page + 1}"))
        rows.append(nav)
    rows.append([_button(FLEE_LABEL, "veu:leave")])
    return Screen(
        text=_with_history(blocks, heading, lines),
        keyboard=InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML",
        timer=f"veu:{view.event_id.hex}",
        **turn_art(view.enemies, view.round_number),
    )


def _sub_screen(view: NucleusScreen, text: str, rows) -> Screen:
    """Telas de dentro da luta (alvo, aliado, Consumíveis): mesma arte do turno."""
    return Screen(
        text=text,
        keyboard=InlineKeyboardMarkup(
            inline_keyboard=[*rows, [_button("↩️ Retornar", "veu:fight")]]
        ),
        parse_mode="HTML",
        **turn_art(view.enemies, view.round_number),
    )


def render_targets(view: NucleusScreen, action: str) -> Screen:
    """Alvo só quando há dois ou mais válidos (§21)."""
    alive = [enemy for enemy in view.enemies if not enemy.defeated]
    rows = [
        [
            _button(
                f"{enemy_emoji(enemy.code)} {enemy.name}",
                f"veu:t:{action}:{view.key}:{view.round_number}:{enemy.code}",
            )
        ]
        for enemy in alive
    ]
    blocks = [f"🕳️ <i>{escape(lore.TARGET_TEXT)}</i>", *(_enemy_card(enemy) for enemy in alive)]
    return _sub_screen(view, "\n\n".join(blocks), rows)


def render_ally_targets(
    view: NucleusScreen, allies: Sequence[GroupMember], kind: str, number: int
) -> Screen:
    rows = [
        [
            _button(
                f"{class_emoji(ally.character_class)} {ally.name}",
                f"veu:t:{kind}:{view.key}:{number}:c{ally.character_id.hex}",
            )
        ]
        for ally in allies
    ]
    blocks = [f"✨ <i>{escape(lore.ALLY_TEXT)}</i>"]
    blocks.extend(
        f"{class_emoji(ally.character_class)} <b>{escape(ally.name)}</b>\n"
        f"{_life(ally.hp, ally.max_hp, '🟩', getattr(ally, 'barrier', 0))}"
        for ally in allies
    )
    return _sub_screen(view, "\n\n".join(blocks), rows)


def render_consumables(view: NucleusScreen, options, number: int, page: int = 0) -> Screen:
    """Consumíveis (id, nome, quantidade), em páginas: ``veu:c:<chave>:<rodada>:<item>``."""
    if not options:
        return _sub_screen(view, "🧪 Você não tem Consumíveis de combate.", [])
    page, pages, start = page_bounds(len(options), page, CONSUMABLES_PER_PAGE)
    blocks = ["🧪 <b>Escolha o Consumível</b>"]
    rows: list[list[InlineKeyboardButton]] = []
    for item_id, name, quantity in options[start : start + CONSUMABLES_PER_PAGE]:
        blocks.append(consumable_block(item_id, name, quantity))
        label = f"{consumable_emoji(name)} {consumable_short_name(name)}"
        rows.append([_button(label, f"veu:c:{view.key}:{number}:{item_id}")])
    if pages > 1:
        blocks.append(f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>")
        rows.append(page_nav(page, pages, lambda target: f"veu:cp:{view.key}:{number}:{target}"))
    return _sub_screen(view, "\n\n".join(blocks), rows)


def render_community_notice(kind: str, view: CommunityNoticeView) -> Screen:
    """Avisos do grupo: abertura, Fase 2, Chefe, vitória e fenda colapsada. Sem botão."""
    art: dict = {"image_key": "menu.ruptura"}
    if kind == "open":
        text = _story("🕳️ <b>O Véu se Rasgou</b>", *lore.OPEN_NOTICE)
    elif kind == "phase2":
        text = _story("🕳️ <b>A Fenda se Aprofunda</b>", *lore.PHASE_TWO_NOTICE)
        art = turn_art(view.enemies, 1)
    elif kind == "phase3":
        boss = creature(ev.NUCLEI_BY_KEY[ev.FINAL_NUCLEUS_KEY].creature_codes[0])
        text = _story(f"👑 <b>{escape(boss.name)}</b>", *lore.BOSS_NOTICE)
        art = {
            "image_key": f"creature:{boss.creature_id}",
            "fallback_image_key": "menu.ruptura",
        }
    elif kind == "victory":
        story = _story("🕳️ <b>Ruptura Contida</b>", *lore.victory_notice(view.fighters))
        text = "\n\n".join([story, *_ranking_blocks(view.rankings)])
    elif kind == "collapse":
        text = _story("🕳️ <b>Fenda Colapsada</b>", *lore.collapse_notice(view.fighters))
    else:
        raise ValueError(kind)
    return Screen(text=text, keyboard=None, parse_mode="HTML", **art)
