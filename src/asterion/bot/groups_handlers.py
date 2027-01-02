"""Telegram adapters for Grupo and persistent invitations (independente de Vínculos)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from secrets import token_hex
from uuid import UUID

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import CallbackQuery, Message

from asterion.application.groups import GroupError, GroupService
from asterion.application.oaths import OathError
from asterion.application.social import SocialError
from asterion.bot.creation_handlers import _screen_media, present
from asterion.bot.creation_ui import Screen
from asterion.bot.group_pull import GroupStarter
from asterion.bot.groups_ui import (
    answer_keyboard,
    lfg_keyboard,
    lfg_post_text,
    render_call_empty,
    render_expired_group_action,
    render_group,
    render_group_pick,
    render_invites,
    revision36,
)
from asterion.bot.invite_notices import send_answer_notice
from asterion.bot.oath_ui import error_text as oath_error_text
from asterion.bot.social_ui import error_text as social_error_text

# Tópico de grupos da comunidade; a configuração do servidor tem prioridade.
GROUP_CHAT_ID = -1003918371529
GROUP_TOPIC_ID = 1260
LFG_PREFIX = "lfg_"
# Quanto tempo o botão do pedido vale, e o intervalo entre dois pedidos do mesmo jogador.
LFG_TTL = timedelta(hours=1)
LFG_COOLDOWN = timedelta(minutes=10)


def _parse_revision(value: str) -> int:
    if not value or any(char not in "0123456789abcdefghijklmnopqrstuvwxyz" for char in value):
        raise ValueError("invalid revision")
    return int(value, 36)


def groups_router(
    service: GroupService,
    images: dict[str, str],
    road=None,
    oaths=None,
    chronicle=None,
    social=None,
    starter: GroupStarter | None = None,
    community_chat_id: int | None = None,
    group_topic_id: int | None = None,
) -> Router:
    router = Router(name="groups")
    starter = starter or GroupStarter(
        service, images, road=road, oaths=oaths, chronicle=chronicle
    )
    router.message.filter(F.chat.type == "private")
    router.callback_query.filter(F.message.chat.type == "private")
    finder = community_chat_id is not None and group_topic_id is not None
    # Em memória: reiniciar o bot só encerra os pedidos já publicados.
    requests: dict[str, tuple[UUID, datetime]] = {}
    last_request: dict[int, datetime] = {}

    async def show_group(target: Message | CallbackQuery) -> None:
        group = await service.group(target.from_user.id)
        friends = None
        if social is not None and group is not None and not group.is_leader:
            friends = await social.friend_ids(target.from_user.id)
        message = target if isinstance(target, Message) else target.message
        if isinstance(message, Message):
            await present(
                message,
                render_group(group, friends, finder=finder),
                images,
                edit=isinstance(target, CallbackQuery),
            )

    async def show_inbox(target: Message | CallbackQuery) -> None:
        invites = await service.incoming_invites(target.from_user.id)
        message = target if isinstance(target, Message) else target.message
        if isinstance(message, Message):
            await present(
                message,
                render_invites(invites),
                images,
                edit=isinstance(target, CallbackQuery),
            )

    async def stale(query: CallbackQuery) -> None:
        await query.answer("Ação expirada. Atualizei a tela.", show_alert=True)
        if isinstance(query.message, Message):
            await present(query.message, render_expired_group_action(), images, edit=True)

    @router.message(Command("grupo"))
    async def group_command(message: Message) -> None:
        if message.from_user is None:
            return
        parts = (message.text or "").split(maxsplit=2)
        if len(parts) < 2 or parts[1].casefold() != "convidar":
            await show_group(message)
            return
        if len(parts) != 3:
            await message.answer("Use /grupo convidar Nome do personagem.")
            return
        group = await service.open_group(message.from_user.id)
        try:
            invite = await service.invite(
                message.from_user.id,
                parts[2],
                expected_group_revision=group.revision,
            )
        except GroupError as exc:
            await message.answer(_error_text(exc.code))
            return
        await message.answer(f"Convite enviado a {invite.invitee_name}. Ele expira em 10 minutos.")
        await notify_group_invite(message.bot, invite)

    @router.callback_query(F.data == "group:pick")
    async def group_pick(query: CallbackQuery) -> None:
        await query.answer()
        if social is None or not isinstance(query.message, Message):
            return
        friends = await social.friends(query.from_user.id, 0)
        recents = await social.recents(query.from_user.id, 0)
        group = await service.group(query.from_user.id)
        open_seat = group is None or (group.is_leader and len(group.members) < 4)
        await present(
            query.message,
            render_group_pick(friends, recents, finder=finder and open_seat),
            images,
            edit=True,
        )

    @router.callback_query(F.data == "group:lfg")
    async def group_lfg(query: CallbackQuery) -> None:
        if not finder or not isinstance(query.message, Message):
            await query.answer()
            return
        actor, now = query.from_user.id, datetime.now(UTC)
        if now - last_request.get(actor, now - LFG_COOLDOWN) < LFG_COOLDOWN:
            await query.answer("Você já chamou há pouco. Espere alguns minutos.", show_alert=True)
            return
        try:
            group = await service.open_group(actor)
        except GroupError as exc:
            await query.answer(_error_text(exc.code), show_alert=True)
            return
        if not group.is_leader or len(group.members) >= 4:
            code = "group_full" if group.is_leader else "leader_only"
            await query.answer(_error_text(code), show_alert=True)
            return
        token = token_hex(8)
        me = await query.bot.me()
        text = lfg_post_text(group)
        keyboard = lfg_keyboard(f"https://t.me/{me.username}?start={LFG_PREFIX}{token}")
        # O retrato é o do líder, com a aparência e a moldura dele.
        portrait = Screen(text, "character", keyboard, "HTML", portrait_owner=actor)
        media, _, _ = await _screen_media(portrait, images, query.message.chat)
        # Registrado antes do envio: o botão já pode ser tocado quando a mensagem chega.
        requests[token] = (group.leader_character_id, now + LFG_TTL)
        last_request[actor] = now
        options = {"reply_markup": keyboard, "parse_mode": "HTML",
                   "message_thread_id": group_topic_id}
        try:
            if media:
                await query.bot.send_photo(community_chat_id, media, caption=text, **options)
            else:
                await query.bot.send_message(community_chat_id, text, **options)
        except TelegramAPIError:
            del requests[token], last_request[actor]
            await query.answer("Não consegui publicar o pedido. Tente depois.", show_alert=True)
            return
        await query.answer("📣 Pedido publicado no tópico de grupos.")

    @router.message(CommandStart(deep_link=True, magic=F.args.startswith(LFG_PREFIX)))
    async def group_lfg_join(message: Message, command: CommandObject) -> None:
        if message.from_user is None or command.args is None:
            return
        entry = requests.get(command.args.removeprefix(LFG_PREFIX))
        if entry is None or entry[1] <= datetime.now(UTC):
            await message.answer(_error_text("group_closed"))
            return
        try:
            invite = await service.join_open(message.from_user.id, entry[0])
        except GroupError as exc:
            await message.answer(_error_text(exc.code))
            return
        parties = await service.invite_parties(invite.invite_id)
        if parties is not None:
            await notify_group_answer(message.bot, parties, accepted=True)
        await show_group(message)

    @router.callback_query(F.data == "group:root")
    async def group_root(query: CallbackQuery) -> None:
        await query.answer()
        await show_group(query)

    @router.callback_query(F.data == "group:create")
    async def group_create(query: CallbackQuery) -> None:
        try:
            await service.create_group(query.from_user.id)
        except GroupError as exc:
            if exc.code != "already_in_group":
                await query.answer(_error_text(exc.code), show_alert=True)
                return
        await query.answer()
        await show_group(query)

    @router.callback_query(F.data == "group:inbox")
    async def group_inbox(query: CallbackQuery) -> None:
        await query.answer()
        await show_inbox(query)

    @router.callback_query(F.data.startswith("group:invite:"))
    async def group_invite_response(query: CallbackQuery) -> None:
        parts = (query.data or "").split(":")
        try:
            if len(parts) != 5 or parts[2] not in {"a", "d"}:
                raise ValueError("invalid callback")
            invite_id = UUID(hex=parts[3])
            expected_revision = _parse_revision(parts[4])
            group = await service.respond_invite(
                query.from_user.id,
                invite_id,
                expected_revision=expected_revision,
                accept=parts[2] == "a",
            )
        except (ValueError, GroupError) as exc:
            if isinstance(exc, GroupError) and exc.code not in {"stale", "invite_expired"}:
                await query.answer(_error_text(exc.code), show_alert=True)
                return
            await stale(query)
            return
        accepted = parts[2] == "a"
        parties = await service.invite_parties(invite_id)
        await query.answer("Convite aceito." if accepted else "Convite recusado.")
        # Só avisa o convidador quando a resposta valeu (convite expirado não conta).
        if parties is not None and parties.status == ("accepted" if accepted else "declined"):
            await notify_group_answer(query.bot, parties, accepted=accepted)
        if accepted and group is not None:
            await show_group(query)
        else:
            await show_inbox(query)

    @router.callback_query(F.data.startswith("group:leave:"))
    async def group_leave(query: CallbackQuery) -> None:
        try:
            parts = (query.data or "").split(":")
            if len(parts) != 3:
                raise ValueError("invalid callback")
            await service.leave(
                query.from_user.id,
                expected_group_revision=_parse_revision(parts[2]),
            )
        except (ValueError, GroupError) as exc:
            if isinstance(exc, GroupError) and exc.code not in {"stale", "not_in_group"}:
                await query.answer(_error_text(exc.code), show_alert=True)
                return
            await stale(query)
            return
        await query.answer("Você saiu do grupo.")
        await show_group(query)

    @router.callback_query(F.data.startswith("group:kick:"))
    async def group_kick(query: CallbackQuery) -> None:
        try:
            parts = (query.data or "").split(":")
            if len(parts) != 4:
                raise ValueError("invalid callback")
            await service.kick(
                query.from_user.id,
                UUID(hex=parts[2]),
                expected_group_revision=_parse_revision(parts[3]),
            )
        except (ValueError, GroupError) as exc:
            if isinstance(exc, GroupError) and exc.code not in {"stale", "not_group_member"}:
                await query.answer(_error_text(exc.code), show_alert=True)
                return
            await stale(query)
            return
        await query.answer("Integrante removido.")
        if isinstance(query.message, Message):
            await show_group(query)

    @router.callback_query(F.data.in_({"group:follow:on", "group:follow:off"}))
    async def group_follow(query: CallbackQuery) -> None:
        enabled = query.data == "group:follow:on"
        try:
            await service.set_follow_leader(query.from_user.id, enabled)
        except GroupError as exc:
            await query.answer(_error_text(exc.code), show_alert=True)
            return
        await query.answer(
            "Você segue o líder." if enabled else "Você parou de seguir o líder."
        )
        await show_group(query)

    @router.callback_query(F.data.startswith("group:lead:"))
    async def group_transfer(query: CallbackQuery) -> None:
        try:
            parts = (query.data or "").split(":")
            if len(parts) != 4:
                raise ValueError("invalid callback")
            await service.transfer_leadership(
                query.from_user.id,
                UUID(hex=parts[2]),
                expected_group_revision=_parse_revision(parts[3]),
            )
        except (ValueError, GroupError) as exc:
            if isinstance(exc, GroupError) and exc.code not in {"stale", "not_group_member"}:
                await query.answer(_error_text(exc.code), show_alert=True)
                return
            await stale(query)
            return
        await query.answer("Liderança transferida.")
        if isinstance(query.message, Message):
            await show_group(query)

    @router.callback_query(F.data.regexp(r"^group:(friend|unfriend):[0-9a-f]{32}$"))
    async def group_friend(query: CallbackQuery) -> None:
        """🤝 pede amizade e 💔 desfaz, sem sair da tela do Grupo."""
        if social is None:
            await query.answer()
            return
        _, action, key = (query.data or "").split(":")
        try:
            if action == "friend":
                await social.send_request(query.from_user.id, UUID(hex=key))
            else:
                await social.remove_friend(query.from_user.id, UUID(hex=key))
        except SocialError as exc:
            await query.answer(social_error_text(exc.code), show_alert=True)
            return
        await query.answer("Pedido enviado." if action == "friend" else "Amizade desfeita.")
        await show_group(query)

    @router.callback_query(F.data == "group:dismiss")
    async def dismiss(query: CallbackQuery) -> None:
        """❌ Recusar de um convite sem prazo (Flagelo e Ruptura do Véu): só some."""
        await query.answer("Você recusou.")
        await delete_notice(query)

    @router.callback_query(F.data == "group:oath:p")
    async def oath_call(query: CallbackQuery) -> None:
        if oaths is None:
            await query.answer("Juramento indisponível.", show_alert=True)
            return
        try:
            launch = await starter.oath(query)
        except OathError as exc:
            await query.answer(oath_error_text(exc.code), show_alert=True)
            return
        except GroupError as exc:
            await query.answer(_error_text(exc.code), show_alert=True)
            return
        if not launch.is_leader:
            await query.answer("Só o líder do grupo inicia com o grupo.", show_alert=True)
            return
        await query.answer()
        if not launch.handled and isinstance(query.message, Message):
            await present(
                query.message,
                render_call_empty(
                    "Ninguém do grupo pode entrar agora.", "oath:solo", launch.notes
                ),
                images,
                edit=True,
            )

    async def delete_notice(query: CallbackQuery) -> None:
        if isinstance(query.message, Message):
            try:
                await query.message.delete()
            except TelegramAPIError:
                return

    @router.callback_query(F.data.regexp(r"^group:proposal:(yes|no):[0-9a-f]{32}:[0-9a-z]+$"))
    async def call_answer(query: CallbackQuery) -> None:
        """Resposta à chamada do Líder. O aviso some; a luta chega numa mensagem nova."""
        _, _, answer, token, _revision = (query.data or "").split(":")
        try:
            text = await starter.answer(query, UUID(hex=token), answer == "yes")
        except GroupError:
            text = "Essa chamada já terminou."
        await query.answer(text)
        await delete_notice(query)

    @router.callback_query(F.data.regexp(r"^group:(go|stop):[0-9a-f]{32}$"))
    async def call_control(query: CallbackQuery) -> None:
        """⚔️ Começar Agora e ❌ Cancelar, na tela de espera do Líder."""
        _, action, token = (query.data or "").split(":")
        try:
            if action == "stop":
                await query.answer()
                await starter.cancel(query, UUID(hex=token))
                return
            if not await starter.start_now(query, UUID(hex=token)):
                await stale(query)
                return
            await query.answer()
        except GroupError:
            await stale(query)

    @router.callback_query(F.data.startswith(("group:hunt:", "group:proposal:")))
    async def retired(query: CallbackQuery) -> None:
        """Botões de telas antigas (escolha da Caçada e Iniciar): voltam ao Grupo."""
        await query.answer()
        await show_group(query)

    return router


def _error_text(code: str) -> str:
    messages = {
        "character_missing": "Personagem indisponível.",
        "group_closed": "Esse pedido de grupo não está mais aberto.",
        "not_in_group": "Você não está em um Grupo.",
        "already_in_group": "Este personagem já está em um Grupo.",
        "group_full": "O Grupo já tem quatro integrantes.",
        "leader_only": "Somente o Líder pode fazer isso.",
        "character_not_found": "Não encontrei esse personagem neste servidor.",
        "cannot_invite_self": "Você não pode convidar o próprio personagem.",
        "invite_refused": "Esse personagem não pode receber o convite.",
        "invite_pending": "Já existe um convite pendente para esse personagem.",
        "invite_expired": "Esse convite expirou ou já foi respondido.",
        "wrong_server": "Esse convite pertence a outro servidor.",
        "activity_in_progress": (
            "A ação está bloqueada enquanto você participa de uma atividade compartilhada."
        ),
        "not_group_member": "Esse personagem não está no seu Grupo.",
        "cannot_kick_self": "Use Sair do Grupo para remover a si mesmo.",
        "participant_busy": "Um dos integrantes já está preparando outra atividade.",
        "proposer_ineligible": "Você não está elegível para propor essa atividade.",
        "roster_not_group_subset": "O roster precisa conter integrantes deste Grupo.",
        "roster_size_invalid": "O roster precisa ter de um a quatro personagens.",
        "journey_reference_not_member": "A referência da Jornada precisa pertencer ao Grupo.",
        "participant_ineligible": "Você não está elegível para confirmar essa atividade.",
        "hunt_unavailable": "Caçada indisponível neste Local ou momento.",
        "hunt_context_changed": "O Local ou a disponibilidade mudou. Atualize a tela.",
        "group_roster_size_invalid": "O roster da Caçada precisa ter de dois a quatro personagens.",
        "empty_eligible_roster": "Nenhum integrante está elegível para esta atividade.",
        "proposer_not_in_roster": "Seu personagem precisa participar do roster.",
        "eligibility_changed": "A elegibilidade mudou. Prepare uma nova confirmação.",
        "confirmation_expired": "A confirmação da atividade expirou.",
    }
    return messages.get(code, "Não foi possível concluir essa ação.")


async def notify_group_invite(bot, invite) -> None:
    """Avisa o convidado, com Aceitar e Recusar; o convite continua em Grupo → Convites."""
    revision = revision36(invite.revision)
    token = f"{invite.invite_id.hex}:{revision}"
    keyboard = answer_keyboard(f"group:invite:a:{token}", f"group:invite:d:{token}")
    try:
        await bot.send_message(
            invite.invitee_telegram_id,
            f"👥 {invite.inviter_name} convidou você para o grupo. "
            "Responda em até 10 minutos.",
            reply_markup=keyboard,
        )
    except TelegramAPIError:
        return


async def notify_group_answer(bot, parties, *, accepted: bool) -> None:
    """Aviso rápido ao convidador: quem respondeu; some sozinho depois de alguns segundos."""
    verb = "aceitou" if accepted else "recusou"
    icon = "✅" if accepted else "❌"
    await send_answer_notice(
        bot,
        parties.inviter_telegram_id,
        f"{icon} {parties.invitee_name} {verb} seu convite para o grupo.",
    )


def group_error_text(code: str) -> str:
    return _error_text(code)
