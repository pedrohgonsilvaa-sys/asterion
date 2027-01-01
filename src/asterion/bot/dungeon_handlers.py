"""Callbacks de Masmorras (v1.0): lista, Solo/Grupo, progressão, abandono e combate."""

from contextlib import suppress
from dataclasses import replace
from uuid import UUID

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, Message

from asterion.application.dungeons import DungeonService, DungeonView
from asterion.bot.combat_ui import DungeonCombatCallback, class_trial_action_ids
from asterion.bot.creation_handlers import present
from asterion.bot.dungeon_ui import (
    FAMILY_BY_KEY,
    PARTY_BLOCK_TEXT,
    family_key,
    render_dungeon_targets,
    render_dungeons,
    render_party_invite,
)
from asterion.bot.group_pull import left_out, private_message, send_summary
from asterion.bot.groups_ui import render_call_empty
from asterion.domain.combat import action_target_ids


def dungeon_router(service: DungeonService, images: dict[str, str], groups=None) -> Router:
    router = Router(name="dungeons")
    router.callback_query.filter(F.message.chat.type == "private")
    router.message.filter(F.chat.type == "private")

    async def show(query: CallbackQuery, view):
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_dungeons(view), images, edit=True)

    async def resume_or_list(actor: int):
        """Callback antigo ou inválido: retoma o estado; nunca cria run nem reembolsa."""
        view = await service.resume(actor)
        return view if view is not None else await service.known(actor)

    def family_of(data: str | None) -> str | None:
        pieces = (data or "").split(":")
        return FAMILY_BY_KEY.get(pieces[2]) if len(pieces) == 3 else None

    def run_args(data: str | None) -> tuple[UUID, int]:
        _, _, run_id, version = (data or "").split(":")
        return UUID(hex=run_id), int(version)

    @router.callback_query(F.data == "dungeon:known")
    async def known(query: CallbackQuery):
        await show(query, await service.known(query.from_user.id))

    @router.callback_query(F.data.startswith("dungeon:m:"))
    async def detail(query: CallbackQuery):
        family = family_of(query.data)
        view = (
            await service.detail(query.from_user.id, family)
            if family
            else await resume_or_list(query.from_user.id)
        )
        await show(query, view)

    @router.callback_query(F.data.startswith("dungeon:key:"))
    async def buy_key(query: CallbackQuery):
        family = family_of(query.data)
        view = (
            await service.buy_key(query.from_user.id, family)
            if family
            else await resume_or_list(query.from_user.id)
        )
        await show(query, view)

    @router.callback_query(F.data.startswith("dungeon:solo:"))
    async def solo(query: CallbackQuery):
        family = family_of(query.data)
        view = (
            await service.start_solo(query.from_user.id, family)
            if family
            else await resume_or_list(query.from_user.id)
        )
        await show(query, view)

    # Lobby -> tela de espera do Líder, para virar a luta quando todos responderem.
    leader_screens: dict[UUID, Message] = {}

    async def enter_together(bot, actor: int, lobby_id: UUID) -> bool:
        """Confirma todos os que estão no lobby; sem convite aberto, a Masmorra começa.

        Quem está no lobby já consentiu: segue o Líder ou aceitou o convite. Só confirma
        integrantes do Grupo; quem entrou por /dungeon_invite confirma por conta própria.
        """
        group = await groups.group(actor)
        if group is None:
            return False
        contacts = await groups.contacts([member.character_id for member in group.members])
        leader = contacts.get(group.leader_character_id)
        inside, started = [], False
        for telegram_id in contacts.values():
            view = await service.resume(telegram_id)
            if view is None or view.kind != "lobby" or view.lobby_id != lobby_id:
                continue
            inside.append(telegram_id)
            view = await service.confirm_entry(telegram_id, lobby_id, view.lobby_version)
            started = view is not None and view.run_id is not None
        if not started:
            waiting = leader_screens.get(lobby_id)
            if waiting is not None and leader is not None:
                view = await service.resume(leader)
                if view is not None:
                    with suppress(TelegramAPIError):
                        await present(waiting, render_dungeons(view), images, edit=True)
            return False
        waiting = leader_screens.pop(lobby_id, None)
        lines = []
        names = {contacts.get(m.character_id): m for m in group.members}
        for telegram_id in inside:
            view = await service.resume(telegram_id)
            if view is None:
                continue
            mine = waiting if telegram_id == leader else None
            member = names[telegram_id]
            name = f"[{member.guild_tag}] {member.name}" if member.guild_tag else member.name
            try:
                await present(
                    mine or private_message(bot, telegram_id),
                    render_dungeons(view),
                    images,
                    edit=mine is not None,
                )
                delivered = f"✅ {name} entrou com você."
            except TelegramAPIError:
                delivered = f"⚠️ {name} entrou, mas o Telegram não entregou a luta."
            if telegram_id != leader:
                lines.append(delivered)
        if leader is not None:
            await send_summary(bot, leader, lines)
        return True

    @router.callback_query(F.data.startswith("dungeon:group:"))
    async def call_group(query: CallbackQuery):
        """👥 Grupo: o Líder entra e puxa os demais (pedido do autor 2026-12-23)."""
        family = family_of(query.data)
        actor = query.from_user.id
        view = (
            await service.party_roster(actor, family) if family else await resume_or_list(actor)
        )
        if view is None or view.kind != "party_roster" or not view.lobby_leader or groups is None:
            await show(query, view)
            return
        group = await groups.group(actor)
        targets = await groups.pull_targets(actor)
        status = {target.character_id: target for target in targets}
        mask, notes = 0, left_out(targets)
        for index, (member, row) in enumerate(
            zip(group.members if group else (), view.roster, strict=False)
        ):
            target = status.get(member.character_id)
            if member.is_leader:
                mask |= 1 << index
            elif target is not None and target.status in {"pull", "invite"}:
                if row[2]:
                    notes.append(f"⛔ {target.name} {PARTY_BLOCK_TEXT.get(row[2], row[2])}.")
                else:
                    mask |= 1 << index
        if mask.bit_count() < 2:
            # Ninguém pode entrar (ausente e caído também contam como bloqueados); o motivo
            # de cada um vai no aviso, e a tela oferece ir sozinho.
            roster = tuple(
                (name, level, blocker if leads else blocker or "eligibility", leads)
                for name, level, blocker, leads in view.roster
            )
            await show(query, replace(view, roster=roster))
            await send_summary(query.bot, actor, notes)
            return
        lobby = await service.open_party_lobby(actor, family, mask, view.roster_revision)
        await show(query, lobby)
        if not isinstance(lobby, DungeonView) or lobby.kind != "lobby":
            return
        if isinstance(query.message, Message):
            leader_screens[lobby.lobby_id] = query.message
        follows = {t.telegram_id for t in targets if t.status == "pull"}
        leader_name = targets[0].leader_name
        for name, telegram_id, invite_id in lobby.invited:
            if telegram_id in follows:
                joined = await service.respond_invite(telegram_id, invite_id, accept=True)
                if joined is None or joined.kind != "lobby":
                    notes.append(f"⛔ {name} não pode entrar agora.")
                continue
            screen = render_party_invite(
                family, lobby.dungeon_name, leader_name, invite_id.hex
            )
            # Se o aviso falhar, o convite segue gravado e aparece ao abrir a Masmorra.
            with suppress(TelegramAPIError):
                await query.bot.send_message(
                    telegram_id, screen.text, reply_markup=screen.keyboard
                )
        await send_summary(query.bot, actor, notes)
        await enter_together(query.bot, actor, lobby.lobby_id)

    @router.callback_query(F.data.regexp(r"^dungeon:now:[0-9a-f]{32}$"))
    async def start_now(query: CallbackQuery):
        """⚔️ Começar Agora: entra com quem já aceitou."""
        lobby_id = UUID(hex=(query.data or "").rsplit(":", 1)[1])
        actor = query.from_user.id
        if groups is None or not await service.close_pending_invites(actor, lobby_id):
            await show(query, await resume_or_list(actor))
            return
        if isinstance(query.message, Message):
            leader_screens[lobby_id] = query.message
        await query.answer()
        if await enter_together(query.bot, actor, lobby_id):
            return
        view = await service.resume(actor)
        if view is not None and view.kind == "lobby" and len(view.party_members) < 2:
            # Ninguém aceitou: o lobby fecha e o Líder decide se vai sozinho.
            await service.leave_lobby(actor, lobby_id, view.lobby_version)
            leader_screens.pop(lobby_id, None)
            if isinstance(query.message, Message):
                key = family_key(view.family_id)
                await present(
                    query.message,
                    render_call_empty(
                        "Ninguém do grupo entrou desta vez.", f"dungeon:solo:{key}"
                    ),
                    images,
                    edit=True,
                )

    @router.callback_query(F.data.startswith("dungeon:conf:"))
    async def confirm_entry(query: CallbackQuery):
        try:
            view = await service.confirm_entry(query.from_user.id, *run_args(query.data))
        except (ValueError, TypeError, IndexError):
            view = await resume_or_list(query.from_user.id)
        await show(query, view)

    @router.callback_query(F.data.startswith("dungeon:inv:"))
    async def respond_invite(query: CallbackQuery):
        try:
            _, _, invite_id, answer = (query.data or "").split(":")
            view = await service.respond_invite(
                query.from_user.id, UUID(hex=invite_id), accept=answer == "y"
            )
        except (ValueError, TypeError, IndexError):
            view = await resume_or_list(query.from_user.id)
        await show(query, view)
        if (
            groups is not None
            and view is not None
            and view.lobby_id is not None
            and view.kind in {"lobby", "invite_declined"}
        ):
            # Resposta dada: se era a última, todos entram.
            await enter_together(query.bot, query.from_user.id, view.lobby_id)

    @router.callback_query(F.data.startswith("dungeon:cancel:"))
    async def leave_lobby(query: CallbackQuery):
        try:
            view = await service.leave_lobby(query.from_user.id, *run_args(query.data))
        except (ValueError, TypeError, IndexError):
            view = await resume_or_list(query.from_user.id)
        await show(query, view)

    @router.message(F.text.startswith("/dungeon_invite"))
    async def invite_by_character_name(message: Message):
        parts = (message.text or "").split(maxsplit=1)
        if len(parts) != 2 or not parts[1].strip():
            await message.answer("Use: /dungeon_invite Nome exato do personagem")
            return
        view = await service.invite_active_lobby_by_name(
            message.from_user.id, parts[1].strip()
        )
        await present(message, render_dungeons(view), images)

    async def run_step(query: CallbackQuery, step):
        try:
            view = await step(query.from_user.id, *run_args(query.data))
        except (ValueError, TypeError, IndexError):
            view = await resume_or_list(query.from_user.id)
        await show(query, view)

    @router.callback_query(F.data.startswith("dungeon:e:"))
    async def advance(query: CallbackQuery):
        await run_step(query, service.begin_encounter)

    @router.callback_query(F.data.startswith("dungeon:b:"))
    async def brazier(query: CallbackQuery):
        await run_step(query, service.activate_brazier)

    @router.callback_query(F.data.startswith("dungeon:p:"))
    async def pass_brazier(query: CallbackQuery):
        await run_step(query, service.pass_brazier)

    @router.callback_query(F.data.startswith("dungeon:r:"))
    async def retry(query: CallbackQuery):
        await run_step(query, service.retry)

    @router.callback_query(F.data.startswith("dungeon:confirm:"))
    async def confirm_abandon(query: CallbackQuery):
        view = await resume_or_list(query.from_user.id)
        try:
            run_id, version = run_args(query.data)
        except (ValueError, TypeError, IndexError):
            run_id, version = None, None
        if (
            view is not None
            and view.run_id == run_id
            and view.state_version == version
            and view.member_status == "active"
            and view.kind in {"ready", "brazier", "retry", "combat"}
        ):
            view = replace(view, kind="confirm_abandon")
        await show(query, view)

    @router.callback_query(F.data.startswith("dungeon:a:"))
    async def abandon(query: CallbackQuery):
        try:
            view = await service.abandon(query.from_user.id, *run_args(query.data))
        except (ValueError, TypeError, IndexError):
            view = await resume_or_list(query.from_user.id)
        if view is not None and view.kind in {"left", "failed"}:
            # Abandono voluntário: tela "Masmorra Abandonada" (a derrota não passa aqui).
            view = replace(view, kind="abandoned", reason=view.kind)
        await show(query, view)

    @router.callback_query(F.data.startswith("dungeon:back:"))
    async def back(query: CallbackQuery):
        await show(query, await resume_or_list(query.from_user.id))

    # Callbacks anteriores à v1.0 (dificuldade, Pareamento, "Confirmar Grupo", telas
    # individuais antigas): só retomam o estado atual.
    @router.callback_query(
        F.data.regexp(
            r"^dungeon:(gc|gt|gp|d|enter|start|queue|ready|noop|crypt|galleries|fosso|sanctuary"
            r"|nareth-galleries|nareth-observatory|varzeas-infirmary|varzeas-cistern"
            r"|altos-pedreira|altos-bastilha|confins-arquivo|confins-contradicoes)(:|$)"
        )
    )
    async def legacy(query: CallbackQuery):
        await show(query, await resume_or_list(query.from_user.id))

    @router.callback_query(F.data.startswith("df:"))
    async def fight(query: CallbackQuery):
        try:
            data = DungeonCombatCallback.unpack(query.data or "")
            view = await service.resume(query.from_user.id)
            if (
                view is None
                or view.kind != "combat"
                or view.run_id is None
                or view.activity_id is None
                or view.run_id.hex[:16] != data.run
                or view.activity_id != data.activity_id
                or view.combat.version != data.combat_version
            ):
                pass
            elif data.target == "b":
                pass
            else:
                actor_key = view.combat_actor_key
                actions = class_trial_action_ids(view.combat, actor_key=actor_key)
                if not 0 <= data.action_index < len(actions):
                    view = await service.resume(query.from_user.id)
                else:
                    action_id = actions[data.action_index]
                    from asterion.domain.combat import player_actions_for

                    definition = player_actions_for(view.combat, actor_key).get(action_id)
                    targets = (
                        ()
                        if definition is None
                        or definition.target_mode in {"self", "all_opponents", "all_allies"}
                        else action_target_ids(
                            view.combat, action_id, actor_key=actor_key or "player"
                        )
                    )
                    if data.target == "s":
                        if len(targets) > 1 and isinstance(query.message, Message):
                            await query.answer()
                            await present(
                                query.message,
                                render_dungeon_targets(view, data.action_index),
                                images,
                                edit=True,
                            )
                            return
                        view = await service.resume(query.from_user.id)
                    elif data.target == "x":
                        view = (
                            await service.action(
                                query.from_user.id,
                                view.run_id,
                                view.activity_id,
                                data.combat_version,
                                action_id,
                            )
                            if not targets
                            else await service.resume(query.from_user.id)
                        )
                    elif data.target.startswith("d"):
                        target_index = data.target_index
                        if target_index is None or not 0 <= target_index < len(targets):
                            view = await service.resume(query.from_user.id)
                        else:
                            view = await service.action(
                                query.from_user.id,
                                view.run_id,
                                view.activity_id,
                                data.combat_version,
                                action_id,
                                targets[target_index],
                            )
                    else:
                        view = await service.resume(query.from_user.id)
        except (KeyError, ValueError, TypeError, IndexError):
            view = await service.resume(query.from_user.id)
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_dungeons(view), images, edit=True)

    return router
