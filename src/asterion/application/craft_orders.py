"""Encomendas: publicar, cancelar, atender e expirar (regras em domain/craft_orders.py).

O que o cliente publica sai da carteira e da bolsa dele e fica na Encomenda. Atender,
cancelar ou expirar são um commit único. Trava sempre nesta ordem: Encomenda, Personagens
em ordem de id, depois as pilhas.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.account import notification_enabled
from asterion.application.account_risk import record_linked_cooccurrence
from asterion.application.crafting import (
    CraftingService,
    IngredientPreview,
    is_crafting_location,
    signature,
)
from asterion.application.guild_works import character_work_levels
from asterion.application.item_escrow import (
    EscrowError,
    negotiable_entries,
    require_trading_character,
    return_to_owner,
    take_from_inventory,
)
from asterion.domain.craft_orders import (
    CATALOG,
    MAX_QUANTITY,
    ORDER_DURATION,
    ORDER_SLOTS,
    CatalogItem,
    recipe_orderable,
)
from asterion.domain.market import BIGINT_MAX, split_sale
from asterion.domain.professions import (
    BASIC_MATERIALS,
    PROFESSION_BY_ID,
    RecipeDefinition,
    basics_saved,
    canonical_recipe,
    profession_grade_of_item,
    recipes_for,
    required_profession_level,
)
from asterion.domain.recipe_gate import knowledge_id
from asterion.infrastructure.db.models import (
    Character,
    CharacterProfession,
    CraftOrder,
    Unlock,
)


class CraftOrderError(ValueError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class OrderView:
    order_id: UUID
    kind: str
    title: str
    quantity: int
    payment: int
    recipe_fee: int
    expires_at: datetime
    recipe: RecipeDefinition | None
    item: CatalogItem | None
    profession_id: str | None
    client_name: str


@dataclass(frozen=True, slots=True)
class CraftDraft:
    recipe: RecipeDefinition
    recipe_fee: int
    ingredients: tuple[IngredientPreview, ...]
    wallet: int


@dataclass(frozen=True, slots=True)
class Candidate:
    source_id: UUID
    title: str
    rarity: str | None
    quantity: int
    # Equipamento: aprimoramento, para quem entrega ver qual peça sai.
    enhancement: int = 0


@dataclass(frozen=True, slots=True)
class Delivery:
    title: str
    quantity: int
    net: int
    fee: int
    client_name: str
    supplier_name: str
    client_telegram_id: int | None
    notify_client: bool


@dataclass(frozen=True, slots=True)
class Expired:
    telegram_id: int | None
    title: str


def _item_of(data: dict) -> CatalogItem | None:
    wanted = data.get("wanted")
    return CatalogItem(**wanted) if wanted else None


class CraftOrderService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        self.sessions = sessions
        self.server_id = server_id
        self.crafting = CraftingService(sessions, server_id)

    # ------------------------------------------------------------- consultas

    async def my_orders(self, actor: int, *, now: datetime | None = None) -> tuple[OrderView, ...]:
        now = now or datetime.now(UTC)
        async with self.sessions() as session:
            client = await self._character(session, actor)
            rows = (
                await session.scalars(
                    select(CraftOrder)
                    .where(
                        CraftOrder.client_character_id == client.id,
                        CraftOrder.status == "open",
                        CraftOrder.expires_at > now,
                    )
                    .order_by(CraftOrder.created_at, CraftOrder.id)
                )
            ).all()
            return tuple([await self._view(session, row) for row in rows])

    async def get(self, actor: int, order_id: UUID) -> OrderView:
        async with self.sessions() as session:
            await self._character(session, actor)
            order = await session.get(CraftOrder, order_id)
            if order is None or order.server_id != self.server_id or order.status != "open":
                raise CraftOrderError("unavailable")
            return await self._view(session, order)

    async def craft_requests(
        self, actor: int, *, now: datetime | None = None
    ) -> tuple[OrderView, ...]:
        """Pedidos de fabricação que o Ofício e o nível do jogador atendem."""
        now = now or datetime.now(UTC)
        async with self.sessions() as session:
            artisan = await self._character(session, actor)
            rows = await self._open(session, artisan.id, "craft", now)
            professions = await self._professions(session, artisan.id)
            known = await self._unlocks(session, artisan.id)
            result = []
            for order in rows:
                recipe = canonical_recipe(order.recipe_id or "")
                if recipe is not None and _can_make(recipe, professions, known):
                    result.append(await self._view(session, order))
            return tuple(result)

    async def item_requests(
        self, actor: int, *, now: datetime | None = None
    ) -> tuple[OrderView, ...]:
        """Pedidos de item que a bolsa do jogador consegue atender."""
        now = now or datetime.now(UTC)
        async with self.sessions() as session:
            supplier = await self._character(session, actor)
            rows = await self._open(session, supplier.id, "item", now)
            bags: dict[str, tuple] = {}
            result = []
            for order in rows:
                wanted = _item_of(order.data)
                if wanted.kind not in bags:
                    bags[wanted.kind] = await negotiable_entries(session, supplier.id, wanted.kind)
                if any(_matches(e, wanted, order.quantity) for e in bags[wanted.kind]):
                    result.append(await self._view(session, order))
            return tuple(result)

    async def candidates(self, actor: int, order_id: UUID) -> tuple[Candidate, ...]:
        async with self.sessions() as session:
            supplier = await self._character(session, actor)
            order = await session.get(CraftOrder, order_id)
            if order is None or order.status != "open" or order.kind != "item":
                raise CraftOrderError("unavailable")
            wanted = _item_of(order.data)
            entries = await negotiable_entries(session, supplier.id, wanted.kind)
            return tuple(
                Candidate(
                    e.id,
                    e.title,
                    e.rarity,
                    e.quantity,
                    int((e.snapshot.get("payload") or {}).get("enhancement", 0) or 0)
                    if wanted.kind == "equipment"
                    else 0,
                )
                for e in entries
                if _matches(e, wanted, order.quantity)
            )

    # ------------------------------------------------------------- publicar

    async def craft_draft(self, actor: int, recipe_id: str) -> CraftDraft:
        async with self.sessions() as session:
            client = await self._character(session, actor)
            return await self._craft_draft(session, client, recipe_id)

    async def _craft_draft(self, session, client, recipe_id, *, lock=False) -> CraftDraft:
        recipe = canonical_recipe(recipe_id)
        if recipe is None or not recipe_orderable(recipe):
            raise CraftOrderError("unavailable")
        rows = await self.crafting._material_rows(session, client.id, lock=lock)
        # Sem artesão ainda: a taxa é a da Receita, sem desconto de Ofício nem de Guilda.
        view = self.crafting._recipe_view(
            client,
            recipe,
            None,
            rows,
            await self.crafting._location(session, client.id),
            False,
        )
        if recipe.output_kind == "equipment" and view.item_level is None:
            raise CraftOrderError("level")
        return CraftDraft(recipe, view.crown_cost, view.ingredients, client.crowns)

    async def publish_craft(
        self,
        actor: int,
        order_id: UUID,
        recipe_id: str,
        payment: int,
        *,
        now: datetime | None = None,
    ) -> None:
        now = now or datetime.now(UTC)
        _check_payment(payment)
        async with self.sessions.begin() as session:
            client = await self._character(session, actor, lock=True, guard=True)
            if await session.get(CraftOrder, order_id) is not None:
                return  # segundo toque no mesmo botão
            await self._require_slot(session, client.id, now)
            draft = await self._craft_draft(session, client, recipe_id, lock=True)
            recipe = draft.recipe
            location = await self.crafting._location(session, client.id)
            if not is_crafting_location(location):
                raise CraftOrderError("location")
            if any(i.owned < i.required for i in draft.ingredients):
                raise CraftOrderError("materials")
            total = payment + draft.recipe_fee
            if client.crowns < total:
                raise CraftOrderError("crowns")
            client.crowns -= total
            rows = await self.crafting._material_rows(session, client.id, lock=True)
            await self.crafting._consume_materials(session, rows, draft.ingredients)
            held = [
                [i.material_id, quantity, bound]
                for i in draft.ingredients
                for _stack, quantity, bound in i.consumed_stacks
            ]
            session.add(
                _new_order(
                    order_id,
                    self.server_id,
                    client.id,
                    now,
                    kind="craft",
                    title=recipe.output_name or recipe.name,
                    recipe_id=recipe.recipe_id,
                    profession_id=recipe.profession_id,
                    quantity=1,
                    payment=payment,
                    recipe_fee=draft.recipe_fee,
                    data={"materials": held, "level": client.level},
                )
            )

    async def publish_item(
        self,
        actor: int,
        order_id: UUID,
        position: int,
        quantity: int,
        payment: int,
        *,
        now: datetime | None = None,
    ) -> None:
        now = now or datetime.now(UTC)
        _check_payment(payment)
        if not 0 <= position < len(CATALOG):
            raise CraftOrderError("unavailable")
        wanted = CATALOG[position]
        if wanted.kind == "equipment":
            quantity = 1
        if not 1 <= quantity <= MAX_QUANTITY:
            raise CraftOrderError("quantity")
        async with self.sessions.begin() as session:
            client = await self._character(session, actor, lock=True)
            if await session.get(CraftOrder, order_id) is not None:
                return
            await self._require_slot(session, client.id, now)
            if client.crowns < payment:
                raise CraftOrderError("crowns")
            client.crowns -= payment
            session.add(
                _new_order(
                    order_id,
                    self.server_id,
                    client.id,
                    now,
                    kind="item",
                    title=wanted.title,
                    quantity=quantity,
                    payment=payment,
                    recipe_fee=0,
                    data={"wanted": {f: getattr(wanted, f) for f in CatalogItem.__slots__}},
                )
            )

    # ------------------------------------------------------- cancelar/expirar

    async def cancel(self, actor: int, order_id: UUID) -> None:
        async with self.sessions.begin() as session:
            order = await self._locked_order(session, order_id)
            client = await self._character(session, actor, lock=True)
            if order.client_character_id != client.id:
                raise CraftOrderError("unavailable")
            await self._give_back(session, order, client)
            order.status = "cancelled"
            order.closed_at = datetime.now(UTC)

    async def run_maintenance(
        self, *, now: datetime | None = None, limit: int = 100
    ) -> tuple[Expired, ...]:
        """Devolve o que estava guardado nas Encomendas vencidas."""
        now = now or datetime.now(UTC)
        notices = []
        async with self.sessions.begin() as session:
            orders = (
                await session.scalars(
                    select(CraftOrder)
                    .where(
                        CraftOrder.server_id == self.server_id,
                        CraftOrder.status == "open",
                        CraftOrder.expires_at <= now,
                    )
                    .order_by(CraftOrder.client_character_id, CraftOrder.id)
                    .limit(limit)
                    .with_for_update(skip_locked=True)
                )
            ).all()
            for order in orders:
                client = (
                    await self._lock_characters(session, [order.client_character_id])
                ).get(order.client_character_id)
                if client is not None:
                    await self._give_back(session, order, client)
                    if await notification_enabled(session, client.id, "market"):
                        notices.append(Expired(client.telegram_id, order.title))
                order.status = "expired"
                order.closed_at = now
        return tuple(notices)

    async def _give_back(self, session, order, client) -> None:
        client.crowns += order.payment + order.recipe_fee
        for position, (material_id, quantity, bound) in enumerate(order.data.get("materials", ())):
            await return_to_owner(
                session,
                client,
                "material",
                {"material_id": material_id, "bound": bound},
                quantity,
                f"market:order:{order.id.hex}:{position}",
            )

    # ------------------------------------------------------------- atender

    async def fulfil_craft(
        self, actor: int, order_id: UUID, *, now: datetime | None = None
    ) -> Delivery:
        now = now or datetime.now(UTC)
        async with self.sessions.begin() as session:
            order = await self._locked_order(session, order_id, now=now, kind="craft")
            artisan, client = await self._pair(session, actor, order)
            recipe = canonical_recipe(order.recipe_id or "")
            professions = await self._professions(session, artisan.id, lock=True)
            known = await self._unlocks(session, artisan.id)
            if recipe is None or not _can_make(recipe, professions, known):
                raise CraftOrderError("artisan")
            row = professions[recipe.profession_id]
            bound = any(flag for _m, _q, flag in order.data["materials"])
            # Nível do item pelo nível do cliente na hora do pedido.
            view = self.crafting._recipe_view(
                _Client(order.data["level"]), recipe, None, (), None, False
            )
            view = _CraftedView(
                view.item_level, bool(view.result_bound) or bound, order.data["level"]
            )
            seed = f"order:{order.id.hex}"
            if basics_saved(row.level, seed):
                for material_id, quantity, flag in order.data["materials"]:
                    if material_id in BASIC_MATERIALS:
                        await return_to_owner(
                            session,
                            client,
                            "material",
                            {"material_id": material_id, "bound": flag},
                            quantity,
                            f"market:order:{order.id.hex}:saved:{material_id}",
                        )
            await self.crafting._materialize_and_deliver(
                session,
                client,
                recipe,
                _Receipt(seed, seed),
                view,
                crafted_by=signature(artisan.name, row.level),
            )
            await self.crafting.professions.progress_after_craft(
                session, artisan, recipe.profession_id, recipe.required_level, recipe.grade
            )
            return await self._close(session, order, artisan, client, now)

    async def fulfil_item(
        self, actor: int, order_id: UUID, source_id: UUID, *, now: datetime | None = None
    ) -> Delivery:
        now = now or datetime.now(UTC)
        async with self.sessions.begin() as session:
            order = await self._locked_order(session, order_id, now=now, kind="item")
            supplier, client = await self._pair(session, actor, order, guard=True)
            wanted = _item_of(order.data)
            entries = await negotiable_entries(session, supplier.id, wanted.kind)
            entry = next((e for e in entries if e.id == source_id), None)
            if entry is None or not _matches(entry, wanted, order.quantity):
                raise CraftOrderError("item")
            try:
                taken = await take_from_inventory(
                    session, supplier.id, wanted.kind, source_id, order.quantity
                )
            except EscrowError as exc:
                raise CraftOrderError("item") from exc
            snapshot = dict(taken.snapshot)
            if wanted.kind == "equipment":
                snapshot["payload"] = {
                    k: v for k, v in snapshot["payload"].items() if k != "favorite"
                }
            await return_to_owner(
                session,
                client,
                wanted.kind,
                snapshot,
                order.quantity,
                f"market:order:{order.id.hex}",
            )
            return await self._close(session, order, supplier, client, now)

    async def _close(self, session, order, supplier, client, now) -> Delivery:
        fee_bps = (await character_work_levels(session, supplier.id)).market_fee_bps
        split = split_sale(0, 0, order.payment, fee_bps)
        if supplier.crowns + split.net > BIGINT_MAX:
            raise CraftOrderError("wallet")
        supplier.crowns += split.net
        order.status = "delivered"
        order.supplier_character_id = supplier.id
        order.fee = split.fee
        order.net = split.net
        order.closed_at = now
        await record_linked_cooccurrence(
            session,
            server_id=self.server_id,
            activity_kind="craft_order",
            activity_reference=str(order.id),
            characters=[client, supplier],
            now=now,
        )
        notify = await notification_enabled(session, client.id, "market")
        await session.flush()
        return Delivery(
            order.title,
            order.quantity,
            split.net,
            split.fee,
            client.name,
            supplier.name,
            client.telegram_id,
            notify,
        )

    # ------------------------------------------------------------- auxiliares

    async def _character(self, session, actor, *, lock=False, guard=False) -> Character:
        return await require_trading_character(
            session, actor, self.server_id, lock=lock, guard=guard, error=CraftOrderError
        )

    async def _lock_characters(self, session, ids) -> dict:
        rows = (
            await session.scalars(
                select(Character)
                .where(Character.id.in_([i for i in ids if i is not None]))
                .order_by(Character.id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
        ).all()
        return {row.id: row for row in rows}

    async def _pair(self, session, actor, order, *, guard=False):
        """``(quem atende, cliente)``, travados em ordem de id."""
        me = await self._character(session, actor)
        if me.id == order.client_character_id:
            raise CraftOrderError("own")
        rows = await self._lock_characters(session, [me.id, order.client_character_id])
        client = rows.get(order.client_character_id)
        if client is None:
            raise CraftOrderError("unavailable")
        if guard:
            await self._character(session, actor, guard=True)
        return rows[me.id], client

    async def _locked_order(self, session, order_id, *, now=None, kind=None) -> CraftOrder:
        order = await session.scalar(
            select(CraftOrder)
            .where(CraftOrder.id == order_id, CraftOrder.server_id == self.server_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        if order is None or order.status != "open" or (kind and order.kind != kind):
            raise CraftOrderError("unavailable")
        if now is not None and order.expires_at <= now:
            raise CraftOrderError("unavailable")
        return order

    async def _require_slot(self, session, client_id, now) -> None:
        count = await session.scalar(
            select(func.count(CraftOrder.id)).where(
                CraftOrder.client_character_id == client_id,
                CraftOrder.status == "open",
                CraftOrder.expires_at > now,
            )
        )
        if int(count or 0) >= ORDER_SLOTS:
            raise CraftOrderError("slots")

    async def _open(self, session, actor_id, kind, now):
        return (
            await session.scalars(
                select(CraftOrder)
                .where(
                    CraftOrder.server_id == self.server_id,
                    CraftOrder.kind == kind,
                    CraftOrder.status == "open",
                    CraftOrder.expires_at > now,
                    CraftOrder.client_character_id != actor_id,
                )
                .order_by(CraftOrder.created_at, CraftOrder.id)
            )
        ).all()

    async def _view(self, session, order) -> OrderView:
        client = (
            await session.get(Character, order.client_character_id)
            if order.client_character_id
            else None
        )
        return OrderView(
            order.id,
            order.kind,
            order.title,
            order.quantity,
            order.payment,
            order.recipe_fee,
            order.expires_at,
            canonical_recipe(order.recipe_id) if order.recipe_id else None,
            _item_of(order.data),
            order.profession_id,
            client.name if client else "",
        )

    @staticmethod
    async def _professions(session, character_id, *, lock=False) -> dict:
        statement = select(CharacterProfession).where(
            CharacterProfession.character_id == character_id
        )
        if lock:
            statement = statement.with_for_update()
        return {row.profession_id: row for row in (await session.scalars(statement)).all()}

    @staticmethod
    async def _unlocks(session, character_id) -> set[str]:
        return set(
            (
                await session.scalars(
                    select(Unlock.unlock_id).where(Unlock.character_id == character_id)
                )
            ).all()
        )


@dataclass(frozen=True, slots=True)
class _Client:
    """O que ``_recipe_view`` lê do cliente para saber o nível e o vínculo do item."""

    level: int
    crowns: int = 0
    delivery_blocked: bool = False


@dataclass(frozen=True, slots=True)
class _CraftedView:
    item_level: int | None
    result_bound: bool
    level: int


@dataclass(frozen=True, slots=True)
class _Receipt:
    seed: str
    source_key: str


def _new_order(order_id, server_id, client_id, now, **values) -> CraftOrder:
    return CraftOrder(
        id=order_id or uuid4(),
        server_id=server_id,
        client_character_id=client_id,
        status="open",
        created_at=now,
        expires_at=now + ORDER_DURATION,
        **values,
    )


def _check_payment(payment: int) -> None:
    if not 1 <= payment <= BIGINT_MAX // 2:
        raise CraftOrderError("payment")


def _can_make(recipe, professions: dict, known: set[str]) -> bool:
    row = professions.get(recipe.profession_id)
    gate = knowledge_id(recipe)
    return (
        recipe_orderable(recipe)
        and row is not None
        and (gate is None or gate in known)
        and row.level >= required_profession_level(recipe, row.slot)
    )


def _matches(entry, wanted: CatalogItem, quantity: int) -> bool:
    """A entrada da bolsa serve ao pedido: mesma coisa, sem vínculo e em quantidade."""
    if not entry.eligible or entry.quantity < quantity:
        return False
    snapshot = entry.snapshot or {}
    if wanted.kind == "equipment":
        return (
            snapshot.get("item_name") == wanted.key
            and entry.rarity == wanted.rarity
            and profession_grade_of_item(int(snapshot.get("item_level") or 1)) == wanted.grade
        )
    if wanted.kind == "material":
        return snapshot.get("material_id") == wanted.key
    if wanted.kind == "consumable":
        return snapshot.get("consumable_id") == wanted.key
    return (
        snapshot.get("family") == wanted.key
        and (entry.rarity or "")[:3] == (wanted.rarity or "")[:3]
        and entry.grade == wanted.grade
    )


def recipes_to_order(profession_id: str) -> tuple[RecipeDefinition, ...]:
    if profession_id not in PROFESSION_BY_ID:
        raise CraftOrderError("unavailable")
    return tuple(r for r in recipes_for(profession_id) if recipe_orderable(r))


__all__ = [
    "Candidate",
    "CraftDraft",
    "CraftOrderError",
    "CraftOrderService",
    "Delivery",
    "OrderView",
    "recipes_to_order",
]
