"""Dados reais do HUD do Refúgio do Ocaso: Dádiva Diária, Crônica, TAG da Guilda e Flagelo."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from asterion.application.chronicle import ChronicleService
from asterion.application.contracts import ContractError
from asterion.application.engagement import DailyGiftService, EngagementError
from asterion.application.flagelos import FlageloError, FlageloService, RegionStatus
from asterion.application.groups import GroupError, GroupService, GroupView
from asterion.application.side_missions import SideMissionService
from asterion.application.side_missions import is_enabled as side_enabled
from asterion.application.story import StoryService
from asterion.application.story import is_enabled as story_enabled
from asterion.bot import hud_missions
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
    # Missões em andamento, já em HTML (``hud_missions``).
    missions: str | None = None


class RefugeHudLoader:
    """Lê os dados do HUD nos serviços existentes, sem criar regra nova."""

    def __init__(
        self,
        gifts: DailyGiftService,
        chronicle: ChronicleService,
        guild_tag: Callable[[int], Awaitable[str | None]] | None = None,
        flagelos: FlageloService | None = None,
        groups: GroupService | None = None,
        story: StoryService | None = None,
        side: SideMissionService | None = None,
        contracts=None,
    ):
        self.gifts, self.chronicle = gifts, chronicle
        self.guild_tag, self.flagelos = guild_tag, flagelos
        self.groups = groups
        self.story, self.side, self.contracts = story, side, contracts

    async def _missions(self, actor: int, moment: datetime) -> str | None:
        main, others, contracts = None, [], []
        if self.story is not None and story_enabled():
            state = await self.story.state(actor)
            main = hud_missions.main_line(state) if state is not None else None
        if self.side is not None and side_enabled():
            others = hud_missions.side_lines(await self.side.diary(actor))
        if self.contracts is not None:
            try:
                views = await self.contracts.mine(actor, now=moment)
            except ContractError:
                views = ()
            contracts = hud_missions.contract_lines(views)
        return hud_missions.missions_block([main] if main else [], others, contracts)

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
        missions = await self._missions(actor, moment)
        return RefugeHud(gift_available, chronicle, tag, flagelo, group, missions)
