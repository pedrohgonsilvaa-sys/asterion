"""Casos de uso das Missões Secundárias: guarda o progresso e paga cada uma uma única vez.

Como na história: toda ação trava o personagem, confere a versão da tela e só então avança.
A vitória da luta de cena avança na mesma transação (``scene_fights``).
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application import scene_fights
from asterion.application.armor_proficiency import owned_armor_classes
from asterion.application.equipment import equipment_instance_payload
from asterion.application.item_escrow import return_to_owner
from asterion.application.mission_feats import reconcile_mission_feats
from asterion.application.progression import consolidate_character_level
from asterion.application.recipe_items import grant_mission_recipe
from asterion.application.scene_fights import SceneFight
from asterion.application.vigor import reconcile_character_vigor, spend_action_vigor
from asterion.application.weapon_proficiency import owned_families
from asterion.domain import side_missions as side
from asterion.domain import story
from asterion.domain.region_hubs import REGION_HUBS
from asterion.domain.side_missions import SideError, SideState
from asterion.domain.story_rewards import side_reward_item
from asterion.infrastructure.db.models import (
    Character,
    GameActivity,
    RewardComponent,
    RewardEvent,
    SideMissionProgress,
    StoryProgress,
    WorldState,
)

_enabled = False


def set_enabled(value: bool) -> None:
    """Liga as Secundárias (``ASTERION_SIDE_MISSIONS_ENABLED``); desligada, nada aparece."""
    global _enabled
    _enabled = value


def is_enabled() -> bool:
    return _enabled


@dataclass(frozen=True, slots=True)
class SideView:
    mission: str
    kind: str  # offer, reminder, scene, answer, deliver ou paid
    version: int
    screen: str = "1"
    options: tuple[tuple[int, str], ...] = ()  # (índice, rótulo), já embaralhadas
    fight: SceneFight | None = None  # o Continuar da resposta abre esta luta
    rewards: tuple[int, int] | None = None
    item: tuple[str, str] | None = None  # (raridade, nome) da peça paga
    potion: str | None = None  # nome da Poção de Cura paga
    recipe: str | None = None  # título do item Receita pago


@dataclass(frozen=True, slots=True)
class SideEntry:
    mission: str
    status: str  # active, report, abandoned ou done


@dataclass(frozen=True, slots=True)
class SideDiary:
    regions: tuple[tuple[str, tuple[SideEntry, ...]], ...]  # (Região, missões), em ordem
    current: str | None  # Região onde o jogador está


def _state(mission: str, row: SideMissionProgress | None) -> SideState:
    if row is None:
        return SideState(mission)
    return SideState(mission, row.node, tuple(row.choices), row.misses, row.abandoned)


def _region_of(location: str | None) -> str | None:
    from asterion.application.road import region_key_of

    return None if location is None else region_key_of(location)


async def _rows(session: AsyncSession, character_id: UUID) -> dict[str, SideMissionProgress]:
    rows = await session.scalars(
        select(SideMissionProgress)
        .where(SideMissionProgress.character_id == character_id)
        .with_for_update()
    )
    return {row.mission_id: row for row in rows}


def _store(session, character_id: UUID, row, state: SideState) -> SideMissionProgress:
    if row is None:
        row = SideMissionProgress(
            character_id=character_id, mission_id=state.mission, state_version=0
        )
        session.add(row)
    row.node, row.misses, row.abandoned = state.node, state.misses, state.abandoned
    row.choices = list(state.choices)
    row.state_version += 1
    row.updated_at = datetime.now(UTC)
    return row


def _fight(state: SideState) -> SceneFight:
    return SceneFight(
        "side",
        f"{state.mission}:{state.step}",
        creature_id=side.FORCED_CREATURE.get(state.mission),
    )


def _scene_view(character_id: UUID, row: SideMissionProgress) -> SideView:
    state = _state(row.mission_id, row)
    if state.kind == "answer":
        return SideView(
            state.mission,
            "answer",
            row.state_version,
            side.screen_id(state),
            fight=_fight(state) if side.needs_fight(state) else None,
        )
    options = [(index, option["label"]) for index, option in enumerate(side.options(state))]
    # Ordem embaralhada, mas sempre a mesma para este personagem nesta cena.
    random.Random(f"{character_id}:{state.mission}:{state.step}").shuffle(options)
    return SideView(
        state.mission, "scene", row.state_version, side.screen_id(state), tuple(options)
    )


async def _fight_row(session, character_id: UUID, ref: str):
    mission, step = ref.split(":")
    row = await session.scalar(
        select(SideMissionProgress)
        .where(
            SideMissionProgress.character_id == character_id,
            SideMissionProgress.mission_id == mission,
        )
        .with_for_update()
    )
    state = _state(mission, row)
    if state.abandoned or state.node != f"answer:{step}" or not side.needs_fight(state):
        return None, state
    return row, state


async def _pending(session, character_id, fight: SceneFight) -> bool:
    return (await _fight_row(session, character_id, fight.ref))[0] is not None


async def _won(session, character, fight: SceneFight, _started_at) -> tuple[str, ...]:
    """Vitória na luta da cena. Repetida ou fora de hora, não muda nada."""
    row, state = await _fight_row(session, character.id, fight.ref)
    if row is None:
        return ()
    after = side.proceed(state, fight_won=True)
    _store(session, character.id, row, after)
    return ("📜 Missão Concluída",) if after.kind == "report" else ()


scene_fights.register("side", pending=_pending, won=_won)


class SideMissionService:
    def __init__(
        self,
        sessions: async_sessionmaker[AsyncSession],
        server_id: str,
        *,
        roll: Callable[[], int] = lambda: random.randrange(100),
    ):
        self.sessions = sessions
        self.server_id = server_id
        self._roll = roll

    def _character_query(self, actor: int):
        return select(Character).where(
            Character.telegram_id == actor, Character.server_id == self.server_id
        )

    async def _locked(self, session, actor: int):
        character = await session.scalar(self._character_query(actor).with_for_update())
        if character is None:
            raise SideError("no_character")
        return character, await _rows(session, character.id)

    @staticmethod
    async def _main(session, character_id: UUID) -> story.StoryState:
        row = await session.get(StoryProgress, character_id)
        if row is None:
            return story.StoryState()
        return story.StoryState(row.act, row.node, frozenset(row.marks), row.misses)

    @staticmethod
    async def _require_region(session, character_id: UUID, mission: str) -> None:
        world = await session.get(WorldState, character_id)
        if world is None or _region_of(world.location) != side.region_key(mission):
            raise SideError("far_away")

    @staticmethod
    async def _require_hub(session, character_id: UUID, mission: str) -> None:
        world = await session.get(WorldState, character_id)
        if world is None or world.location != REGION_HUBS[side.region_key(mission)].hub:
            raise SideError("far_away")

    async def _npc_state(self, session, actor: int, mission: str, version: int | None = None):
        """Trava, confere o refúgio e a versão; missão ainda bloqueada não existe."""
        character, rows = await self._locked(session, actor)
        if mission not in side.catalog():
            raise SideError("stale")
        row = rows.get(mission)
        if version is not None and (row.state_version if row else 0) != version:
            raise SideError("stale")
        await self._require_hub(session, character.id, mission)
        if row is None and not side.unlocked(mission, await self._main(session, character.id)):
            raise SideError("stale")
        return character, rows, row, _state(mission, row)

    async def menu(self, actor: int, region_key: str) -> tuple[str, ...]:
        """Missões visíveis da Região e ainda não entregues (botão no menu do NPC)."""
        if not is_enabled():
            return ()
        async with self.sessions() as session:
            character = await session.scalar(self._character_query(actor))
            if character is None:
                return ()
            rows = {
                row.mission_id: row
                for row in await session.scalars(
                    select(SideMissionProgress).where(
                        SideMissionProgress.character_id == character.id
                    )
                )
            }
            main = await self._main(session, character.id)
        return tuple(
            mission
            for mission in side.missions_of(region_key)
            if (rows[mission].node != "done" if mission in rows else side.unlocked(mission, main))
        )

    async def talk(self, actor: int, mission: str) -> SideView:
        async with self.sessions.begin() as session:
            _, _, row, state = await self._npc_state(session, actor, mission)
            version = row.state_version if row else 0
            if state.node == "done":
                raise SideError("stale")
            if state.node == "offer" or state.abandoned:
                return SideView(mission, "offer", version)
            if state.kind == "report":
                return SideView(mission, "deliver", version, side.delivery_screen(state))
            return SideView(mission, "reminder", version)

    async def accept(self, actor: int, mission: str, version: int) -> None:
        async with self.sessions.begin() as session:
            character, _, row, state = await self._npc_state(session, actor, mission, version)
            # Sem limite de pedidos ao mesmo tempo (decisão do autor, 2026-12-28).
            following = side.accept(state)
            _store(session, character.id, row, following)

    async def abandon(self, actor: int, mission: str, version: int) -> None:
        async with self.sessions.begin() as session:
            character, _, row, state = await self._npc_state(session, actor, mission, version)
            _store(session, character.id, row, side.abandon(state))

    async def deliver(self, actor: int, mission: str, version: int) -> SideView:
        async with self.sessions.begin() as session:
            character, _, row, state = await self._npc_state(session, actor, mission, version)
            following = side.deliver(state)
            xp, crowns = side.rewards(mission)
            # Chave única em ``reward_events``: não há como pagar duas vezes.
            event = RewardEvent(character_id=character.id, source_id=f"side:{mission}")
            session.add(event)
            await session.flush()
            for kind, quantity in (("xp", xp), ("crowns", crowns)):
                session.add(
                    RewardComponent(reward_event_id=event.id, kind=kind, quantity=quantity)
                )
            item, potion = await self._give_extra(session, character, mission, event.id)
            recipe = None
            if side.order(mission) == 3:
                recipe = await grant_mission_recipe(
                    session,
                    character.id,
                    side.region_number(mission),
                    side.region_key(mission),
                    f"side-recipe:{mission}:{character.id.hex}",
                )
                if recipe:
                    session.add(
                        RewardComponent(
                            reward_event_id=event.id,
                            kind="recipe",
                            quantity=1,
                            payload={"title": recipe},
                        )
                    )
            character.xp += xp
            character.crowns += crowns
            row = _store(session, character.id, row, following)
            await reconcile_mission_feats(session, character)
            await consolidate_character_level(session, character)
            return SideView(
                mission,
                "paid",
                row.state_version,
                "5",
                rewards=(xp, crowns),
                item=item,
                potion=potion,
                recipe=recipe,
            )

    @staticmethod
    async def _give_extra(session, character: Character, mission: str, event_id):
        """A 3ª dá 1 Raro vinculado; as outras, 1 Poção de Cura da Região (autor, 2026-12-28)."""
        source = f"side:{mission}:{character.id}"
        if side.order(mission) == 3:
            item_id, payload = equipment_instance_payload(
                side_reward_item(
                    source,
                    side.region_number(mission),
                    side.region_key(mission),
                    character.character_class,
                    await owned_families(session, character.id),
                    await owned_armor_classes(session, character.id),
                )
            )
            kind, snapshot = "equipment", {
                "id": str(item_id),
                "source_key": source,
                **{key: payload[key] for key in ("item_name", "rarity", "slot", "item_level")},
                "bound": True,
                "payload": payload,
            }
            shown = (payload["rarity"], payload["item_name"]), None
        else:
            potion = side.potion(mission)
            kind, payload = "consumable", {"consumable_id": potion.id}
            snapshot = payload
            shown = None, potion.name
        await return_to_owner(session, character, kind, snapshot, 1, source)
        session.add(
            RewardComponent(reward_event_id=event_id, kind=kind, quantity=1, payload=payload)
        )
        return shown

    async def _scene_state(self, session, actor: int, mission: str, version: int):
        character, rows = await self._locked(session, actor)
        row = rows.get(mission)
        if row is None or row.state_version != version or row.abandoned:
            raise SideError("stale")
        await self._require_region(session, character.id, mission)
        return character, row, _state(mission, row)

    async def choose(self, actor: int, mission: str, version: int, index: int) -> SideView:
        async with self.sessions.begin() as session:
            character, row, state = await self._scene_state(session, actor, mission, version)
            row = _store(session, character.id, row, side.choose(state, index))
            return _scene_view(character.id, row)

    async def proceed(self, actor: int, mission: str, version: int) -> SideView | None:
        """Continuar: a resposta com luta pendente, a próxima cena, ou None no fim das cenas."""
        async with self.sessions.begin() as session:
            character, row, state = await self._scene_state(session, actor, mission, version)
            if side.needs_fight(state):
                return _scene_view(character.id, row)
            after = side.proceed(state)
            row = _store(session, character.id, row, after)
            return _scene_view(character.id, row) if after.kind == "screen" else None

    async def region(self, actor: int) -> str | None:
        """Região em que o jogador está."""
        async with self.sessions() as session:
            character = await session.scalar(self._character_query(actor))
            world = await session.get(WorldState, character.id) if character else None
            return _region_of(world.location) if world else None

    async def reopen(self, actor: int) -> SideView | None:
        """Desbravar: cena ou resposta parada nesta Região, sem sortear nem gastar Vigor."""
        return await self._desbravar(actor, roll=False)

    async def search(self, actor: int) -> SideView | None:
        """Desbravar: tenta achar a cena da Secundária ativa desta Região."""
        return await self._desbravar(actor, roll=True)

    async def _desbravar(self, actor: int, *, roll: bool) -> SideView | None:
        if not is_enabled():
            return None
        async with self.sessions.begin() as session:
            character, rows = await self._locked(session, actor)
            if await session.scalar(
                select(GameActivity.id).where(
                    GameActivity.character_id == character.id, GameActivity.status == "active"
                )
            ):
                return None
            world = await session.get(WorldState, character.id)
            region = _region_of(world.location) if world else None
            kinds = {"find"} if roll else {"screen", "answer"}
            waiting = [
                (mission, row, state)
                for mission, row in sorted(rows.items())
                if side.region_key(mission) == region
                and (state := _state(mission, row)).active
                and state.kind in kinds
            ]
            if not waiting:
                return None
            # Com vários pedidos procurando, cada Desbravar tenta um deles.
            mission, row, state = random.choice(waiting) if roll else waiting[0]
            if not roll:
                return _scene_view(character.id, row)
            found = side.search(state, self._roll())
            row = _store(session, character.id, row, found)
            if found.kind == "find":
                return None
            # Achar a cena é o resultado deste Desbravar: gasta o mesmo Vigor dos outros.
            await reconcile_character_vigor(session, character)
            spend_action_vigor(character)
            return _scene_view(character.id, row)

    async def diary(self, actor: int) -> SideDiary:
        async with self.sessions() as session:
            character = await session.scalar(self._character_query(actor))
            if character is None:
                return SideDiary((), None)
            world = await session.get(WorldState, character.id)
            rows = list(
                await session.scalars(
                    select(SideMissionProgress)
                    .where(SideMissionProgress.character_id == character.id)
                    .order_by(SideMissionProgress.mission_id)
                )
            )
        regions: dict[str, list[SideEntry]] = {}
        for row in rows:
            status = (
                "done"
                if row.node == "done"
                else "abandoned"
                if row.abandoned
                else "report"
                if row.node == "report"
                else "active"
            )
            regions.setdefault(side.region_key(row.mission_id), []).append(
                SideEntry(row.mission_id, status)
            )
        return SideDiary(
            tuple((region, tuple(entries)) for region, entries in regions.items()),
            _region_of(world.location) if world else None,
        )
