"""Telegram: Arena, Arena da Vigília e Arena de Duelo.

Textos, ordem e formatação seguem o MD aprovado "ASTERION — Arena da Vigília e PvP
Privado" (2026-11-29). Exemplos do MD são moldes: nomes, Classes, TAGs, Elo, Renome,
posição, código, formato e times vêm sempre do estado real.
"""

from __future__ import annotations

from datetime import datetime, time
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.belt import FLASK_ACTION
from asterion.application.pvp import (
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
from asterion.bot import combat_duel_hud as duel
from asterion.bot.combat_ui import HISTORY_HEADING, PvpCombatCallback, art_label, hp_bar
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import pack
from asterion.bot.pvp_flask_ui import flask_label
from asterion.bot.ui_format import back_home, home, options
from asterion.domain.arena import (
    ARENA_TIMEZONE,
    ARENA_WINDOWS,
    PLACEMENT_MATCHES,
    ROOM_SIZES,
    elo_for,
)
from asterion.domain.combat import (
    action_target_ids,
    allowed_actions,
    choice_state,
    player_actions_for,
)
from asterion.domain.conquest_shop import ARENA, shop_open

ROOM_PROMPT_REF = "pvp:room"
_IMAGE = "menu.pvp"
_OUTCOME = {"win": ("🏆", "Vitória"), "loss": ("💀", "Derrota"), "draw": ("⚖️", "Empate")}
_ERRORS = {
    "no_character": "Crie um personagem antes de entrar no PvP.",
    "window_closed": "A Arena da Vigília está fechada agora. Veja os horários no Calendário.",
    "cycle_closed": (
        "O ciclo competitivo terminou e a Classificação da Vigília está sendo fechada. "
        "A fila volta a abrir depois da finalização."
    ),
    "busy": "Conclua sua atividade atual antes de entrar no PvP.",
    "not_found": "Esta partida não existe mais.",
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
SURRENDER_TEXT = (
    "Render-se conta como derrota. Em luta por times, só você sai do combate e os "
    "seus companheiros continuam."
)
VICTORY_TEXT = (
    "O último golpe foi seu, e as arquibancadas da Vigília gritam o seu nome. Vitórias "
    "assim levam você mais alto entre os que disputam esta Crônica."
)
DEFEAT_TEXT = (
    "Desta vez a areia ficou com o seu adversário. Levante-se, ajuste a guarda e volte: a "
    "Vigília respeita quem retorna para lutar."
)
TARGET_TEXT = (
    "🎯 <i>A areia prende a respiração enquanto você mede a distância. Em quem cairá o seu "
    "próximo movimento?</i>"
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
        f"#{row.position} {_MEDALS.get(row.position, '')}{class_emoji(row.character_class)} "
        f"<b>{escape(_tag_name(row.guild_tag, row.name))}</b>\n"
        f"{elo_emoji(row.elo)} <code>{escape(row.elo)}</code>\n"
        f"⭐ <code>{_number(row.renome)} Renome</code>"
    )


_MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}


def player_buttons(rows, origin: str) -> list[list[InlineKeyboardButton]]:
    """Só dos outros jogadores: #N abre o perfil, 👥 convida e 🤝/💔 mexe na amizade."""
    buttons = []
    for row in rows:
        if row.character_id is None or row.is_self:
            continue
        key = row.character_id.hex
        line = [
            _button(
                f"#{row.position} {class_emoji(row.character_class)}",
                f"so:p:{key}:{origin}",
            )
        ]
        line.append(_button("👥", f"so:grp:{key}"))
        line.append(
            _button("💔", f"so:ux:{key}") if row.is_friend else _button("🤝", f"so:sr:{key}")
        )
        buttons.append(line)
    return buttons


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
    """Classificação da Vigília (MD §5): Top 50 da Crônica atual, oito por página."""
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
            *player_buttons(view.highlights, "k"),
            _nav("pvp:rank", view.page, view.pages),
            [_button("🏛️ Salão da Vigília", "pvp:hall")],
            _BACK_VIGIL,
            home(),
        ),
        "HTML",
    )


def render_hall(view: HallView) -> Screen:
    """Salão da Vigília (MD §15): o Top 10 de cada Crônica, oito por página."""
    from asterion.bot.ui_format import roman

    parts = ["🏛️ <b>Salão da Vigília</b>", _italic(HALL_TEXT)]
    rows: list[list[InlineKeyboardButton]] = []
    if view.number:
        parts.extend(
            [
                _page_line(view.page + 1, view.pages),
                f"📜 <b>Crônica {roman(view.number)}</b> · <code>Encerrada</code>",
            ]
        )
        if view.rows:
            parts.append("\n\n".join(_competitor(row) for row in view.rows))
        rows.extend(player_buttons(view.rows, "h"))
        rows.append(_nav("pvp:hall", view.page, view.pages))
    else:
        parts.append("<i>Nenhuma Crônica encerrada ainda.</i>")
    rows.append([_button("↩️ Retornar", "pvp:rank")])
    rows.append(home())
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
            detail = f"⭐ <code>{row.renome_delta:+d} Renome</code>"
        elif row.placement_played is not None and row.elo is None:
            detail = (
                f"🏅 <b>Colocação</b> · <code>{row.placement_played}/{PLACEMENT_MATCHES}</code>"
            )
        else:
            detail = ""
        lines = [
            f"{class_emoji(row.character_class)} "
            f"{escape(_tag_name(row.guild_tag, row.name))} vs. "
            f"{class_emoji(row.opponent_class)} "
            f"{escape(_tag_name(row.opponent_guild_tag, row.opponent))}",
            f"{icon} <code>{label}</code>",
        ]
        if detail:
            lines.append(detail)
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
    return f"<code>{class_emoji(member.character_class)} {escape(label)}</code>"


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
                    *("<code>🚫 Vazio</code>" for _ in range(view.size - len(team))),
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
        f"<code>⏳ Procurando... ({view.waited_seconds}s)</code>\n"
        f"{_queue_bar(view.waited_seconds)}"
    )
    return Screen(
        text,
        "menu.arena_vigilia",
        _keyboard(
            [_button("🚪 Sair da Fila", "pvp:leave")]
        ),
        "HTML",
    )


def _combat_menu(state, key: str):
    """``(rótulo, índice, alvo)`` de cada botão da vez de ``key``.

    ``alvo``: ``x`` sem escolha, ``d0`` alvo único, ``s`` abre a seleção, ``b`` em recarga.
    """
    preview = choice_state(state, key)
    actions = player_actions_for(preview, key)
    allowed = allowed_actions(preview, key)
    usable = [
        action
        for action in allowed
        if action == "defend"
        or (actions.get(action) and action_target_ids(preview, action, actor_key=key))
    ]
    fighter = preview.fighters[key]
    menu = []
    for action in ["attack", "defend", *(a for a in actions if a not in {"attack", "defend"})]:
        definition = actions.get(action)
        if action != "defend" and definition is None:
            continue
        if action == "attack":
            label = "⚔️ Atacar"
        elif action == "defend":
            label = "🛡️ Defender"
        else:
            label = art_label(definition.name, action, definition)
        if action not in usable:
            left = max(1, fighter.cooldowns.get(action, 0) - fighter.opportunity)
            menu.append((f"⏳{label} ({left})", action, 0, "b"))
            continue
        target = "x"
        if action != "defend" and definition.target_mode not in {
            "self",
            "all_opponents",
            "all_allies",
        }:
            count = len(action_target_ids(preview, action, actor_key=key))
            target = "s" if count > 1 else "d0"
        menu.append((label, action, usable.index(action), target))
    return menu


def _card(state, key: str, viewer: str, *, color: str = "🟩") -> list[str]:
    fighter = state.fighters[key]
    lines = duel.fighter_card(
        state, key, viewer, icon=class_emoji(fighter.character_class), with_effects=True
    )
    lines[2] = hp_bar(fighter.hp, fighter.stats.hp, color=color, barrier=fighter.barrier)
    return lines


def _render_combat(view: PvpCombatView) -> Screen:
    """Turnos simultâneos: todos escolhem e a rodada resolve junta."""
    battle = view.battle
    state = battle.combat
    me = battle.combat_actor_key
    token = pack(view.match_id)
    side = state.fighters[me].side
    order = [me]
    order += sorted(k for k, f in state.fighters.items() if f.side == side and k != me)
    order += sorted(k for k, f in state.fighters.items() if f.side != side)
    if len(state.fighters) > 2:
        kind = "pvp_team"
    else:
        kind = duel.NARRATIVE_KEY.get(battle.context, battle.context)
    lines = [duel.to_html(duel.choose_narrative(kind, state.id)), ""]
    for key in order:
        lines.extend([*_card(state, key, me), ""])
    # Mesmo padrão do Desbravar: o Histórico só aparece depois da primeira ação resolvida.
    if duel.has_resolved_action(state):
        # No 1x1 valem as mesmas 4 linhas; em times cabe o Turno inteiro.
        limit = max(duel.HISTORY_EVENTS, len(state.fighters))
        lines.extend(
            [
                f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, state.round)}</code>",
                "",
                *duel.history_lines(state, me, limit=limit),
            ]
        )
    rows = []
    if state.fighters[me].hp <= 0:
        lines.extend(["", "<i>Você caiu. Acompanhe o seu time.</i>"])
    else:
        for label, _action, index, target in _combat_menu(state, me):
            callback = PvpCombatCallback.for_intent(
                battle.activity_id, state.version, index, target
            )
            rows.append([_button(label, callback.pack())])
        callback = PvpCombatCallback.for_intent(
            battle.activity_id, state.version, FLASK_ACTION, "s"
        )
        label, waiting = flask_label(state, me)
        if waiting:
            callback = PvpCombatCallback.for_intent(
                battle.activity_id, state.version, 0, "b"
            )
        rows.append([_button(label, callback.pack())])
    if view.can_surrender:
        rows.append([_button("🏳️ Render", f"pvp:sur:{token}")])
    # Retrato do adversário (aparência e moldura, como no Personagem); sem ele, a arte da arena.
    opponent = view.opponent_telegram_id
    return Screen(
        "\n".join(lines).rstrip(),
        "character" if opponent is not None else battle.context,
        _keyboard(*rows),
        "HTML",
        portrait_owner=opponent,
    )


def render_targets(view: PvpCombatView, action_index: int) -> Screen:
    """Seleção de alvo, no mesmo padrão das Masmorras."""
    state = view.battle.combat
    me = view.battle.combat_actor_key
    preview = choice_state(state, me)
    entry = next(
        (
            item
            for item in _combat_menu(state, me)
            if item[2] == action_index and item[3] == "s"
        ),
        None,
    )
    if entry is None:
        return _render_combat(view)
    targets = action_target_ids(preview, entry[1], actor_key=me)
    keys = {fighter.id: key for key, fighter in state.fighters.items()}
    lines = [TARGET_TEXT, ""]
    rows = []
    for index, target in enumerate(targets):
        key = keys[target]
        fighter = state.fighters[key]
        color = "🟩" if fighter.side == state.fighters[me].side else "🟥"
        lines.extend([*_card(state, key, me, color=color), ""])
        callback = PvpCombatCallback.for_intent(
            view.battle.activity_id, state.version, action_index, f"d{index}"
        )
        label = f"{class_emoji(fighter.character_class)} {fighter.name}"
        rows.append([_button(label, callback.pack())])
    rows.append([_button("↩️ Retornar", "pvp:ref")])
    return Screen("\n".join(lines).rstrip(), view.battle.context, _keyboard(*rows), "HTML")


def render_surrender_confirm(match_token: str) -> Screen:
    parts = (
        "🏳️ <b>Rendição</b>",
        _italic(SURRENDER_TEXT),
    )
    return Screen(
        "\n\n".join(parts),
        _IMAGE,
        _keyboard(
            [_button("🏳️ Confirmar Rendição", f"pvp:suy:{match_token}")],
            [_button("↩️ Retornar", "pvp:ref")],
        ),
        "HTML",
    )


def _team_block(icon: str, label: str, team) -> str:
    return "\n".join(
        (
            f"{icon} <b>{label}</b> · <code>{len(team)}/{len(team)}</code>",
            *(
                f"<code>{class_emoji(character_class)} {escape(_tag_name(tag, name))}</code>"
                for character_class, name, tag in team
            ),
        )
    )


_DUEL_TITLES = {"win": "Vitória no Duelo", "loss": "Derrota no Duelo", "draw": "Empate no Duelo"}
_DUEL_RESULT_TEXTS = {
    ("win", "combat"): (
        "Vocês lutaram até o último golpe, e foi o seu lado que continuou de pé. Um duelo "
        "daqueles que se contam depois, em volta do braseiro."
    ),
    ("loss", "combat"): (
        "O duelo foi até o fim, golpe a golpe, e desta vez o outro lado continuou de pé. "
        "Aqui não se perde nada além do orgulho, e ele volta."
    ),
    ("win", "surrender"): (
        "O outro lado baixou as armas antes do fim. A rendição encerra o duelo, e a "
        "vitória é sua."
    ),
    ("loss", "surrender"): (
        "O seu lado baixou as armas antes do fim. Saber a hora de parar também faz parte "
        "de um bom duelo."
    ),
    ("win", "afk"): (
        "O outro lado deixou de responder, e o duelo terminou por ausência. A vitória é sua."
    ),
    ("loss", "afk"): (
        "O seu lado deixou de responder, e o duelo terminou por ausência antes que o "
        "combate se decidisse."
    ),
}
_DUEL_DRAW_TEXT = "Os dois lados pararam ao mesmo tempo. Desta vez ninguém leva a melhor."


def _render_result(view: PvpResultView) -> Screen:
    if view.kind == "arena":
        return _render_vigil_result(view)
    icon = _OUTCOME[view.outcome][0]
    text = _DUEL_RESULT_TEXTS.get((view.outcome, view.reason), _DUEL_DRAW_TEXT)
    parts = [
        f"{icon} <b>{_DUEL_TITLES[view.outcome]}</b>",
        _italic(text),
        _team_block("🔴", "Time A", view.team_a),
        _team_block("🔵", "Time B", view.team_b),
    ]
    return Screen(
        "\n\n".join(parts),
        _IMAGE,
        _keyboard([_button("↩️ Retornar", "pvp:ad")], home()),
        "HTML",
    )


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
        _keyboard([_button("⚔️ Lutar Novamente", "pvp:q")], _BACK_VIGIL, home()),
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
        "queue_released": (
            "🕯️ <b>Janela Fechada</b>",
            "Os sinos da Vigília calaram e as tochas se apagaram antes que um adversário "
            "chegasse. Você saiu da fila sem nenhuma penalidade e pode voltar na próxima "
            "janela.",
        ),
        "team_left": (
            "🚪 <b>Arena Abandonada</b>",
            "Você deixa a areia e recua para a sombra dos portões. Os seus companheiros "
            "seguem de pé, e a luta continua sem você.",
        ),
        "room_cancelled": (
            "❌ <b>Duelo Encerrado</b>",
            "O líder mandou baixar as tochas e encerrou a Arena de Duelo antes do primeiro "
            "golpe. Crie a sua ou peça outro código.",
        ),
        "room_expired": (
            "⌛ <b>Portões Fechados</b>",
            "Ninguém cruzou os portões a tempo, e a Arena de Duelo se fechou antes do "
            "combate. Abra uma nova quando os seus rivais estiverem prontos.",
        ),
    }
    if view.code == "room_left":
        return render_duel_arena()
    entry = texts.get(view.code)
    parts = (
        [entry[0], _italic(entry[1])]
        if entry
        else [_italic("Esta ação não está mais disponível.")]
    )
    return Screen("\n\n".join(parts), _IMAGE, _keyboard(_BACK, home()), "HTML")


def render_pvp(view: PvpView) -> Screen:
    if isinstance(view, PvpHubView):
        return _render_hub(view)
    if isinstance(view, RoomView):
        return _render_room(view)
    if isinstance(view, QueueView):
        return _render_queue(view)
    if isinstance(view, PvpCombatView):
        return _render_combat(view)
    if isinstance(view, PvpResultView):
        return _render_result(view)
    return _render_message(view)


def render_level_ranking(view) -> Screen:
    """Ranking de Nível (§34.3): Classe, nome, Elo real (quando existir), Nível e Legado."""
    from asterion.bot.ui_format import legacy_line
    from asterion.bot.world_ui import CLASS_EMOJI

    parts = [
        "🏆 <b>Ranking de Nível</b>",
        "<i>Os aventureiros são classificados de acordo com o nível atual de seus "
        "personagens.</i>",
    ]
    lines = []
    for row in view.rows:
        detail = (
            legacy_line(row.legacy_level, row.level)
            if row.legacy_level > 0
            else f"<code>Nv. {row.level}</code>"
        )
        emoji = elo_emoji(row.elo)
        lines.append(
            f"#{row.position} {_MEDALS.get(row.position, '')}"
            f"{CLASS_EMOJI.get(row.character_class, '👤')} "
            f"<b>{escape(_tag_name(row.guild_tag, row.name))}</b>\n"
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
