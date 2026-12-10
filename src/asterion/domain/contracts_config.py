"""Valores de jogo dos Contratos Regionais: caça diária (direção aprovada 2026-12-09).

Fonte: docs/specs/ASTERION_CONTRATOS_CACA_DIARIA_PROPOSTA_2026-12-09.md (direção
aprovada pelo autor; substitui o fechamento v1.0.0 nos pontos da spec).
Este e o UNICO arquivo com numeros do sistema de Contratos.

Regras:
- cada região tem um pool de contratos de Caça (BOARD_OFFERS por região);
- o personagem aceita no máximo DAILY_ACCEPT_LIMIT contratos por dia, no total;
- cada contrato pede TARGET_CREATURES criaturas da região, de qualquer tipo;
- o dia de jogo vira às 06h no fuso de Sao Paulo (mesma regra de consumíveis);
- recompensa só XP e Coroas, paga na conclusão.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

STATUS = "DIRECAO_APROVADA"

# --- limites -----------------------------------------------------------------
DAILY_ACCEPT_LIMIT = 3  # total por personagem por dia, independente de região
BOARD_OFFERS = 6  # pool de contratos por região (oferecidos por dia)
MAX_BUTTONS = 8

# --- dia de jogo: 06h em America/Sao_Paulo (application/consumables.py) ------
DAY_ZONE = ZoneInfo("America/Sao_Paulo")
DAY_CUTOFF = time(6, 0)

# --- tipos e alvo --------------------------------------------------------------
ACTIVE_TYPES = ("CACA",)
TARGET_CREATURES = 3
TARGET_BY_TYPE = {"CACA": TARGET_CREATURES}
ABANDON_ECONOMIC_PENALTY = 0
ESCORT_ACTIVE_CONTRACTS = 0

# --- regiões e gates ----------------------------------------------------------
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

# --- recompensa por contrato de Caça (XP, Coroas) -----------------------------
# XP e Coroas do contrato de Caça de cada região. Base: level_xp e
# crowns_per_level no nível mínimo da faixa (docs/CONTRATOS_REGIONAIS_CONFLITOS.md).
# Faixa 20–30%. R1–R3 de XP foram ajustados em 2026-12-10 (delegação do autor
# aos agentes, Q8): 19→24, 49→54, 82→84. Coroas inalteradas. Não há Material na
# caça diária (decisão do autor, 2026-12-09).
REWARD_PROFILES: dict[str, tuple[int, int, int]] = {
    "REWARD_R1_CACA": (24, 3, 0),
    "REWARD_R2_CACA": (54, 7, 0),
    "REWARD_R3_CACA": (84, 11, 0),
    "REWARD_R4_CACA": (117, 14, 0),
    "REWARD_R5_CACA": (153, 18, 0),
    "REWARD_R6_CACA": (193, 22, 0),
}


@dataclass(frozen=True, slots=True)
class Reward:
    xp: int
    crowns: int


def reward_profile(key: str) -> Reward:
    xp, crowns, _ = REWARD_PROFILES[key]
    return Reward(xp, crowns)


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
