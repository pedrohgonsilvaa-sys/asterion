"""O que um Desbravar solo pode entregar antes do sorteio normal.

Ponto de extensão da ordem do documento de regras §1. ``world_router(finds=[...])`` recebe a
lista, montada em ``runtime.py`` nesta ordem: Secundária, contrato Narrativo, Busca.
Primeiro todos os ``reopen`` (cena já aberta, sem sortear nem gastar Vigor), depois todos os
``roll``. O primeiro que devolve uma tela encerra o Desbravar; os de baixo não são sorteados.
Cada ``roll`` cuida do próprio contador de garantia e gasta o Vigor quando entrega.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from asterion.application.side_missions import SideMissionService
from asterion.bot.creation_ui import Screen
from asterion.bot.side_ui import render_side


class DesbravarFind(Protocol):
    async def reopen(self, actor: int) -> Screen | None: ...

    async def roll(self, actor: int) -> Screen | None: ...


async def find_before_explore(finds: Sequence[DesbravarFind], actor: int) -> Screen | None:
    for source in finds:
        if (screen := await source.reopen(actor)) is not None:
            return screen
    for source in finds:
        if (screen := await source.roll(actor)) is not None:
            return screen
    return None


class SideFind:
    def __init__(self, service: SideMissionService):
        self.service = service

    async def reopen(self, actor: int) -> Screen | None:
        view = await self.service.reopen(actor)
        return None if view is None else render_side(view)

    async def roll(self, actor: int) -> Screen | None:
        view = await self.service.search(actor)
        return None if view is None else render_side(view)
