"""Luta de cena: a luta normal do Desbravar que pertence a uma missão ou contrato.

Ponto de extensão. Quem tem cena com luta (história principal, Secundária, e depois o
contrato Narrativo) registra um dono uma vez, na importação do seu módulo::

    scene_fights.register("contract", pending=..., won=...)

- ``pending(session, character_id, fight) -> bool``: o jogador está mesmo diante desta
  luta? Falso para clique antigo, abandono ou expiração.
- ``won(session, character, fight, started_at) -> linhas``: vitória, na mesma transação da
  luta. Tem de ser idempotente; as linhas devolvidas entram no recibo da vitória.
  ``started_at`` é o começo da luta, para quem tem validade (contratos, 06h).

A luta é aberta com ``RoadService.explore(actor, scene=SceneFight(...))``: sem descoberta,
Passagem, PvPvE ou evento, e o Rastro nunca traz Elite. Derrota e fuga não chamam nada, e a
cena continua pendente. O módulo do dono precisa ser importado por quem roda o
``RoadService`` (``road.py`` já importa ``contracts``, ``story`` e ``side_missions``).
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from asterion.application import story


@dataclass(frozen=True, slots=True)
class SceneFight:
    owner: str  # "story", "side", "contract" ou "encounter"
    ref: str  # o que o dono precisa para reconhecer a cena
    act: int = 1  # só a história principal
    creature_id: str | None = None  # inimigo fixo; None = o sorteio normal da Região


@dataclass(frozen=True, slots=True)
class SceneOwner:
    pending: Callable[[AsyncSession, UUID, SceneFight], Awaitable[bool]]
    won: Callable[..., Awaitable[tuple[str, ...]]]


_owners: dict[str, SceneOwner] = {}


def register(name: str, *, pending, won) -> None:
    _owners[name] = SceneOwner(pending, won)


async def pending(session: AsyncSession, character_id: UUID, fight: SceneFight) -> bool:
    return await _owners[fight.owner].pending(session, character_id, fight)


async def won(session: AsyncSession, character, fight: SceneFight, started_at) -> tuple[str, ...]:
    return await _owners[fight.owner].won(session, character, fight, started_at)


def to_progress(fight: SceneFight) -> dict:
    """Como a tentativa de Desbravar guarda de quem é a luta."""
    if fight.owner == "story":  # formato já gravado em tentativas da história
        return {"story_screen": fight.ref, "story_act": fight.act}
    return {"scene": {"owner": fight.owner, "ref": fight.ref}}


def from_progress(progress: dict) -> SceneFight | None:
    if screen := progress.get("story_screen"):
        return SceneFight("story", screen, act=progress.get("story_act", 1))
    if scene := progress.get("scene"):
        return SceneFight(scene["owner"], scene["ref"])
    return None


async def _story_pending(session, character_id, fight):
    return await story.fight_screen(session, character_id, fight.ref, fight.act)


async def _story_won(session, character, fight, _started_at):
    await story.advance_after_fight(session, character.id, fight.ref, fight.act)
    return ()


register("story", pending=_story_pending, won=_story_won)
