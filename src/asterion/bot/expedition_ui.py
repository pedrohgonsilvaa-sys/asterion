"""Telegram presentation for the Expedição (GDD §22.2, UI §48.5)."""

from __future__ import annotations

from datetime import datetime
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.expeditions import (
    ExpeditionHubView,
    ExpeditionResultView,
    ExpeditionStageNotice,
    ExpeditionView,
)
from asterion.bot.combat_ui import hp_bar
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack, tagged
from asterion.bot.ui_format import back_home
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain.expeditions import (
    EXPEDITION_TIMEZONE,
    RESULT_LABELS,
    ROSTER_MAX,
    STAGE_COUNT,
)

_IMAGE = "links"
_WEEKDAYS = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")
_BACK_TO_EXPEDITION = [InlineKeyboardButton(text="↩️ Retornar", callback_data="exp:hub")]

EXPEDITION_TEXT = (
    "A Expedição é a jornada da Guilda por uma rota perigosa das Terras do Ocaso. Toda "
    "segunda-feira, às 18:00, a Guilda parte e segue por 3 estágios de 24 horas. Cada Membro "
    f"se inscreve para a viagem, e a Expedição aceita até {ROSTER_MAX} aventureiros. Em cada "
    "estágio, os "
    "participantes escolhem entre três opções; quem não responde segue a opção padrão. A "
    "pontuação final define o resultado, as recompensas dos participantes e a parte que vai "
    "para a Tesouraria."
)

_ERRORS = {
    "no_character": "Crie um personagem antes de abrir a Expedição.",
    "no_guild": "Você precisa estar em uma Guilda.",
    "catalog_empty": "Nenhuma Expedição está disponível.",
    "not_manager": "Só o Líder ou um Oficial pode montar a Expedição.",
    "guild_dissolving": "A Guilda está em dissolução.",
    "not_member": "Esse personagem não é membro da Guilda.",
    "already_active": "A Guilda já tem uma Expedição em andamento.",
    "roster_full": f"A Expedição aceita até {ROSTER_MAX} participantes.",
    "not_found": "Esta Expedição não está mais disponível.",
    "not_in_roster": "Você não faz parte desta Expedição.",
    "stage_closed": "Este estágio já foi encerrado.",
    "already_chosen": "Você já fez sua escolha neste estágio.",
}


def error_text(code: str) -> str:
    return _ERRORS.get(code, "Não foi possível concluir essa ação.")


def _button(text: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback)


def _when(moment: datetime) -> str:
    local = moment.astimezone(EXPEDITION_TIMEZONE)
    return f"{local:%d/%m} às {local:%H:%M}"


def _crowns(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _screen(lines: list[str], rows: list[list[InlineKeyboardButton]]) -> Screen:
    return Screen("\n".join(lines), _IMAGE, InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


def _render_hub(view: ExpeditionHubView) -> Screen:
    lines = ["🚩 <b>Expedição</b>", "", f"<i>{escape(EXPEDITION_TEXT)}</i>", ""]
    if view.notice:
        lines.extend([escape(view.notice), ""])
    rows: list[list[InlineKeyboardButton]] = []
    if view.catalog_empty:
        lines.append("Nenhuma Expedição programada.")
    elif view.status == "forming":
        _forming(view, lines, rows)
    elif view.status == "active":
        _active(view, lines, rows)
    else:
        lines.append("Entre em uma Guilda para participar de Expedições.")
    if view.has_last_result:
        rows.append([_button("Último Resultado", "exp:last")])
    rows.extend(back_home("guild:root"))
    return _screen(lines, rows)


def _forming(view, lines, rows) -> None:
    # Decisão do autor 2026-11-26 §9.10: rota, Partida e Participantes, sem mínimo exibido.
    # 2026-12-18: cada jogador cuida da própria inscrição (inscrever ou retirar).
    if view.route_name:
        lines.extend([f"🧭 <b>{escape(view.route_name)}</b>", ""])
    lines.extend(
        [
            "🕕 <b>Partida</b>",
            f"📅 <code>{_when(view.starts_at)}</code>",
            "",
            f"👥 <b>Participantes</b> · <code>{view.roster_count}/{ROSTER_MAX}</code>",
            "",
        ]
    )
    selected = [entry for entry in view.roster if entry.selected]
    for entry in selected:
        lines.append(_roster_line(view, entry))
        if entry.hp is not None and entry.max_hp:
            lines.extend(
                [
                    f"❤️ <code>{_crowns(int(entry.hp))}/{_crowns(int(entry.max_hp))}</code>",
                    hp_bar(entry.hp, entry.max_hp, color="🟥"),
                ]
            )
        lines.append("")
    if view.viewer_id is not None:
        token = pack(view.viewer_id)
        if view.in_roster:
            rows.append([_button("❌ Retirar", f"exp:t:{token}")])
        elif view.roster_count >= ROSTER_MAX:
            lines.append(f"<i>A Expedição já tem {ROSTER_MAX} aventureiros.</i>")
        else:
            rows.append([_button("📝 Inscrever", f"exp:t:{token}")])


def _roster_line(view, entry) -> str:
    emoji = CLASS_EMOJI.get(entry.character_class, "👤")
    name = escape(tagged(view.guild_tag, entry.name))
    return f"{emoji} <b>{name}</b> · <code>Nv. {entry.level}</code>"


def _active(view, lines, rows) -> None:
    if view.route_name:
        lines.append(escape(view.route_name))
    lines.extend([f"Estágio · {view.stage}/{STAGE_COUNT}", f"Até · {_when(view.stage_ends)}", ""])
    if view.stage_flavor:
        lines.extend([escape(view.stage_flavor), ""])
    if not view.in_roster:
        lines.append("Você não faz parte desta Expedição.")
    elif view.answered:
        chosen = next((option for option in view.options if option.chosen), None)
        lines.append(f"Sua escolha · {escape(chosen.label)}" if chosen else "Escolha registrada.")
    else:
        lines.append("Escolha o que fazer. Sem resposta, vale a opção padrão.")
        token = pack(view.expedition_id)
        rows.extend(
            [_button(option.label, f"exp:c:{token}:{view.stage}:{option.index}")]
            for option in view.options
        )


def _render_result(view: ExpeditionResultView) -> Screen:
    # UI §48.5: Treasury and individual reward are distinct blocks.
    lines = [
        f"🚩 Expedição · {RESULT_LABELS[view.result]}",
        escape(view.route_name),
        "",
        f"📊 Pontuação · {view.score}/300",
    ]
    if view.flavor:
        lines.extend(["", escape(view.flavor)])
    if view.treasury:
        lines.extend(["", f"🏛️ Tesouraria · +{_crowns(view.treasury)} Coroas"])
    if view.eligible:
        lines.extend(["", "🎁 Recompensas", f"+{_crowns(view.crowns)} Coroas"])
        lines.extend(f"{item.quantity}x {escape(item.name)}" for item in view.items)
    return _screen(lines, [_BACK_TO_EXPEDITION])


def render_stage_notice(view: ExpeditionStageNotice) -> Screen:
    return _screen(
        [
            f"🚩 {escape(view.route_name)}",
            "",
            f"O estágio {view.stage}/{STAGE_COUNT} foi aberto. Faça sua escolha.",
        ],
        [[_button("Abrir Expedição", "exp:hub")]],
    )


def render_expedition(view: ExpeditionView | ExpeditionStageNotice) -> Screen:
    if isinstance(view, ExpeditionResultView):
        return _render_result(view)
    if isinstance(view, ExpeditionStageNotice):
        return render_stage_notice(view)
    return _render_hub(view)
