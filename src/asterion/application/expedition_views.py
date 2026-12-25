"""O que a Expedição mostra: visões e avisos, sem regra nem banco."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from asterion.application.oaths import OathCombatView
from asterion.domain.expeditions import ExpeditionResult
from asterion.domain.guilds import DEFAULT_GUILD_SYMBOL


class ExpeditionError(ValueError):
    """An Expedição action is invalid for the current, revalidated state."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class ExpeditionRosterEntry:
    character_id: UUID
    name: str
    level: int
    selected: bool
    character_class: str = ""
    hp: Decimal | None = None
    max_hp: Decimal | None = None
    answered: bool = False


@dataclass(frozen=True, slots=True)
class ExpeditionOptionView:
    index: int
    label: str
    chosen: bool
    emoji: str = "🧭"


@dataclass(frozen=True, slots=True)
class ExpeditionHubView:
    catalog_empty: bool = False
    guild_name: str | None = None
    guild_tag: str | None = None
    can_manage: bool = False
    status: str = "none"  # none | forming | active
    expedition_id: UUID | None = None
    route_name: str | None = None
    route_lore: str = ""
    starts_at: datetime | None = None
    final_at: datetime | None = None
    roster: tuple[ExpeditionRosterEntry, ...] = ()
    roster_count: int = 0
    in_roster: bool = False
    viewer_id: UUID | None = None
    hp: Decimal | None = None
    max_hp: Decimal | None = None
    stage: int = 0
    stage_ends: datetime | None = None
    stage_flavor: str | None = None
    options: tuple[ExpeditionOptionView, ...] = ()
    answered: bool = False
    has_last_result: bool = False
    notice: str | None = None


@dataclass(frozen=True, slots=True)
class ExpeditionRoomView:
    """O chefe no fim da Rota: sala de espera e, para quem está fora, a luta em andamento."""

    expedition_id: UUID
    route_id: str
    boss_name: str
    boss_emoji: str
    text: str
    starts_at: datetime
    guild_tag: str | None
    members: tuple[ExpeditionRosterEntry, ...]
    in_roster: bool = False
    ready: bool = False
    fighting: bool = False


@dataclass(frozen=True, slots=True)
class ExpeditionRewardItem:
    name: str
    quantity: int


@dataclass(frozen=True, slots=True)
class ExpeditionFighterDamage:
    name: str
    damage: int


@dataclass(frozen=True, slots=True)
class ExpeditionResultView:
    """UI §48.5, com o desfecho da luta (decisão do autor, 2026-12-24)."""

    route_name: str
    result: ExpeditionResult
    score: int
    flavor: str
    treasury: int
    in_roster: bool
    eligible: bool
    crowns: int = 0
    items: tuple[ExpeditionRewardItem, ...] = ()
    xp: int = 0
    won: bool | None = None  # None: Expedição de antes do chefe
    active_stages: int = 0
    damage: tuple[ExpeditionFighterDamage, ...] = ()
    route_id: str = ""


@dataclass(frozen=True, slots=True)
class ExpeditionStageNotice:
    route_name: str
    stage: int


@dataclass(frozen=True, slots=True)
class ExpeditionCancelledNotice:
    route_name: str


@dataclass(frozen=True, slots=True)
class ExpeditionBossNotice:
    """Privado: o chefe apareceu (``started`` falso) ou a luta acabou de começar."""

    boss_name: str
    text: str
    starts_at: datetime
    started: bool = False


@dataclass(frozen=True, slots=True)
class ExpeditionCommunityNotice:
    """Aviso do grupo do Telegram: ``found``, ``won``, ``lost`` ou ``absent``."""

    kind: str
    route_id: str
    route_name: str
    boss_name: str
    text: str
    guild_name: str
    guild_tag: str
    starts_at: datetime
    result: ExpeditionResult | None = None
    members: tuple[ExpeditionRosterEntry, ...] = ()
    damage: tuple[ExpeditionFighterDamage, ...] = ()
    guild_symbol: str = DEFAULT_GUILD_SYMBOL


ExpeditionView = (
    ExpeditionHubView | ExpeditionRoomView | ExpeditionResultView | OathCombatView
)
ExpeditionNoticeView = (
    ExpeditionResultView
    | ExpeditionStageNotice
    | ExpeditionCancelledNotice
    | ExpeditionBossNotice
)


@dataclass(frozen=True, slots=True)
class ExpeditionNotice:
    telegram_id: int
    view: ExpeditionNoticeView
