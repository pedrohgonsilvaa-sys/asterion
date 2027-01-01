"""Casos de uso da história em 6 atos: guarda o progresso e paga cada missão uma vez.

Toda ação trava o personagem, confere a versão da tela e só então avança. Clique antigo
ou repetido não muda nada: devolve a tela atual. As lutas são as do Desbravar
(``RoadService.explore`` com ``story_screen``), e a vitória avança a história na mesma
transação (``advance_after_fight``).
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application.armor_proficiency import owned_armor_classes
from asterion.application.equipment import equipment_instance_payload
from asterion.application.equipment_view import EquipmentItemView, EquipmentViewService
from asterion.application.item_escrow import return_to_owner
from asterion.application.mission_feats import reconcile_mission_feats
from asterion.application.progression import consolidate_character_level
from asterion.application.vigor import reconcile_character_vigor, spend_action_vigor
from asterion.application.weapon_proficiency import owned_families
from asterion.domain import story
from asterion.domain.region_hubs import REGION_HUBS
from asterion.domain.story import StoryError, StoryState
from asterion.domain.story_rewards import act_reward_items
from asterion.infrastructure.db.models import (
    Character,
    EquipmentItem,
    RewardComponent,
    RewardEvent,
    StoryProgress,
    WorldState,
)

EPILOGUE_BUTTON = "🌅 Epílogo"  # no líder da Região, enquanto o epílogo não acabar

_enabled = False


def set_enabled(value: bool) -> None:
    """Liga a história (``ASTERION_STORY_ENABLED``); desligada, nada dela aparece."""
    global _enabled
    _enabled = value


def is_enabled() -> bool:
    return _enabled


@dataclass(frozen=True, slots=True)
class StoryView:
    """Uma tela da história pronta para desenhar."""

    screen: str
    version: int
    character_id: UUID
    act: int = 1  # os números de tela se repetem entre os atos
    fight: bool = False
    options: tuple[tuple[int, str], ...] = ()  # (índice, rótulo), já embaralhadas
    rewards: tuple[int, int] | None = None  # (XP, Coroas) só na tela que acabou de pagar
    enter: str | None = None  # "solo" ou "group": o Continuar abre a luta do covil
    lair_ready: bool = False  # tela do covil: Solo e Grupo já abrem a luta
    items: tuple[EquipmentItemView, ...] = ()  # os 3 itens do ato, ou só o escolhido


@dataclass(frozen=True, slots=True)
class DiaryPage:
    act: int
    region: str
    narration: tuple[str, ...]
    mission: str | None  # nome da missão atual; None com o ato concluído
    objective: str | None  # None também quando a missão ainda espera no NPC


def _state(row: StoryProgress | None) -> StoryState:
    if row is None:
        return StoryState()
    return StoryState(row.act, row.node, frozenset(row.marks), row.misses)


def _view(character_id: UUID, row: StoryProgress) -> StoryView | None:
    state = _state(row)
    if state.kind != "screen":
        return None
    options = [(index, option.label) for index, option in enumerate(story.scene_options(state))]
    # Ordem embaralhada, mas sempre a mesma para este personagem nesta cena.
    random.Random(f"{character_id}:{state.node}").shuffle(options)
    return StoryView(
        state.value,
        row.state_version,
        character_id,
        state.act,
        story.needs_fight(state),
        tuple(options),
    )


async def _row(session: AsyncSession, character_id: UUID) -> StoryProgress | None:
    return await session.scalar(
        select(StoryProgress).where(StoryProgress.character_id == character_id).with_for_update()
    )


def _store(session: AsyncSession, character_id: UUID, row: StoryProgress | None, state: StoryState):
    if row is None:
        row = StoryProgress(character_id=character_id, act=state.act, state_version=0)
        session.add(row)
    row.act, row.node, row.misses = state.act, state.node, state.misses
    row.marks = sorted(state.marks)
    row.state_version += 1
    row.updated_at = datetime.now(UTC)
    return row


def _at_fight(state: StoryState, screen: str, act: int) -> bool:
    return state.act == act and story.needs_fight(state) and state.value == screen


async def fight_screen(
    session: AsyncSession, character_id: UUID, screen: str, act: int = 1
) -> bool:
    """O personagem está mesmo diante desta luta da história?"""
    return _at_fight(_state(await _row(session, character_id)), screen, act)


async def advance_after_fight(
    session: AsyncSession, character_id: UUID, screen: str, act: int = 1
) -> None:
    """Vitória numa luta da história. Repetida ou fora de hora, não muda nada."""
    row = await _row(session, character_id)
    state = _state(row)
    if _at_fight(state, screen, act):
        _store(session, character_id, row, story.proceed(state, fight_won=True))


async def lair_open(session: AsyncSession, character_id: UUID, act: int) -> bool:
    """O personagem achou o covil do ato e ainda não venceu o chefe."""
    if not is_enabled():
        return False
    row = await _row(session, character_id)
    return row is not None and row.act == act and _state(row).kind == "lair"


async def advance_after_lair(session: AsyncSession, character_id: UUID, act: int) -> bool:
    """Vitória sobre o chefe. False para o aliado que não estava neste ponto da história."""
    row = await _row(session, character_id)
    if row is None or row.act != act or (won := story.lair_won(_state(row))) is None:
        return False
    _store(session, character_id, row, won)
    return True


class StoryService:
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

    async def _locked(self, session: AsyncSession, actor: int):
        character = await session.scalar(
            select(Character)
            .where(Character.telegram_id == actor, Character.server_id == self.server_id)
            .with_for_update()
        )
        if character is None:
            raise StoryError("no_character")
        return character, await _row(session, character.id)

    @staticmethod
    async def _in_region(session: AsyncSession, character_id: UUID, act: int) -> bool:
        from asterion.application.road import region_key_of

        world = await session.get(WorldState, character_id)
        return world is not None and region_key_of(world.location) == story.ACTS[act].region

    async def finished(self, actor: int) -> bool:
        """A campanha acabou: viu a última tela do ato que tem epílogo."""
        async with self.sessions() as session:
            state = _state(await session.scalar(self._row_of(actor)))
        return state.kind == "done" and story.ACTS[state.act].epilogue is not None

    async def act(self, actor: int) -> int:
        """Ato em que o jogador está."""
        async with self.sessions() as session:
            return _state(await session.scalar(self._row_of(actor))).act

    async def state(self, actor: int) -> StoryState | None:
        """Ponto atual da história (Menu Principal); ``None`` sem personagem."""
        async with self.sessions() as session:
            character_id = await session.scalar(
                select(Character.id).where(
                    Character.telegram_id == actor, Character.server_id == self.server_id
                )
            )
            if character_id is None:
                return None
            return _state(await session.get(StoryProgress, character_id))

    async def mission_button(self, actor: int, region_key: str | None = None) -> str | None:
        """Nome da missão no menu do NPC, só quando há o que receber ou entregar.

        ``region_key``: Região do refúgio aberto; só o NPC do ato atual mostra a missão.
        """
        if not is_enabled():
            return None
        async with self.sessions() as session:
            row = await session.scalar(self._row_of(actor))
        state = _state(row)
        if region_key is not None and region_key != story.ACTS[state.act].region:
            return None
        if story.epilogue_open(state):
            return EPILOGUE_BUTTON
        if state.kind not in {"offer", "report", "reward"}:
            return None
        return story.mission_title(story.mission_of(state), state.act)

    async def visitor_button(self, actor: int, region_key: str) -> tuple[str, int] | None:
        """(rótulo, ato) do botão provisório que abre um ato novo no hub da Região dele."""
        if not is_enabled():
            return None
        async with self.sessions() as session:
            row = await session.scalar(self._row_of(actor))
        act = story.next_act(_state(row))
        if act is None or story.ACTS[act].region != region_key:
            return None
        intro = story.variant(act, story.INTRO_SCREEN, _state(row).marks).screen
        return story.screens(act)[intro]["title"], act

    async def begin_act(self, actor: int, act: int) -> StoryView:
        """Falou com quem esperava no hub: o ato novo começa, com a missão no NPC."""
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            following = story.begin_act(_state(row), act)
            world = await session.get(WorldState, character.id)
            hub = REGION_HUBS[story.ACTS[act].region].hub
            if world is None or world.location != hub:
                raise StoryError("far_away")
            row = _store(session, character.id, row, following)
            row.offers = None
            intro = story.variant(act, story.INTRO_SCREEN, following.marks).screen
            return StoryView(intro, row.state_version, character.id, act)

    async def mission_offered(self, actor: int, region_key: str) -> bool:
        """Há missão da história esperando ser aceita com o NPC desta Região."""
        if not is_enabled():
            return False
        async with self.sessions() as session:
            row = await session.scalar(self._row_of(actor))
        state = _state(row)
        return state.kind == "offer" and story.ACTS[state.act].region == region_key

    async def talk(self, actor: int) -> StoryView:
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            state = _state(row)
            version = row.state_version if row is not None else 0
            if state.kind == "reward":
                return await self._reward_view(session, character, row)
            if story.epilogue_open(state):
                return _view(character.id, row)
            return StoryView(story.talk_screen(state), version, character.id, state.act)

    async def accept(self, actor: int, version: int) -> None:
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            self._check(row, version)
            await self._require_region(session, character.id, _state(row).act)
            _store(session, character.id, row, story.accept(_state(row)))

    async def deliver(self, actor: int, version: int) -> StoryView:
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            self._check(row, version)
            state = _state(row)
            await self._require_region(session, character.id, state.act)
            following = story.deliver(state)
            mission = story.mission_of(state)
            if following.kind == "reward":
                # Missão do chefe: primeiro a escolha do item; tudo é pago junto com ela.
                row = _store(session, character.id, row, following)
                row.offers = list(
                    act_reward_items(
                        f"story:{state.act}:{character.id}",
                        state.act,
                        character.character_class,
                        await owned_families(session, character.id),
                        await owned_armor_classes(session, character.id),
                    )
                )
                return await self._reward_view(session, character, row)
            xp, crowns = await self._pay(session, character, state.act, mission)
            row = _store(session, character.id, row, following)
            await reconcile_mission_feats(session, character)
            await consolidate_character_level(session, character)
            return StoryView(
                story.paid_screen(state.act, mission, state.marks),
                row.state_version,
                character.id,
                state.act,
                rewards=(xp, crowns),
            )

    @staticmethod
    async def _pay(session, character: Character, act: int, mission: int, item: dict | None = None):
        """XP e Coroas da missão, uma vez só (chave única em ``reward_events``)."""
        xp, crowns = story.mission_rewards(act, mission)
        event = RewardEvent(character_id=character.id, source_id=f"story:{act}:{mission}")
        session.add(event)
        await session.flush()
        for kind, quantity in (("xp", xp), ("crowns", crowns)):
            session.add(RewardComponent(reward_event_id=event.id, kind=kind, quantity=quantity))
        if item is not None:
            session.add(
                RewardComponent(
                    reward_event_id=event.id, kind="equipment", quantity=1, payload=item
                )
            )
        character.xp += xp
        character.crowns += crowns
        return xp, crowns

    async def _reward_view(self, session, character: Character, row: StoryProgress) -> StoryView:
        items = tuple(
            [await self._item_view(session, character, offer) for offer in row.offers or ()]
        )
        return StoryView(story.ITEM_SCREEN, row.state_version, character.id, row.act, items=items)

    @staticmethod
    async def _item_view(session, character: Character, payload: dict) -> EquipmentItemView:
        """A peça como o Inventário mostraria, sem gravar nada."""
        item = EquipmentItem(
            id=uuid4(),
            character_id=character.id,
            source_key="story:offer",
            item_name=payload["item_name"],
            rarity=payload["rarity"],
            slot=payload["slot"],
            item_level=payload["item_level"],
            bound=True,
            payload=payload,
        )
        return await EquipmentViewService.preview(session, item, character.level)

    async def reward_item(self, actor: int, version: int, index: int) -> StoryView:
        """Detalhe de um dos 3 itens."""
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            self._check(row, version)
            view = await self._reward_view(session, character, row)
            if _state(row).kind != "reward" or not 0 <= index < len(view.items):
                raise StoryError("invalid_option")
            return replace(view, items=(view.items[index],))

    async def take(self, actor: int, version: int, index: int) -> StoryView:
        """Escolhe o item: entrega a peça, paga XP e Coroas e fecha a missão do chefe."""
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            self._check(row, version)
            state = _state(row)
            following = story.take_reward(state)
            if not 0 <= index < len(row.offers or ()):
                raise StoryError("invalid_option")
            chosen = row.offers[index]
            item_id, payload = equipment_instance_payload(chosen)
            await return_to_owner(
                session,
                character,
                "equipment",
                {
                    "id": str(item_id),
                    "source_key": f"story:{state.act}:{character.id}:item",
                    **{key: payload[key] for key in ("item_name", "rarity", "slot", "item_level")},
                    "bound": True,
                    "payload": payload,
                },
                1,
                f"story:{state.act}:{character.id}:item",
            )
            rewards = await self._pay(session, character, state.act, 3, payload)
            shown = await self._item_view(session, character, chosen)
            row = _store(session, character.id, row, following)
            row.offers = None
            await reconcile_mission_feats(session, character)
            await consolidate_character_level(session, character)
            return StoryView(
                story.FINAL_SCREEN,
                row.state_version,
                character.id,
                state.act,
                rewards=rewards,
                items=(shown,),
            )

    async def diary(self, actor: int) -> tuple[DiaryPage, ...]:
        """Uma página por ato já aberto, do Ato 1 em diante; vazio antes da primeira missão.

        Os atos anteriores aparecem concluídos. Com o ato atual concluído e o próximo ainda
        por começar, entra a página "antes" do próximo.
        """
        async with self.sessions() as session:
            row = await session.scalar(self._row_of(actor))
        if row is None:
            return ()
        state = _state(row)
        pages = [self._page(number, "done") for number in range(1, state.act)]
        act_key, mission_key, mission, waiting = story.diary_moment(state)
        pages.append(
            self._page(
                state.act,
                act_key,
                story.ACTS[state.act].missions[mission][0] if mission is not None else None,
                (
                    story.diary(state.act)[mission_key]["mission"]
                    if mission_key and not waiting
                    else None
                ),
                max((mission or 1) - 1, 0),
            )
        )
        if (following := story.next_act(state)) is not None:
            pages.append(self._page(following, "before"))
        return tuple(pages)

    @staticmethod
    def _page(
        act: int,
        moment: str,
        mission: str | None = None,
        objective: str | None = None,
        done_missions: int = 0,
    ) -> DiaryPage:
        catalog = story.diary(act)
        # Um resumo por missão já concluída; a atual vem à parte, na mesma página.
        narration = {
            "before": (catalog.get("before", {}).get("act"),),
            "done": story.DIARY_SUMMARIES[act],
        }
        told = story.DIARY_SUMMARIES[act][:done_missions]
        narration = tuple(text for text in narration.get(moment, told) if text)
        return DiaryPage(act, story.ACTS[act].region_label, narration, mission, objective)

    async def current(self, actor: int) -> StoryView | None:
        """Tela aberta agora, ou None se a história espera o NPC ou o Desbravar."""
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            return _view(character.id, row) if row is not None else None

    async def desbravar(self, actor: int) -> StoryView | None:
        """Antes do Desbravar normal: reabre a cena parada ou tenta achar a próxima."""
        if not is_enabled():
            return None
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            if row is None or not await self._in_region(session, character.id, row.act):
                return None
            state = _state(row)
            if state.kind == "screen":
                return _view(character.id, row)
            if state.kind == "meet":
                await reconcile_character_vigor(session, character)
                spend_action_vigor(character)
                row = _store(session, character.id, row, story.meet_ansel(state))
                # Do Ato 5 em diante o encontro tem versões por marca.
                screen = story.variant(state.act, story.MEET_SCREEN, state.marks).screen
                return StoryView(screen, row.state_version, character.id, row.act)
            if state.kind != "find":
                return None
            found = story.search(state, self._roll())
            row = _store(session, character.id, row, found)
            if found.kind == "find":
                return None
            # Achar a cena é o resultado deste Desbravar: gasta o mesmo Vigor dos outros.
            await reconcile_character_vigor(session, character)
            spend_action_vigor(character)
            if found.kind == "lair":
                return StoryView(story.LAIR_SCREEN, row.state_version, character.id, row.act)
            return _view(character.id, row)

    async def lair_button(self, actor: int) -> str | None:
        """Botão fixo do covil em ⛰️ Aventura, enquanto o chefe estiver de pé."""
        if not is_enabled():
            return None
        async with self.sessions() as session:
            row = await session.scalar(self._row_of(actor))
            if (
                row is None
                or _state(row).kind != "lair"
                or not await self._in_region(session, row.character_id, row.act)
            ):
                return None
            return story.ACTS[row.act].lair_label

    async def lair(self, actor: int) -> StoryView:
        """Tela de entrada do covil, pelo botão fixo."""
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            if row is None or _state(row).kind != "lair":
                raise StoryError("no_lair")
            return StoryView(
                story.LAIR_SCREEN,
                row.state_version,
                character.id,
                row.act,
                lair_ready=story.lair_ready(_state(row)),
            )

    async def enter_lair(self, actor: int, *, group: bool) -> StoryView:
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            state = _state(row)
            await self._require_region(session, character.id, state.act)
            entered = story.enter_lair(state, group=group)
            row = _store(session, character.id, row, entered)
            return _view(character.id, row)

    def _row_of(self, actor: int):
        return (
            select(StoryProgress)
            .join(Character, Character.id == StoryProgress.character_id)
            .where(Character.telegram_id == actor, Character.server_id == self.server_id)
        )

    async def choose(self, actor: int, version: int, index: int) -> StoryView | None:
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            self._check(row, version)
            await self._require_region(session, character.id, _state(row).act)
            chosen = story.choose(_state(row), index)
            following = story.proceed(chosen) if chosen.value.startswith("3.3") else chosen
            row = _store(session, character.id, row, following)
            if following.kind == "lair":
                # A resposta da soleira já deixa o covil pronto: o Continuar dela abre a luta.
                group = story.ACTS[chosen.act].lair_group in chosen.marks
                enter = "group" if group else "solo"
                return StoryView(
                    chosen.value, row.state_version, character.id, chosen.act, enter=enter
                )
            return _view(character.id, row)

    async def proceed(self, actor: int, version: int) -> StoryView | None:
        """Continuar. Devolve a tela nova; numa luta pendente, a mesma tela (``fight``)."""
        async with self.sessions.begin() as session:
            character, row = await self._locked(session, actor)
            self._check(row, version)
            await self._require_region(session, character.id, _state(row).act)
            state = _state(row)
            if not story.needs_fight(state):
                row = _store(session, character.id, row, story.proceed(state))
            return _view(character.id, row)

    async def _require_region(self, session, character_id: UUID, act: int) -> None:
        if not await self._in_region(session, character_id, act):
            raise StoryError("far_away")

    @staticmethod
    def _check(row: StoryProgress | None, version: int) -> None:
        if (row.state_version if row is not None else 0) != version:
            raise StoryError("stale")
