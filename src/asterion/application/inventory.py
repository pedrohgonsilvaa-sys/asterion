"""Read-only Inventory and Pending views used by Telegram system navigation."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.inventory_capacity import (
    INVENTORY_CAPACITY,
    PENDING_CAPACITY,
    inventory_capacity,
    inventory_slot_counts,
    pending_capacity,
)
from asterion.application.item_order import name_then_rarity_key, rarity_rank
from asterion.application.vigor import reconcile_character_vigor, utcnow
from asterion.domain.consumables import (
    BELT_MAX,
    VIGOR_DAILY_MAX,
    ConsumableFamily,
    usable_at,
    vigor_potion_usable,
)
from asterion.domain.consumables import definition as consumable_definition
from asterion.domain.equipment import assignment_for_item_slot
from asterion.domain.item_names import is_enchantment_name, rune_title
from asterion.domain.professions import COMPONENT_NAMES
from asterion.domain.recipe_items import is_recipe_item_family
from asterion.infrastructure.db.models import (
    BlockedDelivery,
    Character,
    CharacterEquipmentSlot,
    ConsumableStack,
    EquipmentItem,
    GameActivity,
    MaterialStack,
    PendingItem,
    RuneStack,
)

REGIONAL_RUNE_TITLES = {
    'Meridiano': rune_title('Meridiano'),
    'Prumo': rune_title('Prumo'),
    'Horizonte': rune_title('Horizonte'),
    'Marco': rune_title('Marco'),
    'Distância': rune_title('Distância'),
    'Abrigo': rune_title('Abrigo'),
    'Desvio': rune_title('Desvio'),
    'Referência': rune_title('Referência'),
    'Dique': rune_title('Dique'),
    'Contenção': rune_title('Contenção'),
    'Junco': rune_title('Junco'),
    'Triagem': rune_title('Triagem'),
    'Emergência': rune_title('Emergência'),
    'Restituição': rune_title('Restituição'),
    'Margem': rune_title('Margem'),
    'Válvula': rune_title('Válvula'),
}

VALID_CATEGORIES = (
    "all", "equipment", "consumables", "materials", "runes", "enchantments", "recipes"
)

MATERIAL_LABELS = {
    "material.dungeon_key": "Chave da Masmorra",
    "material.tdo.ferro_de_fuligem": "Ferro de Fuligem",
    "material.tdo.couro_escoriado": "Couro Escoriado",
    "material.tdo.erva_cinzenta": "Erva Cinzenta",
    "material.tdo.residuo_ocaso": "Resíduo do Ocaso",
    "material.tdo.catalisador_elite_i": "Catalisador de Elite I",
    "material.tdo.fragmento_aprimoramento_i": "Pó de Têmpera I",
    "material.tdo.nucleo_vigia_partido": "Olho Partido",
    "material.vde.nucleo_matriarca_das_raizes": "Semente Mãe",
    "material.tdo.nucleo_cripta_ocaso": "Brasa Sepulcral",
    "material.tdo.nucleo_galerias_vigia": "Lanterna Morta",
    "material.vde.ferro_enredado": "Ferro Enredado",
    "material.vde.couro_musgoso": "Couro Musgoso",
    "material.vde.erva_de_turfa": "Erva de Turfa",
    "material.vde.resina_enredada": "Resina Enredada",
    "material.vde.catalisador_elite_ii": "Catalisador de Elite II",
    "material.vde.fragmento_aprimoramento_ii": "Pó de Têmpera II",
    "material.vde.nucleo_fosso_raizes": "Raiz Funda",
    "material.vde.nucleo_no_antigo": "Nó Vivo",
    "material.nareth.bronze_de_marco": "Bronze de Marco",
    "material.nareth.couro_de_horizonte": "Couro de Horizonte",
    "material.nareth.erva_de_vento": "Erva de Vento",
    "material.nareth.po_de_eixo": "Pó de Eixo",
    "material.nareth.catalisador_elite_iii": "Catalisador de Elite III",
    "material.nareth.fragmento_aprimoramento_iii": "Pó de Têmpera III",
    "material.varzeas.ferro_de_salmoura": "Ferro de Salmoura",
    "material.varzeas.couro_de_varzea": "Couro de Várzea",
    "material.varzeas.junco_ferruginoso": "Junco Ferruginoso",
    "material.varzeas.soro_antigo": "Soro Antigo",
    "material.varzeas.catalisador_elite_iv": "Catalisador de Elite IV",
    "material.varzeas.fragmento_aprimoramento_iv": "Pó de Têmpera IV",
    "material.varzeas.nucleo_enfermaria_afundada": "Febre Afogada",
    "material.varzeas.nucleo_cisterna_transferencia": "Gota Turva",
    "material.varzeas.nucleo_matriz_rubra": "Pulso Rubro",
    "material.altos.ferro_contrapeso": "Ferro de Contrapeso",
    "material.altos.couro_escarpa": "Couro de Escarpa",
    "material.altos.liquen_pedreira": "Líquen de Pedreira",
    "material.altos.cinza_basalto": "Cinza de Basalto",
    "material.special.altos.core.colosso_cinereo": "Peito do Colosso",
    "material.special.altos.core.pedreira_contrapeso": "Pedra-Lastro",
    "material.tdo.catalisador_elite_v": "Catalisador de Elite V",
    "material.tdo.catalisador_elite_vi": "Catalisador de Elite VI",
    "material.tdo.fragmento_aprimoramento_v": "Pó de Têmpera V",
    "material.tdo.fragmento_aprimoramento_vi": "Pó de Têmpera VI",
    "material.confins.ferro_baliza": "Ferro de Baliza",
    "material.confins.couro_marcha": "Couro de Marcha",
    "material.confins.musgo_limiar": "Musgo de Limiar",
    "material.confins.po_referencia": "Pó de Referência",
    "material.special.confins.core.arquivo_retorno": "Folha do Retorno",
    "material.special.confins.core.camara_contradicoes": "Eco Contrário",
    "material.special.confins.core.regente_fraturado": "Registro Sobreposto",
    "material.flagelo.fragmento_cinza_condensada": "Cinza Densa",
    "material.flagelo.fibra_laco_morto": "Laço Morto",
    "material.flagelo.marco_meridiano_partido": "Marco Partido",
    "material.flagelo.coagulo_salmoura_rubra": "Coágulo Rubro",
    "material.flagelo.peso_fraturado": "Peso Fraturado",
    "material.flagelo.fragmento_leitura_incompativel": "Leitura Avessa",
    "material.nareth.nucleo_arconte_invertido": "Coroa Invertida",
    "material.nareth.nucleo_galerias_meridiano": "Agulha Cega",
    "material.nareth.nucleo_observatorio_afundado": "Lente Submersa",
    "material.special.altos.core.bastilha_profunda": "Chave Funda",
    **COMPONENT_NAMES,
}

@dataclass(frozen=True)
class InventoryEntry:
    kind: str
    key: str
    title: str
    quantity: int = 1
    rarity: str | None = None
    slot: str | None = None
    item_level: int | None = None
    grade: int | None = None
    bound: bool = False
    payload: dict | None = None
    equipped_slot: str | None = None

    @property
    def equipped(self) -> bool:
        return self.equipped_slot is not None


@dataclass(frozen=True)
class InventoryView:
    kind: str
    character_id: UUID
    used_slots: int
    capacity: int = INVENTORY_CAPACITY
    equipment_slots: int = 0
    consumable_slots: int = 0
    material_slots: int = 0
    rune_slots: int = 0
    category: str | None = None
    entries: tuple[InventoryEntry, ...] = ()
    pending_count: int = 0
    pending_capacity: int = PENDING_CAPACITY
    blocked_delivery_count: int = 0
    vigor: int | None = None
    max_vigor: int = 100
    vigor_usable: bool = False
    # Por que a Poção não pode ser bebida agora: level, busy, limit ou full.
    use_problem: str = ""
    secondary_blocked_by_two_handed: bool = False
    # Nível de quem olha (avisa "Requer nível") e, no detalhe, quantos frascos estão no cinto.
    character_level: int = 0
    on_belt: int = 0
    # Frasco Reforçado e Odre de Vigor: dá para usar agora? E a linha do que já está aberto.
    upgrade_usable: bool = False
    daily_line: str = ""


# GDD 23.2 names five delivery origins. Market and Service have no delivery yet;
# when they do, their source keys must start with these prefixes.
ORIGIN_PREFIXES = (
    (("activity:", "explore:", "dungeon:", "dungeon."), "Loot"),
    (("market:",), "Mercado"),
    (("benefit:",), "Benefícios"),
    (("craft:",), "Crafting"),
    (("service:",), "Serviço"),
)


def origin_label(source_key: str) -> str:
    """Translate an internal delivery source into the category shown to the player."""

    for prefixes, label in ORIGIN_PREFIXES:
        if source_key.startswith(prefixes):
            return label
    return "Recompensa"


def consumable_inventory_entry(
    item_id: str, quantity: int, source_id: UUID | None = None
) -> InventoryEntry:
    """Resolve existing stock IDs through the canonical item catalog."""
    item = consumable_definition(item_id)
    return InventoryEntry(
        kind="consumable",
        key=item_id,
        title=item.name if item is not None else item_id,
        quantity=quantity,
        grade=item.grade if item is not None else None,
        payload=(
            {
                "family": item.family.value,
                "region": item.region,
                "use_context": item.use_context.value,
                "target": item.target.value,
                "round_eligible": item.round_eligible,
                **({"warehouse_source_id": str(source_id)} if source_id else {}),
            }
            if item is not None
            else None
        ),
    )


def _entry_order(entry: InventoryEntry) -> tuple[str, int]:
    return name_then_rarity_key(entry.title, entry.rarity)



def pending_group_key(row: PendingItem) -> str:
    """Itens iguais empilham nas Entregas: mesmo tipo e mesma ficha, sem a origem.

    Equipamento tem id próprio no payload, então cada peça fica sozinha.
    """
    payload = dict(row.payload or {})
    payload = {k: v for k, v in payload.items() if k not in {"origin", "source_key"}}
    return f"{row.kind}|{json.dumps(payload, sort_keys=True, default=str)}"


def stack_pending_entries(rows) -> tuple[InventoryEntry, ...]:
    """Une as linhas pendentes iguais numa só, com a soma das quantidades.

    A chave da linha é o id da primeira linha do grupo; ``payload["group_rows"]`` diz quantas
    linhas o grupo tem (o resgate usa isso).
    """
    groups: dict[str, list[PendingItem]] = {}
    for row in rows:
        groups.setdefault(pending_group_key(row), []).append(row)
    entries: list[InventoryEntry] = []
    for members in groups.values():
        first = InventoryService.pending_entry(members[0])
        entries.append(
            replace(
                first,
                quantity=sum(row.quantity for row in members),
                payload={**(first.payload or {}), "group_rows": len(members)},
            )
        )
    return tuple(entries)

class InventoryService:
    """Server-authoritative read model for Inventory and Pending navigation.

    This block deliberately exposes no mutation that the Sources have not defined.
    """

    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        self.sessions = sessions
        self.server_id = server_id

    async def root(self, actor: int) -> InventoryView | None:
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            counts = await self._counts(session, character.id)
            pending = int(
                await session.scalar(
                    select(func.count(PendingItem.id)).where(
                        PendingItem.character_id == character.id
                    )
                )
                or 0
            )
            blocked = int(
                await session.scalar(
                    select(func.count(BlockedDelivery.id)).where(
                        BlockedDelivery.character_id == character.id,
                        BlockedDelivery.status == "pending",
                    )
                )
                or 0
            )
            return InventoryView(
                kind="inventory_root",
                character_id=character.id,
                character_level=character.level,
                used_slots=sum(counts.values()),
                capacity=await inventory_capacity(session, character.id),
                pending_capacity=await pending_capacity(session, character.id),
                equipment_slots=counts["equipment"],
                consumable_slots=counts["consumables"],
                material_slots=counts["materials"],
                rune_slots=counts["runes"],
                pending_count=pending,
                blocked_delivery_count=blocked,
            )

    async def category(self, actor: int, category: str) -> InventoryView | None:
        if category not in VALID_CATEGORIES:
            return None
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            counts = await self._counts(session, character.id)
            entries = await self._entries(session, character.id, category)
            secondary_blocked = any(
                entry.equipped_slot == "Principal"
                and (assignment := assignment_for_item_slot(entry.slot or "")) is not None
                and assignment.two_handed
                for entry in entries
            )
            return InventoryView(
                kind="inventory_category",
                character_id=character.id,
                character_level=character.level,
                used_slots=sum(counts.values()),
                capacity=await inventory_capacity(session, character.id),
                pending_capacity=await pending_capacity(session, character.id),
                equipment_slots=counts["equipment"],
                consumable_slots=counts["consumables"],
                material_slots=counts["materials"],
                rune_slots=counts["runes"],
                category=category,
                entries=tuple(entries),
                secondary_blocked_by_two_handed=secondary_blocked,
            )

    async def consumable_detail(self, actor: int, item_id: str) -> InventoryView | None:
        item = consumable_definition(item_id)
        if item is None:
            return None
        async with self.sessions.begin() as session:
            character = await session.scalar(
                select(Character)
                .where(Character.telegram_id == actor, Character.server_id == self.server_id)
                .with_for_update()
            )
            if character is None:
                return None
            await reconcile_character_vigor(session, character)
            counts = await self._counts(session, character.id)
            stack = (
                await session.execute(
                    select(ConsumableStack.quantity, ConsumableStack.belt_quantity).where(
                        ConsumableStack.character_id == character.id,
                        ConsumableStack.consumable_id == item_id,
                    )
                )
            ).one_or_none()
            quantity, on_belt = stack or (0, 0)
            entry = consumable_inventory_entry(item_id, int(quantity))
            vigor_usable = False
            use_problem = ""
            # Import tardio: ``application.consumables`` importa o cinto, que importa esta camada.
            from asterion.application.consumables import upgrade_problem, vigor_used_today

            used_today = vigor_used_today(character, utcnow())
            daily_line = {
                ConsumableFamily.VIGOR: (
                    f"🥤 <b>Limite Diário</b> · <code>{used_today}/{character.vigor_slots}</code>"
                ),
                ConsumableFamily.BELT_UPGRADE: (
                    f"🎒 <b>Espaços do Cinto</b> · <code>{character.belt_slots}/{BELT_MAX}</code>"
                ),
                ConsumableFamily.VIGOR_UPGRADE: (
                    f"🥤 <b>Limite Diário</b> · (<code>{character.vigor_slots}/{VIGOR_DAILY_MAX}"
                    + (
                        f" → {item.step}/{VIGOR_DAILY_MAX}"
                        if item.family is ConsumableFamily.VIGOR_UPGRADE
                        and item.step > character.vigor_slots
                        else ""
                    )
                    + "</code>)"
                ),
            }.get(item.family, "")
            if item.family == ConsumableFamily.VIGOR:
                active = await session.scalar(
                    select(GameActivity.id).where(
                        GameActivity.character_id == character.id,
                        GameActivity.status == "active",
                    )
                )
                if not usable_at(item_id, character.level):
                    use_problem = "level"
                elif active is not None:
                    use_problem = "busy"
                elif used_today >= character.vigor_slots:
                    use_problem = "limit"
                elif not vigor_potion_usable(character.vigor, character.max_vigor):
                    use_problem = "full"
                vigor_usable = entry.quantity > 0 and not use_problem
            return InventoryView(
                kind="inventory_consumable_detail",
                character_id=character.id,
                character_level=character.level,
                used_slots=sum(counts.values()),
                capacity=await inventory_capacity(session, character.id),
                pending_capacity=await pending_capacity(session, character.id),
                consumable_slots=counts["consumables"],
                category="consumables",
                entries=(entry,),
                vigor=character.vigor,
                max_vigor=character.max_vigor,
                vigor_usable=vigor_usable,
                use_problem=use_problem,
                on_belt=on_belt,
                upgrade_usable=entry.quantity > 0
                and (
                    character.level >= item.required_level
                    if item.family is ConsumableFamily.ELIXIR
                    else upgrade_problem(character, item) is None
                ),
                daily_line=daily_line,
            )

    async def pending(self, actor: int) -> InventoryView | None:
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            counts = await self._counts(session, character.id)
            rows = (
                await session.scalars(
                    select(PendingItem)
                    .where(PendingItem.character_id == character.id)
                    .order_by(PendingItem.source_key, PendingItem.id)
                )
            ).all()
            # v1.29: ordem alfabética e, em nomes iguais, da raridade menor para a maior.
            rows = sorted(
                rows,
                key=lambda row: name_then_rarity_key(
                    self.pending_entry(row).title, (row.payload or {}).get("rarity")
                ),
            )
            blocked_rows = (
                await session.scalars(
                    select(BlockedDelivery)
                    .where(
                    BlockedDelivery.character_id == character.id,
                    BlockedDelivery.status == "pending",
                    )
                    .order_by(BlockedDelivery.created_at, BlockedDelivery.id)
                )
            ).all()
            blocked = len(blocked_rows)
            entries = stack_pending_entries(rows) + tuple(
                self._blocked_entry(row) for row in blocked_rows
            )
            return InventoryView(
                kind="pending_root",
                character_id=character.id,
                character_level=character.level,
                used_slots=sum(counts.values()),
                capacity=await inventory_capacity(session, character.id),
                pending_capacity=await pending_capacity(session, character.id),
                equipment_slots=counts["equipment"],
                consumable_slots=counts["consumables"],
                material_slots=counts["materials"],
                rune_slots=counts["runes"],
                entries=entries,
                pending_count=len(rows),
                blocked_delivery_count=int(blocked),
            )

    async def _character(self, session: AsyncSession, actor: int) -> Character | None:
        return await session.scalar(
            select(Character).where(
                Character.telegram_id == actor,
                Character.server_id == self.server_id,
            )
        )

    async def _counts(self, session: AsyncSession, character_id: UUID) -> dict[str, int]:
        return await inventory_slot_counts(session, character_id)

    async def _entries(
        self,
        session: AsyncSession,
        character_id: UUID,
        category: str,
    ) -> list[InventoryEntry]:
        if category == "all":
            entries: list[InventoryEntry] = []
            for part in (
                "equipment", "consumables", "materials", "runes", "enchantments", "recipes"
            ):
                entries.extend(await self._entries(session, character_id, part))
            return entries
        if category == "equipment":
            rows = (
                await session.scalars(
                    select(EquipmentItem)
                    .where(EquipmentItem.character_id == character_id)
                    .order_by(
                        rarity_rank(EquipmentItem.rarity), EquipmentItem.item_name, EquipmentItem.id
                    )
                )
            ).all()
            equipped_slots = {
                equipment_item_id: slot
                for slot, equipment_item_id in (
                    await session.execute(
                        select(
                            CharacterEquipmentSlot.slot,
                            CharacterEquipmentSlot.equipment_item_id,
                        ).where(CharacterEquipmentSlot.character_id == character_id)
                    )
                ).all()
            }
            return sorted([
                InventoryEntry(
                    kind="equipment",
                    key=str(row.id),
                    title=row.item_name,
                    rarity=row.rarity,
                    slot=row.slot,
                    item_level=row.item_level,
                    bound=row.bound,
                    payload={**dict(row.payload or {}), "warehouse_source_id": str(row.id)},
                    equipped_slot=equipped_slots.get(row.id),
                )
                for row in rows
            ], key=_entry_order)
        if category == "consumables":
            rows = (
                await session.scalars(
                    select(ConsumableStack)
                    .where(
                        ConsumableStack.character_id == character_id,
                        ConsumableStack.quantity > 0,
                    )
                    .order_by(ConsumableStack.consumable_id)
                )
            ).all()
            return sorted([
                consumable_inventory_entry(row.consumable_id, row.quantity, row.id)
                for row in rows
            ], key=_entry_order)
        if category == "materials":
            rows = (
                await session.scalars(
                    select(MaterialStack)
                    .where(
                        MaterialStack.character_id == character_id,
                        MaterialStack.quantity > 0,
                    )
                    .order_by(MaterialStack.material_id, MaterialStack.bound, MaterialStack.id)
                )
            ).all()
            return sorted([
                InventoryEntry(
                    kind="material",
                    key=row.material_id,
                    title=MATERIAL_LABELS.get(row.material_id, row.material_id),
                    quantity=row.quantity,
                    bound=row.bound,
                    payload={"warehouse_source_id": str(row.id)},
                )
                for row in rows
            ], key=_entry_order)
        rows = (
            await session.scalars(
                select(RuneStack)
                .where(
                    RuneStack.character_id == character_id,
                    RuneStack.quantity > 0,
                )
                .order_by(
                    rarity_rank(RuneStack.rarity),
                    RuneStack.family,
                    RuneStack.rarity,
                    RuneStack.grade,
                    RuneStack.bound,
                    RuneStack.id,
                )
            )
        ).all()
        # Encantamentos e Receitas ficam guardados junto das Runas, mas têm seção própria.
        def _section(family: str) -> str:
            if is_recipe_item_family(family):
                return "recipes"
            return "enchantments" if is_enchantment_name(family) else "runes"

        rows = [row for row in rows if _section(row.family) == category]
        return sorted([
            InventoryEntry(
                kind="rune",
                key=str(row.id),
                title=rune_title(row.family, row.grade),
                quantity=row.quantity,
                rarity=row.rarity,
                grade=row.grade,
                bound=row.bound,
                payload={"warehouse_source_id": str(row.id)},
            )
            for row in rows
        ], key=_entry_order)

    @staticmethod
    def pending_entry(row: PendingItem | BlockedDelivery) -> InventoryEntry:
        payload = dict(row.payload or {})
        if row.kind == "equipment":
            return InventoryEntry(
                kind="equipment",
                key=str(row.id),
                title=payload.get("item_name", "Equipamento"),
                quantity=row.quantity,
                rarity=payload.get("rarity"),
                slot=payload.get("slot"),
                item_level=payload.get("item_level"),
                bound=bool(payload.get("bound", False)),
                payload={**payload, "origin": row.source_key},
            )
        if row.kind == "rune":
            family = payload.get("family", "Desconhecida")
            return InventoryEntry(
                kind="rune",
                key=str(row.id),
                title=rune_title(family, payload.get("grade")),
                quantity=row.quantity,
                rarity=payload.get("rarity"),
                grade=payload.get("grade", 1),
                bound=bool(payload.get("bound", False)),
                payload={**payload, "origin": row.source_key},
            )
        if row.kind == "material":
            material_id = payload.get("material_id", "material")
            return InventoryEntry(
                kind="material",
                key=str(row.id),
                title=MATERIAL_LABELS.get(material_id, material_id),
                quantity=row.quantity,
                bound=bool(payload.get("bound", False)),
                payload={**payload, "origin": row.source_key},
            )
        if row.kind == "consumable":
            consumable_id = payload.get("consumable_id", "")
            definition = consumable_definition(consumable_id)
            return InventoryEntry(
                kind="consumable",
                key=str(row.id),
                title=definition.name if definition is not None else "Consumível",
                quantity=row.quantity,
                grade=definition.grade if definition is not None else None,
                bound=bool(payload.get("bound", False)),
                payload={**payload, "origin": row.source_key},
            )
        return InventoryEntry(
            kind=row.kind,
            key=str(row.id),
            title="Entrega Pendente",
            quantity=row.quantity,
            payload={**payload, "origin": row.source_key},
        )

    @staticmethod
    def _blocked_entry(row: BlockedDelivery) -> InventoryEntry:
        payload = dict(row.payload or {})
        return InventoryEntry(
            kind="blocked_delivery",
            key=str(row.id),
            title=InventoryService.pending_entry(row).title,
            quantity=row.quantity,
            rarity=payload.get("rarity"),
            slot=payload.get("slot"),
            item_level=payload.get("item_level"),
            grade=payload.get("grade"),
            bound=bool(payload.get("bound", False)),
            payload={
                **payload,
                "origin": row.source_key,
                "delivery_kind": row.kind,
                "blocked": True,
            },
        )
