"""O capítulo da Crônica como missão: aceite, procura, escolha, leituras, luta e entrega.

Os textos vêm de ``chronicle_scenes.json``, gerado por ``scripts/build_chronicle_scenes.py``.
O andamento fica nas mesmas marcas de objetivo da Crônica, mais o aceite e a escolha.
"""

from __future__ import annotations

import json
from collections.abc import Collection
from enum import StrEnum
from functools import cache
from importlib import resources

CHOICE_COUNT = 3


class Step(StrEnum):
    OFFER = "offer"
    SEARCH = "search"
    CHOOSE = "choose"
    EXAMINE = "examine"
    FIGHT = "fight"
    DELIVER = "deliver"
    DONE = "done"


@cache
def scenes() -> dict[int, dict]:
    path = resources.files("asterion.domain").joinpath("chronicle_scenes.json")
    return {int(key): value for key, value in json.loads(path.read_text("utf-8")).items()}


def accept_id(chapter: int) -> str:
    return f"cap_{chapter:02d}_aceite"


def choice_id(chapter: int, index: int) -> str:
    return f"cap_{chapter:02d}_escolha_{index}"


def choice_of(chapter: int, done: Collection[str]) -> int | None:
    return next((i for i in range(CHOICE_COUNT) if choice_id(chapter, i) in done), None)


def step_of(
    chapter: int,
    done: Collection[str],
    *,
    discovery: str,
    readings: str | None,
    fight: str,
    delivery: str,
) -> Step:
    """A etapa pendente. Os quatro ids são os objetivos do capítulo."""
    if delivery in done:
        return Step.DONE
    if fight in done:
        return Step.DELIVER
    if accept_id(chapter) not in done:
        return Step.OFFER
    if discovery not in done:
        return Step.SEARCH
    if choice_of(chapter, done) is None:
        return Step.CHOOSE
    if readings is not None and readings not in done:
        return Step.EXAMINE
    return Step.FIGHT
