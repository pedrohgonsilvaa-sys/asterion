"""Telegram presentation for the Grupo surface (independente de Vínculos)."""

from html import escape

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from asterion.application.groups import ActivityProposalView, GroupView, IncomingInviteView
from asterion.bot.creation_ui import Screen
from asterion.domain.tdo_combat import hunt_unlock_blocked_message


def _tagged(tag: str | None, name: str) -> str:
    """``[TAG] Nome`` quando o jogador tem clã; ``Nome`` quando não tem."""
    return f"[{tag}] {name}" if tag else name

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
    "expulsa e passa a liderança. Quando sobra só uma pessoa, o grupo acaba."
)


def render_group_pick(friends, recents) -> Screen:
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
    rows.append([InlineKeyboardButton(text="↩️ Retornar", callback_data="group:root")])
    rows.append([InlineKeyboardButton(text="🏠 Menu Principal", callback_data="menu:back")])
    return Screen("\n".join(lines), "links", InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


def render_group(
    group: GroupView | None,
    proposals: tuple[ActivityProposalView, ...] = (),
) -> Screen:
    from asterion.bot.world_ui import CLASS_EMOJI

    back_rows = [
        [InlineKeyboardButton(text="↩️ Retornar", callback_data="links:root")],
        [InlineKeyboardButton(text="🏠 Menu Principal", callback_data="menu:back")],
    ]
    # Grupo só se forma com 2 ou mais pessoas: quem está sozinho ainda não tem grupo.
    if group is None or len(group.members) < 2:
        return Screen(
            f"🛡️ <b>Grupo</b>\n\n<i>{escape(GROUP_DESCRIPTION)}</i>",
            "links",
            InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="👥 Convidar", callback_data="group:pick")],
                    *back_rows,
                ]
            ),
            "HTML",
        )

    lines = ["🛡️ <b>Grupo</b>", "", f"<i>{escape(GROUP_DESCRIPTION)}</i>", ""]
    lines.append(f"👥 <b>Membros</b> · {len(group.members)}/4")
    rows: list[list[InlineKeyboardButton]] = []
    for proposal in proposals:
        title = str(proposal.context_payload.get("title") or proposal.activity_type)
        checkpoint = proposal.context_payload.get("checkpoint")
        lines.extend(["", f"⚔️ {escape(title)}", f"Jornada · {escape(str(checkpoint or ''))}"])
        for participant in proposal.participants:
            if participant.eligibility == "ineligible":
                status = "Inelegível"
            elif participant.eligibility == "helper":
                status = "Ajudante"
            else:
                status = "Elegível"
            response = {
                "accepted": "Confirmou",
                "declined": "Recusou",
                "pending": "Aguardando",
                "not_required": "",
            }.get(participant.response, "")
            lines.append(
                f"· {escape(_tagged(participant.guild_tag, participant.name))} · "
                f"{status} · {response}"
            )
        token = proposal.proposal_id.hex
        revision = revision36(proposal.revision)
        if proposal.viewer_response == "pending":
            rows.append(
                [
                    InlineKeyboardButton(
                        text="Aceitar atividade",
                        callback_data=f"group:proposal:yes:{token}:{revision}",
                    ),
                    InlineKeyboardButton(
                        text="Recusar",
                        callback_data=f"group:proposal:no:{token}:{revision}",
                    ),
                ]
            )
        elif proposal.status == "ready" and proposal.viewer_response == "accepted":
            rows.append(
                [
                    InlineKeyboardButton(
                        text="Iniciar atividade",
                        callback_data=f"group:proposal:start:{token}:{revision}",
                    )
                ]
            )
    lines.append("")
    gr = revision36(group.revision)
    for index, member in enumerate(group.members, start=1):
        crown = "👑 " if member.is_leader else ""
        emoji = CLASS_EMOJI.get(member.character_class, "👤")
        lines.append(
            f"#{index} {crown}{emoji} <b>{escape(_tagged(member.guild_tag, member.name))}</b> · "
            f"<code>Nv. {member.level}</code>"
        )
        member_row = [
            InlineKeyboardButton(
                text=f"#{index} {'👑' if member.is_leader else emoji}",
                callback_data="group:root",
            )
        ]
        if group.is_leader and not member.is_leader:
            member_row.append(
                InlineKeyboardButton(
                    text="👑 Liderança",
                    callback_data=f"group:lead:{member.character_id.hex}:{gr}",
                )
            )
            member_row.append(
                InlineKeyboardButton(
                    text="❌ Expulsar",
                    callback_data=f"group:kick:{member.character_id.hex}:{gr}",
                )
            )
        elif member.character_id == group.viewer_character_id:
            member_row.append(
                InlineKeyboardButton(text="🚪 Sair", callback_data=f"group:leave:{gr}")
            )
        rows.append(member_row)
    rows.extend(
        [
            *(
                [[InlineKeyboardButton(text="⚔️ Caçada em Grupo", callback_data="group:hunt:open")]]
                if len(group.members) >= 2
                else []
            ),
            [InlineKeyboardButton(text="👥 Convidar", callback_data="group:pick")],
            *back_rows,
        ]
    )
    return Screen("\n".join(lines), "links", InlineKeyboardMarkup(inline_keyboard=rows), "HTML")


def render_hunt_roster(
    group: GroupView | None,
    selected_mask: int | None = None,
    *,
    stale: bool = False,
) -> Screen:
    if group is None or len(group.members) < 2:
        return Screen(
            "🦌 Caçada em Grupo\n\nÉ necessário estar em um Grupo com pelo menos dois integrantes.",
            "links",
            InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="← Grupo", callback_data="group:root")]
                ]
            ),
        )
    all_mask = (1 << len(group.members)) - 1
    selected_mask = all_mask if selected_mask is None else selected_mask & all_mask
    lines = ["🦌 Caçada em Grupo", "", "Escolha quem participará desta Caçada.", ""]
    rows = []
    for index, member in enumerate(group.members):
        selected = bool(selected_mask & (1 << index))
        lines.append(
            f"{'✅' if selected else '▫️'} {escape(_tagged(member.guild_tag, member.name))} · "
            f"Nv. {member.level}"
        )
        rows.append(
            [
                InlineKeyboardButton(
                    text=("Remover · " if selected else "Incluir · ")
                    + _tagged(member.guild_tag, member.name)[:18],
                    callback_data=(
                        f"group:hunt:t:{index}:{selected_mask}:"
                        f"{revision36(group.revision)}"
                    ),
                )
            ]
        )
    if stale:
        lines.extend(["", "⏳ O Grupo mudou. Revise o roster antes de continuar."])
    if selected_mask.bit_count() < 2:
        lines.extend(["", "Selecione pelo menos dois integrantes."])
    else:
        rows.append(
            [
                InlineKeyboardButton(
                    text="Pedir confirmação",
                    callback_data=(
                        f"group:hunt:p:{selected_mask}:{revision36(group.revision)}"
                    ),
                )
            ]
        )
    rows.append([InlineKeyboardButton(text="← Grupo", callback_data="group:root")])
    return Screen("\n".join(lines), "links", InlineKeyboardMarkup(inline_keyboard=rows))


def render_hunt_unlock_blocked(names) -> Screen:
    """UI 66.4 (decisão 11): Caçada em Grupo não abre; cita todos os membros."""
    return Screen(
        hunt_unlock_blocked_message(tuple(names)),
        "links",
        InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="Voltar", callback_data="group:hunt:open")]]
        ),
    )


def render_invites(invites: tuple[IncomingInviteView, ...]) -> Screen:
    if not invites:
        text = "📩 Convites de Grupo\n\nVocê não tem convites pendentes."
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="← Grupo", callback_data="group:root")]]
        )
        return Screen(text, "links", keyboard)
    lines = ["📩 Convites de Grupo", ""]
    rows: list[list[InlineKeyboardButton]] = []
    for index, invite in enumerate(invites, start=1):
        lines.append(
            f"{index}. Grupo de {escape(invite.group_leader_name)} · "
            f"convite de {escape(invite.inviter_name)}"
        )
        token = invite.invite_id.hex
        revision = revision36(invite.revision)
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"Aceitar · {index}",
                    callback_data=f"group:invite:a:{token}:{revision}",
                ),
                InlineKeyboardButton(
                    text=f"Recusar · {index}",
                    callback_data=f"group:invite:d:{token}:{revision}",
                ),
            ]
        )
    rows.append([InlineKeyboardButton(text="← Grupo", callback_data="group:root")])
    return Screen("\n".join(lines), "links", InlineKeyboardMarkup(inline_keyboard=rows))


def render_expired_group_action() -> Screen:
    return Screen(
        "⏳ Ação Expirada\n\nEsta ação não está mais disponível. Atualize a tela para continuar.",
        "links",
        InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Atualizar", callback_data="group:root")],
                [InlineKeyboardButton(text="← Menu", callback_data="menu:back")],
            ]
        ),
    )
