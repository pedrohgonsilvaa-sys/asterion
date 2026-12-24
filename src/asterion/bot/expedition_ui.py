"""Telegram presentation for the Expedição (GDD §22.2, UI §48.5; telas do autor, 2026-12-24)."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.expedition_views import (
    ExpeditionBossNotice,
    ExpeditionCancelledNotice,
    ExpeditionCommunityNotice,
    ExpeditionFighterDamage,
    ExpeditionHubView,
    ExpeditionNoticeView,
    ExpeditionResultView,
    ExpeditionRoomView,
    ExpeditionRosterEntry,
    ExpeditionStageNotice,
    ExpeditionView,
)
from asterion.application.oaths import OathCombatView
from asterion.bot.combat_ui import ExpeditionCombatCallback, hp_bar
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import guild_title, pack, tagged
from asterion.bot.oath_ui import FightSkin, render_fight
from asterion.bot.oath_ui import render_targets as render_fight_targets
from asterion.bot.ui_format import back_home
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain.expedition_catalog import EXPEDITION_ROUTE_CATALOG
from asterion.domain.expeditions import (
    EXPEDITION_TIMEZONE,
    MIN_ACTIVE_STAGES,
    RESULT_LABELS,
    ROSTER_MAX,
    ROSTER_MIN,
    STAGE_COUNT,
    ExpeditionResult,
)
from asterion.domain.item_names import material_emoji

_IMAGE = "links"
_MEDALS = ("🥇", "🥈", "🥉")
_HOME = [InlineKeyboardButton(text="🏠 Menu Principal", callback_data="menu:back")]
_BOSS_EMOJI = {
    route.route_id: route.boss.emoji for route in EXPEDITION_ROUTE_CATALOG if route.boss
}

EXPEDITION_TEXT = (
    "Sua Guilda vai deixar os muros para trás e seguir por três dias onde o mapa já não ajuda. "
    "A cada dia, uma escolha. A cada escolha, um caminho sem volta."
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
    "fight_started": "A luta já começou, e não dá mais para entrar ou sair da sala.",
    "boss_gone": "Essa luta já terminou.",
    "not_down": "Você ainda está de pé. Só quem caiu pode abandonar a luta.",
}


def error_text(code: str) -> str:
    return _ERRORS.get(code, "Não foi possível concluir essa ação.")


def _slug(route_id: str) -> str:
    return route_id.removeprefix("expedition.")


def boss_image_key(route_id: str) -> str:
    return f"expedition.chefe.{_slug(route_id)}"


def community_image(images, route_id: str) -> str | None:
    """Arte do aviso do grupo: a do chefe; sem ela, a da rota; sem ela, a da Guilda."""
    slug = _slug(route_id)
    keys = (boss_image_key(route_id), f"expedition.rota.{slug}", "menu.guilda")
    return next((images[key] for key in keys if images.get(key)), None)


def _button(text: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback)


def _hour(moment: datetime) -> str:
    return f"{moment.astimezone(EXPEDITION_TIMEZONE):%H:%M}"


def _when(moment: datetime) -> str:
    return f"{moment.astimezone(EXPEDITION_TIMEZONE):%d/%m} às {_hour(moment)}"


def _number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _screen(
    lines: list[str],
    rows: list[list[InlineKeyboardButton]],
    image: str = _IMAGE,
    timer: str | None = None,
) -> Screen:
    return Screen(
        "\n".join(lines).rstrip(),
        image,
        InlineKeyboardMarkup(inline_keyboard=rows) if rows else None,
        "HTML",
        timer=timer,
        fallback_image_key=_IMAGE if image != _IMAGE else None,
    )


def _card(
    tag: str | None,
    entry: ExpeditionRosterEntry,
    *,
    mark: str = "",
    level: bool = True,
    down: bool = False,
) -> list[str]:
    emoji = CLASS_EMOJI.get(entry.character_class, "👤")
    title = f"{mark}{emoji} <b>{escape(tagged(tag, entry.name))}</b>"
    lines = [f"{title} · <code>Nv. {entry.level}</code>" if level else title]
    if entry.hp is not None and entry.max_hp:
        hp = 0 if down else entry.hp
        heart = "💀" if down else "❤️"
        lines.append(f"{heart} <code>{_number(int(hp))}/{_number(int(entry.max_hp))}</code>")
        lines.append(hp_bar(hp, entry.max_hp))
    return [*lines, ""]


def _group(
    tag: str | None, entries: Iterable[ExpeditionRosterEntry], *, marks: bool = True
) -> list[str]:
    """👥 Grupo · n/m, com ✅ em quem já escolheu (ou entrou) e ⏳ em quem falta."""
    entries = tuple(entries)
    done = sum(entry.answered for entry in entries)
    count = f"{done}/{len(entries)}" if marks else str(len(entries))
    lines = [f"👥 <b>Grupo</b> · <code>{count}</code>", ""]
    for entry in entries:
        lines.extend(
            _card(tag, entry, mark=("✅" if entry.answered else "⏳") if marks else "")
        )
    return lines


# ------------------------------------------------------------------------ viagem


def _render_hub(view: ExpeditionHubView) -> Screen:
    rows: list[list[InlineKeyboardButton]] = []
    image = _IMAGE
    if view.status == "active":
        lines = _active(view, rows)
    else:
        lines = ["🚩 <b>Expedição</b>", "", f"<i>{escape(EXPEDITION_TEXT)}</i>", ""]
        if view.notice:
            lines.extend([escape(view.notice), ""])
        if view.catalog_empty:
            lines.append("Nenhuma Expedição programada.")
        elif view.status == "forming":
            _forming(view, lines, rows)
        else:
            lines.append("Entre em uma Guilda para participar de Expedições.")
        if view.has_last_result:
            rows.append([_button("📜 Último Resultado", "exp:last")])
    route = next((row for row in EXPEDITION_ROUTE_CATALOG if row.name == view.route_name), None)
    if route is not None:
        image = f"expedition.rota.{_slug(route.route_id)}"
    rows.extend(back_home("guild:root"))
    return _screen(lines, rows, image)


def _forming(view: ExpeditionHubView, lines, rows) -> None:
    # 2026-12-18: cada jogador cuida da própria inscrição (inscrever ou retirar).
    if view.route_name:
        lines.extend([f"🧭 <b>{escape(view.route_name)}</b>", ""])
    if view.route_lore:
        lines.extend([f"<i>{escape(view.route_lore)}</i>", ""])
    lines.append(f"📅 <b>Partida</b> · <code>{_when(view.starts_at)}</code>")
    if view.final_at is not None:
        lines.append(f"⚔️ <b>Final</b> · <code>{_when(view.final_at)}</code>")
    lines.extend(
        ["", f"👥 <b>Participantes</b> · <code>{view.roster_count}/{ROSTER_MAX}</code>", ""]
    )
    for entry in view.roster:
        if entry.selected:
            lines.extend(_card(view.guild_tag, entry))
    if view.viewer_id is not None:
        token = pack(view.viewer_id)
        if view.in_roster:
            rows.append([_button("❌ Retirar", f"exp:t:{token}")])
        elif view.roster_count >= ROSTER_MAX:
            lines.append(f"<i>A Expedição já tem {ROSTER_MAX} aventureiros.</i>")
        else:
            rows.append([_button("📝 Inscrever", f"exp:t:{token}")])


def _active(view: ExpeditionHubView, rows) -> list[str]:
    lines = [f"🚩 <b>{escape(view.route_name or 'Expedição')}</b>", ""]
    if view.stage_flavor:
        lines.extend([f"<i>{escape(view.stage_flavor)}</i>", ""])
    lines.extend(
        [
            f"🗺️ <b>Estágio</b> · <code>{view.stage}/{STAGE_COUNT}</code>",
            f"⏳ <b>Limite</b> · <code>{_when(view.stage_ends)}</code>",
            "",
            *_group(view.guild_tag, view.roster),
        ]
    )
    if view.in_roster and not view.answered:
        token = pack(view.expedition_id)
        rows.extend(
            [
                _button(
                    f"{option.emoji} {option.label}",
                    f"exp:c:{token}:{view.stage}:{option.index}",
                )
            ]
            for option in view.options
        )
    return lines


# ------------------------------------------------------------------------- chefe


def _render_room(view: ExpeditionRoomView) -> Screen:
    lines = [f"{view.boss_emoji} <b>{escape(view.boss_name)}</b>", ""]
    if view.fighting:
        text = (
            "A luta já começou, e o caminho se fechou atrás de quem entrou. Daqui só dá para "
            "ouvir o som das armas e esperar notícias."
        )
        lines.extend([f"<i>{text}</i>", "", *_group(view.guild_tag, view.members, marks=False)])
    else:
        lines.extend(
            [
                f"<i>{escape(view.text)}</i>",
                "",
                f"⏳ <b>Início</b> · <code>{_hour(view.starts_at)}</code>",
                "",
                *_group(view.guild_tag, view.members),
            ]
        )
    rows: list[list[InlineKeyboardButton]] = []
    if view.in_roster and not view.fighting:
        rows.append(
            [
                _button("🚪 Sair da Sala", "exp:leave")
                if view.ready
                else _button("⚔️ Entrar na Luta", "exp:boss")
            ]
        )
    rows.extend(back_home("guild:root"))
    return _screen(
        lines, rows, boss_image_key(view.route_id), f"expedition_room:{view.expedition_id.hex}"
    )


def _skin(view: OathCombatView) -> FightSkin:
    route_id = view.round.trial_name
    return FightSkin(
        icon=_BOSS_EMOJI.get(route_id, "☄️"),
        timer="expedition_fight",
        image=boss_image_key(route_id),
        callback=ExpeditionCombatCallback,
        resume="exp:go",
        leave="exp:out",
    )


def render_targets(view: OathCombatView, action_index: int) -> Screen | None:
    return render_fight_targets(view, action_index, _skin(view))


def render_abandon_confirm() -> Screen:
    text = (
        "Você caiu, mas a luta ainda não acabou. Se sair agora, seus aliados continuam sem você, "
        "e a vitória deles ainda vale para você."
    )
    return _screen(
        ["⚠️ <b>Abandonar Luta</b>", "", f"<i>{text}</i>"],
        [[_button("🏳️ Abandonar Luta", "exp:outy")], [_button("↩️ Retornar", "exp:go")]],
    )


def render_fight_over() -> Screen:
    """A mensagem de luta que ficou para trás: leva ao resultado."""
    return _screen(
        ["⚔️ <b>Luta Encerrada</b>", "", "<i>O último golpe foi dado, e a poeira baixou.</i>"],
        [[_button("📜 Ver Resultado", "exp:last")], _HOME],
    )


# --------------------------------------------------------------------- conclusão


def _damage_lines(damage: Iterable[ExpeditionFighterDamage]) -> list[str]:
    return [
        f"{_MEDALS[index] if index < len(_MEDALS) else '⚔️'} <b>{escape(row.name)}</b> · "
        f"<code>{_number(row.damage)}</code>"
        for index, row in enumerate(damage)
    ]


def _render_result(view: ExpeditionResultView) -> Screen:
    won = view.won if view.won is not None else view.result is not ExpeditionResult.FAILED
    title = "🏆 <b>Expedição Concluída</b>" if won else "💀 <b>Expedição Fracassada</b>"
    lines = [title, ""]
    if view.flavor:
        lines.extend([f"<i>{escape(view.flavor)}</i>", ""])
    summary: list[str] = []
    # Derrota que já virou Fracassada não repete a palavra do título.
    if view.result is not ExpeditionResult.FAILED:
        summary.append(f"{'🚩' if won else '📉'} <b>Expedição {RESULT_LABELS[view.result]}</b>")
    if view.eligible or not view.in_roster or view.result is ExpeditionResult.FAILED:
        summary.append(f"📊 <b>Pontos da Viagem</b> · <code>{view.score}/300</code>")
    if view.treasury:
        summary.append(f"🏛️ <b>Tesouraria</b> · <code>+{_number(view.treasury)} Coroas</code>")
    lines.extend(summary)
    if view.damage and (view.eligible or not view.in_roster):
        lines.extend(["", "⚔️ <b>Dano Causado:</b>", "", *_damage_lines(view.damage)])
    if view.eligible:
        lines.extend(["", "🎁 <b>Recompensas:</b>", ""])
        if view.xp:
            lines.append(f"⭐ <code>{_number(view.xp)} XP</code>")
        lines.append(f"🪙 <code>{_number(view.crowns)} Coroas</code>")
        lines.extend(
            f"{material_emoji(item.name)} <code>{item.quantity} {escape(item.name)}</code>"
            for item in view.items
        )
    elif view.in_roster:
        lines.extend(["", f"<i>{_no_reward(view)}</i>"])
    image = boss_image_key(view.route_id) if view.won is not None else _IMAGE
    return _screen(lines, back_home("exp:hub"), image)


def _no_reward(view: ExpeditionResultView) -> str:
    if view.active_stages < MIN_ACTIVE_STAGES:
        return (
            "A estrada divide seus achados com quem ajudou a escolher o caminho. Você decidiu em "
            f"{view.active_stages} dos {STAGE_COUNT} dias, e só quem decide em pelo menos "
            f"{MIN_ACTIVE_STAGES} recebe a sua parte."
        )
    return "Desta vez a estrada não deixou nada para dividir, e a Guilda volta de mãos vazias."


# ------------------------------------------------------------------------ avisos


def render_stage_notice(view: ExpeditionStageNotice) -> Screen:
    return _screen(
        [
            f"🚩 <b>{escape(view.route_name)}</b>",
            "",
            f"O estágio {view.stage}/{STAGE_COUNT} foi aberto. Faça sua escolha.",
        ],
        [[_button("🚩 Abrir Expedição", "exp:hub")]],
    )


def _render_cancelled() -> Screen:
    text = (
        "A Guilda esperou no portão até a última tocha apagar, mas faltou gente para encarar a "
        f"estrada. São necessários pelo menos {ROSTER_MIN} participantes para partir."
    )
    return _screen(["🚩 <b>Expedição Cancelada</b>", "", f"<i>{text}</i>"], [])


def _render_boss_notice(view: ExpeditionBossNotice) -> Screen:
    if view.started:
        return _screen(
            [
                f"⚔️ <b>{escape(view.boss_name)}</b>",
                "",
                f"<i>{escape(view.text)}</i>",
                "",
                "A luta começou. Todos escolhem ao mesmo tempo, em turnos de 30 segundos.",
            ],
            [[_button("⚔️ Lutar", "exp:go")], _HOME],
        )
    return _screen(
        [
            "⚔️ <b>Fim do Caminho</b>",
            "",
            f"<i>{escape(view.text.format(boss=view.boss_name))}</i>",
            "",
            f"⏳ <b>Início</b> · <code>Hoje às {_hour(view.starts_at)}</code>",
        ],
        [[_button("⚔️ Entrar na Luta", "exp:boss")], _HOME],
    )


def render_community_notice(view: ExpeditionCommunityNotice) -> str:
    """Avisos do grupo do Telegram: o chefe apareceu, caiu ou venceu a Guilda."""
    text = escape(view.text).format(
        guild=f"<b>{escape(tagged(view.guild_tag, view.guild_name))}</b>",
        route=f"<b>{escape(view.route_name)}</b>",
        boss=escape(view.boss_name),
    )
    title = {
        "won": "🏆 <b>Expedição Concluída</b>",
    }.get(view.kind, "💀 <b>Expedição Fracassada</b>")
    if view.kind == "found":
        title = guild_title(view.guild_symbol, view.guild_tag, view.guild_name)
        body = "\n\n".join(f"<i>{part}</i>" for part in text.split("\n\n"))
    else:
        body = f"<i>{text}</i>"
    lines = [title, "", body, ""]
    for entry in view.members:
        lines.extend(_card(view.guild_tag, entry, level=False, down=view.kind == "lost"))
    if view.kind == "found":
        lines.append(f"⏳ <b>A luta começa às</b> <code>{_hour(view.starts_at)}</code>.")
    if view.kind == "won":
        lines.extend([f"🚩 <b>Expedição {RESULT_LABELS[view.result]}:</b>", ""])
        lines.extend(
            f"{_MEDALS[index] if index < len(_MEDALS) else '⚔️'} "
            f"<code>{escape(tagged(view.guild_tag, row.name))}</code>"
            for index, row in enumerate(view.damage)
        )
    return "\n".join(lines).rstrip()


def render_expedition(view: ExpeditionView | ExpeditionNoticeView) -> Screen:
    if isinstance(view, OathCombatView):
        return render_fight(view, _skin(view))
    if isinstance(view, ExpeditionRoomView):
        return _render_room(view)
    if isinstance(view, ExpeditionResultView):
        return _render_result(view)
    if isinstance(view, ExpeditionStageNotice):
        return render_stage_notice(view)
    if isinstance(view, ExpeditionCancelledNotice):
        return _render_cancelled()
    if isinstance(view, ExpeditionBossNotice):
        return _render_boss_notice(view)
    return _render_hub(view)
