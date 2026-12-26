"""Recursos de Classe: constantes de jogo e textos da tela Passivas.

Fonte: spec "Recursos de Classe e Menu Passivas" v0.2.0 (Partes 1 e 3) e textos
v0.1.0 (variantes recomendadas). Este módulo não depende do motor de combate: o
combate importa as constantes daqui, e a tela Passivas lê os mesmos números, então
a tela nunca mostra um valor diferente do que o jogo aplica.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

D = Decimal

# --- Trama (Tecelão) ---------------------------------------------------------------
TRAMA_DURATION = 2
TRAMA_BONUS_BASE = D("0.10")
TRAMA_BONUS_MAJOR = D("0.15")  # componente principal do Caminho
TRAMA_BONUS_MINOR = D("0.06")  # outro componente

# --- Presságio (Oráculo) -----------------------------------------------------------
PRESSAGIO_DURATION = 3  # a 1ª Arte volta no 3º turno: com 2, o Presságio sumia antes
PRESSAGIO_BONUS_BASE = D("0.12")
PRESSAGIO_BONUS_AGOUREIRO = D("0.16")  # só o Ofensivo; o Defensivo segue em +12%

# --- Fulgor / Julgamento (Luminar) -------------------------------------------------
LUMINAR_DURATION = 2
LUMINAR_BONUS_BASE = D("0.10")
LUMINAR_BONUS_MAJOR = D("0.15")
LUMINAR_BONUS_MINOR = D("0.06")

# --- Retaliação (Sentinela) --------------------------------------------------------
RETALIATION_DURATION = 1
RETALIATION_BONUS_BASE = D("0.30")  # potência do golpe que consome a Retaliação
GOLPE_DE_RUPTURA_BASE_POWER = D("1.25")
RETALIATION_GOLPE_DE_RUPTURA_POWER_BONUS = D("0.20")  # multiplicativo: 125% -> 150%
RETALIATION_CONTRA_GOLPE_ATTACK_DEBUFF = D("0.10")
_GOLPE_DE_RUPTURA_BOOSTED_POWER = GOLPE_DE_RUPTURA_BASE_POWER * (
    1 + RETALIATION_GOLPE_DE_RUPTURA_POWER_BONUS
)

# --- Mira (Vigia) ------------------------------------------------------------------
MIRA_DURATION = 2
MIRA_BONUS_BASE = D("0.02")  # potência por Mira, sem Caminho ou Rastreador
MIRA_MAX_BASE = 3
MIRA_MAX_ATIRADOR = 4
MIRA_MAX_RASTREADOR = 2
MIRA_RASTREADOR_TARGETS = 3
MIRA_ATIRADOR_PER_PER_STACK = 3
MIRA_ATIRADOR_CRIT = 6

# --- Brecha (Errante) --------------------------------------------------------------
BRECHA_DURATION = 2
BRECHA_BONUS_BASE = D("0.10")
BRECHA_BONUS_CARRASCO = D("0.15")
BRECHA_BONUS_SABOTADOR = D("0.10")
OPORTUNISMO_BONUS = D("0.08")
OPORTUNISMO_BONUS_AMPLIADO = D("0.12")

URDIDURA_LABEL = "Urdidura"


def percent_label(value: Decimal) -> str:
    """``Decimal("0.15")`` -> ``"15%"``."""
    return f"{format((value * 100).normalize(), 'f')}%"


def signed_percent(value: Decimal) -> str:
    return f"+{percent_label(value)}"


def turns_label(count: int) -> str:
    return f"{count} Turno" if count == 1 else f"{count} Turnos"


@dataclass(frozen=True, slots=True)
class ClassResourceInfo:
    """Texto e números de um Recurso de Classe para a tela Passivas."""

    character_class: str
    name: str
    emoji: str
    descriptions: tuple[str, ...]
    generates: str
    consumes: str
    duration: int
    base_bonus: str
    path_bonus: dict[str, str]
    extras: tuple[tuple[str, str, str], ...] = ()
    possessive: str = "o seu"

    def bonus_for(self, selected_path: str | None) -> str:
        """Bônus do Caminho atual; sem Caminho, o bônus base."""
        if selected_path is not None and selected_path in self.path_bonus:
            return self.path_bonus[selected_path]
        return self.base_bonus


_RETALIACAO = ClassResourceInfo(
    character_class="sentinela",
    name="Retaliação",
    emoji="🗡️",
    descriptions=(
        "O Sentinela não foge do impacto: absorve e responde. **Defender** contra um **golpe "
        "direto** acumula a força recebida como **Retaliação**, e o **próximo ataque** a libera "
        "de uma vez. Ela dura "
        f"**{turns_label(RETALIATION_DURATION)}**, então se demorar, se perde. O golpe que a "
        f"consome sai com **{signed_percent(RETALIATION_BONUS_BASE)} de potência** e libera os "
        "efeitos das **Artes e Talentos** que dependem dela.",
    ),
    generates="Defender, reduzindo Dano Direto",
    consumes="Ataque Básico ou Arte de Dano Direto",
    duration=RETALIATION_DURATION,
    base_bonus=f"{signed_percent(RETALIATION_BONUS_BASE)} de potência",
    # Só texto (Opção 1 da spec da Retaliação). O % da Barreira de Fortaleza fica de fora
    # até o autor decidir 4% (GDD) ou 4,4% (código): lacuna L5.
    path_bonus={
        "bastiao": (
            "Barreira de Fortaleza ao Defender; Contra-Golpe: "
            f"-{percent_label(RETALIATION_CONTRA_GOLPE_ATTACK_DEBUFF)} ATQ do alvo"
        ),
        "devastador": (
            "Golpe de Ruptura: "
            f"{percent_label(GOLPE_DE_RUPTURA_BASE_POWER)} → "
            f"{percent_label(_GOLPE_DE_RUPTURA_BOOSTED_POWER)}"
        ),
    },
    possessive="a sua",
)

_MIRA = ClassResourceInfo(
    character_class="vigia",
    name="Mira",
    emoji="🎯",
    descriptions=(
        "Quem vigia aprende a presa. Cada **Dano Direto** que acerta deixa uma **Mira** no "
        f"alvo, e cada Mira dá **{signed_percent(MIRA_BONUS_BASE)} de potência** aos seus golpes "
        "nele. No Caminho do Atirador, ela dá **Precisão (PRE)** e **Crítico**. Cada Mira dura "
        f"**{MIRA_DURATION} turnos**, e o alvo pode carregar até **{MIRA_MAX_BASE} Miras** ao "
        "mesmo tempo. Se o Vigia desvia o olhar por tempo demais, a Mira se apaga.",
    ),
    generates="Dano Direto que acerta",
    consumes="Artes que gastam Miras do alvo",
    duration=MIRA_DURATION,
    base_bonus=(
        f"{signed_percent(MIRA_BONUS_BASE)} de potência por Mira · até {MIRA_MAX_BASE} Miras"
    ),
    path_bonus={
        "atirador": (
            f"Até {MIRA_MAX_ATIRADOR} Miras · +{MIRA_ATIRADOR_PER_PER_STACK}% PRE por "
            f"Mira · +{MIRA_ATIRADOR_CRIT}% CRIT com {MIRA_MAX_ATIRADOR} Miras (Atirador)"
        ),
        "rastreador": (
            f"{signed_percent(MIRA_BONUS_BASE)} de potência por Mira · até "
            f"{MIRA_MAX_RASTREADOR} Miras em até {MIRA_RASTREADOR_TARGETS} alvos (Rastreador)"
        ),
    },
    possessive="a sua",
)

_TRAMA = ClassResourceInfo(
    character_class="tecelao",
    name="Trama",
    emoji="🪄",
    descriptions=(
        "Toda Arte do Tecelão deixa um fio no ar, seja de **dano, Cura ou Barreira**. Uma "
        "**Arte diferente** puxa esse fio e sai fortalecida com "
        f"**{signed_percent(TRAMA_BONUS_BASE)} de potência**. O fio dura "
        f"**{TRAMA_DURATION} turnos**. Repetir a mesma Arte não o aproveita.",
    ),
    generates="Arte de Dano, Cura ou Barreira",
    consumes="Arte Diferente",
    duration=TRAMA_DURATION,
    base_bonus=signed_percent(TRAMA_BONUS_BASE),
    path_bonus={
        "conjurador": (
            f"{signed_percent(TRAMA_BONUS_MAJOR)} dano · "
            f"{signed_percent(TRAMA_BONUS_MINOR)} Cura/Barreira (Conjurador)"
        ),
        "runico": (
            f"{signed_percent(TRAMA_BONUS_MAJOR)} Cura/Barreira · "
            f"{signed_percent(TRAMA_BONUS_MINOR)} dano (Rúnico)"
        ),
    },
    possessive="a sua",
)

_PRESSAGIO = ClassResourceInfo(
    character_class="oraculo",
    name="Presságio",
    emoji="🔮",
    descriptions=(
        "O Oráculo marca o destino de quem enfrenta. Quando uma Arte sua aplica **DoT** ou "
        "**Debuff** num inimigo, ele recebe um **Presságio "
        "ofensivo**, e a sua **próxima Arte** de dano nele pesa mais. Quando uma Arte sua dá "
        "**Barreira** ou **Buff** a um aliado, nasce um **Presságio "
        "defensivo**, e a sua **próxima Arte** de Cura ou Barreira nele sai reforçada. "
        "Ao ser consumido, o "
        f"Presságio dá **{signed_percent(PRESSAGIO_BONUS_BASE)} de potência** à Arte seguinte. "
        f"Ele dura **{PRESSAGIO_DURATION} turnos** e, se ninguém o usar, desaparece.",
    ),
    generates="Ofensivo: Arte com DoT ou Debuff · Defensivo: Arte com Barreira ou Buff",
    consumes="Ofensivo: próxima Arte de dano no alvo · Defensivo: próxima Arte de Cura ou Barreira",
    duration=PRESSAGIO_DURATION,
    base_bonus=signed_percent(PRESSAGIO_BONUS_BASE),
    path_bonus={
        "agoureiro": (
            f"{signed_percent(PRESSAGIO_BONUS_AGOUREIRO)} Ofensivo · "
            f"{signed_percent(PRESSAGIO_BONUS_BASE)} Defensivo (Agoureiro)"
        ),
    },
)

_LUMINAR = ClassResourceInfo(
    character_class="luminar",
    name="Fulgor e Julgamento",
    emoji="☀️",
    descriptions=(
        "A luz do Luminar alterna entre ferir e proteger. Ao **causar dano**, ele acende o "
        "**Fulgor**, e a próxima **Cura ou Barreira** o consome. Ao **curar ou dar Barreira**, "
        "acende o **Julgamento**, e o próximo **dano** o consome. Consumir qualquer um dos dois "
        f"dá **{signed_percent(LUMINAR_BONUS_BASE)} de potência** à Arte seguinte. Cada um dura "
        f"**{LUMINAR_DURATION} turnos**, então quem alterna sempre mantém a luz acesa.",
    ),
    generates="Dano gera Fulgor · Cura ou Barreira gera Julgamento",
    consumes="Fulgor: próxima Cura ou Barreira · Julgamento: próximo dano",
    duration=LUMINAR_DURATION,
    base_bonus=signed_percent(LUMINAR_BONUS_BASE),
    path_bonus={
        "guardiao": (
            f"{signed_percent(LUMINAR_BONUS_MAJOR)} Fulgor · "
            f"{signed_percent(LUMINAR_BONUS_MINOR)} Julgamento (Guardião)"
        ),
        "inquisidor": (
            f"{signed_percent(LUMINAR_BONUS_MINOR)} Fulgor · "
            f"{signed_percent(LUMINAR_BONUS_MAJOR)} Julgamento (Inquisidor)"
        ),
    },
)

_BRECHA = ClassResourceInfo(
    character_class="errante",
    name="Brecha",
    emoji="🔪",
    descriptions=(
        "O Errante fere para abrir caminho. **Veneno, Sangramento ou Debuff** deixam uma "
        "**Brecha** no alvo, e a próxima **Arte de Dano Direto** passa por ela com "
        f"**{signed_percent(BRECHA_BONUS_BASE)} de potência**. A Brecha dura "
        f"**{BRECHA_DURATION} turnos**, e só **uma presa por vez** carrega a abertura.",
    ),
    generates="Arte com DoT ou Debuff",
    consumes="Arte de Dano Direto",
    duration=BRECHA_DURATION,
    base_bonus=signed_percent(BRECHA_BONUS_BASE),
    path_bonus={
        "carrasco": f"{signed_percent(BRECHA_BONUS_CARRASCO)} (Carrasco)",
        "sabotador": f"{signed_percent(BRECHA_BONUS_SABOTADOR)} (Sabotador)",
    },
    extras=(
        ("🎯", "Alvo", "1 Inimigo"),
        (
            "🗡️",
            "Oportunismo",
            f"{signed_percent(OPORTUNISMO_BONUS)} em alvo com DoT/Debuff",
        ),
    ),
    possessive="a sua",
)

# Passivas dos Caminhos: itálico narrativo (variante recomendada B). Sem números:
# os números aparecem no campo Efeito, lidos de ``paths.py``.
PATH_PASSIVE_TEXTS: dict[str, str] = {
    "bastiao": (
        "No Bastião, defender é construir. Aparar um golpe direto e carregar Retaliação "
        "ergue também uma Barreira, e todas as suas Barreiras saem mais firmes."
    ),
    "devastador": (
        "A dor é combustível. Quando um golpe forte atinge o Devastador, sua próxima Arte "
        "de Dano Direto cai com mais força, se ele a usar a tempo."
    ),
    "carrasco": (
        "Contra quem já está caindo, o Carrasco não hesita. Dano Direto em alvo ferido de "
        "morte causa mais Dano Final."
    ),
    "sabotador": (
        "Para o Sabotador, um Debuff curto é só um começo. Os enfraquecimentos que ele "
        "aplica, sem ser controle rígido, duram um turno a mais, até um limite."
    ),
    "atirador": (
        "O Atirador concentra o olhar numa presa. Cada Mira aguça sua pontaria, e a Mira "
        "final abre caminho para o golpe crítico."
    ),
    "rastreador": (
        "O Rastreador conhece mais de uma trilha. Mantém Miras em vários inimigos ao mesmo "
        "tempo, e DoT ou lentidão também deixam o rastro."
    ),
    "conjurador": (
        "O Conjurador entrelaça para ferir. A Trama consumida por uma Arte de dano rende "
        "um bônus maior; por Cura ou Barreira, um bônus menor."
    ),
    "runico": (
        "O Rúnico entrelaça para proteger. A Trama consumida por Cura ou Barreira rende "
        "um bônus maior; por dano, um bônus menor."
    ),
    "agoureiro": (
        "O Agoureiro anuncia desgraças e as vê cumprir. O Presságio Ofensivo consumido "
        "rende um bônus maior; o Defensivo segue como era."
    ),
    "invocador": (
        "O Invocador ganha força na variedade. Usar uma manifestação diferente da "
        "anterior, dentro do prazo, dá um bônus de potência."
    ),
    "guardiao": (
        "O Guardião acende a aurora para quem precisa. O Fulgor consumido numa Cura ou "
        "Barreira rende um bônus maior; o Julgamento em Dano Direto, um bônus menor."
    ),
    "inquisidor": (
        "O Inquisidor acende a luz para condenar. O Julgamento consumido em Dano Direto "
        "rende um bônus maior; o Fulgor em Cura ou Barreira, um bônus menor."
    ),
}

NO_PATH_NOTICE = (
    "Seu Caminho ainda não se revelou. Ele se abre no Nível {level}, e então muda a "
    "forma como {possessive} {resource} age."
)

CLASS_RESOURCES: dict[str, ClassResourceInfo] = {
    info.character_class: info
    for info in (_RETALIACAO, _MIRA, _TRAMA, _PRESSAGIO, _LUMINAR, _BRECHA)
}
