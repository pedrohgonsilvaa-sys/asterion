"""Saved reference-based combat configurations (Doutrinas)."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.combat_configuration_guard import (
    CombatConfigurationLocked,
    find_combat_configuration_blocker,
    lock_for_combat_configuration_mutation,
)
from asterion.application.equipment_configuration import (
    build_equipment_configuration,
    hp_after_equipment_change,
    load_equipment_configuration,
    resolve_character_combat_stats,
)
from asterion.application.legacy_mark_effects import BASE_DOCTRINES, doctrine_limit
from asterion.application.weapon_metadata import resolve_equipment_weapon
from asterion.application.weapon_proficiency import (
    WeaponEligibility,
    owned_families,
    weapon_eligibility,
)
from asterion.domain.arts import active_art_definition, weapon_requirement_satisfied
from asterion.domain.economy import path_switch_cost, respec_cost
from asterion.domain.equipment import (
    EquipmentSlot,
    assignment_for_item_slot,
    equippable_slots,
    parse_equipment_slot,
)
from asterion.domain.paths import path_belongs_to_class
from asterion.domain.region_hubs import HUB_LABELS
from asterion.domain.talents import (
    TalentSelectionError,
    talent_points_at_level,
    validate_talent_choices,
)
from asterion.infrastructure.db.models import (
    Character,
    CharacterActiveArtSlot,
    CharacterDoctrine,
    CharacterDoctrineInput,
    CharacterEquipmentSlot,
    CharacterPendingInput,
    CharacterProfile,
    CharacterTalentChoice,
    ClassTrialState,
    EquipmentItem,
    Unlock,
    WorldState,
)

MAX_DOCTRINES = BASE_DOCTRINES
MAX_DOCTRINE_NAME_CHARACTERS = 40
DOCTRINE_NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")


def system_doctrine_name(index: int) -> str:
    """Nomes definidos pelo sistema: Doutrina I, II, III…; o jogador não os edita."""
    return f"Doutrina {DOCTRINE_NUMERALS[index]}"


INITIAL_DOCTRINES = 3
EMPTY_CONFIGURATION = {"path": None, "equipment": {}, "arts": {}, "talents": []}
SAFE_CONFIGURATION_LOCATIONS = HUB_LABELS
COMPLETED_TRIAL_UNLOCK = "class_trial_completed"


class DoctrineRejected(RuntimeError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class DoctrineEquipmentLine:
    """Peça salva numa Doutrina, com o que a tela de Equipamentos mostra dela."""

    slot: str
    name: str | None
    rarity: str | None = None
    contribution: object | None = None
    full_contribution: object = None  # valor cheio, se reduzido na Secundária


@dataclass(frozen=True, slots=True)
class DoctrineView:
    doctrine_id: UUID
    name: str
    revision: int
    configuration: dict
    is_current: bool
    incomplete_reason: str | None
    can_apply: bool
    equipment_names: tuple[tuple[str, str | None], ...] = ()
    # Doutrina marcada como ativa no banco (não inferida pela build).
    is_active: bool = False
    equipment_lines: tuple[DoctrineEquipmentLine, ...] = ()


@dataclass(frozen=True, slots=True)
class DoctrineCollectionView:
    character_name: str
    character_class: str
    selected_path: str | None
    configuration_version: int
    foreground: bool
    current_configuration: dict
    doctrines: tuple[DoctrineView, ...]
    crowns: int
    level: int
    limit: int = BASE_DOCTRINES


@dataclass(frozen=True, slots=True)
class DoctrineMutation:
    changed: bool
    configuration_version: int
    doctrine_id: UUID | None = None


def clean_doctrine_name(value: str) -> str:
    normalized = unicodedata.normalize("NFC", value)
    result = "".join(
        char for char in normalized if unicodedata.category(char) not in {"Cc", "Cf"}
    ).strip()
    if not result or len(result) > MAX_DOCTRINE_NAME_CHARACTERS:
        raise DoctrineRejected("invalid_name")
    return result


def _canonical(value: dict) -> dict:
    return {
        "path": value.get("path"),
        "equipment": {
            str(key): str(item_id)
            for key, item_id in sorted((value.get("equipment") or {}).items())
        },
        "arts": {
            str(key): str(art_id) for key, art_id in sorted((value.get("arts") or {}).items())
        },
        "talents": sorted(
            (
                {"point_slot": int(item["point_slot"]), "talent_id": str(item["talent_id"])}
                for item in value.get("talents", ())
            ),
            key=lambda item: item["point_slot"],
        ),
    }


def _equipment_details(item: EquipmentItem, hand: str | None = None):
    """(raridade, contribuição) como a tela de Equipamentos calcula; ``(None, None)`` se falhar."""
    from asterion.application.equipment_view import _localized_rarity
    from asterion.domain.equipment_stats import (
        EquipmentConfigurationError,
        equipment_stat_contribution,
        item_snapshot_from_persisted,
    )

    assignment = assignment_for_item_slot(item.slot)
    if assignment is None:
        return None, None
    rarity = _localized_rarity(item.rarity)
    try:
        snapshot = item_snapshot_from_persisted(
            item_instance_id=str(item.id),
            equipped_slot=(
                hand
                if hand in {slot.value for slot in equippable_slots(item.slot, item.payload)}
                else assignment.slot.value
            ),
            item_slot=item.slot,
            item_level=item.item_level,
            rarity=rarity,
            payload=item.payload or {},
        )
        return rarity, equipment_stat_contribution(snapshot)
    except EquipmentConfigurationError:
        return rarity, None


def _equipment_line(slot: str, name: str | None, item: EquipmentItem | None):
    if item is None:
        return DoctrineEquipmentLine(slot, name, None, None)
    rarity, contribution = _equipment_details(item, slot)
    full = _equipment_details(item)[1]
    return DoctrineEquipmentLine(
        slot, name, rarity, contribution, full if full != contribution else None
    )


class DoctrineService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        if not server_id or len(server_id) > 64:
            raise ValueError("A trusted server id is required")
        self.sessions = sessions
        self.server_id = server_id

    async def view(self, actor: int) -> DoctrineCollectionView | None:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            current = await self._current_configuration(session, character)
            blocker = await find_combat_configuration_blocker(session, character.id)
            rows = list(
                (
                    await session.scalars(
                        select(CharacterDoctrine)
                        .where(CharacterDoctrine.character_id == character.id)
                        .order_by(CharacterDoctrine.created_at, CharacterDoctrine.id)
                    )
                ).all()
            )
            referenced_ids = set()
            for row in rows:
                for value in (row.configuration or {}).get("equipment", {}).values():
                    try:
                        referenced_ids.add(UUID(str(value)))
                    except (ValueError, TypeError):
                        pass
            item_rows = (
                list(
                    (
                        await session.scalars(
                            select(EquipmentItem).where(
                                EquipmentItem.character_id == character.id,
                                EquipmentItem.id.in_(referenced_ids),
                            )
                        )
                    ).all()
                )
                if referenced_ids
                else []
            )
            item_names = {str(item.id): item.item_name for item in item_rows}
            items_by_id = {str(item.id): item for item in item_rows}
            doctrines = []
            for row in rows:
                config = _canonical(row.configuration or {})
                reason = await self._apply_reason(
                    session, character, config, current, blocker is not None
                )
                doctrines.append(
                    DoctrineView(
                        row.id,
                        row.name,
                        row.revision,
                        config,
                        config == current,
                        reason,
                        reason is None and config != current and blocker is None,
                        tuple(
                            (slot, item_names.get(item_id))
                            for slot, item_id in config["equipment"].items()
                        ),
                        row.is_active,
                        tuple(
                            _equipment_line(
                                slot, item_names.get(item_id), items_by_id.get(item_id)
                            )
                            for slot, item_id in config["equipment"].items()
                        ),
                    )
                )
            return DoctrineCollectionView(
                character.name,
                character.character_class,
                character.selected_path,
                character.combat_configuration_version,
                blocker is not None,
                current,
                tuple(doctrines),
                character.crowns,
                character.level,
                await doctrine_limit(session, character.id),
            )

    async def ensure_doctrines(self, actor: int) -> None:
        """Garante as Doutrinas do sistema (I, II, III…), vazias, e uma Doutrina ativa.

        Doutrinas antigas, com nome escolhido pelo jogador, passam a usar os nomes do
        sistema, pela ordem de criação. Sem Doutrina ativa registrada, a primeira cuja
        build já é a configuração atual é marcada uma única vez; depois disso a Doutrina
        ativa é sempre a registrada no banco.
        """
        async with self.sessions.begin() as session:
            character = await session.scalar(
                select(Character)
                .where(Character.telegram_id == actor, Character.server_id == self.server_id)
                .with_for_update()
            )
            if character is None:
                return
            rows = list(
                (
                    await session.scalars(
                        select(CharacterDoctrine)
                        .where(CharacterDoctrine.character_id == character.id)
                        .order_by(CharacterDoctrine.created_at, CharacterDoctrine.id)
                        .with_for_update()
                    )
                ).all()
            )
            # 3 Doutrinas iniciais; espaços extras liberados por outras mecânicas somam.
            unlocked = max(0, await doctrine_limit(session, character.id) - BASE_DOCTRINES)
            limit = min(max(INITIAL_DOCTRINES + unlocked, len(rows)), len(DOCTRINE_NUMERALS))
            renamed = [
                (row, system_doctrine_name(index))
                for index, row in enumerate(rows[:limit])
                if row.name != system_doctrine_name(index)
            ]
            for row, _ in renamed:
                row.name = f"~{row.id.hex}"
            if renamed:
                await session.flush()
                for row, name in renamed:
                    row.name = name
            for index in range(len(rows), limit):
                row = CharacterDoctrine(
                    character_id=character.id,
                    name=system_doctrine_name(index),
                    configuration=dict(EMPTY_CONFIGURATION),
                    revision=0,
                    is_active=False,
                    # Instantes distintos mantêm a ordem I, II, III na listagem.
                    created_at=datetime.now(UTC) + timedelta(microseconds=index),
                )
                session.add(row)
                rows.append(row)
            await session.flush()
            if not any(row.is_active for row in rows) and not character.doctrine_deactivated:
                current = await self._current_configuration(session, character)
                match = next(
                    (row for row in rows if _canonical(row.configuration or {}) == current), None
                )
                if match is not None:
                    match.is_active = True
                    await session.flush()

    async def activate(
        self,
        actor: int,
        doctrine_id: UUID,
        expected_revision: int,
        expected_configuration_version: int,
    ) -> DoctrineMutation | None:
        """Ativa a Doutrina: grátis e imediato, sem exigir local nem trocar de Caminho."""
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return None
            self._check_version(character, expected_configuration_version)
            row = await self._doctrine(session, character.id, doctrine_id, lock=True)
            if row is None or row.revision != expected_revision:
                raise DoctrineRejected("stale_doctrine")
            changed = await self._install_row(session, character, row)
            await session.execute(
                update(CharacterDoctrine)
                .where(CharacterDoctrine.character_id == character.id)
                .values(is_active=False)
            )
            await session.flush()
            row.is_active = True
            character.doctrine_deactivated = False
            return DoctrineMutation(changed, character.combat_configuration_version, row.id)

    async def deactivate(
        self,
        actor: int,
        doctrine_id: UUID,
        expected_revision: int,
        expected_configuration_version: int,
    ) -> None:
        """Desativa a Doutrina: só desmarca a ativa; equipamentos e Artes ficam no personagem."""
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return None
            self._check_version(character, expected_configuration_version)
            row = await self._doctrine(session, character.id, doctrine_id, lock=True)
            if row is None or row.revision != expected_revision:
                raise DoctrineRejected("stale_doctrine")
            row.is_active = False
            character.doctrine_deactivated = True
            await session.flush()

    async def _install_row(self, session, character, row: CharacterDoctrine) -> bool:
        """Aplica a build salva ao personagem mantendo o Caminho atual; ``False`` se igual."""
        target = _canonical(row.configuration or {})
        target["path"] = character.selected_path
        current = await self._current_configuration(session, character, lock_rows=True)
        reason = await self._incomplete_reason(session, character, target)
        if reason:
            raise DoctrineRejected(reason)
        if target == current:
            return False
        await self._install(session, character, target)
        return True

    async def create(
        self, actor: int, name: str, expected_configuration_version: int
    ) -> DoctrineMutation | None:
        name = clean_doctrine_name(name)
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return None
            self._check_version(character, expected_configuration_version)
            rows = list(
                (
                    await session.scalars(
                        select(CharacterDoctrine)
                        .where(CharacterDoctrine.character_id == character.id)
                        .with_for_update()
                    )
                ).all()
            )
            if len(rows) >= await doctrine_limit(session, character.id):
                raise DoctrineRejected("limit")
            config = await self._current_configuration(session, character, lock_rows=True)
            row = CharacterDoctrine(
                character_id=character.id, name=name, configuration=config, revision=0
            )
            session.add(row)
            try:
                await session.flush()
            except IntegrityError as exc:
                raise DoctrineRejected("duplicate_name") from exc
            return DoctrineMutation(True, character.combat_configuration_version, row.id)

    async def begin_name_input(
        self,
        actor: int,
        action: str,
        prompt_message_id: int,
        expected_configuration_version: int,
        doctrine_id: UUID | None = None,
        expected_revision: int = 0,
    ) -> bool:
        if action not in {"create", "rename"} or (action == "create") != (doctrine_id is None):
            return False
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return False
            self._check_version(character, expected_configuration_version)
            if action == "create":
                count = await session.scalar(
                    select(func.count())
                    .select_from(CharacterDoctrine)
                    .where(CharacterDoctrine.character_id == character.id)
                )
                if count >= await doctrine_limit(session, character.id):
                    raise DoctrineRejected("limit")
            else:
                doctrine = await session.scalar(
                    select(CharacterDoctrine)
                    .where(
                        CharacterDoctrine.id == doctrine_id,
                        CharacterDoctrine.character_id == character.id,
                    )
                    .with_for_update()
                )
                if doctrine is None or doctrine.revision != expected_revision:
                    return False
            lease = await session.scalar(
                select(CharacterPendingInput)
                .where(CharacterPendingInput.character_id == character.id)
                .with_for_update()
            )
            if lease is not None and lease.input_kind == "history":
                # O pedido mais recente vence: a tela de História já foi substituída
                # por esta (text_prompt), então o pedido de História é encerrado.
                profile = await session.scalar(
                    select(CharacterProfile)
                    .where(CharacterProfile.character_id == character.id)
                    .with_for_update()
                )
                if profile is not None:
                    profile.history_prompt_message_id = None
                    profile.history_title_draft = None
                lease.input_kind = "doctrine_name"
            elif lease is not None and lease.input_kind != "doctrine_name":
                return False
            state = await session.scalar(
                select(CharacterDoctrineInput)
                .where(CharacterDoctrineInput.character_id == character.id)
                .with_for_update()
            )
            if state is None:
                state = CharacterDoctrineInput(character_id=character.id)
                session.add(state)
            state.action = action
            state.doctrine_id = doctrine_id
            state.expected_revision = expected_revision
            state.expected_configuration_version = expected_configuration_version
            state.prompt_message_id = prompt_message_id
            state.updated_at = datetime.now(UTC)
            if lease is None:
                session.add(
                    CharacterPendingInput(
                        character_id=character.id,
                        input_kind="doctrine_name",
                        prompt_message_id=prompt_message_id,
                    )
                )
            else:
                lease.prompt_message_id = prompt_message_id
                lease.updated_at = datetime.now(UTC)
            return True

    async def save_name_reply(
        self, actor: int, prompt_message_id: int, raw_name: str
    ) -> DoctrineMutation | None:
        name = clean_doctrine_name(raw_name)
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return None
            state = await session.scalar(
                select(CharacterDoctrineInput)
                .where(CharacterDoctrineInput.character_id == character.id)
                .with_for_update()
            )
            if state is None or state.prompt_message_id != prompt_message_id:
                raise DoctrineRejected("stale_input")
            lease = await session.scalar(
                select(CharacterPendingInput)
                .where(
                    CharacterPendingInput.character_id == character.id,
                    CharacterPendingInput.input_kind == "doctrine_name",
                    CharacterPendingInput.prompt_message_id == prompt_message_id,
                )
                .with_for_update()
            )
            if lease is None:
                raise DoctrineRejected("stale_input")
            if state.expected_configuration_version != character.combat_configuration_version:
                await session.delete(state)
                await session.delete(lease)
                raise DoctrineRejected("stale_configuration")
            if state.action == "create":
                rows = list(
                    (
                        await session.scalars(
                            select(CharacterDoctrine)
                            .where(CharacterDoctrine.character_id == character.id)
                            .with_for_update()
                        )
                    ).all()
                )
                if len(rows) >= await doctrine_limit(session, character.id):
                    await session.delete(state)
                    await session.delete(lease)
                    raise DoctrineRejected("limit")
                config = await self._current_configuration(session, character, lock_rows=True)
                row = CharacterDoctrine(
                    character_id=character.id, name=name, configuration=config, revision=0
                )
                session.add(row)
            else:
                row = await session.scalar(
                    select(CharacterDoctrine)
                    .where(
                        CharacterDoctrine.id == state.doctrine_id,
                        CharacterDoctrine.character_id == character.id,
                    )
                    .with_for_update()
                )
                if row is None or row.revision != state.expected_revision:
                    await session.delete(state)
                    await session.delete(lease)
                    raise DoctrineRejected("stale_doctrine")
                row.name = name
                row.revision += 1
                row.updated_at = datetime.now(UTC)
            await session.delete(state)
            await session.delete(lease)
            try:
                await session.flush()
            except IntegrityError as exc:
                raise DoctrineRejected("duplicate_name") from exc
            return DoctrineMutation(True, character.combat_configuration_version, row.id)

    async def cancel_name_input(self, actor: int) -> bool:
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return False
            state = await session.scalar(
                select(CharacterDoctrineInput)
                .where(CharacterDoctrineInput.character_id == character.id)
                .with_for_update()
            )
            lease = await session.scalar(
                select(CharacterPendingInput)
                .where(
                    CharacterPendingInput.character_id == character.id,
                    CharacterPendingInput.input_kind == "doctrine_name",
                )
                .with_for_update()
            )
            if state is None and lease is None:
                return False
            if state is not None:
                await session.delete(state)
            if lease is not None:
                await session.delete(lease)
            return True

    async def overwrite_current(
        self,
        actor: int,
        doctrine_id: UUID,
        expected_revision: int,
        expected_configuration_version: int,
    ) -> DoctrineMutation | None:
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return None
            self._check_version(character, expected_configuration_version)
            row = await self._doctrine(session, character.id, doctrine_id, lock=True)
            if row is None or row.revision != expected_revision:
                raise DoctrineRejected("stale_doctrine")
            config = await self._current_configuration(session, character, lock_rows=True)
            if _canonical(row.configuration or {}) == config:
                return DoctrineMutation(False, character.combat_configuration_version, row.id)
            row.configuration = config
            row.revision += 1
            row.updated_at = datetime.now(UTC)
            return DoctrineMutation(True, character.combat_configuration_version, row.id)

    async def delete(
        self, actor: int, doctrine_id: UUID, expected_revision: int
    ) -> DoctrineMutation | None:
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return None
            row = await self._doctrine(session, character.id, doctrine_id, lock=True)
            if row is None or row.revision != expected_revision:
                raise DoctrineRejected("stale_doctrine")
            await session.delete(row)
            return DoctrineMutation(True, character.combat_configuration_version, row.id)

    async def update_component(
        self,
        actor: int,
        doctrine_id: UUID,
        expected_revision: int,
        expected_configuration_version: int,
        component: str,
        value,
    ) -> DoctrineMutation | None:
        if component not in {"path", "equipment", "arts", "talents"}:
            raise DoctrineRejected("invalid_component")
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return None
            self._check_version(character, expected_configuration_version)
            row = await self._doctrine(session, character.id, doctrine_id, lock=True)
            if row is None or row.revision != expected_revision:
                raise DoctrineRejected("stale_doctrine")
            config = _canonical(row.configuration or {})
            if component == "path":
                if value is not None and not path_belongs_to_class(
                    str(value), character.character_class
                ):
                    raise DoctrineRejected("wrong_path")
                config["path"] = value
            elif component == "equipment":
                slot, item_id = value
                slot = str(slot)
                if parse_equipment_slot(slot) is None:
                    raise DoctrineRejected("invalid_slot")
                if item_id is None:
                    config["equipment"].pop(slot, None)
                else:
                    owned = await session.scalar(
                        select(EquipmentItem.id).where(
                            EquipmentItem.id == item_id, EquipmentItem.character_id == character.id
                        )
                    )
                    if owned is None:
                        raise DoctrineRejected("item_unavailable")
                    config["equipment"][slot] = str(item_id)
            elif component == "arts":
                slot, art_id = value
                slot = str(slot)
                if slot not in {"1", "2", "3"}:
                    raise DoctrineRejected("invalid_slot")
                if art_id is None:
                    config["arts"].pop(slot, None)
                else:
                    definition = active_art_definition(str(art_id))
                    if (
                        definition is None
                        or definition.character_class != character.character_class
                    ):
                        raise DoctrineRejected("invalid_art")
                    config["arts"][slot] = str(art_id)
                    if len(set(config["arts"].values())) != len(config["arts"]):
                        raise DoctrineRejected("duplicate_art")
            else:
                try:
                    proposed_talents = [
                        (item["point_slot"], item["talent_id"])
                        for item in value
                        if isinstance(item, dict)
                    ]
                    if len(proposed_talents) != len(value):
                        raise TalentSelectionError("Invalid Talent choice record.")
                    validated_talents = validate_talent_choices(
                        character.character_class,
                        character.level,
                        proposed_talents,
                    )
                except (KeyError, TypeError, TalentSelectionError) as exc:
                    raise DoctrineRejected("invalid_talents") from exc
                config["talents"] = [
                    {"point_slot": slot, "talent_id": talent_id}
                    for slot, talent_id in validated_talents
                ]
            updated_configuration = _canonical(config)
            if updated_configuration == _canonical(row.configuration or {}):
                return DoctrineMutation(False, character.combat_configuration_version, row.id)
            row.configuration = updated_configuration
            row.revision += 1
            row.updated_at = datetime.now(UTC)
            if row.is_active:
                # Doutrina ativa: a edição vale já para o personagem.
                await self._install_row(session, character, row)
            return DoctrineMutation(True, character.combat_configuration_version, row.id)

    async def apply(
        self,
        actor: int,
        doctrine_id: UUID,
        expected_revision: int,
        expected_configuration_version: int,
    ) -> DoctrineMutation | None:
        async with self.sessions.begin() as session:
            character = await self._lock_character(session, actor)
            if character is None:
                return None
            self._check_version(character, expected_configuration_version)
            row = await self._doctrine(session, character.id, doctrine_id, lock=True)
            if row is None or row.revision != expected_revision:
                raise DoctrineRejected("stale_doctrine")
            target = _canonical(row.configuration or {})
            current = await self._current_configuration(session, character, lock_rows=True)
            reason = await self._incomplete_reason(session, character, target)
            if reason:
                raise DoctrineRejected(reason)
            if target == current:
                return DoctrineMutation(False, character.combat_configuration_version, row.id)

            path_changed = target["path"] != character.selected_path
            if character.selected_path is not None and target["path"] is None:
                raise DoctrineRejected("path_cannot_be_cleared")
            current_talent_rows = list(
                (
                    await session.scalars(
                        select(CharacterTalentChoice)
                        .where(CharacterTalentChoice.character_id == character.id)
                        .order_by(CharacterTalentChoice.point_slot)
                        .with_for_update()
                    )
                ).all()
            )
            target_talents = target["talents"]
            existing_talents = [
                {"point_slot": item.point_slot, "talent_id": item.talent_id}
                for item in current_talent_rows
            ]
            talents_changed = target_talents != existing_talents

            world = await session.scalar(
                select(WorldState).where(WorldState.character_id == character.id).with_for_update()
            )
            paid_path_change = path_changed and character.selected_path is not None
            current_talent_pairs = {
                (item.point_slot, item.talent_id) for item in current_talent_rows
            }
            target_talent_pairs = {
                (item["point_slot"], item["talent_id"]) for item in target_talents
            }
            talent_respec = talents_changed and not current_talent_pairs.issubset(
                target_talent_pairs
            )
            if paid_path_change or talent_respec:
                if world is None or world.location not in SAFE_CONFIGURATION_LOCATIONS:
                    raise DoctrineRejected("safe_location_required")
                if paid_path_change and not await self._trial_completed(session, character.id):
                    raise DoctrineRejected("trial_required")
            cost = path_switch_cost(character.level) if paid_path_change else 0
            if talent_respec:
                cost += respec_cost(character.level)
            if character.crowns < cost:
                raise DoctrineRejected("insufficient_crowns")

            await self._install(
                session, character, target, cost=cost, target_talents=target_talents
            )
            return DoctrineMutation(True, character.combat_configuration_version, row.id)

    async def _install(
        self, session, character, target: dict, *, cost: int = 0, target_talents=None
    ) -> None:
        """Grava a configuração ``target`` no personagem (Equipamentos, Artes e Talentos)."""
        target_talents = target["talents"] if target_talents is None else target_talents
        equipment = {EquipmentSlot(key): UUID(value) for key, value in target["equipment"].items()}
        item_ids = tuple(sorted(set(equipment.values()), key=str))
        item_rows = (
            list(
                (
                    await session.scalars(
                        select(EquipmentItem)
                        .where(
                            EquipmentItem.character_id == character.id,
                            EquipmentItem.id.in_(item_ids),
                        )
                        .order_by(EquipmentItem.id)
                        .with_for_update()
                    )
                ).all()
            )
            if item_ids
            else []
        )
        item_by_id = {item.id: item for item in item_rows}
        if len(item_by_id) != len(item_ids):
            raise DoctrineRejected("item_unavailable")
        owned = await owned_families(session, character.id)
        for item in item_rows:
            eligibility = await weapon_eligibility(session, character, item, owned)
            if eligibility != WeaponEligibility.ALLOWED:
                raise DoctrineRejected(f"weapon_{eligibility.value}")
        art_map = {int(slot): art_id for slot, art_id in target["arts"].items()}
        if len(set(art_map.values())) != len(art_map):
            raise DoctrineRejected("duplicate_art")
        for art_id in art_map.values():
            definition = active_art_definition(art_id)
            if (
                definition is None
                or definition.character_class != character.character_class
                or character.level < definition.min_level
                or (definition.path_id is not None and definition.path_id != target["path"])
            ):
                raise DoctrineRejected("invalid_art")
        if target["path"] is not None and not await self._trial_completed(session, character.id):
            raise DoctrineRejected("trial_required")

        character.crowns -= cost
        character.selected_path = target["path"]
        await session.execute(
            delete(CharacterEquipmentSlot).where(
                CharacterEquipmentSlot.character_id == character.id
            )
        )
        await session.execute(
            delete(CharacterActiveArtSlot).where(
                CharacterActiveArtSlot.character_id == character.id
            )
        )
        await session.execute(
            delete(CharacterTalentChoice).where(CharacterTalentChoice.character_id == character.id)
        )
        await session.flush()
        for slot, item_id in equipment.items():
            session.add(
                CharacterEquipmentSlot(
                    character_id=character.id, slot=slot.value, equipment_item_id=item_id
                )
            )
        for slot, art_id in art_map.items():
            session.add(CharacterActiveArtSlot(character_id=character.id, slot=slot, art_id=art_id))
        for talent in target_talents:
            session.add(
                CharacterTalentChoice(
                    character_id=character.id,
                    point_slot=talent["point_slot"],
                    talent_id=talent["talent_id"],
                    publicly_acquired=True,
                )
            )
        await session.flush()
        try:
            new_configuration = await load_equipment_configuration(session, character)
            stats = resolve_character_combat_stats(character, new_configuration)
        except ValueError as exc:
            raise DoctrineRejected("invalid_configuration") from exc
        character.hp = hp_after_equipment_change(character, stats.hp)
        character.max_hp = stats.hp
        character.combat_configuration_version += 1
        await session.flush()

    async def _current_configuration(self, session, character, *, lock_rows=False) -> dict:
        snapshot = await load_equipment_configuration(session, character, lock_rows=lock_rows)
        equipment = {item.slot: item.item_instance_id for item in snapshot.items}
        art_stmt = (
            select(CharacterActiveArtSlot)
            .where(CharacterActiveArtSlot.character_id == character.id)
            .order_by(CharacterActiveArtSlot.slot)
        )
        talent_stmt = (
            select(CharacterTalentChoice)
            .where(CharacterTalentChoice.character_id == character.id)
            .order_by(CharacterTalentChoice.point_slot)
        )
        if lock_rows:
            art_stmt = art_stmt.with_for_update()
            talent_stmt = talent_stmt.with_for_update()
        arts = list((await session.scalars(art_stmt)).all())
        talents = list((await session.scalars(talent_stmt)).all())
        return _canonical(
            {
                "path": character.selected_path,
                "equipment": equipment,
                "arts": {str(item.slot): item.art_id for item in arts},
                "talents": [
                    {"point_slot": item.point_slot, "talent_id": item.talent_id} for item in talents
                ],
            }
        )

    async def _apply_reason(self, session, character, target, current, foreground):
        reason = await self._incomplete_reason(session, character, target)
        if reason:
            return reason
        if target == current:
            return None
        if foreground:
            return "foreground"
        if character.selected_path is not None and target["path"] is None:
            return "path_cannot_be_cleared"
        path_changed = target["path"] != character.selected_path
        current_talents = list(
            (
                await session.scalars(
                    select(CharacterTalentChoice).where(
                        CharacterTalentChoice.character_id == character.id
                    )
                )
            ).all()
        )
        current_talent_data = [
            {"point_slot": item.point_slot, "talent_id": item.talent_id} for item in current_talents
        ]
        talents_changed = target["talents"] != current_talent_data
        paid_path = path_changed and character.selected_path is not None
        current_talent_pairs = {
            (item["point_slot"], item["talent_id"]) for item in current_talent_data
        }
        target_talent_pairs = {
            (item["point_slot"], item["talent_id"]) for item in target["talents"]
        }
        paid_respec = talents_changed and not current_talent_pairs.issubset(target_talent_pairs)
        if not (paid_path or paid_respec):
            return None
        world = await session.scalar(
            select(WorldState).where(WorldState.character_id == character.id)
        )
        if world is None or world.location not in SAFE_CONFIGURATION_LOCATIONS:
            return "safe_location_required"
        if paid_path and not await self._trial_completed(session, character.id):
            return "trial_required"
        cost = path_switch_cost(character.level) if paid_path else 0
        if paid_respec:
            cost += respec_cost(character.level)
        if character.crowns < cost:
            return "insufficient_crowns"
        return None

    async def owned_equipment(self, actor: int):
        async with self.sessions() as session:
            character = await self._character(session, actor)
            if character is None:
                return None
            rows = list(
                (
                    await session.scalars(
                        select(EquipmentItem)
                        .where(EquipmentItem.character_id == character.id)
                        .order_by(EquipmentItem.slot, EquipmentItem.item_name, EquipmentItem.id)
                    )
                ).all()
            )
            # Raridade e atributos vêm do mesmo cálculo da tela de Equipamentos.
            return tuple(
                (
                    item.id,
                    item.item_name,
                    item.slot,
                    item.item_level,
                    *_equipment_details(item),
                    tuple(slot.value for slot in equippable_slots(item.slot, item.payload)),
                    # Atributos se for na Secundária (arma da Principal vale menos lá).
                    _equipment_details(item, "Secundária")[1],
                )
                for item in rows
            )

    async def _incomplete_reason(self, session, character, config: dict) -> str | None:
        config = _canonical(config)
        path = config["path"]
        if path is not None and not path_belongs_to_class(path, character.character_class):
            return "wrong_path"
        if path is not None and not await self._trial_completed(session, character.id):
            return "trial_required"
        try:
            equipment = {
                EquipmentSlot(slot): UUID(item_id) for slot, item_id in config["equipment"].items()
            }
        except (ValueError, TypeError):
            return "invalid_equipment"
        ids = tuple(sorted(set(equipment.values()), key=str))
        items = (
            list(
                (
                    await session.scalars(
                        select(EquipmentItem).where(
                            EquipmentItem.character_id == character.id, EquipmentItem.id.in_(ids)
                        )
                    )
                ).all()
            )
            if ids
            else []
        )
        item_by_id = {item.id: item for item in items}
        if len(item_by_id) != len(ids):
            return "item_unavailable"
        weapon_compatibility_tags: set[str] = set()
        for item in item_by_id.values():
            weapon = await resolve_equipment_weapon(session, item)
            if weapon is not None:
                weapon_compatibility_tags.update(weapon.compatibility_tags)
        talents = config["talents"]
        if len(talents) > talent_points_at_level(character.level):
            return "talent_points"
        try:
            validated_talents = validate_talent_choices(
                character.character_class,
                character.level,
                [(item["point_slot"], item["talent_id"]) for item in talents],
            )
        except (KeyError, TypeError, TalentSelectionError):
            return "invalid_talents"

        try:
            build_equipment_configuration(
                character,
                [(slot, item_by_id[item_id]) for slot, item_id in equipment.items()],
                version=character.combat_configuration_version,
                talent_choices=validated_talents,
            )
        except (ValueError, KeyError, TypeError):
            return "invalid_equipment"

        art_values = list(config["arts"].items())
        if len({value for _, value in art_values}) != len(art_values):
            return "duplicate_art"
        for raw_slot, art_id in art_values:
            try:
                slot = int(raw_slot)
            except ValueError:
                return "invalid_art"
            definition = active_art_definition(art_id)
            if (
                slot not in {1, 2, 3}
                or definition is None
                or definition.character_class != character.character_class
                or character.level < definition.min_level
                or (definition.path_id is not None and definition.path_id != path)
            ):
                return "invalid_art"
            if not weapon_requirement_satisfied(definition, weapon_compatibility_tags):
                return "weapon_requirement"

        return None

    async def _character(self, session, actor):
        return await session.scalar(
            select(Character).where(
                Character.telegram_id == actor, Character.server_id == self.server_id
            )
        )

    async def _lock_character(self, session, actor):
        character_id = await session.scalar(
            select(Character.id).where(
                Character.telegram_id == actor, Character.server_id == self.server_id
            )
        )
        if character_id is None:
            return None
        try:
            return await lock_for_combat_configuration_mutation(session, character_id)
        except CombatConfigurationLocked as exc:
            raise DoctrineRejected("foreground") from exc

    @staticmethod
    def _check_version(character, expected):
        if character.combat_configuration_version != expected:
            raise DoctrineRejected("stale_configuration")

    @staticmethod
    async def _doctrine(session, character_id, doctrine_id, *, lock):
        statement = select(CharacterDoctrine).where(
            CharacterDoctrine.id == doctrine_id,
            CharacterDoctrine.character_id == character_id,
        )
        if lock:
            statement = statement.with_for_update()
        return await session.scalar(statement)

    @staticmethod
    async def _trial_completed(session, character_id) -> bool:
        if await session.scalar(
            select(Unlock.id).where(
                Unlock.character_id == character_id, Unlock.unlock_id == COMPLETED_TRIAL_UNLOCK
            )
        ):
            return True
        return (
            await session.scalar(
                select(ClassTrialState.status).where(ClassTrialState.character_id == character_id)
            )
            == "completed"
        )
