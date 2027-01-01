"""Números centrais de balanceamento. Mude aqui, e o jogo inteiro acompanha.

Este módulo só tem números e contas puras. Um evento novo não precisa inventar vida nem
ataque: basta pedir ``encounter_stats(nível, categoria, jogadores=...)``.

Como medir depois de mudar um número (nenhum usa banco):
- ``scripts/sim_jogador_real.py``: lutas solo com o personagem montado; é a referência;
- ``scripts/sim_desbravar.py``: o mesmo com o kit Comum puro (só serve até o Nv.4);
- ``scripts/sim_pvp.py``: jogador contra jogador, todas as Classes.

Metas de derrota no solo: usando Arte e Poção 10 a 25%; jogando bem 2 a 15%.
"""

from __future__ import annotations

from decimal import Decimal

from asterion.domain.combat_math import CombatStats, StatMultipliers, enemy_stats
from asterion.domain.consumables import BELT_START_SLOTS, BELT_UPGRADES, HEAL_BY_GRADE

D = Decimal

# --- Criaturas: multiplicadores sobre o "personagem médio" do nível (HP, ATQ, DEF, AGI) ---
CATEGORY = {
    "common": StatMultipliers(D("1.00"), D("1.75"), D("0.90"), D("0.95")),
    "uncommon": StatMultipliers(D("1.10"), D("1.75"), D("0.95"), D("1.00")),
    "elite": StatMultipliers(D("1.50"), D("1.50"), D("1.05"), D("1.02")),
    "boss": StatMultipliers(D("2.00"), D("1.50"), D("1.10"), D("1.00")),
}
ARCHETYPE = {
    "balanced": StatMultipliers(D(1), D(1), D(1), D(1)),
    "brute": StatMultipliers(D("1.15"), D("1.12"), D("0.95"), D("0.85")),
    "predator": StatMultipliers(D("0.90"), D("1.10"), D("0.90"), D("1.20")),
    "armored": StatMultipliers(D("1.10"), D("0.88"), D("1.20"), D("0.85")),
    "caster": StatMultipliers(D("0.85"), D("1.15"), D("0.88"), D("1.00")),
    "controller": StatMultipliers(D("0.95"), D("0.90"), D("1.00"), D("1.10")),
}

# --- Terras do Ocaso, solo: quantos níveis o inimigo pode passar do jogador ---------------
# Quem acabou de chegar enfrenta o próprio nível; a partir do Nv.5 vale a regra normal (+2).
ENEMY_LEVEL_GAP_BY_PLAYER_LEVEL = {1: 0, 2: 1, 3: 1, 4: 1}
ENEMY_LEVEL_GAP = 2


def enemy_level_gap(player_level: int) -> int:
    return ENEMY_LEVEL_GAP_BY_PLAYER_LEVEL.get(player_level, ENEMY_LEVEL_GAP)


# --- Dano das criaturas: (fator no nível de entrada, fator no nível máximo) ----------------
# Multiplica o dano de todas as ações da criatura; entre os dois níveis, varia aos poucos.
# Criatura fora da lista usa 1. ``scripts/calibrar_criaturas.py`` aponta quem passa do limite.
CREATURE_DAMAGE: dict[str, tuple[Decimal, Decimal]] = {
    # Terras do Ocaso
    "roedor_escombro": (D("0.86"), D("0.92")),
    "peregrino_calcinado": (D("0.86"), D("0.94")),
    "aranha_cinza": (D("1.00"), D("0.90")),
    "alfa_cinereo": (D("1.00"), D("0.96")),
    "cervo_escoriado": (D("1.00"), D("0.92")),
    "carnical_fuligem": (D("0.96"), D("0.92")),
    "viuva_fuligem": (D("0.98"), D("1.00")),
    "custodio_sem_rosto": (D("0.96"), D("0.96")),
    # Demais regiões: só as que passavam do limite
    "casca_errante": (D("0.66"), D("0.74")),
    "casco_invertido": (D("0.76"), D("0.64")),
    "vigia_meridiano": (D("0.98"), D("0.94")),
    "elite.confins.custodio_desfasado": (D("0.96"), D("0.92")),
}

# --- Fim de Região: quem já juntou o equipamento da Região enfrenta golpes mais fortes -------
# Cada Região dura 10 níveis. O reforço é 0 na chegada (Nv.11, 21...) e cheio no último nível
# (Nv.10, 20...), subindo devagar no começo. Chefes ficam fora: já são o teto da Região.
REGION_LEVELS = 10
REGION_END_DAMAGE = D("0.65")


# --- Agilidade contra monstros ----------------------------------------------------------------
# O golpe de um monstro pega de raspão em quem é mais ágil que o normal do nível e pega em cheio
# em quem é mais lento. Compara (AGI do monstro ÷ AGI do jogador) com a razão do personagem típico
# (AGILITY_TYPICAL), então o jogo não fica mais fácil nem mais difícil na média. Entre jogadores
# nada muda: a AGI só decide quem age primeiro. Medir com scripts/sim_agilidade.py.
AGILITY_LEVELS = (1, 5, 10, 30, 60)
AGILITY_TYPICAL = (D("0.86"), D("0.74"), D("0.56"), D("0.63"), D("0.70"))
AGILITY_DAMAGE_RATE = D("0.50")
AGILITY_DAMAGE_FLOOR = D("0.88")
AGILITY_DAMAGE_CEILING = D("1.06")


def agility_damage(level: int, own: Decimal, attacker: Decimal) -> Decimal:
    """Fator do Dano Direto que um monstro de AGI ``attacker`` causa num jogador."""
    if own <= 0 or attacker <= 0:
        return D(1)
    gap = attacker / own - by_level(AGILITY_TYPICAL, AGILITY_LEVELS, level)
    return min(AGILITY_DAMAGE_CEILING, max(AGILITY_DAMAGE_FLOOR, 1 + AGILITY_DAMAGE_RATE * gap))


# --- Personagem montado: joias, Caminho, Talentos e raridade ---------------------------------
# As criaturas foram medidas contra o kit Comum sem nada disso. Do Nv.5 ao Nv.12 o jogador
# completa o equipamento, e o inimigo do Desbravar acompanha: (nível, dano, HP). Entre dois
# níveis varia aos poucos. Medir com ``scripts/sim_jogador_real.py``.
# Do Nv.11 em diante (2027-01-01): calibrado para quem tem só item Comum (meta do autor: até 15%
# de derrota com Arte e Poção). Medir com ``scripts/sim_tres_jogadores.py``.
FIELD_LEVELS = (
    4, 8, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20,
    21, 23, 25, 27, 29, 30, 31, 33, 35, 37, 39, 40,
    41, 43, 45, 47, 49, 50, 51, 52, 53, 54, 55, 57,
    59, 60,
)
FIELD_DAMAGE = tuple(map(D, (
    "1.00", "1.40", "1.38", "1.18", "1.16", "1.14", "1.10", "1.18",
    "1.22", "1.25", "1.21", "1.29", "1.16", "1.14", "1.09", "1.20",
    "1.23", "1.31", "1.12", "1.11", "1.10", "1.19", "1.30", "1.31",
    "1.21", "1.15", "1.14", "1.17", "1.27", "1.33", "1.17", "1.10",
    "1.15", "1.10", "1.18", "1.20", "1.26", "1.27",
)))
FIELD_HP = tuple(map(D, (
    "1.00", "1.10", "1.14", "1.00", "1.00", "0.99", "0.96", "1.03",
    "1.06", "1.09", "1.05", "1.12", "1.01", "0.99", "0.95", "1.05",
    "1.08", "1.15", "0.98", "0.98", "0.97", "1.05", "1.15", "1.16",
    "1.07", "1.02", "1.01", "1.04", "1.13", "1.18", "1.04", "0.98",
    "1.03", "0.98", "1.05", "1.06", "1.12", "1.13",
)))


def region_damage_factor(level: int) -> Decimal:
    """Dano de quem se encontra no Desbravar: personagem montado × fim de Região."""
    progress = D((level - 1) % REGION_LEVELS) / (REGION_LEVELS - 1)
    # Nas Terras do Ocaso o inimigo passa do nível do jogador: o reforço só pesa após o Nv.7.
    curve = 4 if level <= REGION_LEVELS else 2
    ramp = D(1) + REGION_END_DAMAGE * progress**curve
    return ramp * by_level(FIELD_DAMAGE, FIELD_LEVELS, level)


def field_hp_factor(level: int) -> Decimal:
    """HP de quem se encontra no Desbravar, pelo mesmo motivo de ``FIELD_DAMAGE``."""
    return by_level(FIELD_HP, FIELD_LEVELS, level)


# --- Início do Desbravar solo ----------------------------------------------------------------
# Do Nv.1 ao Nv.10 o inimigo de quem está sozinho bate menos (ATQ pelo fator inteiro, HP pela
# metade do alívio). Meta do autor (2027-01-01): do Nv.1 ao 5, quem só ataca com item Comum
# perde até 10% das lutas (``scripts/sim_tres_jogadores.py``, jogador fraco). Do Nv.8 ao 10,
# cerca de 30%.
# Grupo, Masmorra e Chefes não mudam. Medir com ``scripts/sim_desbravar.py`` (jogador básico).
EARLY_LEVELS = (1, 2, 3, 4, 5, 8, 9, 10, 11)
EARLY_RELIEF = (
    D("0.90"), D("0.80"), D("0.80"), D("0.72"), D("0.64"),
    D("0.77"), D("0.83"), D("0.93"), D("1.00"),
)


def early_solo_factors(level: int) -> tuple[Decimal, Decimal]:
    """(HP, ATQ) do inimigo do Desbravar solo para um jogador deste nível."""
    relief = by_level(EARLY_RELIEF, EARLY_LEVELS, level)
    return (1 + relief) / 2, relief


# --- Defender (pedido do Pedro, 2027-01-01) -------------------------------------------------
# Defender gasta o turno. Cortar 45% de um golpe e perder o próprio ataque era sempre prejuízo:
# quem alternava Atacar e Defender perdia 94% das lutas no Nv.1. Agora quem segura um golpe
# direto abre um Contra-ataque, e corte + bônus compensam o turno.
# Contra monstros: corta mais. Entre jogadores é leitura: corta mais de uma Arte do que de um
# Ataque, e quem defendeu à toa perdeu o turno. Golpe avisado abre o Contra-ataque na hora.
DEFEND_REDUCTION = D("0.60")
DEFEND_PVP_ART = D("0.60")
DEFEND_PVP_ATTACK = D("0.45")
# Duelo longo: a partir desta rodada, Defender corta menos.
DEFEND_PVP_LATE_ROUND = 25
DEFEND_PVP_LATE = D("0.30")
# Criatura que se defende não muda.
DEFEND_CREATURE = D("0.45")
CONTRA_ATAQUE_BONUS = D("0.60")
CONTRA_ATAQUE_PVP_BONUS = D("0.40")


def defend_reduction(*, creature: bool, pvp: bool, art: bool = False, round_: int = 1) -> Decimal:
    """Parte do Dano Direto que Defender corta, antes de Raça e Talento."""
    if creature:
        return DEFEND_CREATURE
    if not pvp:
        return DEFEND_REDUCTION
    if round_ >= DEFEND_PVP_LATE_ROUND:
        return DEFEND_PVP_LATE
    return DEFEND_PVP_ART if art else DEFEND_PVP_ATTACK


def contra_ataque_bonus(pvp: bool) -> Decimal:
    return CONTRA_ATAQUE_PVP_BONUS if pvp else CONTRA_ATAQUE_BONUS

# --- PvP: potência do Dano Direto por Classe, só entre jogadores ---------------------------
# Um valor por nível de PVP_LEVELS; entre dois níveis, varia aos poucos. As Classes ganham Artes
# em níveis diferentes, então um número só não serve do Nv.1 ao Nv.60. Calibrado com peças de
# atributos sorteados (scripts/sim_pvp.py --sorteios 24 --style -1): com um conjunto só, a tabela
# aprendia a sorte daquele conjunto e errava até 30 pontos com os outros.
PVP_LEVELS = (
    1, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60,
)
PVP_CLASS_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "sentinela": (
        D("1.08"), D("1.14"), D("1.11"), D("1.16"), D("1.13"), D("1.07"),
        D("1.09"), D("0.97"), D("1.03"), D("1.09"), D("0.97"), D("1.08"),
        D("0.94"), D("1.09"), D("0.98"), D("1.05"), D("0.96"), D("1.02"),
        D("1.09"), D("1.06"), D("0.99"),
    ),
    "errante": (
        D("0.97"), D("0.85"), D("0.86"), D("0.92"), D("0.94"), D("0.97"),
        D("0.75"), D("0.86"), D("0.97"), D("0.88"), D("0.94"), D("0.86"),
        D("0.92"), D("0.94"), D("0.97"), D("0.87"), D("0.91"), D("0.98"),
        D("0.93"), D("1.00"), D("0.93"),
    ),
    "vigia": (
        D("0.90"), D("0.95"), D("0.94"), D("0.92"), D("0.93"), D("0.97"),
        D("0.90"), D("0.89"), D("1.00"), D("0.88"), D("1.03"), D("0.97"),
        D("0.88"), D("0.81"), D("0.86"), D("0.84"), D("0.80"), D("0.78"),
        D("0.79"), D("0.79"), D("0.87"),
    ),
    "tecelao": (
        D("1.01"), D("0.89"), D("0.91"), D("0.88"), D("0.92"), D("0.90"),
        D("1.14"), D("1.19"), D("1.00"), D("0.98"), D("1.05"), D("1.03"),
        D("1.04"), D("0.96"), D("0.95"), D("0.91"), D("1.11"), D("0.96"),
        D("0.96"), D("1.03"), D("1.02"),
    ),
    "oraculo": (
        D("0.98"), D("1.09"), D("1.05"), D("1.00"), D("0.98"), D("1.04"),
        D("0.97"), D("1.02"), D("1.06"), D("1.17"), D("1.07"), D("1.06"),
        D("1.05"), D("0.97"), D("1.17"), D("1.07"), D("1.14"), D("1.13"),
        D("1.05"), D("1.04"), D("1.09"),
    ),
    "luminar": (
        D("1.06"), D("1.14"), D("1.14"), D("1.17"), D("1.17"), D("1.08"),
        D("1.23"), D("1.15"), D("0.94"), D("1.04"), D("0.94"), D("1.01"),
        D("1.19"), D("1.28"), D("1.11"), D("1.33"), D("1.17"), D("1.17"),
        D("1.20"), D("1.12"), D("1.11"),
    ),
}


# Quem já escolheu Caminho usa este valor no lugar do da Classe (Nv. de PVP_PATH_LEVELS).
# Medir e calibrar com scripts/precisao_pvp.py arena: os três estilos de Talento misturados, com
# peças e trio de Artes sorteados. Meça todos os níveis da tabela: preencher um pela média dos
# vizinhos errou 30 pontos. 11, 12, 21 e 22 são degraus: Artes de Caminho abrem no 12 e no 22.
PVP_PATH_LEVELS = (
    10, 11, 12, 13, 15, 20, 21, 22, 25, 30, 33, 35, 40, 45, 50, 55, 60,
)
PVP_PATH_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "bastiao": (
        D("1.11"), D("1.15"), D("1.13"), D("1.19"), D("1.13"), D("1.14"),
        D("1.12"), D("1.14"), D("1.13"), D("1.11"), D("1.11"), D("1.08"),
        D("1.08"), D("1.07"), D("1.10"), D("1.03"), D("1.00"),
    ),
    "devastador": (
        D("0.99"), D("1.01"), D("0.91"), D("0.94"), D("0.90"), D("0.94"),
        D("0.92"), D("0.92"), D("0.90"), D("0.90"), D("0.88"), D("0.87"),
        D("0.88"), D("0.87"), D("0.86"), D("0.86"), D("0.88"),
    ),
    "carrasco": (
        D("0.86"), D("0.84"), D("0.93"), D("0.93"), D("0.96"), D("0.95"),
        D("1.00"), D("0.85"), D("0.82"), D("0.81"), D("0.89"), D("0.90"),
        D("0.89"), D("0.87"), D("0.74"), D("0.83"), D("0.83"),
    ),
    "sabotador": (
        D("0.90"), D("0.93"), D("0.93"), D("0.94"), D("0.94"), D("0.89"),
        D("0.93"), D("0.92"), D("0.90"), D("0.89"), D("0.93"), D("0.87"),
        D("0.89"), D("0.90"), D("0.98"), D("0.91"), D("0.94"),
    ),
    "atirador": (
        D("0.95"), D("0.94"), D("0.93"), D("0.93"), D("0.91"), D("0.87"),
        D("0.86"), D("0.85"), D("0.83"), D("0.86"), D("0.85"), D("0.86"),
        D("0.82"), D("0.81"), D("0.80"), D("0.81"), D("0.79"),
    ),
    "rastreador": (
        D("0.98"), D("0.99"), D("0.97"), D("0.95"), D("0.98"), D("0.91"),
        D("0.93"), D("0.95"), D("0.98"), D("0.98"), D("0.97"), D("1.01"),
        D("0.95"), D("0.94"), D("0.93"), D("0.88"), D("0.91"),
    ),
    "conjurador": (
        D("0.93"), D("0.92"), D("0.91"), D("0.87"), D("0.91"), D("0.97"),
        D("0.96"), D("0.98"), D("0.97"), D("0.99"), D("0.96"), D("0.93"),
        D("0.92"), D("0.88"), D("0.87"), D("0.88"), D("0.89"),
    ),
    "runico": (
        D("0.98"), D("0.97"), D("1.10"), D("1.06"), D("1.08"), D("1.15"),
        D("1.13"), D("1.15"), D("1.18"), D("1.15"), D("1.14"), D("1.08"),
        D("1.09"), D("1.15"), D("1.20"), D("1.24"), D("1.27"),
    ),
    "agoureiro": (
        D("1.03"), D("1.04"), D("0.98"), D("1.00"), D("0.98"), D("0.97"),
        D("0.97"), D("1.02"), D("1.04"), D("1.05"), D("1.05"), D("1.08"),
        D("1.12"), D("1.14"), D("1.16"), D("1.08"), D("1.05"),
    ),
    "invocador": (
        D("1.03"), D("1.03"), D("1.02"), D("1.02"), D("1.00"), D("1.02"),
        D("1.02"), D("1.05"), D("1.04"), D("1.05"), D("1.02"), D("1.06"),
        D("1.06"), D("1.08"), D("1.10"), D("1.19"), D("1.22"),
    ),
    "guardiao": (
        D("1.14"), D("1.12"), D("1.19"), D("1.18"), D("1.22"), D("1.20"),
        D("1.20"), D("1.21"), D("1.24"), D("1.25"), D("1.22"), D("1.26"),
        D("1.33"), D("1.33"), D("1.34"), D("1.39"), D("1.28"),
    ),
    "inquisidor": (
        D("1.13"), D("1.12"), D("1.04"), D("1.03"), D("1.05"), D("1.06"),
        D("1.05"), D("1.05"), D("1.07"), D("1.05"), D("1.06"), D("1.09"),
        D("1.09"), D("1.11"), D("1.10"), D("1.08"), D("1.09"),
    ),
}


def by_level(values: tuple[Decimal, ...], anchors: tuple[int, ...], level: int) -> Decimal:
    for index in range(1, len(anchors)):
        low, high = anchors[index - 1], anchors[index]
        if level <= high:
            progress = D(max(0, level - low)) / (high - low)
            return values[index - 1] + (values[index] - values[index - 1]) * progress
    return values[-1]


# --- Batalha de Guildas: fatores próprios, porque a rodada dela é outra (todas as ações contam) e
# a maior parte das lutas é 2x2 e 3x3. Um valor por formato: no 3x3, quem acerta em área rende
# muito mais que no 2x2. Medir com scripts/sim_times.py; calibrar com
# scripts/calibrar_batalha.py. Quem não tem Caminho usa o fator de Classe da Arena.
GUILD_PATH_LEVELS = (10, 11, 12, 20, 25, 30, 40, 45, 50, 60)
GUILD_PATH_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "bastiao": (
        D("1.16"), D("1.20"), D("1.18"), D("1.12"), D("1.13"), D("1.08"),
        D("1.05"), D("1.06"), D("1.11"), D("1.01"),
    ),
    "devastador": (
        D("0.97"), D("1.02"), D("0.90"), D("0.90"), D("0.90"), D("0.87"),
        D("0.85"), D("0.84"), D("0.82"), D("0.87"),
    ),
    "carrasco": (
        D("0.94"), D("0.91"), D("0.92"), D("1.03"), D("0.90"), D("0.86"),
        D("0.95"), D("0.89"), D("0.81"), D("0.88"),
    ),
    "sabotador": (
        D("0.94"), D("0.99"), D("0.93"), D("0.92"), D("0.94"), D("1.03"),
        D("0.99"), D("0.98"), D("1.03"), D("1.00"),
    ),
    "atirador": (
        D("1.02"), D("1.05"), D("1.00"), D("0.94"), D("0.92"), D("0.90"),
        D("0.89"), D("0.87"), D("0.86"), D("0.90"),
    ),
    "rastreador": (
        D("1.03"), D("1.03"), D("0.97"), D("0.93"), D("1.03"), D("1.03"),
        D("0.95"), D("0.98"), D("0.97"), D("0.91"),
    ),
    "conjurador": (
        D("0.85"), D("0.82"), D("0.88"), D("0.94"), D("0.76"), D("0.79"),
        D("0.88"), D("0.74"), D("0.80"), D("0.77"),
    ),
    "runico": (
        D("0.82"), D("0.80"), D("1.03"), D("1.17"), D("1.16"), D("1.14"),
        D("1.09"), D("1.11"), D("1.17"), D("1.12"),
    ),
    "agoureiro": (
        D("1.04"), D("1.01"), D("1.00"), D("0.93"), D("1.09"), D("1.05"),
        D("1.11"), D("1.17"), D("1.15"), D("1.08"),
    ),
    "invocador": (
        D("1.01"), D("1.01"), D("1.04"), D("1.01"), D("1.04"), D("1.07"),
        D("1.06"), D("1.13"), D("1.09"), D("1.18"),
    ),
    "guardiao": (
        D("1.12"), D("1.12"), D("1.18"), D("1.17"), D("1.20"), D("1.20"),
        D("1.21"), D("1.36"), D("1.31"), D("1.29"),
    ),
    "inquisidor": (
        D("1.14"), D("1.11"), D("1.01"), D("0.99"), D("1.03"), D("1.02"),
        D("1.04"), D("1.08"), D("1.05"), D("1.11"),
    ),
}
GUILD_TRIO_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "bastiao": (
        D("1.13"), D("1.20"), D("1.16"), D("1.11"), D("1.13"), D("1.09"),
        D("1.04"), D("1.11"), D("1.12"), D("0.98"),
    ),
    "devastador": (
        D("0.99"), D("1.05"), D("0.96"), D("0.88"), D("0.90"), D("0.88"),
        D("0.79"), D("0.83"), D("0.75"), D("0.88"),
    ),
    "carrasco": (
        D("0.96"), D("0.87"), D("0.92"), D("0.99"), D("0.90"), D("0.86"),
        D("0.95"), D("0.91"), D("0.78"), D("0.87"),
    ),
    "sabotador": (
        D("0.96"), D("1.02"), D("0.90"), D("0.94"), D("0.99"), D("0.99"),
        D("0.97"), D("1.06"), D("1.02"), D("0.97"),
    ),
    "atirador": (
        D("1.07"), D("1.06"), D("0.97"), D("0.95"), D("0.90"), D("0.99"),
        D("0.90"), D("0.89"), D("0.89"), D("0.90"),
    ),
    "rastreador": (
        D("1.07"), D("1.05"), D("1.01"), D("0.91"), D("1.07"), D("1.05"),
        D("0.91"), D("0.95"), D("0.94"), D("0.90"),
    ),
    "conjurador": (
        D("0.73"), D("0.71"), D("0.88"), D("0.97"), D("0.64"), D("0.68"),
        D("0.80"), D("0.62"), D("0.79"), D("0.70"),
    ),
    "runico": (
        D("0.75"), D("0.72"), D("1.02"), D("1.17"), D("1.19"), D("1.14"),
        D("1.08"), D("1.11"), D("1.22"), D("1.23"),
    ),
    "agoureiro": (
        D("1.11"), D("1.08"), D("0.99"), D("1.01"), D("1.10"), D("1.07"),
        D("1.18"), D("1.23"), D("1.19"), D("1.10"),
    ),
    "invocador": (
        D("1.06"), D("1.04"), D("1.09"), D("0.97"), D("1.10"), D("1.11"),
        D("1.17"), D("1.18"), D("1.12"), D("1.26"),
    ),
    "guardiao": (
        D("1.10"), D("1.18"), D("1.12"), D("1.15"), D("1.19"), D("1.17"),
        D("1.25"), D("1.35"), D("1.31"), D("1.25"),
    ),
    "inquisidor": (
        D("1.18"), D("1.15"), D("1.02"), D("1.01"), D("1.08"), D("1.05"),
        D("1.10"), D("1.05"), D("1.07"), D("1.13"),
    ),
}
# O duelo da Batalha de Guildas (1x1, o Campeão) tem a sua: sozinho, o rápido não ganha nada por
# agir antes, porque toda ação conta. Níveis de PVP_PATH_LEVELS; calibrar com
# scripts/precisao_pvp.py guilda.
GUILD_DUEL_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "bastiao": (
        D("1.06"), D("1.13"), D("1.09"), D("1.14"), D("1.08"), D("1.05"),
        D("1.04"), D("1.04"), D("1.05"), D("1.02"), D("1.02"), D("0.98"),
        D("0.97"), D("0.98"), D("1.02"), D("0.95"), D("0.92"),
    ),
    "devastador": (
        D("0.97"), D("1.00"), D("0.90"), D("0.89"), D("0.88"), D("0.90"),
        D("0.89"), D("0.88"), D("0.87"), D("0.81"), D("0.84"), D("0.83"),
        D("0.84"), D("0.83"), D("0.82"), D("0.87"), D("0.86"),
    ),
    "carrasco": (
        D("0.88"), D("0.86"), D("0.96"), D("0.97"), D("1.00"), D("1.03"),
        D("1.03"), D("0.87"), D("0.86"), D("0.88"), D("0.91"), D("0.96"),
        D("0.96"), D("0.90"), D("0.79"), D("0.86"), D("0.87"),
    ),
    "sabotador": (
        D("0.93"), D("0.97"), D("0.96"), D("0.98"), D("0.97"), D("0.95"),
        D("0.94"), D("0.92"), D("0.91"), D("0.96"), D("0.98"), D("0.92"),
        D("0.97"), D("0.98"), D("0.99"), D("0.95"), D("0.93"),
    ),
    "atirador": (
        D("0.99"), D("0.99"), D("0.96"), D("0.97"), D("0.96"), D("0.91"),
        D("0.90"), D("0.88"), D("0.86"), D("0.89"), D("0.88"), D("0.88"),
        D("0.84"), D("0.83"), D("0.83"), D("0.85"), D("0.86"),
    ),
    "rastreador": (
        D("1.02"), D("1.02"), D("0.98"), D("0.96"), D("1.00"), D("0.94"),
        D("0.96"), D("1.01"), D("1.04"), D("1.02"), D("1.01"), D("1.03"),
        D("0.98"), D("0.99"), D("1.01"), D("0.93"), D("0.93"),
    ),
    "conjurador": (
        D("0.90"), D("0.88"), D("0.89"), D("0.83"), D("0.89"), D("0.95"),
        D("0.95"), D("0.98"), D("0.94"), D("0.96"), D("0.96"), D("0.94"),
        D("0.90"), D("0.90"), D("0.86"), D("0.86"), D("0.88"),
    ),
    "runico": (
        D("0.95"), D("0.93"), D("1.08"), D("1.06"), D("1.06"), D("1.15"),
        D("1.16"), D("1.16"), D("1.17"), D("1.14"), D("1.12"), D("1.08"),
        D("1.10"), D("1.12"), D("1.19"), D("1.21"), D("1.21"),
    ),
    "agoureiro": (
        D("1.02"), D("1.02"), D("0.97"), D("1.00"), D("0.99"), D("0.95"),
        D("0.97"), D("1.00"), D("1.06"), D("1.04"), D("1.06"), D("1.06"),
        D("1.10"), D("1.12"), D("1.15"), D("1.08"), D("1.06"),
    ),
    "invocador": (
        D("1.02"), D("1.02"), D("1.04"), D("1.02"), D("1.00"), D("1.00"),
        D("1.00"), D("1.06"), D("1.04"), D("1.06"), D("1.01"), D("1.07"),
        D("1.07"), D("1.09"), D("1.08"), D("1.16"), D("1.20"),
    ),
    "guardiao": (
        D("1.13"), D("1.10"), D("1.20"), D("1.18"), D("1.20"), D("1.17"),
        D("1.17"), D("1.26"), D("1.23"), D("1.21"), D("1.21"), D("1.22"),
        D("1.28"), D("1.29"), D("1.32"), D("1.32"), D("1.32"),
    ),
    "inquisidor": (
        D("1.14"), D("1.13"), D("1.02"), D("1.04"), D("1.02"), D("1.04"),
        D("1.04"), D("1.05"), D("1.09"), D("1.06"), D("1.04"), D("1.08"),
        D("1.07"), D("1.08"), D("1.08"), D("1.08"), D("1.10"),
    ),
}
# Quem cai antes de agir ainda dá o golpe que escolheu, mas mais fraco: com o golpe inteiro, de 32%
# a 39% das lutas de 1x1 acabavam empatadas.
GUILD_FALLEN_DAMAGE = D("0.50")


def pvp_damage(
    character_class: str | None,
    path: str | None,
    level: int,
    *,
    guild: bool = False,
    team: int = 2,
) -> Decimal:
    """Fator do Dano Direto entre jogadores, no nível de quem ataca: o do Caminho ou o da Classe.

    ``team``: jogadores por lado; só muda na Batalha de Guildas.
    """
    if guild and team == 1 and path in GUILD_DUEL_DAMAGE:
        return by_level(GUILD_DUEL_DAMAGE[path], PVP_PATH_LEVELS, level)
    if guild and path in GUILD_PATH_DAMAGE:
        table = GUILD_PATH_DAMAGE if team == 2 else GUILD_TRIO_DAMAGE
        return by_level(table[path], GUILD_PATH_LEVELS, level)
    if path in PVP_PATH_DAMAGE:
        return by_level(PVP_PATH_DAMAGE[path], PVP_PATH_LEVELS, level)
    if character_class in PVP_CLASS_DAMAGE:
        return by_level(PVP_CLASS_DAMAGE[character_class], PVP_LEVELS, level)
    return D(1)


# PvPvE do Desbravar: cada um entra com a vida que tem, e a luta dura 6 rodadas em vez de 9. Quem
# precisa de tempo para carregar (Sentinela) perdia 3 de cada 4. Multiplica o fator do Caminho.
# Calibrar com scripts/precisao_pvp.py pvpve, sempre depois da Arena. 1x1: PVPVE_DUEL_DAMAGE, nos
# níveis de PVPVE_LEVELS. 2x2: PVPVE_PAIR_DAMAGE. 3x3 e 4x4: PVPVE_TEAM_DAMAGE.
PVPVE_TEAM_LEVELS = (10, 20, 30, 45, 60)
PVPVE_PAIR_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "bastiao": (
        D("1.11"), D("1.10"), D("1.08"), D("1.10"), D("1.10"),
    ),
    "devastador": (
        D("1.03"), D("1.04"), D("1.04"), D("1.08"), D("1.00"),
    ),
    "carrasco": (
        D("0.94"), D("0.95"), D("0.97"), D("0.90"), D("0.92"),
    ),
    "sabotador": (
        D("0.99"), D("0.94"), D("1.02"), D("1.00"), D("1.07"),
    ),
    "atirador": (
        D("1.05"), D("1.14"), D("1.11"), D("1.05"), D("1.10"),
    ),
    "rastreador": (
        D("0.96"), D("0.95"), D("0.96"), D("0.97"), D("0.99"),
    ),
    "conjurador": (
        D("1.05"), D("1.02"), D("0.91"), D("0.94"), D("0.91"),
    ),
    "runico": (
        D("0.94"), D("0.96"), D("0.98"), D("0.96"), D("0.97"),
    ),
    "agoureiro": (
        D("0.97"), D("0.99"), D("0.99"), D("0.99"), D("1.01"),
    ),
    "invocador": (
        D("0.97"), D("0.99"), D("0.98"), D("1.04"), D("1.01"),
    ),
    "guardiao": (
        D("1.01"), D("0.99"), D("1.02"), D("1.07"), D("0.97"),
    ),
    "inquisidor": (
        D("1.00"), D("0.95"), D("0.97"), D("0.93"), D("0.98"),
    ),
}
PVPVE_TEAM_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "bastiao": (
        D("1.03"), D("1.04"), D("1.05"), D("1.09"), D("1.07"),
    ),
    "devastador": (
        D("1.08"), D("1.00"), D("1.01"), D("0.92"), D("0.99"),
    ),
    "carrasco": (
        D("1.03"), D("0.92"), D("0.91"), D("0.96"), D("0.93"),
    ),
    "sabotador": (
        D("1.01"), D("1.05"), D("1.06"), D("1.05"), D("1.10"),
    ),
    "atirador": (
        D("1.05"), D("1.11"), D("1.09"), D("1.09"), D("1.09"),
    ),
    "rastreador": (
        D("0.99"), D("1.00"), D("1.07"), D("0.96"), D("0.99"),
    ),
    "conjurador": (
        D("0.90"), D("0.94"), D("0.79"), D("0.81"), D("0.86"),
    ),
    "runico": (
        D("0.90"), D("1.01"), D("0.96"), D("1.02"), D("1.00"),
    ),
    "agoureiro": (
        D("1.06"), D("1.02"), D("1.07"), D("1.07"), D("1.04"),
    ),
    "invocador": (
        D("1.06"), D("1.04"), D("1.02"), D("1.07"), D("1.02"),
    ),
    "guardiao": (
        D("1.00"), D("0.95"), D("1.03"), D("0.99"), D("0.99"),
    ),
    "inquisidor": (
        D("0.91"), D("0.94"), D("0.98"), D("1.01"), D("0.96"),
    ),
}


PVPVE_LEVELS = (10, 15, 20, 30, 40, 50, 60)
PVPVE_DUEL_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "bastiao": (
        D("1.00"), D("1.04"), D("1.01"), D("1.02"), D("1.06"), D("1.01"),
        D("1.02"),
    ),
    "devastador": (
        D("1.01"), D("1.04"), D("1.04"), D("1.00"), D("1.04"), D("1.05"),
        D("1.00"),
    ),
    "carrasco": (
        D("1.00"), D("0.97"), D("0.91"), D("0.95"), D("0.96"), D("0.97"),
        D("0.97"),
    ),
    "sabotador": (
        D("0.95"), D("1.00"), D("1.03"), D("0.98"), D("0.99"), D("0.99"),
        D("1.02"),
    ),
    "atirador": (
        D("1.01"), D("1.01"), D("1.02"), D("1.00"), D("0.96"), D("0.99"),
        D("0.98"),
    ),
    "rastreador": (
        D("0.98"), D("1.01"), D("0.95"), D("0.99"), D("0.98"), D("0.97"),
        D("0.99"),
    ),
    "conjurador": (
        D("1.05"), D("0.99"), D("0.98"), D("1.02"), D("0.99"), D("0.98"),
        D("1.02"),
    ),
    "runico": (
        D("1.06"), D("1.01"), D("1.01"), D("1.01"), D("1.00"), D("1.00"),
        D("0.99"),
    ),
    "agoureiro": (
        D("0.97"), D("1.02"), D("1.04"), D("0.99"), D("0.99"), D("0.99"),
        D("1.03"),
    ),
    "invocador": (
        D("1.01"), D("0.98"), D("0.98"), D("1.00"), D("1.01"), D("1.00"),
        D("0.98"),
    ),
    "guardiao": (
        D("1.00"), D("0.99"), D("1.03"), D("1.00"), D("1.03"), D("1.05"),
        D("1.00"),
    ),
    "inquisidor": (
        D("0.97"), D("0.95"), D("1.00"), D("1.03"), D("1.00"), D("1.01"),
        D("1.00"),
    ),
}


def pvpve_damage(path: str | None, level: int, team: int = 2) -> Decimal:
    if team == 1 and path in PVPVE_DUEL_DAMAGE:
        return by_level(PVPVE_DUEL_DAMAGE[path], PVPVE_LEVELS, level)
    table = PVPVE_PAIR_DAMAGE if team == 2 else PVPVE_TEAM_DAMAGE
    return by_level(table[path], PVPVE_TEAM_LEVELS, level) if path in table else D(1)


# Cura e Barreira entre jogadores: parte do valor normal. Com mais que isso, as lutas passavam
# de 14 rodadas e a Barreira, que anula um valor fixo por golpe, decidia sozinha vários pares.
PVP_HEALING_RATE = D("0.50")
PVP_BARRIER_RATE = D("0.50")
# O Rúnico refaz a própria Barreira quase todo turno. A 50%, o Bastião (golpes pequenos) não a
# atravessava e perdia até 94% das lutas no Nv.60; o dano do Rúnico compensa em PVP_PATH_DAMAGE.
PVP_RUNICO_BARRIER_RATE = D("0.30")
# Virada: quem está com menos vida que o alvo bate mais forte. O bônus é este valor vezes a
# diferença de vida (em fração do HP Máximo). Sem isso, uma vantagem pequena decide toda luta.
PVP_COMEBACK = D("0.40")

# Cada golpe entre jogadores varia até este valor para mais ou para menos. As lutas duram 8 a 9
# rodadas: sem variação, "cair em 8 ou em 9 golpes" fazia o mesmo lado ganhar quase sempre.
PVP_DAMAGE_SPREAD = D("0.20")


def pvp_comeback(own_fraction: Decimal, target_fraction: Decimal) -> Decimal:
    return D(1) + PVP_COMEBACK * max(D(0), target_fraction - own_fraction)


# --- Queda de 1 Poção de Cura da Região, em % por vitória (Escala v1.0.0 §2.10) -------------
POTION_DROP_CHANCE = {"common": 10, "uncommon": 16, "elite": 50, "boss": 100}

# --- Grupo: quanto o inimigo ganha por jogador além do primeiro ----------------------------
GROUP_HP_STEP = D("0.78")
GROUP_ATTACK_STEP = D("0.40")  # com 0,07 nenhum Grupo perdia; medir com scripts/sim_grupo.py
# Evento com muita gente: HP × N^0,88; ATQ +1,5% por jogador, no máximo +60%.
EVENT_HP_EXPONENT = D("0.88")
EVENT_ATTACK_STEP = D("0.015")
EVENT_ATTACK_CAP = D("0.60")
# Ruptura do Véu com menos de 20 jogadores: menos HP, porque o prazo é de 60 min para 5 lutas e o
# jogo começa com 20 a 30 jogadores no total. Com 5 juntos, 60% do HP.
# Medir com tests/veu_balance.py.
VEU_SMALL_GROUP_HP = D("0.40")
# Ruptura do Véu: os inimigos são do Nv.30. Quem está abaixo dele luta amparado pelo Véu: causa
# mais dano e recebe menos, até VEU_LOW_LEVEL_AID no Nv.10. Sem isso, um grupo do Nv.10 ao 30
# levava de 88 a 145 minutos. Medir com scripts/sim_eventos.py.
VEU_FULL_LEVEL = 30
VEU_LOW_LEVEL_AID = D("2.20")
# Flagelo: até 5 lutadores, HP normal; cada lutador a mais soma 15% do HP base. Sem isso, com 15
# jogadores ele caía em 5 minutos. Medir com tests/flagelo_balance.py.
FLAGELO_BASE_PLAYERS = 5
FLAGELO_HP_PER_EXTRA_PLAYER = D("0.15")
GROUP_MAX_PLAYERS = 4


# Crônica I: (HP, ATQ) de cada Encontro. Os Chefes (capítulos 4 e 8) têm um par por tamanho do
# grupo, 1 a 4, por cima da escala de Campanha. Medir com scripts/sim_chefes.py --modo cronica.
CHRONICLE_ENCOUNTER: dict[str, tuple[tuple[Decimal, Decimal], ...]] = {
    "creature.cr01.repetidor": ((D("1.00"), D("1.25")),),
    "creature.cr01.marcador": ((D("1.10"), D("1.90")),),
    "creature.cr01.guarda_repetida": ((D("0.85"), D("1.30")),),
    "boss.cr01.mestre_de_turno": (
        (D("0.68"), D("0.66")), (D("1.00"), D("1.65")), (D("1.00"), D("2.30")),
        (D("1.05"), D("2.80")),
    ),
    "creature.cr01.carregador_repetido": ((D("1.00"), D("1.70")),),
    "elite.cr01.multidao_repetida": ((D("1.00"), D("1.60")),),
    "elite.cr01.escriba_repetido": ((D("0.90"), D("1.95")),),
    "boss.cr01.o_que_aguarda_resposta": (
        (D("0.95"), D("1.40")), (D("1.15"), D("2.45")), (D("1.20"), D("3.10")),
        (D("1.25"), D("3.60")),
    ),
}


# Perto do Nv. 10 a Poção cobre quase todo o dano: ali o ATQ é maior, e volta a 1 no
# Nv. 30.
CHRONICLE_LOW_LEVELS = (5, 10, 30)
CHRONICLE_LOW_LEVEL_ATTACK = (D("0.95"), D("1.15"), D("1.00"))


def chronicle_encounter_factors(
    creature_id: str, group_size: int = 1, level: int = 30
) -> tuple[Decimal, Decimal]:
    factors = CHRONICLE_ENCOUNTER.get(creature_id)
    if factors is None:
        return D(1), D(1)
    hp, attack = factors[min(group_size, len(factors)) - 1]
    return hp, attack * by_level(CHRONICLE_LOW_LEVEL_ATTACK, CHRONICLE_LOW_LEVELS, level)


# Masmorra: (HP, ATQ) por tamanho inicial do Grupo, 1 a 4, em toda a Masmorra. Nas salas comuns
# nada crescia com o Grupo; no Chefe, multiplica o que GROUP_* já dá. ``scripts/sim_chefes.py``.
DUNGEON_ROOM = (
    (D("0.75"), D("0.75")), (D("1.34"), D("1.23")), (D("1.95"), D("1.57")), (D("2.50"), D("1.80"))
)
DUNGEON_BOSS = (
    (D("0.78"), D("0.78")), (D("1.04"), D("1.10")), (D("1.12"), D("1.22")), (D("1.16"), D("1.23"))
)


# Ajuste (HP, ATQ) de quem entra sozinho em duas Masmorras que saíam da curva: na Cripta ainda
# ninguém tem Caminho, e a Cisterna era a mais fácil de todas.
CRYPT_SOLO = (D("0.88"), D("0.80"))
CISTERN_SOLO = (D("1.08"), D("1.14"))
# Galerias do Vigia, Observatório e Pedreira: sozinho, até quem jogava bem perdia metade das vezes.
HARD_DUNGEON_SOLO = (D("0.96"), D("0.95"))
# As Contradições (a última Masmorra) eram a mais dura em qualquer tamanho de grupo.
CONTRADICTIONS = StatMultipliers(D("0.97"), D("0.95"), D(1), D(1))
# Chefes que derrubavam quase todo mundo só em um tamanho de grupo: (HP, ATQ) por Masmorra e
# número de jogadores. Medido com a Masmorra inteira (fases e apoios) em ``scripts/sim_chefes.py``.
DUNGEON_BOSS_TUNING = {
    ("tdo.galerias", 3): (D("0.975"), D("0.975")),
    ("vde.fosso", 3): (D("0.97"), D("0.97")),
    ("nareth.galerias", 4): (D("0.98"), D("0.98")),
    ("nareth.observatorio", 3): (D("0.90"), D("0.92")),
    ("nareth.observatorio", 4): (D("0.93"), D("0.93")),
    ("varzeas.enfermaria", 1): (D("0.87"), D("0.88")),
    ("altos.pedreira", 3): (D("0.98"), D("0.98")),
    ("altos.pedreira", 4): (D("0.975"), D("0.975")),
    ("altos.bastilha", 4): (D("0.985"), D("0.985")),
    ("confins.contradicoes", 1): (D("0.89"), D("0.89")),
    ("confins.contradicoes", 3): (D("0.98"), D("0.98")),
    ("confins.contradicoes", 4): (D("0.99"), D("1.01")),
}

# Pressão: a partir de certo turno do Chefe, cada turno dele soma ``passo`` ao dano, até
# ``limite`` vezes. Sem ela, quem se cura ou se protege todo turno alongava a luta e nunca
# perdia, por mais que a vida ou o ataque do Chefe mudassem. Vários Chefes de Masmorra já usam
# a de ``dungeons`` (turno 12, 5 vezes 3%); os covis não tinham nenhuma. Só estão aqui os casos
# que precisaram, por covil ou Masmorra e número de jogadores: (turno, limite, passo).
BOSS_PRESSURE = {
    ("story.altos.coracao_colosso", 1): (30, 8, D("0.10")),
    ("story.altos.coracao_colosso", 3): (20, 8, D("0.09")),
    ("story.altos.coracao_colosso", 4): (20, 8, D("0.08")),
    ("story.confins.camara_regencia", 4): (18, 8, D("0.12")),
    ("nareth.galerias", 4): (12, 6, D("0.03")),
    ("confins.contradicoes", 1): (10, 10, D("0.12")),
    ("confins.contradicoes", 4): (12, 3, D("0.03")),
}


def apply_boss_pressure(state, encounter: str, players: int) -> None:
    """Troca a Pressão da luta pela de ``BOSS_PRESSURE``, se houver uma para este caso."""
    pressure = BOSS_PRESSURE.get((encounter, players))
    if pressure is not None:
        state.pressure_start_opportunity, state.pressure_cap, state.pressure_step = pressure


def solo_scale(factors: tuple[Decimal, Decimal], players: int) -> StatMultipliers:
    hp, attack = factors if players == 1 else (D(1), D(1))
    return StatMultipliers(hp, attack, D(1), D(1))


def tuned_boss(scale: StatMultipliers, dungeon: str, players: int) -> StatMultipliers:
    """``scale`` com o ajuste do Chefe desta Masmorra para este número de jogadores."""
    hp, attack = DUNGEON_BOSS_TUNING.get((dungeon, players), (D(1), D(1)))
    own_hp, own_attack, defense, speed = scale.values()
    return StatMultipliers(own_hp * hp, own_attack * attack, defense, speed)


# ATQ a mais do Chefe por espaço de cinto que o nível já permite abrir, do 4º ao 10º.
BELT_SLOT_ATTACK = D("0.02")


def belt_attack(level: int, weight: str = "1") -> Decimal:
    """ATQ a mais do Chefe para compensar as Poções das Regiões altas (cinto, 2026-12-28).

    As Poções de Cura passaram de 22% fixos para até 32%. Com 3 no cinto, a vida total de uma luta
    sobe de 1 + 3 × 22% para 1 + 3 × (cura da Região); ``weight`` diz quanto disso o Chefe
    recupera. Os espaços que o nível abre (Frasco Reforçado, etapa 2) somam ``BELT_SLOT_ATTACK``
    cada um. Ajuste mínimo, medido com ``scripts/sim_chefes.py``: o fino é do balanceamento geral.
    """
    heal = HEAL_BY_GRADE[max(1, min(6, (level + 9) // 10)) - 1]
    extra = BELT_START_SLOTS * (heal - HEAL_BY_GRADE[0])
    healing = D(1) + D(weight) * extra / (1 + BELT_START_SLOTS * HEAL_BY_GRADE[0])
    opened = sum(level >= needed for needed, *_ in BELT_UPGRADES.values())
    return healing * (1 + D(weight) * BELT_SLOT_ATTACK * opened)


# O cinto se enche entre as salas, então quem entra sozinho leva mais Poções do que o antigo
# limite de 6 por Masmorra: da 3ª em diante, até quem joga de forma simples vencia sempre. As
# duas da Região 1 não mudaram com o cinto. Medido com ``scripts/sim_chefes.py``.
DUNGEON_BELT_SOLO_ATTACK = D("1.30")
DUNGEON_BELT_FROM_LEVEL = 11


def dungeon_scale(players: int, *, boss: bool, level: int = 1) -> StatMultipliers:
    hp, attack = (DUNGEON_BOSS if boss else DUNGEON_ROOM)[players - 1]
    if players == 1 and level >= DUNGEON_BELT_FROM_LEVEL:
        attack *= DUNGEON_BELT_SOLO_ATTACK
    return StatMultipliers(hp, attack, D(1), D(1))


def player_scale(players: int) -> StatMultipliers:
    """Escala por número de jogadores: Grupo até 4, Evento a partir de 5."""
    if players < 1:
        raise ValueError("Um encontro precisa de pelo menos um jogador.")
    extra = players - 1
    if players <= GROUP_MAX_PLAYERS:
        hp, attack = D(1) + GROUP_HP_STEP * extra, D(1) + GROUP_ATTACK_STEP * extra
    else:
        hp = D(players) ** EVENT_HP_EXPONENT
        attack = D(1) + min(EVENT_ATTACK_CAP, EVENT_ATTACK_STEP * extra)
    return StatMultipliers(hp, attack, D(1), D(1))


def flagelo_hp_factor(players: int) -> Decimal:
    """Multiplica o HP base do Flagelo pelo número de quem já causou dano a ele."""
    return D(1) + FLAGELO_HP_PER_EXTRA_PLAYER * max(0, players - FLAGELO_BASE_PLAYERS)


def veu_level_aid(level: int) -> Decimal:
    """Fator do dano causado; o recebido é dividido por ele. 1 a partir do Nv.30."""
    missing = min(20, max(0, VEU_FULL_LEVEL - level))
    return D(1) + VEU_LOW_LEVEL_AID * missing / 20


def veu_small_group_hp(players: int) -> Decimal:
    return D(1) - VEU_SMALL_GROUP_HP * D(20 - min(20, max(1, players))) / 15


def encounter_stats(
    level: int,
    category: str,
    *,
    archetype: str = "balanced",
    players: int = 1,
    extra: tuple[StatMultipliers, ...] = (),
) -> CombatStats:
    """HP/ATQ/DEF/AGI prontos para um inimigo novo, com um arredondamento só, no fim."""
    return enemy_stats(
        level, CATEGORY[category], ARCHETYPE[archetype], player_scale(players), *extra
    )
