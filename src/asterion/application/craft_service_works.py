"""Serviços de trabalho na peça do cliente: Instalar Runa, Remover Runa e Encantar.

Mixin de ``CraftServiceService``. A oferta usa o id do trabalho no lugar da Receita e o pedido
guarda em ``output_payload`` o que o cliente escolheu. A confirmação é o mesmo commit único dos
outros Serviços: ou a peça muda e as Coroas andam juntas, ou nada muda.

A taxa fixa destes Serviços é 0 (decisão do autor, 2026-12-31): o cliente paga só o preço do
artesão, mais a taxa da Receita quando o Encantamento é criado na hora. Instalar, remover e
aplicar não dão PXP; criar e aplicar dá o PXP da Criação normal.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from json import dumps
from uuid import UUID, uuid4

from sqlalchemy import select

from asterion.application.account import notification_enabled
from asterion.application.account_risk import record_linked_cooccurrence
from asterion.application.combat_configuration_guard import (
    CombatConfigurationLocked,
    lock_for_combat_configuration_mutation,
)
from asterion.application.crafting import CraftingErrorCode
from asterion.application.equipment_modifications import EquipmentModificationRejected
from asterion.application.equipment_view import EquipmentItemView
from asterion.application.guild_works import character_work_levels
from asterion.application.inventory_capacity import inventory_capacity
from asterion.application.item_escrow import MATERIAL_STACK_LIMIT
from asterion.domain.craft_services import (
    ELEVATE,
    ENCHANT,
    ENHANCE,
    PIECE_WORKS,
    REROLL,
    RUNE_INSTALL,
    RUNE_REMOVE,
    SERVICE_PREVIEW_TTL,
    TRANSMUTABLE,
    TRANSMUTE,
    TRANSMUTE_LEVEL,
    TRANSMUTE_RATIO,
    WORKS,
    Work,
    piece_level,
    work_level,
)
from asterion.domain.equipment import assignment_for_item_slot, parse_equipment_slot
from asterion.domain.equipment_modifications import (
    ENCHANTMENT_FAMILIES,
    enchantment_compatible,
    equipment_grade,
    reroll_candidates,
    rune_compatible,
)
from asterion.domain.item_names import rune_title
from asterion.domain.market import BIGINT_MAX, split_sale
from asterion.domain.professions import (
    ELEVATION_TARGET,
    MATERIAL_NAMES,
    MaterialRequirement,
    RecipeDefinition,
    canonical_recipe,
    equipment_profession,
    recipes_for,
    required_profession_level,
)
from asterion.domain.recipe_gate import knowledge_id
from asterion.infrastructure.db.models import (
    CharacterEquipmentSlot,
    CharacterProfession,
    CraftServiceOrder,
    EquipmentItem,
    Guild,
    GuildMember,
    MaterialStack,
    PlayerShop,
    RuneStack,
)

_MODIFICATION_ERRORS = {
    "AFFINITY": "incompatible",
    "INCOMPATIBLE": "incompatible",
    "RUNE_UNAVAILABLE": "piece_unavailable",
    "RECIPE": "piece_unavailable",
    "NO_RUNE": "no_rune",
    "SAME_RUNE": "same_rune",
    "INVENTORY_FULL": "inventory_full",
    "FOREGROUND": "foreground_locked",
}


@dataclass(frozen=True, slots=True)
class WorkPiece:
    item_id: UUID
    view: EquipmentItemView
    affinities: tuple[str, ...]
    runes: dict[str, str]  # afinidade -> família instalada
    enchantment: str | None


@dataclass(frozen=True, slots=True)
class WorkOption:
    """Uma Runa ou um Encantamento da bolsa, ou uma Receita que o artesão pode criar."""

    stack_id: UUID | None
    recipe: RecipeDefinition | None
    family: str
    rarity: str
    grade: int


@dataclass(frozen=True, slots=True)
class WorkPreview:
    order_id: UUID
    offer_id: UUID
    shop_id: UUID
    work: Work
    mode: str  # "bag", "create" ou "remove"
    piece_name: str
    piece_level: int
    thing_name: str
    thing_grade: int
    artisan_name: str
    artisan_class: str | None
    artisan_guild_tag: str | None
    profession_level: int
    price: int
    recipe_cost: int
    ingredients: tuple
    wallet: int
    # Trabalhos na peça da entrega 2: linhas prontas ``(emoji, nome, valor)`` e materiais.
    lines: tuple[tuple[str, str, str], ...] = ()
    materials: tuple[tuple[str, int], ...] = ()
    profession_id: str = "artificer"


def _params(
    item_id: UUID, affinity: str, stack_id: UUID | None, recipe_id: str | None, index: int | None
) -> dict:
    return {
        "item_id": str(item_id),
        "affinity": affinity,
        "stack_id": str(stack_id) if stack_id else None,
        "recipe_id": recipe_id,
        "index": index,
    }


class CraftServiceWorks:
    """Parte de ``CraftServiceService``; usa os auxiliares de trava e dono dele."""

    # ------------------------------------------------------------- consultas

    async def work_pieces(self, actor: int, offer_id: UUID) -> tuple:
        """``(oferta, peças do cliente que servem para este trabalho)``."""
        async with self.sessions() as session:
            client = await self._require_character(session, actor)
            offer, work, _ = await self._work_offer(session, offer_id, client.id)
            items = (
                await session.scalars(
                    select(EquipmentItem)
                    .where(EquipmentItem.character_id == client.id)
                    .order_by(EquipmentItem.id)
                )
            ).all()
            pieces = []
            for item in items:
                if assignment_for_item_slot(item.slot) is None:
                    continue
                if work in PIECE_WORKS and not await self._workable(session, offer, work, item):
                    continue
                piece = await self._piece(session, client, item)
                if work == RUNE_REMOVE and not piece.runes:
                    continue
                pieces.append(piece)
            pieces.sort(key=lambda p: (p.view.name, str(p.item_id)))
            return await self._offer_view(session, offer, _), tuple(pieces)

    async def work_piece(self, actor: int, offer_id: UUID, item_id: UUID) -> tuple:
        async with self.sessions() as session:
            client = await self._require_character(session, actor)
            offer, _, artisan_id = await self._work_offer(session, offer_id, client.id)
            item = await self._client_item(session, client.id, item_id)
            piece = await self._piece(session, client, item)
            return await self._offer_view(session, offer, artisan_id), piece

    async def work_options(
        self, actor: int, offer_id: UUID, item_id: UUID, *, create: bool = False, affinity="A"
    ) -> tuple[WorkOption, ...]:
        async with self.sessions() as session:
            client = await self._require_character(session, actor)
            _, work, artisan_id = await self._work_offer(session, offer_id, client.id)
            item = await self._client_item(session, client.id, item_id)
            row = await self._worker(session, artisan_id, "artificer")
            grade_limit = equipment_grade(item.item_level)
            if create:
                known = await self._known_unlocks(session, artisan_id)
                return tuple(
                    WorkOption(None, recipe, recipe.name, recipe.rarity or "Comum", recipe.grade)
                    for recipe in recipes_for("artificer")
                    if self._can_create(recipe, row, known, item)
                )
            stacks = (
                await session.scalars(
                    select(RuneStack)
                    .where(RuneStack.character_id == client.id, RuneStack.quantity > 0)
                    .order_by(RuneStack.family, RuneStack.rarity, RuneStack.grade, RuneStack.id)
                )
            ).all()
            current = self.modifications._installed_rune(item, affinity)
            options = []
            for stack in stacks:
                if stack.grade > grade_limit or row.level < work_level(
                    stack.family, stack.rarity, stack.grade
                ):
                    continue
                if work == ENCHANT:
                    if stack.family not in ENCHANTMENT_FAMILIES or not enchantment_compatible(
                        item.slot, stack.family
                    ):
                        continue
                else:
                    if not rune_compatible(item.slot, stack.family, affinity):
                        continue
                    if current is not None and self.modifications._same_rune(
                        current, self.modifications._rune_data(stack)
                    ):
                        continue
                options.append(
                    WorkOption(stack.id, None, stack.family, stack.rarity, stack.grade)
                )
            return tuple(options)

    # --------------------------------------------------------------- pedido

    async def prepare_work(
        self,
        actor: int,
        offer_id: UUID,
        item_id: UUID,
        *,
        affinity: str = "A",
        stack_id: UUID | None = None,
        recipe_id: str | None = None,
        index: int | None = None,
        now: datetime | None = None,
    ) -> WorkPreview:
        """Grava os termos mostrados ao cliente. Não move nada ainda."""
        now = _now(now)
        await self._settle_offer(offer_id, now)
        async with self.sessions.begin() as session:
            client = await self._require_character(session, actor)
            offer, work, artisan_id = await self._work_offer(session, offer_id, client.id)
            shop = await session.get(PlayerShop, offer.shop_id)
            artisan = await self._lock_or_get_character(session, artisan_id)
            item = await self._client_item(session, client.id, item_id)
            params = _params(item_id, affinity, stack_id, recipe_id, index)
            terms = await self._work_terms(session, client, artisan, offer, work, item, params)
            if client.crowns < offer.price + terms["fee"]:
                raise self.error("not_enough_crowns")
            order_id = uuid4()
            session.add(
                CraftServiceOrder(
                    id=order_id,
                    offer_id=offer.id,
                    client_character_id=client.id,
                    artisan_character_id=artisan.id,
                    recipe_id=work.work_id,
                    service_offer_revision=offer.service_offer_revision,
                    price=offer.price,
                    recipe_cost=terms["fee"],
                    item_level=item.item_level,
                    preview_fingerprint=_fingerprint(client, offer, params, terms),
                    source_key=f"service:{order_id.hex}",
                    seed=f"service:{order_id.hex}:materialization",
                    output_payload={"params": params},
                    status="preview",
                    created_at=now,
                    expires_at=now + SERVICE_PREVIEW_TTL,
                )
            )
            return WorkPreview(
                order_id=order_id,
                offer_id=offer.id,
                shop_id=shop.id,
                work=work,
                mode=terms["mode"],
                piece_name=terms["piece"].view.name,
                piece_level=item.item_level,
                thing_name=terms["thing_name"],
                thing_grade=terms["thing_grade"],
                artisan_name=artisan.name,
                artisan_class=artisan.character_class,
                artisan_guild_tag=await session.scalar(
                    select(Guild.tag)
                    .join(GuildMember, GuildMember.guild_id == Guild.id)
                    .where(GuildMember.character_id == artisan.id, Guild.status == "active")
                ),
                profession_level=terms["row"].level,
                price=offer.price,
                recipe_cost=terms["fee"],
                ingredients=terms["ingredients"],
                wallet=client.crowns,
                lines=terms.get("lines", ()),
                materials=terms.get("materials", ()),
                profession_id=offer.profession_id,
            )

    # ----------------------------------------------------------- transmutar

    async def transmute_sources(self, actor: int, offer_id: UUID) -> tuple:
        """``(oferta, ((índice, material, quantidade), ...))`` que dá para entregar."""
        async with self.sessions() as session:
            client = await self._require_character(session, actor)
            offer, _, artisan_id = await self._work_offer(session, offer_id, client.id)
            row = await self._worker(session, artisan_id, "alchemist")
            rows = await self.crafting._material_rows(session, client.id)
            owned: dict[str, int] = {}
            for entry in rows:
                owned[entry.material_id] = owned.get(entry.material_id, 0) + entry.quantity
            sources = tuple(
                (position, MATERIAL_NAMES[material_id], owned[material_id])
                for position, (grade, material_id) in enumerate(TRANSMUTABLE)
                if owned.get(material_id, 0) >= TRANSMUTE_RATIO
                and row.level >= TRANSMUTE_LEVEL[grade]
            )
            return await self._offer_view(session, offer, artisan_id), sources

    async def prepare_transmute(
        self,
        actor: int,
        offer_id: UUID,
        source: int,
        target: int,
        quantity: int | None,
        *,
        now: datetime | None = None,
    ) -> WorkPreview:
        """``quantity`` vazio é "Tudo": o máximo que os materiais do cliente rendem."""
        now = _now(now)
        await self._settle_offer(offer_id, now)
        async with self.sessions.begin() as session:
            client = await self._require_character(session, actor)
            offer, work, artisan_id = await self._work_offer(session, offer_id, client.id)
            if work != TRANSMUTE:
                raise self.error("offer_unavailable")
            shop = await session.get(PlayerShop, offer.shop_id)
            artisan = await self._lock_or_get_character(session, artisan_id)
            params = {"source": source, "target": target, "quantity": quantity}
            terms = await self._transmute_terms(session, client, artisan, params)
            params["quantity"] = terms["quantity"]
            total = offer.price * terms["quantity"]
            if client.crowns < total:
                raise self.error("not_enough_crowns")
            order_id = uuid4()
            session.add(
                CraftServiceOrder(
                    id=order_id,
                    offer_id=offer.id,
                    client_character_id=client.id,
                    artisan_character_id=artisan.id,
                    recipe_id=work.work_id,
                    service_offer_revision=offer.service_offer_revision,
                    price=offer.price,
                    recipe_cost=0,
                    item_level=None,
                    preview_fingerprint=_fingerprint(client, offer, params, terms),
                    source_key=f"service:{order_id.hex}",
                    seed=f"service:{order_id.hex}:materialization",
                    output_payload={"params": params},
                    status="preview",
                    created_at=now,
                    expires_at=now + SERVICE_PREVIEW_TTL,
                )
            )
            return WorkPreview(
                order_id=order_id,
                offer_id=offer.id,
                shop_id=shop.id,
                work=work,
                mode="transmute",
                piece_name="",
                piece_level=0,
                thing_name=terms["thing_name"],
                thing_grade=terms["thing_grade"],
                artisan_name=artisan.name,
                artisan_class=artisan.character_class,
                artisan_guild_tag=await session.scalar(
                    select(Guild.tag)
                    .join(GuildMember, GuildMember.guild_id == Guild.id)
                    .where(GuildMember.character_id == artisan.id, Guild.status == "active")
                ),
                profession_level=terms["row"].level,
                price=total,
                recipe_cost=0,
                ingredients=(),
                wallet=client.crowns,
                lines=terms["lines"],
                profession_id=offer.profession_id,
            )

    async def _transmute_terms(
        self, session, client, artisan, params, *, lock: bool = False
    ) -> dict:
        if not await self.modifications._safe_location(session, client.id):
            raise self.error("wrong_location")
        if await self.modifications._mutation_blocked(session, client.id):
            raise self.error("foreground_locked")
        try:
            grade, source = TRANSMUTABLE[params["source"]]
            target_grade, target = TRANSMUTABLE[params["target"]]
        except IndexError as exc:
            raise self.error("piece_unavailable") from exc
        if grade != target_grade or source == target:
            raise self.error("incompatible")
        row = await self._worker(session, artisan.id, "alchemist", lock=lock)
        if row.level < TRANSMUTE_LEVEL[grade]:
            raise self.error("artisan_level")
        rows = await self.crafting._material_rows(session, client.id, lock=lock)
        owned = sum(e.quantity for e in rows if e.material_id == source)
        quantity = params["quantity"] or owned // TRANSMUTE_RATIO
        if quantity < 1 or owned < quantity * TRANSMUTE_RATIO:
            raise self.error("materials")
        ingredients = self.crafting._plan_ingredients(
            (MaterialRequirement(source, quantity * TRANSMUTE_RATIO),), rows
        )
        bound = any(b for i in ingredients for _, _, b in i.consumed_stacks)
        stack = await session.scalar(
            select(MaterialStack.quantity).where(
                MaterialStack.character_id == client.id,
                MaterialStack.material_id == target,
                MaterialStack.bound.is_(bound),
            )
        )
        if stack is None:
            used = await self.modifications._inventory_slots(session, client.id)
            if used >= await inventory_capacity(session, client.id):
                raise self.error("inventory_full")
        elif stack + quantity > MATERIAL_STACK_LIMIT:
            raise self.error("inventory_full")
        names = MATERIAL_NAMES[source], MATERIAL_NAMES[target]
        return {
            "row": row,
            "quantity": quantity,
            "target": target,
            "bound": bound,
            "fee": 0,
            "ingredients": ingredients,
            "state": [],
            "thing_name": names[1],
            "thing_grade": grade,
            "lines": (
                ("🧱", names[0], str(quantity * TRANSMUTE_RATIO)),
                ("🟫", names[1], str(quantity)),
            ),
        }

    async def _commit_transmute(self, session, client, artisan, params) -> dict:
        terms = await self._transmute_terms(session, client, artisan, params, lock=True)
        rows = await self.crafting._material_rows(session, client.id, lock=True)
        await self.crafting._consume_materials(session, rows, terms["ingredients"])
        await session.flush()
        await self.modifications._put_material(
            session, client.id, terms["target"], terms["quantity"], terms["bound"]
        )
        return terms

    async def _commit_work(self, session, offer, order, client, artisan, now) -> None:
        """Chamado por ``_commit_order`` com oferta, Personagens e pedido já travados."""
        work = WORKS[offer.recipe_id]
        params = dict((order.output_payload or {}).get("params") or {})
        try:
            locked = await lock_for_combat_configuration_mutation(session, client.id)
        except CombatConfigurationLocked as exc:
            raise self.error("foreground_locked") from exc
        item = equipped = None
        if work == TRANSMUTE:
            terms = await self._transmute_terms(session, locked, artisan, params, lock=True)
        else:
            item = await self._client_item(
                session, client.id, UUID(params["item_id"]), lock=True
            )
            terms = await self._work_terms(
                session, locked, artisan, offer, work, item, params, lock=True
            )
        if terms["fee"] != order.recipe_cost:
            raise self.error("offer_updated")
        if _fingerprint(client, offer, params, terms) != order.preview_fingerprint:
            raise self.error("order_stale")
        gross = order.price * (params.get("quantity") or 1)
        total = gross + order.recipe_cost
        if client.crowns < total:
            raise self.error("not_enough_crowns")
        split = split_sale(offer.gross_total, offer.fee_total, gross, offer.fee_bps)
        if artisan.crowns + split.net > BIGINT_MAX:
            raise self.error("artisan_wallet_limit")
        client.crowns -= total
        if item is not None:
            equipped = await session.scalar(
                select(CharacterEquipmentSlot)
                .where(
                    CharacterEquipmentSlot.character_id == client.id,
                    CharacterEquipmentSlot.equipment_item_id == item.id,
                )
                .with_for_update()
            )
        try:
            done = await self._apply_work(
                session, client, artisan, work, item, equipped, params, terms
            )
        except EquipmentModificationRejected as exc:
            raise self.error(_MODIFICATION_ERRORS.get(exc.code, "order_stale")) from exc
        artisan.crowns += split.net
        offer.gross_total += gross
        offer.fee_total += split.fee
        offer.executions += 1
        order.status = "committed"
        order.gross = gross
        order.fee = split.fee
        order.net = split.net
        order.output_payload = {
            "params": params,
            "mode": terms["mode"] if item is not None else "transmute",
            "piece_name": terms["piece"].view.name if item is not None else "",
            "thing_name": terms["thing_name"],
            "delivery": "Inventário",
        } | done
        order.committed_at = now
        await record_linked_cooccurrence(
            session,
            server_id=self.server_id,
            activity_kind="craft_service",
            activity_reference=str(order.id),
            characters=[client, artisan],
            now=now,
        )

    async def _apply_work(
        self, session, client, artisan, work, item, equipped, params, terms
    ) -> dict:
        """Faz o trabalho e devolve o que a tela de conclusão precisa a mais."""
        mods = self.modifications
        if work == TRANSMUTE:
            await self._commit_transmute(session, client, artisan, params)
            return {}
        affinity = params["affinity"]
        if work == RUNE_INSTALL:
            await mods.install_rune_locked(
                session, client, item, equipped, affinity, UUID(params["stack_id"])
            )
        elif work == RUNE_REMOVE:
            await mods.remove_rune_locked(session, client, item, equipped, affinity)
        elif work == ENHANCE:
            await mods.enhance_locked(session, client, item, equipped)
        elif work == REROLL:
            new = await mods.reroll_locked(session, client, item, equipped, params["index"])
            return {"new_attribute": _secondary_text(new)}
        elif work == ELEVATE:
            details = terms["details"]
            await mods.elevate_locked(session, client, item, equipped, details)
            recipe = details["recipe"]
            await self.crafting.professions.progress_after_craft(
                session, artisan, recipe.profession_id, recipe.required_level, recipe.grade
            )
        elif terms["mode"] == "bag":
            stack = await mods.lock_enchantment_stack(
                session, client, item, UUID(params["stack_id"])
            )
            await mods.apply_stack_locked(session, client, item, equipped, stack)
        else:
            recipe = terms["recipe"]
            material_rows = await self.crafting._material_rows(session, client.id, lock=True)
            await self.crafting._consume_materials(session, material_rows, terms["ingredients"])
            await mods.apply_enchantment_locked(
                session,
                client,
                item,
                equipped,
                recipe.name,
                recipe.rarity,
                recipe.grade,
                terms["result_bound"],
            )
            await self.crafting.professions.progress_after_craft(
                session, artisan, "artificer", recipe.required_level, recipe.grade
            )
        return {}

    async def work_notify(self, session, artisan_id) -> bool:
        return await notification_enabled(session, artisan_id, "market")

    # ------------------------------------------------------------- auxiliares

    async def _work_terms(
        self, session, client, artisan, offer, work, item, params, *, lock: bool = False
    ) -> dict:
        """Confere tudo o que o trabalho exige e devolve o que a tela mostra."""
        if not await self.modifications._safe_location(session, client.id):
            raise self.error("wrong_location")
        if await self.modifications._mutation_blocked(session, client.id):
            raise self.error("foreground_locked")
        profession = offer.profession_id
        row = await self._worker(session, artisan.id, profession, lock=lock)
        piece = await self._piece(session, client, item)
        affinity = params["affinity"]
        if affinity not in piece.affinities:
            raise self.error("incompatible")
        terms = {
            "piece": piece,
            "row": row,
            "fee": 0,
            "ingredients": (),
            "recipe": None,
            "result_bound": False,
            "state": [self.modifications._item_version(item)],
        }
        if work in PIECE_WORKS:
            return terms | await self._piece_terms(
                session, client, artisan, offer, work, item, row, params, lock=lock
            )
        if work == RUNE_REMOVE:
            current = self.modifications._installed_rune(item, affinity)
            if current is None:
                raise self.error("no_rune")
            if row.level < work_level(current["family"], current["rarity"], current["grade"]):
                raise self.error("artisan_level")
            if not await self.modifications._rune_return_fits(
                session, client.id, current, release_stack=False
            ):
                raise self.error("inventory_full")
            return terms | {
                "mode": "remove",
                "thing_name": rune_title(current["family"]),
                "thing_grade": current["grade"],
            }
        if params.get("recipe_id"):
            return terms | await self._create_terms(
                session, client, artisan, work, item, row, params["recipe_id"], lock=lock
            )
        stack = await session.scalar(
            select(RuneStack).where(
                RuneStack.id == UUID(params["stack_id"]), RuneStack.character_id == client.id
            )
        )
        if stack is None or stack.quantity <= 0:
            raise self.error("piece_unavailable")
        if row.level < work_level(stack.family, stack.rarity, stack.grade):
            raise self.error("artisan_level")
        enchanting = work == ENCHANT
        fits = (
            stack.family in ENCHANTMENT_FAMILIES
            and enchantment_compatible(item.slot, stack.family)
            if enchanting
            else rune_compatible(item.slot, stack.family, affinity)
        )
        if not fits or stack.grade > equipment_grade(item.item_level):
            raise self.error("incompatible")
        terms["state"] += [str(stack.id), stack.quantity, stack.bound]
        return terms | {
            "mode": "bag",
            "thing_name": stack.family if enchanting else rune_title(stack.family),
            "thing_grade": stack.grade,
        }

    async def _piece_terms(
        self, session, client, artisan, offer, work, item, row, params, *, lock: bool
    ) -> dict:
        """Aprimorar, Reroll e Elevar: a taxa é o custo base, sem o 3× da Forja Pública."""
        if equipment_profession(item.item_name, _template(item)) != offer.profession_id:
            raise self.error("incompatible")
        if row.level < piece_level(
            item.item_name, _template(item), item.slot, item.item_level, item.rarity
        ):
            raise self.error("artisan_level")
        mods = self.modifications
        payload = item.payload or {}
        if work == ENHANCE:
            current = int(payload.get("enhancement", 0))
            if current >= 10:
                raise self.error("maxed")
            required, owned = await mods.enhancement_fragments(session, client, item)
            if owned < required:
                raise self.error("fragments")
            step = f"+{current} → +{current + 1}"
            return {
                "mode": "enhance",
                "fee": await mods.enhancement_tax(session, client, item),
                "state": [mods._item_version(item), owned, required],
                "thing_name": f"+{current + 1}",
                "thing_grade": 0,
                "lines": (("📈", "Aprimoramento", step), ("🧩", "Fragmentos", str(required))),
            }
        if work == REROLL:
            secondaries = payload.get("secondaries", [])
            index = params.get("index")
            if index is None or not reroll_candidates(item.slot, secondaries, index):
                raise self.error("no_secondary")
            old = secondaries[index]
            return {
                "mode": "reroll",
                "fee": mods.reroll_tax(item),
                "state": [mods._item_version(item)],
                "thing_name": str(old["attribute"]),
                "thing_grade": 0,
                "lines": (
                    ("💥", str(old["attribute"]), f"+{old['value']} → novo atributo"),
                ),
            }
        reason, details = await mods._elevation(
            session, client, item, lock=lock, crafter_id=artisan.id
        )
        if reason == "PROFESSION_LEVEL":
            raise self.error("artisan_level")
        if reason == "MATERIALS":
            raise self.error("materials")
        if reason not in (None, "CROWNS"):
            raise self.error("maxed")
        target = details["target_rarity"]
        lines = [("🟣", "Raridade", f"{item.rarity} → {target}")]
        if extra := details["new_secondary"]:
            lines.append(("🎯", "Novo Atributo", _secondary_text(extra)))
        return {
            "mode": "elevate",
            "fee": details["crown_cost"],
            "state": [mods._item_version(item), details["token"]],
            "details": details,
            "thing_name": target,
            "thing_grade": 0,
            "lines": tuple(lines),
            "materials": tuple((m["name"], m["required"]) for m in details["ingredients"]),
        }

    async def _workable(self, session, offer, work, item) -> bool:
        """A peça é do Ofício anunciado, o nível alcança e o trabalho ainda é possível."""
        template = _template(item)
        if equipment_profession(item.item_name, template) != offer.profession_id:
            return False
        shop = await session.get(PlayerShop, offer.shop_id)
        row = await self._worker(session, shop.owner_character_id, offer.profession_id)
        if row.level < piece_level(
            item.item_name, template, item.slot, item.item_level, item.rarity
        ):
            return False
        payload = item.payload or {}
        if work == ENHANCE:
            return int(payload.get("enhancement", 0)) < 10
        if work == REROLL:
            return bool(payload.get("secondaries"))
        return item.rarity in ELEVATION_TARGET

    async def _create_terms(
        self, session, client, artisan, work, item, row, recipe_id, *, lock: bool
    ) -> dict:
        recipe = canonical_recipe(recipe_id)
        known = await self._known_unlocks(session, artisan.id)
        if work != ENCHANT or recipe is None or not self._can_create(recipe, row, known, item):
            raise self.error("artisan_unavailable")
        material_rows = await self.crafting._material_rows(session, client.id, lock=lock)
        view = self.crafting._recipe_view(
            client,
            recipe,
            row,
            material_rows,
            await self.crafting._location(session, client.id, lock=lock),
            False,  # atividade e local já conferidos acima
            (await character_work_levels(session, artisan.id)).recipe_discount,
        )
        if view.reason == CraftingErrorCode.MATERIALS:
            raise self.error("materials")
        if view.reason == CraftingErrorCode.WRONG_LOCATION:
            raise self.error("wrong_location")
        if view.reason == CraftingErrorCode.DELIVERY_BLOCKED:
            raise self.error("delivery_blocked")
        if view.reason not in (None, CraftingErrorCode.CROWNS):
            raise self.error("artisan_unavailable")
        return {
            "mode": "create",
            "recipe": recipe,
            "fee": view.crown_cost,
            "ingredients": view.ingredients,
            "result_bound": view.result_bound or item.bound,
            "thing_name": recipe.name,
            "thing_grade": recipe.grade,
        }

    @staticmethod
    def _can_create(recipe, row, known, item) -> bool:
        gate = knowledge_id(recipe)
        return (
            recipe.output_kind == "enchantment"
            and recipe.creation_enabled
            and recipe.name in ENCHANTMENT_FAMILIES
            and (gate is None or gate in known)
            and row.level >= required_profession_level(recipe, row.slot)
            and recipe.grade <= equipment_grade(item.item_level)
            and enchantment_compatible(item.slot, recipe.name)
        )

    async def _work_offer(self, session, offer_id, client_id) -> tuple:
        offer = await self._get_offer(session, offer_id)
        if offer is None or offer.status != "active" or offer.recipe_id not in WORKS:
            raise self.error("offer_unavailable")
        shop = await session.get(PlayerShop, offer.shop_id)
        if shop is None or shop.owner_character_id is None:
            raise self.error("offer_unavailable")
        if shop.owner_character_id == client_id:
            raise self.error("own_service")
        return offer, WORKS[offer.recipe_id], shop.owner_character_id

    async def _worker(
        self, session, artisan_id, profession_id: str, *, lock: bool = False
    ) -> CharacterProfession:
        rows = await self._profession_rows(session, artisan_id, lock=lock)
        row = next((r for r in rows if r.profession_id == profession_id), None)
        if row is None:
            raise self.error("artisan_unavailable")
        return row

    async def _client_item(self, session, client_id, item_id, *, lock: bool = False):
        statement = select(EquipmentItem).where(
            EquipmentItem.id == item_id, EquipmentItem.character_id == client_id
        )
        if lock:
            statement = statement.with_for_update().execution_options(populate_existing=True)
        item = await session.scalar(statement)
        if item is None:
            raise self.error("piece_unavailable")
        return item

    async def _piece(self, session, client, item) -> WorkPiece:
        equipped = await session.scalar(
            select(CharacterEquipmentSlot).where(
                CharacterEquipmentSlot.character_id == client.id,
                CharacterEquipmentSlot.equipment_item_id == item.id,
            )
        )
        slot = parse_equipment_slot(equipped.slot) if equipped is not None else None
        mods = self.modifications
        view = await mods.views._item_view(session, item, slot, client.level)
        affinities = mods._affinities(item)
        runes = {
            affinity: rune["family"]
            for affinity in affinities
            if (rune := mods._installed_rune(item, affinity)) is not None
        }
        current = (item.payload or {}).get("enchantment")
        return WorkPiece(
            item.id, view, affinities, runes, current.get("name") if current else None
        )


def _template(item) -> str | None:
    return (item.payload or {}).get("template_id")


def _secondary_text(secondary) -> str:
    return f"{secondary['attribute']} +{secondary['value']}"


def _fingerprint(client, offer, params, terms) -> str:
    payload = {
        "client": str(client.id),
        "offer": str(offer.id),
        "revision": offer.service_offer_revision,
        "price": offer.price,
        "fee": terms["fee"],
        "params": params,
        "state": terms["state"],
        "ingredients": [
            (i.material_id, i.required, [list(s) for s in i.consumed_stacks])
            for i in terms["ingredients"]
        ],
    }
    return sha256(dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _now(now: datetime | None) -> datetime:
    from datetime import UTC

    return now if now is not None else datetime.now(UTC)
