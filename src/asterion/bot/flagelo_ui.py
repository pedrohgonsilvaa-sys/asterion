"""Telegram: telas de O Despertar dos Flagelos (especificação V1.0.0 §17 e §18).

Mesmo padrão visual do HUD de combate compartilhado do Véu (``world_event_veu_ui``): barra
``hp_bar`` do combate, números com ponto de milhar, ``<code>`` para valores. Sem arte própria
ainda (imagens pendentes): usa a arte genérica de Eventos.
"""

from __future__ import annotations

import re
from decimal import Decimal
from html import escape
from zoneinfo import ZoneInfo

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.flagelos import CombatScreen, HubView
from asterion.bot.action_history import action_line
from asterion.bot.combat_ui import consumable_block, hp_bar
from asterion.bot.creation_ui import Screen
from asterion.bot.prologue_ui import art_label, class_emoji
from asterion.bot.ui_format import back_home, page_bounds, page_nav
from asterion.domain import flagelos as fl
from asterion.domain.flagelo_lore import BESTIARY_TEXTS, COMBAT_NARRATIONS, FLAGELO_EMOJI
from asterion.domain.item_names import consumable_emoji, consumable_short_name, material_emoji

IMAGE = "world_events"
TITLE = "🔥 Despertar dos Flagelos"
FACE = "Enfrentar"
ACTION_REGISTERED = "✅ Ação registrada."
_CATEGORY = {
    "offensive": "🗡️ <b>Ofensivo:</b>",
    "defensive": "🛡️ <b>Defensivo:</b>",
    "support": "✨ <b>Suporte:</b>",
}
_MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}
_RANKING_ZONE = ZoneInfo("America/Sao_Paulo")

_ERRORS = {
    "no_character": "Crie um personagem antes de participar.",
    "no_flagelo": "Nenhum Flagelo desperto agora.",
    "reentry_wait": "Sua reentrada ainda não abriu.",
    "full": "O combate contra o Flagelo está cheio. Tente novamente em instantes.",
    "window_closed": "A janela desta oportunidade já fechou.",
    "waiting_next_round": "Você poderá agir na próxima oportunidade.",
    "not_in_combat": "Você não está em combate contra o Flagelo.",
    "already_registered": "Sua ação desta oportunidade já foi registrada.",
    "invalid_action": "Ação inválida.",
    "busy": "Conclua sua atividade atual antes de enfrentar o Flagelo.",
    "no_consumable": "Esse Consumível não está mais disponível.",
    "consumable_cooldown": "Consumível em recarga: aguarde uma oportunidade.",
    "consumable_useless": "Sua vida já está cheia.",
    "consumable_no_target": "Esse Consumível não tem efeito para remover agora.",
    "consumable_limit": "Limite de 3 Consumíveis nesta luta atingido.",
}


def error_text(code: str, seconds: int = 0) -> str:
    text = _ERRORS.get(code, "Não foi possível concluir essa ação.")
    if code == "reentry_wait" and seconds:
        text += f" Faltam {seconds} s."
    return text


def _fmt(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _button(text: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback)


def _reward_lines(reward: dict) -> list[str]:
    lines = []
    if reward.get("xp"):
        lines.append(f"✨ <code>{_fmt(int(reward['xp']))}</code> XP")
    if reward.get("crowns"):
        lines.append(f"💰 <code>{_fmt(int(reward['crowns']))}</code> Coroas")
    totals: dict[str, int] = {}
    for item in reward.get("items", ()):
        totals[item["name"]] = totals.get(item["name"], 0) + int(item["quantity"])
    lines.extend(
        f"{material_emoji(name)} {escape(name)} {quantity}" for name, quantity in totals.items()
    )
    equipment = reward.get("equipment")
    if isinstance(equipment, dict):
        lines.append(f"🎁 {escape(equipment['name'])} · {escape(equipment['rarity'])}")
    if reward.get("recipe_name"):
        lines.append(f"📜 Receita descoberta · {escape(reward['recipe_name'])}")
    return lines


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


HUB_PER_PAGE = 3


def flagelo_image_key(flagelo_id: str) -> str:
    """Chave da arte do Flagelo (assets/flagelos/<id>.vNN); sem arte, cai na do Despertar."""
    return f"flagelo.{flagelo_id}"


def render_hub(view: HubView, page: int = 0) -> Screen:
    """Despertar dos Flagelos (molde 27): 3 barras por página, com Página antes da lista."""
    bars = [bar for bar in view.bars if fl.REGIONS_BY_ID.get(bar.region_id) is not None]
    page, pages, start = page_bounds(len(bars), page, HUB_PER_PAGE)
    blocks = ["🔥 <b>Despertar dos Flagelos</b>", f"<i>{escape(HUB_TEXT)}</i>"]
    if pages > 1:
        blocks.append(f"📄 <b>Página</b> · <code>{page + 1}/{pages}</code>")
    rows: list[list[InlineKeyboardButton]] = []
    for bar in bars[start : start + HUB_PER_PAGE]:
        region = fl.REGIONS_BY_ID[bar.region_id]
        emoji = FLAGELO_EMOJI[region.flagelo.flagelo_id]
        blocks.append("\n".join(_bar_lines(bar, region.flagelo.short_name, emoji)))
        rows.append([_button(f"{emoji} {region.flagelo.name}", f"flg:f:{bar.region_id}")])
    if pages > 1:
        rows.append(page_nav(page, pages, lambda target: f"flg:hub:{target}"))
    rows.extend(back_home("wev:hub"))
    return Screen(
        "\n\n".join(blocks),
        "menu.despertar",
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
    )


def _last_result_lines(view: HubView) -> list[str]:
    lines = []
    if view.last_rankings:
        lines.append("🏆 <b>Ranking</b>")
        lines.append(f"<code>{escape(view.last_name or '')}</code>")
        if view.last_at is not None:
            moment = view.last_at.astimezone(_RANKING_ZONE)
            lines.append(f"📅 {moment.strftime('%d/%m/%Y %H:%M')}")
        for category in fl.RANKING_CATEGORIES:
            entries = [line for line in view.last_rankings if line.category == category]
            if not entries:
                continue
            lines.append("")
            lines.append(_CATEGORY[category])
            lines.append("")
            for line in entries:
                medal = _MEDALS.get(line.position, f"{line.position}º")
                shown = f"[{line.guild_tag}] {line.name}" if line.guild_tag else line.name
                lines.append(f"{medal} {escape(shown)} · {_fmt(line.value)}")
    if view.last_reward:
        reward_lines = _reward_lines(view.last_reward)
        if reward_lines:
            if lines:
                lines.append("")
            lines.extend(["🎁 <b>Sua recompensa</b>", *reward_lines])
    return lines


def render_flagelo(view: HubView, region_id: str) -> Screen:
    """Tela do Flagelo (Fase C3 §21.1 e Alterações §I): Bestiário, Região e Despertar."""
    region = fl.REGIONS_BY_ID[region_id]
    flagelo = region.flagelo
    bar = next((item for item in view.bars if item.region_id == region_id), None)
    emoji = FLAGELO_EMOJI[flagelo.flagelo_id]
    blocks = [
        f"{emoji} <b>{escape(flagelo.name)}</b>",
        f"<i>{escape(BESTIARY_TEXTS[flagelo.flagelo_id][0])}</i>",
        f"🗺️ <b>Região</b> · <code>{escape(region.region)}</code>",
    ]
    if bar is not None:
        points = f"{_fmt(bar.points)}/{_fmt(bar.threshold)}"
        blocks.append(
            f"👁️ <b>Despertar</b> · <code>{points}</code>\n"
            f"{awakening_bar(bar.points, bar.threshold)} <code>{bar.percent}%</code>"
        )
    if view.last_name == flagelo.name:
        last = _last_result_lines(view)
        if last:
            blocks.append("\n".join(last))
    rows: list[list[InlineKeyboardButton]] = []
    active = view.active
    if active is not None and active.region_id == region_id:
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


_DOT_NAME = {
    "poison": ("☣️", "Veneno"),
    "bleed": ("🩸", "Sangramento"),
    "burn": ("🔥", "Queimadura"),
}


def _dot_line(subject: str, amount: str, item: dict) -> str:
    """Dano contínuo do jogador: nome do efeito e acúmulos, como no Desbravar."""
    emoji, label = _DOT_NAME.get(item.get("dot", ""), ("🩸", "dano contínuo"))
    stacks = int(item.get("stacks", 1))
    noun = "acúmulo" if stacks == 1 else "acúmulos"
    return f"{emoji} {subject} sofreu <b>{amount} de dano</b> por {label} · {stacks} {noun}."


_ART_EFFECT = {
    "heal": "curou",
    "barrier": "ergueu barreira",
    "protection": "protegeu",
    "cleanse": "removeu um efeito",
    "dispel": "dissipou o inimigo",
    "ward": "ganhou resguardo",
}


def _art_line(who: str, damage: int, effects) -> str:
    """Linha de Arte sem o nome dela: o dano e os efeitos que o motor aplicou."""
    parts = []
    if damage > 0:
        parts.append(f"causou <b>{_fmt(damage)} de dano</b>")
    parts.extend(_ART_EFFECT[kind] for kind in effects if kind in _ART_EFFECT)
    if not parts:
        return f"✨ {who} usou uma Arte."
    return f"✨ {who} {' · '.join(parts)}."


def _history_line(item: dict, names: dict[str, str], boss: str, icon: str) -> str | None:
    """Histórico do combate (Alterações §J): o dano do Flagelo aparece sem o nome do golpe."""
    kind = item.get("kind")
    amount = _fmt(int(item.get("amount", 0)))
    boss = escape(boss)
    if kind == "enemy_damaged":
        return f"⚔️ {boss} sofreu <b>{amount} de dano</b>."
    if kind == "boss_dot":
        return f"🔥 {boss} sofreu <b>{amount} de dano contínuo</b>."
    if kind == "enemy_healed":
        return f"🩸 {boss} recuperou <b>{amount} de vida</b>."
    found = names.get(item.get("character", ""))
    if kind == "player_action" and item.get("action") == "art":
        # Como no Desbravar: o Histórico mostra o resultado da Arte, nunca o nome dela.
        return _art_line(
            escape(found) if found else "Um combatente",
            int(item.get("damage", 0)),
            item.get("effects", ()),
        )
    if kind == "player_action":
        return action_line(
            found or "",
            item.get("action", ""),
            item.get("label", ""),
            int(item.get("damage", 0)),
            item.get("effects", ()),
        )
    target = escape(found) if found else "um combatente"
    subject = escape(found) if found else "Um combatente"
    if kind == "player_damaged":
        return f"{icon} {boss} causou <b>{amount} de dano</b> em {target}."
    if kind == "player_dot":
        return _dot_line(subject, amount, item)
    if kind == "player_dodged":
        return f"💨 {subject} <b>esquivou</b> o golpe."
    return None


SHORT_NARRATION_MAX = 150


def short_narration(text: str) -> str:
    """Primeiras frases inteiras da narração, até ~150 caracteres (2 a 3 linhas no celular)."""
    picked: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        if picked and len(" ".join([*picked, sentence])) > SHORT_NARRATION_MAX:
            break
        picked.append(sentence)
    return " ".join(picked)


def render_combat(view: CombatScreen, names: dict[str, str] | None = None) -> Screen:
    """Combate do Flagelo (Fase C3 §21.2 e Alterações §J; a regra entra na Fase E3)."""
    region = _BY_NAME.get(view.name)
    icon = FLAGELO_EMOJI[region.flagelo.flagelo_id] if region is not None else "🔥"
    boss = region.flagelo.short_name if region is not None else view.name
    narration = COMBAT_NARRATIONS.get(region.flagelo.flagelo_id) if region is not None else None
    blocks = []
    # A narração completa aparece no primeiro turno; depois, só as primeiras frases (2 a 3 linhas).
    if narration:
        shown = narration if view.first_turn else short_narration(narration)
        blocks.append(f"{icon} <i>{escape(shown)}</i>")
    blocks.extend(
        [
            "\n".join(
                (
                    f"{icon} <b>{escape(view.name)}</b>",
                    f"❤️ <code>{_fmt(view.boss_hp)}/{_fmt(view.boss_max_hp)}</code>",
                    hp_bar(Decimal(view.boss_hp), Decimal(view.boss_max_hp), color="🟥"),
                )
            ),
            "\n".join(
                (
                    f"{class_emoji(view.self_class)} <b>{escape(view.self_name)}</b>",
                    f"❤️ <code>{_fmt(view.self_hp)}/{_fmt(view.self_max_hp)}</code>",
                    hp_bar(Decimal(view.self_hp), Decimal(view.self_max_hp), color="🟩"),
                )
            ),
        ]
    )
    if view.telegraph:
        blocks.append(f"⚠️ <i>O Flagelo prepara {escape(view.telegraph)}.</i>")
    history = []
    acts = []
    # O dano de cada golpe já aparece na linha da ação do jogador: a linha "sofreu" repetia.
    action_damage = any(
        item.get("kind") == "player_action" and int(item.get("damage", 0)) > 0
        for item in view.history
    )
    for item in view.history:
        if action_damage and item.get("kind") == "enemy_damaged":
            continue
        line = _history_line(item, names or {}, boss, icon)
        if line:
            (acts if item.get("kind") == "player_action" else history).append(line)
    # Ação de cada jogador primeiro (até 10), depois o que aconteceu (até 8).
    history = [*acts[:10], *history[:8]]
    heading = f"📜 <b>Histórico</b> · 🌐 <code>Turno {view.round_number}</code>"
    blocks.append("\n\n".join((heading, "\n".join(history))) if history else heading)
    # Sem contador na tela: o prazo é cuidado pelo vigia silencioso (combat_timer).
    if view.waiting:
        blocks.append("⏳ Você age a partir do próximo turno.")
    elif view.acted:
        blocks.append(ACTION_REGISTERED)
    rows: list[list[InlineKeyboardButton]] = []
    if view.seconds_left > 0 and not view.waiting and not view.acted:
        number = view.round_number
        rows.append([_button("⚔️ Atacar", f"flg:a:atk:{number}")])
        rows.append([_button("🛡️ Defender", f"flg:a:def:{number}")])
        for slot, art in view.art_slots:
            rows.append([_button(art_label(art), f"flg:a:art{slot}:{number}")])
        rows.append([_button("🧪 Consumíveis", f"flg:a:con:{number}")])
    rows.append([_button("🚪 Sair do Combate", "flg:leave")])
    # ``timer`` liga o vigia: a tela se redesenha sozinha quando a rodada abre ou fecha.
    return Screen(
        "\n\n".join(blocks),
        "menu.despertar",
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
        timer=f"flagelo:{view.event_id.hex}",
    )


def render_ally_targets(rows_data, kind: str, number: int) -> Screen:
    rows = [
        [_button(name, f"flg:t:{kind}:{number}:c{character_id.hex}")]
        for character_id, name in rows_data
    ]
    rows.append([_button("↩️ Retornar", "flg:fight")])
    return Screen(
        "🎯 <b>Escolha o aliado</b>", IMAGE, InlineKeyboardMarkup(inline_keyboard=rows), "HTML"
    )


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


def render_notice(kind: str, name: str, short_name: str, region: str) -> str:
    """Os dois únicos avisos da comunidade (§18), texto da especificação."""
    if kind == "spawn":
        return f"⚠️ O Despertar começou.\n\n{name}, despertou {_IN_REGION[region]} {region}."
    return f"🏆 O Flagelo foi derrotado.\n\n{short_name} caiu. O ciclo do Despertar recomeçou."
