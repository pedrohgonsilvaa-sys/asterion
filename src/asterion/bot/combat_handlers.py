"""Intent-only aiogram adapter for authoritative Foreground combat."""

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from asterion.application.chronicle_encounters import ChronicleEncounterService
from asterion.application.dungeons import DungeonService
from asterion.application.oaths import (
    OathAttemptResultView,
    OathCycleResultView,
    OathHubView,
    OathService,
)
from asterion.application.p2 import P2Service
from asterion.application.p3 import P3Service
from asterion.application.p4 import P4Service
from asterion.application.p5 import P5Service
from asterion.application.p6 import P6Service
from asterion.application.prologue import PrologueService
from asterion.application.road import RoadService
from asterion.application.s2 import S2Service
from asterion.application.s3 import S3Service
from asterion.application.s4 import S4Service
from asterion.application.s5 import S5Service
from asterion.application.s6 import S6Service
from asterion.application.world import WorldService
from asterion.application.world_events import (
    WorldEventHubView,
    WorldEventResultView,
    WorldEventService,
)
from asterion.bot.combat_timer import TIMEOUT_ACTION, Tick
from asterion.bot.combat_timer import register as register_timer
from asterion.bot.combat_ui import (
    CombatCallback,
    CombatConsumableCallback,
    CombatConsumableFlowCallback,
    P2CombatCallback,
    P3CombatCallback,
    P4CombatCallback,
    P5CombatCallback,
    P6CombatCallback,
    S2CombatCallback,
    S3CombatCallback,
    S4CombatCallback,
    S5CombatCallback,
    S6CombatCallback,
    art_cooldown_notice,
    render_combat,
)
from asterion.bot.creation_handlers import present
from asterion.bot.oath_ui import render_oath
from asterion.bot.p2_ui import render_p2
from asterion.bot.p3_ui import render_p3
from asterion.bot.p4_ui import render_p4
from asterion.bot.p5_ui import render_p5
from asterion.bot.p6_ui import render_p6
from asterion.bot.prologue_ui import (
    FLAME_CALLBACK,
    PURSE_NODE,
    render_scene,
    scene_id_from_callback,
)
from asterion.bot.road_ui import render_road
from asterion.bot.s2_ui import render_s2
from asterion.bot.s3_ui import render_s3
from asterion.bot.s4_ui import render_s4
from asterion.bot.s5_ui import render_s5
from asterion.bot.s6_ui import render_s6
from asterion.bot.world_event_ui import render_world_event
from asterion.bot.world_ui import render_world

WorldEventViews = (WorldEventHubView, WorldEventResultView)
OathViews = (OathHubView, OathAttemptResultView, OathCycleResultView)


def combat_router(
    service: PrologueService,
    images: dict[str, str],
    world: WorldService | None = None,
    road: RoadService | None = None,
    p2: P2Service | None = None,
    s2: S2Service | None = None,
    p3: P3Service | None = None,
    s3: S3Service | None = None,
    p4: P4Service | None = None,
    p5: P5Service | None = None,
    s4: S4Service | None = None,
    s5: S5Service | None = None,
    s6: S6Service | None = None,
    p6: P6Service | None = None,
    dungeons: DungeonService | None = None,
    world_events: WorldEventService | None = None,
    oaths: OathService | None = None,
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
        if oaths is not None:
            oath_view = await oaths.consume_for_activity(
                actor, activity_id, version, item_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
            if oath_view is not None:
                return oath_view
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
        if view is None and s2 is not None:
            view = await s2.action(
                actor,
                activity_id,
                version,
                consumable_id=item_id,
                target_id=target_id,
                effect_id=effect_id,
            )
        if view is None and p2 is not None:
            view = await p2.action(
                actor,
                activity_id,
                version,
                consumable_id=item_id,
                target_id=target_id,
                effect_id=effect_id,
            )
        if view is None and p3 is not None:
            view = await p3.action(
                actor,
                activity_id,
                version,
                consumable_id=item_id,
                target_id=target_id,
                effect_id=effect_id,
            )
        if view is None and s3 is not None:
            view = await s3.action(
                actor, activity_id, version, consumable_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
        if view is None and p4 is not None:
            view = await p4.action_combat(
                actor, activity_id, version, consumable_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
        if view is None and p5 is not None:
            view = await p5.action_combat(
                actor, activity_id, version, consumable_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
        if view is None and s6 is not None:
            view = await s6.action_combat(
                actor, activity_id, version, consumable_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
        if view is None and p6 is not None:
            view = await p6.action_combat(
                actor, activity_id, version, consumable_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
        if view is None and s4 is not None:
            view = await s4.action_combat(
                actor, activity_id, version, consumable_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
        if view is None and s5 is not None:
            view = await s5.action_combat(
                actor, activity_id, version, consumable_id=item_id,
                target_id=target_id, effect_id=effect_id,
            )
        return view

    async def consumable_selection(actor, activity_id, version, **kwargs):
        if chronicle is not None:
            chronicle_view = await chronicle.consumable_selection(
                actor, activity_id, version, **kwargs
            )
            if chronicle_view is not None:
                return chronicle_view
        if oaths is not None:
            oath_view = await oaths.consumable_selection(
                actor, activity_id, version, **kwargs
            )
            if oath_view is not None:
                return oath_view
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
        if view is None and s2 is not None:
            view = await s2.consumable_selection(
                actor, activity_id, version, **kwargs
            )
        if view is None and p2 is not None:
            view = await p2.consumable_selection(
                actor, activity_id, version, **kwargs
            )
        if view is None and p3 is not None:
            view = await p3.consumable_selection(
                actor, activity_id, version, **kwargs
            )
        if view is None and s3 is not None:
            view = await s3.consumable_selection(actor, activity_id, version, **kwargs)
        if view is None and p4 is not None:
            view = await p4.consumable_selection(actor, activity_id, version, **kwargs)
        if view is None and p5 is not None:
            view = await p5.consumable_selection(actor, activity_id, version, **kwargs)
        if view is None and s6 is not None:
            view = await s6.consumable_selection(actor, activity_id, version, **kwargs)
        if view is None and p6 is not None:
            view = await p6.consumable_selection(actor, activity_id, version, **kwargs)
        if view is None and s4 is not None:
            view = await s4.consumable_selection(actor, activity_id, version, **kwargs)
        if view is None and s5 is not None:
            view = await s5.consumable_selection(actor, activity_id, version, **kwargs)
        return view

    def render_service_view(view):
        if getattr(view, "context", None) == "chronicle":
            from asterion.bot.chronicle_ui import render_encounter

            return render_encounter(view)
        if isinstance(view, OathViews) or getattr(view, "context", None) == "oath_trial":
            return render_oath(view)
        if isinstance(view, WorldEventViews):
            return render_world_event(view)
        if getattr(view, "context", None) == "world_event":
            return render_world_event(view)
        if getattr(view, "context", None) == "dungeon":
            from asterion.bot.dungeon_ui import render_dungeons

            return render_dungeons(view)
        if getattr(view, "context", None) == "s2":
            return render_s2(view)
        if getattr(view, "context", None) == "p2":
            return render_p2(view)
        if getattr(view, "context", None) == "p3":
            return render_p3(view)
        if getattr(view, "context", None) == "s3":
            return render_s3(view)
        if getattr(view, "context", None) == "p4":
            return render_p4(view)
        if getattr(view, "context", None) == "p5":
            return render_p5(view)
        if getattr(view, "context", None) == "s6":
            return render_s6(view)
        if getattr(view, "context", None) == "p6":
            return render_p6(view)
        if getattr(view, "context", None) == "s4":
            return render_s4(view)
        if getattr(view, "context", None) == "s5":
            return render_s5(view)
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
        if road is not None and data.action.startswith(("a", "defend")):
            # Arte/Defender em recarga: o botão continua visível, mas o clique só avisa.
            current = await road.resume(query.from_user.id)
            if (
                current is not None
                and current.kind == "combat"
                and current.combat is not None
                and current.activity_id == activity_id
            ):
                notice = art_cooldown_notice(current.combat, data.action)
                if notice is not None:
                    await query.answer(notice, show_alert=True)
                    return
        if road is None and data.action.startswith(("a", "defend")):
            # Prólogo: mesma regra do Desbravar; o botão em recarga só avisa no clique.
            current_prologue = await service.resume(query.from_user.id)
            if (
                current_prologue is not None
                and current_prologue.context == "prologue"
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
        await query.answer()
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

    @router.callback_query(F.data.startswith("p2fight:"))
    async def p2_action(query: CallbackQuery):
        if p2 is None:
            await query.answer()
            return
        try:
            data = P2CombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await p2.action(
            query.from_user.id,
            activity_id,
            data.version,
            data.action,
        )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_p2(view), images, edit=True)

    @router.callback_query(F.data.startswith("s2fight:"))
    async def s2_action(query: CallbackQuery):
        if s2 is None:
            await query.answer()
            return
        try:
            data = S2CombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await s2.action(
            query.from_user.id,
            activity_id,
            data.version,
            data.action,
        )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_s2(view), images, edit=True)

    @router.callback_query(F.data.startswith("p3fight:"))
    async def p3_action(query: CallbackQuery):
        if p3 is None:
            await query.answer()
            return
        try:
            data = P3CombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await p3.action(
            query.from_user.id,
            activity_id,
            data.version,
            data.action,
        )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_p3(view), images, edit=True)

    @router.callback_query(F.data.startswith("s3fight:"))
    async def s3_action(query: CallbackQuery):
        if s3 is None:
            await query.answer()
            return
        try:
            data = S3CombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await s3.action(query.from_user.id, activity_id, data.version, data.action)
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_s3(view), images, edit=True)

    @router.callback_query(F.data.startswith("p4fight:"))
    async def p4_action(query: CallbackQuery):
        if p4 is None:
            await query.answer()
            return
        try:
            data = P4CombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await p4.action_combat(query.from_user.id, activity_id, data.version, data.action)
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_p4(view), images, edit=True)

    @router.callback_query(F.data.startswith("p5fight:"))
    async def p5_action(query: CallbackQuery):
        if p5 is None:
            await query.answer()
            return
        try:
            data = P5CombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await p5.action_combat(
            query.from_user.id, activity_id, data.version, data.action
        )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_p5(view), images, edit=True)

    @router.callback_query(F.data.startswith("s6fight:"))
    async def s6_action(query: CallbackQuery):
        if s6 is None:
            await query.answer()
            return
        try:
            data = S6CombatCallback.unpack(query.data or "")
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await s6.action_combat(
            query.from_user.id, data.activity_id, data.version, data.action
        )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_s6(view), images, edit=True)

    @router.callback_query(F.data.startswith("p6fight:"))
    async def p6_action(query: CallbackQuery):
        if p6 is None:
            await query.answer()
            return
        try:
            data = P6CombatCallback.unpack(query.data or "")
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await p6.action_combat(
            query.from_user.id, data.activity_id, data.version, data.action
        )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_p6(view), images, edit=True)

    @router.callback_query(F.data.startswith("s4fight:"))
    async def s4_action(query: CallbackQuery):
        if s4 is None:
            await query.answer()
            return
        try:
            data = S4CombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await s4.action_combat(
            query.from_user.id, activity_id, data.version, data.action
        )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_s4(view), images, edit=True)

    @router.callback_query(F.data.startswith("s5fight:"))
    async def s5_action(query: CallbackQuery):
        if s5 is None:
            await query.answer()
            return
        try:
            data = S5CombatCallback.unpack(query.data or "")
            activity_id = data.activity_id
        except (KeyError, TypeError, ValueError):
            await query.answer()
            return
        view = await s5.action_combat(
            query.from_user.id, activity_id, data.version, data.action
        )
        await query.answer()
        if view is not None and isinstance(query.message, Message):
            await present(query.message, render_s5(view), images, edit=True)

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
                and p2 is None
                and s2 is None
                and p3 is None
                and s3 is None
                and p4 is None
                and p5 is None
                and s4 is None
                and s5 is None
                and s6 is None
                and p6 is None
                and dungeons is None
                and world_events is None
                and oaths is None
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
