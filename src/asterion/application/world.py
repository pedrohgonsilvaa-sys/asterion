"""Persistent post-prologue brazier and menu boundary."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.combat_names import guild_tag_of
from asterion.application.cosmetic_catalog import COSMETICS_BY_ID
from asterion.application.cosmetic_selection import selected_cosmetic_ids
from asterion.application.narrative_choices import (
    backfill_prologue_choices,
)
from asterion.application.vigor import reconcile_character_vigor
from asterion.domain.leveling import xp_display
from asterion.domain.payments import patron_active
from asterion.domain.region_hubs import hub_of_region
from asterion.infrastructure.db.models import (
    Brazier,
    Character,
    CharacterCosmeticSelection,
    LocationDiscovery,
    PatronAccount,
    WorldState,
)

BRAZIER_ID = "tdo.brazier.estrada"
ACHIEVEMENT_ID = "feat.tdo.cinzas_na_estrada"


@dataclass(frozen=True)
class WorldView:
    kind: str
    character_id: UUID
    name: str
    race: str
    character_class: str
    hp: Decimal
    max_hp: Decimal
    vigor: int
    max_vigor: int
    xp: int
    region: str
    location: str
    level: int = 1
    xp_required: int = 120
    selected_path: str | None = None
    legacy_level: int = 0
    selected_title: str | None = None
    # Aparência e Moldura equipadas (ids do catálogo); sem seleção, vale a Aparência inicial.
    selected_appearance_id: str | None = None
    selected_frame_id: str | None = None
    selected_title_id: str | None = None
    # True only on the rest that opens the Menu, for the §32.3 onboarding invite.
    first_menu: bool = False
    crowns: int = 0
    # Patrono de Asterion ativo na conta (GDD §49.19), lido só para o HUD do Refúgio.
    patron_active: bool = False
    patron_until: datetime | None = None
    guild_tag: str | None = None


class WorldService:
    def __init__(self, sessions: async_sessionmaker[AsyncSession], server_id: str):
        self.sessions, self.server_id = sessions, server_id

    async def resume(self, actor: int) -> WorldView | None:
        async with self.sessions.begin() as session:
            c = await session.scalar(
                select(Character)
                .where(Character.telegram_id == actor, Character.server_id == self.server_id)
                .with_for_update()
            )
            if c is not None:
                await reconcile_character_vigor(session, c)
            if c is None or c.stage not in {
                "cinzas_na_estrada:ready_for_first_brazier",
                "menu:ready",
            }:
                return None
            brazier = await session.scalar(
                select(Brazier).where(
                    Brazier.character_id == c.id, Brazier.brazier_id == BRAZIER_ID
                )
            )
            world = await session.scalar(select(WorldState).where(WorldState.character_id == c.id))
            if brazier is None or world is None:
                return None
            if c.stage == "menu:ready":
                # Idempotent: a character past the Prologue carries no retroactive preference.
                await backfill_prologue_choices(session, c)
            selected_title_id = await session.scalar(
                select(CharacterCosmeticSelection.cosmetic_id).where(
                    CharacterCosmeticSelection.character_id == c.id,
                    CharacterCosmeticSelection.cosmetic_type == "title",
                )
            )
            patron = await session.get(PatronAccount, c.telegram_id)
            cosmetic_ids = await selected_cosmetic_ids(session, c.id)
            return WorldView(
                "menu" if c.stage == "menu:ready" else "brazier",
                c.id,
                c.name,
                c.race,
                c.character_class,
                c.hp,
                c.max_hp,
                c.vigor,
                c.max_vigor,
                xp_display(c.level, c.xp)[0],
                region=world.region,
                location=world.location,
                level=c.level,
                xp_required=xp_display(c.level, c.xp)[1],
                selected_path=c.selected_path,
                legacy_level=c.legacy_level,
                crowns=c.crowns,
                # O Título escolhido no sistema de Títulos substitui o Título persistido.
                selected_title=(
                    COSMETICS_BY_ID[selected_title_id].name
                    if selected_title_id in COSMETICS_BY_ID
                    else c.title
                ),
                selected_title_id=cosmetic_ids.get("title"),
                selected_appearance_id=cosmetic_ids.get("appearance"),
                selected_frame_id=cosmetic_ids.get("frame"),
                patron_active=patron is not None
                and patron_active(datetime.now(UTC), patron.active_until),
                patron_until=patron.active_until if patron is not None else None,
                guild_tag=await guild_tag_of(session, c.id),
            )

    async def rest(self, actor: int) -> WorldView | None:
        first_menu = False
        async with self.sessions.begin() as session:
            c = await session.scalar(
                select(Character)
                .where(Character.telegram_id == actor, Character.server_id == self.server_id)
                .with_for_update()
            )
            if c is None:
                return None
            if c.stage == "cinzas_na_estrada:ready_for_first_brazier":
                await reconcile_character_vigor(session, c)
                brazier = await session.scalar(
                    select(Brazier).where(
                        Brazier.character_id == c.id, Brazier.brazier_id == BRAZIER_ID
                    )
                )
                world = await session.scalar(
                    select(WorldState).where(WorldState.character_id == c.id)
                )
                if brazier is None or world is None:
                    return None
                c.hp = c.max_hp
                from asterion.application.tdo_feats import reconcile_tdo_feats

                await reconcile_tdo_feats(session, c)
                world.region = "Terras do Ocaso"
                world.location = "Refúgio do Ocaso"
                await self._ensure(
                    session,
                    LocationDiscovery,
                    character_id=c.id,
                    location_id="tdo.location.refugio_do_ocaso",
                )
                c.stage = "menu:ready"
                first_menu = True
            elif c.stage != "menu:ready":
                return None
            # The legacy callback only reconstructs the current view for a
            # ready character. Permanent rest is authorized by RoadService.
        view = await self.resume(actor)
        return replace(view, first_menu=True) if view and first_menu else view

    @staticmethod
    async def _ensure(session, model, **values):
        found = await session.scalar(select(model).filter_by(**values).with_for_update())
        if found is None:
            session.add(model(**values))


async def actor_region_key(
    sessions: async_sessionmaker[AsyncSession], server_id: str, actor: int
) -> str:
    """Chave da Região em que o personagem está; ``tdo`` antes de entrar no mundo."""
    async with sessions() as session:
        region = await session.scalar(
            select(WorldState.region)
            .join(Character, Character.id == WorldState.character_id)
            .where(Character.telegram_id == actor, Character.server_id == server_id)
        )
    hub = hub_of_region(region)
    return hub.key if hub is not None else "tdo"
