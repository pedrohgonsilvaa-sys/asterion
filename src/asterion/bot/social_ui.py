"""Telegram screens for Vínculos (GDD v1.6.0 §31). Player text is sent without parse mode."""

from __future__ import annotations

import re
from datetime import datetime
from html import escape
from math import ceil

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.social import (
    CardPage,
    PlayerCard,
    PublicProfile,
    RelatoView,
    RequestsView,
)
from asterion.bot.asset_catalog import character_key
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import home
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain.calendar_cycles import CYCLE_TIMEZONE
from asterion.domain.social import MAX_BLOCKED, MAX_FRIENDS, PAGE_SIZE

_IMAGE = "menu.social"
_REF = re.compile(r"\nRef: (so:[\w:-]+)$")

SEARCH_KIND = "so:search"  # tipo do pedido de texto de Buscar Jogador
SEARCH_PROMPT = (
    "Cada aventureiro é conhecido pelo nome que carrega. Envie no chat o nome do jogador "
    "que você procura, escrito como ele aparece em Asterion."
)
SEARCH_TEXT = (
    "Os caminhos de Asterion são vastos, e nem todo aventureiro permanece um estranho por "
    "muito tempo. Procure pelo nome de quem deseja encontrar, siga os rastros deixados pela "
    "estrada e descubra outros personagens que cruzam o mesmo mundo que você."
)

_ERRORS = {
    "no_character": "Crie um personagem para usar Vínculos.",
    "not_found": "Este personagem não está disponível.",
    "self": "Essa ação não vale para o seu próprio personagem.",
    "unavailable": "Essa ação não está disponível para este personagem.",
    "already_friends": "Vocês já são Amigos.",
    "incoming_pending": "Este personagem já enviou um pedido para você. Veja em Pedidos.",
    "friends_full": f"Sua lista já tem o máximo de {MAX_FRIENDS} Amigos.",
    "target_full": "Este personagem não pode receber pedidos agora.",
    "sent_full": "Você atingiu o limite de pedidos enviados.",
    "blocked_full": f"Sua lista já tem o máximo de {MAX_BLOCKED} Bloqueados.",
    "request_gone": "Este pedido não existe mais.",
    "query_invalid": "Nome inválido. Envie de 2 a 16 caracteres.",
    "name_not_found": "Nome incorreto: nenhum aventureiro com esse nome.",
    "search_rate_limited": "Muitas buscas em pouco tempo. Tente de novo em um minuto.",
    "no_story": "Escreva uma História antes de compartilhar.",
    "story_too_long": "Encurte a História para compartilhar.",
    "story_forbidden": "Remova links e menções da História para compartilhar.",
    "community_unavailable": "O tópico Relatos ainda não foi configurado.",
    "post_failed": "Não consegui publicar o Relato. A Recarga não foi usada.",
}


def error_text(code: str, available_at: datetime | None = None, now: datetime | None = None) -> str:
    if code == "share_cooldown" and available_at is not None and now is not None:
        minutes = max(1, ceil((available_at - now).total_seconds() / 60))
        return f"Compartilhar História estará disponível em {minutes} min."
    return _ERRORS.get(code, "Esta ação não está mais disponível.")


def parse_ref(text: str | None) -> str | None:
    match = _REF.search(text or "")
    return None if match is None else match.group(1)


def _button(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


# Molde 16-21: as telas do Social têm ↩️ Retornar e, depois, 🏠 Menu Principal.
_BACK = [_button("↩️ Retornar", "links:root")]


def _card_label(card: PlayerCard) -> str:
    return f"{card.name} · Nv.{card.level} · {card.character_class}"


_LEGACY_EMOJI = "🏛️"
_ROMAN = ("", "I", "II", "III", "IV", "V")


def _day(moment: datetime) -> str:
    return moment.astimezone(CYCLE_TIMEZONE).strftime("%d/%m")


def _entry(number: int, card: PlayerCard, date_label: str | None = None) -> str:
    """Bloco de um jogador: #N 🏹 [TAG] Nome (negrito) · Nv. X, Legado (se houver) e data."""
    emoji = CLASS_EMOJI.get(card.character_class, "👤")
    tag = f"[{escape(card.guild_tag)}] " if card.guild_tag else ""
    lines = [f"#{number} {emoji} <b>{tag}{escape(card.name)}</b> · <code>Nv. {card.level}</code>"]
    if card.legacy_level > 0:
        lines.append(
            f"{_LEGACY_EMOJI} <code>Legado {_ROMAN[min(card.legacy_level, len(_ROMAN) - 1)]}</code>"
        )
    if date_label and card.since is not None:
        lines.append(f"📅 {date_label} {_day(card.since)}")
    return "\n".join(lines)


def _profile_button(number: int, card: PlayerCard, origin: str) -> InlineKeyboardButton:
    emoji = CLASS_EMOJI.get(card.character_class, "👤")
    return _button(f"#{number} {emoji}", f"so:p:{card.character_id.hex}:{origin}")


def _roster(
    view: CardPage,
    title: str,
    description: str,
    empty: str,
    section: str,
    date_label: str | None,
    actions,
    origin: str,
) -> Screen:
    """Lista numerada de jogadores; ``actions(card)`` devolve os botões depois do #N."""
    if not view.cards:
        # ``empty`` é texto puro, no mesmo itálico das outras descrições.
        text = f"<b>{escape(title)}</b>\n\n<i>{escape(empty)}</i>"
        return Screen(text, _IMAGE, _keyboard([_BACK, home()]), "HTML")
    first = view.page * PAGE_SIZE + 1
    entries = "\n\n".join(
        _entry(first + index, card, date_label) for index, card in enumerate(view.cards)
    )
    text = f"<b>{escape(title)}</b>\n\n<i>{escape(description)}</i>\n\n{entries}"
    rows = [
        [_profile_button(first + index, card, origin), *actions(card)]
        for index, card in enumerate(view.cards)
    ]
    pages = max(1, ceil(view.total / PAGE_SIZE))
    navigation = []
    if view.page > 0:
        navigation.append(_button("←", f"so:{section}:{view.page - 1}"))
    if view.page + 1 < pages:
        navigation.append(_button("→", f"so:{section}:{view.page + 1}"))
    if navigation:
        rows.append(navigation)
    rows.extend([_BACK, home()])
    return Screen(text, _IMAGE, _keyboard(rows), "HTML")


SOCIAL_TEXT = (
    "Ninguém atravessa a estrada sozinho. Aqui ficam seus Amigos, os pedidos que chegaram, "
    "os aventureiros que cruzaram seu caminho e os que você decidiu afastar."
)


def render_links_hub() -> Screen:
    """Tela Social: descrição em itálico e botões com emoji, no molde dos outros menus."""
    keyboard = _keyboard(
        [
            [_button("👥 Amigos", "so:friends")],
            [_button("🛡️ Grupo", "group:root")],
            [_button("📩 Pedidos", "so:requests")],
            [_button("🕯️ Recentes", "so:recents")],
            [_button("🚫 Bloqueados", "so:blocked")],
            [_button("🔎 Buscar Jogador", "so:search")],
            [_button("↩️ Retornar", "menu:back")],
        ]
    )
    return Screen(f"🤝 <b>Social</b>\n\n<i>{SOCIAL_TEXT}</i>", _IMAGE, keyboard, "HTML")


FRIENDS_TEXT = (
    "Seus Amigos aparecem aqui, reunidos em um só lugar para que você possa acompanhar seus "
    "caminhos, conversar e interagir com eles enquanto percorre Asterion. Afinal, algumas "
    "jornadas são feitas para serem compartilhadas."
)
FRIENDS_EMPTY = (
    "Você ainda não tem Amigos em Asterion. Use Buscar Jogador para encontrar outros "
    "aventureiros, cruzar caminhos e começar a construir sua rede — porque algumas jornadas "
    "são melhores quando há alguém para percorrê-las ao seu lado."
)
RECENTS_TEXT = (
    "Aqui ficam os aventureiros com quem seus caminhos se cruzaram recentemente. Quem jogar "
    "com você em Grupo, Masmorra, Arena, Duelo ou Troca permanecerá nesta lista por 14 dias, "
    "antes que os rastros dessa jornada desapareçam."
)
BLOCKED_TEXT = (
    "Aqueles que você escolheu manter à distância aparecem aqui, permanecendo na sua lista "
    "enquanto o bloqueio estiver ativo."
)
BLOCKED_EMPTY = (
    "Nenhum jogador está bloqueado. Aqueles que você escolher manter à distância aparecerão "
    "aqui, permanecendo na sua lista enquanto o bloqueio estiver ativo."
)
REQUESTS_TEXT = (
    "Aqui ficam os pedidos de amizade que chegaram até você e os que você enviou. Quando outro "
    "aventureiro decidir cruzar seu caminho, a solicitação aparecerá aqui para que você possa "
    "aceitá-la — ou recusá-la."
)

# Emojis dos botões de ação (o primeiro botão de cada linha é sempre #N + emoji da Classe).
GROUP_EMOJI = "👥"
UNFRIEND_EMOJI = "💔"
BLOCK_EMOJI = "🚫"
UNBLOCK_EMOJI = "🔓"
ADD_EMOJI = "🤝"
ACCEPT_EMOJI = "✅"
DECLINE_EMOJI = "❌"
CANCEL_EMOJI = "🗑️"


def render_friends(view: CardPage) -> Screen:
    def actions(card: PlayerCard) -> list[InlineKeyboardButton]:
        key = card.character_id.hex
        return [
            _button(GROUP_EMOJI, f"so:grp:{key}"),
            _button(UNFRIEND_EMOJI, f"so:fr:{key}"),
            _button(BLOCK_EMOJI, f"so:blk:{key}"),
        ]

    return _roster(
        view, "🤝 Amigos", FRIENDS_TEXT, FRIENDS_EMPTY, "friends", "Amigos desde", actions, "f"
    )


def render_recents(view: CardPage) -> Screen:
    def actions(card: PlayerCard) -> list[InlineKeyboardButton]:
        key = card.character_id.hex
        return [_button(ADD_EMOJI, f"so:sa:{key}"), _button(BLOCK_EMOJI, f"so:blk:{key}")]

    return _roster(view, "🕯️ Recentes", RECENTS_TEXT, RECENTS_TEXT, "recents", None, actions, "c")


def render_group_picker(friends: CardPage, recents: CardPage) -> Screen:
    """Convidar ao Grupo: Amigos e Recentes, com Adicionar para quem ainda não é amigo."""
    friend_keys = {card.character_id.hex for card in friends.cards}
    text = [
        "<b>👥 Convidar ao Grupo</b>",
        "",
        "<i>Escolha quem convidar. O convite expira em 10 minutos.</i>",
    ]
    rows: list[list[InlineKeyboardButton]] = []
    if friends.cards:
        text.extend(["", "<b>🤝 Amigos</b>"])
        for card in friends.cards:
            emoji = CLASS_EMOJI.get(card.character_class, "👤")
            rows.append(
                [_button(f"{emoji} {card.name[:14]}", f"so:gpi:{card.character_id.hex}")]
            )
    recent_only = [card for card in recents.cards if card.character_id.hex not in friend_keys]
    if recent_only:
        text.extend(["", "<b>🕯️ Recentes</b>"])
        for card in recent_only:
            key = card.character_id.hex
            emoji = CLASS_EMOJI.get(card.character_class, "👤")
            rows.append(
                [
                    _button(f"{emoji} {card.name[:14]}", f"so:gpi:{key}"),
                    _button("🤝 Adicionar", f"so:gpa:{key}"),
                ]
            )
    if not rows:
        text.extend(
            [
                "",
                "<i>Ninguém por aqui ainda. Jogue com outros aventureiros em Masmorra, Arena, "
                "Duelo ou Troca, ou use Buscar Jogador.</i>",
            ]
        )
    rows.append([_button("📩 Convites", "group:inbox")])
    rows.extend([[_button("↩️ Retornar", "group:root")], home()])
    return Screen("\n".join(text), _IMAGE, _keyboard(rows), "HTML")


def render_blocked(view: CardPage) -> Screen:
    def actions(card: PlayerCard) -> list[InlineKeyboardButton]:
        return [_button(UNBLOCK_EMOJI, f"so:ub:{card.character_id.hex}")]

    return _roster(
        view, "🚫 Bloqueados", BLOCKED_TEXT, BLOCKED_EMPTY, "blocked", "Bloqueado em", actions, "b"
    )


def render_search_prompt(error: str | None = None) -> Screen:
    """Buscar Jogador: a própria tela vira o pedido de texto, como no Mercado."""
    body = f"{error}\n\n{SEARCH_PROMPT}" if error else SEARCH_PROMPT
    text = f"<b>🔎 Buscar Jogador</b>\n\n<i>{escape(SEARCH_TEXT)}</i>\n\n<i>{escape(body)}</i>"
    return Screen(text, _IMAGE, _keyboard([_BACK, home()]), "HTML")


def render_requests(view: RequestsView) -> Screen:
    """Pedidos recebidos e enviados, numerados em sequência; sumem ao serem resolvidos."""
    # Telegram rejects a keyboard above 100 buttons; 30 + 20 requests would exceed it.
    incoming = view.incoming[:PAGE_SIZE]
    outgoing = view.outgoing[:PAGE_SIZE]
    title = "📩 Pedidos"
    if not incoming and not outgoing:
        text = f"<b>{title}</b>\n\n<i>{escape(REQUESTS_TEXT)}</i>"
        return Screen(text, _IMAGE, _keyboard([_BACK, home()]), "HTML")
    entries: list[str] = []
    rows: list[list[InlineKeyboardButton]] = []
    number = 0
    for item in incoming:
        number += 1
        entries.append(_entry(number, item.card, "Recebido em"))
        request = item.request_id.hex
        rows.append(
            [
                _profile_button(number, item.card, "r"),
                _button(ACCEPT_EMOJI, f"so:acc:{request}"),
                _button(DECLINE_EMOJI, f"so:dec:{request}"),
            ]
        )
    for item in outgoing:
        number += 1
        entries.append(_entry(number, item.card, "Enviado em"))
        rows.append(
            [
                _profile_button(number, item.card, "r"),
                _button(CANCEL_EMOJI, f"so:can:{item.request_id.hex}"),
            ]
        )
    rows.extend([_BACK, home()])
    text = f"<b>{title}</b>\n\n<i>{escape(REQUESTS_TEXT)}</i>\n\n" + "\n\n".join(entries)
    return Screen(text, _IMAGE, _keyboard(rows), "HTML")


# De onde o jogador abriu o perfil: o Retornar volta para essa lista.
_ORIGINS = {
    "r": "so:requests",
    "f": "so:friends",
    "c": "so:recents",
    "b": "so:blocked",
    "s": "so:search",
}


def _suffix(origin: str | None) -> str:
    return f":{origin}" if origin in _ORIGINS else ""


def render_public_profile(
    view: PublicProfile, notice: str | None = None, origin: str | None = None
) -> Screen:
    emoji = CLASS_EMOJI.get(view.character_class, "👤")
    tag = f"[{escape(view.guild_tag)}] " if view.guild and view.guild_tag else ""
    lines = [
        "<b>👤 Perfil do Jogador</b>",
        "",
        f"{emoji} <b>{tag}{escape(view.name)}</b> · <code>Nv. {view.level}</code>",
    ]
    if notice:
        lines[:0] = [f"<i>{escape(notice)}</i>", ""]
    if view.legacy_level > 0:
        roman = _ROMAN[min(view.legacy_level, len(_ROMAN) - 1)]
        lines.append(f"{_LEGACY_EMOJI} <code>Legado {roman}</code>")
    if view.title:
        lines.append(f"🎖️ <code>{escape(view.title)}</code>")
    if view.guild:
        lines.append(f"🏰 <code>{escape(view.guild)}</code>")
    if view.history:
        heading = view.history_title or "História"
        lines.extend(["", f"📜 <b>{escape(heading)}</b>", "", f"<i>{escape(view.history)}</i>"])
    keyboard = _keyboard(_profile_rows(view, origin))
    # A skin atual do jogador: o retrato da raça, do gênero e da classe dele.
    image, fallback = "menu.social", None
    if view.gender:
        image = character_key(view.race, view.gender, view.character_class)
        fallback = character_key(view.race, view.gender)
    return Screen("\n".join(lines), image, keyboard, "HTML", fallback_image_key=fallback)


def _back_row(origin: str | None) -> list[InlineKeyboardButton]:
    return [_button("↩️ Retornar", _ORIGINS.get(origin or "", "links:root"))]


def _profile_rows(
    view: PublicProfile, origin: str | None = None
) -> list[list[InlineKeyboardButton]]:
    key = view.character_id.hex
    end = _suffix(origin)
    rows: list[list[InlineKeyboardButton]] = []
    if view.is_self:
        return [_back_row(origin), home()]
    if view.blocked_by_me:
        rows.append([_button("🔓 Desbloquear", f"so:unb:{key}{end}")])
    else:
        if view.incoming_request_id is not None:
            request = view.incoming_request_id.hex
            rows.append([_button("✅ Aceitar", f"so:acc:{request}")])
            rows.append([_button("❌ Recusar", f"so:dec:{request}")])
        elif view.outgoing_request_id is not None:
            rows.append([_button("🗑️ Cancelar Pedido", f"so:can:{view.outgoing_request_id.hex}")])
        elif view.is_friend:
            rows.append([_button("💔 Remover Amigo", f"so:rm:{key}{end}")])
        elif not view.blocked_me:
            rows.append([_button("🤝 Adicionar Amigo", f"so:add:{key}{end}")])
        rows.append([_button("🚫 Bloquear", f"so:blk:{key}{end}")])
    rows.extend([_back_row(origin), home()])
    return rows


def render_confirm_block(view: PublicProfile, origin: str | None = None) -> Screen:
    key = view.character_id.hex
    end = _suffix(origin)
    return Screen(
        f"🚫 Bloquear {view.name}?\n\n"
        "Vocês deixam de ser Amigos e os pedidos entre vocês são apagados. "
        "Depois disso não há convite direto de Grupo, Guilda, Troca ou Duelo entre vocês.",
        _IMAGE,
        _keyboard(
            [
                [_button("Confirmar Bloqueio", f"so:bly:{key}{end}")],
                [_button("← Perfil", f"so:p:{key}{end}")],
            ]
        ),
    )


def render_relato(view: RelatoView, notice: str | None = None) -> Screen:
    lines = [f"📖 Relato de {view.author_name}", "", view.body]
    if notice:
        lines[:0] = [notice, ""]
    return Screen(
        "\n".join(lines),
        _IMAGE,
        _keyboard(
            [
                [_button("Abrir Perfil", f"so:p:{view.character_id.hex}")],
                [_button("Denunciar Relato", f"so:repr:{view.relato_id.hex}")],
                _BACK,
            ]
        ),
    )


def relato_message(view: RelatoView) -> str:
    return (
        f"📖 Relato de {view.author_name}\n\n{view.body}\n\n"
        "História escrita pelo jogador. Não é lore oficial de Asterion."
    )


def relato_keyboard(link: str | None) -> InlineKeyboardMarkup | None:
    if link is None:
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Abrir no Bot", url=link)]]
    )
