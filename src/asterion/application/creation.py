"""Transactional creation use cases; PostgreSQL is the sole state authority."""

from dataclasses import fields, replace
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.character_names import lock_character_name, name_available
from asterion.application.recruitment import link_pending_invite
from asterion.domain.armor_proficiency import (
    INITIAL_ARMOR_CLASS,
    STARTING_ARMOR_CLASS,
    STARTING_ARMOR_REGION,
)
from asterion.domain.arts import FIRST_CLASS_ART_IDS
from asterion.domain.combat_math import resolve_combat_stats
from asterion.domain.consumables import STARTING_CONSUMABLES
from asterion.domain.creation import (
    PROLOGUE,
    RULESET,
    Creation,
    NamePolicy,
    navigate,
    normalize_name,
)
from asterion.domain.equipment import assign_equipment_instance_id, assignment_for_item_slot
from asterion.domain.regional_equipment import (
    ARMOR_SLOTS,
    regional_armor_templates,
    regional_weapon_templates,
)
from asterion.domain.road import materialize_regional_equipment
from asterion.domain.vigor import max_vigor_for
from asterion.domain.weapon_proficiency import (
    INITIAL_PROFICIENCY,
    STARTING_WEAPON_LEVEL,
    STARTING_WEAPON_RARITY,
    STARTING_WEAPON_TYPE_IDS,
)
from asterion.infrastructure.db.models import (
    Account,
    Character,
    CharacterActiveArtSlot,
    CharacterArmorProficiency,
    CharacterEquipmentSlot,
    CharacterWeaponProficiency,
    ConsumableStack,
    CreationDraft,
    CreationInput,
    EquipmentItem,
)


async def _seed_equipped_piece(
    session: AsyncSession, character_id: UUID, source_key: str, payload: dict
) -> None:
    """Insert one bound starting piece and equip it. source_key makes it idempotent."""
    instance_id, payload = assign_equipment_instance_id(payload)
    item_id = await session.scalar(
        insert(EquipmentItem)
        .values(
            id=instance_id,
            character_id=character_id,
            source_key=source_key,
            item_name=payload["item_name"],
            rarity=payload["rarity"],
            slot=payload["slot"],
            item_level=payload["item_level"],
            bound=payload["bound"],
            payload=payload,
        )
        .on_conflict_do_nothing()
        .returning(EquipmentItem.id)
    )
    if item_id is None:
        return
    assignment = assignment_for_item_slot(payload["slot"])
    session.add(
        CharacterEquipmentSlot(
            character_id=character_id,
            slot=assignment.slot.value,
            equipment_item_id=item_id,
        )
    )
    await session.flush()


async def seed_starting_loadout(
    session: AsyncSession, character_id: UUID, character_class: str
) -> None:
    """Starting kit, granted once at creation (SOURCE_AUTHORITY.md, 2026-12-01).

    Equipped and Bound: the Classe's weapon, a full set of four armor pieces of the
    Classe's armor class (Cabeça, Torso, Mãos, Pés; Região 1 pieces, +0, Grau I, Comum),
    no Secundária, no Acessório or Artefato. Plus 3 Poções de Cura in the Inventory.
    Each part has its own source_key, so re-running the seed is a no-op.
    Plus the Classe's first Arte Ativa in slot 1 of the combat (no other slot is filled).
    """
    family = INITIAL_PROFICIENCY[character_class]
    # Arte de Nível 1 da Classe vem equipada no slot 1 (decisão do autor 2026-12-04).
    await session.execute(
        insert(CharacterActiveArtSlot)
        .values(
            character_id=character_id,
            slot=1,
            art_id=FIRST_CLASS_ART_IDS[character_class],
        )
        .on_conflict_do_nothing()
    )
    await session.execute(
        insert(CharacterActiveArtSlot)
        .values(
            character_id=character_id,
            slot=1,
            art_id=FIRST_CLASS_ART_IDS[character_class],
        )
        .on_conflict_do_nothing()
    )
    await session.execute(
        insert(CharacterWeaponProficiency)
        .values(
            character_id=character_id,
            family=family.value,
            ordinal=1,
            source="initial",
            cost_crowns=0,
        )
        .on_conflict_do_nothing()
    )
    weapon_key = f"creation:{character_id}:starting_weapon"
    weapon_template = next(
        t
        for t in regional_weapon_templates(STARTING_ARMOR_REGION)
        if t.weapon_type_id == STARTING_WEAPON_TYPE_IDS[character_class]
    )
    weapon = materialize_regional_equipment(
        weapon_key,
        STARTING_WEAPON_RARITY,
        STARTING_WEAPON_LEVEL,
        weapon_template.template_id,
        bound=True,
    )
    await _seed_equipped_piece(session, character_id, weapon_key, weapon)

    armor_class = STARTING_ARMOR_CLASS[character_class]
    pieces = {
        t.slot: t
        for t in regional_armor_templates(STARTING_ARMOR_REGION)
        if t.armor_class == armor_class
    }
    for slot in ARMOR_SLOTS:
        template = pieces[slot]
        piece_key = f"creation:{character_id}:starting_armor:{slot}"
        piece = materialize_regional_equipment(
            piece_key,
            STARTING_WEAPON_RARITY,
            STARTING_WEAPON_LEVEL,
            template.template_id,
            bound=True,
        )
        await _seed_equipped_piece(session, character_id, piece_key, piece)
    if armor_class != INITIAL_ARMOR_CLASS:
        # Free Proficiência for the kit's armor class; Veste is implicit (no row).
        await session.execute(
            insert(CharacterArmorProficiency)
            .values(character_id=character_id, armor_class=armor_class, cost_crowns=0)
            .on_conflict_do_nothing()
        )

    for consumable_id, quantity in STARTING_CONSUMABLES.items():
        await session.execute(
            insert(ConsumableStack)
            .values(character_id=character_id, consumable_id=consumable_id, quantity=quantity)
            .on_conflict_do_nothing(constraint="uq_character_consumable")
        )


class CreationService:
    def __init__(
        self,
        sessions: async_sessionmaker[AsyncSession],
        server_id: str,
        policy: NamePolicy | None = None,
    ):
        if not server_id or len(server_id) > 64:
            raise ValueError("A trusted server id is required")
        self.sessions = sessions
        self.server_id = server_id
        self.policy = policy or NamePolicy()

    async def _load(
        self,
        session: AsyncSession,
        actor: int,
        *,
        create: bool = True,
    ) -> Character | CreationDraft | None:
        if actor <= 0:
            raise ValueError("Invalid Telegram actor")
        if create:
            await session.execute(
                insert(Account).values(telegram_id=actor).on_conflict_do_nothing()
            )
        # Also serializes first /start and multiple devices before a draft exists.
        account = await session.scalar(
            select(Account).where(Account.telegram_id == actor).with_for_update()
        )
        if account is None:
            return None
        character = await session.scalar(
            select(Character).where(
                Character.telegram_id == actor,
                Character.server_id == self.server_id,
            )
        )
        if character:
            return character
        draft = await session.scalar(
            select(CreationDraft).where(
                CreationDraft.telegram_id == actor,
                CreationDraft.server_id == self.server_id,
            )
        )
        if draft is None and create:
            draft = CreationDraft(
                telegram_id=actor, server_id=self.server_id, step="intro"
            )
            session.add(draft)
            await session.flush()
        return draft

    @staticmethod
    def snapshot(row: Character | CreationDraft) -> Creation:
        if isinstance(row, Character):
            return Creation(
                id=row.id,
                step=row.stage,
                name=row.name,
                gender=row.gender,
                race=row.race,
                character_class=row.character_class,
            )
        return Creation(**{field.name: getattr(row, field.name) for field in fields(Creation)})

    @staticmethod
    def _save(row: CreationDraft, state: Creation) -> None:
        for field in fields(Creation):
            if field.name not in ("id", "version"):
                setattr(row, field.name, getattr(state, field.name))
        row.version += 1

    async def start(self, actor: int) -> Creation:
        async with self.sessions.begin() as session:
            row = await self._load(session, actor)
            assert row is not None
            return self.snapshot(row)

    async def resume(self, actor: int) -> Creation | None:
        async with self.sessions.begin() as session:
            row = await self._load(session, actor, create=False)
            return self.snapshot(row) if row is not None else None

    async def has_character(self, actor: int) -> bool:
        async with self.sessions.begin() as session:
            row = await self._load(session, actor, create=False)
            return isinstance(row, Character)

    async def remember_screen(self, actor: int, draft_id: UUID, message_id: int) -> None:
        """Store which Telegram message shows the draft's current screen.

        Does not bump ``version``: this is presentation bookkeeping, not a player
        action, so pending buttons on the same screen stay valid.
        """
        async with self.sessions.begin() as session:
            row = await self._load(session, actor, create=False)
            if not isinstance(row, CreationDraft) or row.id != draft_id:
                return
            if row.screen_message_id != message_id:
                row.screen_message_id = message_id

    async def _name_allowed(self, session: AsyncSession, name: str) -> bool:
        if not self.policy.accepts(name):
            return False
        await lock_character_name(session, self.server_id, name)
        return await name_available(session, server_id=self.server_id, name=name)

    async def name(self, actor: int, value: str, update_id: int) -> Creation:
        async with self.sessions.begin() as session:
            row = await self._load(session, actor)
            assert row is not None
            state = self.snapshot(row)
            if isinstance(row, Character):
                return state
            consumed = await session.scalar(
                insert(CreationInput)
                .values(
                    telegram_id=actor,
                    server_id=self.server_id,
                    update_id=update_id,
                )
                .on_conflict_do_nothing()
                .returning(CreationInput.update_id)
            )
            # Quem já manda o nome na tela de apresentação não precisa tocar em Começar.
            if consumed is None or state.step not in {"intro", "name"}:
                return state
            state = replace(state, step="name")
            normalized = normalize_name(value)
            if normalized is None:
                updated = replace(state, error="format", rejected_name=None)
            elif not await self._name_allowed(session, normalized):
                updated = replace(state, error="unavailable", rejected_name=normalized)
            else:
                updated = replace(
                    state,
                    name=normalized,
                    error=None,
                    rejected_name=None,
                    step="confirm"
                    if state.editing and state.gender and state.race and state.character_class
                    else "gender",
                    editing=False,
                )
            self._save(row, updated)
            return self.snapshot(row)

    async def callback(
        self,
        actor: int,
        draft_id: UUID,
        version: int,
        action: str,
    ) -> Creation | None:
        async with self.sessions.begin() as session:
            row = await self._load(session, actor, create=False)
            if row is None:
                return None
            state = self.snapshot(row)
            if isinstance(row, Character):
                # Includes repeated confirmation after a successful commit/retry.
                return state
            if state.id != draft_id or state.version != version:
                return state
            if action == "confirm" and state.step == "confirm":
                return await self._confirm(session, row, state)
            updated = navigate(state, action)
            if updated is not None:
                self._save(row, updated)
            return self.snapshot(row)

    async def _confirm(
        self,
        session: AsyncSession,
        row: CreationDraft,
        state: Creation,
    ) -> Creation:
        if not (state.name and state.race and state.character_class):
            return state
        if not state.gender:
            # Draft started before the gender step existed: ask, then come back here.
            self._save(row, replace(state, step="gender", editing=True))
            return self.snapshot(row)
        allowed = await self._name_allowed(session, state.name)
        character_id = None
        if allowed:
            stats = resolve_combat_stats(state.character_class, 1, state.race)
            # Personagem novo começa com Vigor cheio (máximo por classe no Nv.1).
            starting_vigor = max_vigor_for(state.character_class, 1)
            # Unique index arbitrates players racing for the same name. DO NOTHING
            # keeps the transaction usable to persist the loser's editable name page.
            character_id = await session.scalar(
                insert(Character)
                .values(
                    telegram_id=row.telegram_id,
                    server_id=row.server_id,
                    name=state.name,
                    gender=state.gender,
                    race=state.race,
                    character_class=state.character_class,
                    stage=PROLOGUE,
                    ruleset_version=RULESET,
                    hp=stats.hp,
                    max_hp=stats.hp,
                    max_vigor=starting_vigor,
                    vigor=starting_vigor,
                )
                .on_conflict_do_nothing()
                .returning(Character.id)
            )
        if character_id is None:
            self._save(
                row,
                replace(
                    state,
                    step="name",
                    editing=True,
                    error="unavailable",
                    rejected_name=state.name,
                ),
            )
            return self.snapshot(row)
        await seed_starting_loadout(session, character_id, state.character_class)
        self._save(row, replace(state, step="completed", editing=False))
        await link_pending_invite(
            session, row.telegram_id, row.server_id, character_id, datetime.now(UTC)
        )
        return Creation(
            id=character_id,
            step=PROLOGUE,
            name=state.name,
            gender=state.gender,
            race=state.race,
            character_class=state.character_class,
        )
