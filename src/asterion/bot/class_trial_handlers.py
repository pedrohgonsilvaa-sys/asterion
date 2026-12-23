from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.class_trials import ClassTrialService
from asterion.bot.class_trial_ui import (
    ClassTrialPageCallback,
    arts_to_equip,
    render_arts_ready,
    render_class_trial_view,
    render_missing_arts,
    render_stage_won,
    render_trial_combat,
    render_trial_targets,
    required_art_status,
    trial_consumable_fields,
)
from asterion.bot.combat_ui import (
    ClassTrialActionCallback,
    CombatConsumableFlowCallback,
    class_trial_action_ids,
    class_trial_target_ids,
)
from asterion.bot.creation_handlers import present
from asterion.domain.consumables import ConsumableFamily
from asterion.domain.consumables import definition as consumable_definition


def class_trial_router(
    service: ClassTrialService, images: dict[str, str]
) -> Router:
    router = Router(name="class_trials")
    router.callback_query.filter(F.message.chat.type == "private")

    async def current_screen(actor: int):
        view = await service.resume(actor)
        if view is None:
            return None
        return view, await render_class_trial_view(service, actor, view)

    async def show_current(query: CallbackQuery, actor: int) -> None:
        current = await current_screen(actor)
        if current is None or not isinstance(query.message, Message):
            return
        _, screen = current
        await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("trial:"))
    async def page(query: CallbackQuery):
        try:
            callback = ClassTrialPageCallback.unpack(query.data or "")
        except (KeyError, TypeError, ValueError):
            await query.answer()
            await show_current(query, query.from_user.id)
            return

        if callback.action == "begin":
            view = await service.begin(query.from_user.id, callback.state_version)
        elif callback.action in {"start", "retry"}:
            view = await service.resume(query.from_user.id)
            version = callback.state_version
            if (
                view is not None
                and view.kind in {"ready", "between_attempts"}
                and view.state_version == version
            ):
                status = required_art_status(
                    view.character_class,
                    view.current_stage or 1,
                    await service.equipped_arts(query.from_user.id),
                )
                if not all(owned for owned, _ in status):
                    await query.answer()
                    if isinstance(query.message, Message):
                        screen = render_missing_arts(view)
                        await present(query.message, screen, images, edit=True)
                    return
                if view.context == "refuge":
                    view = await service.return_to_circle(query.from_user.id, version)
                    version = view.state_version
                view = await service.start_attempt(query.from_user.id, version)
        elif callback.action == "equip":
            view = await service.resume(query.from_user.id)
            if (
                view is not None
                and view.kind in {"ready", "between_attempts"}
                and view.state_version == callback.state_version
            ):
                equipped = await service.equipped_arts(query.from_user.id)
                wanted = arts_to_equip(view.character_class, equipped)
                refusal = await service.equip_trial_arts(query.from_user.id, wanted)
                if refusal is not None:
                    await query.answer(
                        "Essas Artes pedem a arma da sua Classe. Equipe a arma e tente de novo."
                        if refusal == "weapon_requirement"
                        else "Não consegui preparar as Artes. Ajuste-as em Personagem › Artes.",
                        show_alert=True,
                    )
                    return
                await query.answer()
                if isinstance(query.message, Message):
                    await present(query.message, render_arts_ready(view), images, edit=True)
                return
        elif callback.action == "circle":
            view = await service.return_to_circle(query.from_user.id, callback.state_version)
        elif callback.action == "resume":
            view = await service.resume(query.from_user.id)
            if view is not None and view.status == "ready" and view.context == "refuge":
                view = await service.return_to_circle(
                    query.from_user.id, callback.state_version
                )
        else:
            view = await service.resume(query.from_user.id)

        await query.answer()
        if view is not None and isinstance(query.message, Message):
            screen = await render_class_trial_view(service, query.from_user.id, view)
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("trialact:"))
    async def action(query: CallbackQuery):
        try:
            callback = ClassTrialActionCallback.unpack(query.data or "")
        except (KeyError, TypeError, ValueError):
            await query.answer()
            await show_current(query, query.from_user.id)
            return

        view = await service.resume(query.from_user.id)
        combat = (
            await service.combat(query.from_user.id, view.attempt_id)
            if view is not None
            and view.kind == "active"
            and view.attempt_id is not None
            else None
        )
        if (
            view is None
            or combat is None
            or view.attempt_id != callback.attempt_id
            or view.combat_version != callback.combat_version
            or combat.version != callback.combat_version
        ):
            await query.answer("A Provação foi atualizada.")
            if view is not None and isinstance(query.message, Message):
                screen = await render_class_trial_view(service, query.from_user.id, view)
                await present(query.message, screen, images, edit=True)
            return

        actions = class_trial_action_ids(combat)
        if not 0 <= callback.action_index < len(actions):
            await query.answer("A ação não está mais disponível.")
            if isinstance(query.message, Message):
                screen = await render_class_trial_view(service, query.from_user.id, view)
                await present(query.message, screen, images, edit=True)
            return

        action_id = actions[callback.action_index]
        target_ids = class_trial_target_ids(combat, action_id)
        if callback.target == "b":
            await query.answer()
            if isinstance(query.message, Message):
                screen = await render_class_trial_view(service, query.from_user.id, view)
                await present(query.message, screen, images, edit=True)
            return

        if callback.target == "s":
            if len(target_ids) > 1:
                await query.answer()
                if isinstance(query.message, Message):
                    await present(
                        query.message,
                        render_trial_targets(view, combat, callback.action_index),
                        images,
                        edit=True,
                    )
                return
            if len(target_ids) == 1:
                target_id = target_ids[0]
            else:
                await query.answer("Nenhum alvo válido.")
                if isinstance(query.message, Message):
                    screen = await render_class_trial_view(service, query.from_user.id, view)
                    await present(query.message, screen, images, edit=True)
                return
        elif callback.target == "x":
            if target_ids:
                await query.answer("Escolha um alvo válido.")
                if isinstance(query.message, Message):
                    await present(
                        query.message,
                        render_trial_targets(view, combat, callback.action_index),
                        images,
                        edit=True,
                    )
                return
            target_id = None
        elif callback.direct_target:
            try:
                target_index = callback.target_index
            except ValueError:
                target_index = None
            if (
                target_index is None
                or len(target_ids) != 1
                or target_index != 0
            ):
                await query.answer("A seleção de alvo foi atualizada.")
                if isinstance(query.message, Message):
                    screen = await render_class_trial_view(service, query.from_user.id, view)
                    await present(query.message, screen, images, edit=True)
                return
            target_id = target_ids[target_index]
        else:
            try:
                target_index = callback.target_index
            except ValueError:
                target_index = None
            if (
                target_index is None
                or target_index < 0
                or target_index >= len(target_ids)
            ):
                await query.answer("O alvo não está mais disponível.")
                if isinstance(query.message, Message):
                    screen = await render_class_trial_view(service, query.from_user.id, view)
                    await present(query.message, screen, images, edit=True)
                return
            if len(target_ids) <= 1:
                await query.answer("A seleção de alvo foi atualizada.")
                if isinstance(query.message, Message):
                    screen = await render_class_trial_view(service, query.from_user.id, view)
                    await present(query.message, screen, images, edit=True)
                return
            target_id = target_ids[target_index]

        updated = await service.action(
            query.from_user.id,
            callback.attempt_id,
            callback.combat_version,
            action_id,
            target_id=target_id,
        )
        await query.answer()
        if updated is not None and isinstance(query.message, Message):
            if updated.kind == "ready" and len(updated.completed_stages) > len(
                view.completed_stages
            ):
                screen = render_stage_won(updated)
            else:
                screen = await render_class_trial_view(service, query.from_user.id, updated)
            await present(query.message, screen, images, edit=True)

    async def trial_consumable(query: CallbackQuery):
        """Só os botões de Consumível da luta de Provação em andamento."""
        try:
            data = CombatConsumableFlowCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, TypeError, ValueError):
            return False
        view = await service.resume(query.from_user.id)
        if view is None or view.kind != "active" or view.attempt_id != activity_id:
            return False
        return {"trial_view": view, "data": data}

    @router.callback_query(F.data.startswith("cf:"), trial_consumable)
    async def consumable(query: CallbackQuery, trial_view, data):
        actor = query.from_user.id
        view = trial_view
        combat = await service.combat(actor, view.attempt_id)
        if combat is None or not isinstance(query.message, Message):
            await query.answer()
            return
        fields = await trial_consumable_fields(service, actor, combat)
        choice = None
        if data.state_version != combat.version:
            await query.answer("A Provação foi atualizada.")
        else:
            options = tuple(
                option
                for option in fields["consumable_options"]
                if option.item_id == data.item_id
            )
            item = consumable_definition(data.item_id or "")
            targets = tuple(dict.fromkeys(option.target_id for option in options))
            step = data.step
            if step == "o":
                page = data.effect_id
                fields["consumable_screen"] = "items"
                fields["consumable_page"] = int(page) if page and page.isdecimal() else 0
            elif step in {"i", "t"} and item is not None and options:
                if (
                    step == "i"
                    and item.family == ConsumableFamily.DISPELLER
                    and len(targets) > 1
                ):
                    fields["consumable_screen"] = "targets"
                    fields["selected_consumable_id"] = item.id
                else:
                    target = data.target_id if step == "t" else targets[0]
                    selected = tuple(option for option in options if option.target_id == target)
                    if len(selected) == 1:
                        choice = selected[0]
                    elif selected:
                        fields["consumable_screen"] = "effects"
                        fields["selected_consumable_id"] = item.id
                        fields["selected_target_id"] = target
                        fields["selection_parent"] = "targets" if step == "t" else "items"
            elif step == "e":
                choice = next(
                    (
                        option
                        for option in options
                        if option.target_id == data.target_id
                        and option.effect_id == data.effect_id
                    ),
                    None,
                )
            elif step == "b" and data.parent_screen in {"items", "targets"}:
                fields["consumable_screen"] = data.parent_screen
                fields["selected_consumable_id"] = data.item_id
            await query.answer()
        if choice is None:
            screen = render_trial_combat(view, combat, fields)
        else:
            updated = await service.action(
                actor,
                view.attempt_id,
                combat.version,
                "consumable",
                consumable=(choice.item_id, choice.target_id, choice.effect_id),
            )
            if updated is None:
                return
            if updated.kind == "ready" and len(updated.completed_stages) > len(
                view.completed_stages
            ):
                screen = render_stage_won(updated)
            else:
                screen = await render_class_trial_view(service, actor, updated)
        await present(query.message, screen, images, edit=True)

    return router
