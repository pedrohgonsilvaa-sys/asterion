"""Telegram: telas de O Despertar dos Flagelos (especificação V1.0.0 §17 e §18).

Mesmo padrão visual do HUD de combate compartilhado do Véu (``world_event_veu_ui``): barra
``hp_bar`` do combate, números com ponto de milhar, ``<code>`` para valores. Sem arte própria
ainda (imagens pendentes): usa a arte genérica de Eventos.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from decimal import Decimal
from html import escape, unescape
from re import sub
from types import SimpleNamespace
from uuid import UUID

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.combat_names import tagged_label
from asterion.application.flagelos import (
    CombatScreen,
    CombatStatus,
    GroupMember,
    HubView,
    NoticeView,
    OutcomeView,
    RankingLine,
)
from asterion.bot.action_history import passive_line
from asterion.bot.combat_duel_hud import (
    DOT_EMOJI,
    DOT_LABEL,
    STAT_LABEL,
    chunk_effects,
    effect_tokens,
    turns_paren,
)
from asterion.bot.combat_ui import consumable_block, flask_clause, hp_bar
from asterion.bot.creation_ui import Screen
from asterion.bot.equipment_ui import RARITY_ICON
from asterion.bot.item_lines import level_suffix
from asterion.bot.prologue_ui import art_label, class_emoji
from asterion.bot.ui_format import (
    NEXT_LABEL,
    PREVIOUS_LABEL,
    back_home,
    event_xp_notice,
    page_bounds,
    page_nav,
    recovered_xp_line,
)
from asterion.bot.ui_format import rewards as rewards_block
from asterion.domain import flagelo_lore as lore
from asterion.domain import flagelos as fl
from asterion.domain.combat import DOT_DURATIONS
from asterion.domain.consumables import CONSUMABLE_CATALOG
from asterion.domain.flagelo_lore import BESTIARY_TEXTS, COMBAT_NARRATIONS, FLAGELO_EMOJI
from asterion.domain.item_names import (
    consumable_emoji,
    consumable_short_name,
    material_emoji,
    pluralize_item,
    rune_title,
)

IMAGE = "world_events"
TITLE = "🔥 Despertar dos Flagelos"
FACE = "Enfrentar"
FLEE_LABEL = "🏃 Fugir"  # mesmo botão do Desbravar
RETURN_LABEL = "⚔️ Voltar à Luta"
REVIVE_LABEL = "⚔️ Reerguer"
_CATEGORY = {
    "offensive": "🗡️ <b>Maior Dano</b>",
    "defensive": "🛡️ <b>Maior Proteção</b>",
    "support": "✨ <b>Maior Suporte</b>",
}
_MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}

_ERRORS = {
    "no_character": "Crie um personagem antes de participar.",
    "no_flagelo": "Nenhum Flagelo desperto agora.",
    "reentry_wait": "Você ainda não se recuperou.",
    "full": "O combate contra o Flagelo está cheio. Tente novamente em instantes.",
    "window_closed": "A janela desta oportunidade já fechou.",
    "waiting_next_round": "Você poderá agir na próxima oportunidade.",
    "not_in_combat": "Você não está em combate contra o Flagelo.",
    "already_registered": "Sua ação desta oportunidade já foi registrada.",
    "invalid_action": "Ação inválida.",
    "recharging": "Essa ação está em tempo de recarga.",
    "busy": "Conclua sua atividade atual antes de enfrentar o Flagelo.",
    "no_consumable": "Esse Consumível não está mais disponível.",
    "consumable_cooldown": "Consumível em recarga: aguarde uma oportunidade.",
    "consumable_useless": "Sua vida ainda não pede esse frasco.",
    "consumable_no_target": "Esse Consumível não tem efeito para remover agora.",
}


def error_text(code: str, seconds: int = 0) -> str:
    text = _ERRORS.get(code, "Não foi possível concluir essa ação.")
    if code == "reentry_wait" and seconds:
        minutes, rest = divmod(seconds, 60)
        parts = [f"{minutes} min"] if minutes else []
        if rest:
            parts.append(f"{rest} s")
        text += f" Faltam {' e '.join(parts)} para voltar à luta."
    return text


def recharge_notice(view, kind: str) -> str | None:
    """Aviso do clique numa ação em recarga (texto do Desbravar); ``None`` se pode agir.

    ``view``: a tela de luta do Flagelo ou da Ruptura do Véu.
    """
    left = view.recharge.get("defend" if kind == "def" else kind, 0)
    if left <= 0:
        return None
    slots = {f"art{slot}": art_label(name) for slot, name in view.art_slots}
    turns = "falta 1 turno" if left == 1 else f"faltam {left} turnos"
    return f"{slots.get(kind, 'Defender')} está em tempo de recarga, {turns}."


def action_rows(view, prefix: str, tail: str | int) -> list[list[InlineKeyboardButton]]:
    """Atacar, Defender, Artes e Consumíveis, um por linha (Flagelo e Ruptura do Véu).

    Em recarga o botão continua, com ⏳ e os turnos que faltam, como no Desbravar.
    """
    rows = [[_button("⚔️ Atacar", f"{prefix}:atk:{tail}")]]
    actions = [("def", "defend", "🛡️ Defender")]
    actions += [(f"art{slot}", f"art{slot}", art_label(name)) for slot, name in view.art_slots]
    for kind, key, label in actions:
        left = view.recharge.get(key, 0)
        text = f"⏳{label} ({left})" if left else label
        rows.append([_button(text, f"{prefix}:{kind}:{tail}")])
    rows.append([_button("🧪 Consumíveis", f"{prefix}:con:{tail}")])
    return rows


def _fmt(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _life(hp: int, max_hp: int, color: str, status: CombatStatus | None = None) -> str:
    bar = hp_bar(
        Decimal(hp), Decimal(max_hp), color=color, barrier=status.barrier if status else 0
    )
    return f"❤️ <code>{_fmt(hp)}/{_fmt(max_hp)}</code>\n{bar}"


def _effect_lines(status: CombatStatus | None) -> str:
    """Efeitos ativos abaixo da vida, no formato do Desbravar: ``🔥 2 (1)``."""
    if status is None:
        return ""
    fighter = SimpleNamespace(
        id="fighter",
        barrier=status.barrier,
        barrier_remaining=status.barrier_turns,
        barriers=(SimpleNamespace(remaining=status.barrier_turns),),
        # O motor chama a Percepção de "per"; o molde do Desbravar, de "perception".
        effects=tuple(
            replace(effect, stat="perception") if effect.stat == "per" else effect
            for effect in status.effects
        ),
    )
    dots = tuple(
        SimpleNamespace(kind=kind, stacks=stacks, remaining=turns)
        for kind, stacks, turns in status.dots
    )
    state = SimpleNamespace(dot_states={fighter.id: dots}, fighters={})
    ward = [f"🧿 {status.ward} ({status.ward_turns})"] if status.ward and status.ward_turns else []
    return "".join(f"\n{line}" for line in chunk_effects(effect_tokens(state, fighter, ward)))


def _button(text: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback)


# Fase C3 §21 e Alterações §I/§J: textos do Despertar, da Tela do Flagelo e do combate.
HUB_TEXT = (
    "Os Flagelos dormem sob as Regiões e acordam com o peso de quem passa por elas. Cada "
    "luta, cada caçada e cada passo na estrada enchem a barra; quando ela chega ao fim, a "
    "criatura sobe à superfície e só cai se muitos aventureiros a enfrentarem juntos."
)
_BY_NAME = {region.flagelo.name: region for region in fl.REGIONS}


def awakening_bar(points: int, threshold: int) -> str:
    """🟪 enquanto progride; em 100%, a barra inteira fica 🟥."""
    if threshold and points >= threshold:
        return "🟥" * 10
    filled = min(10, points * 10 // threshold) if threshold else 0
    if points > 0:
        filled = max(1, filled)
    return "🟪" * filled + "⬜" * (10 - filled)


def _bar_lines(bar, label: str, emoji: str) -> list[str]:
    return [
        f"{emoji} <b>{escape(label)}</b> · <code>{bar.points}/{bar.threshold}</code>",
        f"{awakening_bar(bar.points, bar.threshold)} <code>{bar.percent}%</code>",
    ]




def flagelo_image_key(flagelo_id: str) -> str:
    """Chave da arte do Flagelo (assets/flagelos/<id>.vNN); sem arte, cai na do Despertar."""
    return f"flagelo.{flagelo_id}"


def render_hub(view: HubView) -> Screen:
    """Despertar dos Flagelos: todos os Flagelos numa só página, uma barra e um botão cada."""
    bars = [bar for bar in view.bars if fl.REGIONS_BY_ID.get(bar.region_id) is not None]
    blocks = ["🔥 <b>Despertar dos Flagelos</b>", f"<i>{escape(HUB_TEXT)}</i>"]
    rows: list[list[InlineKeyboardButton]] = []
    for bar in bars:
        region = fl.REGIONS_BY_ID[bar.region_id]
        emoji = FLAGELO_EMOJI[region.flagelo.flagelo_id]
        blocks.append("\n".join(_bar_lines(bar, region.flagelo.short_name, emoji)))
        rows.append([_button(f"{emoji} {region.flagelo.name}", f"flg:f:{bar.region_id}")])
    rows.extend(back_home("wev:hub"))
    return Screen(
        "\n\n".join(blocks),
        "menu.despertar",
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
    )


def _narrative_in_region(flagelo_id: str, region) -> str:
    """Descrição do Flagelo com a Região no meio do texto, sem linha própria."""
    first, _, rest = BESTIARY_TEXTS[flagelo_id][0].partition(". ")
    place = f"Ele dorme {_IN_REGION.get(region.region, 'em')} {region.region}."
    return f"{first}. {place} {rest}"


def render_flagelo(view: HubView, region_id: str) -> Screen:
    """Tela do Flagelo (Fase C3 §21.1 e Alterações §I): Bestiário, Região e Despertar."""
    region = fl.REGIONS_BY_ID[region_id]
    flagelo = region.flagelo
    bar = next((item for item in view.bars if item.region_id == region_id), None)
    emoji = FLAGELO_EMOJI[flagelo.flagelo_id]
    active = view.active
    awake = active is not None and active.region_id == region_id
    narrative = (
        lore.AWAKE_TEXTS[flagelo.flagelo_id]
        if awake
        else _narrative_in_region(flagelo.flagelo_id, region)
    )
    blocks = [f"{emoji} <b>{escape(flagelo.name)}</b>", f"<i>{escape(narrative)}</i>"]
    if awake:
        blocks.append(_life(active.hp, active.max_hp, "🟥"))
    elif bar is not None:
        points = f"{_fmt(bar.points)}/{_fmt(bar.threshold)}"
        blocks.append(
            f"👁️ <b>Despertar</b> · <code>{points}</code>\n"
            f"{awakening_bar(bar.points, bar.threshold)} <code>{bar.percent}%</code>"
        )
    rows: list[list[InlineKeyboardButton]] = []
    if awake:
        me = view.me
        target = "flg:fight" if me is not None and me.in_combat else "flg:enter"
        rows.append([_button(f"⚔️ {FACE}", target)])
    rows.extend(back_home("flg:hub"))
    return Screen(
        "\n\n".join(blocks),
        flagelo_image_key(flagelo.flagelo_id),
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
        fallback_image_key="menu.despertar",
    )


# ------------------------------------------------------------------ Histórico (padrão Desbravar)


def _join(parts: Sequence[str]) -> str:
    if len(parts) <= 1:
        return "".join(parts)
    return ", ".join(parts[:-1]) + " e " + parts[-1]


def _stat_clause(verb: str, stat: str, magnitude, turns: int, kind: str) -> str:
    sign = "+" if kind == "buff" else "-"
    value = abs(Decimal(magnitude)) * 100
    label = STAT_LABEL.get(stat, stat.upper())
    return f"{verb} <b>{sign}{value.normalize():f}% {label}</b> {turns_paren(turns)}"


def _applied_clauses(applied) -> list[str]:
    clauses = []
    for entry in applied:
        if entry.get("dot"):
            label = DOT_LABEL.get(entry["dot"], "dano contínuo")
            clauses.append(f"aplicou <b>{label}</b> {turns_paren(int(entry['turns']))}")
        elif STAT_LABEL.get(entry.get("stat", "")):
            clauses.append(
                _stat_clause(
                    "aplicou",
                    entry["stat"],
                    entry["magnitude"],
                    int(entry["turns"]),
                    entry.get("kind", "debuff"),
                )
            )
    return clauses


def _flask_clause(item: dict) -> str | None:
    """Mistura bebida: diz os números dela, não só "se protegeu"."""
    if item.get("action") != "consumable":
        return None
    found = next((c for c in CONSUMABLE_CATALOG.values() if c.name == item.get("label")), None)
    return flask_clause(found)


def _support_clauses(item: dict, name_of, boss: str) -> list[str]:
    clauses = []
    for entry in item.get("support", ()):
        own = entry["target"] == item.get("character")
        target = "" if own else name_of(entry["target"])
        amount, turns = _fmt(int(entry["amount"])), turns_paren(int(entry["turns"]))
        kind = entry["kind"]
        if kind == "heal":
            heal = f"<b>{amount} de HP</b>"
            clauses.append(f"recuperou {heal}" if own else f"curou {target} em {heal}")
        elif kind == "barrier":
            barrier = f"<b>{amount} de Barreira</b> {turns}"
            clauses.append(f"recebeu {barrier}" if own else f"concedeu {barrier} a {target}")
        elif kind == "oil":
            label = DOT_LABEL.get(entry.get("removed", "").removeprefix("dot:"), "óleo")
            clauses.append(f"passou <b>{label}</b> na arma (3 golpes)")
        elif kind == "immunity":
            clauses.append(f"está imune a ele {turns}")
        elif kind == "weaken":
            clauses.append(f"enfraqueceu {boss} {turns_paren(3)}")
        elif kind == "protection" and (flask := _flask_clause(item)):
            clauses.append(flask)
        elif kind == "protection":
            clauses.append("se protegeu" if own else f"protegeu {target}")
        elif kind == "ward":
            clauses.append(f"recebeu <b>Resguardo</b> {turns}")
        elif kind == "cleanse":
            removed = entry.get("removed", "").removeprefix("dot:")
            clauses.append(f"removeu <b>{DOT_LABEL.get(removed, 'um efeito')}</b>")
        elif kind == "dispel":
            clauses.append(f"enfraqueceu {boss}")
    return clauses


def _action_line(item: dict, name_of, boss: str) -> str | None:
    """Uma ação de jogador em uma linha, como no Desbravar (sem nome de Arte)."""
    who = name_of(item.get("character", ""))
    action = item.get("action")
    damage = int(item.get("damage", 0))
    if action == "defend":
        return f"🛡️ {who} se defendeu."
    if action == "consumable":
        name = item.get("label") or "um Consumível"
        clauses = [f"causou <b>{_fmt(damage)}</b>"] if damage > 0 else []
        clauses += _applied_clauses(item.get("applied", ()))
        clauses += _support_clauses(item, name_of, boss)
        tail = f" e {_join(clauses)}" if clauses else ""
        return f"{consumable_emoji(name)} {who} usou <b>{escape(name)}</b>{tail}."
    if action not in {"attack", "art"}:
        return None
    label = item.get("label") or ""
    icon = "⚔️" if action == "attack" else (art_label(label).split(" ", 1)[0] if label else "✨")
    clauses = [*_applied_clauses(item.get("applied", ())), *_support_clauses(item, name_of, boss)]
    if damage <= 0:
        return f"{icon} {who} {_join(clauses) if clauses else 'não causou dano'}."
    verb = "atacou" if action == "attack" else "causou"
    end = "."
    if item.get("critical"):
        icon, verb, end = "💥", "causou crítico", "!"
    if not clauses:
        return f"{icon} {who} {verb} <b>{_fmt(damage)}{end}</b>"
    return f"{icon} {who} {_join([f'{verb} <b>{_fmt(damage)}</b>', *clauses])}{end}"


def _boss_action_clauses(flagelo_id: str, key: str) -> list[str]:
    action = next((a for a in fl.kit(flagelo_id) if a.key == key), None)
    if action is None:
        return []
    clauses = []
    stats = {"ATQ": "attack", "DEF": "defense", "AGI": "agility"}
    if action.dot_kind and action.dot_stacks > 0:
        label = DOT_LABEL.get(action.dot_kind, "dano contínuo")
        turns = DOT_DURATIONS.get(action.dot_kind)
        clauses.append(f"aplicou <b>{label}</b>" + (f" {turns_paren(turns)}" if turns else ""))
    if action.stat in stats and action.turns:
        clauses.append(
            _stat_clause("aplicou", stats[action.stat], action.magnitude, action.turns, "debuff")
        )
    return clauses


def _hit_line(
    items: list[dict],
    name_of,
    boss: str,
    icon: str,
    flagelo_id: str,
    limit: int,
    fallen: set[str],
) -> str:
    """O golpe do Flagelo em uma linha só, mesmo quando acerta vários jogadores."""
    shown = items[:limit]
    hits = [
        f"<b>{_fmt(int(item['amount']))}</b> em {name_of(item['character'])}" for item in shown
    ]
    if len(items) > limit:
        hits.append(f"mais {len(items) - limit}")
    # Quem caiu não recebe o efeito do golpe: sem ninguém de pé, a linha não o anuncia.
    standing = any(item["character"] not in fallen for item in items)
    clauses = _boss_action_clauses(flagelo_id, items[0].get("action", "")) if standing else []
    suffix = " com o golpe poderoso preparado" if items[0].get("prepared") else ""
    tail = f" e {_join(clauses)}" if clauses else ""
    return f"{icon} {boss} causou {_join(hits)}{tail}{suffix}."


def history_lines(
    history: Sequence[dict],
    names: dict[str, str],
    region,
    *,
    viewer: str = "",
    large: bool = False,
) -> list[str]:
    """Histórico do último turno. Até 10 jogadores: a ação de cada um. Acima disso
    (``large``): a soma do grupo, e quem olha a tela aparece como "você"."""
    flagelo = region.flagelo
    boss, icon = escape(flagelo.short_name), FLAGELO_EMOJI[flagelo.flagelo_id]

    def name_of(key: str) -> str:
        if large and key == viewer:
            return "você"
        return escape(names.get(key) or "um combatente")

    def subject(key: str) -> str:
        name = name_of(key)
        return name if names.get(key) and name != "você" else name[:1].upper() + name[1:]

    actions = [item for item in history if item.get("kind") == "player_action"]
    lines: list[str] = []
    if large:
        total = sum(int(item.get("damage", 0)) for item in actions)
        if actions:
            lines.append(f"⚔️ O grupo causou <b>{_fmt(total)}.</b>")
    else:
        lines.extend(line for item in actions if (line := _action_line(item, name_of, boss)))
        lines.extend(
            f"⏳ {subject(item['character'])} perdeu a oportunidade."
            for item in history
            if item.get("kind") == "player_idle"
        )
    fallen = [item["character"] for item in history if item.get("kind") == "player_fallen"]
    hits = [item for item in history if item.get("kind") == "player_damaged"]
    hits.sort(key=lambda item: item["character"] != viewer)
    if hits:
        limit = 3 if large else len(hits)
        lines.append(
            _hit_line(hits, name_of, boss, icon, flagelo.flagelo_id, limit, set(fallen))
        )
    # O dano contínuo diz quem o aplicou (rodadas antigas não guardaram a origem).
    dots: dict[tuple[str, str], int] = {}
    for item in history:
        if item.get("kind") == "boss_dot":
            key = (item.get("dot", ""), item.get("source", ""))
            dots[key] = dots.get(key, 0) + int(item.get("amount", 0))
    lines.extend(
        f"{DOT_EMOJI.get(dot, '💢')} {boss} sofreu <b>{_fmt(amount)}</b> "
        f"por {DOT_LABEL.get(dot, 'dano contínuo')}"
        + (f" de {name_of(source)}." if source else ".")
        for (dot, source), amount in dots.items()
    )
    for item in history:
        kind, key = item.get("kind"), item.get("character", "")
        if kind == "enemy_healed":
            lines.append(f"{icon} {boss} recuperou <b>{_fmt(int(item['amount']))} de HP</b>.")
        elif kind == "enemy_barrier":
            amount = int(item.get("amount", 0))
            lines.append(f"🔰 {boss} recebeu <b>{_fmt(amount)} de Barreira</b>.")
        elif kind == "enemy_buff":
            lines.append(f"{icon} {boss} ficou mais forte.")
        elif large and key != viewer:
            continue
        elif kind == "player_passive":
            target = boss if item.get("enemy") else subject(item.get("target", key))
            lines.append(
                passive_line(
                    item["passive"], subject(key), _fmt(int(item["amount"])), target=target
                )
            )
        elif kind == "player_dodged":
            lines.append(f"⚡️ {subject(key)} esquivou do golpe de {boss}.")
        elif kind == "player_blocked":
            lines.append(f"🛡️ {subject(key)} bloqueou parte do golpe de {boss}.")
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
    lines.extend(f"💀 {subject(key)} caiu!" for key in fallen if not large or key == viewer)
    return lines


# ------------------------------------------------------------------ luta em grupo

PLAYERS_PER_PAGE = 5  # quem olha a tela + 4
PAGED_GROUP_MAX = 10  # acima disso, a lista vira resumo
CAPTION_LIMIT = 1024  # legenda de foto do Telegram (conta em UTF-16)


def visible_length(text: str) -> int:
    return len(unescape(sub(r"<[^>]+>", "", text)).encode("utf-16-le")) // 2


def group_pages(size: int) -> int:
    """Páginas da lista de jogadores: até 10 combatentes, você e mais 4 em cada uma."""
    if size > PAGED_GROUP_MAX:
        return 1
    return max(1, -(-(size - 1) // (PLAYERS_PER_PAGE - 1)))


def _member_card(member: GroupMember) -> str:
    mark = "✅" if member.acted else "⏳"
    return (
        f"{mark}{class_emoji(member.character_class)} <b>{escape(member.name)}</b>\n"
        f"{_life(member.hp, member.max_hp, '🟩', member.status)}{_effect_lines(member.status)}"
    )


def _group_blocks(view: CombatScreen, page: int) -> list[str]:
    """Quem olha a tela sempre primeiro; depois, menos vida primeiro (ordem do serviço)."""
    me = next((m for m in view.group if m.character_id == view.self_id), None)
    if me is None:
        me = GroupMember(
            view.event_id, view.self_name, view.self_class, view.self_hp, view.self_max_hp,
            view.acted,
        )
    others = [m for m in view.group if m.character_id != view.self_id]
    if len(view.group) <= PAGED_GROUP_MAX:
        size = PLAYERS_PER_PAGE - 1
        return [_member_card(member) for member in (me, *others[page * size : (page + 1) * size])]
    shown = others[:PLAYERS_PER_PAGE]
    lines = [
        f"{'✅' if m.acted else '⏳'}{class_emoji(m.character_class)} {escape(m.name)} · "
        f"❤️ <code>{_fmt(m.hp)}/{_fmt(m.max_hp)}</code>"
        for m in shown
    ]
    lines.append(f"➕ e mais <code>{len(others) - len(shown)}</code>")
    return [
        f"{class_emoji(me.character_class)} <b>Você</b>\n"
        f"{_life(me.hp, me.max_hp, '🟩', me.status)}{_effect_lines(me.status)}",
        "\n".join(lines),
    ]


def _spectator_blocks(view: CombatScreen) -> list[str]:
    """Quem caiu some da luta até se reerguer: a tela dele mostra só quem continua lutando."""
    fighting = [m for m in view.group if m.character_id != view.self_id]
    if len(fighting) > PAGED_GROUP_MAX:
        return _group_blocks(view, 0)[1:]  # o resumo, sem o bloco "Você"
    cards = [_member_card(member) for member in fighting[:PLAYERS_PER_PAGE]]
    if len(fighting) > PLAYERS_PER_PAGE:
        cards.append(f"➕ e mais <code>{len(fighting) - PLAYERS_PER_PAGE}</code>")
    return cards


def _with_history(blocks: list[str], heading: str, lines: list[str]) -> str:
    """Junta o Histórico sem passar do limite da legenda: o excesso vira ``➕ e mais N``."""
    kept = len(lines)
    while True:
        body = list(lines[:kept])
        if kept < len(lines):
            body.append(f"➕ e mais <code>{len(lines) - kept}</code>")
        text = "\n\n".join([*blocks, heading, *(["\n".join(body)] if body else [])])
        if kept == 0 or visible_length(text) <= CAPTION_LIMIT:
            return text
        kept -= 1


def render_combat(
    view: CombatScreen, names: dict[str, str] | None = None, page: int = 0
) -> Screen:
    """Luta em grupo (modelos aprovados em 2026-12-23): Flagelo, jogadores e Histórico."""
    region = _BY_NAME[view.name]
    flagelo = region.flagelo
    icon = FLAGELO_EMOJI[flagelo.flagelo_id]
    fallen = view.revive_seconds is not None
    # Caído só tem Reerguer, Retornar e Menu Principal: sem troca de página.
    pages = 1 if fallen else group_pages(len(view.group))
    page = min(max(page, 0), pages - 1)
    narration = (
        f"💀 <i>{escape(lore.DEFEAT_TEXT)}</i>"
        if fallen
        else f"{icon} <i>{escape(COMBAT_NARRATIONS[flagelo.flagelo_id])}</i>"
    )
    blocks = [
        narration,
        f"{icon} <b>{escape(view.name)}</b>\n"
        f"{_life(view.boss_hp, view.boss_max_hp, '🟥', view.boss_status)}"
        f"{_effect_lines(view.boss_status)}",
        *(_spectator_blocks(view) if fallen else _group_blocks(view, page)),
    ]
    if fallen and view.fallen_xp:
        blocks.insert(1, event_xp_notice(view.fallen_xp))
    lines = history_lines(
        view.history,
        names or {},
        region,
        viewer=str(view.self_id or ""),
        large=len(view.group) - fallen > PAGED_GROUP_MAX,
    )
    if view.telegraph:
        # Como no Desbravar: anuncia o golpe, sem o nome da habilidade. Vem primeiro para
        # nunca ser cortado pelo limite da legenda.
        lines.insert(0, f"☄️ {escape(flagelo.short_name)} prepara um golpe pesado.")
    heading = f"📜 <b>Histórico</b> · 🌐 <code>Turno {view.personal_turn}</code>"
    rows: list[list[InlineKeyboardButton]] = []
    if not fallen and view.seconds_left > 0 and not view.waiting and not view.acted:
        rows.extend(action_rows(view, "flg:a", view.round_number))
    elif not fallen and view.seconds_left > 0 and not view.waiting:
        # Ação já escolhida: o frasco ainda vale nesta rodada.
        rows.append(action_rows(view, "flg:a", view.round_number)[-1])
    if pages > 1:
        nav = [_button(PREVIOUS_LABEL, f"flg:pg:{page - 1}")] if page > 0 else []
        if page < pages - 1:
            nav.append(_button(NEXT_LABEL, f"flg:pg:{page + 1}"))
        rows.append(nav)
    if fallen:
        seconds = view.revive_seconds
        label = f"⏳{REVIVE_LABEL} ({seconds}s)" if seconds else REVIVE_LABEL
        rows.append([_button(label, "flg:revive")])
        rows.extend(back_home(f"flg:f:{region.region_id}"))
    else:
        rows.append([_button(FLEE_LABEL, "flg:leave")])
    # ``timer`` liga o vigia: a tela se redesenha sozinha quando alguém age ou o turno muda.
    return Screen(
        _with_history(blocks, heading, lines),
        flagelo_image_key(flagelo.flagelo_id),
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
        timer=f"flagelo:{view.event_id.hex}",
        fallback_image_key="menu.despertar",
    )


# ------------------------------------------------------------------ fim da luta


def _ranking_blocks(
    rankings: Sequence[RankingLine], viewer_id: UUID | None = None
) -> list[str]:
    if not rankings:
        return []
    blocks = []
    for category in fl.RANKING_CATEGORIES:
        entries = [line for line in rankings if line.category == category]
        if not entries:
            continue
        blocks.append(
            f"{_CATEGORY[category]}\n"
            + "\n".join(
                f"{'👉 ' if viewer_id and line.character_id == viewer_id else ''}"
                f"#{line.position} {_MEDALS.get(line.position, '')}"
                f"{class_emoji(line.character_class)} "
                f"<b>{escape(tagged_label(line.guild_tag, line.name))}</b> · "
                f"<code>{_fmt(line.value)}</code>"
                for line in entries
            )
        )
    return blocks


def _ranked_players(rankings: Sequence[RankingLine]) -> list[RankingLine]:
    """Um por jogador, mesmo que apareça em mais de uma categoria."""
    first = {}
    for line in rankings:
        if line.character_id:
            first.setdefault(line.character_id, line)
    return list(first.values())


def _player_row(
    line, origin: str, *, position: int, friend: bool = False, url: str | None = None
):
    """Como na Classificação: #N abre o perfil, 👥 convida e 🤝/💔 mexe na amizade.

    No grupo da comunidade o perfil é um link que abre o privado do bot.
    """
    key = line.character_id.hex
    # Lista sem colocação (quem lutou na Expedição perdida) leva o número, sem medalha.
    medal = _MEDALS.get(position, "") if hasattr(line, "position") else ""
    label = f"#{position} {medal}{class_emoji(line.character_class)}"
    profile = (
        InlineKeyboardButton(text=label, url=url)
        if url
        else _button(label, f"so:p:{key}:{origin}")
    )
    friendship = _button("💔", f"so:ux:{key}") if friend else _button("🤝", f"so:sr:{key}")
    return [profile, _button("👥", f"so:grp:{key}"), friendship]


def ranking_rows(view, origin: str) -> list[list[InlineKeyboardButton]]:
    """Botões dos outros jogadores do ranking, dentro do jogo."""
    return [
        _player_row(line, origin, position=line.position, friend=line.character_id in view.friends)
        for line in _ranked_players(view.rankings)
        if line.character_id != view.viewer_id
    ]


def profile_keyboard(players, bot_username: str) -> InlineKeyboardMarkup | None:
    """Botões de um aviso do grupo: um jogador por linha, sem repetir."""
    rows = [
        _player_row(
            line,
            "",
            position=getattr(line, "position", number),
            url=f"https://t.me/{bot_username}?start=perfil_{line.character_id.hex}",
        )
        for number, line in enumerate(_ranked_players(players), start=1)
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None


def spawn_keyboard(bot_username: str) -> InlineKeyboardMarkup:
    """Botão do aviso de nascimento: abre o Flagelo no privado do bot."""
    url = f"https://t.me/{bot_username}?start=flagelo"
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⚔️ Enfrentar o Flagelo", url=url)]]
    )


def _reward_lines(reward: dict) -> list[str]:
    lines = []
    if reward.get("xp"):
        lines.append(f"✨ <code>{_fmt(int(reward['xp']))} XP</code>")
    if reward.get("recovered_xp"):
        lines.append(recovered_xp_line(int(reward["recovered_xp"])))
    if reward.get("crowns"):
        lines.append(f"🪙 <code>{_fmt(int(reward['crowns']))} Coroas</code>")
    if reward.get("honor"):
        lines.append(f"🎖️ <code>+{int(reward['honor'])} de Honra da Guilda</code>")
    totals: dict[str, int] = {}
    levels: dict[str, int | None] = {}
    for item in reward.get("items", ()):
        levels[item["name"]] = item.get("item_level")
        totals[item["name"]] = totals.get(item["name"], 0) + int(item["quantity"])
    lines.extend(
        f"{material_emoji(name, '📦')} <code>{quantity} {escape(pluralize_item(name, quantity))}"
        f"</code>{level_suffix(name, levels[name])}"
        for name, quantity in totals.items()
    )
    equipment = reward.get("equipment")
    if isinstance(equipment, dict):
        icon = RARITY_ICON.get(equipment["rarity"], "🎁")
        level = level_suffix(equipment["name"], equipment.get("item_level"))
        lines.append(f"{icon} <code>{escape(equipment['name'])}</code>{level}")
    rune = reward.get("rune")
    if isinstance(rune, dict):
        name = escape(rune_title(rune["family"], rune["grade"]))
        lines.append(f"🔮 <code>{name}</code> ({rune['rarity']})")
    if reward.get("recipe_name"):
        lines.append(f"📜 <code>{escape(reward['recipe_name'])}</code> (Receita)")
    if reward.get("recipe_extra_name"):
        lines.append(f"📜 <code>{escape(reward['recipe_extra_name'])}</code>")
    return lines


def render_outcome(view: OutcomeView) -> Screen:
    """Flagelo Derrotado ou Combate Abandonado (modelos de 2026-12-23).

    Quem cai não passa por aqui: fica na tela da luta com Reerguer (autor, 2026-12-24).
    """
    flagelo = fl.REGIONS_BY_ID[view.region_id].flagelo
    icon = FLAGELO_EMOJI[flagelo.flagelo_id]
    timer = None
    if view.kind == "victory":
        text = (
            lore.NO_REWARD_TEXT.format(
                name=flagelo.short_name, felt=lore.FELT.get(flagelo.flagelo_id, "o perigo")
            )
            if view.reward is None
            else lore.VICTORY_TEXTS[flagelo.flagelo_id]
        )
        blocks = [f"{icon} <b>Flagelo Derrotado</b>", f"<i>{escape(text)}</i>"]
        blocks.extend(_ranking_blocks(view.rankings))
        if view.reward:
            blocks.append(rewards_block(_reward_lines(view.reward)))
        rows = [*ranking_rows(view, "v"), *back_home("flg:hub")]
    else:
        # Continua vigiada: se o Flagelo cair durante a espera, vira Flagelo Derrotado.
        timer = f"flagelo:{view.event_id.hex}"
        blocks = ["🚪 <b>Combate Abandonado</b>", f"<i>{escape(lore.IDLE_TEXT)}</i>"]
        rows = [[_button(RETURN_LABEL, "flg:enter")], *back_home(f"flg:f:{view.region_id}")]
    rows = [*rows]
    return Screen(
        "\n\n".join(block for block in blocks if block),
        flagelo_image_key(flagelo.flagelo_id),
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
        timer=timer,
        media_seed=f"activity:{view.event_id.hex}",  # mantém a mesma arte da luta
        fallback_image_key="menu.despertar",
    )


def render_ally_targets(allies: Sequence[GroupMember], kind: str, number: int) -> Screen:
    """Padrão da tela de alvo: narração, aliados com vida e um botão por aliado."""
    rows = [
        [
            _button(
                f"{class_emoji(ally.character_class)} {ally.name}",
                f"flg:t:{kind}:{number}:c{ally.character_id.hex}",
            )
        ]
        for ally in allies
    ]
    rows.append([_button("↩️ Retornar", "flg:fight")])
    blocks = [f"✨ <i>{escape(lore.ALLY_TEXT)}</i>"]
    blocks.extend(
        f"{class_emoji(ally.character_class)} <b>{escape(ally.name)}</b>\n"
        f"{_life(ally.hp, ally.max_hp, '🟩', getattr(ally, 'status', None))}"
        for ally in allies
    )
    return Screen("\n\n".join(blocks), IMAGE, InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


CONSUMABLES_PER_PAGE = 5


def render_consumables(options, number: int, page: int = 0) -> Screen:
    """Consumíveis (id, nome, quantidade): título, descrição e páginas, como no Desbravar."""
    back = [_button("↩️ Retornar", "flg:fight")]
    if not options:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[back])
        return Screen("🧪 Você não tem Consumíveis de combate.", IMAGE, keyboard, "HTML")
    page, pages, start = page_bounds(len(options), page, CONSUMABLES_PER_PAGE)
    blocks = ["🧪 <b>Escolha o Consumível</b>"]
    rows: list[list[InlineKeyboardButton]] = []
    for item_id, name, quantity in options[start : start + CONSUMABLES_PER_PAGE]:
        blocks.append(consumable_block(item_id, name, quantity))
        label = f"{consumable_emoji(name)} {consumable_short_name(name)}"
        rows.append([_button(label, f"flg:c:{number}:{item_id}")])
    if pages > 1:
        blocks.append(f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>")
        rows.append(page_nav(page, pages, lambda target: f"flg:cp:{number}:{target}"))
    rows.append(back)
    keyboard = InlineKeyboardMarkup(inline_keyboard=rows)
    return Screen("\n\n".join(blocks), IMAGE, keyboard, "HTML")


# Contração gramatical da Região ("nas Terras do Ocaso", "nos Vales dos Enforcados").
_IN_REGION = {
    "Terras do Ocaso": "nas",
    "Vales dos Enforcados": "nos",
    "Planícies de Nareth": "nas",
    "Várzeas Carmesins": "nas",
    "Altos Cinéreos": "nos",
    "Confins do Véu": "nos",
}


def render_notice(kind: str, view: NoticeView) -> str:
    """Avisos da comunidade (modelos de 2026-12-23): nascimento e morte."""
    flagelo = fl.REGIONS_BY_ID[view.region_id].flagelo
    icon = FLAGELO_EMOJI[flagelo.flagelo_id]
    if kind == "spawn":
        blocks = [
            f"{icon} <b>Despertar de {escape(flagelo.short_name)}</b>",
            f"<i>{escape(lore.SPAWN_TEXTS[flagelo.flagelo_id])}</i>",
            f"<i>{escape(lore.SPAWN_CALL)}</i>",
        ]
    else:
        fought = (
            "Uma só pessoa ficou"
            if view.fighters == 1
            else f"Foram {_fmt(view.fighters)} os que ficaram"
        )
        text = lore.DEFEAT_NOTICE_TEXTS[flagelo.flagelo_id].format(
            fought=fought, them="dela" if view.fighters == 1 else "deles"
        )
        blocks = [
            f"{icon} <b>{escape(flagelo.short_name)} Derrotado</b>",
            f"<i>{escape(f'{text} {lore.DEFEAT_NOTICE_END}')}</i>",
            *_ranking_blocks(view.rankings),
        ]
    return "\n\n".join(blocks)
