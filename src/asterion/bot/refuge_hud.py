"""Dados reais do HUD do Refúgio do Ocaso: Dádiva Diária, Crônica, TAG da Guilda e Flagelo."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from asterion.application.chronicle import ChronicleService
from asterion.application.engagement import DailyGiftService, EngagementError
from asterion.application.flagelos import FlageloError, FlageloService, RegionStatus
from asterion.application.groups import GroupError, GroupService, GroupView
from asterion.bot.chronicle_ui import chronicle_hud_status


@dataclass(frozen=True, slots=True)
class RefugeHud:
    gift_available: bool = False
    chronicle: str | None = None
    guild_tag: str | None = None
    # O Despertar dos Flagelos (espec. final §17): barra da Região atual e Flagelo desperto.
    flagelo: RegionStatus | None = None
    # Grupo (party) em que o jogador está: quem está nele e quem é o líder.
    group: GroupView | None = None


class RefugeHudLoader:
    """Lê os dados do HUD nos serviços existentes, sem criar regra nova."""

    def __init__(
        self,
        gifts: DailyGiftService,
        chronicle: ChronicleService,
        guild_tag: Callable[[int], Awaitable[str | None]] | None = None,
        flagelos: FlageloService | None = None,
        groups: GroupService | None = None,
    ):
        self.gifts, self.chronicle = gifts, chronicle
        self.guild_tag, self.flagelos = guild_tag, flagelos
        self.groups = groups

    async def __call__(self, actor: int, *, now: datetime | None = None) -> RefugeHud:
        moment = now or datetime.now(UTC)
        try:
            gift_available = not (await self.gifts.view(actor, now=moment)).claimed_today
        except EngagementError:
            gift_available = False
        try:
            chronicle = chronicle_hud_status(await self.chronicle.view(actor, now=moment))
        except EngagementError:
            chronicle = None
        tag = await self.guild_tag(actor) if self.guild_tag is not None else None
        flagelo = None
        if self.flagelos is not None:
            try:
                flagelo = await self.flagelos.region_status(actor)
            except FlageloError:
                flagelo = None
        group = None
        if self.groups is not None:
            try:
                group = await self.groups.group(actor)
            except GroupError:
                group = None
            if group is not None and len(group.members) < 2:
                group = None  # sozinho não forma grupo
        return RefugeHud(gift_available, chronicle, tag, flagelo, group)
