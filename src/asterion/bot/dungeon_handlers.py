"""Callbacks de Masmorras (v1.0): lista, Solo/Grupo, progressão, abandono e combate."""

from dataclasses import replace
from uuid import UUID

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import CallbackQuery, Message

from asterion.application.dungeons import DungeonService, DungeonView
from asterion.application.groups import GroupError
from asterion.bot.combat_ui import DungeonCombatCallback, class_trial_action_ids
from asterion.bot.creation_handlers import present
from asterion.bot.dungeon_ui import (
    FAMILY_BY_KEY,
    render_dungeon_targets,
    render_dungeons,
    render_party_invite,
)
from asterion.domain.combat import action_target_ids
from asterion.domain.story_lair import is_lair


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

    @router.callback_query(F.data.startswith("dungeon:solo:"))
    async def solo(query: CallbackQuery):
        family = family_of(query.data)
        view = (
            await service.start_solo(query.from_user.id, family)
            if family
            else await resume_or_list(query.from_user.id)
        )
        await show(query, view)

    @router.callback_query(F.data.startswith("dungeon:group:"))
    async def prepare_group(query: CallbackQuery):
        # O lobby em grupo vem do Grupo (party): o Líder escolhe quem entra.
        family = family_of(query.data)
        view = (
            await service.party_roster(query.from_user.id, family)
            if family
            else await resume_or_list(query.from_user.id)
        )
        await show(query, view)

    @router.callback_query(F.data.startswith("dungeon:gc:"))
    async def create_party(query: CallbackQuery):
        # Sem Grupo: cria o Grupo aqui mesmo e abre a tela de Grupo da Masmorra.
        family = family_of(query.data)
        if family is None or groups is None:
            await show(query, await resume_or_list(query.from_user.id))
            return
        try:
            await groups.create_group(query.from_user.id)
        except GroupError as exc:
            if exc.code != "already_in_group":
                await query.answer("Não foi possível criar o Grupo agora.", show_alert=True)
                return
        await show(query, await service.party_roster(query.from_user.id, family))

    @router.callback_query(F.data.startswith("dungeon:gt:"))
    async def toggle_party_member(query: CallbackQuery):
        try:
            _, _, key, mask, index = (query.data or "").split(":")
            family = FAMILY_BY_KEY.get(key)
            mask, index = int(mask), int(index)
            if family is None or not 0 <= index < 4:
                raise ValueError("invalid party toggle")
            view = await service.party_roster(query.from_user.id, family, mask ^ (1 << index))
        except (ValueError, TypeError):
            view = await resume_or_list(query.from_user.id)
        await show(query, view)

    @router.callback_query(F.data.startswith("dungeon:gp:"))
    async def open_party_lobby(query: CallbackQuery):
        try:
            _, _, key, mask, revision = (query.data or "").split(":")
            family = FAMILY_BY_KEY.get(key)
            if family is None:
                raise ValueError("invalid party lobby")
            view = await service.open_party_lobby(
                query.from_user.id, family, int(mask), int(revision, 36)
            )
        except (ValueError, TypeError):
            view = await resume_or_list(query.from_user.id)
        await show(query, view)
        invited = view.invited if isinstance(view, DungeonView) else ()
        for _name, telegram_id, invite_id in invited:
            try:
                screen = render_party_invite(
                    view.dungeon_name,
                    view.character_name,
                    invite_id.hex,
                    kind="Grupo" if is_lair(view.family_id) else "Masmorra",
                )
                await query.bot.send_message(
                    telegram_id, screen.text, reply_markup=screen.keyboard
                )
            except TelegramAPIError:
                # O convite segue gravado; o integrante o encontra ao abrir a Masmorra.
                continue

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
            r"^dungeon:(d|enter|start|queue|ready|noop|crypt|galleries|fosso|sanctuary"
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
