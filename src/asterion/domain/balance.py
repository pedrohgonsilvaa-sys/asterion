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


# --- Personagem montado: joias, Caminho, Talentos e raridade ---------------------------------
# As criaturas foram medidas contra o kit Comum sem nada disso. Do Nv.5 ao Nv.12 o jogador
# completa o equipamento, e o inimigo do Desbravar acompanha: (nível, dano, HP). Entre dois
# níveis varia aos poucos. Medir com ``scripts/sim_jogador_real.py``.
FIELD_LEVELS = (4, 8, 12, 60)
FIELD_DAMAGE = (D("1.00"), D("1.40"), D("1.36"), D("1.32"))
FIELD_HP = (D("1.00"), D("1.10"), D("1.18"), D("1.18"))


def region_damage_factor(level: int) -> Decimal:
    """Dano de quem se encontra no Desbravar: personagem montado × fim de Região."""
    progress = D((level - 1) % REGION_LEVELS) / (REGION_LEVELS - 1)
    # Nas Terras do Ocaso o inimigo passa do nível do jogador: o reforço só pesa após o Nv.7.
    curve = 4 if level <= REGION_LEVELS else 2
    ramp = D(1) + REGION_END_DAMAGE * progress**curve
    return ramp * _by_level(FIELD_DAMAGE, FIELD_LEVELS, level)


def field_hp_factor(level: int) -> Decimal:
    """HP de quem se encontra no Desbravar, pelo mesmo motivo de ``FIELD_DAMAGE``."""
    return _by_level(FIELD_HP, FIELD_LEVELS, level)


# --- Leitura do golpe avisado --------------------------------------------------------------
# Defender um golpe Preparado abre a guarda do inimigo: o próximo golpe sai mais forte.
CONTRA_ATAQUE_BONUS = D("0.60")

# --- PvP: potência do Dano Direto por Classe, só entre jogadores ---------------------------
# Um valor por nível de PVP_LEVELS; entre dois níveis, varia aos poucos. As Classes ganham Artes
# em níveis diferentes, então um número só não serve do Nv.1 ao Nv.60.
PVP_LEVELS = (1, 5, 10, 20, 25, 30, 45, 50, 60)
PVP_CLASS_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "sentinela": (
        D("1.05"), D("1.12"), D("1.13"), D("1.08"), D("1.16"), D("1.16"),
        D("1.18"), D("1.21"), D("1.22"),
    ),
    "errante": (
        D("1.08"), D("0.84"), D("0.86"), D("0.99"), D("0.96"), D("0.98"),
        D("1.02"), D("0.96"), D("1.06"),
    ),
    "vigia": (
        D("0.93"), D("1.00"), D("1.01"), D("1.04"), D("0.92"), D("1.02"),
        D("1.00"), D("0.91"), D("0.94"),
    ),
    "tecelao": (
        D("0.94"), D("0.97"), D("1.07"), D("0.89"), D("0.92"), D("0.87"),
        D("0.88"), D("0.98"), D("0.91"),
    ),
    "oraculo": (
        D("1.01"), D("1.07"), D("1.00"), D("1.16"), D("1.10"), D("1.10"),
        D("1.08"), D("1.11"), D("1.07"),
    ),
    "luminar": (
        D("1.02"), D("1.04"), D("0.96"), D("0.87"), D("0.95"), D("0.91"),
        D("0.89"), D("0.89"), D("0.85"),
    ),
}


# Quem já escolheu Caminho multiplica também por este valor (Nv. de PVP_PATH_LEVELS).
# Medir com scripts/sim_caminhos.py --pvp; calibrar com --calibrar.
PVP_PATH_LEVELS = (10, 15, 20, 25, 30, 45, 50, 60)
PVP_PATH_DAMAGE: dict[str, tuple[Decimal, ...]] = {
    "bastiao": (
        D("1.01"), D("0.83"), D("0.84"), D("0.90"), D("0.87"), D("1.04"),
        D("0.87"), D("0.87"),
    ),
    "devastador": (
        D("0.94"), D("0.85"), D("0.84"), D("0.80"), D("0.78"), D("0.83"),
        D("0.82"), D("0.77"),
    ),
    "carrasco": (
        D("0.89"), D("1.11"), D("1.04"), D("0.85"), D("0.86"), D("0.86"),
        D("0.87"), D("0.76"),
    ),
    "sabotador": (
        D("0.88"), D("0.98"), D("0.93"), D("0.98"), D("0.97"), D("0.87"),
        D("0.99"), D("0.96"),
    ),
    "atirador": (
        D("0.95"), D("0.97"), D("0.90"), D("1.03"), D("0.88"), D("0.90"),
        D("0.98"), D("1.02"),
    ),
    "rastreador": (
        D("0.99"), D("1.06"), D("0.97"), D("1.00"), D("0.96"), D("0.98"),
        D("1.15"), D("1.13"),
    ),
    "conjurador": (
        D("1.02"), D("1.07"), D("1.16"), D("1.11"), D("1.10"), D("1.10"),
        D("1.00"), D("1.04"),
    ),
    "runico": (
        D("1.07"), D("0.94"), D("1.10"), D("1.10"), D("1.06"), D("0.99"),
        D("1.02"), D("1.09"),
    ),
    "agoureiro": (
        D("1.01"), D("0.96"), D("0.95"), D("1.02"), D("0.99"), D("1.11"),
        D("1.01"), D("0.94"),
    ),
    "invocador": (
        D("1.02"), D("1.06"), D("0.95"), D("1.09"), D("1.07"), D("0.86"),
        D("0.88"), D("0.97"),
    ),
    "guardiao": (
        D("1.14"), D("1.09"), D("1.15"), D("1.11"), D("1.28"), D("1.30"),
        D("1.25"), D("1.32"),
    ),
    "inquisidor": (
        D("1.13"), D("1.14"), D("1.32"), D("1.13"), D("1.35"), D("1.37"),
        D("1.35"), D("1.28"),
    ),
}


def _by_level(values: tuple[Decimal, ...], anchors: tuple[int, ...], level: int) -> Decimal:
    for index in range(1, len(anchors)):
        low, high = anchors[index - 1], anchors[index]
        if level <= high:
            progress = D(max(0, level - low)) / (high - low)
            return values[index - 1] + (values[index] - values[index - 1]) * progress
    return values[-1]


def pvp_damage(character_class: str | None, path: str | None, level: int) -> Decimal:
    """Fator do Dano Direto entre jogadores: Classe × Caminho, no nível de quem ataca."""
    factor = D(1)
    if character_class in PVP_CLASS_DAMAGE:
        factor = _by_level(PVP_CLASS_DAMAGE[character_class], PVP_LEVELS, level)
    if path in PVP_PATH_DAMAGE:
        factor *= _by_level(PVP_PATH_DAMAGE[path], PVP_PATH_LEVELS, level)
    return factor


PVP_HEALING_RATE = D("0.75")

# --- Queda de 1 Poção de Cura da Região, em % por vitória (Escala v1.0.0 §2.10) -------------
POTION_DROP_CHANCE = {"common": 5, "uncommon": 8, "elite": 25, "boss": 60}

# --- Grupo: quanto o inimigo ganha por jogador além do primeiro ----------------------------
GROUP_HP_STEP = D("0.78")
GROUP_ATTACK_STEP = D("0.40")  # com 0,07 nenhum Grupo perdia; medir com scripts/sim_grupo.py
# Evento com muita gente: HP × N^0,88; ATQ +1,5% por jogador, no máximo +60%.
EVENT_HP_EXPONENT = D("0.88")
EVENT_ATTACK_STEP = D("0.015")
EVENT_ATTACK_CAP = D("0.60")
GROUP_MAX_PLAYERS = 4


# Masmorra: (HP, ATQ) por tamanho inicial do Grupo, 1 a 4, em toda a Masmorra. Nas salas comuns
# nada crescia com o Grupo; no Chefe, multiplica o que GROUP_* já dá. ``scripts/sim_chefes.py``.
DUNGEON_ROOM = (
    (D("0.76"), D("0.76")), (D("1.35"), D("1.25")), (D("1.95"), D("1.57")), (D("2.50"), D("1.80"))
)
DUNGEON_BOSS = (
    (D("0.80"), D("0.80")), (D("1.05"), D("1.12")), (D("1.12"), D("1.22")), (D("1.20"), D("1.28"))
)


def dungeon_scale(players: int, *, boss: bool) -> StatMultipliers:
    hp, attack = (DUNGEON_BOSS if boss else DUNGEON_ROOM)[players - 1]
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
