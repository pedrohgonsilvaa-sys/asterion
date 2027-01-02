"""Casos de uso dos Encontros do Desbravar: sorteia a cena, aplica a escolha e entrega o prêmio.

Toda ação trava o personagem e confere a versão da tela, então clique repetido não paga duas
vezes. Só há um Encontro aberto por personagem. A escolha encerra a cena, menos a que leva à
luta: essa espera o jogador abrir o combate, e é encerrada quando ele começa. Perder ou fugir
não prende ninguém na mesma cena.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from asterion.application import scene_fights
from asterion.application.equipment import equipment_instance_payload
from asterion.application.flagelo_contributions import record_contribution
from asterion.application.foreground import has_foreground
from asterion.application.item_escrow import return_to_owner
from asterion.application.progression import consolidate_character_level
from asterion.application.scene_fights import SceneFight
from asterion.application.vigor import reconcile_character_vigor, spend_action_vigor
from asterion.domain import encounters as enc
from asterion.domain.consumables import HEALING_POTION_BY_REGION
from asterion.domain.elixirs import ELIXIRS
from asterion.domain.encounters import EncounterError
from asterion.domain.engagement import supply_for
from asterion.domain.npc_shop import material_price, potion_price, shop_elixirs
from asterion.domain.region_passage import REGION_NAMES
from asterion.domain.road import equipment_rarity, materialize_equipment
from asterion.domain.vigor import vigor_keep_drop, vigor_scaled, vigor_xp
from asterion.infrastructure.db.models import (
    Character,
    CodexEntry,
    CodexFragment,
    EncounterProgress,
    RewardComponent,
    RewardEvent,
    WorldState,
)


@dataclass(slots=True)
class Gains:
    """O que a escolha mudou no personagem, para a tela mostrar."""

    xp: int = 0
    crowns: int = 0
    items: list[tuple[str, str, int]] = field(default_factory=list)  # (tipo, id, quantidade)
    equipment: tuple[str, str] | None = None  # (nome, raridade)
    codex: bool = False
    paid: int = 0  # Coroas gastas numa compra
    toll: int = 0  # Coroas perdidas
    hurt: int = 0  # HP perdido
    level: int | None = None  # nível novo


@dataclass(frozen=True, slots=True)
class EncounterView:
    encounter: str
    truth: int
    version: int
    location: str
    choice: int | None = None  # None: ainda na cena
    fight: SceneFight | None = None
    gains: Gains | None = None
    prices: tuple[int, int] | None = None  # mercador: à vista e a caixa fechada
    goods: tuple[tuple[str, str, int], ...] = ()  # mercador: o que a compra à vista entrega
    crowns: int = 0
    level: int | None = None  # do personagem, para o Nível exigido pela mercadoria
    elixir: str | None = None  # mercador: o Elixir à venda, se ainda não foi comprado
    seed: str = ""  # desta cena sorteada: fixa a versão da arte


def _result(open_: dict) -> dict:
    truth = enc.get(open_["id"])["truths"][open_["truth"]]
    return truth["results"][open_["choice"]]


def _view(character: Character, row: EncounterProgress, location: str) -> EncounterView:
    open_ = row.open
    if open_.get("choice") is not None:
        return EncounterView(
            open_["id"],
            open_["truth"],
            row.state_version,
            location,
            open_["choice"],
            SceneFight("encounter", open_["seed"]),
            seed=open_["seed"],
        )
    return EncounterView(
        open_["id"],
        open_["truth"],
        row.state_version,
        location,
        prices=_prices(open_, character),
        goods=_goods(open_),
        elixir=_elixir(open_),
        crowns=character.crowns,
        level=character.level,
        seed=open_["seed"],
    )


def _prices(open_: dict, character: Character) -> tuple[int, int] | None:
    data = enc.get(open_["id"])
    if data["kind"] != "mercador":
        return None
    region = enc.region_of(open_["id"])
    goods = data["truths"][open_["truth"]]["results"][0]["type"]
    price = (
        potion_price(region)
        if goods == "buy_potion"
        else material_price(region) * enc.BOUGHT_MATERIALS
    )
    return price, enc.mystery_price(enc.reward_level(region, character.level))


def _elixir(open_: dict) -> str | None:
    """O Elixir que a banca oferece além das duas mercadorias: um do Grau da Região."""
    if enc.get(open_["id"])["kind"] != "mercador" or open_.get("elixir_sold"):
        return None
    options = [item.consumable_id for item in shop_elixirs(enc.region_of(open_["id"]))]
    return random.Random(f"{open_['seed']}:elixir").choice(options)


def _goods(open_: dict) -> tuple[tuple[str, str, int], ...]:
    data = enc.get(open_["id"])
    if data["kind"] != "mercador":
        return ()
    region = enc.region_of(open_["id"])
    if data["truths"][open_["truth"]]["results"][0]["type"] == "buy_potion":
        return (("consumable", HEALING_POTION_BY_REGION[REGION_NAMES[region]], 1),)
    drawn = _draw_materials(region, enc.BOUGHT_MATERIALS, open_["seed"])
    return tuple(("material", item_id, quantity) for item_id, quantity in drawn)


def _draw_materials(region: str, quantity: int, seed: str) -> list[tuple[str, int]]:
    """Materiais básicos da Região; a mesma semente dá sempre os mesmos."""
    basics = supply_for(REGION_NAMES[region]).basics
    rng = random.Random(f"{seed}:materials")
    drawn = [rng.choice(basics) for _ in range(quantity)]
    return [(item_id, drawn.count(item_id)) for item_id in dict.fromkeys(drawn)]


def _touch(row: EncounterProgress) -> None:
    row.state_version += 1
    row.updated_at = datetime.now(UTC)


async def _row(session: AsyncSession, character_id: UUID) -> EncounterProgress | None:
    return await session.scalar(
        select(EncounterProgress)
        .where(EncounterProgress.character_id == character_id)
        .with_for_update()
    )


async def _begin_fight(session, character_id: UUID, fight: SceneFight) -> bool:
    """A luta da cena vai começar: encerra o Encontro, na mesma transação."""
    row = await _row(session, character_id)
    if row is None or not row.open or row.open.get("choice") is None:
        return False
    if row.open["seed"] != fight.ref:
        return False
    row.open = None
    _touch(row)
    return True


async def _won(_session, _character, _fight, _started_at) -> tuple[str, ...]:
    return ()  # o prêmio é o da luta normal


scene_fights.register("encounter", pending=_begin_fight, won=_won)


class EncounterService:
    def __init__(
        self,
        sessions: async_sessionmaker[AsyncSession],
        server_id: str,
        *,
        rng: random.Random | None = None,
    ):
        self.sessions = sessions
        self.server_id = server_id
        self._rng = rng or random.Random()

    async def _locked(self, session, actor: int):
        """Personagem travado, Região atual e Local; Região None fora de uma delas."""
        from asterion.application.road import region_key_of

        character = await session.scalar(
            select(Character)
            .where(Character.telegram_id == actor, Character.server_id == self.server_id)
            .with_for_update()
        )
        if character is None:
            raise EncounterError("no_character")
        world = await session.get(WorldState, character.id)
        location = world.location if world else ""
        region = region_key_of(location) if location else None
        return character, region if region in enc.REGIONS else None, location

    async def reopen(self, actor: int) -> EncounterView | None:
        """Desbravar: cena parada nesta Região, sem sortear nem gastar Vigor."""
        async with self.sessions.begin() as session:
            character, region, location = await self._locked(session, actor)
            row = await _row(session, character.id)
            if row is None or not row.open or enc.region_of(row.open["id"]) != region:
                return None
            if await has_foreground(session, character.id):
                return None
            return _view(character, row, location)

    async def search(self, actor: int) -> EncounterView | None:
        """Desbravar: tenta achar um Encontro. Achar é o resultado deste Desbravar."""
        async with self.sessions.begin() as session:
            character, region, location = await self._locked(session, actor)
            if region is None or character.delivery_blocked:
                return None
            if await has_foreground(session, character.id):
                return None
            row = await _row(session, character.id)
            if row is None:
                row = EncounterProgress(
                    character_id=character.id,
                    misses=0,
                    marks=[],
                    done=[],
                    recent={},
                    state_version=0,
                )
                session.add(row)
            if not enc.found(row.misses, self._rng.randrange(100)):
                row.misses += 1
                row.updated_at = datetime.now(UTC)
                return None
            data, truth = enc.pick(
                region, row.marks, row.done, row.recent.get(region, ()), self._rng
            )
            await reconcile_character_vigor(session, character)
            rested = spend_action_vigor(character)
            seed = uuid4().hex
            # Uma cena parada em outra Região fica para trás.
            row.open = {
                "id": data["id"],
                "truth": truth,
                "seed": seed,
                "penalized": not rested,
                "choice": None,
            }
            row.misses = 0
            row.recent = {
                **row.recent,
                region: enc.remember(row.recent.get(region, ()), data["id"]),
            }
            _touch(row)
            await record_contribution(session, character, "desbravar", f"desbravar:{seed}")
            await session.flush()
            return _view(character, row, location)

    async def choose(self, actor: int, version: int, index: int) -> EncounterView:
        async with self.sessions.begin() as session:
            character, region, location = await self._locked(session, actor)
            row = await _row(session, character.id)
            if row is None or not row.open or row.state_version != version:
                raise EncounterError("stale")
            open_ = dict(row.open)
            if open_.get("choice") is not None or index not in range(3):
                raise EncounterError("stale")
            if enc.region_of(open_["id"]) != region:
                raise EncounterError("far_away")
            if await has_foreground(session, character.id):
                raise EncounterError("busy")
            open_["choice"] = index
            result = _result(open_)
            gains = None
            if result["type"] != "fight":
                # Pode recusar a compra: nada foi gravado até aqui.
                gains = await self._apply(session, character, region, open_, result)
            data = enc.get(open_["id"])
            if enc.once_only(data) and data["id"] not in row.done:
                row.done = [*row.done, data["id"]]
            if (mark := result.get("mark")) and mark not in row.marks:
                row.marks = [*row.marks, mark]
            _touch(row)
            if gains is None:
                row.open = open_
                return _view(character, row, location)
            row.open = None
            return EncounterView(
                open_["id"], open_["truth"], row.state_version, location, index, gains=gains,
                seed=open_["seed"],
            )

    async def buy_elixir(self, actor: int, version: int) -> EncounterView:
        """Compra o Elixir da banca sem encerrar a cena: só um por mercador."""
        async with self.sessions.begin() as session:
            character, region, location = await self._locked(session, actor)
            row = await _row(session, character.id)
            if row is None or not row.open or row.state_version != version:
                raise EncounterError("stale")
            open_ = dict(row.open)
            elixir_id = _elixir(open_)
            if open_.get("choice") is not None or elixir_id is None:
                raise EncounterError("stale")
            if enc.region_of(open_["id"]) != region:
                raise EncounterError("far_away")
            gains = Gains()
            self._pay(character, gains, ELIXIRS[elixir_id].price)
            await self._item(
                session, character, gains, "consumable", elixir_id, 1, f"{open_['seed']}:elixir"
            )
            open_["elixir_sold"] = True
            row.open = open_
            _touch(row)
            await session.flush()
            return _view(character, row, location)

    async def fight(self, actor: int, version: int) -> SceneFight:
        """A luta que esta tela promete; quem a encerra é ``_begin_fight``."""
        async with self.sessions.begin() as session:
            character, region, _ = await self._locked(session, actor)
            row = await _row(session, character.id)
            if (
                row is None
                or not row.open
                or row.state_version != version
                or row.open.get("choice") is None
            ):
                raise EncounterError("stale")
            if enc.region_of(row.open["id"]) != region:
                raise EncounterError("far_away")
            return SceneFight("encounter", row.open["seed"])

    async def _apply(self, session, character, region: str, open_: dict, result: dict) -> Gains:
        gains = Gains()
        kind, seed = result["type"], open_["seed"]
        level = enc.reward_level(region, character.level)
        penalized = bool(open_["penalized"])
        event = RewardEvent(character_id=character.id, source_id=f"encounter:{seed}")
        if kind == "buy_mystery":
            self._pay(character, gains, _prices(open_, character)[1])
            # Caixa paga não perde valor por falta de Vigor.
            kind, penalized = result["mystery"], False
        elif kind in {"buy_potion", "buy_materials"}:
            self._pay(character, gains, _prices(open_, character)[0])
            for goods in _goods(open_):
                await self._item(session, character, gains, *goods, seed)
        if kind == "toll":
            gains.toll = enc.toll(level, character.crowns)
            character.crowns -= gains.toll
        elif kind == "hurt":
            gains.hurt = enc.hurt(int(character.hp), int(character.max_hp))
            character.hp -= gains.hurt
        elif kind in enc.OUTCOMES:
            outcome = enc.OUTCOMES[kind]
            gains.xp = vigor_xp(enc.xp_for(kind, level), penalized)
            gains.crowns = vigor_scaled(enc.crowns_for(kind, level), penalized)
            character.crowns += gains.crowns
            quantity = sum(
                vigor_keep_drop(seed, f"material:{index}", penalized)
                for index in range(outcome.materials)
            )
            await self._materials(session, character, gains, region, quantity, seed)
            if random.Random(f"{seed}:equipment").randrange(
                100
            ) < outcome.equipment and vigor_keep_drop(seed, "equipment", penalized):
                await self._equipment(session, character, gains, region, seed)
            if kind == "codex":
                gains.codex = await self._codex(session, character.id, result["fragment"])
        session.add(event)
        await session.flush()
        components = [
            ("xp", None, gains.xp),
            ("crowns", None, gains.crowns),
            *gains.items,
        ]
        if gains.equipment:
            components.append(("equipment", None, 1))
        for name, item_id, quantity in components:
            if quantity:
                session.add(
                    RewardComponent(
                        reward_event_id=event.id,
                        kind=name,
                        item_id=item_id,
                        quantity=quantity,
                        payload=(
                            {"item_name": gains.equipment[0], "rarity": gains.equipment[1]}
                            if name == "equipment"
                            else {}
                        ),
                    )
                )
        if gains.xp:
            before = character.level
            character.xp += gains.xp
            await consolidate_character_level(session, character)
            gains.level = character.level if character.level > before else None
        return gains

    @staticmethod
    def _pay(character, gains: Gains, price: int) -> None:
        if character.crowns < price:
            raise EncounterError("crowns")
        character.crowns -= price
        gains.paid = price

    @staticmethod
    async def _item(session, character, gains, kind, item_id, quantity, seed) -> None:
        snapshot = (
            {"material_id": item_id, "bound": False}
            if kind == "material"
            else {"consumable_id": item_id}
        )
        await return_to_owner(
            session, character, kind, snapshot, quantity, f"encounter:{seed}:{item_id}"
        )
        gains.items.append((kind, item_id, quantity))

    async def _materials(self, session, character, gains, region, quantity, seed) -> None:
        for item_id, amount in _draw_materials(region, quantity, seed):
            await self._item(session, character, gains, "material", item_id, amount, seed)

    @staticmethod
    async def _equipment(session, character, gains, region, seed) -> None:
        source_key = f"encounter:{seed}:equipment"
        item_id, payload = equipment_instance_payload(
            materialize_equipment(
                source_key,
                equipment_rarity(source_key, "common"),
                enc.item_level(region, character.level),
                region_key=region,
            ),
            instance_id=uuid5(NAMESPACE_URL, source_key),
        )
        fields = ("item_name", "rarity", "slot", "item_level", "bound")
        await return_to_owner(
            session,
            character,
            "equipment",
            {
                "id": str(item_id),
                "source_key": source_key,
                **{name: payload[name] for name in fields},
                "payload": payload,
            },
            1,
            source_key,
        )
        gains.equipment = (payload["item_name"], payload["rarity"])

    @staticmethod
    async def _codex(session, character_id: UUID, fragment: str) -> bool:
        """Grava o trecho; False se o jogador já o tinha."""
        entry = enc.CODEX_ENTRY[fragment]
        if await session.scalar(
            select(CodexFragment.id).where(
                CodexFragment.character_id == character_id,
                CodexFragment.fragment_id == fragment,
            )
        ):
            return False
        if not await session.scalar(
            select(CodexEntry.id).where(
                CodexEntry.character_id == character_id, CodexEntry.entry_id == entry
            )
        ):
            session.add(CodexEntry(character_id=character_id, entry_id=entry))
        session.add(
            CodexFragment(character_id=character_id, entry_id=entry, fragment_id=fragment)
        )
        await session.flush()
        return True
