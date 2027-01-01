"""Telegram presentation for the Batalha de Guildas (GDD v1.6.0 §15, §49.14; UI §48.3).

The Leader's Inscrição is drafted without server state: the draft travels in the
callback data as indexes into the Leader's list of eligible members, plus a short
fingerprint of that list. If the list changes mid-draft the fingerprint no longer
matches and the draft restarts, so an index never points at another character.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from html import escape
from typing import Any
from uuid import UUID

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.belt import FLASK_ACTION
from asterion.application.guild_battle import (
    GuildBattleFightOverView,
    GuildBattleFightView,
    GuildBattleHubView,
    GuildBattleMessageView,
    GuildBattleResultView,
    GuildBattleRewardView,
    GuildBattleView,
    MemberOption,
    RegistrationView,
    RosterSlotView,
    StandingRow,
)
from asterion.bot import combat_duel_hud as duel
from asterion.bot.combat_ui import (
    HISTORY_HEADING,
    GuildBattleCombatCallback,
    class_trial_action_ids,
    class_trial_target_ids,
    hp_bar,
    number,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.prologue_ui import art_label, class_emoji
from asterion.bot.pvp_flask_ui import flask_label, render_flasks
from asterion.bot.ui_format import back_home, home, points_text
from asterion.domain.combat import Combat, player_actions_for
from asterion.domain.guild_battle import (
    COMBATANTS,
    FRONT_SIZES,
    GUILD_BATTLE_TIMEZONE,
    MAX_RESERVES,
    MIN_INDIVIDUAL_PARTICIPATIONS,
    MIN_REAL_BATTLES_FOR_REWARD,
    FightKind,
    schedule_for,
)
from asterion.domain.pvp_flavor import pvp_flavor

_IMAGE = "menu.batalha_guildas"
# ``Screen.timer`` contexts: the open fight, and its sub-screens (target, Render).
LIVE_TIMER = "guild_battle"
PICK_TIMER = "guild_battle_pick"
_ART_PREFIXES = ("class_art.", "path_art.")
# Author decision 2026-11-09: the top 10 Guilds, plus the viewer's own if lower.
STANDINGS_TOP = 10
_WEEKDAYS = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")
_KIND_LABELS = {
    FightKind.FRONT_I.value: "Frente I · 2v2",
    FightKind.FRONT_II.value: "Frente II · 3v3",
    FightKind.CHAMPION.value: "Campeão · 1v1",
}
_SLOT_TITLES = {
    FightKind.FRONT_I.value: "⚔️ Frente I · 2v2",
    FightKind.FRONT_II.value: "⚔️ Frente II · 3v3",
    "reserve": "🪑 Reservas",
}
_OUTCOME = {"win": ("🏆", "Vitória"), "loss": ("💀", "Derrota"), "draw": ("⚖️", "Empate")}
_STATUS = {
    "registered": "📝 Inscrita",
    "paired": "⚔️ Pareada",
    "bye": "🌙 Sem adversário",
    "finished": "🏁 Encerrada",
    "cancelled": "✖️ Cancelada",
}

_ERRORS = {
    "no_character": "Crie um personagem antes de abrir a Batalha de Guildas.",
    "not_in_guild": "Você precisa estar em uma Guilda.",
    "no_permission": "Só o Líder pode inscrever a Guilda.",
    "registration_closed": "A Inscrição está fechada. Ela abre às 20:30 e fecha às 21:00.",
    "cycle_closed": (
        "Esta Batalha começaria depois do fim do ciclo competitivo. A Inscrição volta a abrir "
        "depois da finalização do ciclo."
    ),
    "invalid_roster": (
        f"A Inscrição precisa de {FRONT_SIZES[FightKind.FRONT_I]} na Frente I, "
        f"{FRONT_SIZES[FightKind.FRONT_II]} na Frente II, um Campeão entre os "
        f"{COMBATANTS} e até {MAX_RESERVES} reservas, sem repetir ninguém."
    ),
    "guild_dissolving": "A Guilda está em dissolução e não pode se inscrever.",
    "member_ineligible": "Todos precisam ser membros da Guilda.",
    "not_registered": "A Guilda não tem Inscrição para cancelar.",
    "not_in_roster": "Você não é combatente desta Batalha de Guildas.",
    "not_found": "Esta luta não existe mais.",
    "roster_changed": "A lista de membros mudou. Monte a Inscrição de novo.",
}
_MESSAGES = {
    "paired": (
        "⚔️ Batalha de Guildas · Pareamento\n\n"
        "Sua Guilda foi pareada para hoje às 21:00.\n"
        "A batalha começa agora, sem confirmação de entrada. Um combatente que saiu da "
        "Guilda é trocado por um reserva disponível."
    ),
    "bye": (
        "🌙 Batalha de Guildas · Sem adversário\n\n"
        "Nenhuma outra Guilda se inscreveu hoje, e a sua ficou sem adversário. "
        "Esta noite não dá vitória nem recompensa."
    ),
}


def error_text(code: str) -> str:
    return _ERRORS.get(code, "Esta ação não está mais disponível.")


def _button(text: str, data: str) -> InlineKeyboardButton:
    assert len(data.encode("utf-8")) <= 64, data
    return InlineKeyboardButton(text=text, callback_data=data)


def _keyboard(*rows: list[InlineKeyboardButton]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=list(rows))


_BACK_TO_GUILD = [_button("↩️ Retornar", "guild:root")]
_BACK_TO_HUB = [_button("↩️ Retornar", "gb:hub")]
BATTLE_TEXT = (
    "Duas Guildas se enfrentam em duas frentes. Em cada frente, todos lutam ao mesmo tempo, e o "
    "resultado das batalhas define a vencedora. Em caso de empate geral, um Campeão de cada "
    "Guilda decide o confronto numa batalha 1v1. O Líder inscreve a Guilda e escolhe os "
    "combatentes; às 21:00, a batalha começa sozinha."
)
STANDINGS_PAGE = 50


def _when(moment: datetime) -> str:
    local = moment.astimezone(GUILD_BATTLE_TIMEZONE)
    return f"{_WEEKDAYS[local.weekday()]}, {local:%d/%m/%Y} às {local:%H:%M}"


def _clock(moment: datetime) -> str:
    return moment.astimezone(GUILD_BATTLE_TIMEZONE).strftime("%H:%M")


# ------------------------------------------------------------------- draft

_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


@dataclass(frozen=True, slots=True)
class Draft:
    """Indexes into the Leader's candidate list."""

    front_1: tuple[int, ...] = ()
    front_2: tuple[int, ...] = ()
    champion: int | None = None
    reserves: tuple[int, ...] = ()

    @property
    def combatants(self) -> tuple[int, ...]:
        return (*self.front_1, *self.front_2)

    @property
    def chosen(self) -> tuple[int, ...]:
        return (*self.combatants, *self.reserves)

    @property
    def step(self) -> str:
        if len(self.front_1) < FRONT_SIZES[FightKind.FRONT_I]:
            return FightKind.FRONT_I.value
        if len(self.front_2) < FRONT_SIZES[FightKind.FRONT_II]:
            return FightKind.FRONT_II.value
        if self.champion is None:
            return FightKind.CHAMPION.value
        return "reserve"

    def pick(self, index: int) -> Draft:
        if index in self.chosen:
            return self
        step = self.step
        if step == FightKind.FRONT_I.value:
            return Draft((*self.front_1, index))
        if step == FightKind.FRONT_II.value:
            return Draft(self.front_1, (*self.front_2, index))
        if step == FightKind.CHAMPION.value:
            return self
        if len(self.reserves) >= MAX_RESERVES:
            return self
        return Draft(self.front_1, self.front_2, self.champion, (*self.reserves, index))

    def crown(self, index: int) -> Draft:
        if self.step != FightKind.CHAMPION.value or index not in self.combatants:
            return self
        return Draft(self.front_1, self.front_2, index)

    def pack(self) -> str:
        champion = "" if self.champion is None else _ALPHABET[self.champion]
        parts = (self.front_1, self.front_2, champion, self.reserves)
        return ".".join(
            part if isinstance(part, str) else "".join(_ALPHABET[i] for i in part)
            for part in parts
        )

    @classmethod
    def unpack(cls, text: str, size: int) -> Draft:
        parts = text.split(".")
        if len(parts) != 4:
            raise ValueError("invalid draft")

        def indexes(part: str) -> tuple[int, ...]:
            values = tuple(_ALPHABET.index(char) for char in part)
            if any(value >= size for value in values):
                raise ValueError("invalid draft index")
            return values

        front_1, front_2 = indexes(parts[0]), indexes(parts[1])
        champion = indexes(parts[2])
        reserves = indexes(parts[3])
        draft = cls(front_1, front_2, champion[0] if champion else None, reserves)
        if (
            len(front_1) > FRONT_SIZES[FightKind.FRONT_I]
            or len(front_2) > FRONT_SIZES[FightKind.FRONT_II]
            or len(champion) > 1
            or len(reserves) > MAX_RESERVES
            or len(set(draft.chosen)) != len(draft.chosen)
            or (draft.champion is not None and draft.champion not in draft.combatants)
            or ((front_2 or champion) and len(front_1) < FRONT_SIZES[FightKind.FRONT_I])
            or ((champion or reserves) and len(front_2) < FRONT_SIZES[FightKind.FRONT_II])
            or (reserves and draft.champion is None)
        ):
            raise ValueError("invalid draft")
        return draft


def fingerprint(candidates: tuple[MemberOption, ...]) -> str:
    digest = sha256(b"".join(item.character_id.bytes for item in candidates)).digest()
    return "".join(_ALPHABET[byte % 64] for byte in digest[:4])


def _tagged(tag: str, name: str) -> str:
    """``[ROS] Malethra``: a TAG da Guilda sempre antes do nome do jogador."""
    return f"[{tag}] {name}" if tag else name


def _draft_lines(draft: Draft, candidates: tuple[MemberOption, ...], tag: str = "") -> list[str]:
    def name(index: int) -> str:
        crown = "👑 " if index == draft.champion else ""
        return f"{crown}{escape(_tagged(tag, candidates[index].name))}"

    def joined(indexes: tuple[int, ...]) -> str:
        return ", ".join(name(i) for i in indexes) or "—"

    return [
        f"⚔️ Frente I · {joined(draft.front_1)}",
        f"⚔️ Frente II · {joined(draft.front_2)}",
        f"🪑 Reservas · {joined(draft.reserves)}",
    ]


def render_draft(hub: GuildBattleHubView, draft: Draft) -> Screen:
    candidates = hub.candidates
    fp = fingerprint(candidates)
    step = draft.step
    prompts = {
        FightKind.FRONT_I.value: (
            f"Escolha {FRONT_SIZES[FightKind.FRONT_I] - len(draft.front_1)} "
            "para a Frente I (2v2)."
        ),
        FightKind.FRONT_II.value: (
            f"Escolha {FRONT_SIZES[FightKind.FRONT_II] - len(draft.front_2)} "
            "para a Frente II (3v3)."
        ),
        FightKind.CHAMPION.value: (
            f"Escolha o Campeão entre os {COMBATANTS}. Ele luta o 1v1 se as Frentes empatarem."
        ),
        "reserve": f"Escolha até {MAX_RESERVES} reservas, ou revise a Inscrição.",
    }
    lines = [
        "🛡️ Batalha de Guildas · Inscrição",
        f"{_when(hub.next_starts_at)}",
        "",
        *_draft_lines(draft, candidates, hub.guild_tag),
        "",
        prompts[step],
    ]
    rows: list[list[InlineKeyboardButton]] = []
    if step == FightKind.CHAMPION.value:
        options = draft.combatants
        for index in options:
            rows.append(
                [
                    _button(
                        f"👑 {_tagged(hub.guild_tag, candidates[index].name)}",
                        f"gb:d:{fp}:{draft.crown(index).pack()}",
                    )
                ]
            )
    else:
        options = tuple(i for i in range(len(candidates)) if i not in draft.chosen)
        if step != "reserve" or len(draft.reserves) < MAX_RESERVES:
            for index in options:
                item = candidates[index]
                rows.append(
                    [
                        _button(
                            f"{_tagged(hub.guild_tag, item.name)} · Nv. {item.level}",
                            f"gb:d:{fp}:{draft.pick(index).pack()}",
                        )
                    ]
                )
    if step == FightKind.FRONT_I.value and len(candidates) < COMBATANTS:
        lines.extend(
            [
                "",
                f"⚠️ A Guilda tem {len(candidates)} membros. São necessários {COMBATANTS}.",
            ]
        )
    if step == "reserve":
        rows.append([_button("Revisar Inscrição", f"gb:rv:{fp}:{draft.pack()}")])
    if draft.chosen:
        rows.append([_button("Recomeçar", f"gb:d:{fp}:{Draft().pack()}")])
    rows.append(_BACK_TO_HUB)
    return Screen("\n".join(lines), _IMAGE, _keyboard(*rows), "HTML")


def render_review(hub: GuildBattleHubView, draft: Draft) -> Screen:
    fp = fingerprint(hub.candidates)
    lines = [
        "🛡️ Batalha de Guildas · Revisar Inscrição",
        f"{_when(hub.next_starts_at)}",
        "",
        *_draft_lines(draft, hub.candidates, hub.guild_tag),
        "",
        "A Inscrição vai de 20:30 até 21:00. No pareamento, às 21:00, o roster fica "
        "travado e a batalha começa na hora. Quem tiver saído da Guilda até lá é trocado "
        "por um reserva disponível.",
    ]
    return Screen(
        "\n".join(lines),
        _IMAGE,
        _keyboard(
            [_button("Inscrever Guilda", f"gb:reg:{fp}:{draft.pack()}")],
            [_button("Alterar", f"gb:d:{fp}:{draft.pack()}")],
            _BACK_TO_HUB,
        ),
        "HTML",
    )


# --------------------------------------------------------------------- hub


def _roster_lines(registration: RegistrationView) -> list[str]:
    lines: list[str] = []
    for slot in (FightKind.FRONT_I.value, FightKind.FRONT_II.value, "reserve"):
        entries = [row for row in registration.roster if row.slot == slot]
        if not entries:
            continue
        lines.extend(["", _SLOT_TITLES[slot]])
        for row in entries:
            lines.append(_roster_line(row, tag=registration.guild_tag))
    return lines


def _roster_line(row: RosterSlotView, *, tag: str = "") -> str:
    crown = " 👑 Campeão" if row.is_champion else ""
    state = " · substituído" if row.replaced else ""
    return f"· {escape(_tagged(tag, row.name))}{crown}{state}"


def render_hub(hub: GuildBattleHubView, *, now: datetime) -> Screen:
    registration = hub.registration
    rows: list[list[InlineKeyboardButton]] = []
    if hub.in_fight:
        rows.append([_button("⚔️ Combate", "gb:ref")])
    if registration is None:
        # Pedido do Pedro (v1.71): sem Próxima Batalha e sem Inscrição na tela; só a
        # descrição. Botões um abaixo do outro: Iniciar Batalha, Inscrever, Ranking,
        # Retornar e Menu Principal.
        text = "\n\n".join(
            (
                "🛡️ <b>Batalha de Guildas</b>",
                f"<i>{escape(BATTLE_TEXT)}</i>",
            )
        )
        # Sem início manual no jogo: o botão fica inativo e explica o início automático.
        rows.append([_button("⚔️ Iniciar Batalha", "gb:start")])
        # O botão aparece para o Líder o tempo todo; fora do horário, o aviso aparece ao tocar.
        if hub.is_leader:
            rows.append(
                [_button("📝 Inscrever", f"gb:d:{fingerprint(hub.candidates)}:{Draft().pack()}")]
            )
        rows.append([_button("🏆 Ranking", "gb:std")])
        rows.extend(back_home("guild:root"))
        return Screen(text, _IMAGE, _keyboard(*rows), "HTML")
    lines = ["🛡️ <b>Batalha de Guildas</b>", ""]
    schedule = schedule_for(registration.starts_at)
    lines.append(f"📅 {_when(registration.starts_at)}")
    lines.append(_STATUS.get(registration.status, registration.status))
    if registration.opponent_name:
        lines.append(f"🆚 {escape(registration.opponent_name)}")
    if registration.status == "registered":
        lines.append(
            f"Pareamento e início às {_clock(schedule.registration_closes_at)}, "
            "sem Confirmação de Entrada."
        )
    if registration.status == "bye":
        lines.append("Sem adversário nesta Batalha: sem vitória, rating ou recompensa.")
    lines.extend(_roster_lines(registration))
    if hub.is_leader and registration.status == "registered" and hub.registration_open:
        fp = fingerprint(hub.candidates)
        rows.append([_button("Refazer Inscrição", f"gb:d:{fp}:{Draft().pack()}")])
        rows.append([_button("Cancelar Inscrição", "gb:cx")])
    rows.append([_button("🏆 Ranking", "gb:std")])
    rows.append(_BACK_TO_GUILD)
    return Screen("\n".join(lines), _IMAGE, _keyboard(*rows), "HTML")


def _short_when(moment: datetime) -> str:
    local = moment.astimezone(GUILD_BATTLE_TIMEZONE)
    return f"{local:%d/%m/%Y} às {local:%H:%M}"


def _plural(value: int, one: str, many: str) -> str:
    return f"{value} {one if value == 1 else many}"


def _record(row: StandingRow) -> str:
    return " · ".join(
        (
            _plural(row.wins, "Vitória", "Vitórias"),
            _plural(row.draws, "Empate", "Empates"),
            _plural(row.losses, "Derrota", "Derrotas"),
        )
    )


def render_ranking(
    rows: tuple[StandingRow, ...], *, own_guild_id=None, page: int = 0
) -> Screen:
    """Ranking de Batalhas (decisão do autor 2026-11-26 §34.2), 50 Guildas por página."""
    parts = ["🏆 <b>Ranking de Batalhas</b>"]
    own = next((row for row in rows if row.guild_id == own_guild_id), None)
    if own is not None:
        parts.append(f"{own.guild_symbol} <b>{escape(f'[{own.guild_tag}] {own.guild_name}')}</b>")
        parts.append(
            f"🏆 <b>Vitórias</b> · <code>{own.wins}</code>\n"
            f"🤝 <b>Empates</b> · <code>{own.draws}</code>\n"
            f"❌ <b>Derrotas</b> · <code>{own.losses}</code>"
        )
    parts.append(
        "<i>O Ranking de Batalhas registra o desempenho das Guildas nos confrontos "
        "realizados durante o ciclo competitivo.</i>"
    )
    start = page * STANDINGS_PAGE
    shown = rows[start : start + STANDINGS_PAGE]
    if shown:
        parts.append(
            "\n\n".join(
                f"#{row.position} {row.guild_symbol} "
                f"<b>{escape(f'[{row.guild_tag}] {row.guild_name}')}</b>\n"
                f"🏆 <code>{_record(row)}</code>"
                for row in shown
            )
        )
    nav = []
    if page > 0:
        nav.append(_button("◀️ Anterior", f"gb:std:{page - 1}"))
    if start + STANDINGS_PAGE < len(rows):
        nav.append(_button("▶️ Próxima", f"gb:std:{page + 1}"))
    keyboard_rows = [row for row in (nav, _BACK_TO_HUB) if row]
    return Screen("\n\n".join(parts), _IMAGE, _keyboard(*keyboard_rows), "HTML")


def render_cancel_confirm() -> Screen:
    return Screen(
        "🛡️ Cancelar a Inscrição da Guilda nesta Batalha?\n\n"
        "Você pode se inscrever de novo enquanto a Inscrição estiver aberta.",
        _IMAGE,
        _keyboard([_button("Confirmar cancelamento", "gb:cxok")], _BACK_TO_HUB),
        "HTML",
    )


# ----------------------------------------------------------- combat & notices


def _side_keys(state: Combat, viewer_key: str) -> tuple[list[str], list[str]]:
    """Rivals (strongest first) and own team (the viewer first), always in this order."""
    side = state.fighters[viewer_key].side

    def rank(key: str):
        return (-state.fighters[key].stats.hp, state.fighters[key].id)

    rivals = sorted((k for k, f in state.fighters.items() if f.side != side), key=rank)
    team = sorted(
        (k for k, f in state.fighters.items() if f.side == side),
        key=lambda key: (key != viewer_key, *rank(key)),
    )
    return rivals, team


def _card(state: Combat, key: str, viewer_key: str, *, color: str, mark: str = "") -> list[str]:
    fighter = state.fighters[key]
    name = f"<b>{escape(fighter.name)}</b>"
    if fighter.hp <= 0:
        return [f"💀 {name}", "❤️ <code>0/0</code>", "⬜" * 10, ""]
    effects = duel.effect_tokens(state, fighter, duel.class_tokens(state, key, viewer_key))
    return [
        f"{mark}{class_emoji(fighter.character_class)} {name}",
        f"❤️ <code>{number(fighter.hp)}/{number(fighter.stats.hp)}</code>",
        hp_bar(fighter.hp, fighter.stats.hp, color=color, barrier=fighter.barrier),
        *duel.chunk_effects(effects),
        "",
    ]


def _history(state: Combat, viewer_key: str) -> list[str]:
    """Histórico do Desbravar: nothing before the first resolved action."""
    visible = [event for event in state.events if not event.internal]
    if not visible:
        return []
    # A fallen viewer no longer acts: read the round from who did, or the shared
    # history would repeat their last blow every turn.
    actors = [event.actor for event in visible if event.round == visible[-1].round]
    reader = viewer_key if viewer_key in actors else actors[0]
    lines = duel.history_lines(state, reader, limit=len(visible))
    return [f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, state.round)}</code>", "", *lines]


def _action_label(state: Combat, viewer_key: str, action_id: str) -> str:
    if action_id == "attack":
        return "⚔️ Atacar"
    if action_id == "defend":
        return "🛡️ Defender"
    action = player_actions_for(state, viewer_key).get(action_id)
    return art_label(action.name, action_id, action) if action is not None else "Ação"


def _action_rows(view: GuildBattleFightView) -> list[list[InlineKeyboardButton]]:
    """One button per action; with several targets it opens the target screen."""
    battle, state, key = view.battle, view.battle.combat, view.battle.combat_actor_key
    assert key is not None

    def data(index: int, target: str) -> str:
        return GuildBattleCombatCallback.for_intent(
            battle.activity_id, state.version, index, target
        ).pack()

    fighter = state.fighters[key]
    usable = class_trial_action_ids(state, actor_key=key)
    known = ["attack", "defend"]
    known.extend(k for k in player_actions_for(state, key) if k.startswith(_ART_PREFIXES))
    rows = []
    for action_id in known:
        label = _action_label(state, key, action_id)
        if action_id in usable:
            targets = class_trial_target_ids(state, action_id, actor_key=key)
            code = "s" if len(targets) > 1 else "d0" if targets else "x"
            rows.append([_button(label, data(usable.index(action_id), code))])
            continue
        remaining = (
            1
            if action_id == "defend"
            else fighter.cooldowns.get(action_id, 0) - fighter.opportunity
        )
        if remaining > 0:
            rows.append([_button(f"⏳{label} ({remaining})", data(0, "b"))])
    label, waiting = flask_label(state, key)
    target = data(0, "b") if waiting else data(FLASK_ACTION, "s")
    rows.append([_button(label, target)])
    return rows


# Opening narration of each fight; the choice is stable for the whole fight.
_NARRATIONS = {
    FightKind.FRONT_I.value: (
        "A Frente I avança em silêncio até os rivais surgirem do outro lado da névoa. São "
        "dois contra dois, e ninguém virá cobrir quem hesitar.",
        "O chão da Frente I ainda guarda marcas de outras noites. Duas duplas se encaram, "
        "e o primeiro passo em falso vai custar caro.",
        "Tochas ardem nas duas pontas da Frente I. No meio delas, dois rivais erguem as "
        "armas e esperam que a sua dupla faça o mesmo.",
    ),
    FightKind.FRONT_II.value: (
        "Na Frente II, os estandartes se inclinam contra o vento e a linha rival fecha os "
        "escudos. São três contra três, ombro a ombro, sem espaço para recuar.",
        "O chamado de guerra corre pela Frente II. Três rivais descem a encosta, e a sua "
        "Guilda firma os pés para receber o choque.",
        "A Frente II estremece com passos pesados. Seis combatentes, um só campo, e duas "
        "Guildas que não aceitam ceder a linha.",
    ),
    FightKind.CHAMPION.value: (
        "As Frentes se calaram sem dizer quem venceu. Os dois Campeões caminham até o "
        "centro do campo, e duas Guildas inteiras prendem a respiração.",
        "Um círculo de estandartes se fecha em volta dos Campeões. Tudo o que a noite não "
        "resolveu cabe agora na lâmina de cada um.",
        "Não há mais linha, nem companheiros ao lado. Só dois Campeões, o campo revirado e "
        "o nome da Guilda sobre os ombros.",
    ),
}


def _narration(kind: str, seed: UUID) -> str:
    options = _NARRATIONS[kind]
    icon = "👑" if kind == FightKind.CHAMPION.value else "🛡️"
    return f"{icon} <i>{options[seed.int % len(options)]}</i>"


def can_still_flask(view: GuildBattleFightView) -> bool:
    """Já escolheu a ação e a rodada segue aberta: o frasco ainda vale."""
    key = view.battle.combat_actor_key
    picked = view.choice is not None and view.choice[0] != "surrender"
    return picked and view.battle.combat.fighters[key].hp > 0


def _render_fight(view: GuildBattleFightView) -> Screen:
    state, key = view.battle.combat, view.battle.combat_actor_key
    assert key is not None
    rivals, team = _side_keys(state, key)
    lines = [_narration(view.kind, view.fight_id), ""]
    for keys, color in ((rivals, "🟥"), (team, "🟩")):
        for item in keys:
            mark = "✅" if item in view.ready else "⏳"
            lines.extend(_card(state, item, key, color=color, mark=mark))
    lines.extend(_history(state, key))
    rows: list[list[InlineKeyboardButton]] = []
    if view.my_turn:
        rows = [*_action_rows(view), [_button("🏳️ Render", "gb:sur")]]
    elif can_still_flask(view):
        data = GuildBattleCombatCallback.for_intent(
            view.battle.activity_id, state.version, FLASK_ACTION, "s"
        )
        label, waiting = flask_label(state, key)
        if waiting:
            data = GuildBattleCombatCallback.for_intent(
                view.battle.activity_id, state.version, 0, "b"
            )
        rows = [[_button(label, data.pack())]]
    return Screen(
        "\n".join(lines).rstrip(),
        "guild_battle",
        _keyboard(*rows),
        "HTML",
        media_seed=f"encounter:{view.fight_id}",
        timer=f"{LIVE_TIMER}:{view.fight_id.hex}",
    )


def render_fight_flasks(view: GuildBattleFightView, options, quantities) -> Screen:
    battle = view.battle
    return render_flasks(
        battle.combat,
        options,
        quantities,
        lambda index, target: GuildBattleCombatCallback.for_intent(
            battle.activity_id, battle.combat.version, index, target
        ).pack(),
        image_key="guild_battle",
        media_seed=f"encounter:{view.fight_id}",
        timer=f"{PICK_TIMER}:{view.fight_id.hex}",
    )


def render_surrender_confirm(view: GuildBattleFightView) -> Screen:
    if not view.my_turn:
        return _render_fight(view)
    return Screen(
        "🏳️ <i>Você olha para a saída do campo. Quem baixa as armas não volta para esta luta, "
        "e a sua equipe segue com um combatente a menos. Quer mesmo se render?</i>",
        "guild_battle",
        _keyboard(
            [_button("🏳️ Render", f"gb:sur:{view.fight_id.hex}")],
            [_button("↩️ Retornar", "gb:ref")],
        ),
        "HTML",
        media_seed=f"encounter:{view.fight_id}",
        timer=f"{PICK_TIMER}:{view.fight_id.hex}",
    )


def render_fight_targets(view: GuildBattleFightView, action_index: int) -> Screen:
    """Target screen (docs/auditoria_visual/PADRAO_TELA_ALVO.md)."""
    battle, state, key = view.battle, view.battle.combat, view.battle.combat_actor_key
    assert key is not None
    usable = class_trial_action_ids(state, actor_key=key)
    if not view.my_turn or not 0 <= action_index < len(usable):
        return _render_fight(view)
    targets = class_trial_target_ids(state, usable[action_index], actor_key=key)
    by_entity = {fighter.id: item for item, fighter in state.fighters.items()}
    index_of = {by_entity[entity]: index for index, entity in enumerate(targets)}
    rivals, team = _side_keys(state, key)
    shown = [item for item in (*rivals, *team) if item in index_of]
    if not shown:
        return _render_fight(view)
    ally = shown[0] in team
    lines = [
        "🤝 <i>Entre o choque das armas, alguém da sua equipe procura o seu olhar. Quem vai "
        "receber a sua ajuda?</i>"
        if ally
        else "⚔️ <i>A linha rival se aproxima e, por um instante, a guarda deles se abre. "
        "Aponte a sua arma: quem vai sentir o próximo golpe?</i>",
        "",
    ]
    rows = []
    for item in shown:
        fighter = state.fighters[item]
        lines.extend(_card(state, item, key, color="🟩" if ally else "🟥"))
        rows.append(
            [
                _button(
                    f"{class_emoji(fighter.character_class)} {fighter.name}",
                    GuildBattleCombatCallback.for_intent(
                        battle.activity_id, state.version, action_index, f"d{index_of[item]}"
                    ).pack(),
                )
            ]
        )
    rows.append([_button("↩️ Retornar", "gb:ref")])
    return Screen(
        "\n".join(lines).rstrip(),
        "guild_battle",
        _keyboard(*rows),
        "HTML",
        media_seed=f"encounter:{view.fight_id}",
        timer=f"{PICK_TIMER}:{view.fight_id.hex}",
    )


_FIGHT_NAMES = {
    FightKind.FRONT_I.value: "Frente I",
    FightKind.FRONT_II.value: "Frente II",
    FightKind.CHAMPION.value: "Campeão",
}
_FIGHT_SIZES = {FightKind.FRONT_I.value: "2v2", FightKind.FRONT_II.value: "3v3"}
_OVER_TITLES = {
    "win": "Vitória na Frente",
    "loss": "Derrota na Frente",
    "draw": "Empate na Frente",
}
_CHAMPION_TITLES = {
    "win": "Vitória no Duelo de Campeões",
    "loss": "Derrota no Duelo de Campeões",
    "draw": "Empate no Duelo de Campeões",
}
_OVER_TEXTS = {
    "win": "A linha rival se parte, e a {front} é da sua Guilda. Recupere o fôlego: a noite só "
    "será decidida quando as duas Frentes silenciarem.",
    "loss": "A sua linha cede, e a {front} fica com os rivais. Ainda há esperança no campo: a "
    "noite só será decidida quando as duas Frentes silenciarem.",
    "draw": "Ninguém ficou de pé para tomar a {front}. A noite só será decidida quando as duas "
    "Frentes silenciarem.",
}
_CHAMPION_TEXTS = {
    "win": "O Campeão rival cai, e um grito percorre as fileiras da sua Guilda. A noite é de "
    "vocês.",
    "loss": "O seu Campeão cai de joelhos, e o outro lado do campo explode em gritos. A noite é "
    "dos rivais.",
    "draw": "Os dois Campeões caem no mesmo instante. Nem o último duelo separou as Guildas.",
}


def _guild_title(symbol: str, name: str) -> str:
    return f"{escape(symbol)} <b>{escape(name)}</b>"


def _render_fight_over(view: GuildBattleFightOverView) -> Screen:
    icon, _ = _OUTCOME[view.outcome]
    champion = view.kind == FightKind.CHAMPION.value
    titles = _CHAMPION_TITLES if champion else _OVER_TITLES
    texts = _CHAMPION_TEXTS if champion else _OVER_TEXTS
    text = texts[view.outcome].format(front=_FIGHT_NAMES[view.kind])
    lines = [f"{icon} <b>{titles[view.outcome]}</b>", "", f"<i>{text}</i>", ""]
    state = view.combat
    if state is None or view.actor_key not in state.fighters:
        lines.append("🚪 Luta decidida por ausência.")
    else:
        rivals, team = _side_keys(state, view.actor_key)
        for title, keys in (
            (_guild_title(view.opponent_symbol, view.opponent_name), rivals),
            (_guild_title(view.guild_symbol, view.guild_name), team),
        ):
            lines.append(title)
            for item in keys:
                fighter = state.fighters[item]
                fallen = "💀" if fighter.hp <= 0 else ""
                icon = class_emoji(fighter.character_class)
                lines.append(f"{fallen}{icon} {escape(fighter.name)}")
            lines.append("")
    return Screen(
        "\n".join(lines).rstrip(),
        "guild_battle",
        _keyboard([_button("🛡️ Batalha de Guildas", "gb:hub")], home()),
        "HTML",
    )


def _render_result(view: GuildBattleResultView) -> Screen:
    icon, label = _OUTCOME[view.outcome]
    flavor = pvp_flavor("guild_battle", view.outcome, str(view.battle_id))
    score = f"{points_text(view.points)}–{points_text(view.opponent_points)}"
    lines = [
        f"{icon} <b>Batalha de Guildas</b>",
        "",
        f"<i>{escape(flavor)}</i>",
        "",
        f"{_guild_title(view.guild_symbol, view.guild_name)} vs. "
        f"{_guild_title(view.opponent_symbol, view.opponent_name)}",
        "",
        f"⚔️ <b>Frentes</b> · <code>{score}</code>",
    ]
    for kind, outcome in view.fights:
        if kind != FightKind.CHAMPION.value:
            mark, name = _OUTCOME[outcome]
            lines.extend(
                [
                    "",
                    f"⚔️ <b>{_FIGHT_NAMES[kind]}</b> · ({_FIGHT_SIZES[kind]})",
                    f"{mark} <code>{name}</code>",
                ]
            )
    if view.points == view.opponent_points:
        # UI §48.3: the Champion is a separate result, never a third Front point.
        lines.extend(["", "👑 <b>Campeão</b>", f"{icon} <code>{label}</code>"])
    return Screen(
        "\n".join(lines),
        _IMAGE,
        _keyboard([_button("🏆 Ranking", "gb:std")], _BACK_TO_GUILD, home()),
        "HTML",
    )


def _render_reward(view: GuildBattleRewardView) -> Screen:
    lines = [
        "🎁 <b>Recompensas da Batalha</b>",
        "",
        "<i>O campo silencia, e a Guilda se reúne em volta do fogo. Entre curativos e canecas "
        "erguidas, cada combatente recebe a sua parte pelo sangue deixado na linha.</i>",
        "",
    ]
    if view.war_hall_crowns > 0:
        lines.extend(
            [
                "🏰 <b>Salão de Guerra:</b>",
                "",
                f"🪙 <code>+{view.war_hall_crowns} Coroas</code> aos Combatentes",
            ]
        )
    if view.points > 0:
        unit = "ponto" if view.points <= 1 else "pontos"
        lines.append(
            f"🏅 <code>+{points_text(view.points)} {unit}</code> para {escape(view.guild_name)}"
        )
    return Screen("\n".join(lines), _IMAGE, _keyboard(_BACK_TO_GUILD, home()), "HTML")


def _render_message(view: GuildBattleMessageView) -> Screen:
    if view.code == "fight_over":
        label = _KIND_LABELS.get(view.fight_kind or "", "Luta")
        text = (
            f"🏁 Batalha de Guildas · Fim da luta\n{label}\n\n"
            "O resultado da Batalha chega quando todas as lutas terminarem."
        )
        rows = [[_button("🛡️ Batalha de Guildas", "gb:hub")], home()]
    elif view.code == "trio":
        matches = "\n".join(
            f"{number}️⃣ " + " vs. ".join(_guild_title(*guild) for guild in match)
            for number, match in enumerate(view.matches, start=1)
        )
        text = (
            "⚔️ <b>Batalha de Guildas · Trio</b>\n\n"
            "<i>Três estandartes se erguem no mesmo campo, e nenhum aceita ficar de fora. "
            "Esta noite, cada Guilda enfrenta as outras duas.</i>\n\n"
            f"{matches}\n\n"
            "Uma batalha por vez: quando a sua começar, a luta chega aqui sozinha. Cada uma "
            "vale metade dos pontos."
        )
        rows = [[_button("🛡️ Abrir Batalha de Guildas", "gb:hub")]]
    elif view.code == "paired":
        text = _MESSAGES["paired"]
        rows = [[_button("🛡️ Abrir Batalha de Guildas", "gb:hub")]]
    else:
        text = _MESSAGES.get(view.code, "Esta ação não está mais disponível.")
        rows = [_BACK_TO_HUB]
    return Screen(text, _IMAGE, _keyboard(*rows), "HTML")


def render_guild_battle(view: GuildBattleView) -> Screen:
    if isinstance(view, GuildBattleFightView):
        return _render_fight(view)
    if isinstance(view, GuildBattleFightOverView):
        return _render_fight_over(view)
    if isinstance(view, GuildBattleResultView):
        return _render_result(view)
    if isinstance(view, GuildBattleRewardView):
        return _render_reward(view)
    return _render_message(view)


# --------------------------------------------------------- community group


def _guild_line(guild: Mapping[str, str]) -> str:
    return f"{escape(guild['symbol'])} <b>{escape(f'[{guild["tag"]}] {guild["name"]}')}</b>"


def render_community_notice(payload: Mapping[str, Any]) -> str:
    """Group notices: Inscrição open, tonight's matchups and the result of each battle."""
    if payload["kind"] == "open":
        return (
            "📯 <b>As inscrições da Batalha de Guildas estão abertas!</b>\n\n"
            "<i>O chamado de guerra ecoa por Asterion, e os estandartes sobem um a um. Em cada "
            "salão, os Líderes escolhem quem vai sustentar a linha de frente. Inscreva 5 "
            "combatentes até as 21:00. Quando a inscrição fechar, a batalha começa.</i>"
        )
    if payload["kind"] == "pairing":
        lines = [
            "⚔️ <b>A Batalha de Guildas começou!</b>",
            "",
            "<i>Os portões se abrem, e as Guildas marcham para duas Frentes ao mesmo tempo. Até o "
            "fim da noite, só um estandarte de cada confronto continuará erguido.</i>",
            "",
        ]
        lines.extend(f"{_guild_line(a)} vs. {_guild_line(b)}" for a, b in payload["pairs"])
        if payload.get("trio"):
            lines.extend(
                [
                    *([""] if payload["pairs"] else []),
                    "⚔️ <b>Trio</b> · todas contra todas",
                    " vs. ".join(_guild_line(guild) for guild in payload["trio"]),
                ]
            )
        return "\n".join(lines)
    guild_a, guild_b, winner = payload["guild_a"], payload["guild_b"], payload["winner"]
    if winner is None:
        lines = [
            "⚖️ <b>A Batalha de Guildas terminou empatada!</b>",
            "",
            f"{_guild_line(guild_a)} e {_guild_line(guild_b)} não cederam.",
        ]
    else:
        first, second = (guild_a, guild_b) if winner == "a" else (guild_b, guild_a)
        lines = [
            "🏆 <b>Guilda Vencedora!</b>",
            "",
            "<i>O último golpe ecoa, e o silêncio toma o campo. Entre estandartes rasgados, um "
            "só continua erguido, e o nome da vencedora corre de boca em boca por Asterion.</i>",
            "",
            f"{_guild_line(first)} venceu {_guild_line(second)}.",
        ]
    for kind, side in payload["fights"]:
        size = _FIGHT_SIZES.get(kind, "1v1")
        mark = "👑" if kind == FightKind.CHAMPION.value else "⚔️"
        lines.extend(["", f"{mark} <b>{_FIGHT_NAMES[kind]}</b> · <code>{size}</code>"])
        if side is None:
            lines.append("⚖️ <code>Empate</code>")
            continue
        guild = guild_a if side == "a" else guild_b
        label = escape(f"[{guild['tag']}] {guild['name']}")
        lines.append(f"{escape(guild['symbol'])} <code>{label}</code>")
    return "\n".join(lines)


# ---------------------------------------------------------------- standings


def _standing_lines(row: StandingRow, *, own: bool) -> list[str]:
    marker = "👉 " if own else ""
    eligible = "🎁 Elegível" if row.reward_eligible else (
        f"Batalhas reais · {row.real_battles}/{MIN_REAL_BATTLES_FOR_REWARD}"
    )
    return [
        f"{marker}#{row.position} {escape(row.guild_name)} · {points_text(row.points)} pts",
        f"{row.wins}V · {row.draws}E · {row.losses}D · {row.byes} bye · {eligible}",
    ]


def render_standings(
    rows: tuple[StandingRow, ...],
    *,
    own_guild: str | None,
    individual_eligible: bool | None,
) -> Screen:
    lines = ["📈 Classificação · Batalha de Guildas", ""]
    lines.append(
        "Vitória 3 · Empate 1 · Derrota 0 · Bye 0. A recompensa final exige "
        f"{MIN_REAL_BATTLES_FOR_REWARD} batalhas reais da Guilda e "
        f"{MIN_INDIVIDUAL_PARTICIPATIONS} participações reais do personagem."
    )
    lines.append("")
    own = next((row for row in rows if row.guild_name == own_guild), None)
    if not rows:
        lines.append("Nenhuma Guilda disputou uma Batalha ainda.")
    for row in rows[:STANDINGS_TOP]:
        lines.extend(_standing_lines(row, own=row is own))
        lines.append("")
    if own is not None and own.position > STANDINGS_TOP:
        lines.extend(["…", *_standing_lines(own, own=True), ""])
    if individual_eligible is not None:
        lines.append(
            "🎁 Você já tem as participações para a recompensa individual."
            if individual_eligible
            else f"Você ainda não tem {MIN_INDIVIDUAL_PARTICIPATIONS} participações reais."
        )
    return Screen("\n".join(lines).rstrip(), _IMAGE, _keyboard(_BACK_TO_HUB), "HTML")
