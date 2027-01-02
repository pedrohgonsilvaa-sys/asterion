"""Read-only equipment views for the Telegram character and inventory screens."""

from __future__ import annotations

from dataclasses import dataclass, replace
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.item_order import name_then_rarity_key, rarity_rank
from asterion.application.weapon_metadata import (
    WeaponMetadataPersistenceError,
    resolve_equipment_weapon,
)
from asterion.domain.armor_proficiency import ARMOR_CLASS_LABELS
from asterion.domain.equipment import (
    EquipmentSlot,
    assignment_for_item_slot,
    equippable_slots,
    parse_equipment_slot,
)
from asterion.domain.equipment_modifications import reroll_candidates
from asterion.domain.equipment_special import special_label
from asterion.domain.equipment_stats import (
    EquipmentConfigurationError,
    EquipmentStatContribution,
    equipment_stat_contribution,
    is_off_hand_main_weapon,
    item_snapshot_from_persisted,
)
from asterion.domain.item_passives import CHOOSER_KEY, OPTIONS_KEY, passive_line
from asterion.domain.regional_equipment import region_label
from asterion.domain.weapon_proficiency import weapon_proficiency_label
from asterion.infrastructure.db.models import (
    Character,
    CharacterEquipmentSlot,
    EquipmentItem,
)

RARITY_LABELS = {
    "comum": "Comum",
    "common": "Comum",
    "raro": "Raro",
    "rare": "Raro",
    "épico": "Épico",
    "epic": "Épico",
    "lendário": "Lendário",
    "legendary": "Lendário",
    "mítico": "Mítico",
    "mythic": "Mítico",
}


class EquipmentViewUnavailable(ValueError):
    """Stored equipment is missing, malformed, or not owned by the character."""


@dataclass(frozen=True, slots=True)
class EquipmentItemView:
    item_instance_id: UUID
    name: str
    rarity: str
    item_slot: str
    slot: EquipmentSlot
    item_level: int
    enhancement: int
    bound: bool
    contribution: EquipmentStatContribution
    equipped_slot: EquipmentSlot | None = None
    lore: str | None = None
    eligible: bool = True
    item_version: int = 0
    favorite: bool = False
    locked: bool = False
    runes: tuple[dict, ...] = ()
    enchantment: dict | None = None
    secondaries: tuple[tuple[str, str], ...] = ()
    reroll_available: bool = False
    weapon_form_label: str | None = None
    weapon_handedness_label: str | None = None
    weapon_slot_label: str | None = None
    weapon_compatibility_label: str | None = None
    weapon_proficiency_label: str | None = None
    armor_class_label: str | None = None
    region_label: str | None = None
    special_abilities: tuple[dict, ...] = ()
    template_id: str | None = None
    special_line: str | None = None  # marcador "Especial" + efeito; None em Lendário comum
    crafted_by: str | None = None  # "Feito por", do Ofício 25
    passive_line: str | None = None
    # Mestria: as passivas que o dono ainda pode escolher (só quem fabricou a peça).
    passive_options: tuple[str, ...] = ()
    set_key: str | None = None
    hand_slots: tuple[EquipmentSlot, ...] = ()  # posições que a peça aceita
    # Só na arma da Principal usada na Secundária: o valor cheio, mostrado entre parênteses.
    full_contribution: EquipmentStatContribution | None = None

    @property
    def equipped(self) -> bool:
        return self.equipped_slot is not None

    @property
    def two_handed(self) -> bool:
        assignment = assignment_for_item_slot(self.item_slot)
        return bool(assignment and assignment.two_handed)


@dataclass(frozen=True, slots=True)
class EquipmentSlotView:
    slot: EquipmentSlot
    item: EquipmentItemView | None = None
    blocked_by_two_handed: bool = False


@dataclass(frozen=True, slots=True)
class EquipmentRootView:
    character_id: UUID
    character_level: int
    combat_configuration_version: int
    slots: tuple[EquipmentSlotView, ...]


@dataclass(frozen=True, slots=True)
class EquipmentDetailView:
    character_id: UUID
    character_level: int
    combat_configuration_version: int
    item: EquipmentItemView


@dataclass(frozen=True, slots=True)
class EquipmentCandidatesView:
    character_id: UUID
    character_level: int
    combat_configuration_version: int
    slot: EquipmentSlot
    candidates: tuple[EquipmentItemView, ...]
    blocked_by_two_handed: bool = False


class EquipmentViewService:
    """Read-only Equipment UI model, scoped by Telegram actor and server."""

    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        if not server_id or len(server_id) > 64:
            raise ValueError("A trusted server id is required")
        self.sessions = sessions
        self.server_id = server_id

    async def root(self, actor: int) -> EquipmentRootView | None:
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            slots = await self._equipped_state(session, character)
            by_slot = {
                slot: await self._item_view(session, row, slot, character.level)
                for slot, row in slots.items()
            }
            main = by_slot.get(EquipmentSlot.PRINCIPAL)
            blocked = bool(main and main.two_handed)
            slot_views = tuple(
                EquipmentSlotView(
                    slot=slot,
                    item=by_slot.get(slot),
                    blocked_by_two_handed=(slot == EquipmentSlot.SECUNDARIA and blocked),
                )
                for slot in EquipmentSlot
            )
            self._validate_configuration(by_slot)
            return EquipmentRootView(
                character.id,
                character.level,
                character.combat_configuration_version,
                slot_views,
            )

    async def detail(self, actor: int, item_instance_id: UUID) -> EquipmentDetailView | None:
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            item = await session.scalar(
                select(EquipmentItem).where(
                    EquipmentItem.id == item_instance_id,
                    EquipmentItem.character_id == character.id,
                )
            )
            if item is None:
                return None
            slot_rows = (
                await session.execute(
                    select(
                        CharacterEquipmentSlot.slot,
                        CharacterEquipmentSlot.equipment_item_id,
                    ).where(
                        CharacterEquipmentSlot.character_id == character.id,
                        CharacterEquipmentSlot.equipment_item_id == item.id,
                    )
                )
            ).all()
            if len(slot_rows) > 1:
                raise EquipmentViewUnavailable("Equipment item occupies multiple slots.")
            equipped_slot = parse_equipment_slot(slot_rows[0].slot) if slot_rows else None
            if slot_rows and equipped_slot is None:
                raise EquipmentViewUnavailable("Invalid persisted equipment slot.")
            view = await self._item_view(session, item, equipped_slot, character.level)
            return EquipmentDetailView(
                character.id,
                character.level,
                character.combat_configuration_version,
                view,
            )

    async def candidates(
        self, actor: int, slot: EquipmentSlot | str
    ) -> EquipmentCandidatesView | None:
        target = parse_equipment_slot(slot)
        if target is None:
            return None
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            equipped = await self._equipped_state(session, character)
            main = equipped.get(EquipmentSlot.PRINCIPAL)
            secondary_blocked = bool(main and assignment_for_item_slot(main.slot).two_handed)
            if target == EquipmentSlot.SECUNDARIA and secondary_blocked:
                return EquipmentCandidatesView(
                    character.id,
                    character.level,
                    character.combat_configuration_version,
                    target,
                    (),
                    blocked_by_two_handed=True,
                )

            equipped_by_slot = {
                slot: await self._item_view(session, row, slot, character.level)
                for slot, row in equipped.items()
            }
            current_ids = {view.item_instance_id for view in equipped_by_slot.values()}
            rows = (
                await session.scalars(
                    select(EquipmentItem)
                    .where(EquipmentItem.character_id == character.id)
                    .order_by(
                        rarity_rank(EquipmentItem.rarity), EquipmentItem.item_name, EquipmentItem.id
                    )
                )
            ).all()
            candidates: list[EquipmentItemView] = []
            for row in rows:
                if row.id in current_ids:
                    continue
                assignment = assignment_for_item_slot(row.slot)
                if assignment is None or target not in equippable_slots(row.slot, row.payload):
                    continue
                # Acima do nível também aparece: o toque em equipar avisa o nível exigido.
                try:
                    item_view = await self._item_view(
                        session, row, None, character.level, hand=target
                    )
                except EquipmentViewUnavailable:
                    # Malformed legacy rows are not offered as valid actions. The
                    # authoritative EquipmentService still validates every commit.
                    continue
                final = dict(equipped_by_slot)
                final[target] = item_view
                if item_view.two_handed:
                    final.pop(EquipmentSlot.SECUNDARIA, None)
                if sum(candidate.rarity == "Mítico" for candidate in final.values()) > 1:
                    continue
                candidates.append(item_view)

            return EquipmentCandidatesView(
                character.id,
                character.level,
                character.combat_configuration_version,
                target,
                tuple(
                    sorted(
                        candidates,
                        key=lambda view: name_then_rarity_key(view.name, view.rarity),
                    )
                ),
            )

    async def _character(self, session: AsyncSession, actor: int) -> Character | None:
        return await session.scalar(
            select(Character).where(
                Character.telegram_id == actor,
                Character.server_id == self.server_id,
            )
        )

    async def _equipped_state(
        self, session: AsyncSession, character: Character
    ) -> dict[EquipmentSlot, EquipmentItem]:
        slot_rows = (
            await session.scalars(
                select(CharacterEquipmentSlot)
                .where(CharacterEquipmentSlot.character_id == character.id)
                .order_by(CharacterEquipmentSlot.slot)
            )
        ).all()
        equipment_slots: dict[EquipmentSlot, UUID] = {}
        for row in slot_rows:
            slot = parse_equipment_slot(row.slot)
            if slot is None or slot in equipment_slots:
                raise EquipmentViewUnavailable("Invalid persisted equipment slots.")
            equipment_slots[slot] = row.equipment_item_id
        item_ids = tuple(equipment_slots.values())
        if not item_ids:
            return {}
        rows = (
            await session.scalars(
                select(EquipmentItem)
                .where(
                    EquipmentItem.id.in_(item_ids),
                    EquipmentItem.character_id == character.id,
                )
                .order_by(EquipmentItem.id)
            )
        ).all()
        by_id = {item.id: item for item in rows}
        if len(by_id) != len(item_ids):
            raise EquipmentViewUnavailable("Equipped item is missing or not owned.")
        by_slot: dict[EquipmentSlot, EquipmentItem] = {}
        for slot, item_id in equipment_slots.items():
            item = by_id[item_id]
            assignment = assignment_for_item_slot(item.slot)
            if assignment is None or slot not in equippable_slots(item.slot, item.payload):
                raise EquipmentViewUnavailable("Item slot does not match equipped slot.")
            by_slot[slot] = item
        return by_slot

    @staticmethod
    async def preview(
        session: AsyncSession, item: EquipmentItem, character_level: int
    ) -> EquipmentItemView:
        """Vista de uma peça que ainda não é de ninguém (recompensa à escolha)."""
        return await EquipmentViewService._item_view(session, item, None, character_level)

    @staticmethod
    async def _item_view(
        session: AsyncSession,
        item: EquipmentItem,
        equipped_slot: EquipmentSlot | None,
        character_level: int,
        hand: EquipmentSlot | None = None,  # mão em que a peça seria equipada (lista de troca)
    ) -> EquipmentItemView:
        assignment = assignment_for_item_slot(item.slot)
        if assignment is None:
            raise EquipmentViewUnavailable("Unknown equipment slot.")
        rarity = _localized_rarity(item.rarity)
        try:
            weapon = await resolve_equipment_weapon(session, item)
        except WeaponMetadataPersistenceError as exc:
            raise EquipmentViewUnavailable(
                "Stored weapon metadata conflicts with its equipment slot."
            ) from exc
        try:
            snapshot = item_snapshot_from_persisted(
                item_instance_id=str(item.id),
                equipped_slot=(equipped_slot or hand or assignment.slot).value,
                item_slot=item.slot,
                item_level=item.item_level,
                rarity=rarity,
                payload=item.payload or {},
            )
            contribution = equipment_stat_contribution(snapshot)
            full_contribution = (
                equipment_stat_contribution(replace(snapshot, slot=assignment.slot.value))
                if is_off_hand_main_weapon(snapshot)
                else None
            )
        except EquipmentConfigurationError as exc:
            raise EquipmentViewUnavailable("Stored equipment cannot be displayed safely.") from exc
        raw_lore = (item.payload or {}).get("lore")
        lore = raw_lore.strip() if isinstance(raw_lore, str) and raw_lore.strip() else None
        payload = item.payload or {}
        raw_runes = payload.get("runes")
        if raw_runes is None:
            raw_rune = payload.get("rune")
            raw_runes = () if raw_rune is None else (raw_rune,)
        elif isinstance(raw_runes, dict):
            raw_runes = tuple(raw_runes.get(affinity) for affinity in ("A", "B"))
        runes = tuple(entry for entry in raw_runes if isinstance(entry, dict))
        raw_enchantment = payload.get("enchantment")
        reroll_available = bool(snapshot.secondaries) and any(
            reroll_candidates(item.slot, snapshot.secondaries, index)
            for index in range(len(snapshot.secondaries))
        )
        return EquipmentItemView(
            item_instance_id=item.id,
            name=item.item_name,
            rarity=rarity,
            item_slot=item.slot,
            slot=equipped_slot or assignment.slot,
            hand_slots=equippable_slots(item.slot, item.payload),
            item_level=item.item_level,
            enhancement=snapshot.enhancement,
            bound=item.bound,
            contribution=contribution,
            full_contribution=full_contribution,
            equipped_slot=equipped_slot,
            lore=lore,
            eligible=character_level >= item.item_level,
            item_version=int(payload.get("item_version", 0)),
            favorite=bool(payload.get("favorite", False)),
            locked=bool(payload.get("locked", False)),
            runes=runes,
            enchantment=(raw_enchantment if isinstance(raw_enchantment, dict) else None),
            secondaries=tuple((name, str(value)) for name, value in snapshot.secondaries),
            reroll_available=reroll_available,
            weapon_form_label=weapon.form_label if weapon else None,
            weapon_handedness_label=weapon.handedness_label if weapon else None,
            weapon_slot_label=weapon.slot_label if weapon else None,
            weapon_compatibility_label=weapon.compatibility_label if weapon else None,
            weapon_proficiency_label=weapon_proficiency_label(weapon),
            armor_class_label=ARMOR_CLASS_LABELS.get(snapshot.armor_class or ""),
            region_label=region_label(payload.get("region_id")),
            special_abilities=tuple(
                entry
                for entry in (payload.get("special_abilities") or ())
                if isinstance(entry, dict)
            ),
            template_id=(
                payload["template_id"] if isinstance(payload.get("template_id"), str) else None
            ),
            special_line=special_label(payload),
            crafted_by=(
                payload["crafted_by"] if isinstance(payload.get("crafted_by"), str) else None
            ),
            passive_line=(passive_line(snapshot.passive, rarity) if snapshot.passive else None),
            set_key=snapshot.set_key,
            passive_options=(
                tuple(payload[OPTIONS_KEY])
                if payload.get(OPTIONS_KEY)
                and payload.get(CHOOSER_KEY) == str(item.character_id)
                else ()
            ),
        )

    def _validate_configuration(self, items: dict[EquipmentSlot, EquipmentItemView]) -> None:
        mythic_count = sum(item.rarity == "Mítico" for item in items.values())
        main = items.get(EquipmentSlot.PRINCIPAL)
        if mythic_count > 1 or (
            main is not None and main.two_handed and EquipmentSlot.SECUNDARIA in items
        ):
            raise EquipmentViewUnavailable("Invalid equipped configuration.")


def _localized_rarity(value: str) -> str:
    label = RARITY_LABELS.get(value.casefold())
    if label is None:
        raise EquipmentViewUnavailable("Unknown equipment rarity.")
    return label
