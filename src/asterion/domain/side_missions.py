"""Missões Secundárias: 3 por Região, feitas uma vez (regras puras).

Fontes: ``docs/specs/ASTERION_SECUNDARIAS_E_CONTRATOS_*_2026-12-27.md`` (briefing, regras,
números) e ``ASTERION_SECUNDARIAS_R*_TELAS_PROPOSTA_2026-12-27.md`` (textos). O catálogo
``side_missions.json`` é gerado por ``scripts/build_story_catalog.py``.

O progresso é um nó em texto: ``offer`` (nunca aceita), ``find:<cena>``, ``screen:<cena>``,
``answer:<cena>``, ``report`` e ``done``, com ``<cena>`` 1 ou 2. A resposta aberta sai das
marcas gravadas em ``choices`` (uma por cena respondida).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from decimal import Decimal
from functools import cache
from importlib import resources

from asterion.domain import story
from asterion.domain.consumables import (
    CONSUMABLE_CATALOG,
    HEALING_POTION_BY_REGION,
    ConsumableDefinition,
)
from asterion.domain.economy import ceil_crowns
from asterion.domain.leveling import level_xp
from asterion.domain.rounding import ceil_int

# Mesma regra de chance da história principal (documento de números §5.1).
FIND_PERCENT = story.FIND_PERCENT
FIND_GUARANTEED_AT = story.FIND_GUARANTEED_AT
REWARD_XP = Decimal("0.25")
REWARD_CROWNS = Decimal("0.5")
_REWARD_LEVEL_OFFSET = {1: 1, 2: 7, 3: 10}
# Decisão do autor: nesta missão a luta é sempre contra um Portador Rubro normal.
FORCED_CREATURE = {"S4.2": "portador_rubro"}


class SideError(ValueError):
    """A ação não vale para o estado atual."""


@dataclass(frozen=True, slots=True)
class SideState:
    mission: str
    node: str = "offer"
    choices: tuple[str, ...] = ()
    misses: int = 0
    abandoned: bool = False

    @property
    def kind(self) -> str:
        return self.node.partition(":")[0]

    @property
    def step(self) -> int:
        return int(self.node.partition(":")[2] or 0)

    @property
    def active(self) -> bool:
        """Ocupa a vaga da Região e pode ser sorteada."""
        return not self.abandoned and self.node not in {"offer", "done"}


@cache
def catalog() -> dict[str, dict]:
    path = resources.files("asterion.domain") / "side_missions.json"
    return json.loads(path.read_text(encoding="utf-8"))


def region_number(mission: str) -> int:
    return int(mission[1])


def order(mission: str) -> int:
    return int(mission[3])


def region_key(mission: str) -> str:
    return story.ACTS[region_number(mission)].region


def missions_of(region: str) -> tuple[str, ...]:
    return tuple(key for key in catalog() if region_key(key) == region)


def title(mission: str) -> str:
    data = catalog()[mission]
    return f"{data['emoji']} {data['name']}"


def unlocked(mission: str, main: story.StoryState) -> bool:
    """As missões 1 e 2 são abertas; a 3 pede o ato da Região concluído.

    Concluído: ato atual maior, ou o mesmo ato em ``meet`` ou ``done``. Nos Confins isso
    só acontece depois do epílogo.
    """
    if order(mission) < 3:
        return True
    act = region_number(mission)
    return main.act > act or (main.act == act and main.kind in {"meet", "done"})


def rewards(mission: str) -> tuple[int, int]:
    """(XP, Coroas), pagos uma única vez."""
    level = 10 * (region_number(mission) - 1) + _REWARD_LEVEL_OFFSET[order(mission)]
    return ceil_int(REWARD_XP * level_xp(level)), ceil_crowns(REWARD_CROWNS, level)


def potion(mission: str) -> ConsumableDefinition:
    """Poção de Cura da Região da missão."""
    region = story.ACTS[region_number(mission)].region_label
    return CONSUMABLE_CATALOG[HEALING_POTION_BY_REGION[region]]


def _scene(state: SideState) -> str:
    """Número da tela da cena no documento: a 1ª é a -2, a 2ª é a -3."""
    return str(state.step + 1)


def options(state: SideState) -> tuple[dict, ...]:
    if state.kind != "screen":
        return ()
    return tuple(catalog()[state.mission]["scenes"][_scene(state)])


def chosen(state: SideState) -> dict:
    """A escolha da resposta aberta."""
    mark = state.choices[state.step - 1]
    scene = catalog()[state.mission]["scenes"][_scene(state)]
    return next(option for option in scene if option["mark"] == mark)


def screen_id(state: SideState) -> str:
    """Tela aberta numa cena ou resposta."""
    if state.kind == "screen":
        return _scene(state)
    if state.kind == "answer":
        return chosen(state)["screen"]
    raise SideError("no_scene")


def needs_fight(state: SideState) -> bool:
    return state.kind == "answer" and chosen(state)["fight"]


def accept(state: SideState) -> SideState:
    """Aceita; quem abandonou retoma do mesmo ponto."""
    if state.abandoned:
        return replace(state, abandoned=False)
    if state.node != "offer":
        raise SideError("not_offered")
    return replace(state, node="find:1")


def abandon(state: SideState) -> SideState:
    if not state.active:
        raise SideError("nothing_to_abandon")
    return replace(state, abandoned=True)


def search(state: SideState, roll: int) -> SideState:
    """Um Desbravar na Região. ``roll`` vai de 0 a 99."""
    if state.kind != "find" or state.abandoned:
        raise SideError("not_searching")
    if roll < FIND_PERCENT or state.misses + 1 >= FIND_GUARANTEED_AT:
        return replace(state, node=f"screen:{state.step}", misses=0)
    return replace(state, misses=state.misses + 1)


def choose(state: SideState, index: int) -> SideState:
    scene = options(state)
    if state.abandoned or not 0 <= index < len(scene):
        raise SideError("invalid_option")
    return replace(
        state,
        node=f"answer:{state.step}",
        choices=(*state.choices[: state.step - 1], scene[index]["mark"]),
    )


def proceed(state: SideState, *, fight_won: bool = False) -> SideState:
    """Sai de uma resposta. Resposta com luta só sai com a vitória."""
    if state.kind != "answer" or state.abandoned:
        raise SideError("nothing_to_continue")
    if needs_fight(state) and not fight_won:
        raise SideError("fight_pending")
    # A segunda cena vem logo depois da primeira, como na história principal (telas aprovadas).
    if str(state.step + 2) in catalog()[state.mission]["scenes"]:
        return replace(state, node=f"screen:{state.step + 1}")
    return replace(state, node="report")


def deliver(state: SideState) -> SideState:
    if state.kind != "report" or state.abandoned:
        raise SideError("nothing_to_deliver")
    return replace(state, node="done")


def delivery_screen(state: SideState) -> str:
    """Versão da entrega que vale para as escolhas do jogador."""
    return next(
        (
            version["screen"]
            for version in catalog()[state.mission]["deliveries"]
            if set(state.choices).intersection(version["marks"])
        ),
        "4",
    )
