"""Read-only player surfaces for character stats and acquired knowledge."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.achievement_rewards import claim_achievement
from asterion.application.bestiary import BESTIARY_STAGE_LABELS
from asterion.application.chronicle_codex import sync_chronicle_codex
from asterion.application.combat_names import combat_display_name
from asterion.application.cosmetic_catalog import COSMETICS_BY_ID
from asterion.application.cosmetic_selection import selected_cosmetic_ids
from asterion.application.elixir_state import active_elixirs
from asterion.application.equipment_configuration import (
    load_equipment_configuration,
    resolve_character_combat_stats,
)
from asterion.application.knowledge_catalog import (
    ACHIEVEMENT_BY_ID,
    CODEX_BY_ID,
    CODEX_FRAGMENTS,
    CREATURE_NOTES,
    CREATURE_PRESENTATION,
    HABITAT_EVIDENCE_TO_LOCATION,
    MATERIAL_LABELS,
    VARIANT_LABELS,
)
from asterion.application.mission_feats import reconcile_mission_feats
from asterion.application.tdo_feats import reconcile_tdo_feats
from asterion.application.vigor import reconcile_character_vigor
from asterion.domain.flagelos import REGIONS as FLAGELO_REGIONS
from asterion.domain.leveling import xp_display
from asterion.domain.road import creature_for
from asterion.domain.social import (
    MAX_STORY_CHARACTERS,
    MAX_STORY_TITLE_CHARACTERS,
    MIN_STORY_CHARACTERS,
    MIN_STORY_TITLE_CHARACTERS,
    story_is_allowed,
)
from asterion.domain.veu_bestiary import VEU_CREATURES
from asterion.infrastructure.db.models import (
    Achievement,
    BestiaryEntry,
    BestiaryEvidence,
    Character,
    CharacterAccountInput,
    CharacterCosmeticSelection,
    CharacterDoctrineInput,
    CharacterPendingInput,
    CharacterProfile,
    CodexEntry,
    CodexFragment,
    Guild,
    GuildMember,
    LocationDiscovery,
)

MAX_HISTORY_CHARACTERS = MAX_STORY_CHARACTERS  # §49.18
MIN_HISTORY_CHARACTERS = MIN_STORY_CHARACTERS
MIN_HISTORY_TITLE_CHARACTERS = MIN_STORY_TITLE_CHARACTERS
MAX_HISTORY_TITLE_CHARACTERS = MAX_STORY_TITLE_CHARACTERS


@dataclass(frozen=True, slots=True)
class IdentityView:
    """Identidade padrão do personagem (Contrato Mestre de Telas UI v1.0.0 §4)."""

    name: str
    character_class: str
    level: int
    legacy_level: int
    selected_title: str | None
    guild_tag: str | None
    selected_title_id: str | None = None
    selected_appearance_id: str | None = None
    selected_frame_id: str | None = None


@dataclass(frozen=True, slots=True)
class AttributesView:
    name: str
    level: int
    character_class: str
    selected_path: str | None
    hp: Decimal
    max_hp: Decimal
    vigor: int
    max_vigor: int
    attack: Decimal
    defense: Decimal
    agility: Decimal
    perception: Decimal
    critical: Decimal
    evasion: Decimal
    block: Decimal
    xp: int = 0
    xp_required: int = 0
    crowns: int = 0
    # Elixires ativos: ``(emoji, nome curto e Grau, valor, vence em)``.
    buffs: tuple[tuple[str, str, Decimal, datetime], ...] = ()


@dataclass(frozen=True, slots=True)
class PassivesView:
    """Leitura da tela Passivas: Raça, Classe e Caminho atual (só leitura)."""

    race: str | None
    character_class: str
    selected_path: str | None
    level: int


@dataclass(frozen=True, slots=True)
class ProfileView:
    name: str
    level: int
    character_class: str
    selected_path: str | None
    history: str | None
    revision: int
    selected_title: str | None = None
    history_title: str | None = None
    # Escrita em duas etapas: sem título enviado ainda → "title"; com título → "story".
    history_step: str = "title"
    # Assinatura da História divulgada.
    legacy_level: int = 0
    guild_tag: str | None = None


@dataclass(frozen=True, slots=True)
class CodexFragmentView:
    fragment_id: str
    title: str
    text: str


@dataclass(frozen=True, slots=True)
class CodexEntryView:
    entry_id: str
    title: str
    category: str
    order: int
    location_id: str | None
    fragments: tuple[CodexFragmentView, ...]


@dataclass(frozen=True, slots=True)
class _EventCreature:
    """Criatura do Bestiário do Véu com o mesmo contorno que a UI lê de ``road.Creature``."""

    name: str
    actions: tuple[tuple[str, str], ...]


def _creature_for(creature_id: str):
    if creature_id.startswith("bestiary.veu."):
        found = next(c for c in VEU_CREATURES if c.bestiary_key == creature_id)
        return _EventCreature(found.name, tuple((a.key, a.label) for a in found.actions))
    if creature_id.startswith("bestiary.flagelo."):
        flagelo = next(
            r.flagelo for r in FLAGELO_REGIONS if r.flagelo.bestiary_key == creature_id
        )
        return _EventCreature(flagelo.name, tuple((a.key, a.label) for a in flagelo.actions))
    return creature_for(creature_id)


@dataclass(frozen=True, slots=True)
class BestiaryRecordView:
    creature_id: str
    name: str
    stage: str
    stage_label: str
    habitats: tuple[str, ...]
    variants: tuple[str, ...]
    materials: tuple[str, ...]
    observed_actions: tuple[str, ...]
    note: str | None = None


@dataclass(frozen=True, slots=True)
class AchievementView:
    achievement_id: str
    name: str
    category: str
    description: str
    reward: str | None
    origin: str | None = None
    completed: bool = True
    # Conquistado, à espera do jogador concluir (sem recompensa entregue ainda).
    claimable: bool = False


# Origem de um Feito sem Origem própria na Fonte: a Região do seu identificador.
ACHIEVEMENT_REGION_ORIGINS = {
    "tdo": "Terras do Ocaso",
    "vde": "Vales dos Enforcados",
    "nareth": "Planícies de Nareth",
    "varzeas": "Várzeas Carmesins",
    "altos": "Altos Cinéreos",
    "confins": "Confins do Véu",
}


def achievement_origin(definition) -> str | None:
    if definition.origin:
        return definition.origin
    parts = definition.achievement_id.split(".")
    return ACHIEVEMENT_REGION_ORIGINS.get(parts[1]) if len(parts) > 2 else None


@dataclass(frozen=True, slots=True)
class KnowledgeView:
    character_class: str
    codex_entries: tuple[CodexEntryView, ...]
    bestiary: tuple[BestiaryRecordView, ...]
    achievements: tuple[AchievementView, ...]
    known_locations: frozenset[str]


class HistoryInputResult:
    SAVED = "saved"
    STALE = "stale"
    TOO_LONG = "too_long"
    TOO_SHORT = "too_short"
    TITLE_SAVED = "title_saved"
    EMPTY = "empty"
    FORBIDDEN = "forbidden"
    MISSING_CHARACTER = "missing_character"


class CharacterSurfacesService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str) -> None:
        self.sessions = sessions
        self.server_id = server_id

    async def attributes(self, actor_id: int) -> AttributesView | None:
        async with self.sessions.begin() as session:
            character = await session.scalar(
                select(Character)
                .where(Character.telegram_id == actor_id, Character.server_id == self.server_id)
                .with_for_update()
            )
            if character is None:
                return None
            await reconcile_character_vigor(session, character)
            configuration = await load_equipment_configuration(session, character, lock_rows=False)
            stats = resolve_character_combat_stats(character, configuration)
            buffs = tuple(
                (
                    elixir.emoji,
                    f"{elixir.label} {elixir.name.rsplit(' ', 1)[-1]}",
                    elixir.value,
                    expires,
                )
                for elixir, expires in await active_elixirs(session, character.id)
            )
            return AttributesView(
                buffs=buffs,
                name=await combat_display_name(session, character),
                level=character.level,
                character_class=character.character_class,
                selected_path=character.selected_path,
                hp=Decimal(character.hp),
                max_hp=stats.hp,
                vigor=character.vigor,
                max_vigor=character.max_vigor,
                attack=stats.attack,
                defense=stats.defense,
                agility=stats.agility,
                perception=stats.per,
                critical=stats.crit,
                evasion=stats.evasion,
                block=stats.block,
                xp=xp_display(character.level, character.xp)[0],
                xp_required=xp_display(character.level, character.xp)[1],
                crowns=character.crowns,
            )

    async def passives(self, actor_id: int) -> PassivesView | None:
        """Read-only: sem transação de escrita e sem bloquear o personagem."""
        async with self.sessions() as session:
            character = await self._character(session, actor_id)
            if character is None:
                return None
            return PassivesView(
                race=character.race,
                character_class=character.character_class,
                selected_path=character.selected_path,
                level=character.level,
            )

    async def identity(self, actor_id: int) -> IdentityView | None:
        """Read-only: nome, Classe, Nível, Legado, Título escolhido e TAG da Guilda."""
        async with self.sessions() as session:
            character = await self._character(session, actor_id)
            if character is None:
                return None
            selected_title_id = await session.scalar(
                select(CharacterCosmeticSelection.cosmetic_id).where(
                    CharacterCosmeticSelection.character_id == character.id,
                    CharacterCosmeticSelection.cosmetic_type == "title",
                )
            )
            guild_tag = await session.scalar(
                select(Guild.tag)
                .join(GuildMember, GuildMember.guild_id == Guild.id)
                .where(GuildMember.character_id == character.id, Guild.status == "active")
            )
            cosmetic_ids = await selected_cosmetic_ids(session, character.id)
            return IdentityView(
                name=character.name,
                character_class=character.character_class,
                level=character.level,
                legacy_level=character.legacy_level,
                selected_title=(
                    COSMETICS_BY_ID[selected_title_id].name
                    if selected_title_id in COSMETICS_BY_ID
                    else character.title
                ),
                guild_tag=guild_tag,
                selected_title_id=selected_title_id,
                selected_appearance_id=cosmetic_ids.get("appearance"),
                selected_frame_id=cosmetic_ids.get("frame"),
            )

    async def profile(self, actor_id: int) -> ProfileView | None:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor_id)
            if character is None:
                return None
            await reconcile_tdo_feats(session, character)
            await reconcile_mission_feats(session, character)
            profile = await session.scalar(
                select(CharacterProfile).where(CharacterProfile.character_id == character.id)
            )
            selected_title_id = await session.scalar(
                select(CharacterCosmeticSelection.cosmetic_id).where(
                    CharacterCosmeticSelection.character_id == character.id,
                    CharacterCosmeticSelection.cosmetic_type == "title",
                )
            )
            selected_title = (
                COSMETICS_BY_ID[selected_title_id].name
                if selected_title_id in COSMETICS_BY_ID
                else character.title
            )
            guild_tag = await session.scalar(
                select(Guild.tag)
                .join(GuildMember, GuildMember.guild_id == Guild.id)
                .where(GuildMember.character_id == character.id, Guild.status == "active")
            )
            view = self._profile_view(character, profile, selected_title)
            return replace(view, guild_tag=guild_tag)

    async def begin_history_input(
        self, actor_id: int, expected_revision: int, prompt_message_id: int
    ) -> bool:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor_id, lock=True)
            if character is None:
                return False
            profile = await session.scalar(
                select(CharacterProfile)
                .where(CharacterProfile.character_id == character.id)
                .with_for_update()
            )
            if profile is None:
                profile = CharacterProfile(character_id=character.id, revision=0)
                session.add(profile)
                await session.flush()
            if profile.revision != expected_revision:
                return False
            lease = await session.scalar(
                select(CharacterPendingInput)
                .where(CharacterPendingInput.character_id == character.id)
                .with_for_update()
            )
            if lease is not None and lease.input_kind == "doctrine_name":
                # O pedido mais recente vence: o pedido de nome de Doutrina é encerrado.
                await session.execute(
                    delete(CharacterDoctrineInput).where(
                        CharacterDoctrineInput.character_id == character.id
                    )
                )
                lease.input_kind = "history"
            elif lease is not None and lease.input_kind == "rename":
                # Troca de nome abandonada não pode travar a História: o pedido novo vence.
                await session.execute(
                    delete(CharacterAccountInput).where(
                        CharacterAccountInput.character_id == character.id
                    )
                )
                lease.input_kind = "history"
            elif lease is not None and lease.input_kind != "history":
                return False
            if lease is None:
                lease = CharacterPendingInput(
                    character_id=character.id,
                    input_kind="history",
                    prompt_message_id=prompt_message_id,
                )
                session.add(lease)
            else:
                lease.prompt_message_id = prompt_message_id
                lease.updated_at = datetime.now(UTC)
            profile.history_prompt_message_id = prompt_message_id
            profile.history_title_draft = None
            profile.updated_at = datetime.now(UTC)
            return True

    async def cancel_history_input(self, actor_id: int) -> bool:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor_id, lock=True)
            if character is None:
                return False
            profile = await session.scalar(
                select(CharacterProfile)
                .where(CharacterProfile.character_id == character.id)
                .with_for_update()
            )
            if profile is None or profile.history_prompt_message_id is None:
                history_cleared = False
            else:
                profile.history_prompt_message_id = None
                profile.history_title_draft = None
                profile.updated_at = datetime.now(UTC)
                history_cleared = True
            lease = await session.scalar(
                select(CharacterPendingInput)
                .where(
                    CharacterPendingInput.character_id == character.id,
                    CharacterPendingInput.input_kind == "history",
                )
                .with_for_update()
            )
            if lease is not None:
                await session.delete(lease)
                return True
            return history_cleared

    async def remove_history(self, actor_id: int, expected_revision: int) -> bool:
        """§31.1: the player may remove their own História."""
        async with self.sessions.begin() as session:
            character = await self._character(session, actor_id, lock=True)
            if character is None:
                return False
            profile = await session.scalar(
                select(CharacterProfile)
                .where(CharacterProfile.character_id == character.id)
                .with_for_update()
            )
            if profile is None or profile.revision != expected_revision:
                return False
            profile.history = None
            profile.history_title = None
            profile.revision += 1
            profile.updated_at = datetime.now(UTC)
            return True

    async def save_history_title(
        self, actor_id: int, prompt_message_id: int, raw_text: str
    ) -> str:
        """Primeira etapa: guarda o título (5 a 16 caracteres) e segue para a História."""
        text = _clean_title(raw_text)
        if not text:
            return HistoryInputResult.EMPTY
        if len(text) > MAX_HISTORY_TITLE_CHARACTERS:
            return HistoryInputResult.TOO_LONG
        if len(text) < MIN_HISTORY_TITLE_CHARACTERS:
            return HistoryInputResult.TOO_SHORT
        if not story_is_allowed(text):
            return HistoryInputResult.FORBIDDEN
        async with self.sessions.begin() as session:
            profile = await self._locked_prompt_profile(session, actor_id, prompt_message_id)
            if isinstance(profile, str):
                return profile
            profile.history_title_draft = text
            profile.updated_at = datetime.now(UTC)
            return HistoryInputResult.TITLE_SAVED

    async def save_history(self, actor_id: int, prompt_message_id: int, raw_text: str) -> str:
        """Segunda etapa: grava título + História (600 a 1.200 caracteres)."""
        text = _clean_history(raw_text)
        if not text:
            return HistoryInputResult.EMPTY
        if len(text) > MAX_HISTORY_CHARACTERS:
            return HistoryInputResult.TOO_LONG
        if len(text) < MIN_HISTORY_CHARACTERS:
            return HistoryInputResult.TOO_SHORT
        if not story_is_allowed(text):
            return HistoryInputResult.FORBIDDEN
        async with self.sessions.begin() as session:
            profile = await self._locked_prompt_profile(session, actor_id, prompt_message_id)
            if isinstance(profile, str):
                return profile
            if profile.history_title_draft is None:
                return HistoryInputResult.STALE
            profile.history = text
            profile.history_title = profile.history_title_draft
            profile.history_title_draft = None
            profile.revision += 1
            profile.history_prompt_message_id = None
            profile.updated_at = datetime.now(UTC)
            lease = await session.scalar(
                select(CharacterPendingInput).where(
                    CharacterPendingInput.character_id == profile.character_id,
                    CharacterPendingInput.input_kind == "history",
                )
            )
            if lease is not None:
                await session.delete(lease)
            return HistoryInputResult.SAVED

    async def _locked_prompt_profile(
        self, session: AsyncSession, actor_id: int, prompt_message_id: int
    ) -> CharacterProfile | str:
        character = await self._character(session, actor_id, lock=True)
        if character is None:
            return HistoryInputResult.MISSING_CHARACTER
        profile = await session.scalar(
            select(CharacterProfile)
            .where(CharacterProfile.character_id == character.id)
            .with_for_update()
        )
        if profile is None or profile.history_prompt_message_id != prompt_message_id:
            return HistoryInputResult.STALE
        lease = await session.scalar(
            select(CharacterPendingInput)
            .where(
                CharacterPendingInput.character_id == character.id,
                CharacterPendingInput.input_kind == "history",
                CharacterPendingInput.prompt_message_id == prompt_message_id,
            )
            .with_for_update()
        )
        if lease is None:
            return HistoryInputResult.STALE
        return profile

    async def claim_achievement(self, actor_id: int, achievement_id: str) -> bool:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor_id, lock=True)
            if character is None:
                return False
            return await claim_achievement(session, character.id, achievement_id)

    async def knowledge(self, actor_id: int) -> KnowledgeView | None:
        async with self.sessions.begin() as session:
            character = await self._character(session, actor_id)
            if character is None:
                return None
            await reconcile_tdo_feats(session, character)
            await reconcile_mission_feats(session, character)
            await sync_chronicle_codex(session, character, datetime.now(UTC))
            character_id = character.id
            codex_rows = list(
                (
                    await session.scalars(
                        select(CodexEntry)
                        .where(CodexEntry.character_id == character_id)
                        .order_by(CodexEntry.entry_id)
                    )
                ).all()
            )
            fragment_rows = list(
                (
                    await session.scalars(
                        select(CodexFragment)
                        .where(CodexFragment.character_id == character_id)
                        .order_by(CodexFragment.fragment_id)
                    )
                ).all()
            )
            location_rows = list(
                (
                    await session.scalars(
                        select(LocationDiscovery.location_id).where(
                            LocationDiscovery.character_id == character_id
                        )
                    )
                ).all()
            )
            known_locations = frozenset(location_rows)
            bestiary_rows = list(
                (
                    await session.scalars(
                        select(BestiaryEntry)
                        .where(BestiaryEntry.character_id == character_id)
                        .order_by(BestiaryEntry.creature_id)
                    )
                ).all()
            )
            evidence_rows = list(
                (
                    await session.scalars(
                        select(BestiaryEvidence)
                        .where(BestiaryEvidence.character_id == character_id)
                        .order_by(BestiaryEvidence.creature_id, BestiaryEvidence.evidence_id)
                    )
                ).all()
            )
            achievement_rows = dict(
                (
                    await session.execute(
                        select(Achievement.achievement_id, Achievement.claimed_at).where(
                            Achievement.character_id == character_id
                        )
                    )
                ).all()
            )

            fragments_by_entry: dict[str, list[CodexFragmentView]] = {}
            for row in fragment_rows:
                definition = CODEX_FRAGMENTS.get(row.fragment_id)
                if definition is None:
                    continue
                fragments_by_entry.setdefault(row.entry_id, []).append(
                    CodexFragmentView(row.fragment_id, definition.title, definition.text)
                )
            codex_entries = []
            for row in codex_rows:
                definition = CODEX_BY_ID.get(row.entry_id)
                if definition is None:
                    continue
                if definition.location_id and definition.location_id not in known_locations:
                    continue
                codex_entries.append(
                    CodexEntryView(
                        entry_id=row.entry_id,
                        title=definition.title,
                        category=definition.category,
                        order=definition.order,
                        location_id=definition.location_id,
                        fragments=tuple(fragments_by_entry.get(row.entry_id, ())),
                    )
                )

            evidence_by_creature: dict[str, list[BestiaryEvidence]] = {}
            for row in evidence_rows:
                evidence_by_creature.setdefault(row.creature_id, []).append(row)
            bestiary = []
            for row in bestiary_rows:
                presentation = CREATURE_PRESENTATION.get(row.creature_id)
                if presentation is None:
                    continue
                try:
                    creature = _creature_for(row.creature_id)
                except (StopIteration, KeyError):
                    continue
                creature_evidence = evidence_by_creature.get(row.creature_id, [])
                evidence_ids = {item.evidence_id for item in creature_evidence}
                habitats = set()
                for evidence_id in evidence_ids:
                    if not evidence_id.startswith("habitat:"):
                        continue
                    habitat_key = evidence_id.removeprefix("habitat:")
                    location_id = HABITAT_EVIDENCE_TO_LOCATION.get(habitat_key)
                    if location_id in known_locations and location_id in presentation.habitats:
                        habitats.add(location_id)
                variants = tuple(
                    label
                    for evidence_id in sorted(evidence_ids)
                    if evidence_id.startswith("variant:")
                    if (label := VARIANT_LABELS.get(evidence_id.removeprefix("variant:")))
                )
                materials = set()
                for item in creature_evidence:
                    if item.category != "material":
                        continue
                    material_id = item.evidence_id.removeprefix("material:")
                    label = MATERIAL_LABELS.get(material_id)
                    if label:
                        materials.add(label)
                action_names = {
                    str(action[0]): str(action[1])
                    for action in creature.actions
                    if isinstance(action, tuple) and len(action) >= 2
                }
                observed_actions = tuple(
                    action_names[action_id]
                    for action_id in sorted(action_names)
                    if f"action:{action_id}" in evidence_ids
                )
                bestiary.append(
                    BestiaryRecordView(
                        creature_id=row.creature_id,
                        name=creature.name,
                        stage=row.stage if row.stage in BESTIARY_STAGE_LABELS else "observed",
                        stage_label=BESTIARY_STAGE_LABELS.get(row.stage, "Observado"),
                        habitats=tuple(
                            location_id
                            for location_id in presentation.habitats
                            if location_id in habitats
                        ),
                        variants=variants,
                        materials=tuple(sorted(materials)),
                        observed_actions=observed_actions,
                        note=CREATURE_NOTES.get(row.creature_id),
                    )
                )

            achievements = []
            completed_ids = set(achievement_rows)
            # Concluídos (inclusive secretos) e os conhecidos ainda não concluídos: os
            # Feitos secretos ficam ocultos até a descoberta legítima.
            for definition in ACHIEVEMENT_BY_ID.values():
                if not definition.player_facing:
                    continue
                if definition.achievement_id not in completed_ids and definition.hidden:
                    continue
                achievements.append(
                    AchievementView(
                        definition.achievement_id,
                        definition.name,
                        definition.category,
                        definition.description,
                        definition.reward,
                        achievement_origin(definition),
                        definition.achievement_id in completed_ids,
                        definition.achievement_id in completed_ids
                        and achievement_rows[definition.achievement_id] is None,
                    )
                )

            return KnowledgeView(
                character_class=character.character_class,
                codex_entries=tuple(
                    sorted(codex_entries, key=lambda item: (item.category, item.order))
                ),
                bestiary=tuple(sorted(bestiary, key=lambda item: item.name.casefold())),
                achievements=tuple(achievements),
                known_locations=known_locations,
            )

    async def _character(
        self, session: AsyncSession, actor_id: int, *, lock: bool = False
    ) -> Character | None:
        statement = select(Character).where(
            Character.telegram_id == actor_id,
            Character.server_id == self.server_id,
        )
        if lock:
            statement = statement.with_for_update()
        return await session.scalar(statement)

    @staticmethod
    def _profile_view(
        character: Character,
        profile: CharacterProfile | None,
        selected_title: str | None = None,
    ) -> ProfileView:
        return ProfileView(
            name=character.name,
            level=character.level,
            character_class=character.character_class,
            selected_path=character.selected_path,
            history=profile.history if profile else None,
            revision=profile.revision if profile else 0,
            selected_title=selected_title,
            history_title=profile.history_title if profile else None,
            legacy_level=character.legacy_level,
            history_step=(
                "story" if profile is not None and profile.history_title_draft else "title"
            ),
        )


def _clean_title(raw_text: str) -> str:
    normalized = unicodedata.normalize("NFC", raw_text)
    return " ".join(
        "".join(char for char in normalized if unicodedata.category(char) != "Cc").split()
    )


def _clean_history(raw_text: str) -> str:
    normalized = unicodedata.normalize("NFC", raw_text)
    cleaned = "".join(
        character
        for character in normalized
        if character in "\n\t" or unicodedata.category(character) != "Cc"
    ).strip()
    return re.sub(r"[ \t]+\n", "\n", cleaned)
