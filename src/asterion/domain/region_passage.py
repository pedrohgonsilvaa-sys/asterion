"""Passagens para outras Regiões (decisão do autor 2026-11-29, Entrega 3).

Cada Desbravar numa Região tem 5% de chance de achar a Passagem para a Região
seguinte. A Passagem libera a Região no Mapa e concede o Braseiro da vila dela
(decisão do autor 2026-12-02: sem Locais navegáveis), sem trava de nível.
"""

from asterion.domain.road import (
    ALTOS_ABRIGO_BRAZIER,
    ALTOS_REGION,
    CONFINS_REGION,
    CONFINS_TESTEMUNHA_BRAZIER,
    NARETH_BRAZIER_POSTO,
    VARZEAS_PORTO_BRAZIER,
)

VDE_VIGILIA_BRAZIER = "vde.brazier.vigilia_do_vale"

PASSAGE_PERCENT = 5

REGION_ORDER = ("tdo", "vde", "nareth", "varzeas", "altos", "confins")

NEXT_REGION = {
    current: following for current, following in zip(REGION_ORDER, REGION_ORDER[1:], strict=False)
}

REGION_NAMES = {
    "tdo": "Terras do Ocaso",
    "vde": "Vales dos Enforcados",
    "nareth": "Planícies de Nareth",
    "varzeas": "Várzeas Carmesins",
    "altos": ALTOS_REGION,
    "confins": CONFINS_REGION,
}

# Decisão do autor 2026-12-02: a Passagem libera a vila da Região de chegada.
PASSAGE_BRAZIER = {
    "vde": VDE_VIGILIA_BRAZIER,
    "nareth": NARETH_BRAZIER_POSTO,
    "varzeas": VARZEAS_PORTO_BRAZIER,
    "altos": ALTOS_ABRIGO_BRAZIER,
    "confins": CONFINS_TESTEMUNHA_BRAZIER,
}

PASSAGE_RESULT_PREFIX = "explore.passage."


def passage_result_id(region_key: str) -> str:
    return f"{PASSAGE_RESULT_PREFIX}{region_key}"


def passage_text(region_key: str) -> str:
    return (
        "Uma trilha esquecida se abre diante de você. Do outro lado, "
        f"{REGION_NAMES[region_key]} espera — e não promete misericórdia. "
        "A Região foi liberada no Mapa."
    )
