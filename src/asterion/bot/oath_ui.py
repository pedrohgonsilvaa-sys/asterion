"""Telegram presentation for the Juramento (GDD §22.1, UI §48.6)."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from datetime import datetime
from html import escape, unescape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.oaths import (
    OathAttemptResultView,
    OathCombatView,
    OathCommunityNotice,
    OathCycleResultView,
    OathHubView,
    OathRoomView,
    OathTurnNotice,
    OathView,
)
from asterion.bot import combat_duel_hud as duel
from asterion.bot.combat_ui import (
    HISTORY_HEADING,
    OathCombatCallback,
    PvpCombatCallback,
    class_trial_action_ids,
    dungeon_enemy_cards,
    hp_bar,
    number,
    render_combat,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.guilds_ui import tagged
from asterion.bot.world_ui import CLASS_EMOJI
from asterion.domain.combat import Combat, action_target_ids, player_actions_for
from asterion.domain.item_names import material_emoji
from asterion.domain.oaths import (
    MAX_GROUP_SIZE,
    MAX_INDIVIDUAL_CONTRIBUTION,
    OATH_TIMEZONE,
    PROVACOES_PER_CYCLE,
)

_IMAGE = "menu.juramento"
_WEEKDAYS = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")
_TIERS = ("", "I", "II", "III", "IV")
_TIER_EMOJI = ("⚪", "🥉", "🥈", "🥇", "👑")
_MEDALS = ("🥇", "🥈", "🥉")
_OUTCOME_EMOJI = {"completed": "🏆", "failed": "💀", "abandoned": "🏳️", "expired": "⌛"}
# Legenda de foto do Telegram: até 1024 caracteres. O Histórico encurta para caber.
_CAPTION_LIMIT = 980
_TAGS = re.compile(r"<[^>]+>")
# O inimigo e a narração usam sempre o mesmo emoji (decisão do autor, 2026-12-23).
_ENEMY_ICON = "☄️"
_LIST_LIMIT = 10
_ROOM_LIMIT = 5
_HISTORY_EVENTS = 8
DEEP_LINK = "juramento"
_BACK_TO_GUILD = [InlineKeyboardButton(text="↩️ Retornar", callback_data="guild:root")]
_BACK_TO_OATH = [InlineKeyboardButton(text="↩️ Retornar", callback_data="oath:hub")]
_TO_OATH = [InlineKeyboardButton(text="⚜️ Juramento", callback_data="oath:hub")]
_HOME = [InlineKeyboardButton(text="🏠 Menu Principal", callback_data="menu:back")]

OATH_TEXT = (
    "O Juramento é o compromisso semanal da Guilda. Toda sexta-feira, às 18:00, abre uma "
    f"janela de 48 horas em que cada Membro pode enfrentar até {PROVACOES_PER_CYCLE} "
    "Provações, sozinho ou com até 4 da Guilda lutando ao mesmo tempo. Cada "
    "Provação soma pontos para você e para a Guilda. Os pontos da Guilda alcançam "
    "Faixas que enchem a Tesouraria, e quem contribuiu o bastante ganha recompensas individuais."
)

_ERRORS = {
    "no_character": "Crie um personagem antes de abrir o Juramento.",
    "no_guild": "Você precisa estar em uma Guilda para realizar Provações.",
    "closed": "O Juramento não está aberto para novas Provações.",
    "bound_elsewhere": "Neste ciclo você já está vinculado ao Juramento de outra Guilda.",
    "no_provacoes": "Você já usou todas as Provações deste ciclo.",
    "busy": "Conclua sua atividade atual antes de iniciar uma Provação.",
    "no_active": "Você não está em uma Provação.",
    "not_opener": "Só quem abriu a Provação pode abandoná-la.",
    "in_room": "Você já está em uma sala. Saia dela antes de entrar em outra.",
    "room_gone": "Essa sala não existe mais.",
    "room_full": "Essa sala já está cheia.",
    "room_changed": "A sala mudou agora. Confira quem está nela e toque em Começar de novo.",
    "not_room_opener": "Só quem abriu a sala pode começar.",
}
_OUTCOME_FLAVOR = {
    "failed": (
        "O último golpe foi do inimigo, e o caminho se fechou diante de você. A Provação termina "
        "aqui, mas cada combate vencido antes da queda continua valendo para a Guilda."
    ),
    "abandoned": (
        "A luta ficou para trás antes do fim, e ninguém saberá como ela terminaria. O que já "
        "tinha sido vencido continua valendo para a Guilda."
    ),
    "expired": (
        "O tempo do Juramento acabou com a luta ainda em andamento. Os combates vencidos até "
        "aqui continuam valendo para a Guilda."
    ),
}
_CYCLE_TEXT = (
    "Por dois dias, os membros da Guilda atravessaram as Provações para honrar a palavra dada. "
    "Cada combate vencido foi gravado ao lado do nome de quem lutou, e nenhum deles se perde. "
    "Agora as armas descansam, e o Juramento mostra o quanto essa palavra pesou."
)
_OUTCOME_TITLES = {
    "completed": "Concluída",
    "failed": "Derrota",
    "abandoned": "Abandonada",
    "expired": "Encerrada",
}


@dataclass(frozen=True, slots=True)
class FightSkin:
    """O que muda na luta simultânea entre o Juramento e o chefe da Expedição."""

    icon: str = _ENEMY_ICON
    timer: str = "oath_trial"
    image: str | None = None  # None: a arte que a luta já escolhe
    callback: type[PvpCombatCallback] = OathCombatCallback
    resume: str = "oath:go"
    leave: str = "oath:out"


_OATH_SKIN = FightSkin()


def error_text(code: str) -> str:
    return _ERRORS.get(code, "Não foi possível concluir essa ação.")


def _button(text: str, callback: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback)


def _when(moment: datetime) -> str:
    local = moment.astimezone(OATH_TIMEZONE)
    return f"{local:%d/%m/%Y} às {local:%H:%M}"


def _crowns(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _render_hub(view: OathHubView) -> Screen:
    # Decisão do autor 2026-11-26 §9.9 (apresentação): título, Guilda e Próximo Juramento.
    lines = ["⚜️ <b>Juramento</b>", "", f"<i>{escape(OATH_TEXT)}</i>", ""]
    if view.notice:
        lines.extend([escape(view.notice), ""])
    rows: list[list[InlineKeyboardButton]] = []
    if view.catalog_empty:
        lines.append("Nenhum Juramento programado.")
    elif view.deadline is None:
        if view.guild_name is None:
            lines.append("Entre em uma Guilda para participar do Juramento.")
        if view.next_opening is not None:
            lines.append("⚜️ <b>Próximo Juramento</b>")
            lines.append(f"📅 <code>{_when(view.next_opening)}</code>")
    else:
        _active_lines(view, lines)
        _room_lines(view, lines)
        _active_rows(view, rows)
    if view.has_last_result:
        rows.append([_button("📜 Último Resultado", "oath:last")])
    rows.extend([_BACK_TO_GUILD, _HOME])
    return Screen("\n".join(lines), _IMAGE, _keyboard(rows), "HTML")


def _active_lines(view: OathHubView, lines: list[str]) -> None:
    if view.trial_name:
        lines.append(f"⚜️ <b>{escape(view.trial_name)}</b>")
    if view.window == "open":
        lines.append(f"⏳ Aberto até <code>{_when(view.deadline)}</code>")
    else:
        lines.append("⌛ Janela encerrada. Provações em andamento podem terminar.")
    tier = f"Faixa {_TIERS[view.tier]}" if view.tier else "Sem Faixa"
    lines.extend(["", f"🏛️ <b>{tier}</b> · <code>{view.collective} pontos</code>"])
    if view.next_threshold is not None:
        lines.append(f"🎯 <b>Próxima Faixa</b> · <code>{view.next_threshold} pontos</code>")
    lines.extend(
        [
            "",
            f"⚔️ <b>Provações</b> · <code>{view.provacoes_left}/{PROVACOES_PER_CYCLE}</code>",
            f"💠 <b>Contribuição</b> · "
            f"<code>{view.individual}/{MAX_INDIVIDUAL_CONTRIBUTION}</code>",
        ]
    )
    if view.bound_elsewhere:
        lines.extend(
            [
                "",
                "Sua participação neste ciclo continua vinculada à Guilda anterior. "
                "Você volta a participar no próximo ciclo.",
            ]
        )


def _full_bar(hp) -> list[str]:
    """Na Provação todos entram com a vida cheia (GDD §22.1)."""
    return [f"❤️ <code>{number(hp)}/{number(hp)}</code>", hp_bar(hp, hp)]


def _room_lines(view: OathHubView, lines: list[str]) -> None:
    if not view.can_start or view.active_attempt_id is not None or not view.rooms:
        return
    lines.extend(["", "🚪 <b>Provações Abertas</b>"])
    for index, room in enumerate(view.rooms[:_ROOM_LIMIT], start=1):
        who = _who(room.character_class, view.guild_tag, room.opener_name)
        lines.extend(["", f"#{index} {who} · <code>Nv. {room.level}</code>", *_full_bar(room.hp)])


def _active_rows(view: OathHubView, rows: list[list[InlineKeyboardButton]]) -> None:
    if view.active_attempt_id is not None:
        rows.append([_button("▶️ Voltar à Provação", "oath:go")])
        if view.can_abandon:
            rows.append([_button("🏳️ Abandonar Provação", "oath:out")])
    elif view.can_start:
        for index, room in enumerate(view.rooms[:_ROOM_LIMIT], start=1):
            row = [_button("⚔️", f"oath:j:{room.room_id.hex}")]
            if room.opener_id is not None:
                emoji = CLASS_EMOJI.get(room.character_class, "👤")
                row.insert(0, _button(f"#{index} {emoji}", f"so:p:{room.opener_id.hex}:j"))
            rows.append(row)
        rows.append([_button("👤 Iniciar Solo", "oath:solo")])
        rows.append([_button("👥 Iniciar em Grupo", "oath:room")])


def render_abandon_confirm(*, down: bool = False) -> Screen:
    text = (
        "Você caiu, mas a luta ainda não acabou. Se sair agora, seus aliados continuam sem você. "
        "A Provação permanece gasta e os pontos que você já ganhou ficam guardados."
        if down
        else "A Provação termina para todo o grupo e permanece gasta. Os combates já vencidos "
        "continuam valendo."
    )
    back = _button("↩️ Retornar", "oath:go" if down else "oath:hub")
    return Screen(
        f"⚠️ <b>Abandonar Luta</b>\n\n<i>{text}</i>",
        _IMAGE,
        _keyboard([[_button("🏳️ Abandonar Luta", "oath:outy")], [back]]),
        "HTML",
    )


def _named(tag: str | None, name: str) -> str:
    """Nome com a TAG uma vez só: na luta o nome do personagem já vem com ela."""
    return name if tag and name.startswith(f"[{tag}] ") else tagged(tag, name)


def _who(character_class: str, tag: str | None, name: str) -> str:
    emoji = CLASS_EMOJI.get(character_class, "👤")
    return f"{emoji} <b>{escape(_named(tag, name))}</b>"


def _render_room(view: OathRoomView) -> Screen:
    text = (
        "A sala está aberta, e a Guilda já pode vir. Quem entrar luta ao seu lado, com todos "
        "agindo no mesmo turno. Comece quando o grupo estiver pronto: só então cada um gasta "
        "uma Provação."
        if view.is_opener
        else "Seu lugar no grupo está garantido. Prepare-se: a luta abre para todos assim que o "
        "líder começar, e só então cada um gasta uma Provação."
    )
    lines = [f"⚜️ <b>{escape(view.trial_name)}</b>", "", f"<i>{text}</i>", ""]
    if view.notice:
        lines.extend([f"⚠️ {escape(view.notice)}", ""])
    lines.append(f"👥 <b>Participantes</b> · <code>{len(view.members)}/{MAX_GROUP_SIZE}</code>")
    for entry in view.members:
        who = _who(entry.character_class, view.guild_tag, entry.name)
        crown = "👑" if entry.is_leader else ""
        lines.extend(["", f"{crown}{who} · <code>Nv. {entry.level}</code>", *_full_bar(entry.hp)])
    rows: list[list[InlineKeyboardButton]] = []
    if view.is_opener:
        rows.append([_button("⚔️ Começar", "oath:begin")])
        rows.append([_button("❌ Fechar Sala", "oath:quit")])
    else:
        rows.append([_button("🚪 Sair da Sala", "oath:quit")])
    rows.append(_BACK_TO_GUILD)
    return Screen(
        "\n".join(lines), _IMAGE, _keyboard(rows), "HTML", timer=f"oath_room:{view.room_id.hex}"
    )


def _render_attempt_result(view: OathAttemptResultView) -> Screen:
    title = _OUTCOME_TITLES.get(view.outcome, "Encerrada")
    emoji = _OUTCOME_EMOJI.get(view.outcome, "⚜️")
    heading = "Derrota na Provação" if view.outcome == "failed" else f"Provação {title}"
    lines = [f"{emoji} <b>{heading}</b>", ""]
    flavor = _OUTCOME_FLAVOR.get(view.outcome) or view.flavor
    if flavor:
        lines.extend([f"<i>{escape(' '.join(flavor.split()))}</i>", ""])
    if view.fighters:
        lines.extend(["👥 <b>Participantes:</b>", ""])
        for fighter in view.fighters:
            lines.append(_who(fighter.character_class, view.guild_tag, fighter.name))
            lines.append(f"⚔️ <code>{_crowns(fighter.damage)} de Dano</code>")
            if fighter.healed:
                lines.append(f"💚 <code>{_crowns(fighter.healed)} de Cura</code>")
            if fighter.barrier:
                lines.append(f"🛡️ <code>{_crowns(fighter.barrier)} de Barreira</code>")
            lines.append("")
    lines.extend(
        [
            f"💠 <b>Contribuição</b> · <code>+{view.points}</code>",
            f"⚜️ <b>Total</b> · <code>{view.cycle_total}/{MAX_INDIVIDUAL_CONTRIBUTION}</code>",
        ]
    )
    return Screen("\n".join(lines), _IMAGE, _keyboard([_TO_OATH, _HOME]), "HTML")


def _cycle_flavor(view: OathCycleResultView) -> str:
    if not view.tier:
        return (
            "Desta vez a Guilda não alcançou a primeira Faixa. Na próxima sexta-feira, as "
            "Provações se abrem outra vez."
        )
    if view.eligible:
        return (
            "A palavra foi cumprida, e a Guilda sabe quanto dela veio das suas mãos. A sua parte "
            "da recompensa já está com você."
        )
    if view.participated:
        return (
            "Você lutou pela Guilda, mas não alcançou a contribuição necessária para receber a "
            "recompensa individual."
        )
    return "Sua Guilda cumpriu o Juramento sem a sua participação neste ciclo."


def _render_cycle_result(view: OathCycleResultView) -> Screen:
    title = f"Faixa {_TIERS[view.tier]}" if view.tier else "Sem Faixa"
    lines = [
        "⚜️ <b>Juramento Encerrado</b>",
        "",
        f"<i>{_CYCLE_TEXT}</i>",
        "",
        f"🏰 <b>{escape(tagged(view.guild_tag, view.guild_name))}</b>",
        f"{_TIER_EMOJI[view.tier]} <code>{title}</code>",
        "",
        f"<i>{_cycle_flavor(view)}</i>",
        "",
        f"💠 <b>Contribuição</b> · "
        f"<code>{view.contribution}/{MAX_INDIVIDUAL_CONTRIBUTION}</code>",
    ]
    if view.treasury:
        lines.append(f"🏛️ <b>Tesouraria</b> · <code>+{_crowns(view.treasury)} Coroas</code>")
    if view.contributors:
        lines.extend(["", "👥 <b>Participantes:</b>", ""])
        for index, row in enumerate(view.contributors[:_LIST_LIMIT]):
            medal = _MEDALS[index] if index < len(_MEDALS) else "⚔️"
            who = escape(tagged(view.guild_tag, row.name))
            lines.append(f"{medal} <b>{who}</b> · <code>{row.contribution} Contribuição</code>")
        rest = len(view.contributors) - _LIST_LIMIT
        if rest > 0:
            lines.append(f"➕ mais {rest}")
    # UI §48.6: no Recompensas block at all without individual eligibility.
    if view.eligible:
        lines.extend(["", "🎁 <b>Recompensas:</b>", ""])
        lines.append(f"🪙 <code>{_crowns(view.crowns)} Coroas</code>")
        lines.extend(
            f"{material_emoji(item.name)} <code>{item.quantity} {escape(item.name)}</code>"
            for item in view.items
        )
    return Screen("\n".join(lines), _IMAGE, _keyboard([_BACK_TO_OATH, _HOME]), "HTML")


def render_turn_notice(view: OathTurnNotice) -> Screen:
    return Screen(
        f"⚔️ <b>{escape(view.title)}</b>\n\n"
        "A Provação começou. Cada turno tem 30 segundos para todos escolherem.",
        _IMAGE,
        _keyboard([[_button("⚔️ Lutar", "oath:go")]]),
        "HTML",
    )


def render_fight_over() -> Screen:
    """A mensagem de luta que ficou para trás: o resultado chega em uma mensagem nova."""
    return Screen(
        "⚜️ <b>Provação encerrada</b>\n\nO resultado chegou em uma mensagem nova.",
        _IMAGE,
        _keyboard([_BACK_TO_OATH]),
        "HTML",
    )


def _last_round(view: OathCombatView) -> Combat:
    """O combate só com o que aconteceu na última rodada, contado como um turno só.

    Na virada da rodada o inimigo pode agir antes dos jogadores, já no turno seguinte; sem
    isto o Histórico mostraria só ele e esconderia o que os aliados fizeram.
    """
    combat, info = view.combat, view.round
    events = combat.events[info.events_from :]
    visible = [event for event in events if not event.internal]
    if not visible:
        return replace(combat, events=[], mechanic_events=[])
    turn = visible[-1].round
    return replace(
        combat,
        events=[replace(event, round=turn) for event in events],
        mechanic_events=[
            replace(event, round=turn) for event in combat.mechanic_events[info.mechanics_from :]
        ],
    )


def _player_card(
    view: OathCombatView, key: str, *, status: str = "", effects: bool = True
) -> list[str]:
    from asterion.bot.combat_ui import _dungeon_card

    fighter = view.combat.fighters[key]
    return _dungeon_card(
        view.combat,
        key,
        view.combat_actor_key,
        icon=status + CLASS_EMOJI.get(fighter.character_class, "👤"),
        color="🟩",
        with_effects=effects,
        name=_named(view.round.guild_tag, fighter.name),
    )


def _player_lines(view: OathCombatView, *, ally_effects: bool = True) -> list[str]:
    """Você primeiro e depois os aliados: ⏳ escolhendo, ✅ já escolheu, 💀 caiu."""
    combat, info, me = view.combat, view.round, view.combat_actor_key
    allies = [key for key, row in combat.fighters.items() if key != me and row.character_class]
    lines: list[str] = []
    for key in (me, *allies):
        down = combat.fighters[key].hp <= 0
        status = "💀" if down else "✅" if key in info.acted_keys else "⏳"
        card = _player_card(view, key, status=status, effects=ally_effects or key == me)
        lines.extend([*card, ""])
    return lines


def _visible(text: str) -> int:
    """Tamanho que o Telegram conta: sem as marcas HTML."""
    return len(unescape(_TAGS.sub("", text)))


def _history(view: OathCombatView, icon: str) -> list[str]:
    combat, info = view.combat, view.round
    enemy = combat.fighters["enemy"]
    own = duel.actor_icon(combat, enemy, "enemy")
    lines = [
        f"{icon}{line[len(own):]}" if own and line.startswith(f"{own} ") else line
        for line in duel.history_lines(
            _last_round(view), view.combat_actor_key, limit=_HISTORY_EVENTS
        )
    ]
    # O golpe anunciado já vem com o emoji padrão: cada chefe usa o seu.
    announced = f"{_ENEMY_ICON} {escape(enemy.name)}"
    lines = [
        icon + line[len(_ENEMY_ICON) :] if line.startswith(announced) else line for line in lines
    ]
    for key in info.downed:
        if key in combat.fighters:
            name = _named(info.guild_tag, combat.fighters[key].name)
            lines.append(f"💀 {escape(name)} caiu.")
    if info.fell:
        lines.insert(0, f"🏆 {escape(info.fell)} caiu.")
    # O golpe anunciado aparece só no Histórico (padrão do jogo).
    if combat.prepared_action and not any("prepara um golpe" in line for line in lines):
        lines.append(f"{icon} {escape(enemy.name)} prepara um golpe pesado.")
    return lines


def render_fight(view: OathCombatView, skin: FightSkin = _OATH_SKIN) -> Screen:
    """Molde aprovado pelo autor (2026-12-23): narração, inimigo, jogadores e Histórico."""
    timer = f"{skin.timer}:{view.activity_id.hex}"
    screen = render_combat(view)
    if skin.image is not None:
        screen = replace(screen, image_key=skin.image, fallback_image_key=_IMAGE)
    if view.consumable_screen is not None:
        return replace(screen, timer=timer)
    combat, info, me = view.combat, view.round, view.combat_actor_key
    narration: list[str] = []
    if combat.flavor:
        narration = [f"{skin.icon} <i>{escape(' '.join(combat.flavor.split()))}</i>", ""]
    enemy = dungeon_enemy_cards(combat, me, with_effects=True)
    if enemy:
        enemy[0] = f"{skin.icon} <b>{escape(combat.fighters['enemy'].name)}</b>"
    players = _player_lines(view)
    notice = [escape(view.consumable_notice), ""] if view.consumable_notice else []
    history = _history(view, skin.icon)
    heading = [f"{HISTORY_HEADING} · 🌐 <code>Turno {max(1, combat.round)}</code>", ""]

    def text() -> str:
        body = [*narration, *enemy, *players, *notice]
        return "\n".join([*body, *(heading + history if history else [])]).rstrip()

    while history and _visible(text()) > _CAPTION_LIMIT:
        history.pop(0)
    # Grupo cheio de efeitos: a tela perde a narração e, por último, os efeitos dos aliados.
    if _visible(text()) > _CAPTION_LIMIT:
        narration = []
    if _visible(text()) > _CAPTION_LIMIT:
        players = _player_lines(view, ally_effects=False)
    keyboard = screen.keyboard
    if info.down:
        keyboard = _keyboard([[_button("🏳️ Abandonar Luta", skin.leave)], _HOME])
    refresh = [_button("🔄 Atualizar", skin.resume)]
    keyboard = _keyboard([*(keyboard.inline_keyboard if keyboard else []), refresh])
    return replace(screen, text=text(), keyboard=keyboard, timer=timer)


def render_targets(
    view: OathCombatView, action_index: int, skin: FightSkin = _OATH_SKIN
) -> Screen | None:
    """Escolha de alvo (padrão do jogo): narração, os alvos com vida e um botão por alvo."""
    combat, me = view.combat, view.combat_actor_key
    actions = class_trial_action_ids(combat, actor_key=me)
    if not 0 <= action_index < len(actions):
        return None
    action = actions[action_index]
    if action not in player_actions_for(combat, me):
        return None
    ids = action_target_ids(combat, action, actor_key=me)
    by_id = {fighter.id: key for key, fighter in combat.fighters.items()}
    keys = [by_id[entity] for entity in ids if entity in by_id]
    if len(keys) != len(ids) or not keys:
        return None
    lines = [
        "✨ <i>O próximo golpe pode vir a qualquer instante, e a sua força só alcança uma pessoa "
        "por vez. Olhe para quem luta ao seu lado e escolha quem vai recebê-la.</i>",
        "",
    ]
    rows = []
    for index, key in enumerate(keys):
        fighter = combat.fighters[key]
        lines.extend([*_player_card(view, key), ""])
        callback = skin.callback.for_intent(
            view.activity_id, combat.version, action_index, f"d{index}"
        ).pack()
        emoji = CLASS_EMOJI.get(fighter.character_class, "👤")
        name = _named(view.round.guild_tag, fighter.name)
        rows.append([_button(f"{emoji} {name}", callback)])
    rows.append([_button("↩️ Retornar", skin.resume)])
    return Screen(
        "\n".join(lines).rstrip(),
        skin.image or "oath_trial",
        _keyboard(rows),
        "HTML",
        timer=f"{skin.timer}:{view.activity_id.hex}",
        fallback_image_key=_IMAGE if skin.image else None,
    )


def render_community_notice(view: OathCommunityNotice) -> str:
    """Avisos do grupo do Telegram: abertura do Juramento e resultado das Guildas."""
    trial = escape(view.trial_name)
    if view.kind == "open":
        return (
            "⚜️ <b>Juramento das Guildas</b>\n\n"
            "<i>Quem jura diante da própria Guilda não luta por si. As Provações se abriram, e o "
            f"desafio desta semana é {trial}: três combates seguidos, com um Chefe à espera no "
            "último.</i>\n\n"
            f"<i>Cada membro pode enfrentar até {PROVACOES_PER_CYCLE} Provações, sozinho ou ao "
            f"lado de até {MAX_GROUP_SIZE - 1} companheiros. Cada combate vencido soma pontos e "
            "deixa a Guilda mais perto das recompensas.</i>\n\n"
            f"<i>Aberto até {_when(view.deadline)}.</i>"
        )
    lines = [
        "⚜️ <b>Juramento Finalizado</b>",
        "",
        f"<i>Os últimos golpes de {trial} já foram dados, e as Provações se fecharam. Estas são "
        "as Guildas que sustentaram a própria palavra em combate nesta semana.</i>",
    ]
    for index, (name, tag, tier, points) in enumerate(view.guilds[:_LIST_LIMIT]):
        medal = _MEDALS[index] if index < len(_MEDALS) else "🏰"
        result = f"🎖️ <b>Faixa {_TIERS[tier]}</b>" if tier else "⚪ <b>Sem Faixa</b>"
        lines.extend(
            [
                "",
                f"{medal} <b>{escape(tagged(tag, name))}</b>",
                f"{result} · <code>{points} Pontos</code>",
            ]
        )
    return "\n".join(lines)


def render_oath(view: OathView | OathTurnNotice) -> Screen:
    if isinstance(view, OathCombatView):
        return render_fight(view)
    if isinstance(view, OathAttemptResultView):
        return _render_attempt_result(view)
    if isinstance(view, OathCycleResultView):
        return _render_cycle_result(view)
    if isinstance(view, OathTurnNotice):
        return render_turn_notice(view)
    if isinstance(view, OathRoomView):
        return _render_room(view)
    return _render_hub(view)
