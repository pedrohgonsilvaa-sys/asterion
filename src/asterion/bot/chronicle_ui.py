"""Telegram screens for the Crônica, its vote, the Trilha and the Salão da Vigília."""

from __future__ import annotations

import re
from datetime import datetime
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.chronicle import (
    ChapterView,
    ChronicleNotice,
    ChronicleView,
    ClaimResult,
    HallRow,
    HallView,
    TrackView,
)
from asterion.application.chronicle_activities import ActionView, ReadingsView, TalkView
from asterion.application.chronicle_encounters import EncounterActionView, EncounterResultView
from asterion.application.cosmetic_catalog import COSMETICS_BY_ID, RARITY_EMOJI
from asterion.application.prologue import CombatView
from asterion.bot.benefits_ui import bundle_lines, granted_html
from asterion.bot.combat_ui import render_combat
from asterion.bot.creation_ui import Screen
from asterion.bot.flavor_ui import with_flavor
from asterion.bot.ui_format import (
    back_home,
    blocks,
    field,
    narrative,
    page_bounds,
    page_nav,
    points_text,
)
from asterion.domain.calendar_cycles import next_daily_reset, next_new_vigil
from asterion.domain.chronicle import (
    CHAPTER_COUNT,
    CHAPTERS_BY_NUMBER,
    CHRONICLE_COSMETICS_BY_ID,
    CHRONICLE_NAME,
    EPILOGUES,
    FREE_TRACK,
    KIND_LABELS,
    MAX_POINTS,
    MILESTONE_COUNT,
    MILESTONE_STEP,
    OPENING_TEXT,
    PREMIUM_TRACK,
    TIMEZONE,
    VOTE_FOOTER,
    VOTE_TEXTS,
    Layer,
    ObjectiveKind,
    Outcome,
    Phase,
    TrackReward,
)
from asterion.domain.engagement import Bundle
from asterion.domain.world_events import ENTRY_WINDOW, EVENT_TIMEZONE

_IMAGE = "menu.cronica"

_ERRORS = {
    "no_character": "Crie um personagem para acompanhar a Crônica.",
    "nothing_to_claim": "Ainda não há Marco para resgatar.",
    "chronicle_closed": "A Crônica não está aceitando progresso agora.",
    "chronicle_chapter_locked": "Este capítulo ainda não foi liberado.",
    "chronicle_already_concluded": "Você já concluiu este capítulo.",
    "chronicle_objectives_missing": "Ainda faltam objetivos obrigatórios deste capítulo.",
    "chronicle_gate": "A Crônica ainda não está disponível.",
    "chronicle_claim_closed": "O período de resgate da Trilha está encerrado.",
    "chronicle_vote_closed": "A votação não está aberta agora.",
    "chronicle_vote_counting": "A votação principal está sendo apurada. Tente em instantes.",
    "chronicle_vote_ineligible": "Você ainda não pode votar.",
    "chronicle_vote_invalid": "Esta opção não está disponível.",
    "chronicle_unknown": "Este capítulo não existe.",
    "chronicle_not_here": "Vá ao Local indicado na Crônica para fazer isso.",
    "chronicle_level": "Seu nível ainda não permite este Encontro.",
    "chronicle_busy": "Termine a atividade em andamento antes de enfrentar o Eco.",
    "chronicle_repeat_limit": "O Eco não rende mais pontos de Trilha hoje. Volte amanhã.",
    "chronicle_fight_over": "Este combate já terminou.",
    "group_participant_busy": "Alguém do Grupo já está em outra atividade.",
    "group_not_in_group": "Você precisa estar num Grupo para enfrentar em Grupo.",
    "group_proposer_ineligible": "Você não pode propor este Encontro agora.",
    "group_empty_eligible_roster": "Ninguém do Grupo pode entrar neste Encontro agora.",
}


def error_text(code: str) -> str:
    return _ERRORS.get(code, "Esta ação não está mais disponível.")


def _button(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _when(moment: datetime) -> str:
    return moment.astimezone(TIMEZONE).strftime("%d/%m/%Y às %H:%M")


_BACK = [_button("← Crônica", "cr:root")]


_COSMETIC_EMOJI = {"title": "🎖️", "frame": "🖼️", "appearance": "👘"}


def _mono(text: str) -> str:
    return f"<code>{escape(text)}</code>"


def _number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _frameless(cosmetic_type: str, name: str) -> str:
    # O emoji 🖼️ já diz que é Moldura: o nome vai sem a palavra.
    if cosmetic_type == "frame":
        return re.sub(r"^Moldura (?:das|da|do) ", "", name)
    return name


def _cosmetic_line(cosmetic_type: str, name: str) -> str:
    return f"{_COSMETIC_EMOJI[cosmetic_type]} {_mono(_frameless(cosmetic_type, name))}"


def reward_lines(reward: TrackReward) -> list[str]:
    """Recompensas de um Marco, uma por linha, com os materiais fixos dele."""
    bundle = Bundle(reward.crowns, reward.basics, reward.fragments)
    lines = bundle_lines(bundle, reward.region)
    if reward.cosmetic_id:
        cosmetic = CHRONICLE_COSMETICS_BY_ID[reward.cosmetic_id]
        lines.append(_cosmetic_line(cosmetic.cosmetic_type, cosmetic.name))
    return lines


# ------------------------------------------------------------------- Crônica


# Draft text (HANDOFF.md): the proposal §9 gives the rule, not the line.
ARCHIVED_TEXT = (
    "📦 Crônica Arquivada. A Crônica terminou, mas a história continua aqui: os capítulos "
    "podem ser jogados sozinho, sem pontos, voto ou recompensa, para recuperar a história "
    "e o Códice."
)


def chronicle_hud_status(view: ChronicleView) -> str:
    """Estado atual da Crônica para o HUD do Refúgio (mesmos textos do Calendário)."""
    if view.phase is Phase.UNSCHEDULED or view.calendar is None:
        return "Sem data ainda"
    if view.phase is Phase.SCHEDULED:
        return f"Começa em {_when(view.calendar.starts_at)}"
    if view.phase is Phase.ACTIVE:
        return f"Em andamento · termina em {_when(view.calendar.end_at)}"
    if view.phase in (Phase.CLOSING, Phase.RESCUE):
        return f"Encerrada · resgate da Trilha até {_when(view.calendar.rescue_ends_at)}"
    return "Arquivada"


def render_calendar(view: ChronicleView, now: datetime) -> Screen:
    """Menu → Calendário: cycles, times, Nova Vigília and the Crônica (GDD §34, §37.2)."""
    lines = [
        "🗓️ Calendário",
        "",
        f"🌅 Reset diário · {_when(next_daily_reset(now))}",
        f"🛡️ Nova Vigília · {_when(next_new_vigil(now))}",
        "",
        f"🌌 Crônica I · {CHRONICLE_NAME}",
    ]
    if view.phase is Phase.UNSCHEDULED or view.calendar is None:
        lines.append("Sem data ainda. Ela abre quando o Dia 1 for anunciado.")
    elif view.phase is Phase.SCHEDULED:
        lines.append(f"Começa em {_when(view.calendar.starts_at)}.")
    elif view.phase is Phase.ACTIVE:
        lines.append(f"Em andamento · termina em {_when(view.calendar.end_at)}.")
    elif view.phase in (Phase.CLOSING, Phase.RESCUE):
        lines.append(f"Encerrada · resgate da Trilha até {_when(view.calendar.rescue_ends_at)}.")
    else:
        lines.append("Arquivada.")
    lines.extend(["", "Horários de Brasília (America/Sao_Paulo)."])
    rows = [[_button("Crônica", "cr:root")], [_button("← Menu", "menu:back")]]
    return with_flavor(
        Screen("\n".join(lines), _IMAGE, _keyboard(rows)),
        "calendario",
        now_epoch=int(now.timestamp()),
    )


def render_chronicle(view: ChronicleView) -> Screen:
    parts: list[str] = [f"<b>🌌 Crônica I · {escape(CHRONICLE_NAME)}</b>"]
    rows: list[list[InlineKeyboardButton]] = []
    if view.phase is Phase.UNSCHEDULED or view.calendar is None:
        parts.append(
            narrative("A Crônica ainda não tem data. Ela abre quando o Dia 1 for anunciado.")
        )
    elif view.phase is Phase.SCHEDULED:
        parts.append(field("📅", "Começa em", _when(view.calendar.starts_at)))
    else:
        parts.append(narrative(OPENING_TEXT))
        if view.phase is Phase.ACTIVE:
            parts.append(
                field("📖", "Capítulos liberados", f"{view.chapters_open}/{CHAPTER_COUNT}")
                + "\n"
                + field("⏳", "Termina em", _when(view.calendar.end_at))
            )
        elif view.phase in (Phase.CLOSING, Phase.RESCUE):
            parts.append(
                "A Crônica terminou. Resgate da Trilha até "
                f"{_when(view.calendar.rescue_ends_at)}."
            )
        else:
            parts.append(narrative(ARCHIVED_TEXT))
        if not view.gate_ok and view.phase is Phase.ACTIVE:
            parts.append("A Crônica ainda não está disponível.")
        for chapter in view.chapters:
            mark = "✅" if chapter.concluded else "▫️"
            label = f"{mark} {chapter.number} · {chapter.title}"
            rows.append([_button(label, f"cr:ch:{chapter.number}")])
        if view.outcome is not None:
            parts.append(f"📜 <b>O Que Foi Respondido</b>\n{escape(EPILOGUES[view.outcome])}")
        if view.vote is not None and view.vote.round is not None:
            rows.append([_button("🗳️ Votação final", "cr:vote")])
    trail = [
        field("🧭", "Trilha", f"{view.points} pontos"),
        field("🚩", "Marco", f"{view.milestones}/{MILESTONE_COUNT}"),
    ]
    if view.claimable:
        trail.append(field("🎁", "Para resgatar", str(view.claimable)))
    parts.append("\n".join(trail))
    rows.append([_button("📜 Trilha da Crônica", "cr:trail")])
    if view.phase in (Phase.CLOSING, Phase.RESCUE, Phase.ARCHIVED):
        rows.append([_button("🏛️ Salão da Vigília", "cr:hall")])
    rows.extend(back_home("wev:hub"))
    return Screen(blocks(*parts), _IMAGE, _keyboard(rows), parse_mode="HTML")


def _objective_line(item, archived: bool = False) -> str:
    objective = item.objective
    if item.done:
        mark = "✅"
    elif item.level_locked:
        mark = f"⏳ Requer Nv. {objective.min_level} ·"
    else:
        mark = "▫️"
    optional = "" if objective.required else " · opcional"
    points = "" if archived else f" · {objective.points} pts"
    return f"{mark} {objective.title} · {KIND_LABELS[objective.kind]}{optional}{points}"



# Started elsewhere: Desbravar has its own button in the Local, a Masmorra its own menu.
_NO_BUTTON = (ObjectiveKind.DESBRAVAR, ObjectiveKind.DUNGEON, ObjectiveKind.EVENT)


def _action_data(action: ActionView) -> str:
    objective = action.objective
    verb = "talk" if objective.kind is ObjectiveKind.NPC else "read"
    return f"cr:{verb}:{objective.chapter}:{objective.objective_id[-2:].lstrip('0')}"


def _action_button(action: ActionView) -> list[InlineKeyboardButton]:
    if action.objective.kind is ObjectiveKind.NPC:
        return [_button(f"💬 Falar com {action.npc}", _action_data(action))]
    return [_button(f"🔎 {action.objective.title}", _action_data(action))]


_WEEKDAYS = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")


def _event_when(action: ActionView) -> str:
    local = action.event_at.astimezone(EVENT_TIMEZONE)
    if action.event_live:
        closes = (action.event_at + ENTRY_WINDOW).astimezone(EVENT_TIMEZONE)
        return f"acontecendo agora, entrada até {closes:%H:%M}"
    return f"{_WEEKDAYS[local.weekday()]} {local:%d/%m/%Y} às {local:%H:%M}"


def _action_line(action: ActionView) -> str:
    title = action.objective.title
    if action.objective.kind is ObjectiveKind.EVENT:
        return f"📍 {title} · {_event_when(action)} · Eventos Mundiais, versão {action.location}"
    if action.objective.kind is ObjectiveKind.NPC:
        return f"📍 {title} · {action.npc} · {action.location}"
    if action.objective.kind is ObjectiveKind.EVIDENCE:
        return f"📍 {title} · {action.points_done}/{action.points_total} · {action.location}"
    if action.objective.kind is ObjectiveKind.DUNGEON:
        if not action.dungeons:
            return f"📍 {title} · sem Masmorra liberada: Desbravar em {action.location}"
        if not action.focus:
            return f"📍 {title} · qualquer Masmorra liberada"
        return f"📍 {title} · Masmorra: {' ou '.join(action.dungeons)}"
    return f"📍 {title} · Desbravar em {action.location}"


def _fight_listed(item: EncounterActionView) -> bool:
    """Pending Encontros, and won ones while the Eco still pays Trilha today."""
    return not item.level_locked and (not item.won or item.repeat_open)


def _encounter_line(item: EncounterActionView) -> str:
    name = item.encounter.creature.name
    if item.won:
        return f"🔁 {name} · Enfrentar o Eco de novo em {item.location}"
    return f"📍 {item.objective.title} · {name} · {item.location}"


def _encounter_button(item: EncounterActionView) -> list[InlineKeyboardButton]:
    objective = item.objective
    data = f"cr:fight:{objective.chapter}:{objective.objective_id[-2:].lstrip('0')}"
    name = item.encounter.creature.name
    row = (
        [_button(f"🔁 Enfrentar o Eco de novo · {name}", data)]
        if item.won
        else [_button(f"⚔️ Enfrentar · {name}", data)]
    )
    if item.in_group:
        row.append(_button("👥 Em Grupo", data.replace("cr:fight:", "cr:gfight:", 1)))
    return row


def render_chapter(
    view: ChronicleView,
    chapter: ChapterView,
    actions: tuple[ActionView, ...] = (),
    encounters: tuple[EncounterActionView, ...] = (),
) -> Screen:
    lines = [f"🌌 Capítulo {chapter.number} · {chapter.title}", "", chapter.summary, ""]
    archived = view.phase is Phase.ARCHIVED
    lines.extend(_objective_line(item, archived) for item in chapter.objectives)
    points = "" if archived else " · 250 pts"
    lines.append(f"{'✅' if chapter.concluded else '▫️'} Conclusão do capítulo{points}")
    fights = tuple(item for item in encounters if _fight_listed(item))
    if actions or fights:
        lines.append("")
        lines.extend(_action_line(item) for item in actions)
        lines.extend(_encounter_line(item) for item in fights)
    if chapter.concluded:
        lines.extend(["", chapter.conclusion])
    rows = [
        _action_button(item)
        for item in actions
        if item.here and item.objective.kind not in _NO_BUTTON
    ]
    rows.extend(_encounter_button(item) for item in fights if item.here)
    if chapter.can_conclude:
        rows.append([_button("Concluir capítulo", f"cr:conclude:{chapter.number}")])
    rows.append(_BACK)
    return Screen("\n".join(lines), _IMAGE, _keyboard(rows))


def _back_to_chapter(chapter: int) -> list[InlineKeyboardButton]:
    return [_button(f"← Capítulo {chapter}", f"cr:ch:{chapter}")]


def render_here(
    actions: tuple[ActionView, ...], encounters: tuple[EncounterActionView, ...] = ()
) -> Screen:
    lines = ["🌌 Crônica · Neste Local", ""]
    if not actions and not encounters:
        lines.append("Nada da Crônica para fazer aqui agora.")
    lines.extend(_action_line(item) for item in actions)
    lines.extend(_encounter_line(item) for item in encounters)
    rows = [_action_button(item) for item in actions]
    rows.extend(_encounter_button(item) for item in encounters)
    rows.append([_button("🌌 Crônica", "cr:root")])
    return Screen("\n".join(lines), _IMAGE, _keyboard(rows))


def render_talk(view: TalkView) -> Screen:
    lines = [f"💬 {view.objective.title}", "", view.text]
    if view.completed_now:
        lines.extend(["", f"✅ {view.objective.title} concluído"])
    rows = [_back_to_chapter(view.objective.chapter)]
    return Screen("\n".join(lines), _IMAGE, _keyboard(rows))


def render_readings(view: ReadingsView) -> Screen:
    done = sum(item.done for item in view.points)
    lines = [f"🔎 {view.objective.title} · {done}/{len(view.points)}", f"📍 {view.location}", ""]
    if view.last_text:
        lines.extend([view.last_text, ""])
    if view.completed_now:
        lines.extend([f"✅ {view.objective.title} concluído", ""])
    lines.extend(f"{'✅' if item.done else '⚪'} {item.label}" for item in view.points)
    objective = view.objective
    slot = objective.objective_id[-2:].lstrip("0")
    rows = [
        [_button(f"Examinar · {item.label}", f"cr:read:{objective.chapter}:{slot}:{item.point_id}")]
        for item in view.points
        if not item.done
    ]
    rows.append(_back_to_chapter(objective.chapter))
    return Screen("\n".join(lines), _IMAGE, _keyboard(rows))


# ------------------------------------------------------------------ Encontros


def render_encounter(view: CombatView | EncounterResultView) -> Screen:
    """The fight itself, or its result: only XP, Trilha, Bestiário and Feito."""
    if isinstance(view, CombatView):
        return render_combat(view)
    name = view.encounter.creature.name
    back = _keyboard([_back_to_chapter(view.objective.chapter)])
    if view.helper:
        outcome = "Vitória" if view.victory else "Derrota"
        lines = [
            f"{'🏆' if view.victory else '💀'} {name} · Nv.{view.enemy_level} · {outcome}",
            "",
            "Você lutou como Ajudante: este Encontro não conta para a sua Crônica.",
        ]
        if view.recovery_location:
            lines.append(f"🔥 Você desperta em {view.recovery_location}.")
        return Screen("\n".join(lines), _IMAGE, back)
    if not view.victory:
        lines = [
            f"💀 {name} · Nv.{view.enemy_level}",
            "",
            "O Eco continua onde estava. Você não perdeu nada.",
        ]
        if view.recovery_location:
            lines.append(f"🔥 Você desperta em {view.recovery_location}.")
        lines.append("Enfrente-o de novo quando quiser.")
        return Screen("\n".join(lines), _IMAGE, back)
    lines = [f"🏆 {name} · Nv.{view.enemy_level} · Vitória", ""]
    if view.repeat:
        if view.trail_points:
            lines.append(f"🧭 Trilha da Crônica · +{view.trail_points} pontos")
        else:
            lines.append("🧭 Trilha da Crônica · limite de repetíveis já atingido")
    else:
        if view.objective_completed:
            lines.append(f"✅ {view.objective.title} concluído · {view.objective.points} pts")
        if view.xp:
            lines.append(f"✨ +{view.xp} XP")
        if view.feat:
            lines.append(f"🎖️ Feito · {view.feat}")
    if view.bestiary_stage:
        lines.append("📖 <code>Códice Atualizado</code>")
    return Screen("\n".join(lines), _IMAGE, back, parse_mode="HTML")


# ----------------------------------------------------------------------- vote


def render_notice(notice: ChronicleNotice) -> Screen:
    """Aviso privado. Só usa texto de base: título de capítulo não revela nada."""
    if notice.kind == "chapter" and notice.chapter is not None:
        chapter = CHAPTERS_BY_NUMBER[notice.chapter]
        lines = [
            "🌌 <b>Novo capítulo da Crônica</b>",
            "",
            f"📖 Capítulo {chapter.number} · {escape(chapter.title)}",
        ]
        if notice.chapter == CHAPTER_COUNT:
            lines.append("🗳️ A votação final está aberta.")
    elif notice.kind == "runoff":
        lines = [
            "🗳️ <b>Desempate da votação final</b>",
            "",
            "Houve empate. Você tem até 24h para votar entre as opções empatadas.",
        ]
    else:
        lines = [
            "📜 <b>A Crônica terminou</b>",
            "",
            "O resultado está na tela da Crônica. Resgate o que faltar na Trilha em 14 dias.",
        ]
    keyboard = _keyboard([[_button("🌌 Abrir a Crônica", "cr:root")]])
    return Screen("\n".join(lines), _IMAGE, keyboard, parse_mode="HTML")


def render_vote(view: ChronicleView, notice: str | None = None) -> Screen:
    vote = view.vote
    lines = ["🗳️ A Resposta · Votação final", ""]
    if notice:
        lines.extend([notice, ""])
    rows: list[list[InlineKeyboardButton]] = []
    if vote is None or vote.round is None:
        lines.append("A votação não está aberta agora.")
        rows.append(_BACK)
        return Screen("\n".join(lines), _IMAGE, _keyboard(rows))
    if vote.round == "runoff":
        lines.extend(["Desempate de 24h entre as opções empatadas.", ""])
    if vote.closes_at is not None:
        lines.append(f"Fecha em {_when(vote.closes_at)}.")
    if not vote.eligible:
        lines.append(
            f"Para votar: 4 de 8 capítulos concluídos ({vote.chapters_concluded}/4) e "
            f"1 objetivo da fase final ({min(vote.final_objectives, 1)}/1)."
        )
    lines.append("")
    for option in vote.options:
        texts = VOTE_TEXTS[option]
        chosen = " · seu voto" if vote.choice is option else ""
        lines.append(f"{'☑️' if chosen else '▫️'} {texts.label}{chosen}")
        lines.append(texts.text)
        if Layer.C3 in view.layers:
            lines.append(texts.c3)
        lines.append("")
        if vote.eligible:
            rows.append([_button(f"Votar · {texts.label}", f"cr:vote:{option.value}")])
    lines.append(VOTE_FOOTER)
    rows.append(_BACK)
    return Screen("\n".join(lines), _IMAGE, _keyboard(rows))


def vote_notice(option: Outcome) -> str:
    return f"Voto registrado: {VOTE_TEXTS[option].label}. Você pode mudar até o fechamento."


# --------------------------------------------------------------------- Trilha


TRAIL_TEXT = (
    "Cada passo na Crônica deixa uma marca. Cumpra objetivos, conclua capítulos e repita "
    "atividades da Crônica para ganhar pontos. A cada 100 pontos, você alcança um Marco."
)
PREMIUM_TEXT = (
    "Os Marcos Gratuitos são de todos. A Trilha da Crônica libera também os Marcos Premium "
    "desta Crônica, inclusive os já alcançados."
)
KEEPSAKE_TEXT = (
    "Lembranças de quem seguiu o Eco. Cada Marco alcançado libera um cosmético, que continua "
    "seu após o fim da Crônica."
)
FREE_TRACK_TEXT = (
    "A estrada cobra de todos, mas também devolve. A cada dois Marcos, a Crônica separa "
    "Coroas, materiais ou uma lembrança de quem esteve aqui quando as pedras voltaram a "
    "falar. Não é preciso ter a Trilha da Crônica: basta seguir o Eco e somar pontos."
)
PREMIUM_TRACK_TEXT = (
    "Nem todo Eco deixa só poeira. A cada quatro Marcos, quem tem a Trilha da Crônica recebe um "
    "Título, uma Moldura ou uma Aparência desta Crônica. São marcas de quem ouviu o pulso e "
    "seguiu em frente, sem nenhuma vantagem em combate."
)
MILESTONES_PER_PAGE = 5
_BUY = ("🛒 Comprar Trilha", "pay:t:chronicle_pass")


def _points_bar(points: int) -> str:
    filled = min(10, max(0, points) * 10 // MAX_POINTS)
    return "🟦" * filled + "⬜️" * (10 - filled)


def _progress(view: TrackView) -> str:
    return (
        f"🚩 <b>Marco</b> · {_mono(f'{view.milestones}/{MILESTONE_COUNT}')}\n"
        f"⭐ <b>Pontos</b> · {_mono(f'{_number(view.points)}/{_number(MAX_POINTS)}')}\n"
        f"{_points_bar(view.points)}"
    )


def _premium_status(view: TrackView) -> str:
    emoji, status = ("🟢", "Ativo") if view.premium else ("🔴", "Inativo")
    return f"{emoji} <b>Trilha da Crônica</b> · {_mono(status)}"


def _premium_cosmetics() -> str:
    blocks = []
    for milestone, reward in sorted(PREMIUM_TRACK.items()):
        cosmetic = COSMETICS_BY_ID[reward.cosmetic_id]
        blocks.append(
            f"{_COSMETIC_EMOJI[cosmetic.cosmetic_type]} <b>Marco {milestone}</b>\n"
            f"{RARITY_EMOJI[cosmetic.rarity]} "
            f"{_mono(_frameless(cosmetic.cosmetic_type, cosmetic.name))}"
        )
    return "\n\n".join(blocks)


def _claimed_text(result: ClaimResult) -> str:
    kinds = {item.name: item.cosmetic_type for item in CHRONICLE_COSMETICS_BY_ID.values()}
    lines = granted_html(result.granted)
    lines.extend(_cosmetic_line(kinds[name], name) for name in result.cosmetics)
    return "\n".join(["✅ <b>Recompensas Resgatadas</b>", *lines])


def render_trail(view: TrackView, result: ClaimResult | None = None) -> Screen:
    rows = []
    if view.claimable and view.can_claim:
        rows.append([_button("✨ Resgatar Disponíveis", "cr:trail:claim")])
    rows.append([_button("🎁 Marcos Gratuitos", "cr:trail:free:0")])
    rows.append([_button("💎 Marcos Premium", "cr:trail:premium:0")])
    if not view.premium:
        rows.append([_button(*_BUY)])
    rows.append([_button("🧾 Meus Pedidos", "pay:orders:pass")])
    rows.append([_button("🌌 Crônica", "cr:root")])
    rows.extend(back_home("bn:root"))
    # Logo após o resgate, o que chegou ocupa o lugar da lista de cosméticos: as duas juntas
    # passam do limite da legenda de foto do Telegram.
    detail = (
        [f"<i>{escape(KEEPSAKE_TEXT)}</i>", _premium_cosmetics()]
        if result is None
        else [_claimed_text(result)]
    )
    text = "\n\n".join(
        [
            "📜 <b>Trilha da Crônica</b>",
            f"<i>{escape(TRAIL_TEXT)}</i>",
            _progress(view),
            _premium_status(view),
            f"<i>{escape(PREMIUM_TEXT)}</i>",
            *detail,
        ]
    )
    return Screen(text, _IMAGE, _keyboard(rows), "HTML")


def render_milestones(view: TrackView, track: str, page: int = 0) -> Screen:
    """Marcos Gratuitos (``free``) ou Marcos Premium (``premium``), 5 por página."""
    free = track == "free"
    table = FREE_TRACK if free else PREMIUM_TRACK
    title = "🎁 <b>Marcos Gratuitos</b>" if free else "💎 <b>Marcos Premium</b>"
    page, pages, start = page_bounds(len(table), page, MILESTONES_PER_PAGE)
    locked = not free and not view.premium
    blocks = []
    for milestone in sorted(table)[start : start + MILESTONES_PER_PAGE]:
        if locked:
            mark = "🔒"
        elif (track, milestone) in view.claimed:
            mark = "✅"
        elif (track, milestone) in view.claimable:
            mark = "🟨"
        else:
            mark = "⬜️"
        goal = f"{_number(milestone * MILESTONE_STEP)}/{_number(MAX_POINTS)}"
        header = f"{mark} <b>Marco {milestone}</b> · {_mono(goal)}"
        blocks.append("\n".join([header, *reward_lines(table[milestone])]))
    parts = [
        title,
        f"<i>{escape(FREE_TRACK_TEXT if free else PREMIUM_TRACK_TEXT)}</i>",
        f"📄 <b>Página</b> · {_mono(f'{page + 1}/{pages}')}",
        _progress(view),
        _premium_status(view),
        *blocks,
    ]
    rows = [page_nav(page, pages, lambda number: f"cr:trail:{track}:{number}")]
    if locked:
        rows.append([_button(*_BUY)])
    rows.extend(back_home("cr:trail"))
    return Screen("\n\n".join(parts), _IMAGE, _keyboard(rows), "HTML")


# ------------------------------------------------------------ Salão da Vigília


def _hall_line(row: HallRow, *, arena: bool) -> str:
    if arena:
        reward = f" · 🎁 {row.reward_tier}" if row.reward_tier else ""
        name = f"[{row.guild_tag}] {row.name}" if row.guild_tag else row.name
        return f"{row.position}. {name} · {row.elo} · {row.rating} Renome{reward}"
    tier = _GUILD_REWARD_LABELS.get(row.reward_tier or "")
    reward = f" · 🎁 {tier}" if tier else " · 🎁 Elegível" if row.reward_eligible else ""
    points = points_text(row.points)
    return f"{row.position}. {row.name} · {points} pts · {row.matches} batalhas{reward}"


# Batalha de Guildas reward tiers (domain/guild_battle.py) and what each grants.
_GUILD_REWARD_LABELS = {
    "champion": "Campeã: Campeão da Vigília, Estandarte Invicto",
    "podium": "Pódio: Linha que Não Cedeu",
    "top10": "Top 10: Frente Firme",
    "veteran": "Veterano das Frentes",
}


def render_hall(view: HallView) -> Screen:
    lines = ["🏛️ Salão da Vigília", ""]
    if view.chronicle_id is None:
        lines.append("Nenhuma Crônica foi encerrada ainda.")
    else:
        lines.extend([f"Crônica I · {CHRONICLE_NAME}", "", "🏟️ Arena da Vigília"])
        lines.extend(_hall_line(row, arena=True) for row in view.arena)
        if not view.arena:
            lines.append("Ninguém completou a Colocação neste ciclo.")
        if view.own_arena is not None:
            lines.extend(["", "Sua posição", _hall_line(view.own_arena, arena=True)])
        lines.extend(["", "🛡️ Batalha de Guildas"])
        lines.extend(_hall_line(row, arena=False) for row in view.guilds)
        if not view.guilds:
            lines.append("Nenhuma Guilda batalhou neste ciclo.")
    return Screen(
        "\n".join(lines),
        "menu.salao_vigilia",
        _keyboard([[_button("← Classificação da Vigília", "pvp:rank")]]),
    )


def render_group_fight_over() -> Screen:
    """A luta em Grupo acabou na vez de outro integrante; o progresso já foi gravado."""
    return Screen(
        "🌌 A luta em grupo terminou.\n\nAbra a Crônica para ver o que mudou.",
        _IMAGE,
        _keyboard([[_button("🌌 Crônica", "cr:root")]]),
    )
