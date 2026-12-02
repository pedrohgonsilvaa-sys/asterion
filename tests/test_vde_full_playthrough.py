"""Long regional campaign validation, opt-in because it includes a fresh TDO run."""

import os
from decimal import Decimal
from uuid import UUID

import pytest
from sqlalchemy import select

import asterion.application.road as road_application
from asterion.application.equipment import EquipmentService
from asterion.application.equipment_configuration import (
    build_equipment_configuration,
    load_equipment_configuration,
    resolve_character_combat_stats,
)
from asterion.application.equipment_modifications import EquipmentModificationService
from asterion.application.inventory import InventoryService
from asterion.application.road import (
    REFUGE,
    ROAD,
    VDE_BAIXIOS,
    VDE_BERCO,
    VDE_CLAUSTRO,
    VDE_GARGANTA,
    VDE_MATA,
    VDE_VIGILIA,
    RoadService,
)
from asterion.domain.arts import DEVASTADOR_ART_IDS
from asterion.domain.equipment import assignment_for_item_slot, parse_equipment_slot
from asterion.domain.professions import RECIPE_DEFINITIONS
from asterion.domain.road import (
    EXPLORATION_PROFILES,
    LOCATION_LEVEL_BANDS,
    hunt_profile_for_location,
)
from asterion.infrastructure.db.models import (
    Character,
    CharacterActiveArtSlot,
    CharacterEquipmentSlot,
    CharacterProfession,
    CharacterTalentChoice,
    ConsumableStack,
    EquipmentItem,
)

pytestmark = pytest.mark.skipif(
    os.getenv("ASTERION_RUN_VDE_FULL_PLAYTHROUGH") != "1",
    reason="playthrough regional longo; habilite ASTERION_RUN_VDE_FULL_PLAYTHROUGH=1",
)

ARIETE_ART_ID = DEVASTADOR_ART_IDS["ariete"]


async def _free_p12_crafting_slot(inventory, modifications, actor):
    """Dismantle one clearly inferior, unmodified item through the public service."""
    root = await inventory.root(actor)
    if root is None or root.used_slots < root.capacity:
        return None
    rarity_rank = {"Comum": 1, "Raro": 2, "Épico": 3, "Mítico": 4}
    initial_slots = root.used_slots
    dismantled = []
    while root.used_slots >= root.capacity:
        equipment_view = await inventory.category(actor, "equipment")
        materials_view = await inventory.category(actor, "materials")
        if equipment_view is None or materials_view is None:
            break
        equipped_by_slot = {
            entry.slot: entry for entry in equipment_view.entries if entry.equipped
        }
        owned_materials = {(entry.key, entry.bound) for entry in materials_view.entries}
        candidates = []
        for entry in equipment_view.entries:
            if entry.equipped or entry.slot not in equipped_by_slot or entry.item_level is None:
                continue
            current = equipped_by_slot[entry.slot]
            if current.item_level is None:
                continue
            if (
                rarity_rank.get(entry.rarity or "", 0)
                > rarity_rank.get(current.rarity or "", 0)
                or entry.item_level >= current.item_level
            ):
                continue
            payload = entry.payload or {}
            if (
                payload.get("favorite")
                or payload.get("locked")
                or payload.get("runes")
                or payload.get("rune")
                or payload.get("enchantment")
                or int(payload.get("enhancement", 0)) > 0
            ):
                continue
            candidates.append(entry)

        candidates.sort(
            key=lambda entry: (
                rarity_rank.get(entry.rarity or "", 0),
                entry.item_level or 0,
                entry.title,
                entry.key,
            )
        )
        made_progress = False
        for entry in candidates:
            preview = await modifications.dismantle_preview(actor, UUID(entry.key))
            if preview is None or not preview.available:
                continue
            if preview.details.get("needs_mythic_confirmation"):
                continue
            outputs = tuple(preview.details.get("materials", ()))
            # Only dismantle when every output merges into an already-owned stack,
            # so the normal public action is guaranteed to free an Inventory slot.
            if not outputs or any(
                (output["material_id"], bool(output["bound"])) not in owned_materials
                for output in outputs
            ):
                continue
            await modifications.dismantle(
                actor,
                UUID(entry.key),
                expected_item_version=preview.item_version,
                expected_configuration_version=preview.combat_configuration_version,
            )
            after = await inventory.root(actor)
            if after is not None and after.used_slots < root.used_slots:
                dismantled.append(
                    {
                        "item": entry.title,
                        "rarity": entry.rarity,
                        "slot": entry.slot,
                        "item_level": entry.item_level,
                        "materials": outputs,
                    }
                )
                root = after
                made_progress = True
                break
        if not made_progress:
            break
    if not dismantled:
        return None
    return {
        "items": tuple(dismantled),
        "slots_freed": initial_slots - root.used_slots,
        "has_room": root.used_slots < root.capacity,
    }


async def _craft_vde_p12_preparation(
    sessions,
    crafting,
    actor,
    *,
    equipment_only=False,
    skip_recipe_ids=(),
):
    """Prepare only through public Grade II recipes and equipment services."""
    inventory = InventoryService(sessions, "ocaso")
    modifications = EquipmentModificationService(sessions, "ocaso")
    dismantled = []
    unavailable_consumables = []

    async def available_recipe(recipe_id):
        recipe = await crafting.recipe(actor, recipe_id)
        if recipe is not None and not recipe.available and recipe.reason == "inventory_full":
            freed = await _free_p12_crafting_slot(inventory, modifications, actor)
            if freed is not None:
                dismantled.append(freed)
                recipe = await crafting.recipe(actor, recipe_id)
        return recipe

    crafted_consumables = []
    if not equipment_only:
        for recipe_id, limit in (
            ("recipe.vde.alchemist.heal.vde.ii", 4),
            ("recipe.vde.alchemist.antidote.vde.ii", 1),
            ("recipe.vde.alchemist.protection.vde.ii", 1),
            ("recipe.vde.alchemist.purification.vde.ii", 1),
        ):
            for _ in range(limit):
                recipe = await available_recipe(recipe_id)
                if recipe is None or not recipe.available:
                    unavailable_consumables.append(
                        (recipe_id, None if recipe is None else recipe.reason)
                    )
                    break
                preview = await crafting.preview(actor, recipe_id)
                assert preview is not None
                committed = await crafting.commit(actor, preview.receipt_id)
                assert committed is not None and committed.status == "committed"
                crafted_consumables.append(recipe_id)

    rarity_rank = {"Comum": 1, "Raro": 2, "Épico": 3}
    async with sessions() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == actor)
        )
        assert character is not None
        main_item = await session.scalar(
            select(EquipmentItem)
            .join(
                CharacterEquipmentSlot,
                CharacterEquipmentSlot.equipment_item_id == EquipmentItem.id,
            )
            .where(
                CharacterEquipmentSlot.character_id == character.id,
                CharacterEquipmentSlot.slot == "Principal",
            )
        )
    main_recipe_slot = (
        "2H" if main_item is not None and main_item.slot == "2H" else "Principal"
    )
    hand_slots = (
        ("2H",)
        if main_recipe_slot == "2H"
        else ("Principal", "Secundária")
    )
    target_slots = (*hand_slots, "Cabeça", "Torso", "Mãos", "Pés")
    skipped = set(skip_recipe_ids)
    equipment_recipes = tuple(
        definition
        for definition in RECIPE_DEFINITIONS
        if definition.recipe_id.startswith("recipe.vde.")
        and definition.output_kind == "equipment"
        and definition.output_slot in target_slots
        and definition.unlock_id is None
    )
    crafted_equipment = []
    unavailable = []
    for slot in target_slots:
        candidates = sorted(
            (recipe for recipe in equipment_recipes if recipe.output_slot == slot),
            key=lambda recipe: (
                rarity_rank.get(recipe.rarity or "", 0),
                recipe.required_level,
                recipe.recipe_id,
            ),
            reverse=True,
        )
        for definition in candidates:
            if definition.recipe_id in skipped:
                continue
            recipe = await available_recipe(definition.recipe_id)
            if recipe is None:
                unavailable.append((definition.recipe_id, "unknown_or_locked"))
                continue
            if not recipe.available:
                unavailable.append((definition.recipe_id, recipe.reason))
                continue
            preview = await crafting.preview(actor, definition.recipe_id)
            assert preview is not None
            committed = await crafting.commit(actor, preview.receipt_id)
            assert committed is not None and committed.status == "committed"
            crafted_equipment.append(
                (definition.recipe_id, definition.rarity, definition.output_slot)
            )
            break
    # The first pass can raise Blacksmith while making legitimate Common
    # equipment. Recheck higher rarities afterward instead of leaving a
    # newly unlocked public recipe unused merely because it was unavailable
    # earlier in the same preparation visit.
    upgraded_equipment = []
    for slot in target_slots:
        if any(
            crafted_slot == slot and rarity in {"Raro", "Épico"}
            for _, rarity, crafted_slot in crafted_equipment
        ):
            continue
        candidates = sorted(
            (
                recipe
                for recipe in equipment_recipes
                if recipe.output_slot == slot and recipe.rarity in {"Raro", "Épico"}
            ),
            key=lambda recipe: (
                rarity_rank.get(recipe.rarity or "", 0),
                recipe.required_level,
                recipe.recipe_id,
            ),
            reverse=True,
        )
        for definition in candidates:
            if definition.recipe_id in skipped:
                continue
            recipe = await available_recipe(definition.recipe_id)
            if recipe is None or not recipe.available:
                if recipe is not None:
                    unavailable.append((definition.recipe_id, recipe.reason))
                continue
            preview = await crafting.preview(actor, definition.recipe_id)
            assert preview is not None
            committed = await crafting.commit(actor, preview.receipt_id)
            assert committed is not None and committed.status == "committed"
            upgraded_equipment.append(
                (definition.recipe_id, definition.rarity, definition.output_slot)
            )
            break
    return {
        "consumables": crafted_consumables,
        "unavailable_consumables": unavailable_consumables,
        "equipment": crafted_equipment,
        "higher_rarity_equipment": upgraded_equipment,
        "unavailable_equipment_recipes": unavailable,
        "dismantled_for_capacity": dismantled,
    }


async def _craft_vde_p12_retry_consumables(crafting, actor):
    """Restock only through recipes accepted by the public crafting service."""
    crafted = []
    unavailable = []
    for recipe_id, limit in (
        ("recipe.vde.alchemist.heal.vde.ii", 4),
        ("recipe.vde.alchemist.antidote.vde.ii", 1),
        ("recipe.vde.alchemist.protection.vde.ii", 1),
        ("recipe.vde.alchemist.purification.vde.ii", 1),
    ):
        for _ in range(limit):
            recipe = await crafting.recipe(actor, recipe_id)
            if recipe is None or not recipe.available:
                unavailable.append((recipe_id, None if recipe is None else recipe.reason))
                break
            preview = await crafting.preview(actor, recipe_id)
            assert preview is not None
            committed = await crafting.commit(actor, preview.receipt_id)
            assert committed is not None and committed.status == "committed"
            crafted.append(recipe_id)
    return {"crafted": crafted, "unavailable": unavailable}


async def _p12_preparation_snapshot(sessions, actor):
    async with sessions() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == actor)
        )
        assert character is not None
        configuration = await load_equipment_configuration(session, character)
        stats = resolve_character_combat_stats(character, configuration)
        equipment_rows = (
            await session.execute(
                select(CharacterEquipmentSlot.slot, EquipmentItem)
                .join(
                    EquipmentItem,
                    EquipmentItem.id == CharacterEquipmentSlot.equipment_item_id,
                )
                .where(CharacterEquipmentSlot.character_id == character.id)
                .order_by(CharacterEquipmentSlot.slot)
            )
        ).all()
        arts = (
            await session.scalars(
                select(CharacterActiveArtSlot.art_id)
                .where(CharacterActiveArtSlot.character_id == character.id)
                .order_by(CharacterActiveArtSlot.slot)
            )
        ).all()
        talents = (
            await session.scalars(
                select(CharacterTalentChoice.talent_id)
                .where(CharacterTalentChoice.character_id == character.id)
                .order_by(CharacterTalentChoice.point_slot)
            )
        ).all()
        professions = (
            await session.execute(
                select(
                    CharacterProfession.profession_id,
                    CharacterProfession.level,
                    CharacterProfession.pxp,
                )
                .where(CharacterProfession.character_id == character.id)
                .order_by(CharacterProfession.slot)
            )
        ).all()
        consumables = (
            await session.execute(
                select(ConsumableStack.consumable_id, ConsumableStack.quantity)
                .where(
                    ConsumableStack.character_id == character.id,
                    ConsumableStack.quantity > 0,
                )
                .order_by(ConsumableStack.consumable_id)
            )
        ).all()
        equipment = tuple(
            {
                "slot": slot,
                "name": item.item_name,
                "rarity": item.rarity,
                "item_level": item.item_level,
                "runes": (item.payload or {}).get("runes") or (item.payload or {}).get("rune"),
                "enchantment": (item.payload or {}).get("enchantment"),
            }
            for slot, item in equipment_rows
        )
        return {
            "level": character.level,
            "hp": str(character.hp),
            "max_hp": str(stats.hp),
            "ATQ": str(stats.attack),
            "DEF": str(stats.defense),
            "AGI": str(stats.agility),
            "PER": str(stats.per),
            "CRIT": str(stats.crit),
            "Esquiva": str(stats.evasion),
            "Bloqueio": str(stats.block),
            "class": character.character_class,
            "path": character.selected_path,
            "talents": tuple(talents),
            "professions": tuple(professions),
            "arts": tuple(arts),
            "equipment": equipment,
            "consumables": tuple(consumables),
        }


async def _p12_modification_access(sessions, actor):
    """Record public rune/enchantment service availability at the safe hub."""
    async with sessions() as session:
        character = await session.scalar(
            select(Character).where(Character.telegram_id == actor)
        )
        assert character is not None
        equipped = (
            await session.execute(
                select(CharacterEquipmentSlot.slot, EquipmentItem.id)
                .join(
                    EquipmentItem,
                    EquipmentItem.id == CharacterEquipmentSlot.equipment_item_id,
                )
                .where(CharacterEquipmentSlot.character_id == character.id)
                .order_by(CharacterEquipmentSlot.slot)
            )
        ).all()
    service = EquipmentModificationService(sessions, "ocaso")
    result = []
    for slot, item_id in equipped:
        rune_view = await service.runes(actor, item_id, "A")
        enchantment_view = await service.enchantments(actor, item_id)
        result.append(
            {
                "slot": slot,
                "runes": None
                if rune_view is None
                else {
                    "available": rune_view.available,
                    "reason": rune_view.reason,
                    "owned_candidates": len(rune_view.details.get("candidates", ())),
                    "current": rune_view.details.get("current"),
                },
                "enchantments": None
                if enchantment_view is None
                else {
                    "available": enchantment_view.available,
                    "reason": enchantment_view.reason,
                    "craftable_candidates": sum(
                        bool(candidate.get("craftable"))
                        for candidate in enchantment_view.details.get("candidates", ())
                    ),
                    "current": enchantment_view.details.get("current"),
                },
            }
        )
    return tuple(result)


async def _character(sessions, actor):
    async with sessions() as session:
        return await session.scalar(
            select(Character).where(Character.telegram_id == actor)
        )


async def _equip_best_available_combat_gear(sessions, actor):
    """Equip only owned, level-eligible items through the public equipment service."""
    service = EquipmentService(sessions, "ocaso")
    changed = []
    for _ in range(12):
        async with sessions.begin() as session:
            character = await session.scalar(
                select(Character)
                .where(Character.telegram_id == actor)
                .with_for_update()
            )
            assert character is not None
            owned = (
                await session.scalars(
                    select(EquipmentItem)
                    .where(EquipmentItem.character_id == character.id)
                    .order_by(EquipmentItem.id)
                )
            ).all()
            equipped_rows = (
                await session.execute(
                    select(CharacterEquipmentSlot.slot, EquipmentItem)
                    .join(
                        EquipmentItem,
                        EquipmentItem.id == CharacterEquipmentSlot.equipment_item_id,
                    )
                    .where(CharacterEquipmentSlot.character_id == character.id)
                )
            ).all()
            assignments = {parse_equipment_slot(slot): item for slot, item in equipped_rows}
            current = build_equipment_configuration(
                character,
                list(assignments.items()),
                version=character.combat_configuration_version,
                talent_choices=(
                    await load_equipment_configuration(
                        session, character, lock_rows=False
                    )
                ).talent_choices,
            )
            baseline_stats = resolve_character_combat_stats(character, current)
            version = character.combat_configuration_version
            equipped_ids = {item.id for item in assignments.values()}
            candidates = []
            for item in owned:
                if item.id in equipped_ids or item.item_level > character.level:
                    continue
                assignment = assignment_for_item_slot(item.slot)
                if assignment is None:
                    continue
                replaced = dict(assignments)
                if item.slot == "2H":
                    replaced.pop(parse_equipment_slot("Secundária"), None)
                replaced[assignment.slot] = item
                try:
                    candidate = build_equipment_configuration(
                        character,
                        list(replaced.items()),
                        version=version,
                        talent_choices=current.talent_choices,
                    )
                    candidate_stats = resolve_character_combat_stats(character, candidate)
                except ValueError:
                    continue
                delta = sum(
                    (
                        (new - old) / max(abs(old), Decimal(1))
                        for old, new in zip(
                            baseline_stats.values(), candidate_stats.values(), strict=True
                        )
                    ),
                    Decimal(0),
                )
                if delta > 0:
                    candidates.append((delta, str(item.id), assignment.slot, item))
            if not candidates:
                break
            candidates.sort(key=lambda row: (row[0], row[1]), reverse=True)
            delta, _item_id, slot, item = candidates[0]
        result = await service.equip_item(
            actor,
            item.id,
            expected_configuration_version=version,
        )
        if result is None or not result.changed:
            break
        changed.append((slot.value, item.item_name, item.rarity, item.item_level, str(delta)))
    return changed


async def _complete_mission_combat(
    missions, driver, actor, quest_id, view, label, *, action_picker=None
):
    for retry in range(1, 6):
        fight = await missions.start_solo_combat(actor, quest_id, view.state_version)
        if fight is not None and fight.progress.get("awaiting_retry"):
            view = fight
            continue
        assert fight is not None and fight.activity_id is not None and fight.combat is not None, (
            f"{label}: encontro não materializado\n{driver.diagnostic()}"
        )
        async def mutate(current, action):
            if action.startswith("consumable:"):
                consumable_id = action.removeprefix("consumable:")
                option = next(
                    item
                    for item in current.consumable_options
                    if item.item_id == consumable_id
                )
                return await missions.action_combat(
                    actor,
                    current.activity_id,
                    current.combat.version,
                    consumable_id=consumable_id,
                    target_id=option.target_id,
                    effect_id=option.effect_id,
                )
            return await missions.action_combat(
                actor,
                current.activity_id,
                current.combat.version,
                action,
            )

        result = await driver.combat_to_result(
            fight,
            mutate,
            lambda: missions.resume_active(actor),
            label=f"{label} · tentativa {retry}",
            max_actions=500,
            action_picker=action_picker,
        )
        if result.kind == "combat_result":
            result = await missions.resume(actor, quest_id)
        if result is not None and not (result.progress or {}).get("awaiting_retry"):
            assert result.kind != "combat", (
                f"{label}: o encontro não avançou a missão: {result!r}\n{driver.diagnostic()}"
            )
            return result
        view = await missions.resume(actor, quest_id)
        assert view is not None and view.status == "active"
    raise AssertionError(f"{label}: cinco retries não concluíram o encontro\n{driver.diagnostic()}")


async def _move_to(road, actor, destination):
    """Travel through only the public route graph; never set WorldState directly."""
    current = await road.resume(actor)
    assert current is not None
    if current.location == destination:
        return current

    if destination == ROAD and current.location == REFUGE:
        result = await road.travel(actor, ROAD)
        assert result is not None and result.location == ROAD
        return result

    # Every Vales connection is bidirectional. Walk the unique main route in
    # small hops so this journey also exercises the actual route unlocks.
    vales = (VDE_GARGANTA, VDE_VIGILIA, VDE_MATA, VDE_BAIXIOS, VDE_CLAUSTRO, VDE_BERCO)
    if current.location in vales and destination in vales:
        start = vales.index(current.location)
        end = vales.index(destination)
        step = 1 if end > start else -1
        for index in range(start + step, end + step, step):
            result = await road.travel_route(actor, vales[index])
            assert result is not None and result.location == vales[index], (
                f"rota bloqueada {current.location!r} -> {vales[index]!r}: {result!r}"
            )
        return await road.resume(actor)
    raise AssertionError(f"não há rota pública para {current.location!r} -> {destination!r}")


async def _huntable_location(road, actor):
    for _ in range(8):
        view = await road.resume(actor)
        assert view is not None
        character = await _character(road.sessions, actor)
        assert character is not None
        current_band = LOCATION_LEVEL_BANDS.get(view.location, (0, 0))
        if view.hunt_enabled:
            higher_routes = tuple(
                destination
                for destination in view.route_destinations
                if LOCATION_LEVEL_BANDS.get(destination, (0, 0))[1] > current_band[1]
            )
            if character.level <= current_band[1] or not higher_routes:
                return view
        if view.location == REFUGE:
            moved = await road.travel(actor, ROAD)
            if moved is not None:
                continue
        candidates = view.route_destinations
        if view.hunt_enabled:
            candidates = tuple(
                destination
                for destination in candidates
                if LOCATION_LEVEL_BANDS.get(destination, (0, 0))[1] > current_band[1]
            )
        if candidates:
            candidates = sorted(
                candidates,
                key=lambda location: LOCATION_LEVEL_BANDS.get(location, (0, 0))[1],
                reverse=True,
            )
            for destination in candidates:
                moved = await road.travel_route(actor, destination)
                if moved is not None:
                    moved_view = await road.resume(actor)
                    if moved_view is not None and moved_view.hunt_enabled:
                        return moved_view
                    break
            else:
                raise AssertionError(f"nenhuma rota de Caçada acessível: {view!r}")
            continue
        # At the regional level cap, retain a valid local profile so the
        # level-21 exit gate can be tested without opening another region.
        if view.hunt_enabled:
            return view
        raise AssertionError(f"nenhum Local de Caçada legitimamente acessível: {view!r}")
    raise AssertionError("não foi possível alcançar um Local de Caçada elegível")


async def _hunt_to_level(road, driver, actor, target_level, counts):
    """Use public Manual Hunt and natural simulated Vigor for any level gate."""
    for attempt in range(1, 1201):
        character = await _character(road.sessions, actor)
        assert character is not None
        if character.level >= target_level:
            print(
                f"VDE_LEVEL_GATE Nv.{target_level} reached | "
                f"actual=Nv.{character.level} xp={character.xp} "
                f"hunts={counts['hunts']}",
                flush=True,
            )
            return
        await _huntable_location(road, actor)
        await driver.clock.wait_for_vigor(
            road.sessions,
            actor,
            2,
            f"Vales offline natural regeneration before hunt {counts['hunts'] + 1}",
        )
        queued = await road.start_hunt(actor)
        if queued is None or queued.kind != "hunt_queue" or queued.pvpve_queue_id is None:
            raise AssertionError(
                f"Caçada pública indisponível ao buscar Nv.{target_level}: {queued!r}"
            )
        counts["hunts"] += 1
        if counts["hunts"] % 25 == 0:
            character = await _character(road.sessions, actor)
            assert character is not None
            print(
                f"VDE_PROGRESS hunts={counts['hunts']} level={character.level} "
                f"xp={character.xp} target={target_level}",
                flush=True,
            )
        fight = await road.pvpve.continue_queue(actor, queued.pvpve_queue_id)
        if fight is not None and fight.kind == "hunt_defeat":
            counts["hunt_defeats"] = counts.get("hunt_defeats", 0) + 1
            await road.acknowledge_defeat(actor)
            continue
        if fight is None or fight.kind != "combat" or fight.combat is None:
            raise AssertionError(f"PvPvE sem rival não seguiu para PvE: {fight!r}")
        outcome = await driver.combat_to_result(
            fight,
            lambda current, action: road.action(
                actor,
                current.activity_id,
                current.combat.version,
                action,
            ),
            lambda: RoadService(road.sessions, "ocaso").resume(actor),
            label=f"Vales · Caçada de progressão {attempt}",
            max_actions=300,
        )
        if outcome.kind == "hunt_victory":
            await road.acknowledge_result(actor)
        elif outcome.kind == "hunt_defeat":
            await road.acknowledge_defeat(actor)
        else:
            raise AssertionError(f"resultado inesperado de Caçada: {outcome!r}")
    character = await _character(road.sessions, actor)
    raise AssertionError(
        f"Nv.{target_level} exigiu mais de 1200 Caçadas públicas; "
        f"estado={character!r}\n{driver.diagnostic()}"
    )


async def _explore_unique(road, driver, monkeypatch, actor, key):
    view = await road.resume(actor)
    assert view is not None and view.explore_enabled, (
        f"Desbravar indisponível para {key}: {view!r}"
    )
    hunt_profile = hunt_profile_for_location(view.location)
    assert hunt_profile is not None, f"Local sem perfil canônico: {view.location!r}"
    local_profile = EXPLORATION_PROFILES[hunt_profile.local_id]
    result_definition = next(item for item in local_profile.results if item.key == key)
    assert result_definition.unique

    # Deterministic test RNG selects a source-defined eligible result. The
    # actual RoadService still creates and settles the persisted attempt.
    monkeypatch.setattr(
        road_application,
        "_explore_result",
        lambda *_args, **_kwargs: (
            result_definition.category,
            result_definition.result_id,
            result_definition.text,
        ),
    )
    driver.clock.advance(300, f"Desbravar cooldown · {key}")
    assert await road.prepare_explore(actor) is not None
    result = await road.explore(actor)
    assert result is not None and result.result_id == result_definition.result_id
    await road.acknowledge_result(actor, result.attempt_id)
    return result


async def _round_trip_snapshot(driver, label):
    await driver.snapshot(label)
    print(f"VDE_MILESTONE {label}", flush=True)


