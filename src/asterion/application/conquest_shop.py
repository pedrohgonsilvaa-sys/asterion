"""Carteira e compra das lojas da Guilda e da Arena.

Cada ganho e cada compra viram uma linha no extrato (``conquest_ledger``), com chave única por
personagem: repetir a mesma liquidação ou o mesmo toque não paga nem cobra duas vezes.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.equipment import equipment_instance_payload
from asterion.application.inventory_capacity import inventory_capacity, inventory_slots
from asterion.domain import conquest_shop as rules
from asterion.domain.equipment_modifications import equipment_grade
from asterion.domain.road import materialize_regional_equipment
from asterion.infrastructure.db.models import (
    Character,
    ConquestLedger,
    ConquestWallet,
    ConsumableStack,
    EquipmentItem,
    GuildMember,
)

STACK_LIMIT = 99
EARN = "earn"
BUY_EQUIPMENT = "buy:equipment"
BUY_CONSUMABLE = "buy:consumable"


@dataclass(frozen=True, slots=True)
class ConquestShopView:
    shop: str
    balance: int
    revision: int
    level: int
    offers: tuple[rules.Offer, ...]
    equipment_left: int


@dataclass(frozen=True, slots=True)
class PurchaseOutcome:
    ok: bool
    reason: str | None = None
    name: str | None = None


async def _wallet(session: AsyncSession, character_id: UUID, shop: str) -> ConquestWallet:
    await session.execute(
        insert(ConquestWallet)
        .values(character_id=character_id, shop=shop, balance=0, revision=0)
        .on_conflict_do_nothing()
    )
    wallet = await session.scalar(
        select(ConquestWallet)
        .where(ConquestWallet.character_id == character_id, ConquestWallet.shop == shop)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    assert wallet is not None
    return wallet


async def _earned_since(session, character_id: UUID, shop: str, since: datetime, prefix: str = ""):
    query = select(
        func.coalesce(func.sum(ConquestLedger.amount), 0), func.count(ConquestLedger.id)
    ).where(
        ConquestLedger.character_id == character_id,
        ConquestLedger.shop == shop,
        ConquestLedger.kind == EARN,
        ConquestLedger.created_at >= since,
    )
    if prefix:
        query = query.where(ConquestLedger.source_key.startswith(prefix, autoescape=True))
    total, count = (await session.execute(query)).one()
    return int(total), int(count)


async def _earn(session, wallet: ConquestWallet, amount: int, source_key: str, now) -> int:
    if amount <= 0:
        return 0
    added = await session.scalar(
        insert(ConquestLedger)
        .values(
            id=uuid4(),
            character_id=wallet.character_id,
            shop=wallet.shop,
            kind=EARN,
            amount=amount,
            source_key=source_key,
            created_at=now,
        )
        .on_conflict_do_nothing()
        .returning(ConquestLedger.id)
    )
    if added is None:
        return 0
    wallet.balance += amount
    wallet.revision += 1
    return amount


async def _earn_guild(session, character_id: UUID, amount: int, source_key: str, now) -> int:
    wallet = await _wallet(session, character_id, rules.GUILD)
    earned, _ = await _earned_since(session, character_id, rules.GUILD, rules.week_start(now))
    room = max(0, (rules.NUMBERS.guild_weekly_cap or 0) - earned)
    return await _earn(session, wallet, min(amount, room), source_key, now)


async def earn_guild_contribution(
    session: AsyncSession,
    character_id: UUID,
    contribution_id: UUID,
    before: int,
    applied: int,
    now: datetime,
) -> int:
    """Coroas da própria carteira em uma Obra. A Tesouraria não rende Insígnia a ninguém."""
    if not rules.shop_open(rules.GUILD):
        return 0
    amount = rules.contribution_insignias(before, applied)
    return await _earn_guild(session, character_id, amount, f"obra:{contribution_id}", now)


async def earn_guild_battle(
    session: AsyncSession,
    battle_id: UUID,
    results: dict[UUID, str],
    now: datetime,
    *,
    trio: bool = False,
    previous: dict[UUID, str] | None = None,
) -> None:
    """Batalha de Guilda: quem lutou recebe; quem perde recebe menos.

    No Trio cada luta paga metade; ``previous`` traz o resultado de quem já lutou na noite.
    """
    if not rules.shop_open(rules.GUILD):
        return
    for character_id in sorted(results, key=str):
        amount = rules.battle_insignias(
            results[character_id], trio=trio, previous=(previous or {}).get(character_id)
        )
        await _earn_guild(session, character_id, amount, f"batalha:{battle_id}", now)


async def earn_arena_match(
    session: AsyncSession,
    character_id: UUID,
    opponent_id: UUID,
    match_id: UUID,
    result: str,
    now: datetime,
) -> int:
    """Partida ranqueada: até o limite do dia, e o mesmo adversário só paga uma vez por dia."""
    if not rules.shop_open(rules.ARENA):
        return 0
    wallet = await _wallet(session, character_id, rules.ARENA)
    since = rules.day_start(now)
    _, paid = await _earned_since(session, character_id, rules.ARENA, since, "partida:")
    if paid >= (rules.NUMBERS.arena_daily_paid_matches or 0):
        return 0
    _, repeated = await _earned_since(
        session, character_id, rules.ARENA, since, f"partida:{opponent_id}:"
    )
    if repeated:
        return 0
    amount = rules.NUMBERS.match_marks.get(result, 0)
    return await _earn(session, wallet, amount, f"partida:{opponent_id}:{match_id}", now)


async def earn_arena_season(
    session: AsyncSession, character_id: UUID, chronicle_id: str, elo: str | None, now: datetime
) -> int:
    """Prêmio do fim da temporada (Crônica), pelo elo."""
    if elo is None or not rules.shop_open(rules.ARENA):
        return 0
    wallet = await _wallet(session, character_id, rules.ARENA)
    amount = rules.NUMBERS.season_marks.get(elo, 0)
    return await _earn(session, wallet, amount, f"temporada:{chronicle_id}", now)


class ConquestShopService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        if not server_id or len(server_id) > 64:
            raise ValueError("A trusted server id is required")
        self.sessions = sessions
        self.server_id = server_id

    async def _character(self, session, actor: int, shop: str, *, lock: bool = False):
        """Personagem com acesso à loja: ela está aberta e, na Guilda, ele é membro."""
        if shop not in rules.SHOPS or not rules.shop_open(shop):
            return None, "closed"
        query = select(Character).where(
            Character.telegram_id == actor, Character.server_id == self.server_id
        )
        character = await session.scalar(query.with_for_update() if lock else query)
        if character is None:
            return None, "no_character"
        if shop == rules.GUILD and await session.get(GuildMember, character.id) is None:
            return None, "no_guild"
        return character, None

    async def _equipment_left(self, session, character_id: UUID, shop: str, now) -> int:
        bought = await session.scalar(
            select(func.count(ConquestLedger.id)).where(
                ConquestLedger.character_id == character_id,
                ConquestLedger.shop == shop,
                ConquestLedger.kind == BUY_EQUIPMENT,
                ConquestLedger.created_at >= rules.week_start(now),
            )
        )
        return max(0, rules.NUMBERS.equipment_weekly_limit.get(shop, 0) - int(bought or 0))

    async def view(
        self, actor: int, shop: str, *, now: datetime | None = None
    ) -> ConquestShopView | str:
        """Estado da loja, ou o motivo de ela não abrir."""
        now = now or datetime.now(UTC)
        async with self.sessions() as session:
            character, reason = await self._character(session, actor, shop)
            if character is None:
                return reason
            wallet = await session.get(ConquestWallet, (character.id, shop))
            return ConquestShopView(
                shop,
                wallet.balance if wallet else 0,
                wallet.revision if wallet else 0,
                character.level,
                rules.offers(shop, equipment_grade(character.level)),
                await self._equipment_left(session, character.id, shop, now),
            )

    async def buy(
        self, actor: int, shop: str, key: str, revision: int, *, now: datetime | None = None
    ) -> PurchaseOutcome:
        """Compra 1 unidade. ``revision`` é a da tela: um segundo toque não compra de novo."""
        now = now or datetime.now(UTC)
        async with self.sessions.begin() as session:
            character, reason = await self._character(session, actor, shop, lock=True)
            if character is None:
                return PurchaseOutcome(False, reason)
            offer = next(
                (
                    row
                    for row in rules.offers(shop, equipment_grade(character.level))
                    if row.key == key
                ),
                None,
            )
            if offer is None:
                return PurchaseOutcome(False, "unknown_item")
            wallet = await _wallet(session, character.id, shop)
            if wallet.revision != revision:
                return PurchaseOutcome(False, "stale")
            if wallet.balance < offer.price:
                return PurchaseOutcome(False, "not_enough")
            if offer.kind == "equipment":
                if await self._equipment_left(session, character.id, shop, now) <= 0:
                    return PurchaseOutcome(False, "weekly_limit")
                delivered = await self._give_equipment(session, character, shop, offer)
            else:
                delivered = await self._give_consumable(session, character, offer)
            if not delivered:
                return PurchaseOutcome(False, "inventory_full")
            wallet.balance -= offer.price
            wallet.revision += 1
            session.add(
                ConquestLedger(
                    id=uuid4(),
                    character_id=character.id,
                    shop=shop,
                    kind=BUY_EQUIPMENT if offer.kind == "equipment" else BUY_CONSUMABLE,
                    amount=-offer.price,
                    source_key=f"compra:{wallet.revision}:{offer.key}",
                    created_at=now,
                )
            )
            return PurchaseOutcome(True, None, offer.name)

    @staticmethod
    async def _has_room(session, character: Character) -> bool:
        return await inventory_slots(session, character.id) < await inventory_capacity(
            session, character.id
        )

    async def _give_equipment(self, session, character, shop: str, offer) -> bool:
        if not await self._has_room(session, character):
            return False
        item_id = uuid4()
        payload = materialize_regional_equipment(
            f"conquest:{shop}:{item_id}",
            rules.EQUIPMENT_RARITY,
            character.level,
            offer.key,
            bound=True,
        )
        item_id, payload = equipment_instance_payload(payload, instance_id=item_id)
        session.add(
            EquipmentItem(
                id=item_id,
                character_id=character.id,
                source_key=f"conquest:{shop}:{item_id}",
                item_name=payload["item_name"],
                rarity=payload["rarity"],
                slot=payload["slot"],
                item_level=payload["item_level"],
                bound=True,
                payload=payload,
            )
        )
        return True

    async def _give_consumable(self, session, character, offer) -> bool:
        stack = await session.scalar(
            select(ConsumableStack)
            .where(
                ConsumableStack.character_id == character.id,
                ConsumableStack.consumable_id == offer.key,
            )
            .with_for_update()
        )
        if stack is not None and stack.quantity >= STACK_LIMIT:
            return False
        if (stack is None or stack.quantity <= 0) and not await self._has_room(session, character):
            return False
        if stack is None:
            session.add(
                ConsumableStack(character_id=character.id, consumable_id=offer.key, quantity=1)
            )
        else:
            stack.quantity += 1
        return True
