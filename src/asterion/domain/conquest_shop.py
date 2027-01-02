"""Lojas da Guilda (Insígnias) e da Arena (Marcas): regras puras.

Modelo aprovado pelo autor em 2026-12-23 (docs/specs/ASTERION_ITENS_POR_ORIGEM_v0.2.0.md §4).
Números aprovados pelo autor em 2026-12-23: conjunto completo (240 moedas) em cerca de 8
semanas por loja. Se ``NUMBERS`` tiver um valor vazio, a loja daquele lado fica fechada: o
botão não aparece, nenhuma moeda é paga e nada pode ser comprado.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

from asterion.domain.chronicle import daily_cycle
from asterion.domain.consumables import CONSUMABLE_CATALOG
from asterion.domain.content_sets import SET_PIECE_CHANCE
from asterion.domain.elixirs import ELIXIRS
from asterion.domain.region_passage import REGION_NAMES
from asterion.domain.regional_equipment import CONTENT_TEMPLATES
from asterion.domain.weapon_metadata import weapon_definition

GUILD = "guild"
ARENA = "arena"
SHOPS = (GUILD, ARENA)
SET_BY_SHOP = {GUILD: "estandarte", ARENA: "vigilia"}
EQUIPMENT_RARITY = "Épico"


@dataclass(frozen=True, slots=True)
class ConquestNumbers:
    """Os números das duas lojas. Vazio = loja fechada."""

    # Guilda
    crowns_per_insignia: int | None = None
    battle_insignias: Mapping[str, int] = field(default_factory=dict)  # win, draw, loss
    guild_weekly_cap: int | None = None
    # Arena
    match_marks: Mapping[str, int] = field(default_factory=dict)  # win, draw, loss
    arena_daily_paid_matches: int | None = None
    season_marks: Mapping[str, int] = field(default_factory=dict)  # elo -> Marcas
    # Preços por loja: posição do equipamento e família do consumível
    equipment_prices: Mapping[str, Mapping[str, int]] = field(default_factory=dict)
    consumable_prices: Mapping[str, Mapping[str, int]] = field(default_factory=dict)
    equipment_weekly_limit: Mapping[str, int] = field(default_factory=dict)
    # Ruptura do Véu: chance (%) de 1 peça Épica do conjunto do Véu por participante elegível;
    # no mesmo sorteio pode sair a Receita de uma peça (content_sets).
    veu_equipment_chance: int | None = None


# 20 moedas por ponto de custo da peça (SLOT_ECONOMY_SW das receitas): 12 pontos = 240.
_EQUIPMENT_PRICES = {
    "Principal": 40,
    "2H": 60,
    "Secundária": 20,
    "Cabeça": 20,
    "Torso": 40,
    "Mãos": 20,
    "Pés": 20,
    "Acessório": 40,
    "Artefato": 40,
}
# 1 moeda ~ 10 Coroas, sobre o custo de fabricar no meio do jogo.
_CONSUMABLE_PRICES = {
    "healing": 2,
    "purification": 2,
    "antidote": 2,
    "protection": 3,
    "dispeller": 4,
    "warding": 5,
    "vigor": 8,
}

NUMBERS = ConquestNumbers(
    crowns_per_insignia=10,
    battle_insignias={"win": 10, "draw": 7, "loss": 5},
    guild_weekly_cap=30,
    match_marks={"win": 3, "draw": 2, "loss": 1},
    arena_daily_paid_matches=3,
    season_marks={
        "Brasa III": 10,
        "Brasa II": 12,
        "Brasa I": 14,
        "Chama III": 16,
        "Chama II": 18,
        "Chama I": 20,
        "Forjado III": 24,
        "Forjado II": 27,
        "Forjado I": 30,
        "Ascendente III": 34,
        "Ascendente II": 38,
        "Ascendente I": 42,
        "Arauto III": 46,
        "Arauto II": 50,
        "Arauto I": 54,
        "Regente": 60,
    },
    equipment_prices={GUILD: _EQUIPMENT_PRICES, ARENA: _EQUIPMENT_PRICES},
    consumable_prices={GUILD: _CONSUMABLE_PRICES, ARENA: _CONSUMABLE_PRICES},
    equipment_weekly_limit={GUILD: 2, ARENA: 2},
    veu_equipment_chance=SET_PIECE_CHANCE,
)

# Contra elo combinado: o prêmio da temporada pede partidas com adversários diferentes.
SEASON_MIN_OPPONENTS = 5


def shop_open(shop: str) -> bool:
    numbers = NUMBERS
    if not numbers.equipment_prices.get(shop) or not numbers.equipment_weekly_limit.get(shop):
        return False
    if shop == GUILD:
        return bool(
            numbers.crowns_per_insignia and numbers.battle_insignias and numbers.guild_weekly_cap
        )
    return bool(numbers.match_marks and numbers.arena_daily_paid_matches and numbers.season_marks)


@dataclass(frozen=True, slots=True)
class Offer:
    key: str
    kind: str  # "equipment" ou "consumable"
    name: str
    slot: str
    price: int
    category: str


CATEGORIES = ("armas", "armaduras", "joias", "consumiveis")


def _equipment_slot(template) -> str:
    weapon = weapon_definition(getattr(template, "weapon_type_id", None))
    return weapon.persisted_item_slot if weapon is not None else template.slot


def _category(slot: str) -> str:
    if slot in {"Principal", "2H", "Secundária"}:
        return "armas"
    return "joias" if slot in {"Acessório", "Artefato"} else "armaduras"


def offers(shop: str, region_grade: int) -> tuple[Offer, ...]:
    """O que a loja vende. O consumível é o da Região do Grau do personagem."""
    prices = NUMBERS.equipment_prices.get(shop, {})
    rows = []
    for template in CONTENT_TEMPLATES[SET_BY_SHOP[shop]]:
        slot = _equipment_slot(template)
        if slot in prices:
            rows.append(
                Offer(
                    template.template_id, "equipment", template.display_name, slot,
                    prices[slot], _category(slot),
                )
            )
    region = tuple(REGION_NAMES.values())[region_grade - 1]
    consumables = NUMBERS.consumable_prices.get(shop, {})
    rows.extend(
        Offer(item.id, "consumable", item.name, "", consumables[item.family.value], "consumiveis")
        for item in CONSUMABLE_CATALOG.values()
        if item.region == region and item.family.value in consumables
    )
    # Elixires: todos os Graus, nas duas lojas (autor, 2027-01-01).
    rows.extend(
        Offer(item.id, "consumable", item.name, "", item.coins, "consumiveis")
        for item in ELIXIRS.values()
    )
    return tuple(rows)


def contribution_insignias(before: int, applied: int) -> int:
    """Insígnias de uma doação, contando o troco das anteriores: doar aos poucos ou de uma
    vez rende o mesmo."""
    rate = NUMBERS.crowns_per_insignia
    if not rate or applied <= 0:
        return 0
    return (before + applied) // rate - before // rate


def battle_insignias(result: str, *, trio: bool = False, previous: str | None = None) -> int:
    """Insígnias de uma Batalha de Guilda pelo resultado do lado.

    No Trio cada Guilda luta duas vezes e cada luta vale metade. ``previous`` é o resultado da
    primeira: a soma das duas é a metade do total, com a sobra arredondada para cima uma vez só.
    """
    value = NUMBERS.battle_insignias.get(result, 0)
    if not trio:
        return value
    earlier = NUMBERS.battle_insignias.get(previous, 0) if previous else 0
    return (earlier + value + 1) // 2 - (earlier + 1) // 2


def day_start(now: datetime) -> datetime:
    """Começo do dia do jogo (06:00 de Brasília)."""
    return datetime.combine(daily_cycle(now), datetime.min.time(), UTC) + timedelta(hours=9)


def week_start(now: datetime) -> datetime:
    """Começo da semana do jogo: segunda-feira, 06:00 de Brasília."""
    start = day_start(now)
    return start - timedelta(days=daily_cycle(now).weekday())
