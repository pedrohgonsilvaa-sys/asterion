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
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import home
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain.social import MAX_BLOCKED, MAX_FRIENDS, PAGE_SIZE

_IMAGE = "links"
_REF = re.compile(r"\nRef: (so:[\w:-]+)$")

SEARCH_KIND = "so:search"  # tipo do pedido de texto de Buscar Jogador
SEARCH_PROMPT = "✏️ Envie no chat o nome do jogador."
SEARCH_TEXT = (
    "Os caminhos de Asterion são vastos, e nem todo aventureiro permanece um estranho por "
    "muito tempo. Procure pelo nome de quem deseja encontrar, siga os rastros deixados pela "
    "estrada e descubra outros personagens que cruzam o mesmo mundo que você. Talvez seja o "
    "início de uma amizade, uma rivalidade… ou apenas mais um nome que sua jornada não "
    "deixará esquecer."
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
    "query_invalid": "Envie de 2 a 16 caracteres.",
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


def _paged(view: CardPage, title: str, empty: str, section: str) -> Screen:
    pages = max(1, ceil(view.total / PAGE_SIZE))
    if view.cards:
        text, parse_mode = f"{title} · {view.total}", None
    else:
        text, parse_mode = f"<b>{escape(title)}</b>\n\n<i>{escape(empty)}</i>", "HTML"
    rows = [[_button(_card_label(card), f"so:p:{card.character_id.hex}")] for card in view.cards]
    navigation = []
    if view.page > 0:
        navigation.append(_button("←", f"so:{section}:{view.page - 1}"))
    if view.page + 1 < pages:
        navigation.append(_button("→", f"so:{section}:{view.page + 1}"))
    if navigation:
        rows.append(navigation)
    rows.extend([_BACK, home()])
    return Screen(text, _IMAGE, _keyboard(rows), parse_mode)


SOCIAL_TEXT = (
    "Ninguém atravessa a estrada sozinho. Aqui ficam seus Amigos, os pedidos que chegaram, "
    "os aventureiros que cruzaram seu caminho e os que você decidiu afastar."
)


def render_links_hub(
    friends: int = 0,
    incoming: int = 0,
    outgoing: int = 0,
    recents: int = 0,
    blocked: int = 0,
) -> Screen:
    friends_text = (
        "Você ainda não tem Amigos. Use Buscar Jogador." if friends == 0 else None
    )
    requests_text = (
        "Nenhum pedido pendente."
        if incoming == 0 and outgoing == 0
        else "Há pedidos pendentes."
    )
    blocked_text = (
        "Nenhum personagem bloqueado."
        if blocked == 0
        else "Personagens bloqueados não podem interagir com você."
    )
    parts = [f"🤝 <b>Amigos</b> · <code>{friends}</code>"]
    if friends_text is not None:
        parts[0] += f"\n\n{friends_text}"
    parts.append(
        f"📩 <b>Pedidos</b> · <code>{incoming}</code> recebidos · "
        f"<code>{outgoing}</code> enviados\n\n{requests_text}"
    )
    parts.append(
        f"🕯️ <b>Recentes</b> · <code>{recents}</code>\n\n"
        "Quem jogar com você em Grupo, Masmorra, Arena, Duelo ou Troca "
        "aparece aqui por 14 dias."
    )
    parts.append(f"🚫 <b>Bloqueados</b> · <code>{blocked}</code>\n\n{blocked_text}")
    parts.append("🔎 <b>Buscar Jogador</b>\n\n" + SEARCH_PROMPT)
    text = "\n\n".join(parts)
    keyboard = _keyboard(
        [
            [_button("👥 Amigos", "so:friends")],
            [_button("📩 Pedidos", "so:requests")],
            [_button("🕯️ Recentes", "so:recents")],
            [_button("🚫 Bloqueados", "so:blocked")],
            [_button("🔎 Buscar Jogador", "so:search")],
            [_button("🏠 Menu Principal", "menu:back")],
        ]
    )
    return Screen(text, _IMAGE, keyboard, "HTML")

FRIENDS_TEXT = (
    "Seus Amigos aparecem aqui, reunidos em um só lugar para que você possa acompanhar seus "
    "caminhos, conversar e interagir com eles enquanto percorre Asterion. Afinal, algumas "
    "jornadas são feitas para serem compartilhadas."
)


def render_friends(view: CardPage) -> Screen:
    """Molde 17: Amigos como linhas (emoji da Classe e Nv.), sem botão por amigo."""
    if not view.cards:
        return _paged(
            view,
            "🤝 Amigos",
            "Você ainda não tem Amigos em Asterion. Use <b>Buscar Jogador</b> para encontrar "
            "outros aventureiros, cruzar caminhos e começar a construir sua rede — porque algumas "
            "jornadas são melhores quando há alguém para percorrê-las ao seu lado.",
            "friends",
        )
    pages = max(1, ceil(view.total / PAGE_SIZE))
    entries = "\n\n".join(
        f"{CLASS_EMOJI.get(card.character_class, '👤')} <b>{escape(card.name)}</b>\n"
        f"📈 <code>Nv. {card.level}</code>"
        for card in view.cards
    )
    text = f"<b>🤝 Amigos</b>\n\n<i>{escape(FRIENDS_TEXT)}</i>\n\n{entries}"
    navigation = []
    if view.page > 0:
        navigation.append(_button("←", f"so:friends:{view.page - 1}"))
    if view.page + 1 < pages:
        navigation.append(_button("→", f"so:friends:{view.page + 1}"))
    rows = [navigation] if navigation else []
    rows.extend([_BACK, home()])
    return Screen(text, _IMAGE, _keyboard(rows), "HTML")


def render_recents(view: CardPage) -> Screen:
    return _paged(
        view,
        "🕯️ Recentes",
        "Aqui ficam os aventureiros com quem seus caminhos se cruzaram recentemente. Quem jogar "
        "com você em <b>Grupo, Masmorra, Arena, Duelo ou Troca</b> permanecerá nesta lista por "
        "<b>14 dias</b>, antes que os rastros dessa jornada desapareçam.",
        "recents",
    )


def render_blocked(view: CardPage) -> Screen:
    return _paged(
        view,
        "🚫 Bloqueados",
        "Nenhum jogador está bloqueado. Aqueles que você escolher manter à distância aparecerão "
        "aqui, permanecendo na sua lista enquanto o bloqueio estiver ativo.",
        "blocked",
    )


def render_search_prompt(error: str | None = None) -> Screen:
    """Buscar Jogador: a própria tela vira o pedido de texto, como no Mercado."""
    body = f"⚠️ {escape(error)}\n\n{SEARCH_PROMPT}" if error else SEARCH_PROMPT
    text = f"<b>🔎 Buscar Jogador</b>\n\n<i>{escape(SEARCH_TEXT)}</i>\n\n{escape(body)}"
    return Screen(text, _IMAGE, _keyboard([_BACK, home()]), "HTML")


def render_search_results(cards: tuple[PlayerCard, ...]) -> Screen:
    text = "🔎 Resultado da busca" if cards else "🔎 Nenhum personagem encontrado."
    rows = [[_button(_card_label(card), f"so:p:{card.character_id.hex}")] for card in cards]
    rows.append([_button("Buscar novamente", "so:search")])
    rows.append(_BACK)
    return Screen(text, _IMAGE, _keyboard(rows))


def render_requests(view: RequestsView) -> Screen:
    lines = [f"📩 Pedidos · {len(view.incoming)} recebidos · {len(view.outgoing)} enviados"]
    rows: list[list[InlineKeyboardButton]] = []
    # Telegram rejects a keyboard above 100 buttons; 30 + 20 requests would exceed it.
    for item in view.incoming[:PAGE_SIZE]:
        rows.append([_button(_card_label(item.card), f"so:p:{item.card.character_id.hex}")])
        rows.append(
            [
                _button("Aceitar", f"so:acc:{item.request_id.hex}"),
                _button("Recusar", f"so:dec:{item.request_id.hex}"),
            ]
        )
    for item in view.outgoing[:PAGE_SIZE]:
        rows.append(
            [
                _button(f"Enviado · {item.card.name}", f"so:p:{item.card.character_id.hex}"),
                _button("Cancelar", f"so:can:{item.request_id.hex}"),
            ]
        )
    if not rows:
        return Screen(
            "<b>📩 Pedidos</b>\n\n<i>Nenhum pedido aguarda sua resposta. Quando outro aventureiro "
            "decidir cruzar seu caminho e enviar uma solicitação, ela aparecerá aqui para que você "
            "possa aceitá-la — ou recusá-la.</i>",
            _IMAGE,
            _keyboard([_BACK, home()]),
            "HTML",
        )
    rows.extend([_BACK, home()])
    return Screen("\n".join(lines), _IMAGE, _keyboard(rows))


def render_public_profile(view: PublicProfile, notice: str | None = None) -> Screen:
    lines = [f"📇 {view.name}", ""]
    if notice:
        lines[:0] = [notice, ""]
    lines.append(f"Nv.{view.level} · Legado {view.legacy_level}")
    path = f" · {view.selected_path}" if view.selected_path else ""
    lines.append(f"{view.race} · {view.character_class}{path}")
    if view.guild:
        lines.append(f"🏰 Guilda · {view.guild}")
    if view.title:
        lines.append(f"🎖️ {view.title}")
    if view.elo:
        lines.append(f"⚔️ Elo · {view.elo}")
    lines.append(f"🏅 Feitos · {view.feats}")
    if view.history:
        lines.extend(["", "📖 História", "", view.history])
    return Screen("\n".join(lines), _IMAGE, _keyboard(_profile_rows(view)))


def _profile_rows(view: PublicProfile) -> list[list[InlineKeyboardButton]]:
    key = view.character_id.hex
    rows: list[list[InlineKeyboardButton]] = []
    if view.is_self:
        return [_BACK]
    if view.blocked_by_me:
        rows.append([_button("Desbloquear", f"so:unb:{key}")])
    else:
        if view.incoming_request_id is not None:
            request = view.incoming_request_id.hex
            rows.append(
                [_button("Aceitar", f"so:acc:{request}"), _button("Recusar", f"so:dec:{request}")]
            )
        elif view.outgoing_request_id is not None:
            rows.append([_button("Cancelar Pedido", f"so:can:{view.outgoing_request_id.hex}")])
        elif view.is_friend:
            rows.append([_button("Remover Amigo", f"so:rm:{key}")])
        elif not view.blocked_me:
            rows.append([_button("Adicionar Amigo", f"so:add:{key}")])
        rows.append([_button("Bloquear", f"so:blk:{key}")])
    if view.history:
        rows.append([_button("Denunciar História", f"so:rep:{key}")])
    rows.append(_BACK)
    return rows


def render_confirm_block(view: PublicProfile) -> Screen:
    key = view.character_id.hex
    return Screen(
        f"🚫 Bloquear {view.name}?\n\n"
        "Vocês deixam de ser Amigos e os pedidos entre vocês são apagados. "
        "Depois disso não há convite direto de Grupo, Guilda, Troca ou Duelo entre vocês.",
        _IMAGE,
        _keyboard(
            [
                [_button("Confirmar Bloqueio", f"so:bly:{key}")],
                [_button("← Perfil", f"so:p:{key}")],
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
