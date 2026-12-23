"""Telegram: Arena, Arena da Vigília e Arena de Duelo.

Textos, ordem e formatação seguem o MD aprovado "ASTERION — Arena da Vigília e PvP
Privado" (2026-11-29). Exemplos do MD são moldes: nomes, Classes, TAGs, Elo, Renome,
posição, código, formato e times vêm sempre do estado real.
"""

from __future__ import annotations

from datetime import datetime, time
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.pvp import (
    ConfirmationView,
    DuelInviteView,
    DuelPreviewView,
    HallView,
    HistoryView,
    PvpCombatView,
    PvpHubView,
    PvpMessageView,
    PvpResultView,
    PvpView,
    QueueView,
    RankingRow,
    RankingView,
    RoomMemberView,
    RoomView,
)
from asterion.bot.combat_ui import render_combat
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.ui_format import back_home, home, options
from asterion.domain.arena import (
    ARENA_TIMEZONE,
    ARENA_WINDOWS,
    PLACEMENT_MATCHES,
    ROOM_SIZES,
    elo_for,
)
from asterion.domain.conquest_shop import ARENA, shop_open
from asterion.domain.pvp_flavor import pvp_flavor

DUEL_PROMPT_REF = "pvp:duel"
ROOM_PROMPT_REF = "pvp:room"
_IMAGE = "pvp"
_OUTCOME = {"win": ("🏆", "Vitória"), "loss": ("💀", "Derrota"), "draw": ("⚖️", "Empate")}
_REASONS = {
    "surrender": "Encerrado por Rendição.",
    "afk": "Encerrado por ausência (AFK).",
}
_CLASS_NAMES = {
    "sentinela": "Sentinela",
    "errante": "Errante",
    "vigia": "Vigia",
    "tecelao": "Tecelão",
    "oraculo": "Oráculo",
    "luminar": "Luminar",
}
_ERRORS = {
    "no_character": "Crie um personagem antes de entrar no PvP.",
    "window_closed": "A Arena da Vigília está fechada agora. Veja os horários no Calendário.",
    "cycle_closed": (
        "O ciclo competitivo terminou e a Classificação da Vigília está sendo fechada. "
        "A fila volta a abrir depois da finalização."
    ),
    "queue_blocked": "Sua entrada na fila está em Recarga.",
    "busy": "Conclua sua atividade atual antes de entrar no PvP.",
    "opponent_busy": "Esse personagem não pode duelar agora.",
    "invite_open": "Você já tem um convite de Duelo em aberto.",
    "target_not_found": "Personagem não encontrado.",
    "duel_self": "Escolha outro personagem para desafiar.",
    "not_found": "Esta partida não existe mais.",
    "expired": "Este convite ou confirmação já expirou.",
    "surrender_round": "A Rendição fica disponível a partir da Rodada 5.",
    "room_not_found": "Arena de Duelo não encontrada. Confira o código e tente de novo.",
    "room_full": "Esta Arena de Duelo já está completa.",
    "room_open": "Você já está em outra Arena de Duelo.",
    "room_leader": "Somente o líder da Arena de Duelo pode fazer isso.",
    "room_not_full": "A Arena de Duelo ainda não está completa.",
    "room_not_ready": "Aguarde todos os participantes ficarem prontos.",
    "teams_incomplete": "Os dois times precisam estar completos.",
    "team_full": "O outro time já está completo.",
    "room_busy": "Um participante não pode lutar agora.",
}


def error_text(code: str) -> str:
    return _ERRORS.get(code, "Esta ação não está mais disponível.")


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(*rows: list[InlineKeyboardButton]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[row for row in rows if row])


_BACK = [_button("↩️ Retornar", "pvp:hub")]
_BACK_VIGIL = [_button("↩️ Retornar", "pvp:vig")]

# MD da Arena §2: emoji de cada Elo.
ELO_EMOJI = {
    "Brasa": "🔥",
    "Chama": "🕯️",
    "Forjado": "⚒️",
    "Ascendente": "🪽",
    "Arauto": "📯",
    "Regente": "👑",
}
# Fase C3 (moldes 13, 14 e Alterações 2 §2): textos da Arena, da Vigília e da Arena de Duelo.
ARENA_TEXT = (
    "Na Arena não há criatura para culpar: do outro lado está alguém que treinou tanto quanto "
    "você. A Vigília mede o seu nome contra o dos outros em lutas que contam para a "
    "Classificação; as Arenas de Duelo reúnem amigos e rivais em duelos e combates por times, "
    "sem nada em jogo além do orgulho."
)
VIGIL_TEXT = (
    "A Vigília só acende as tochas em certas horas do dia, e quem entra luta pelo próprio "
    "nome. Cada vitória soma Renome e cada derrota cobra o seu preço; o Elo mostra onde você "
    "está entre os que ainda estão de pé."
)
DUEL_ARENA_TEXT = (
    "Uma Arena de Duelo é um combate combinado entre aventureiros, longe da Classificação. "
    "Crie a sua e passe o código para quem vai lutar, ou entre com o código que recebeu."
)
ARENA_IMAGE = "menu.arena_vigilia"
RANKING_TEXT = (
    "Os aventureiros que participam da Ranqueada competem por Renome e posição dentro da "
    "Crônica vigente. A classificação registra o desempenho dos competidores e mostra "
    "aqueles que ocupam as posições de maior destaque na Vigília."
)
HALL_TEXT = (
    "Registros de Crônicas encerradas permanecem preservados no Salão da Vigília. Consulte "
    "os competidores que marcaram cada ciclo e os resultados finais de suas campanhas."
)
HISTORY_TEXT = (
    "Consulte suas partidas recentes da Arena da Vigília e acompanhe os resultados que "
    "marcaram sua campanha competitiva."
)
CREATE_ROOM_TEXT = (
    "Escolha o formato do combate. A Arena de Duelo nasce com um código próprio, que você "
    "passa para quem vai lutar."
)
JOIN_ROOM_TEXT = (
    "Quem cria uma Arena de Duelo recebe um código próprio. Com ele, você entra no time que "
    "ainda tiver vaga e escolhe o lado em que vai lutar. Peça o código a quem abriu a Arena "
    "e envie no chat exatamente como o recebeu. Quando os dois times estiverem cheios, o "
    "líder da Arena inicia o combate."
)
ROOM_TEXT = (
    "Passe o código para quem vai lutar. Cada um escolhe o lado; quando os dois times "
    "estiverem cheios, o líder inicia o combate."
)
JOIN_ROOM_PROMPT = (
    "<i>Envie no chat o código da Arena em que deseja entrar, exatamente como você o "
    "recebeu.</i>"
)
DUEL_PROMPT = (
    "<i>Um duelo só começa quando há um rival à altura. Envie no chat o nome do personagem "
    "que você deseja desafiar, escrito como ele aparece em Asterion, e o convite será "
    "entregue a ele.</i>"
)
VICTORY_TEXT = (
    "Uma vitória que reforça sua posição entre os competidores da Arena da Vigília."
)
DEFEAT_TEXT = (
    "Uma derrota que interrompe sua sequência, mas sua campanha na Arena da Vigília continua."
)
DUEL_TEXT = "O Duelo permite desafiar outro aventureiro para um confronto direto."
DUEL_RULES = (
    "O confronto só começa depois que os dois jogadores aceitarem o desafio. Não há "
    "normalização de atributos."
)
WINDOW_ICONS = ("🕕", "🕐")


def elo_emoji(elo: str | None) -> str:
    if not elo:
        return ""
    return ELO_EMOJI.get(elo.split()[0], "")


def class_emoji(character_class: str) -> str:
    from asterion.bot.world_ui import CLASS_EMOJI

    return CLASS_EMOJI.get(character_class, "👤")


def _number(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _italic(text: str) -> str:
    return f"<i>{escape(text)}</i>"


def _elo_line(elo: str, renome: int) -> str:
    return f"{elo_emoji(elo)} <code>{escape(elo)} · {_number(renome)} Renome</code>"


def window_lines(now: datetime) -> list[str]:
    """Cada janela da Vigília com o estado real, no horário de São Paulo (§7.2)."""
    local = now.astimezone(ARENA_TIMEZONE).time()
    lines = []
    for icon, (start, end) in zip(WINDOW_ICONS, ARENA_WINDOWS, strict=False):
        state = "🟢 Aberto" if start <= local < end else "🔴 Fechado"
        lines.append(
            f"{icon} <b>{start:%H:%M} à {end:%H:%M}</b> · <code>{state}</code>"
        )
    return lines


def next_window(now: datetime) -> tuple[time, time]:
    """A janela aberta agora ou a próxima a abrir, no horário de São Paulo."""
    local = now.astimezone(ARENA_TIMEZONE).time()
    for start, end in ARENA_WINDOWS:
        if local < end:
            return start, end
    return ARENA_WINDOWS[0]


def _own_rank_lines(
    elo: str | None, renome: int, position: int | None, placement_played: int
) -> list[str]:
    """Elo, Renome e Posição; na Colocação, só a linha de Colocação (decisão 2026-11-29)."""
    if elo is None:
        return [f"🏅 <b>Colocação</b> · <code>{placement_played}/{PLACEMENT_MATCHES}</code>"]
    lines = [
        f"{elo_emoji(elo)} <b>Elo</b> · <code>{escape(elo)}</code>",
        f"⭐ <b>Renome</b> · <code>{_number(renome)}</code>",
    ]
    if position is not None:
        lines.append(f"📈 <b>Posição</b> · <code>#{position}</code>")
    return lines


def _competitor(row: RankingRow) -> str:
    """Nome → Elo → Renome em três linhas seguidas (regra crítica do MD §5 e §15)."""
    return (
        f"<b>#{row.position}</b> · {class_emoji(row.character_class)} "
        f"<b>{escape(_tag_name(row.guild_tag, row.name))}</b>\n"
        f"{elo_emoji(row.elo)} <code>{escape(row.elo)}</code>\n"
        f"⭐ <code>{_number(row.renome)} Renome</code>"
    )


def _page_line(page: int, pages: int) -> str | None:
    return f"📄 <b>Página</b> · <code>{page}/{pages}</code>" if pages > 1 else None


def _nav(prefix: str, page: int, pages: int) -> list[InlineKeyboardButton]:
    nav = []
    if page > 0:
        nav.append(_button("◀️ Anterior", f"{prefix}:{page - 1}"))
    if page + 1 < pages:
        nav.append(_button("▶️ Próxima", f"{prefix}:{page + 1}"))
    return nav


# ------------------------------------------------------------------ Arena


def _ask(prompt: str, error: str | None) -> str:
    """Erro de texto digitado (Fase C3 §A): o aviso ⚠️ fica no lugar do pedido ✏️."""
    return f"<i>{escape(error)}</i>" if error else prompt


def render_arena() -> Screen:
    """Arena — raiz (Fase C3 §13 e Alterações 2 §2)."""
    return Screen(
        "\n\n".join(("🏟️ <b>Arena</b>", _italic(ARENA_TEXT))),
        ARENA_IMAGE,
        _keyboard(
            [_button("🏆 Arena da Vigília", "pvp:vig")],
            [_button("⚔️ Arena de Duelo", "pvp:ad")],
            home(),
        ),
        "HTML",
    )


def render_duel_arena() -> Screen:
    """Arena de Duelo (Fase C3, Alterações 2 §2 e §10.1)."""
    return Screen(
        "\n\n".join(("⚔️ <b>Arena de Duelo</b>", _italic(DUEL_ARENA_TEXT))),
        ARENA_IMAGE,
        _keyboard(
            [_button("⚔️ Criar Duelo", "pvp:rm:new")],
            [_button("🔑 Entrar em Duelo", "pvp:rm:join")],
            *back_home("pvp:hub"),
        ),
        "HTML",
    )


def render_duel_prompt(error: str | None = None) -> Screen:
    """Duelo (§7.4): o nome é digitado no próprio fluxo, sem quote."""
    parts = [
        "⚔️ <b>Duelo</b>",
        f"<i>{escape(DUEL_TEXT)} {escape(DUEL_RULES)}</i>",
        _ask(DUEL_PROMPT, error),
    ]
    return Screen("\n\n".join(parts), _IMAGE, _keyboard(*back_home("pvp:hub")), "HTML")


def _clock(moment: datetime) -> str:
    return moment.astimezone(ARENA_TIMEZONE).strftime("%H:%M")


def _class_name(value: str) -> str:
    return _CLASS_NAMES.get(value, value.title())


def _render_hub(view: PvpHubView) -> Screen:
    return render_vigil(view)


def render_vigil(view: PvpHubView, *, position: int | None = None, now=None) -> Screen:
    """Arena da Vigília (Fase C3 §14): sem Próxima Janela; os horários ficam no Calendário."""
    matches = view.wins + view.losses + view.draws
    rate = view.wins * 100 // matches if matches else 0
    parts = [
        "🏆 <b>Arena da Vigília</b>",
        _italic(VIGIL_TEXT),
        "\n".join(_own_rank_lines(view.elo, view.renome, position, view.placement_played)),
        "\n".join(
            (
                f"⚔️ <b>Partidas</b> · <code>{_number(matches)}</code>",
                f"🏆 <b>Vitórias</b> · <code>{_number(view.wins)}</code>",
                f"💀 <b>Derrotas</b> · <code>{_number(view.losses)}</code>",
                f"📈 <b>Aproveitamento</b> · <code>{rate}%</code>",
            )
        ),
    ]
    rows = []
    if view.invite is not None:
        parts.append(_invite_line(view.invite))
        rows.extend(_invite_rows(view.invite))
    rows.extend(
        [
            [_button("⚔️ Entrar", "pvp:q")],
            [_button("🏆 Classificação", "pvp:rank")],
            [_button("📜 Histórico", "pvp:hist")],
            *([[_button("🏪 Loja", "cshop:a")]] if shop_open(ARENA) else []),
            *back_home("pvp:hub"),
        ]
    )
    return Screen("\n\n".join(parts), ARENA_IMAGE, _keyboard(*rows), "HTML")


def render_ranking(view: RankingView) -> Screen:
    """Classificação da Vigília (MD §5): Top 50 da Crônica atual, cinco por página."""
    own = view.own
    parts = [
        "🏆 <b>Classificação da Vigília</b>",
        _italic(RANKING_TEXT),
        _page_line(view.page + 1, view.pages),
        "\n".join(
            _own_rank_lines(
                own.elo if own is not None else None,
                own.renome if own is not None else 0,
                own.position if own is not None else None,
                view.own_placement_played,
            )
        ),
        "📜 <b>Crônica Atual</b>",
    ]
    if view.highlights:
        parts.append("\n\n".join(_competitor(row) for row in view.highlights))
    else:
        parts.append("<i>Nenhum nome registrado ainda.</i>")
    return Screen(
        "\n\n".join(part for part in parts if part),
        "menu.classificacao_vigilia",
        _keyboard(
            _nav("pvp:rank", view.page, view.pages),
            [_button("🏛️ Salão da Vigília", "pvp:hall")],
            _BACK_VIGIL,
        ),
        "HTML",
    )


def render_hall(view: HallView) -> Screen:
    """Salão da Vigília (MD §15): cada página é uma Crônica encerrada, com o Top 10."""
    from asterion.bot.ui_format import roman

    parts = ["🏛️ <b>Salão da Vigília</b>", _italic(HALL_TEXT)]
    rows: list[list[InlineKeyboardButton]] = []
    if view.number:
        parts.extend(
            [
                _page_line(view.number, view.pages),
                f"📜 <b>Crônica {roman(view.number)}</b> · <code>Encerrada</code>",
            ]
        )
        if view.rows:
            parts.append("\n\n".join(_competitor(row) for row in view.rows))
        rows.append(_nav("pvp:hall", view.number - 1, view.pages))
    else:
        parts.append("<i>Nenhuma Crônica encerrada ainda.</i>")
    rows.append([_button("↩️ Retornar", "pvp:rank")])
    return Screen("\n\n".join(part for part in parts if part), _IMAGE, _keyboard(*rows), "HTML")


def render_history(view: HistoryView) -> Screen:
    """Histórico da Arena (MD §12): Nome vs. oponente, resultado e Elo, sem linha vazia."""
    parts = [
        "📜 <b>Histórico da Arena</b>",
        _italic(HISTORY_TEXT),
        _page_line(view.page + 1, view.pages),
    ]
    entries = []
    for row in view.rows:
        icon, label = _OUTCOME[row.outcome]
        if row.renome_delta is not None:
            detail = f" · ⭐ <code>{row.renome_delta:+d} Renome</code>"
        elif row.placement_played is not None and row.elo is None:
            detail = (
                f" · 🏅 <code>Colocação {row.placement_played}/{PLACEMENT_MATCHES}</code>"
            )
        else:
            detail = ""
        lines = [
            f"{class_emoji(row.character_class)} "
            f"<b>{escape(_tag_name(row.guild_tag, row.name))}</b> <b>vs.</b> "
            f"<code>{class_emoji(row.opponent_class)} "
            f"{escape(_tag_name(row.opponent_guild_tag, row.opponent))}</code>",
            f"{icon} <b>{label}</b>{detail}",
        ]
        if row.elo is not None:
            lines.append(f"{elo_emoji(row.elo)} <code>{escape(row.elo)}</code>")
        entries.append("\n".join(lines))
    parts.append("\n\n".join(entries) if entries else "<i>Nenhuma partida registrada ainda.</i>")
    return Screen(
        "\n\n".join(part for part in parts if part),
        _IMAGE,
        _keyboard(_nav("pvp:hist", view.page, view.pages), _BACK_VIGIL),
        "HTML",
    )


# ------------------------------------------------------------------ Arena de Duelo


def render_create_room() -> Screen:
    """Criar Duelo: formatos pela regra par/ímpar das opções (Fase C2)."""
    formats = [_button(f"⚔️ {size}x{size}", f"pvp:rm:mk:{size}") for size in ROOM_SIZES]
    return Screen(
        "\n\n".join(("⚔️ <b>Criar Duelo</b>", _italic(CREATE_ROOM_TEXT))),
        ARENA_IMAGE,
        _keyboard(*options(formats), *back_home("pvp:ad")),
        "HTML",
    )


def render_join_room(error: str | None = None) -> Screen:
    """Entrar em Duelo: o código é enviado no chat; o erro fica no lugar do pedido."""
    parts = ["🔑 <b>Entrar em Duelo</b>", _italic(JOIN_ROOM_TEXT), _ask(JOIN_ROOM_PROMPT, error)]
    return Screen("\n\n".join(parts), ARENA_IMAGE, _keyboard(*back_home("pvp:ad")), "HTML")


def _tag_name(tag: str | None, name: str) -> str:
    """``[TAG] Nome`` quando o jogador tem clã; ``Nome`` quando não tem."""
    return f"[{tag}] {name}" if tag else name


def _room_name(member: RoomMemberView, *, tag: bool) -> str:
    label = f"[{member.guild_tag}] {member.name}" if tag and member.guild_tag else member.name
    return f"{class_emoji(member.character_class)} <b>{escape(label)}</b>"


def _render_room(view: RoomView) -> Screen:
    """Arena de Duelo (Fase C3 §15 e Alterações §F): Time A e Time B desde a criação."""
    parts = [
        "⚔️ <b>Arena de Duelo</b>",
        _italic(ROOM_TEXT),
        "\n".join(
            (
                f"🔑 <b>Código</b> · <code>{escape(view.code)}</code>",
                f"🎮 <b>Formato</b> · <code>{view.size}x{view.size}</code>",
            )
        ),
    ]
    for side, icon, label in (("a", "🔴", "Time A"), ("b", "🔵", "Time B")):
        team = view.team(side)
        parts.append(
            "\n".join(
                (
                    f"{icon} <b>{label}</b> · <code>{len(team)}/{view.size}</code>",
                    *(_room_name(member, tag=True) for member in team),
                    *("🚫 Vazio" for _ in range(view.size - len(team))),
                )
            )
        )
    rows = []
    if view.leader and view.teams_complete:
        rows.append([_button("⚔️ Iniciar Combate", "pvp:rm:start")])
    rows.append([_button("🔄 Trocar Lado", "pvp:rm:swap")])
    if view.leader:
        rows.append([_button("❌ Encerrar Arena", "pvp:rm:cancel")])
    else:
        rows.append([_button("🚪 Sair da Arena", "pvp:rm:leave")])
    return Screen(
        "\n\n".join(parts), ARENA_IMAGE, _keyboard(*rows, *back_home("pvp:ad")), "HTML"
    )


# ------------------------------------------------------------------ fluxo


def _invite_line(view: DuelInviteView) -> str:
    who = (
        f"<b>{escape(_tag_name(view.opponent_guild_tag, view.opponent_name))}</b> · "
        f"Nv. {view.opponent_level} · "
        f"{_class_name(view.opponent_class)}"
    )
    if view.incoming:
        return f"⚔️ Desafio de Duelo\n{who}\n⏳ {view.seconds_left}s para responder"
    return f"⚔️ Duelo enviado para\n{who}\n⏳ {view.seconds_left}s para a resposta"


def _invite_rows(view: DuelInviteView) -> list[list[InlineKeyboardButton]]:
    token = pack(view.match_id)
    if view.incoming:
        return [[_button("Aceitar", f"pvp:ok:{token}"), _button("Recusar", f"pvp:no:{token}")]]
    return [[_button("Cancelar Duelo", f"pvp:no:{token}")]]


def _render_invite(view: DuelInviteView) -> Screen:
    return Screen(_invite_line(view), _IMAGE, _keyboard(*_invite_rows(view), _BACK), "HTML")


def _render_preview(view: DuelPreviewView) -> Screen:
    text = (
        "⚔️ Duelo\n\n"
        f"<b>{escape(_tag_name(view.guild_tag, view.name))}</b> · Nv. {view.level} · "
        f"{_class_name(view.character_class)}\n\n"
        "O Duelo não usa normalização e não dá recompensa econômica. "
        "Quando os dois aceitarem, as Configurações de Combate ficam travadas até o fim."
    )
    return Screen(
        text,
        _IMAGE,
        _keyboard([_button("Enviar Desafio", f"pvp:dch:{pack(view.character_id)}")], _BACK),
        "HTML",
    )


QUEUE_BAR_SEGMENTS = 10
QUEUE_SECONDS_PER_SEGMENT = 15


def _queue_bar(waited_seconds: int) -> str:
    """Barra de 10 blocos que enche com o tempo de espera (1 bloco a cada 15s)."""
    filled = min(QUEUE_BAR_SEGMENTS, max(0, waited_seconds) // QUEUE_SECONDS_PER_SEGMENT)
    return "🟦" * filled + "⬜️" * (QUEUE_BAR_SEGMENTS - filled)


def _render_queue(view: QueueView) -> Screen:
    text = (
        "🏆 <b>Arena da Vigília</b>\n\n"
        "<i>Os sinos da Vigília calam por um instante. Lá fora, a multidão aperta-se "
        "contra as grades e espera o próximo nome ser chamado. Entre os combatentes, "
        "alguém ainda não chegou.</i>\n\n"
        "<i>Sua Configuração de Combate fica travada enquanto você aguarda na fila. "
        "Nada de trocar equipamento, Runas ou talentos até o sorteio.</i>\n\n"
        f"⏳ Procurando Oponente... ({view.waited_seconds}s)\n"
        f"{_queue_bar(view.waited_seconds)}"
    )
    return Screen(
        text,
        "menu.arena_vigilia",
        _keyboard([_button("Atualizar", "pvp:ref")], [_button("Sair da Fila", "pvp:leave")]),
        "HTML",
    )


def _render_confirmation(view: ConfirmationView) -> Screen:
    token = pack(view.match_id)
    if view.accepted:
        text = (
            "🏟️ Arena da Vigília · Confirmação de Entrada\n\n"
            f"✅ Você confirmou. Aguardando o oponente ({view.seconds_left}s)."
        )
        rows = [[_button("Atualizar", "pvp:ref")]]
    else:
        text = (
            "🏟️ Arena da Vigília · Confirmação de Entrada\n\n"
            f"Um oponente foi encontrado. Confirme em {view.seconds_left}s.\n"
            "O oponente é revelado quando os dois aceitarem."
        )
        rows = [[_button("Aceitar", f"pvp:ok:{token}"), _button("Recusar", f"pvp:no:{token}")]]
    return Screen(text, _IMAGE, _keyboard(*rows), "HTML")


def _render_combat(view: PvpCombatView) -> Screen:
    screen = render_combat(view.battle)
    token = pack(view.match_id)
    timer = (
        f"⏳ Seu turno · {view.seconds_left}s"
        if view.my_turn
        else f"⏳ Turno do oponente · {view.seconds_left}s"
    )
    rows = list(screen.keyboard.inline_keyboard) if screen.keyboard is not None else []
    rows.append([_button("Atualizar", "pvp:ref")])
    if view.can_surrender:
        rows.append([_button("Render-se", f"pvp:sur:{token}")])
    # Molde 1x1: a tela de pareamento (nenhuma ação resolvida) não imprime a contagem;
    # o prazo do turno segue valendo no motor/timer.
    from asterion.bot.combat_duel_hud import has_resolved_action

    text = (
        f"{screen.text}\n\n{timer}"
        if has_resolved_action(view.battle.combat)
        else screen.text
    )
    return Screen(
        text,
        screen.image_key,
        _keyboard(*rows),
        screen.parse_mode,
        screen.media_seed,
    )


def render_surrender_confirm(match_token: str) -> Screen:
    return Screen(
        "⚔️ Render-se conta como derrota normal. Confirmar?",
        _IMAGE,
        _keyboard(
            [_button("Confirmar Rendição", f"pvp:suy:{match_token}")],
            [_button("Voltar", "pvp:ref")],
        ),
        "HTML",
    )


def _render_result(view: PvpResultView) -> Screen:
    if view.kind == "arena":
        return _render_vigil_result(view)
    icon, label = _OUTCOME[view.outcome]
    title = "Arena de Duelo" if view.room else "Duelo"
    lines = [
        f"{icon} {title} · {label}",
        f"{escape(_tag_name(view.guild_tag, view.name))} vs "
        f"{escape(_tag_name(view.opponent_guild_tag, view.opponent))}",
    ]
    reason = _REASONS.get(view.reason)
    if reason is not None:
        lines.extend(["", reason])
    seed = f"{view.name}:{view.opponent}:{view.renome_before}:{view.placement_played}"
    lines.extend(["", f"<i>{escape(pvp_flavor(view.kind, view.outcome, seed))}</i>"])
    return Screen("\n".join(lines), _IMAGE, _keyboard(_BACK), "HTML")


def _render_vigil_result(view: PvpResultView) -> Screen:
    """Vitória e Derrota na Vigília (MD §13 e §14): Nome → Renome → Elo, sem linha vazia."""
    titles = {
        "win": ("🏆 <b>Vitória na Vigília</b>", VICTORY_TEXT),
        "loss": ("💀 <b>Derrota na Vigília</b>", DEFEAT_TEXT),
        "draw": ("⚖️ <b>Empate na Vigília</b>", None),
    }
    title, text = titles[view.outcome]
    block = [
        f"{class_emoji(view.character_class)} "
        f"<b>{escape(_tag_name(view.guild_tag, view.name))}</b> <b>vs.</b> "
        f"<code>{class_emoji(view.opponent_class)} "
        f"{escape(_tag_name(view.opponent_guild_tag, view.opponent))}</code>",
        *_arena_lines(view),
    ]
    parts = [title, *([_italic(text)] if text else []), "\n".join(block)]
    return Screen(
        "\n\n".join(parts),
        _IMAGE,
        _keyboard([_button("⚔️ Lutar Novamente", "pvp:q")], _BACK_VIGIL),
        "HTML",
    )


def _arena_lines(view: PvpResultView) -> list[str]:
    if view.placed_after is False:
        return [
            f"🏅 <b>Colocação</b> · <code>{view.placement_played}/{PLACEMENT_MATCHES}</code>"
        ]
    before, after = view.renome_before or 0, view.renome_after or 0
    elo_after = elo_for(after)
    if view.placed_before is False:
        return [
            f"⭐ <b>Renome</b> · <code>{_number(after)}</code>",
            f"{elo_emoji(elo_after)} <b>Elo</b> · <code>{escape(elo_after)}</code>",
        ]
    elo_before = elo_for(before)
    # Transição de Elo só quando houver mudança real (MD §14).
    elo = elo_after if elo_before == elo_after else f"{elo_before} → {elo_after}"
    return [
        f"⭐ <b>Renome</b> · "
        f"<code>{_number(before)} → {_number(after)} ({after - before:+d})</code>",
        f"{elo_emoji(elo_after)} <b>Elo</b> · <code>{escape(elo)}</code>",
    ]


def _render_message(view: PvpMessageView) -> Screen:
    texts = {
        "dodged": "A Confirmação de Entrada não foi concluída. Você saiu da fila.",
        "requeued": "O oponente não confirmou. Você voltou para a fila, sem penalidade.",
        "queue_released": "A janela da Arena fechou. Você saiu da fila, sem penalidade.",
        "duel_expired": "O convite de Duelo expirou.",
        "duel_declined": f"{escape(view.name or 'O oponente')} encerrou o convite de Duelo.",
        "room_cancelled": "A Arena de Duelo foi encerrada pelo líder.",
        "room_expired": "A Arena de Duelo expirou antes do início do combate.",
    }
    if view.code == "room_left":
        return render_duel_arena()
    lines = [texts.get(view.code, "Esta ação não está mais disponível.")]
    if view.until is not None:
        lines.append(f"⏳ Fila em Recarga até {_clock(view.until)}.")
    rows = [[_button("Atualizar", "pvp:ref")]] if view.code == "requeued" else [_BACK]
    return Screen("\n".join(lines), _IMAGE, _keyboard(*rows), "HTML")


def render_pvp(view: PvpView) -> Screen:
    if isinstance(view, PvpHubView):
        return _render_hub(view)
    if isinstance(view, RoomView):
        return _render_room(view)
    if isinstance(view, DuelPreviewView):
        return _render_preview(view)
    if isinstance(view, DuelInviteView):
        return _render_invite(view)
    if isinstance(view, QueueView):
        return _render_queue(view)
    if isinstance(view, ConfirmationView):
        return _render_confirmation(view)
    if isinstance(view, PvpCombatView):
        return _render_combat(view)
    if isinstance(view, PvpResultView):
        return _render_result(view)
    return _render_message(view)


def render_level_ranking(view) -> Screen:
    """Ranking de Nível (§34.3): Classe, nome, Elo real (quando existir), Nível e Legado."""
    from asterion.bot.ui_format import roman
    from asterion.bot.world_ui import CLASS_EMOJI

    parts = [
        "🏆 <b>Ranking de Nível</b>",
        "<i>Os aventureiros são classificados de acordo com o nível atual de seus "
        "personagens.</i>",
    ]
    lines = []
    for row in view.rows:
        detail = f"<code>Nv. {row.level}</code>"
        if row.legacy_level > 0:
            detail += f" · <code>Legado {roman(row.legacy_level)}</code>"
        emoji = elo_emoji(row.elo)
        lines.append(
            f"<b>#{row.position} {CLASS_EMOJI.get(row.character_class, '👤')} "
            f"{escape(_tag_name(row.guild_tag, row.name))}</b>\n"
            f"{f'{emoji} ' if emoji else ''}{detail}"
        )
    if lines:
        parts.append("\n\n".join(lines))
    nav = []
    if view.page > 0:
        nav.append(_button("◀️ Anterior", f"rank:level:{view.page - 1}"))
    if view.has_more:
        nav.append(_button("▶️ Próxima", f"rank:level:{view.page + 1}"))
    rows = [row for row in (nav, [_button("↩️ Retornar", "menu:back")], home()) if row]
    return Screen(
        "\n\n".join(parts),
        "menu.classificacao",
        InlineKeyboardMarkup(inline_keyboard=rows),
        "HTML",
    )
