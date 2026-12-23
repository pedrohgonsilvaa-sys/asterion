"""Números centrais de balanceamento. Mude aqui, e o jogo inteiro acompanha.

Este módulo só tem números e contas puras. Um evento novo não precisa inventar vida nem
ataque: basta pedir ``encounter_stats(nível, categoria, jogadores=...)``.

Como medir depois de mudar um número (nenhum usa banco):
- ``scripts/sim_desbravar.py``: lutas solo, em todas as regiões;
- ``scripts/sim_pvp.py``: jogador contra jogador, todas as Classes.

Metas de derrota no solo: só atacando 24 a 44%; usando Arte e Poção 15 a 35%.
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

# --- Leitura do golpe avisado --------------------------------------------------------------
# Defender um golpe Preparado abre a guarda do inimigo: o próximo golpe sai mais forte.
CONTRA_ATAQUE_BONUS = D("0.60")

# --- PvP: potência do Dano Direto por Classe, só entre jogadores ---------------------------
PVP_CLASS_DAMAGE = {
    "sentinela": D("1.13"),
    "errante": D("0.97"),
    "vigia": D("0.99"),
    "tecelao": D("0.88"),
    "oraculo": D("1.10"),
    "luminar": D("0.96"),
}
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
