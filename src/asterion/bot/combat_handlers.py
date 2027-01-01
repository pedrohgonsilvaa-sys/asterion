"""Intent-only aiogram adapter for authoritative Foreground combat."""

from dataclasses import replace

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.chronicle_encounters import ChronicleEncounterService
from asterion.application.dungeons import DungeonService
from asterion.application.expedition_views import (
    ExpeditionHubView,
    ExpeditionResultView,
    ExpeditionRoomView,
)
from asterion.application.expeditions import ExpeditionService
from asterion.application.oaths import (
    OathAttemptResultView,
    OathCycleResultView,
    OathHubView,
    OathService,
)
from asterion.application.prologue import PrologueService
from asterion.application.road import RoadService
from asterion.application.world import WorldService
from asterion.application.world_events import (
    WorldEventHubView,
    WorldEventResultView,
    WorldEventService,
)
from asterion.bot.chronicle_ui import render_encounter, render_group_fight_over
from asterion.bot.combat_timer import TIMEOUT_ACTION, Tick
from asterion.bot.combat_timer import register as register_timer
from asterion.bot.combat_ui import (
    CombatCallback,
    CombatConsumableCallback,
    CombatConsumableFlowCallback,
    TargetCombatCallback,
    art_cooldown_notice,
    render_combat,
)
from asterion.bot.creation_handlers import present
from asterion.bot.expedition_ui import render_expedition
from asterion.bot.oath_ui import render_oath
from asterion.bot.prologue_ui import (
    FLAME_CALLBACK,
    PURSE_NODE,
    render_scene,
    scene_id_from_callback,
)
from asterion.bot.road_ui import completion_notice, render_road
from asterion.bot.world_event_ui import render_world_event
from asterion.bot.world_ui import render_world
from asterion.domain.combat import action_target_ids, active_player_key, slot_action_id

# De quanto em quanto tempo a tela de quem espera a vez é relida, numa luta em Grupo.
GROUP_POLL_SECONDS = 3.0

WorldEventViews = (WorldEventHubView, WorldEventResultView)
OathViews = (OathHubView, OathAttemptResultView, OathCycleResultView)
ExpeditionViews = (ExpeditionHubView, ExpeditionRoomView, ExpeditionResultView)


def combat_router(
    service: PrologueService,
    images: dict[str, str],
    world: WorldService | None = None,
    road: RoadService | None = None,
    dungeons: DungeonService | None = None,
    world_events: WorldEventService | None = None,
    oaths: OathService | None = None,
    expeditions: ExpeditionService | None = None,
    chronicle: ChronicleEncounterService | None = None,
) -> Router:
    router = Router(name="foreground_combat")
    router.callback_query.filter(F.message.chat.type == "private")

    def prologue_timer(message: Message, activity_id):
        actor = message.chat.id

        async def refresh():
            view = await service.resume(actor)
            if view is None or getattr(view, "activity_id", None) != activity_id:
                return None
            if view.combat.result:
                # The timeout ended the fight: show the outcome with its own art.
                await present(message, render_combat(view), images, edit=True)
                return None
            return Tick(render_combat(view), view.combat)

        async def expire():
            view = await service.resume(actor)
            if view is not None and getattr(view, "activity_id", None) == activity_id:
                await service.action(actor, activity_id, view.combat.version, TIMEOUT_ACTION)

        return refresh, expire

    register_timer("prologue", prologue_timer)

    if road is not None:

        def road_timer(message: Message, activity_id):
            actor = message.chat.id

            async def refresh():
                view = await road.resume(actor)
                if view is None or view.activity_id != activity_id:
                    return None
                if view.kind != "combat" or view.combat is None:
                    await present(message, render_road(view), images, edit=True)
                    return None
                return Tick(render_road(view), view.combat)

            async def expire():
                view = await road.resume(actor)
                if view is not None and view.activity_id == activity_id and view.combat:
                    await road.action(actor, activity_id, view.combat.version, TIMEOUT_ACTION)

            return refresh, expire

        register_timer("road", road_timer)

        def group_hunt_timer(message: Message, activity_id):
            """Quem espera a vez vê a luta andar; na própria vez, a tela fica parada."""
            actor = message.chat.id

            async def refresh():
                view = await road.resume(actor)
                if view is None or view.activity_id != activity_id:
                    return None
                if view.kind != "combat" or view.combat is None:
                    await present(message, render_road(view), images, edit=True)
                    return None
                mine = active_player_key(view.combat) == view.combat_actor_key
                return Tick(render_road(view), None, seconds=None if mine else GROUP_POLL_SECONDS)

            async def expire():
                # O prazo do turno em Grupo é resolvido pelo agendador (180 s).
                return None

            return refresh, expire

        register_timer("group_hunt", group_hunt_timer)

    if chronicle is not None:

        def chronicle_timer(message: Message, activity_id):
            """Só a luta em Grupo é relida, e só enquanto o jogador espera a vez."""
            actor = message.chat.id

            async def refresh():
                view = await chronicle.foreground(actor)
                if view is None or view.activity_id != activity_id:
                    await present(message, render_group_fight_over(), images, edit=True)
                    return None
                if not view.campaign_shared:
                    return None
                mine = active_player_key(view.combat) == view.combat_actor_key
                return Tick(
                    render_encounter(view), None, seconds=None if mine else GROUP_POLL_SECONDS
                )

            async def expire():
                return None

            return refresh, expire

        register_timer("chronicle", chronicle_timer)

    if dungeons is not None:
        from asterion.bot.dungeon_ui import render_dungeons

        def dungeon_timer(message: Message, activity_id):
            actor = message.chat.id

            async def refresh():
                view = await dungeons.resume(actor)
                if view is None or view.activity_id != activity_id:
                    if view is not None:
                        await present(message, render_dungeons(view), images, edit=True)
                    return None
                if view.kind != "combat" or view.combat is None:
                    await present(message, render_dungeons(view), images, edit=True)
                    return None
                return Tick(render_dungeons(view), view.combat)

            async def expire():
                view = await dungeons.resume(actor)
                if (
                    view is not None
                    and view.activity_id == activity_id
                    and view.combat is not None
                    and view.run_id is not None
                ):
                    await dungeons.action(
                        actor, view.run_id, activity_id, view.combat.version, TIMEOUT_ACTION
                    )

            return refresh, expire

        register_timer("dungeon", dungeon_timer)

    async def consumable_action(actor, activity_id, version, *, item_id, target_id, effect_id):
        if chronicle is not None:
            chronicle_view = await chronicle.consume_for_activity(
                actor, activity_id, version, item_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
            if chronicle_view is not None:
                return chronicle_view
        for shared in (oaths, expeditions):
            if shared is None:
                continue
            shared_view = await shared.consume_for_activity(
                actor, activity_id, version, item_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
            if shared_view is not None:
                return shared_view
        if world_events is not None:
            event_view = await world_events.consume_for_activity(
                actor, activity_id, version, item_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
            if event_view is not None:
                return event_view
        view = (
            await dungeons.consume_for_activity(
                actor, activity_id, version, item_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
            if dungeons is not None
            else None
        )
        if view is None:
            view = (
                await road.action(
                actor,
                activity_id,
                version,
                consumable_id=item_id,
                target_id=target_id,
                effect_id=effect_id,
            )
                if road is not None
                else None
            )
        return view

    async def consumable_selection(actor, activity_id, version, **kwargs):
        if chronicle is not None:
            chronicle_view = await chronicle.consumable_selection(
                actor, activity_id, version, **kwargs
            )
            if chronicle_view is not None:
                return chronicle_view
        for shared in (oaths, expeditions):
            if shared is None:
                continue
            shared_view = await shared.consumable_selection(
                actor, activity_id, version, **kwargs
            )
            if shared_view is not None:
                return shared_view
        if world_events is not None:
            event_view = await world_events.consumable_selection(
                actor, activity_id, version, **kwargs
            )
            if event_view is not None:
                return event_view
        view = (
            await dungeons.consumable_selection(actor, activity_id, version, **kwargs)
            if dungeons is not None
            else None
        )
        if view is None and road is not None:
            view = await road.consumable_selection(actor, activity_id, version, **kwargs)
        return view

    def render_service_view(view):
        if getattr(view, "context", None) == "chronicle":
            from asterion.bot.chronicle_ui import render_encounter

            return render_encounter(view)
        if isinstance(view, ExpeditionViews) or getattr(view, "context", None) == "expedition":
            return render_expedition(view)
        if isinstance(view, OathViews) or getattr(view, "context", None) == "oath_trial":
            return render_oath(view)
        if isinstance(view, WorldEventViews):
            return render_world_event(view)
        if getattr(view, "context", None) == "world_event":
            return render_world_event(view)
        if getattr(view, "context", None) == "dungeon":
            from asterion.bot.dungeon_ui import render_dungeons

            return render_dungeons(view)
        if hasattr(view, "kind"):
            return render_road(view)
        return render_combat(view)

    def prologue_finished(view) -> bool:
        return getattr(view, "context", None) == "prologue" and getattr(
            getattr(view, "combat", None), "result", None
        ) in {"victory", "defeat"}

    def prologue_outcome(view) -> bool:
        """True only for the one call that resolved the combat: the outcome screen is shown
        once. Repeats (double tap, stale callback, reconnect) get the same finished snapshot
        with ``resolved_now`` False and never produce another victory/defeat screen."""
        return prologue_finished(view) and bool(getattr(view, "resolved_now", False))

    @router.callback_query(F.data.regexp(r"^pl:[a-z]{3,12}$"))
    async def prologue_scene(query: CallbackQuery):
        data = query.data or ""
        await query.answer()
        if not isinstance(query.message, Message):
            return
        if data == FLAME_CALLBACK:
            world_view = await world.resume(query.from_user.id) if world else None
            if world_view is not None:
                await present(query.message, render_world(world_view), images, edit=True)
            return
        node = scene_id_from_callback(data)
        if node is not None:
            granted = node == PURSE_NODE and await service.collect_wreck_purse(
                query.from_user.id
            )
            await present(
                query.message,
                render_scene(node, show_objects=granted, seed=query.from_user.id),
                images,
                edit=True,
            )

    @router.callback_query(F.data == "prologue:continue")
    async def enter(query: CallbackQuery):
        view = await service.enter(query.from_user.id)
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            if prologue_outcome(view):
                await present(query.message, render_combat(view), images, edit=True)
                return
            if road and hasattr(view, "kind"):
                await present(query.message, render_road(view), images, edit=True)
                return
            world_view = await world.resume(query.from_user.id) if world else None
            screen = (
                render_world(world_view)
                if world_view
                else render_road(view)
                if road and hasattr(view, "kind")
                else render_combat(view)
            )
            await present(query.message, screen, images, edit=True)

    @router.callback_query(F.data.startswith("fight:"))
    async def action(query: CallbackQuery):
        try:
            data = CombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, ValueError, TypeError):
            await query.answer()
            return
        road_matched = False
        if road is not None and data.action.startswith(("a", "defend")):
            # Arte/Defender em recarga: o botão continua visível, mas o clique só avisa.
            current = await road.resume(query.from_user.id)
            if (
                current is not None
                and current.kind == "combat"
                and current.combat is not None
                and current.activity_id == activity_id
            ):
                road_matched = True
                notice = art_cooldown_notice(current.combat, data.action)
                if notice is not None:
                    await query.answer(notice, show_alert=True)
                    return
        if not road_matched and data.action.startswith(("a", "defend")):
            # Prólogo, Provação e Crônica: mesma regra do Desbravar; o botão em recarga
            # só avisa no clique.
            current_prologue = await service.resume(query.from_user.id)
            if (
                current_prologue is not None
                and current_prologue.context in {"prologue", "class_trial", "chronicle"}
                and current_prologue.activity_id == activity_id
            ):
                notice = art_cooldown_notice(current_prologue.combat, data.action)
                if notice is not None:
                    await query.answer(notice, show_alert=True)
                    return
        view = (
            await road.action(query.from_user.id, activity_id, data.version, data.action)
            if road
            else None
        )
        if view is None:
            view = await service.action(query.from_user.id, activity_id, data.version, data.action)
        notice = completion_notice(view)
        await query.answer(notice, show_alert=bool(notice))
        if view is not None and isinstance(query.message, Message):
            if road is not None and hasattr(view, "kind"):
                await present(query.message, render_road(view), images, edit=True)
                return
            if prologue_finished(view) and not prologue_outcome(view):
                # Already-resolved attempt: stale button or repeated tap. Safe no-op.
                return
            if prologue_outcome(view):
                await present(query.message, render_combat(view), images, edit=True)
                return
            world_view = await world.resume(query.from_user.id) if world else None
            await present(
                query.message,
                render_world(world_view) if world_view else render_combat(view),
                images,
                edit=True,
            )

    @router.callback_query(F.data.startswith("gt:"))
    async def targeted_action(query: CallbackQuery):
        """Luta em Grupo com vários inimigos: o botão já diz em quem bater."""
        try:
            data = TargetCombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, ValueError, TypeError):
            await query.answer()
            return
        view = await road.resume(query.from_user.id) if road else None
        if (
            view is not None
            and view.kind == "combat"
            and view.combat is not None
            and view.activity_id == activity_id
            and view.combat.version == data.version
            and view.combat_actor_key
        ):
            targets = action_target_ids(
                view.combat,
                slot_action_id(view.combat, data.action, view.combat_actor_key),
                actor_key=view.combat_actor_key,
            )
            if 0 <= data.target < len(targets):
                view = await road.action(
                    query.from_user.id,
                    activity_id,
                    data.version,
                    data.action,
                    target_id=targets[data.target],
                )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_road(view), images, edit=True)

    @router.callback_query(F.data.startswith("cu:"))
    async def consumable(query: CallbackQuery):
        try:
            data = CombatConsumableCallback.unpack(query.data or "")
            activity_id = data.activity_id
            item_id = data.item_id
            target_id = data.target_id
            effect_id = data.effect_id
        except (KeyError, ValueError, TypeError):
            await query.answer()
            return
        view = await consumable_action(
            query.from_user.id,
            activity_id,
            data.state_version,
            item_id=item_id,
            target_id=target_id,
            effect_id=effect_id,
        )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_service_view(view), images, edit=True)

    @router.callback_query(F.data.startswith("cf:"))
    async def consumable_flow(query: CallbackQuery):
        if (
            (
                road is None
                and dungeons is None
                and world_events is None
                and oaths is None
                and expeditions is None
            )
            or not isinstance(query.message, Message)
        ):
            await query.answer()
            return
        try:
            data = CombatConsumableFlowCallback.unpack(query.data or "")
            activity_id = data.activity_id
            item_id = data.item_id
            target_id = data.target_id
            effect_id = data.effect_id
        except (KeyError, ValueError, TypeError):
            await query.answer()
            return

        view = None
        if data.step == "o":
            view = await consumable_selection(
                query.from_user.id,
                activity_id,
                data.state_version,
                screen="items",
            )
            if view is not None and data.effect_id and data.effect_id.isdecimal():
                # Página da lista de Consumíveis (10 por página).
                try:
                    view = replace(view, consumable_page=int(data.effect_id))
                except TypeError:
                    pass
        elif data.step == "i" and item_id is not None:
            view = await consumable_selection(
                query.from_user.id,
                activity_id,
                data.state_version,
                screen="choose_item",
                item_id=item_id,
            )
            option = getattr(view, "ready_consumable_option", None)
            if option is not None:
                view = await consumable_action(
                    query.from_user.id,
                    activity_id,
                    data.state_version,
                    item_id=option.item_id,
                    target_id=option.target_id,
                    effect_id=option.effect_id,
                )
        elif data.step == "t" and item_id is not None and target_id is not None:
            view = await consumable_selection(
                query.from_user.id,
                activity_id,
                data.state_version,
                screen="choose_target",
                item_id=item_id,
                target_id=target_id,
            )
            option = getattr(view, "ready_consumable_option", None)
            if option is not None:
                view = await consumable_action(
                    query.from_user.id,
                    activity_id,
                    data.state_version,
                    item_id=option.item_id,
                    target_id=option.target_id,
                    effect_id=option.effect_id,
                )
        elif data.step == "e" and item_id is not None and target_id is not None and effect_id:
            view = await consumable_action(
                query.from_user.id,
                activity_id,
                data.state_version,
                item_id=item_id,
                target_id=target_id,
                effect_id=effect_id,
            )
        elif data.step == "b":
            screen = data.parent_screen or "combat"
            view = await consumable_selection(
                query.from_user.id,
                activity_id,
                data.state_version,
                screen=screen,
                item_id=item_id,
                target_id=target_id,
            )

        await query.answer()
        if view is not None:
            await present(query.message, render_service_view(view), images, edit=True)

    return router
