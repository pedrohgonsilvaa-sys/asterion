"""Encontros do Desbravar: catálogo, sorteio e números. Regras puras, sem banco.

Documento: ``docs/specs/ASTERION_ENCONTROS_DESBRAVAR_v1.0.0.md``. Um arquivo JSON por Região,
conferido por ``scripts/check_encounters.py``.
"""

from __future__ import annotations

import json
import random
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from decimal import Decimal
from functools import cache
from importlib.resources import files

from asterion.domain.economy import ceil_crowns
from asterion.domain.leveling import level_xp
from asterion.domain.rounding import ceil_int

REGIONS = ("tdo", "vde", "nareth", "varzeas", "altos", "confins")
REGION_LEVELS = {key: (10 * index + 1, 10 * index + 10) for index, key in enumerate(REGIONS)}

SEARCH_PERCENT = 15
GUARANTEED_AT = 10  # o 10º Desbravar seguido sem Encontro sempre acha um
RECENT_LIMIT = 8  # um Encontro que repete não volta enquanto estiver entre os últimos vistos
KIND_WEIGHTS = {
    "viajante": 35,
    "tesouro": 20,
    "perigo": 15,
    "memoria": 15,
    "mercador": 10,
    "raro": 5,
}


@dataclass(frozen=True, slots=True)
class Outcome:
    xp: str = "0"  # fração do XP do nível
    crowns: str = "0"  # fração de C(n)
    materials: int = 0
    equipment: int = 0  # chance, em %


OUTCOMES = {
    "calm": Outcome(xp="0.02"),
    "small": Outcome("0.03", "0.25", 1),
    "medium": Outcome("0.04", "0.40", 2, 5),
    "great": Outcome("0.06", "0.75", 3, 15),
    "codex": Outcome(xp="0.04"),
}
TOLL_FACTOR = "0.25"
MYSTERY_FACTOR = "0.40"
HURT_FRACTION = Decimal("0.10")
BOUGHT_MATERIALS = 2

# Registro do Códice em que cada trecho aparece.
CODEX_ENTRY = {
    "codex.fragment.ruinas.peregrinos_passaram": "codex.mystery.peregrinos_do_ocaso",
    "codex.fragment.ruinas.simbolo_recorrente": "codex.location.ruinas_do_vigia",
    "codex.fragment.vigia.rotinas_que_permanecem": "codex.location.ruinas_do_vigia",
    "codex.fragment.vales.routes.s7_marker_shift": "codex.route.rotas_dos_vales",
    "codex.fragment.mata.rotas_adaptadas": "codex.route.rotas_dos_vales",
    "codex.fragment.mata.raizes_sob_a_pedra": "codex.route.rotas_dos_vales",
    "codex.fragment.nareth.p13.routes_initial": "codex.route.rotas_de_nareth",
    "codex.fragment.nareth.canais.entry": "codex.route.rotas_de_nareth",
    "codex.fragment.nareth.observatory.entry": "codex.route.rotas_de_nareth",
    "codex.fragment.varzeas.p19.rotas_initial": "codex.route.rotas_das_varzeas",
    "codex.fragment.varzeas.figure.sera_morn": "codex.route.rotas_das_varzeas",
    "codex.fragment.varzeas.p20.pulso_sob_a_lama": "codex.route.rotas_das_varzeas",
    "codex.altos.turno_sem_fim": "codex.route.caminhos_dos_altos",
    "codex.fragment.altos.cartas_emergencia.civil": "codex.route.caminhos_dos_altos",
    "codex.fragment.altos.cartas_emergencia.trabalhadores": "codex.route.caminhos_dos_altos",
    "codex.confins.regiao": "codex.route.caminhos_dos_confins",
    "codex.confins.pegadas_incompativeis": "codex.route.caminhos_dos_confins",
    "mission.confins.s32.casa_presente_ausente": "codex.route.caminhos_dos_confins",
}


class EncounterError(Exception):
    """Ação recusada. O texto é o código do motivo."""


@cache
def of_region(region: str) -> tuple[dict, ...]:
    raw = files(__package__).joinpath(f"{region}.json").read_text(encoding="utf-8")
    return tuple(json.loads(raw))


@cache
def _by_id() -> dict[str, dict]:
    return {row["id"]: row for region in REGIONS for row in of_region(region)}


def get(encounter_id: str) -> dict:
    try:
        return _by_id()[encounter_id]
    except KeyError:
        raise EncounterError("stale") from None


def region_of(encounter_id: str) -> str:
    return encounter_id.split(".", 1)[0]


def once_only(row: dict) -> bool:
    """Memória, raro e reencontro acontecem uma vez por personagem."""
    return row["kind"] in {"memoria", "raro"} or "requires" in row


def found(misses: int, roll: int) -> bool:
    """``roll`` de 0 a 99; ``misses`` são os Desbravar seguidos sem Encontro."""
    return misses >= GUARANTEED_AT - 1 or roll < SEARCH_PERCENT


def pick(
    region: str,
    marks: Collection[str],
    done: Collection[str],
    recent: Sequence[str],
    rng: random.Random,
) -> tuple[dict, int]:
    """Sorteia o tipo pelo peso, o Encontro e qual das verdades vale agora."""
    available: dict[str, list[dict]] = {}
    for row in of_region(region):
        if row["id"] in (done if once_only(row) else recent):
            continue
        if not set(row.get("requires", ())) <= set(marks):
            continue
        available.setdefault(row["kind"], []).append(row)
    kinds = list(available)
    kind = rng.choices(kinds, [KIND_WEIGHTS[item] for item in kinds])[0]
    row = rng.choice(available[kind])
    return row, rng.randrange(len(row["truths"]))


def remember(recent: Sequence[str], encounter_id: str) -> list[str]:
    return [*(item for item in recent if item != encounter_id), encounter_id][-RECENT_LIMIT:]


def reward_level(region: str, level: int) -> int:
    """Nível que mede o prêmio: o do personagem, sem passar da faixa da Região."""
    return min(level, REGION_LEVELS[region][1])


def item_level(region: str, level: int) -> int:
    low, high = REGION_LEVELS[region]
    return min(max(level, low), high)


def xp_for(outcome: str, level: int) -> int:
    # No nível 60 não existe próximo nível: vale o último custo.
    return ceil_int(Decimal(OUTCOMES[outcome].xp) * level_xp(min(level, 59)))


def crowns_for(outcome: str, level: int) -> int:
    factor = Decimal(OUTCOMES[outcome].crowns)
    return ceil_crowns(factor, level) if factor else 0


def toll(level: int, crowns: int) -> int:
    return min(ceil_crowns(Decimal(TOLL_FACTOR), level), max(crowns, 0))


def mystery_price(level: int) -> int:
    return ceil_crowns(Decimal(MYSTERY_FACTOR), level)


def hurt(hp: int, max_hp: int) -> int:
    """HP perdido: 10% do máximo, sem nunca derrubar."""
    return max(0, min(ceil_int(HURT_FRACTION * max_hp), hp - 1))
