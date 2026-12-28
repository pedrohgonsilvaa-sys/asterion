"""Valores de jogo dos Contratos Regionais: Caça diária e os tipos novos.

Fonte: docs/specs/ASTERION_CONTRATOS_CRIATURAS_PROPOSTA_2026-12-23.md (aprovada pelo autor
em 2026-12-23), sobre a direção de docs/specs/ASTERION_CONTRATOS_CACA_DIARIA_PROPOSTA_2026-12-09.md.
Este e o UNICO arquivo com numeros do sistema de Contratos.

Regras:
- o quadro do dia mostra até BOARD_OFFERS contratos da região, de criaturas que o nível alcança;
- o personagem aceita no máximo DAILY_ACCEPT_LIMIT contratos por dia, no total;
- não há nível mínimo: todo Quadro abre para todos (autor, 2026-12-24);
- cada contrato pede uma criatura específica: 3 comuns ou 2 incomuns;
- Rastro: com contrato ativo, TRACK_PERCENT% das lutas do Desbravar trazem a criatura dele;
- o dia de jogo vira às 06h no fuso de Sao Paulo (mesma regra de consumíveis);
- recompensa só XP e Coroas, paga na conclusão.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal
from zoneinfo import ZoneInfo

from asterion.domain.economy import crowns_per_level
from asterion.domain.leveling import level_xp

STATUS = "APROVADO"

# --- limites -----------------------------------------------------------------
DAILY_ACCEPT_LIMIT = 3  # total por personagem por dia, independente de região
BOARD_OFFERS = 6  # contratos no quadro por região e por dia
MAX_BUTTONS = 9

# --- dia de jogo: 06h em America/Sao_Paulo (application/consumables.py) ------
DAY_ZONE = ZoneInfo("America/Sao_Paulo")
DAY_CUTOFF = time(6, 0)

# --- tipos, alvo e Rastro -------------------------------------------------------
# Quatro tipos novos (aprovados em 2026-12-27): docs/specs/
# ASTERION_SECUNDARIAS_E_CONTRATOS_BRIEFING_2026-12-27.md (seções 4 e 5) e
# ..._NUMEROS_PROPOSTA_2026-12-27.md (tabelas 2.1 e 2.3).
CACA = "CACA"
PAIR = "CACA_DUPLA"
FREE = "CACA_REGIAO"
SEARCH = "BUSCA"
ELITE = "CACA_ELITE"
STORY = "NARRATIVO"
NEW_TYPES = (PAIR, FREE, SEARCH, ELITE, STORY)
ACTIVE_TYPES = (CACA, *NEW_TYPES)
# Aceites por dia de jogo somando as Regiões; os demais só têm o limite geral.
DAILY_TYPE_LIMIT = {ELITE: 1, FREE: 1}
PAIR_TARGET_EACH = 2
TARGET_BY_TYPE = {PAIR: 4, FREE: 8, SEARCH: 1, ELITE: 1, STORY: 1}
SEARCH_PERCENT = 10
SEARCH_GUARANTEE = 18  # no 18º Desbravar o achado sai com certeza
STORY_PERCENT = 12
STORY_GUARANTEE = 15
ELITE_TRACK_PERCENT = 20
ELITE_GUARANTEE_AFTER = 12  # depois de 12 Desbravares a próxima luta é a Elite
MINE_PAGE_SIZE = 5
TARGET_BY_CATEGORY = {"common": 3, "uncommon": 2}
TRACK_PERCENT = 50
ABANDON_ECONOMIC_PENALTY = 0
ESCORT_ACTIVE_CONTRACTS = 0

# --- regiões e níveis de referência da recompensa -----------------------
REGION_CODES = ("R1", "R2", "R3", "R4", "R5", "R6")
REGION_NAMES = {
    "R1": "Terras do Ocaso",
    "R2": "Vales dos Enforcados",
    "R3": "Planícies de Nareth",
    "R4": "Várzeas Carmesins",
    "R5": "Altos Cinéreos",
    "R6": "Confins do Véu",
}
LEVEL_BAND = {
    "R1": (1, 10),
    "R2": (11, 20),
    "R3": (21, 30),
    "R4": (31, 40),
    "R5": (41, 50),
    "R6": (51, 60),
}

# --- recompensa por contrato: opção C, "evolução" (aprovada em 2026-12-23) -----
# XP: 8% do XP para subir de nível, nunca menos que 3 lutas de XP (23, medido no Nv.5).
# Coroas: 5 lutas do Desbravar (5 × 0,15 × C(n)). O nível conta só até o máximo da região.
REWARD_XP_FACTOR = Decimal("0.08")
REWARD_XP_FLOOR = 23
REWARD_CROWNS_FACTOR = Decimal("0.75")
# Por tipo: (fração de XP(n), múltiplo de C(n)). O piso de XP segue a proporção 23 × fração ÷ 8%.
REWARD_FACTORS = {
    CACA: (REWARD_XP_FACTOR, REWARD_CROWNS_FACTOR),
    PAIR: (Decimal("0.10"), Decimal("0.95")),
    FREE: (Decimal("0.08"), Decimal("0.75")),
    SEARCH: (Decimal("0.09"), Decimal("0.85")),
    ELITE: (Decimal("0.09"), Decimal("0.90")),
    STORY: (Decimal("0.08"), Decimal("0.75")),
}


@dataclass(frozen=True, slots=True)
class Reward:
    xp: int
    crowns: int


def _round(value: Decimal) -> int:
    return int(value.to_integral_value(rounding=ROUND_HALF_UP))


def contract_reward(region: str, level: int, contract_type: str = CACA) -> Reward:
    minimum, maximum = LEVEL_BAND[region]
    reference = max(minimum, min(level, maximum))
    xp_factor, crowns_factor = REWARD_FACTORS[contract_type]
    floor = _round(REWARD_XP_FLOOR * xp_factor / REWARD_XP_FACTOR)
    return Reward(
        xp=max(floor, _round(xp_factor * level_xp(reference))),
        crowns=_round(crowns_factor * crowns_per_level(reference)),
    )


def day_bounds(now: datetime) -> tuple[datetime, datetime]:
    """Início e fim (ambos UTC) do dia de jogo que contém o instante `now`."""
    if now.tzinfo is None:
        now = now.replace(tzinfo=UTC)
    local = now.astimezone(DAY_ZONE)
    day = local.date()
    if local.timetz().replace(tzinfo=None) < DAY_CUTOFF:
        day -= timedelta(days=1)
    start = datetime.combine(day, DAY_CUTOFF, tzinfo=DAY_ZONE)
    end = datetime.combine(day + timedelta(days=1), DAY_CUTOFF, tzinfo=DAY_ZONE)
    return start.astimezone(UTC), end.astimezone(UTC)
