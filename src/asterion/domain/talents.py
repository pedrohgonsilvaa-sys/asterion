"""Authoritative Class Talent metadata and level-gated progression rules."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from decimal import Decimal

TALENT_POINT_LEVELS = (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60)
TALENT_CATEGORIES = ("Pressão", "Resistência", "Técnica")
IMPLEMENTED_TALENT_LEVELS = frozenset({5, 15, 25, 35, 45, 55})


class TalentSelectionError(ValueError):
    """A persisted or proposed Talent selection is not active and legal."""


@dataclass(frozen=True, slots=True)
class TalentDefinition:
    talent_id: str
    character_class: str
    name: str
    level: int
    category: str
    description: str
    attack_percent: Decimal = Decimal(0)
    hp_percent: Decimal = Decimal(0)
    defense_percent: Decimal = Decimal(0)
    agility_percent: Decimal = Decimal(0)
    per_points: Decimal = Decimal(0)
    crit_points: Decimal = Decimal(0)
    evasion_points: Decimal = Decimal(0)
    block_points: Decimal = Decimal(0)


def _slug(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "_".join(
        "".join(char for char in part if char.isascii() and char.isalnum()).lower()
        for part in normalized.split()
    )


# Each tier is ordered Pressure, Resistance, Technique, matching the three
# category branches in the approved 49.5 Class Talent catalog.
_ROWS: dict[str, tuple[tuple[int, tuple[tuple[str, str], ...]], ...]] = {
    "sentinela": (
        (
            5,
            (
                ("Aço Desperto", "+3% ATQ"),
                ("Carne de Pedra", "+4% HP"),
                (
                    "Ritmo de Guarda",
                    "+4% AGI; Retaliação válida concede +10% AGI por 2T.",
                ),
            ),
        ),
        (
            15,
            (
                ("Ponta Revidada", "Ação com Retaliação: +8% PRE."),
                ("Placas Internas", "+5% DEF"),
                (
                    "Guarda Preparada",
                    "Defender que reduz Dano Direto concede Barreira de 4% do HP por 2T.",
                ),
            ),
        ),
        (
            25,
            (
                ("Pressão de Fissuras", "+5% Dano Direto contra alvo com −DEF."),
                ("Firme sob Impacto", "Ação inimiga que remove ≥8% HP concede +10% DEF por 2T."),
                ("Retaliação Persistente", "+1T de duração de Retaliação, sem carga extra."),
            ),
        ),
        (
            35,
            (
                ("Olho de Combate", "+4% CRIT"),
                ("Barreira Densa", "Barreiras recebidas +8%."),
                ("Contrapeso", "Após Retaliação, +4% DEF por 1T."),
            ),
        ),
        (
            45,
            (
                ("Ponta Penetrante", "+4% PRE"),
                ("Postura de Ferro", "Defender +2%"),
                ("Vigília", "Na primeira vez em que fica com ≤50% HP, recebe 1 Retaliação."),
            ),
        ),
        (
            55,
            (
                ("Punição Final", "+8% Dano Direto contra alvo com ≤40% HP."),
                ("Persistência", "Com ≤35% HP, recebe +12% DEF."),
                (
                    "Guarda Íntegra",
                    "Após Defender, próximo Debuff numérico removível antes do próximo turno "
                    "tem magnitude −10%.",
                ),
            ),
        ),
    ),
    "errante": (
        (
            5,
            (
                ("Fio Afiado", "+3% ATQ"),
                ("Passo Prudente", "+4% HP"),
                ("Instinto Rápido", "+8% AGI"),
            ),
        ),
        (
            15,
            (
                ("Brecha Exposta", "Ação com Oportunismo +8% PRE."),
                ("Reflexo", "+2% Esquiva"),
                ("Sangue Frio", "Esquiva bem-sucedida: próximo Dano Direto em 2T +10% CRIT."),
            ),
        ),
        (
            25,
            (
                ("Precisão Cruel", "+4% CRIT"),
                ("Couro Leve", "+5% DEF"),
                ("Passos da Sombra", "Ao aplicar efeito negativo, +10% AGI por 2T."),
            ),
        ),
        (
            35,
            (
                ("Oportunismo Ampliado", "Oportunismo +8%→+12%."),
                ("Sobrevivência", "Com ≤40% HP, recebe +10% DEF."),
                ("Desvio Ofensivo", "Após Esquiva, próximo Dano Direto +8% PRE."),
            ),
        ),
        (
            45,
            (
                ("Fio Perfurante", "+4% PRE"),
                ("Pele Endurecida", "−8% dano de DoT recebido."),
                ("Ritmo Predatório", "Após Oportunismo, +10% AGI por 2T."),
            ),
        ),
        (
            55,
            (
                ("Fim Próximo", "+8% Dano Direto contra alvo com ≤35% HP."),
                ("Primeiro Desvio", "Primeiro Dano Direto recebido no combate −8%."),
                (
                    "Instinto de Fuga",
                    "Na primeira vez com ≤30% HP, +10% Esquiva até o próximo turno.",
                ),
            ),
        ),
    ),
    "vigia": (
        (
            5,
            (
                ("Mão Firme", "+3% ATQ"),
                ("Sobrevivente das Trilhas", "+4% HP"),
                ("Passo do Caçador", "+8% AGI"),
            ),
        ),
        (
            15,
            (
                ("Olho Afiado", "+4% CRIT"),
                ("Postura Vigilante", "+5% DEF"),
                ("Mira Estável", "Mira +1T."),
            ),
        ),
        (
            25,
            (
                ("Perfuração Calculada", "+4% PRE"),
                ("Antecipação", "Primeiro Dano Direto recebido −7%."),
                (
                    "Aquisição Rápida",
                    "Primeiro Dano Direto contra alvo sem Mira gera 1 Mira extra, 1×/alvo/combate.",
                ),
            ),
        ),
        (
            35,
            (
                ("Alvo Exposto", "Com ≥2 Mira, +5% Dano Direto."),
                ("Recuo Instintivo", "Na primeira vez com ≤60% HP, +30% DEF por 4T."),
                ("Visão Persistente", "Ao trocar alvo, preserva 1 Mira no anterior por 1T."),
            ),
        ),
        (
            45,
            (
                ("Ponto Fraco", "Com ≥3 Mira, +6% CRIT."),
                ("Couro de Campo", "−8% dano de DoT recebido."),
                ("Leitura de Movimento", "+4% AGI; ao aplicar −AGI, +10% AGI por 2T."),
            ),
        ),
        (
            55,
            (
                ("Disparo Implacável", "+8% Dano Direto contra alvo com ≤35% HP."),
                ("Último Horizonte", "Com ≤35% HP, recebe +12% DEF."),
                (
                    "Caçada Metódica",
                    "Ao atingir alvo com Mira máxima, próximo Dano Direto em 2T +8% PRE.",
                ),
            ),
        ),
    ),
    "tecelao": (
        (
            5,
            (
                ("Fio Potente", "+3% ATQ"),
                ("Trama Vital", "+4% HP"),
                ("Passo Entre Fios", "+8% AGI"),
            ),
        ),
        (
            15,
            (
                ("Fenda Precisa", "+4% CRIT"),
                ("Véu Denso", "+5% DEF"),
                ("Trama Duradoura", "Janela de consumo de Trama 2→3T."),
            ),
        ),
        (
            25,
            (
                ("Fio Perfurante", "+4% PRE"),
                ("Proteção Tecida", "Barreiras recebidas +8%."),
                ("Alternância Fluida", "Consumir Trama concede +10% AGI por 2T."),
            ),
        ),
        (
            35,
            (
                ("Trama Agressiva", "Trama consumida por dano +4% potência."),
                ("Reforço do Véu", "Enquanto sob Barreira, +10% DEF."),
                ("Fio Persistente", "Primeira Trama que expira sem uso no combate renova por 1T."),
            ),
        ),
        (
            45,
            (
                ("Ruptura Profunda", "+3% Dano Direto; +6% contra alvo com DoT ou Debuff."),
                ("Tecelagem Defensiva", "Primeira Barreira própria no combate +10%."),
                (
                    "Eco de Alternância",
                    "Consumir Trama com Arte diferente concede próximo ataque em 2T +8% PRE.",
                ),
            ),
        ),
        (
            55,
            (
                (
                    "Sobrecarga Controlada",
                    "Dano que consome Trama contra alvo com ≤40% HP recebe +8% potência.",
                ),
                ("Véu de Emergência", "Na primeira vez com ≤30% HP, Barreira de 6% HP por 1T."),
                (
                    "Trama Precisa",
                    "Ofensiva consumida +6% CRIT; Cura/Barreira consumida +4% potência.",
                ),
            ),
        ),
    ),
    "oraculo": (
        (
            5,
            (
                ("Visão Cruel", "+3% ATQ"),
                ("Pressentimento Vital", "+4% HP"),
                ("Passos do Destino", "+8% AGI"),
            ),
        ),
        (
            15,
            (
                ("Presságio Cortante", "Presságio ofensivo consumido +6% PRE."),
                ("Véu Cauteloso", "+5% DEF"),
                ("Sinal Persistente", "Presságio +1T."),
            ),
        ),
        (
            25,
            (
                ("Destino Exposto", "+4% CRIT"),
                ("Antevisão Defensiva", "Enquanto sob Barreira, +10% DEF."),
                ("Leitura dos Sinais", "Ao aplicar Presságio em inimigo, +10% AGI por 2T."),
            ),
        ),
        (
            35,
            (
                ("Profecia Dolorosa", "Presságio ofensivo consumido +4% potência."),
                ("Destino Adiado", "Primeiro Dano Direto recebido −7%."),
                (
                    "Presságio Flexível",
                    "Primeiro Presságio que expira sem uso no combate renova por 1T.",
                ),
            ),
        ),
        (
            45,
            (
                ("Fraqueza Prevista", "+5% Dano Direto contra alvo com Debuff."),
                ("Mente Velada", "Magnitude de Debuff numérico removível recebido −6%."),
                ("Sequência Profética", "Consumir Presságio concede +10% AGI por 2T."),
            ),
        ),
        (
            55,
            (
                ("Fim Anunciado", "+8% Dano Direto contra alvo com ≤35% HP."),
                ("Última Visão", "Na primeira vez com ≤30% HP, Barreira de 6% HP por 1T."),
                (
                    "Sinais Convergentes",
                    "Presságio defensivo consumido +6% potência; ofensivo consumido +6% CRIT.",
                ),
            ),
        ),
    ),
    "luminar": (
        (
            5,
            (
                ("Luz Incisiva", "+3% ATQ"),
                ("Vitalidade Solar", "+4% HP"),
                ("Clarão Ágil", "+8% AGI"),
            ),
        ),
        (
            15,
            (
                ("Julgamento Preciso", "Ofensiva fortalecida por Julgamento +6% CRIT."),
                ("Corpo Consagrado", "+5% DEF"),
                ("Contraluz Persistente", "Fulgor/Julgamento +1T."),
            ),
        ),
        (
            25,
            (
                ("Luz Perfurante", "+4% PRE"),
                ("Égide Densa", "Barreiras aplicadas +8%."),
                ("Alternância Radiante", "Consumir Fulgor/Julgamento concede +10% AGI por 2T."),
            ),
        ),
        (
            35,
            (
                ("Veredito Ardente", "Dano Direto fortalecido por Julgamento +4% potência."),
                ("Cura Prudente", "Cura em alvo com ≤60% HP +25%."),
                (
                    "Ciclo Luminoso",
                    "Primeiro Fulgor/Julgamento que expira sem uso no combate renova por 1T.",
                ),
            ),
        ),
        (
            45,
            (
                ("Punição da Fraqueza", "+5% Dano Direto contra alvo com Cura reduzida."),
                ("Luz Protetora", "Enquanto sob Barreira, +10% DEF."),
                (
                    "Fluxo Restaurador",
                    "Cura ou Barreira que consome Fulgor concede +10% DEF ao alvo por 2T.",
                ),
            ),
        ),
        (
            55,
            (
                ("Sentença Solar", "+8% Dano Direto contra alvo com ≤35% HP."),
                (
                    "Último Alvorecer",
                    "Na primeira vez com ≤30% HP, Cura de 5% HP sem Crit/triggers/bônus.",
                ),
                (
                    "Contraluz Perfeita",
                    "Fulgor consumido em Cura/Barreira +4% potência; Julgamento em Dano Direto "
                    "+6% PRE.",
                ),
            ),
        ),
    ),
}


_STATIC_TALENT_MODIFIERS = {
    "aço desperto": {"attack_percent": Decimal("0.03")},
    "carne de pedra": {"hp_percent": Decimal("0.04")},
    "fio afiado": {"attack_percent": Decimal("0.03")},
    "passo prudente": {"hp_percent": Decimal("0.04")},
    "mão firme": {"attack_percent": Decimal("0.03")},
    "sobrevivente das trilhas": {"hp_percent": Decimal("0.04")},
    "fio potente": {"attack_percent": Decimal("0.03")},
    "trama vital": {"hp_percent": Decimal("0.04")},
    "visão cruel": {"attack_percent": Decimal("0.03")},
    "pressentimento vital": {"hp_percent": Decimal("0.04")},
    "luz incisiva": {"attack_percent": Decimal("0.03")},
    "vitalidade solar": {"hp_percent": Decimal("0.04")},
    "instinto rápido": {"agility_percent": Decimal("0.08")},
    "ritmo de guarda": {"agility_percent": Decimal("0.04")},
    "leitura de movimento": {"agility_percent": Decimal("0.04")},
    "reflexo": {"evasion_points": Decimal("2")},
    "passo do caçador": {"agility_percent": Decimal("0.08")},
    "passo entre fios": {"agility_percent": Decimal("0.08")},
    "passos do destino": {"agility_percent": Decimal("0.08")},
    "clarão ágil": {"agility_percent": Decimal("0.08")},
    "placas internas": {"defense_percent": Decimal("0.05")},
    "precisão cruel": {"crit_points": Decimal("4")},
    "couro leve": {"defense_percent": Decimal("0.05")},
    "perfuração calculada": {"per_points": Decimal("4")},
    "olho afiado": {"crit_points": Decimal("4")},
    "postura vigilante": {"defense_percent": Decimal("0.05")},
    "fenda precisa": {"crit_points": Decimal("4")},
    "véu denso": {"defense_percent": Decimal("0.05")},
    "véu cauteloso": {"defense_percent": Decimal("0.05")},
    "corpo consagrado": {"defense_percent": Decimal("0.05")},
}

# This name is also used by a different Class at a closed tier. Keep its
# modifier attached to the canonical Tecelão ID instead of enabling it by name.
_STATIC_TALENT_MODIFIERS_BY_ID = {
    "talent.tecelao.fio_perfurante": {"per_points": Decimal("4")},
    "talent.oraculo.destino_exposto": {"crit_points": Decimal("4")},
    "talent.luminar.luz_perfurante": {"per_points": Decimal("4")},
    "talent.sentinela.olho_de_combate": {"crit_points": Decimal("4")},
    "talent.sentinela.ponta_penetrante": {"per_points": Decimal("4")},
    "talent.errante.fio_perfurante": {"per_points": Decimal("4")},
}


def _make_catalog() -> tuple[TalentDefinition, ...]:
    definitions: list[TalentDefinition] = []
    for character_class, tiers in _ROWS.items():
        for level, talents in tiers:
            if len(talents) != len(TALENT_CATEGORIES):
                raise RuntimeError(f"Talent tier {character_class}/{level} must have 3 entries")
            for category, (name, description) in zip(TALENT_CATEGORIES, talents, strict=True):
                talent_id = f"talent.{character_class}.{_slug(name)}"
                static = {
                    **_STATIC_TALENT_MODIFIERS.get(name.casefold(), {}),
                    **_STATIC_TALENT_MODIFIERS_BY_ID.get(talent_id, {}),
                }
                definitions.append(
                    TalentDefinition(
                        talent_id,
                        character_class,
                        name,
                        level,
                        category,
                        description,
                        **static,
                    )
                )
    return tuple(definitions)


TALENT_CATALOG = _make_catalog()
TALENT_DEFINITIONS = {definition.talent_id: definition for definition in TALENT_CATALOG}
TALENTS_BY_CLASS = {
    character_class: tuple(
        definition for definition in TALENT_CATALOG if definition.character_class == character_class
    )
    for character_class in _ROWS
}
TALENTS_BY_CLASS_AND_INDEX = {
    character_class: {index: talent for index, talent in enumerate(talents)}
    for character_class, talents in TALENTS_BY_CLASS.items()
}


def talent_points_at_level(level: int) -> int:
    if isinstance(level, bool) or not isinstance(level, int) or not 1 <= level <= 60:
        raise ValueError("Character level must be between 1 and 60.")
    return sum(required <= level for required in TALENT_POINT_LEVELS)


def validate_talent_choices(
    character_class: str,
    level: int,
    choices: tuple[tuple[int, str], ...] | list[tuple[int, str]],
) -> tuple[tuple[int, str], ...]:
    """Validate saved point slots and return their active, implemented choices.

    This codebase has no Legado state or transition yet, so it cannot prove that
    over-budget rows are legitimately dormant after an ascent. Such rows are
    rejected without deleting them; a future Legado implementation must add an
    explicit authority for dormant slots before they can be accepted here.
    """
    available_points = talent_points_at_level(level)
    if not isinstance(choices, (tuple, list)):
        raise TalentSelectionError("Talent choices must be a sequence.")
    seen_slots: set[int] = set()
    seen_talents: set[str] = set()
    active: list[tuple[int, str]] = []
    for choice in choices:
        if not isinstance(choice, (tuple, list)) or len(choice) != 2:
            raise TalentSelectionError("Invalid Talent choice record.")
        slot, talent_id = choice
        if (
            isinstance(slot, bool)
            or not isinstance(slot, int)
            or not 1 <= slot <= len(TALENT_POINT_LEVELS)
            or slot > available_points
            or not isinstance(talent_id, str)
            or not talent_id
            or slot in seen_slots
            or talent_id in seen_talents
        ):
            raise TalentSelectionError("Invalid or duplicate Talent choice.")
        definition = TALENT_DEFINITIONS.get(talent_id)
        if (
            definition is None
            or definition.character_class != character_class
            or definition.level > level
            or definition.level not in IMPLEMENTED_TALENT_LEVELS
        ):
            raise TalentSelectionError("Talent choice is not eligible for this character.")
        seen_slots.add(slot)
        seen_talents.add(talent_id)
        active.append((slot, talent_id))
    return tuple(active)


def validate_active_talent_ids(
    character_class: str,
    level: int,
    talent_ids: tuple[str, ...] | list[str],
) -> tuple[str, ...]:
    """Validate IDs entering static attributes or a combat snapshot."""
    available_points = talent_points_at_level(level)
    if not isinstance(talent_ids, (tuple, list)) or len(talent_ids) > available_points:
        raise TalentSelectionError("Active Talent count exceeds available points.")
    if any(not isinstance(talent_id, str) or not talent_id for talent_id in talent_ids):
        raise TalentSelectionError("Invalid active Talent ID.")
    if len(set(talent_ids)) != len(talent_ids):
        raise TalentSelectionError("Duplicate active Talent ID.")
    for talent_id in talent_ids:
        definition = TALENT_DEFINITIONS.get(talent_id)
        if (
            definition is None
            or definition.character_class != character_class
            or definition.level > level
            or definition.level not in IMPLEMENTED_TALENT_LEVELS
        ):
            raise TalentSelectionError("Active Talent is not eligible for this character.")
    return tuple(talent_ids)


def active_talent_ids(
    character_class: str,
    level: int,
    choices: tuple[tuple[int, str], ...] | list[tuple[int, str]],
) -> tuple[str, ...]:
    return tuple(talent_id for _, talent_id in validate_talent_choices(
        character_class, level, choices
    ))


def static_talent_modifiers(
    character_class: str,
    level: int,
    talent_ids: tuple[str, ...] | list[str],
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    definitions = [
        TALENT_DEFINITIONS[talent_id]
        for talent_id in validate_active_talent_ids(character_class, level, talent_ids)
    ]
    return _static_talent_modifier_totals(definitions)


def static_talent_secondary_modifiers(
    character_class: str,
    level: int,
    talent_ids: tuple[str, ...] | list[str],
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    """Return validated static PER, Crit, Evasion, and Block point bonuses."""
    definitions = [
        TALENT_DEFINITIONS[talent_id]
        for talent_id in validate_active_talent_ids(character_class, level, talent_ids)
    ]
    return _static_talent_secondary_modifier_totals(definitions)


def _static_talent_modifier_totals(
    definitions: tuple[TalentDefinition, ...] | list[TalentDefinition],
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    """Sum static effects after an authority has selected the definitions.

    This lower-level helper deliberately does not decide eligibility. The public
    runtime path must use ``static_talent_modifiers`` above, which validates the
    saved choices before any modifier reaches attribute composition.
    """
    return (
        sum((definition.attack_percent for definition in definitions), Decimal(0)),
        sum((definition.hp_percent for definition in definitions), Decimal(0)),
        sum((definition.defense_percent for definition in definitions), Decimal(0)),
        sum((definition.agility_percent for definition in definitions), Decimal(0)),
    )


def _static_talent_secondary_modifier_totals(
    definitions: tuple[TalentDefinition, ...] | list[TalentDefinition],
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    """Sum secondary percentage-point effects after controlled test selection."""
    return (
        sum((definition.per_points for definition in definitions), Decimal(0)),
        sum((definition.crit_points for definition in definitions), Decimal(0)),
        sum((definition.evasion_points for definition in definitions), Decimal(0)),
        sum((definition.block_points for definition in definitions), Decimal(0)),
    )
