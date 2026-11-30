"""Passagens para outras Regiões (decisão do autor 2026-11-29, Entrega 3).

Cada Desbravar numa Região tem 5% de chance de achar a Passagem para a Região
seguinte. A Passagem libera a Região no Mapa (soma à liberação pela história)
e concede o Braseiro do 1º Local dela, sem trava de nível.
"""

from asterion.domain.road import (
    ALTOS_ESCARPA_BRAZIER,
    ALTOS_ESCARPA_LOCATION,
    ALTOS_REGION,
    CONFINS_MARCHA_LOCATION,
    CONFINS_MARCO_DUPLO_BRAZIER,
    CONFINS_REGION,
    NARETH_BRAZIER_HORIZONTE,
    NARETH_CAMPINAS_LOCATION,
    VARZEAS_DIQUES_BRAZIER,
    VARZEAS_DIQUES_LOCATION,
    VDE_GARGANTA_BRAZIER,
    VDE_GARGANTA_LOCATION,
)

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

# Decisão do autor 2026-11-29: o Braseiro de chegada é o do 1º Local da Região.
PASSAGE_BRAZIER = {
    "vde": VDE_GARGANTA_BRAZIER,
    "nareth": NARETH_BRAZIER_HORIZONTE,
    "varzeas": VARZEAS_DIQUES_BRAZIER,
    "altos": ALTOS_ESCARPA_BRAZIER,
    "confins": CONFINS_MARCO_DUPLO_BRAZIER,
}

# Decisão do autor 2026-11-29: com a Passagem, o Desbravar fica liberado no Local
# de chegada (só nele), sem as Missões da Região, para a corrente seguir até os Confins.
PASSAGE_ARRIVAL_LOCAL = {
    "vde": VDE_GARGANTA_LOCATION,
    "nareth": NARETH_CAMPINAS_LOCATION,
    "varzeas": VARZEAS_DIQUES_LOCATION,
    "altos": ALTOS_ESCARPA_LOCATION,
    "confins": CONFINS_MARCHA_LOCATION,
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
