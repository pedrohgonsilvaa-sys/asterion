"""Transactional equipment modifications backed by the existing item instance."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.combat_configuration_guard import (
    CombatConfigurationLocked,
    lock_for_combat_configuration_mutation,
)
from asterion.application.equipment_configuration import (
    build_equipment_configuration,
    hp_after_equipment_change,
    load_equipment_configuration,
    reconcile_character_hp,
    resolve_character_combat_stats,
)
from asterion.application.equipment_view import EquipmentItemView, EquipmentViewService
from asterion.application.guild_works import character_work_levels
from asterion.application.inventory_capacity import inventory_capacity, inventory_slots
from asterion.application.professions import ProfessionService
from asterion.domain.dungeons import (
    catalyst_material_id,
    fragment_material_id,
    legacy_fragment_material_id,
)
from asterion.domain.economy import ceil_crowns
from asterion.domain.engagement import supply_for
from asterion.domain.equipment import assignment_for_item_slot, parse_equipment_slot
from asterion.domain.equipment_modifications import (
    ENCHANTMENT_FAMILIES,
    added_secondary,
    component_potency,
    dismantle_quantities,
    effective_enchantment_potency,
    enchantment_compatible,
    enchantment_potency_for,
    enhancement_crown_cost,
    enhancement_fragment_cost,
    equipment_grade,
    reroll_candidates,
    reroll_crown_cost,
    reroll_secondary,
    rune_compatible,
)
from asterion.domain.equipment_stats import (
    equipment_stat_contribution,
    item_snapshot_from_persisted,
)
from asterion.domain.guild_works import discounted
from asterion.domain.item_passives import (
    CHOOSER_KEY,
    OPTIONS_KEY,
    PASSIVE_BY_ID,
)
from asterion.domain.npc_shop import recipe_fee, region_name_of_level
from asterion.domain.professions import (
    ELEVATION_TARGET,
    HIGH_REQUIREMENTS,
    MATERIAL_NAMES,
    RARITY_REQUIREMENTS,
    RECIPE_BY_ID,
    MaterialRequirement,
    elevation_materials,
    elevation_recipe,
    equipment_profession,
    fee_discount,
    region_core_ids,
    split_region_cores,
)
from asterion.domain.region_hubs import HUB_LABELS
from asterion.domain.regional_equipment import REGION_KEY_BY_DISPLAY
from asterion.infrastructure.db.models import (
    Character,
    CharacterEquipmentSlot,
    CharacterProfession,
    DungeonRun,
    DungeonRunMember,
    EquipmentItem,
    MaterialStack,
    RuneStack,
    WorldState,
)

# Forja Pública (decisão do autor 2026-12-31): fator sobre C(n), n = nível da peça.
FORGE_RUNE_INSTALL_FACTOR = Decimal(1)
FORGE_RUNE_REMOVE_FACTOR = Decimal("0.5")
FORGE_ENCHANT_FACTOR = Decimal("1.5")
# Aprimorar e Reroll na Forja Pública: 3 vezes o custo que o Serviço de jogador cobra.
FORGE_UPGRADE_FACTOR = 3


def forge_cost(factor: Decimal, item_level: int) -> int:
    return ceil_crowns(factor, item_level)


class EquipmentModificationRejected(ValueError):
    """A stale, invalid or unaffordable equipment mutation was rejected."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class OperationPreview:
    item: EquipmentItemView
    item_version: int
    combat_configuration_version: int
    available: bool
    reason: str | None
    details: dict[str, Any]


class EquipmentModificationService:
    """One lock, item-local revision and configuration reconciliation for C2."""

    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        self.sessions = sessions
        self.server_id = server_id
        self.views = EquipmentViewService(sessions, server_id)

    async def enhancement_preview(self, actor: int, item_id: UUID) -> OperationPreview | None:
        async with self.sessions() as session:
            context = await self._read_context(session, actor, item_id)
            if context is None:
                return None
            character, item, equipped = context
            payload = dict(item.payload or {})
            current = int(payload.get("enhancement", 0))
            target = current + 1
            if current >= 10:
                return await self._preview(
                    session, character, item, equipped, False, "MAX_ENHANCEMENT", {}
                )
            fragment_id = fragment_material_id(item.item_level)
            required = enhancement_fragment_cost(item.slot, target)
            owned = await self._material_total(session, character.id, fragment_id)
            owned += await self._legacy_fragments(session, character.id, item.item_level)
            cost = FORGE_UPGRADE_FACTOR * await self.enhancement_tax(session, character, item)
            now = self._contribution(item, payload)
            next_payload = {**payload, "enhancement": target}
            next_stats = self._contribution(item, next_payload)
            reason = None
            if await self._mutation_blocked(session, character.id):
                reason = "FOREGROUND"
            elif owned < required:
                reason = "FRAGMENTS"
            elif character.crowns < cost:
                reason = "CROWNS"
            return await self._preview(
                session,
                character,
                item,
                equipped,
                reason is None,
                reason,
                {
                    "target_enhancement": target,
                    "current_contribution": now,
                    "next_contribution": next_stats,
                    "fragment_id": fragment_id,
                    "fragment_owned": owned,
                    "fragment_required": required,
                    "crown_cost": cost,
                    "crowns_owned": character.crowns,
                },
            )

    async def runes(
        self, actor: int, item_id: UUID, affinity: str = "A"
    ) -> OperationPreview | None:
        async with self.sessions() as session:
            context = await self._read_context(session, actor, item_id)
            if context is None:
                return None
            character, item, equipped = context
            if affinity not in self._affinities(item):
                return await self._preview(
                    session, character, item, equipped, False, "AFFINITY", {}
                )
            current = self._installed_rune(item, affinity)
            stacks = (
                await session.scalars(
                    select(RuneStack)
                    .where(RuneStack.character_id == character.id, RuneStack.quantity > 0)
                    .order_by(RuneStack.family, RuneStack.rarity, RuneStack.grade, RuneStack.id)
                )
            ).all()
            candidates = [
                self._rune_data(row)
                for row in stacks
                if row.grade <= equipment_grade(item.item_level)
                and rune_compatible(item.slot, row.family, affinity)
            ]
            can_remove = current is not None and await self._rune_return_fits(
                session, character.id, current, release_stack=False
            )
            reason = "FOREGROUND" if await self._mutation_blocked(session, character.id) else None
            return await self._preview(
                session,
                character,
                item,
                equipped,
                reason is None,
                reason,
                {
                    "affinity": affinity,
                    "current": current,
                    "candidates": candidates,
                    "can_remove": can_remove,
                    "remove_cost": forge_cost(FORGE_RUNE_REMOVE_FACTOR, item.item_level),
                    "wallet": character.crowns,
                },
            )

    async def rune_preview(
        self, actor: int, item_id: UUID, affinity: str, stack_id: UUID
    ) -> OperationPreview | None:
        view = await self.runes(actor, item_id, affinity)
        if view is None:
            return None
        candidate = next(
            (row for row in view.details.get("candidates", ()) if row["stack_id"] == stack_id), None
        )
        if candidate is None:
            return OperationPreview(
                view.item,
                view.item_version,
                view.combat_configuration_version,
                False,
                "RUNE_UNAVAILABLE",
                {"affinity": affinity},
            )
        async with self.sessions() as session:
            character_id = await self._character_id(session, actor)
            release = candidate["quantity"] == 1
            fits = await self._rune_return_fits(
                session, character_id, view.details.get("current"), release_stack=release
            )
        cost = forge_cost(FORGE_RUNE_INSTALL_FACTOR, view.item.item_level)
        reason = view.reason or (None if fits else "INVENTORY_FULL")
        if reason is None and view.details["wallet"] < cost:
            reason = "CROWNS"
        return OperationPreview(
            view.item,
            view.item_version,
            view.combat_configuration_version,
            reason is None,
            reason,
            {
                "affinity": affinity,
                "current": view.details["current"],
                "candidate": candidate,
                "replacement": view.details["current"] is not None,
                "crown_cost": cost,
            },
        )

    async def _enchantment_stacks(self, session, character, item) -> list[RuneStack]:
        """Encantamentos na bolsa (v1.4): pilhas de ``rune_stacks`` com nome de Encantamento."""
        rows = (
            await session.scalars(
                select(RuneStack)
                .where(
                    RuneStack.character_id == character.id,
                    RuneStack.quantity > 0,
                    RuneStack.family.in_(tuple(ENCHANTMENT_FAMILIES)),
                )
                .order_by(RuneStack.family, RuneStack.rarity, RuneStack.grade, RuneStack.id)
            )
        ).all()
        return [
            row
            for row in rows
            if row.grade <= equipment_grade(item.item_level)
            and enchantment_compatible(item.slot, row.family)
        ]

    def _enchantment_candidate(self, item, row: RuneStack) -> dict[str, Any]:
        return {
            # ``recipe_id`` guarda o id da pilha: é a chave que as telas já usam.
            "recipe_id": str(row.id),
            "name": row.family,
            "rarity": row.rarity,
            "grade": row.grade,
            "stat": ENCHANTMENT_FAMILIES[row.family],
            "potency": effective_enchantment_potency(
                item.slot, row.family, row.rarity, row.grade
            ),
            "quantity": row.quantity,
            "bound": row.bound,
            "craftable": True,
        }

    async def enchantments(self, actor: int, item_id: UUID) -> OperationPreview | None:
        async with self.sessions() as session:
            context = await self._read_context(session, actor, item_id)
            if context is None:
                return None
            character, item, equipped = context
            stacks = await self._enchantment_stacks(session, character, item)
            candidates = [self._enchantment_candidate(item, row) for row in stacks]
            reason = "FOREGROUND" if await self._mutation_blocked(session, character.id) else None
            if reason is None and not await self._safe_location(session, character.id):
                reason = "LOCATION"
            return await self._preview(
                session,
                character,
                item,
                equipped,
                reason is None,
                reason,
                {
                    "current": (item.payload or {}).get("enchantment"),
                    "candidates": candidates,
                },
            )

    @staticmethod
    def _enchantment_token(stack: RuneStack, item: EquipmentItem) -> str:
        parts = [
            str(stack.id),
            str(stack.quantity),
            str(int(stack.bound)),
            str(item.id),
            str((item.payload or {}).get("item_version", 0)),
        ]
        return sha256("|".join(parts).encode()).hexdigest()[:8]

    async def enchantment_preview(
        self, actor: int, item_id: UUID, recipe_id: str
    ) -> OperationPreview | None:
        """``recipe_id`` é o id da pilha de Encantamento na bolsa (v1.4)."""
        async with self.sessions() as session:
            context = await self._read_context(session, actor, item_id)
            if context is None:
                return None
            character, item, equipped = context
            try:
                stack_id = UUID(recipe_id)
            except ValueError:
                stack_id = None
            stack = (
                await session.scalar(
                    select(RuneStack).where(
                        RuneStack.id == stack_id, RuneStack.character_id == character.id
                    )
                )
                if stack_id is not None
                else None
            )
            if stack is None or stack.quantity <= 0 or stack.family not in ENCHANTMENT_FAMILIES:
                return await self._preview(
                    session, character, item, equipped, False, "RECIPE", {}
                )
            reason = None
            if await self._mutation_blocked(session, character.id):
                reason = "FOREGROUND"
            elif not await self._safe_location(session, character.id):
                reason = "LOCATION"
            elif stack.grade > equipment_grade(item.item_level) or not enchantment_compatible(
                item.slot, stack.family
            ):
                reason = "INCOMPATIBLE"
            cost = forge_cost(FORGE_ENCHANT_FACTOR, item.item_level)
            if reason is None and character.crowns < cost:
                reason = "CROWNS"
            return await self._preview(
                session,
                character,
                item,
                equipped,
                reason is None,
                reason,
                {
                    "current": (item.payload or {}).get("enchantment"),
                    "candidate": self._enchantment_candidate(item, stack),
                    "materials": [],
                    "crown_cost": cost,
                    "result_bound": stack.bound or item.bound,
                    "token": self._enchantment_token(stack, item),
                },
            )

    async def reroll_preview(
        self, actor: int, item_id: UUID, index: int
    ) -> OperationPreview | None:
        async with self.sessions() as session:
            context = await self._read_context(session, actor, item_id)
            if context is None:
                return None
            character, item, equipped = context
            payload = item.payload or {}
            secondaries = payload.get("secondaries", [])
            possible = reroll_candidates(item.slot, secondaries, index)
            cost = FORGE_UPGRADE_FACTOR * self.reroll_tax(item)
            reason = None
            if await self._mutation_blocked(session, character.id):
                reason = "FOREGROUND"
            elif not possible:
                reason = "NO_CANDIDATES"
            elif character.crowns < cost:
                reason = "CROWNS"
            return await self._preview(
                session,
                character,
                item,
                equipped,
                reason is None,
                reason,
                {
                    "index": index,
                    "current": secondaries[index] if 0 <= index < len(secondaries) else None,
                    "possible": tuple(possible),
                    "crown_cost": cost,
                    "crowns_owned": character.crowns,
                },
            )

    async def _elevation(
        self, session, character, item, *, lock: bool = False, crafter_id: UUID | None = None
    ) -> tuple[str | None, dict[str, Any]]:
        """``crafter_id`` é o artesão no Serviço; na Forja, o próprio dono da peça."""
        crafter_id = crafter_id or character.id
        """Motivo que impede elevar (ou ``None``) e o que a tela mostra."""
        rarity = item.rarity
        target = ELEVATION_TARGET.get(rarity)
        payload = item.payload or {}
        if target is None:
            return "ELEVATION_LIMIT", {}
        recipe = elevation_recipe(
            item.item_name, payload.get("template_id"), item.slot, item.item_level, target
        )
        if recipe is None:
            return "ELEVATION_LIMIT", {}
        required_level = HIGH_REQUIREMENTS.get(target) or RARITY_REQUIREMENTS[target]
        statement = select(CharacterProfession).where(
            CharacterProfession.character_id == crafter_id,
            CharacterProfession.profession_id == recipe.profession_id,
        )
        profession = await session.scalar(statement.with_for_update() if lock else statement)
        materials = elevation_materials(recipe, item.item_level)
        cores = tuple(
            MaterialRequirement(core, 1)
            for region in ("tdo", "vde", "nareth", "varzeas", "altos", "confins")
            if any(line.material_id in region_core_ids(region) for line in materials)
            for core in region_core_ids(region)
        )
        held, _bound = await self._ingredient_preview(session, character.id, cores, lock=lock)
        materials = split_region_cores(
            materials, {row["material_id"]: row["owned"] for row in held}
        )
        ingredients, _bound = await self._ingredient_preview(
            session, character.id, materials, lock=lock
        )
        discount = (await character_work_levels(session, character.id)).recipe_discount
        if profession is not None:
            discount += fee_discount(profession.level, profession.slot)
        cost = recipe_fee(recipe, item.item_level, discount)
        extra = added_secondary(
            str(item.id), item.slot, target, item.item_level, payload.get("secondaries", [])
        )
        details = {
            "target_rarity": target,
            "recipe": recipe,
            "profession_id": recipe.profession_id,
            "required_level": required_level,
            "ingredients": ingredients,
            "crown_cost": cost,
            "crowns_owned": character.crowns,
            "new_secondary": extra,
            "token": self._ingredient_token(
                ingredients, f"elevate:{target}:{cost}", item, character
            ),
        }
        reason = None
        if profession is None or profession.level < required_level:
            reason = "PROFESSION_LEVEL"
        elif any(row["owned"] < row["required"] for row in ingredients):
            reason = "MATERIALS"
        elif character.crowns < cost:
            reason = "CROWNS"
        return reason, details

    async def elevation_preview(self, actor: int, item_id: UUID) -> OperationPreview | None:
        """Elevar raridade: um degrau por vez, do Comum ao Mítico."""
        async with self.sessions() as session:
            context = await self._read_context(session, actor, item_id)
            if context is None:
                return None
            character, item, equipped = context
            reason, details = await self._elevation(session, character, item)
            if await self._mutation_blocked(session, character.id):
                reason = "FOREGROUND"
            elif reason is None and not await self._safe_location(session, character.id):
                reason = "LOCATION"
            return await self._preview(
                session, character, item, equipped, reason is None, reason, details
            )

    async def elevate(
        self,
        actor: int,
        item_id: UUID,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
        expected_preview_token: str,
    ) -> int | None:
        """Sobe a raridade na própria peça e devolve o PXP ganho. Nunca falha por sorte.

        Aprimoramento, Runas, Encantamento, atributos, passiva e vínculo continuam.
        """
        async with self.sessions.begin() as session:
            context = await self._locked_context(
                session, actor, item_id, expected_item_version, expected_configuration_version
            )
            if context is None:
                return None
            character, item, equipped = context
            await self._require_safe_location(session, character.id)
            reason, details = await self._elevation(session, character, item, lock=True)
            if reason is not None:
                raise EquipmentModificationRejected(reason)
            if details["token"] != expected_preview_token:
                raise EquipmentModificationRejected("STALE")
            character.crowns -= details["crown_cost"]
            await self.elevate_locked(session, character, item, equipped, details)
            recipe = details["recipe"]
            progress = await ProfessionService(
                self.sessions, self.server_id
            ).progress_after_craft(
                session, character, recipe.profession_id, recipe.required_level, recipe.grade
            )
            return progress[2] if progress is not None else 0

    async def choose_passive(
        self,
        actor: int,
        item_id: UUID,
        index: int,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
    ) -> str | None:
        """Mestria (Ofício 30): quem fabricou escolhe 1 das 3 passivas, uma única vez."""
        async with self.sessions.begin() as session:
            context = await self._locked_context(
                session, actor, item_id, expected_item_version, expected_configuration_version
            )
            if context is None:
                return None
            character, item, equipped = context
            payload = dict(item.payload or {})
            options = payload.get(OPTIONS_KEY) or ()
            if payload.get(CHOOSER_KEY) != str(character.id) or not 0 <= index < len(options):
                raise EquipmentModificationRejected("PASSIVE_CLOSED")
            old_configuration = await self._old_configuration(session, character, equipped)
            payload["passive_id"] = options[index]
            payload.pop(OPTIONS_KEY)
            payload.pop(CHOOSER_KEY)
            self._save_payload(item, payload)
            await self._update_active_configuration(session, character, equipped, old_configuration)
            return PASSIVE_BY_ID[options[index]].name

    async def dismantle_preview(self, actor: int, item_id: UUID) -> OperationPreview | None:
        async with self.sessions() as session:
            context = await self._read_context(session, actor, item_id)
            if context is None:
                return None
            character, item, equipped = context
            materials = self._dismantle_materials(item)
            reason = None
            if await self._mutation_blocked(session, character.id):
                reason = "FOREGROUND"
            elif equipped:
                reason = "EQUIPPED"
            elif (item.payload or {}).get("favorite"):
                reason = "FAVORITE"
            elif (item.payload or {}).get("locked"):
                reason = "LOCKED"
            elif self._has_rune(item):
                reason = "EXTRACT_RUNES"
            elif not await self._materials_fit_after_dismantle(
                session, character.id, materials, item.bound
            ):
                reason = "INVENTORY_FULL"
            return await self._preview(
                session,
                character,
                item,
                equipped,
                reason is None,
                reason,
                {
                    "materials": [
                        {
                            "name": MATERIAL_NAMES.get(mid, mid),
                            "material_id": mid,
                            "quantity": amount,
                            "bound": item.bound,
                        }
                        for mid, amount in materials
                    ],
                    "needs_mythic_confirmation": item.rarity.casefold() in {"mítico", "mythic"},
                },
            )

    async def enhance(
        self,
        actor: int,
        item_id: UUID,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
    ) -> OperationPreview | None:
        async with self.sessions.begin() as session:
            context = await self._locked_context(
                session, actor, item_id, expected_item_version, expected_configuration_version
            )
            if context is None:
                return None
            character, item, equipped = context
            if int((item.payload or {}).get("enhancement", 0)) >= 10:
                raise EquipmentModificationRejected("MAX_ENHANCEMENT")
            tax = await self.enhancement_tax(session, character, item)
            self._charge(character, FORGE_UPGRADE_FACTOR * tax)
            await self.enhance_locked(session, character, item, equipped)
        return await self.enhancement_preview(actor, item_id)

    async def install_rune(
        self,
        actor: int,
        item_id: UUID,
        affinity: str,
        stack_id: UUID,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
    ) -> OperationPreview | None:
        async with self.sessions.begin() as session:
            context = await self._locked_context(
                session, actor, item_id, expected_item_version, expected_configuration_version
            )
            if context is None:
                return None
            character, item, equipped = context
            self._charge(character, forge_cost(FORGE_RUNE_INSTALL_FACTOR, item.item_level))
            await self.install_rune_locked(session, character, item, equipped, affinity, stack_id)
        return await self.runes(actor, item_id, affinity)

    async def remove_rune(
        self,
        actor: int,
        item_id: UUID,
        affinity: str,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
    ) -> OperationPreview | None:
        async with self.sessions.begin() as session:
            context = await self._locked_context(
                session, actor, item_id, expected_item_version, expected_configuration_version
            )
            if context is None:
                return None
            character, item, equipped = context
            self._charge(character, forge_cost(FORGE_RUNE_REMOVE_FACTOR, item.item_level))
            await self.remove_rune_locked(session, character, item, equipped, affinity)
        return await self.runes(actor, item_id, affinity)

    async def apply_enchantment(
        self,
        actor: int,
        item_id: UUID,
        recipe_id: str,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
        expected_preview_token: str,
    ) -> OperationPreview | None:
        """Encaixa 1 Encantamento da bolsa no equipamento (v1.4). O anterior é destruído."""
        async with self.sessions.begin() as session:
            context = await self._locked_context(
                session, actor, item_id, expected_item_version, expected_configuration_version
            )
            if context is None:
                return None
            character, item, equipped = context
            await self._require_safe_location(session, character.id)
            try:
                stack_id = UUID(recipe_id)
            except ValueError as exc:
                raise EquipmentModificationRejected("RECIPE") from exc
            stack = await self.lock_enchantment_stack(session, character, item, stack_id)
            if self._enchantment_token(stack, item) != expected_preview_token:
                raise EquipmentModificationRejected("STALE")
            self._charge(character, forge_cost(FORGE_ENCHANT_FACTOR, item.item_level))
            await self.apply_stack_locked(session, character, item, equipped, stack)
        return await self.enchantments(actor, item_id)

    # ------------------------------------- mudanças com as linhas já travadas
    # Usadas pela Forja Pública (acima) e pelos Serviços de outro jogador
    # (application/craft_service_works.py). Quem chama cobra e trava o Personagem e a peça.

    @staticmethod
    def _charge(character: Character, cost: int) -> None:
        # Falha depois disto desfaz a transação inteira, Coroas inclusive.
        if character.crowns < cost:
            raise EquipmentModificationRejected("CROWNS")
        character.crowns -= cost

    async def install_rune_locked(
        self, session, character, item, equipped, affinity: str, stack_id: UUID
    ) -> dict[str, Any]:
        if affinity not in self._affinities(item):
            raise EquipmentModificationRejected("AFFINITY")
        stack = await session.scalar(
            select(RuneStack)
            .where(RuneStack.id == stack_id, RuneStack.character_id == character.id)
            .with_for_update()
        )
        if stack is None or stack.quantity <= 0:
            raise EquipmentModificationRejected("RUNE_UNAVAILABLE")
        if stack.grade > equipment_grade(item.item_level) or not rune_compatible(
            item.slot, stack.family, affinity
        ):
            raise EquipmentModificationRejected("INCOMPATIBLE")
        old = self._installed_rune(item, affinity)
        new = self._rune_data(stack)
        if old is not None and self._same_rune(old, new):
            raise EquipmentModificationRejected("SAME_RUNE")
        if not await self._rune_return_fits(
            session, character.id, old, release_stack=stack.quantity == 1
        ):
            raise EquipmentModificationRejected("INVENTORY_FULL")
        old_configuration = await self._old_configuration(session, character, equipped)
        stack.quantity -= 1
        if stack.quantity == 0:
            await session.delete(stack)
            await session.flush()
        if old is not None:
            await self._put_rune(session, character.id, old)
        payload = dict(item.payload or {})
        self._set_installed_rune(
            payload,
            item,
            affinity,
            {key: new[key] for key in ("family", "rarity", "grade", "potency", "bound")},
        )
        self._save_payload(item, payload)
        await self._update_active_configuration(session, character, equipped, old_configuration)
        return new

    async def remove_rune_locked(
        self, session, character, item, equipped, affinity: str
    ) -> dict[str, Any]:
        if affinity not in self._affinities(item):
            raise EquipmentModificationRejected("AFFINITY")
        old = self._installed_rune(item, affinity)
        if old is None:
            raise EquipmentModificationRejected("NO_RUNE")
        if not await self._rune_return_fits(session, character.id, old, release_stack=False):
            raise EquipmentModificationRejected("INVENTORY_FULL")
        old_configuration = await self._old_configuration(session, character, equipped)
        await self._put_rune(session, character.id, old)
        payload = dict(item.payload or {})
        self._set_installed_rune(payload, item, affinity, None)
        self._save_payload(item, payload)
        await self._update_active_configuration(session, character, equipped, old_configuration)
        return old

    async def lock_enchantment_stack(self, session, character, item, stack_id: UUID) -> RuneStack:
        stack = await session.scalar(
            select(RuneStack)
            .where(RuneStack.id == stack_id, RuneStack.character_id == character.id)
            .with_for_update()
        )
        if stack is None or stack.quantity <= 0 or stack.family not in ENCHANTMENT_FAMILIES:
            raise EquipmentModificationRejected("RECIPE")
        if stack.grade > equipment_grade(item.item_level) or not enchantment_compatible(
            item.slot, stack.family
        ):
            raise EquipmentModificationRejected("INCOMPATIBLE")
        return stack

    async def apply_stack_locked(self, session, character, item, equipped, stack) -> None:
        family, rarity, grade, bound = stack.family, stack.rarity, stack.grade, stack.bound
        stack.quantity -= 1
        if stack.quantity == 0:
            await session.delete(stack)
            await session.flush()
        await self.apply_enchantment_locked(
            session, character, item, equipped, family, rarity, grade, bound
        )

    async def apply_enchantment_locked(
        self, session, character, item, equipped, family, rarity, grade, bound
    ) -> None:
        """Grava o Encantamento na peça; o anterior é destruído."""
        old_configuration = await self._old_configuration(session, character, equipped)
        payload = dict(item.payload or {})
        payload["enchantment"] = {
            "enchantment_id": family,
            "name": family,
            "family": family,
            "rarity": rarity,
            "grade": grade,
            "potency": enchantment_potency_for(family, rarity, grade),
            "bound": bound,
        }
        for recipe in RECIPE_BY_ID.values():
            if (
                recipe.output_kind == "enchantment"
                and recipe.name == family
                and recipe.rarity == rarity
                and recipe.grade == grade
            ):
                payload["enchantment"]["enchantment_id"] = recipe.recipe_id
                if recipe.output_id and recipe.output_id.startswith("enchant."):
                    payload["enchantment"]["effect_id"] = recipe.output_id
                break
        if bound:
            item.bound = True
            payload["bound"] = True
        self._save_payload(item, payload)
        await self._update_active_configuration(session, character, equipped, old_configuration)

    async def enhancement_tax(self, session, character, item) -> int:
        """Custo base do próximo aprimoramento: a taxa do Serviço."""
        target = int((item.payload or {}).get("enhancement", 0)) + 1
        return discounted(
            enhancement_crown_cost(item.item_level, item.slot, item.rarity, target),
            (await character_work_levels(session, character.id)).enhancement_discount,
        )

    async def enhancement_fragments(self, session, character, item) -> tuple[int, int]:
        """``(precisa, tem)`` de Fragmentos para o próximo aprimoramento."""
        target = int((item.payload or {}).get("enhancement", 0)) + 1
        owned = await self._material_total(
            session, character.id, fragment_material_id(item.item_level)
        )
        owned += await self._legacy_fragments(session, character.id, item.item_level)
        return enhancement_fragment_cost(item.slot, target), owned

    async def enhance_locked(self, session, character, item, equipped) -> int:
        """Gasta os Fragmentos e sobe 1 etapa; as Coroas são de quem chama."""
        payload = dict(item.payload or {})
        target = int(payload.get("enhancement", 0)) + 1
        if target > 10:
            raise EquipmentModificationRejected("MAX_ENHANCEMENT")
        required = enhancement_fragment_cost(item.slot, target)
        old_configuration = await self._old_configuration(session, character, equipped)
        # O Pó antigo (id do Ocaso nos Graus II a IV) é gasto primeiro.
        legacy = min(
            required, await self._legacy_fragments(session, character.id, item.item_level)
        )
        if legacy:
            await self._consume_material(
                session, character.id, legacy_fragment_material_id(item.item_level), legacy
            )
        if required > legacy:
            await self._consume_material(
                session, character.id, fragment_material_id(item.item_level), required - legacy
            )
        payload["enhancement"] = target
        self._save_payload(item, payload)
        await self._update_active_configuration(session, character, equipped, old_configuration)
        return target

    @staticmethod
    def reroll_tax(item) -> int:
        return reroll_crown_cost(item.item_level, int((item.payload or {}).get("reroll_count", 0)))

    async def reroll_locked(self, session, character, item, equipped, index: int):
        payload = dict(item.payload or {})
        secondaries = list(payload.get("secondaries", []))
        if not reroll_candidates(item.slot, secondaries, index):
            raise EquipmentModificationRejected("NO_CANDIDATES")
        count = int(payload.get("reroll_count", 0))
        old_configuration = await self._old_configuration(session, character, equipped)
        replacement = reroll_secondary(
            str(item.id),
            item.slot,
            item.rarity,
            item.item_level,
            secondaries,
            index,
            count + 1,
        )
        secondaries[index] = replacement
        payload["secondaries"] = secondaries
        payload["reroll_count"] = count + 1
        self._save_payload(item, payload)
        await self._update_active_configuration(session, character, equipped, old_configuration)
        return replacement

    async def elevate_locked(self, session, character, item, equipped, details) -> None:
        old_configuration = await self._old_configuration(session, character, equipped)
        for ingredient in details["ingredients"]:
            await self._consume_exact_stacks(session, ingredient["stacks"])
        payload = dict(item.payload or {})
        if details["new_secondary"] is not None:
            payload["secondaries"] = [*payload.get("secondaries", []), details["new_secondary"]]
        item.rarity = payload["rarity"] = details["target_rarity"]
        self._save_payload(item, payload)
        await self._update_active_configuration(session, character, equipped, old_configuration)

    async def reroll(
        self,
        actor: int,
        item_id: UUID,
        index: int,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
    ) -> OperationPreview | None:
        async with self.sessions.begin() as session:
            context = await self._locked_context(
                session, actor, item_id, expected_item_version, expected_configuration_version
            )
            if context is None:
                return None
            character, item, equipped = context
            self._charge(character, FORGE_UPGRADE_FACTOR * self.reroll_tax(item))
            await self.reroll_locked(session, character, item, equipped, index)
        return await self.reroll_preview(actor, item_id, index)

    async def dismantle(
        self,
        actor: int,
        item_id: UUID,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
        confirm_mythic: bool = False,
    ) -> None:
        async with self.sessions.begin() as session:
            context = await self._locked_context(
                session, actor, item_id, expected_item_version, expected_configuration_version
            )
            if context is None:
                raise EquipmentModificationRejected("ITEM_UNAVAILABLE")
            character, item, equipped = context
            payload = item.payload or {}
            if equipped:
                raise EquipmentModificationRejected("EQUIPPED")
            if payload.get("favorite"):
                raise EquipmentModificationRejected("FAVORITE")
            if payload.get("locked"):
                raise EquipmentModificationRejected("LOCKED")
            if self._has_rune(item):
                raise EquipmentModificationRejected("EXTRACT_RUNES")
            if item.rarity.casefold() in {"mítico", "mythic"} and not confirm_mythic:
                raise EquipmentModificationRejected("CONFIRM_MYTHIC")
            materials = self._dismantle_materials(item)
            if not await self._materials_fit_after_dismantle(
                session, character.id, materials, item.bound
            ):
                raise EquipmentModificationRejected("INVENTORY_FULL")
            old_configuration = await self._old_configuration(session, character, equipped)
            if equipped:
                # Validate the complete final equipment arrangement before touching
                # the slot or inventory rows. This is the same validator used by
                # equip/unequip, including level, 2H and Mythic invariants.
                rows = list(
                    (
                        await session.scalars(
                            select(CharacterEquipmentSlot)
                            .where(CharacterEquipmentSlot.character_id == character.id)
                            .with_for_update()
                        )
                    ).all()
                )
                remaining_ids = [
                    row.equipment_item_id for row in rows if row.equipment_item_id != item.id
                ]
                remaining = (
                    list(
                        (
                            await session.scalars(
                                select(EquipmentItem)
                                .where(
                                    EquipmentItem.id.in_(remaining_ids),
                                    EquipmentItem.character_id == character.id,
                                )
                                .with_for_update()
                            )
                        ).all()
                    )
                    if remaining_ids
                    else []
                )
                by_id = {row.id: row for row in remaining}
                if len(by_id) != len(remaining_ids):
                    raise EquipmentModificationRejected("INVALID_CONFIGURATION")
                final = [
                    (parse_equipment_slot(row.slot), by_id[row.equipment_item_id])
                    for row in rows
                    if row.equipment_item_id != item.id
                ]
                if any(slot is None for slot, _ in final):
                    raise EquipmentModificationRejected("INVALID_CONFIGURATION")
                build_equipment_configuration(
                    character,
                    final,
                    version=character.combat_configuration_version + 1,
                    talent_choices=old_configuration.talent_choices,
                )
                target_slot = next((row for row in rows if row.equipment_item_id == item.id), None)
                if target_slot is None:
                    raise EquipmentModificationRejected("INVALID_CONFIGURATION")
                await session.delete(target_slot)
                await session.flush()
            await session.delete(item)
            await session.flush()
            for material_id, quantity in materials:
                await self._put_material(session, character.id, material_id, quantity, item.bound)
            await self._update_active_configuration(session, character, equipped, old_configuration)

    async def set_favorite(
        self,
        actor: int,
        item_id: UUID,
        value: bool,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
    ) -> OperationPreview | None:
        return await self._set_flag(
            actor, item_id, "favorite", value, expected_item_version, expected_configuration_version
        )

    async def set_locked(
        self,
        actor: int,
        item_id: UUID,
        value: bool,
        *,
        expected_item_version: int,
        expected_configuration_version: int,
    ) -> OperationPreview | None:
        return await self._set_flag(
            actor, item_id, "locked", value, expected_item_version, expected_configuration_version
        )

    async def _set_flag(
        self,
        actor: int,
        item_id: UUID,
        key: str,
        value: bool,
        expected_item_version: int,
        expected_configuration_version: int,
    ) -> OperationPreview | None:
        async with self.sessions.begin() as session:
            context = await self._locked_context(
                session, actor, item_id, expected_item_version, expected_configuration_version
            )
            if context is None:
                return None
            character, item, _ = context
            payload = dict(item.payload or {})
            if bool(payload.get(key, False)) == value:
                return await self._preview(
                    session, character, item, None, True, None, {}
                )
            payload[key] = value
            self._save_payload(item, payload)
        return await self.dismantle_preview(actor, item_id)

    async def _read_context(
        self, session: AsyncSession, actor: int, item_id: UUID
    ) -> tuple[Character, EquipmentItem, Any] | None:
        character = await session.scalar(
            select(Character).where(
                Character.telegram_id == actor,
                Character.server_id == self.server_id,
            )
        )
        if character is None:
            return None
        item = await session.scalar(
            select(EquipmentItem).where(
                EquipmentItem.id == item_id,
                EquipmentItem.character_id == character.id,
            )
        )
        if item is None:
            return None
        equipped = await session.scalar(
            select(CharacterEquipmentSlot).where(
                CharacterEquipmentSlot.character_id == character.id,
                CharacterEquipmentSlot.equipment_item_id == item.id,
            )
        )
        return character, item, equipped

    async def _locked_context(
        self,
        session: AsyncSession,
        actor: int,
        item_id: UUID,
        expected_item_version: int,
        expected_configuration_version: int,
    ) -> tuple[Character, EquipmentItem, Any] | None:
        character_id = await self._character_id(session, actor)
        if character_id is None:
            return None
        try:
            character = await lock_for_combat_configuration_mutation(session, character_id)
        except CombatConfigurationLocked as exc:
            raise EquipmentModificationRejected("FOREGROUND") from exc
        if character is None:
            return None
        if await self._dungeon_active(session, character.id):
            raise EquipmentModificationRejected("FOREGROUND")
        item = await session.scalar(
            select(EquipmentItem)
            .where(
                EquipmentItem.id == item_id,
                EquipmentItem.character_id == character.id,
            )
            .with_for_update()
        )
        if item is None:
            return None
        if (
            character.combat_configuration_version != expected_configuration_version
            or self._item_version(item) != expected_item_version
        ):
            raise EquipmentModificationRejected("STALE")
        equipped = await session.scalar(
            select(CharacterEquipmentSlot)
            .where(
                CharacterEquipmentSlot.character_id == character.id,
                CharacterEquipmentSlot.equipment_item_id == item.id,
            )
            .with_for_update()
        )
        return character, item, equipped

    async def _preview(
        self,
        session: AsyncSession,
        character: Character,
        item: EquipmentItem,
        equipped: Any,
        available: bool,
        reason: str | None,
        details: dict[str, Any],
    ) -> OperationPreview:
        assignment = assignment_for_item_slot(item.slot)
        if assignment is None:
            raise EquipmentModificationRejected("INVALID_ITEM")
        slot = parse_equipment_slot(equipped.slot) if equipped is not None else None
        view = await self.views._item_view(session, item, slot, character.level)
        return OperationPreview(
            view,
            self._item_version(item),
            character.combat_configuration_version,
            available,
            reason,
            details,
        )

    @staticmethod
    def _item_version(item: EquipmentItem) -> int:
        return int((item.payload or {}).get("item_version", 0))

    @staticmethod
    def _save_payload(item: EquipmentItem, payload: dict[str, Any]) -> None:
        payload["item_version"] = int(payload.get("item_version", 0)) + 1
        item.payload = payload

    async def _character_id(self, session: AsyncSession, actor: int) -> UUID | None:
        return await session.scalar(
            select(Character.id).where(
                Character.telegram_id == actor,
                Character.server_id == self.server_id,
            )
        )

    @staticmethod
    async def _dungeon_active(session: AsyncSession, character_id: UUID) -> bool:
        return (
            await session.scalar(
                select(DungeonRun.id)
                .join(
                    DungeonRunMember,
                    DungeonRunMember.run_id == DungeonRun.id,
                )
                .where(
                    DungeonRunMember.character_id == character_id,
                    DungeonRunMember.status == "active",
                    DungeonRun.status == "active",
                )
                .limit(1)
            )
            is not None
        )

    async def _mutation_blocked(self, session: AsyncSession, character_id: UUID) -> bool:
        from asterion.application.combat_configuration_guard import (
            find_combat_configuration_blocker,
        )

        return await find_combat_configuration_blocker(
            session, character_id
        ) is not None or await self._dungeon_active(session, character_id)

    @staticmethod
    async def _safe_location(session: AsyncSession, character_id: UUID) -> bool:
        return (
            await session.scalar(
                select(WorldState.location).where(WorldState.character_id == character_id)
            )
            in HUB_LABELS
        )

    async def _require_safe_location(self, session: AsyncSession, character_id: UUID) -> None:
        if not await self._safe_location(session, character_id):
            raise EquipmentModificationRejected("LOCATION")

    async def _old_configuration(self, session, character, equipped):
        if equipped is None:
            return None
        old = await load_equipment_configuration(session, character)
        reconcile_character_hp(character, old)
        return old

    async def _update_active_configuration(self, session, character, equipped, old):
        if equipped is None:
            return
        if old is None:
            raise EquipmentModificationRejected("INVALID_CONFIGURATION")
        new = await load_equipment_configuration(session, character)
        stats = resolve_character_combat_stats(character, new)
        new_hp = hp_after_equipment_change(character, stats.hp)
        character.combat_configuration_version += 1
        character.max_hp = stats.hp
        character.hp = new_hp
        await session.flush()

    @staticmethod
    def _affinities(item: EquipmentItem) -> tuple[str, ...]:
        return ("A", "B") if item.slot == "2H" else ("A",)

    @staticmethod
    def _installed_rune(item: EquipmentItem, affinity: str) -> dict[str, Any] | None:
        payload = item.payload or {}
        if item.slot == "2H":
            return (payload.get("runes") or {}).get(affinity)
        return payload.get("rune") if affinity == "A" else None

    @staticmethod
    def _set_installed_rune(
        payload: dict[str, Any],
        item: EquipmentItem,
        affinity: str,
        rune: dict[str, Any] | None,
    ) -> None:
        if item.slot == "2H":
            runes = dict(payload.get("runes") or {})
            if rune is None:
                runes.pop(affinity, None)
            else:
                runes[affinity] = rune
            payload["runes"] = runes
        else:
            payload["rune"] = rune

    @classmethod
    def _has_rune(cls, item: EquipmentItem) -> bool:
        return any(
            cls._installed_rune(item, affinity) is not None for affinity in cls._affinities(item)
        )

    @staticmethod
    def _rune_data(row: RuneStack) -> dict[str, Any]:
        return {
            "stack_id": row.id,
            "family": row.family,
            "rarity": row.rarity,
            "grade": row.grade,
            "potency": component_potency(
                {"family": row.family, "rarity": row.rarity, "grade": row.grade,
                 "potency": row.potency}
            ),
            "bound": row.bound,
            "quantity": row.quantity,
        }

    @staticmethod
    def _same_rune(old: dict[str, Any], new: dict[str, Any]) -> bool:
        return all(
            old.get(key) == new.get(key)
            for key in ("family", "rarity", "grade", "bound")
        )

    async def _rune_return_fits(
        self,
        session: AsyncSession,
        character_id: UUID,
        old: dict[str, Any] | None,
        *,
        release_stack: bool,
    ) -> bool:
        if old is None:
            return True
        matching = await session.scalar(
            select(RuneStack.id).where(
                RuneStack.character_id == character_id,
                RuneStack.family == old["family"],
                RuneStack.rarity == old["rarity"],
                RuneStack.grade == old["grade"],
                RuneStack.bound.is_(bool(old["bound"])),
            )
        )
        if matching is not None:
            return True
        return (
            await self._inventory_slots(session, character_id) - int(release_stack)
            < await inventory_capacity(session, character_id)
        )

    @staticmethod
    async def _put_rune(session: AsyncSession, character_id: UUID, rune: dict[str, Any]) -> None:
        stack = await session.scalar(
            select(RuneStack)
            .where(
                RuneStack.character_id == character_id,
                RuneStack.family == rune["family"],
                RuneStack.rarity == rune["rarity"],
                RuneStack.grade == rune["grade"],
                RuneStack.bound.is_(bool(rune["bound"])),
            )
            .with_for_update()
        )
        if stack is None:
            session.add(
                RuneStack(
                    character_id=character_id,
                    family=rune["family"],
                    rarity=rune["rarity"],
                    grade=rune["grade"],
                    potency=rune["potency"],
                    quantity=1,
                    bound=bool(rune["bound"]),
                )
            )
        else:
            stack.quantity += 1

    @staticmethod
    async def _material_total(session: AsyncSession, character_id: UUID, material_id: str) -> int:
        return int(
            await session.scalar(
                select(func.coalesce(func.sum(MaterialStack.quantity), 0)).where(
                    MaterialStack.character_id == character_id,
                    MaterialStack.material_id == material_id,
                )
            )
            or 0
        )

    @staticmethod
    async def _consume_material(
        session: AsyncSession,
        character_id: UUID,
        material_id: str,
        required: int,
    ) -> None:
        rows = list(
            (
                await session.scalars(
                    select(MaterialStack)
                    .where(
                        MaterialStack.character_id == character_id,
                        MaterialStack.material_id == material_id,
                        MaterialStack.quantity > 0,
                    )
                    .order_by(MaterialStack.bound, MaterialStack.id)
                    .with_for_update()
                )
            ).all()
        )
        if sum(row.quantity for row in rows) < required:
            raise EquipmentModificationRejected("MATERIALS")
        remaining = required
        for row in rows:
            amount = min(row.quantity, remaining)
            row.quantity -= amount
            remaining -= amount
            if row.quantity == 0:
                await session.delete(row)
            if remaining == 0:
                break

    @staticmethod
    async def _ingredient_preview(
        session: AsyncSession,
        character_id: UUID,
        requirements: tuple[MaterialRequirement, ...],
        *,
        lock: bool = False,
    ) -> tuple[list[dict[str, Any]], bool]:
        result: list[dict[str, Any]] = []
        bound = False
        for requirement in requirements:
            statement = (
                select(MaterialStack)
                .where(
                    MaterialStack.character_id == character_id,
                    MaterialStack.material_id == requirement.material_id,
                    MaterialStack.quantity > 0,
                )
                .order_by(MaterialStack.bound, MaterialStack.id)
            )
            if lock:
                statement = statement.with_for_update()
            rows = list((await session.scalars(statement)).all())
            owned = sum(row.quantity for row in rows)
            remaining = requirement.quantity
            selected = []
            for row in rows:
                if remaining <= 0:
                    break
                quantity = min(remaining, row.quantity)
                selected.append((row.id, quantity, row.bound))
                if requirement.transmits_bind and row.bound:
                    bound = True
                remaining -= quantity
            result.append(
                {
                    "material_id": requirement.material_id,
                    "name": MATERIAL_NAMES.get(requirement.material_id, requirement.material_id),
                    "owned": owned,
                    "required": requirement.quantity,
                    "stacks": tuple(selected),
                }
            )
        return result, bound

    @staticmethod
    def _ingredient_token(
        ingredients: list[dict[str, Any]],
        recipe_id: str,
        item: EquipmentItem,
        character: Character,
    ) -> str:
        parts = [
            recipe_id,
            str(item.id),
            str(item.item_level),
            str((item.payload or {}).get("item_version", 0)),
            str(character.crowns),
        ]
        for ingredient in ingredients:
            parts.append(ingredient["material_id"])
            parts.append(str(ingredient["required"]))
            parts.append(str(ingredient["owned"]))
            parts.extend(
                f"{stack_id}:{quantity}:{int(bound)}"
                for stack_id, quantity, bound in ingredient["stacks"]
            )
        return sha256("|".join(parts).encode()).hexdigest()[:8]

    @staticmethod
    async def _consume_exact_stacks(
        session: AsyncSession, selected: tuple[tuple[UUID, int, bool], ...]
    ) -> None:
        for row_id, quantity, _bound in selected:
            row = await session.scalar(
                select(MaterialStack).where(MaterialStack.id == row_id).with_for_update()
            )
            if row is None or row.quantity < quantity:
                raise EquipmentModificationRejected("STALE")
            row.quantity -= quantity
            if row.quantity == 0:
                await session.delete(row)

    @staticmethod
    def _contribution(item: EquipmentItem, payload: dict[str, Any]):
        assignment = assignment_for_item_slot(item.slot)
        if assignment is None:
            raise EquipmentModificationRejected("INVALID_ITEM")
        snapshot = item_snapshot_from_persisted(
            item_instance_id=str(item.id),
            equipped_slot=assignment.slot.value,
            item_slot=item.slot,
            item_level=item.item_level,
            rarity=item.rarity,
            payload=payload,
        )
        return equipment_stat_contribution(snapshot)

    @staticmethod
    async def _inventory_slots(session: AsyncSession, character_id: UUID) -> int:
        return await inventory_slots(session, character_id)

    async def _legacy_fragments(
        self, session: AsyncSession, character_id: UUID, item_level: int
    ) -> int:
        legacy_id = legacy_fragment_material_id(item_level)
        if legacy_id == fragment_material_id(item_level):
            return 0
        return await self._material_total(session, character_id, legacy_id)

    def _dismantle_materials(self, item: EquipmentItem) -> tuple[tuple[str, int], ...]:
        quantities = dismantle_quantities(item.slot, item.rarity)
        template_id = (item.payload or {}).get("template_id")
        # Material da Região do item; conjunto sem Região (lojas, Véu) usa a do nível.
        level_region = region_name_of_level(item.item_level)
        key = str(template_id or "").split(".")[1:2]
        supply = supply_for(
            next(
                (name for name, value in REGION_KEY_BY_DISPLAY.items() if [value] == key),
                level_region,
            )
        )
        basics = supply.basics  # Metal, Couro, Reagente, Essência
        profession_id = equipment_profession(item.item_name, template_id)
        if profession_id in {"blacksmith", "jeweler"}:
            chosen = [basics[0]] * quantities.basics
        elif profession_id == "leatherworker":
            chosen = [basics[1]] * quantities.basics
        else:
            chosen = [
                basics[
                    int.from_bytes(sha256(f"{item.id}:salvage:{ordinal}".encode()).digest(), "big")
                    % 4
                ]
                for ordinal in range(quantities.basics)
            ]
        tally: dict[str, int] = {}
        for material in chosen:
            tally[material] = tally.get(material, 0) + 1
        # Pó e Catalisador seguem o Grau (nível) do item, com o id que as receitas usam.
        if quantities.catalysts:
            tally[catalyst_material_id(item.item_level)] = quantities.catalysts
        if quantities.fragments:
            tally[fragment_material_id(item.item_level)] = quantities.fragments
        return tuple(sorted(tally.items()))

    async def _materials_fit_after_dismantle(
        self,
        session: AsyncSession,
        character_id: UUID,
        materials: tuple[tuple[str, int], ...],
        bound: bool,
    ) -> bool:
        current = await self._inventory_slots(session, character_id)
        missing = 0
        for material_id, _ in materials:
            existing = await session.scalar(
                select(MaterialStack.id)
                .where(
                    MaterialStack.character_id == character_id,
                    MaterialStack.material_id == material_id,
                    MaterialStack.bound.is_(bound),
                )
                .limit(1)
            )
            if existing is None:
                missing += 1
        return current - 1 + missing <= await inventory_capacity(session, character_id)

    @staticmethod
    async def _put_material(
        session: AsyncSession,
        character_id: UUID,
        material_id: str,
        quantity: int,
        bound: bool,
    ) -> None:
        row = await session.scalar(
            select(MaterialStack)
            .where(
                MaterialStack.character_id == character_id,
                MaterialStack.material_id == material_id,
                MaterialStack.bound.is_(bound),
            )
            .with_for_update()
        )
        if row is None:
            session.add(
                MaterialStack(
                    character_id=character_id,
                    material_id=material_id,
                    quantity=quantity,
                    bound=bound,
                )
            )
        else:
            row.quantity += quantity
