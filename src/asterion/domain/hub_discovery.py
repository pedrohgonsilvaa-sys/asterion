"""Descoberta de Braseiros e Masmorras pelo Desbravar nos hubs.

Decisão do autor 2026-12-02: sem Locais navegáveis, o Desbravar do Refúgio e das
vilas pode achar Braseiros e Masmorras. Os sorteios são separados (um para o
Braseiro, outro para a Masmorra, e ainda o da Passagem) e a chance sobe depois da
primeira descoberta, porque o jogador já "conhece o caminho".

Chances aprovadas pelo autor (por Desbravar, por Região):
  Braseiro: 3% (0 achados), 6% (1 achado), 10% (2 ou mais achados).
  Masmorra: 2% (0 achadas), 4% (1 ou mais achadas).
"""

from decimal import Decimal

from asterion.domain.road import (
    ALTOS_BASTILHA_BRAZIER,
    ALTOS_ESCARPA_BRAZIER,
    ALTOS_PEDREIRA_BRAZIER,
    ALTOS_PONTES_BRAZIER,
    BOSQUE_BRAZIER,
    CHARNECA_BRAZIER,
    CONFINS_ESTRADA_CONFERIDA_BRAZIER,
    CONFINS_LIMIAR_FIRME_BRAZIER,
    CONFINS_MARCO_DUPLO_BRAZIER,
    CONFINS_NO_RETORNO_BRAZIER,
    NARETH_BRAZIER_CAMPOS,
    NARETH_BRAZIER_CANAIS,
    NARETH_BRAZIER_HORIZONTE,
    NARETH_BRAZIER_OBSERVATORIO,
    RUINS_BRAZIER,
    VARZEAS_BREJOS_BRAZIER,
    VARZEAS_DIQUES_BRAZIER,
    VARZEAS_GALERIAS_BRAZIER,
    VARZEAS_HORTOS_BRAZIER,
    VDE_BAIXIOS_BRAZIER,
    VDE_CLAUSTRO_BRAZIER,
    VDE_GARGANTA_BRAZIER,
    VDE_MATA_BRAZIER,
)

# Braseiros que o Desbravar pode achar em cada Região (os dos antigos Locais).
# O Braseiro do hub (Refúgio/vila) já nasce conhecido e não entra aqui.
REGION_DISCOVERABLE_BRAZIERS: dict[str, tuple[str, ...]] = {
    "tdo": ("tdo.brazier.estrada", CHARNECA_BRAZIER, BOSQUE_BRAZIER, RUINS_BRAZIER),
    "vde": (VDE_GARGANTA_BRAZIER, VDE_MATA_BRAZIER, VDE_BAIXIOS_BRAZIER, VDE_CLAUSTRO_BRAZIER),
    "nareth": (
        NARETH_BRAZIER_HORIZONTE,
        NARETH_BRAZIER_CANAIS,
        NARETH_BRAZIER_CAMPOS,
        NARETH_BRAZIER_OBSERVATORIO,
    ),
    "varzeas": (
        VARZEAS_DIQUES_BRAZIER,
        VARZEAS_BREJOS_BRAZIER,
        VARZEAS_HORTOS_BRAZIER,
        VARZEAS_GALERIAS_BRAZIER,
    ),
    "altos": (
        ALTOS_ESCARPA_BRAZIER,
        ALTOS_PONTES_BRAZIER,
        ALTOS_PEDREIRA_BRAZIER,
        ALTOS_BASTILHA_BRAZIER,
    ),
    "confins": (
        CONFINS_MARCO_DUPLO_BRAZIER,
        CONFINS_ESTRADA_CONFERIDA_BRAZIER,
        CONFINS_LIMIAR_FIRME_BRAZIER,
        CONFINS_NO_RETORNO_BRAZIER,
    ),
}

# Masmorras (family_id) que o Desbravar pode achar em cada Região: duas por Região.
REGION_DISCOVERABLE_DUNGEONS: dict[str, tuple[str, ...]] = {
    "tdo": ("dungeon.tdo.cripta_ocaso", "dungeon.tdo.galerias_vigia"),
    "vde": ("dungeon.vde.fosso_raizes", "dungeon.vde.santuario_no_antigo"),
    "nareth": ("dungeon.nareth.galerias_meridiano", "dungeon.nareth.observatorio_afundado"),
    "varzeas": (
        "dungeon.varzeas.enfermaria_afundada",
        "dungeon.varzeas.cisterna_transferencia",
    ),
    "altos": ("dungeon.altos.pedreira_contrapeso", "dungeon.altos.bastilha_profunda"),
    "confins": ("dungeon.confins.arquivo_retorno", "dungeon.confins.camara_contradicoes"),
}


def brazier_find_percent(found_in_region: int) -> int:
    """Chance (%) de o Desbravar achar um Braseiro, dado quantos a Região já tem."""
    if found_in_region <= 0:
        return 3
    if found_in_region == 1:
        return 6
    return 10


# Braseiro para feridos (pedido do Pedro, 2027-01-01): com menos da metade da vida, o Desbravar
# leva o personagem a um Braseiro. A chance sobe a cada Desbravar ferido e é certa no quarto.
WOUNDED_HP_FRACTION = Decimal("0.5")
WOUNDED_BRAZIER_STEP = 25


def is_wounded(hp: Decimal | int, max_hp: Decimal | int) -> bool:
    return Decimal(hp) < Decimal(max_hp) * WOUNDED_HP_FRACTION


def wounded_brazier_percent(wounded_explores: int) -> int:
    """Chance (%) deste Desbravar, dado quantos ele já fez ferido sem achar Braseiro."""
    return min(100, WOUNDED_BRAZIER_STEP * (max(0, wounded_explores) + 1))


def dungeon_find_percent(found_in_region: int) -> int:
    """Chance (%) de o Desbravar achar uma Masmorra, dado quantas a Região já tem."""
    return 2 if found_in_region <= 0 else 4
