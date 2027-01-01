"""Telegram presentation for the Grupo surface (independente de Vínculos).

Molde aprovado pelo autor em 2026-12-23: descrição em itálico no topo, um cartão por
integrante e botões só com emoji, uma linha por integrante.
"""

from collections.abc import Collection, Iterable
from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.groups import (
    ActivityParticipantView,
    ActivityProposalView,
    GroupMemberView,
    GroupView,
    IncomingInviteView,
)
from asterion.bot.creation_ui import Screen
from asterion.bot.ui_format import HP_FILL, back_home, bar, button, home, legacy_line, mono


def _tagged(tag: str | None, name: str) -> str:
    """``[TAG] Nome`` quando o jogador tem clã; ``Nome`` quando não tem."""
    return f"[{tag}] {name}" if tag else name


def _keyboard(rows: list[list[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


# Começo do ``content_id`` da atividade -> emoji dela nos menus. O resto é Desbravar.
_ACTIVITY_EMOJI = (
    ("flagelo", "🔥"),
    ("dungeon_", "🗝️"),
    ("world_event", "🕳️"),
    ("arena_", "🏟️"),
    ("pvp_", "🏟️"),
    ("guild_battle", "🏰"),
    ("oath_trial", "⚜️"),
    ("chronicle", "🌌"),
)


def activity_emoji(content: str) -> str:
    """Emoji da atividade em que o integrante está agora."""
    return next(
        (emoji for prefix, emoji in _ACTIVITY_EMOJI if content.startswith(prefix)), "⚔️"
    )


def life_line(hp, max_hp) -> str:
    percent = int(hp * 100 / max_hp) if max_hp > 0 else 0
    return f"{bar(hp, max_hp, HP_FILL)} {mono(f'{percent}%')}"


def _class_emoji(member: GroupMemberView | ActivityParticipantView) -> str:
    from asterion.bot.world_ui import CLASS_EMOJI

    return CLASS_EMOJI.get(member.character_class, "👤")


def hud_member_lines(member: GroupMemberView) -> list[str]:
    """Integrante no HUD principal: só nome e vida."""
    crown = "👑" if member.is_leader else ""
    name = escape(_tagged(member.guild_tag, member.name))
    return [f"{crown}{_class_emoji(member)} <b>{name}</b>", life_line(member.hp, member.max_hp)]


def member_lines(member: GroupMemberView, number: int) -> list[str]:
    """Cartão da tela do Grupo: identidade, Legado, vida e estado (só emojis)."""
    crown = "👑 " if member.is_leader else ""
    name = escape(_tagged(member.guild_tag, member.name))
    level = "" if member.legacy_level > 0 else f" · {mono(f'Nv. {member.level}')}"
    lines = [f"#{number} {crown}{_class_emoji(member)} <b>{name}</b>{level}"]
    if member.legacy_level > 0:
        lines.append(legacy_line(member.legacy_level, member.level))
    lines.append(life_line(member.hp, member.max_hp))
    state = []
    if member.follows_leader and not member.is_leader:
        state.append("🔔")
    if member.activity is not None:
        state.append(activity_emoji(member.activity_content or member.activity))
    elif member.hp <= 0:
        state.append("💀")
    if member.away:
        state.append("💤")
    if state:
        lines.append(" ".join(state))
    return lines


def revision36(value: int) -> str:
    if value < 0:
        raise ValueError("revision must be nonnegative")
    alphabet = "0123456789abcdefghijklmnopqrstuvwxyz"
    if value == 0:
        return "0"
    output = ""
    while value:
        value, remainder = divmod(value, 36)
        output = alphabet[remainder] + output
    return output


GROUP_DESCRIPTION = (
    "Um grupo reúne até 4 aventureiros. Para formar, convide alguém pelo botão Convidar, "
    "aqui no grupo ou na Social. Quando a pessoa aceitar, o grupo começa. O líder convida, "
    "expulsa e passa a liderança. Quando o líder inicia uma atividade, quem segue o líder "
    "entra junto. Os outros recebem um convite. Quando sobra só uma pessoa, o grupo acaba."
)


LFG_BUTTON = "📣 Procurar Grupo"


def lfg_post_text(group: GroupView) -> str:
    """Pedido publicado no tópico de grupos: o líder primeiro, depois quem já está."""
    members = sorted(group.members, key=lambda member: not member.is_leader)
    leader = escape(members[0].name)
    blocks = [
        "📣 <b>Formação de Grupo</b>",
        f"<i>{leader} procura companhia para a estrada. Enquanto houver vaga, quem quiser "
        "dividir o perigo pode entrar.</i>",
    ]
    for number, member in enumerate(members, start=1):
        crown = "👑" if member.is_leader else ""
        name = escape(_tagged(member.guild_tag, member.name))
        blocks.append(
            "\n".join(
                [
                    f"#{number} {crown}{_class_emoji(member)} <b>{name}</b> · "
                    f"{mono(f'Nv. {member.level}')}",
                    f"❤️ {mono(f'{int(member.hp)}/{int(member.max_hp)}')}",
                    bar(member.hp, member.max_hp, HP_FILL),
                ]
            )
        )
    return "\n\n".join(blocks)


def lfg_keyboard(link: str) -> InlineKeyboardMarkup:
    return _keyboard([[InlineKeyboardButton(text="⚔️ Entrar no Grupo", url=link)]])


def render_group_pick(friends, recents, *, finder: bool = False) -> Screen:
    """Tela Convidar: uma lista numerada só, Amigos primeiro e depois Recentes."""
    from asterion.bot.social_ui import _entry, _profile_button

    friend_ids = {card.character_id for card in friends.cards}
    players = [(card, True) for card in friends.cards] + [
        (card, False) for card in recents.cards if card.character_id not in friend_ids
    ]
    lines = [
        "👥 <b>Convidar</b>",
        "",
        "<i>Escolha quem convidar para o grupo. Seus amigos e os jogadores que cruzaram "
        "seu caminho aparecem aqui. O convite expira em 10 minutos.</i>",
        "",
    ]
    rows: list[list[InlineKeyboardButton]] = []
    if not players:
        lines.append("<i>Ainda não há ninguém para convidar.</i>")
    for number, (card, is_friend) in enumerate(players, start=1):
        lines.append(_entry(number, card))
        lines.append("")
        key = card.character_id.hex
        rows.append(
            [
                _profile_button(number, card, "f" if is_friend else "c"),
                InlineKeyboardButton(text="👥", callback_data=f"so:grp:{key}"),
                InlineKeyboardButton(
                    text="💔" if is_friend else "🤝",
                    callback_data=f"so:fr:{key}" if is_friend else f"so:sa:{key}",
                ),
            ]
        )
    if finder:
        rows.append([button(LFG_BUTTON, "group:lfg")])
    rows.extend(back_home("group:root"))
    return Screen("\n".join(lines), "menu.grupo", _keyboard(rows), "HTML")


def render_group(
    group: GroupView | None,
    friend_ids: Collection | None = None,
    *,
    finder: bool = False,
) -> Screen:
    """``friend_ids``: amigos de quem olha; None esconde o botão de amizade."""
    lines = ["🛡️ <b>Grupo</b>", "", f"<i>{escape(GROUP_DESCRIPTION)}</i>"]
    invite_row = [button("👥 Convidar", "group:pick")]
    # Grupo só se forma com 2 ou mais pessoas: quem está sozinho ainda não tem grupo.
    if group is None or len(group.members) < 2:
        return Screen(
            "\n".join(lines),
            "menu.grupo",
            _keyboard([invite_row, *back_home("links:root")]), "HTML"
        )

    lines.extend(["", f"👥 <b>Membros</b> · {mono(f'{len(group.members)}/4')}"])
    rows: list[list[InlineKeyboardButton]] = []
    revision = revision36(group.revision)
    viewer = next((m for m in group.members if m.character_id == group.viewer_character_id), None)
    for number, member in enumerate(group.members, start=1):
        lines.extend(["", *member_lines(member, number)])
        key = member.character_id.hex
        icon = "👑" if member.is_leader else _class_emoji(member)
        row = [button(f"#{number} {icon}", "group:root")]
        if member.character_id == group.viewer_character_id:
            row.append(button("🚪", f"group:leave:{revision}"))
        elif group.is_leader:
            row.append(button("👑", f"group:lead:{key}:{revision}"))
            row.append(button("❌", f"group:kick:{key}:{revision}"))
        elif member.is_leader and viewer is not None:
            # O botão mostra o que o toque faz: 🔕 para de seguir, 🔔 passa a seguir.
            row.append(
                button("🔕", "group:follow:off")
                if viewer.follows_leader
                else button("🔔", "group:follow:on")
            )
        elif friend_ids is not None:
            row.append(
                button("💔", f"group:unfriend:{key}")
                if member.character_id in friend_ids
                else button("🤝", f"group:friend:{key}")
            )
        rows.append(row)
    rows.append(invite_row)
    if finder and group.is_leader and len(group.members) < 4:
        rows.append([button(LFG_BUTTON, "group:lfg")])
    rows.extend(back_home("links:root"))
    return Screen("\n".join(lines), "menu.grupo", _keyboard(rows), "HTML")


# ------------------------------------------------- chamada do Líder para uma atividade


def call_title(proposal: ActivityProposalView) -> str:
    return str(proposal.context_payload.get("title") or "Atividade em Grupo")


def call_emoji(proposal: ActivityProposalView) -> str:
    """Emoji da atividade chamada; a Caçada em Grupo nasce do ⚔️ Desbravar."""
    return activity_emoji(proposal.activity_type)


def _call_image(proposal: ActivityProposalView) -> str:
    """A espera usa a arte da tela em que o Líder tocou no botão da atividade."""
    if proposal.activity_type == "hunt_group":
        from asterion.application.road import region_key_of
        from asterion.bot.world_ui import region_image_key

        location = proposal.context_payload.get("location")
        return region_image_key(region_key_of(str(location)) if location else None)
    chronicle = proposal.activity_type.startswith("chronicle")
    return "menu.cronica" if chronicle else "menu.grupo"


def call_place(proposal: ActivityProposalView) -> str:
    payload = proposal.context_payload
    return str(payload.get("checkpoint") or payload.get("local") or "")


def answer_keyboard(accept: str, refuse: str) -> InlineKeyboardMarkup:
    return _keyboard([[button("✅ Aceitar", accept), button("❌ Recusar", refuse)]])


def render_call_waiting(proposal: ActivityProposalView) -> Screen:
    """O Líder espera quem ainda não respondeu; pode começar sem eles.

    Abre no lugar da tela da atividade, com a mesma arte (molde do autor 2026-12-23). Quem
    ficou de fora e o motivo aparecem no resumo, depois que a luta começa.
    """
    title = call_title(proposal)
    if proposal.activity_type == "hunt_group":
        title = f"{title} em Grupo"
    lines = [
        f"{call_emoji(proposal)} <b>{escape(title)}</b>",
        "",
        "<i>O chamado chegou ao grupo. A luta começa assim que todos responderem. Se alguém "
        "demorar, ela começa em até 60 segundos com quem aceitou.</i>",
    ]
    for participant in proposal.participants:
        if participant.response in {"accepted", "pending"}:
            icon = "✅" if participant.response == "accepted" else "⏳"
            name = escape(_tagged(participant.guild_tag, participant.name))
            lines.extend(
                [
                    "",
                    f"{icon}{_class_emoji(participant)} <b>{name}</b>",
                    f"❤️ {mono(f'{int(participant.hp)}/{int(participant.max_hp)}')}",
                    bar(participant.hp, participant.max_hp, HP_FILL),
                ]
            )
    token = proposal.proposal_id.hex
    return Screen(
        "\n".join(lines),
        _call_image(proposal),
        _keyboard(
            [
                [button("⚔️ Começar Agora", f"group:go:{token}")],
                [button("❌ Cancelar", f"group:stop:{token}")],
            ]
        ),
        "HTML",
    )


def render_call_empty(message: str, solo_callback: str | None, notes: Iterable[str] = ()) -> Screen:
    """Ninguém entrou com o Líder: ele decide se segue sozinho."""
    lines = ["👥 <b>Grupo</b>", "", f"<i>{escape(message)}</i>"]
    notes = [escape(note) for note in notes]
    if notes:
        lines.extend(["", *notes])
    rows = [[button("👤 Continuar Sozinho", solo_callback)]] if solo_callback else []
    rows.append(home())
    return Screen("\n".join(lines), "menu.grupo", _keyboard(rows), "HTML")


# --------------------------------------------------------------------------- convites


def render_invites(invites: tuple[IncomingInviteView, ...]) -> Screen:
    """Um bloco por grupo que convidou, com quem já está nele (molde do autor 2026-12-23)."""
    lines = [
        "📩 <b>Convites</b>",
        "",
        "<i>Estes grupos querem você ao lado deles. Veja quem já está em cada um e escolha "
        "com quem lutar. Cada convite vale por 10 minutos.</i>",
    ]
    rows: list[list[InlineKeyboardButton]] = []
    if not invites:
        lines.extend(["", "<i>Nenhum grupo chamou você por enquanto.</i>"])
    for number, invite in enumerate(invites, start=1):
        lines.append("")
        leader = "👤"
        for member in invite.members:
            name = f"<b>{escape(_tagged(member.guild_tag, member.name))}</b>"
            if member.is_leader:
                leader = _class_emoji(member)
                lines.append(f"#{number} 👑{leader} {name}")
            else:
                lines.append(f"{_class_emoji(member)} {name}")
        token = f"{invite.invite_id.hex}:{revision36(invite.revision)}"
        rows.append(
            [
                button(f"#{number} 👑{leader}", "group:inbox"),
                button("✅", f"group:invite:a:{token}"),
                button("❌", f"group:invite:d:{token}"),
            ]
        )
    rows.extend(back_home("group:root"))
    return Screen("\n".join(lines), "menu.grupo", _keyboard(rows), "HTML")


def render_expired_group_action() -> Screen:
    return Screen(
        "⏳ <b>Ação Expirada</b>\n\n<i>O grupo mudou desde que esta tela abriu. "
        "Volte ao grupo para continuar.</i>",
        "menu.grupo",
        _keyboard(back_home("group:root")),
        "HTML",
    )
