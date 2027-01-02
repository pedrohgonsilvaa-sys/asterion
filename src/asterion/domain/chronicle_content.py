"""Playable content of Crônica I: NPC talks, Leituras and Desbravar results.

Source: ``ASTERION_CRONICA_I_ECOS_DA_CONVERGENCIA_v0_2_PROPOSTA.md`` §0.2, §0.3, §2 and §8.
The proposal fixes who, where and how many; the short lines below were written from
its chapter summaries and are listed in HANDOFF.md for the author's review.

Spoiler rules (§0.2): base and mirror texts name only C0 terms. A mirror text never
names a person or place of a Region the character has not reached; layer complements
are separate and shown only with the matching flag.

Weights confirmed by the author (2026-11-09): while a chapter result is pending in a
Local it takes the whole Narrativo category; the Vestígio has weight 100 there.
"""

from __future__ import annotations

from dataclasses import dataclass

from asterion.domain.altos_bastilha_dungeon import ALTOS_BASTILHA_FAMILY_ID
from asterion.domain.altos_pedreira_dungeon import ALTOS_PEDREIRA_FAMILY_ID
from asterion.domain.chronicle import Layer
from asterion.domain.chronicle_flow import scenes
from asterion.domain.dungeons import CRYPT_FAMILY_ID
from asterion.domain.road import (
    ALTOS_BASTILHA_LOCATION,
    ALTOS_ESCARPA_LOCATION,
    ALTOS_PEDREIRAS_LOCATION,
    ALTOS_PONTES_LOCATION,
    BOSQUE_LOCATION,
    CHARNECA_LOCATION,
    CONFINS_ESTRADAS_AUSENTES_LOCATION,
    CONFINS_FRATURAS_LIMIAR_LOCATION,
    CONFINS_MARCHA_LOCATION,
    CONFINS_NO_CENTRAL_LOCATION,
    NARETH_CAMPINAS_LOCATION,
    NARETH_CAMPOS_LOCATION,
    NARETH_CANAIS_LOCATION,
    NARETH_OBSERVATORIO_LOCATION,
    ROAD_LOCATION,
    RUINS_LOCATION,
    VARZEAS_BREJOS_LOCATION,
    VARZEAS_DIQUES_LOCATION,
    VARZEAS_GALERIAS_LOCATION,
    VARZEAS_HORTOS_LOCATION,
    VDE_BAIXIOS_LOCATION,
    VDE_CLAUSTRO_LOCATION,
    VDE_GARGANTA_LOCATION,
    VDE_MATA_LOCATION,
)
from asterion.domain.tdo_galleries import GALLERIES_FAMILY_ID
from asterion.domain.varzeas_dungeons import (
    VARZEAS_CISTERN_FAMILY_ID,
    VARZEAS_INFIRMARY_FAMILY_ID,
)
from asterion.domain.vde_fosso import FOSSO_FAMILY_ID
from asterion.domain.vde_santuario import SANCTUARY_FAMILY_ID

DESBRAVAR_GUARANTEE_ATTEMPT = 3  # GDD §49.15: mandatory content is protected for 3 attempts.
VESTIGIO_WEIGHT = 100
CHAPTER_RESULT_WEIGHT = 100  # Alone in its category, so the value does not change the odds.
RESULT_PREFIX = "dsc_cr01_"
VESTIGIO_RESULT = "dsc_cr01_vestigio"
VESTIGIO_SOURCE = "rep_cr01_desbravar"
# §0.3.4: Desbravar in the LR replaces the Masmorra while none is released (same points).
DEEP_VESTIGIO_RESULT = "dsc_cr01_vestigio_profundo"


@dataclass(frozen=True, slots=True)
class RegionInfo:
    name: str
    min_level: int
    hub: str
    coordinator: str
    registrar: str
    locals: tuple[str, ...]  # Locals with Desbravar, least to most advanced.


OCASO = "Terras do Ocaso"
VALES = "Vales dos Enforcados"
NARETH = "Planícies de Nareth"
VARZEAS = "Várzeas Carmesins"
ALTOS = "Altos Cinéreos"
CONFINS = "Confins do Véu"

REGIONS: tuple[RegionInfo, ...] = (
    RegionInfo(
        OCASO,
        1,
        "Refúgio do Ocaso",
        "Alda Veyr",
        "Alda Veyr",
        (ROAD_LOCATION, CHARNECA_LOCATION, BOSQUE_LOCATION, RUINS_LOCATION),
    ),
    RegionInfo(
        VALES,
        11,
        "Vigília do Vale",
        "Dara Venn",
        "Iven Raal",
        (
            VDE_GARGANTA_LOCATION,
            VDE_MATA_LOCATION,
            VDE_BAIXIOS_LOCATION,
            VDE_CLAUSTRO_LOCATION,
        ),
    ),
    RegionInfo(
        NARETH,
        21,
        "Posto de Nareth",
        "Nera Voss",
        "Talen Orm",
        (
            NARETH_CAMPINAS_LOCATION,
            NARETH_CANAIS_LOCATION,
            NARETH_CAMPOS_LOCATION,
            NARETH_OBSERVATORIO_LOCATION,
        ),
    ),
    RegionInfo(
        VARZEAS,
        31,
        "Porto da Salmoura",
        "Sera Morn",
        "Ilyan Korr",
        (
            VARZEAS_DIQUES_LOCATION,
            VARZEAS_BREJOS_LOCATION,
            VARZEAS_HORTOS_LOCATION,
            VARZEAS_GALERIAS_LOCATION,
        ),
    ),
    RegionInfo(
        ALTOS,
        41,
        "Abrigo do Peso",
        "Rava Kern",
        "Sel Ardan",
        (
            ALTOS_ESCARPA_LOCATION,
            ALTOS_PONTES_LOCATION,
            ALTOS_PEDREIRAS_LOCATION,
            ALTOS_BASTILHA_LOCATION,
        ),
    ),
    RegionInfo(
        CONFINS,
        51,
        "Último Refúgio",
        "Sera Nol",
        "Roven Pell",
        (
            CONFINS_MARCHA_LOCATION,
            CONFINS_ESTRADAS_AUSENTES_LOCATION,
            CONFINS_FRATURAS_LIMIAR_LOCATION,
            CONFINS_NO_CENTRAL_LOCATION,
        ),
    ),
)
REGIONS_BY_NAME: dict[str, RegionInfo] = {region.name: region for region in REGIONS}

# Chapters 1 and 8 have no focus: they always happen in the Região de Ressonância.
CHAPTER_FOCUS: dict[int, str] = {2: OCASO, 3: VALES, 4: NARETH, 5: VARZEAS, 6: ALTOS, 7: CONFINS}


@dataclass(frozen=True, slots=True)
class Complement:
    layer: Layer
    text: str


@dataclass(frozen=True, slots=True)
class NpcStep:
    role: str  # 'coordinator' or 'registrar'
    text: str  # ``{npc}`` is the speaker
    mirror: str | None = None  # None when the chapter has no focus Region
    complement: Complement | None = None


@dataclass(frozen=True, slots=True)
class ReadingPoint:
    point_id: str
    label: str
    text: str
    mirror_label: str | None = None
    mirror_text: str | None = None


@dataclass(frozen=True, slots=True)
class DesbravarStep:
    result_id: str
    text: str
    mirror: str | None = None
    complement: Complement | None = None


def _text(screen: list[list[str]]) -> str:
    """A tela aprovada como texto corrido; a fala começa com travessão."""
    return "\n\n".join(line.replace("{npc}", "{npc}") for _kind, line in screen)


# Quem chama em cada capítulo (desenho de 2027-01-02): (objetivo de entrega, papel).
_DELIVERIES = (
    ("cap_01_obj_01", "registrar"),
    ("cap_02_obj_03", "registrar"),
    ("cap_03_obj_01", "coordinator"),
    ("cap_04_obj_02", "registrar"),
    ("cap_05_obj_01", "coordinator"),
    ("cap_06_obj_01", "registrar"),
    ("cap_07_obj_02", "registrar"),
    ("cap_08_obj_01", "coordinator"),
)
_COMPLEMENTS: dict[str, Complement] = {
    "cap_04_obj_02": Complement(
            Layer.C2,
            "Para quem sabe o que as Âncoras faziam, o desvio parece uma comparação de "
            "referências que não recebe resposta.",
        ),
    "cap_05_obj_01": Complement(
            Layer.H,
            "Os protocolos que ainda operam nas instalações Hemaris reagem como se aguardassem "
            "instrução de fora. Isso não diz nada sobre os Hemários de hoje.",
        ),
    "cap_06_obj_01": Complement(
            Layer.C3, "A ordem é uma etapa da Convergência interrompida na noite da Ruptura."
        ),
    "cap_07_obj_02": Complement(
            Layer.C4,
            "A origem está no Nó Central; a etapa pendente é o último passo de coordenação que "
            "nunca foi confirmado.",
        ),
    "cap_02_obj_01": Complement(Layer.C1, "O pulso é mais forte perto da Âncora do Poente."),
}

NPC_STEPS: dict[str, NpcStep] = {
    objective_id: NpcStep(
        role,
        _text(scenes()[chapter]["delivery"]["before"]),
        complement=_COMPLEMENTS.get(objective_id),
    )
    for chapter, (objective_id, role) in enumerate(_DELIVERIES, 1)
}

# (capítulo, ids das leituras), na ordem dos botões aprovados.
_READING_IDS = {
    "cap_01_obj_03": (1, ("lei_cr01_c01_a", "lei_cr01_c01_b", "lei_cr01_c01_c")),
    "cap_03_obj_02": (3, ("lei_cr01_c03_a", "lei_cr01_c03_b", "lei_cr01_c03_c")),
    "cap_05_obj_02": (5, ("lei_cr01_c05_a", "lei_cr01_c05_b", "lei_cr01_c05_c")),
}


def _point(point_id: str, point: dict) -> ReadingPoint:
    return ReadingPoint(
        point_id,
        point["label"],
        "\n\n".join(point["region"]),
        point["mirror_label"],
        "\n\n".join(point["mirror"]),
    )


def _witnessed(letter: str, point: dict) -> tuple[ReadingPoint, ReadingPoint]:
    """Capítulo 7: cada Leitura é confirmada em 2 pontos."""
    name = point["label"]
    second = "\n\n".join(point["second"])
    return tuple(
        ReadingPoint(
            f"lei_cr01_c07_{letter}{number}",
            f"{name} · {number}ª testemunha",
            first if number == 1 else second,
            f"{name} · {number}ª testemunha",
            mirror if number == 1 else second,
        )
        for number, first, mirror in (
            (1, "\n\n".join(point["region"]), "\n\n".join(point["mirror"])),
            (2, second, second),
        )
    )


READING_STEPS: dict[str, tuple[ReadingPoint, ...]] = {
    objective_id: tuple(
        _point(point_id, point)
        for point_id, point in zip(ids, scenes()[chapter]["readings"]["points"], strict=True)
    )
    for objective_id, (chapter, ids) in _READING_IDS.items()
}
READING_STEPS["cap_07_obj_01"] = tuple(
    item
    for letter, point in zip("abcd", scenes()[7]["readings"]["points"], strict=True)
    for item in _witnessed(letter, point)
)

_DISCOVERIES = (
    (1, "cap_01_obj_02", "dsc_cr01_c01_pulso"),
    (2, "cap_02_obj_01", "dsc_cr01_c02_marcas"),
    (3, "cap_03_obj_05", "dsc_cr01_c03_corda"),
    (4, "cap_04_obj_01", "dsc_cr01_c04_marcos"),
    (5, "cap_05_obj_05", "dsc_cr01_c05_agua"),
    (6, "cap_06_obj_02", "dsc_cr01_c06_ordem"),
    (7, "cap_07_obj_05", "dsc_cr01_c07_traco"),
    (8, "cap_08_obj_02", "dsc_cr01_c08_ultima_leitura"),
)
DESBRAVAR_STEPS: dict[str, DesbravarStep] = {
    objective_id: DesbravarStep(
        result_id,
        _text(scenes()[chapter]["discovery"]["region"]),
        _text(scenes()[chapter]["discovery"]["mirror"]),
        _COMPLEMENTS.get(objective_id),
    )
    for chapter, objective_id, result_id in _DISCOVERIES
}
DESBRAVAR_OBJECTIVES: dict[str, str] = {
    step.result_id: objective_id for objective_id, step in DESBRAVAR_STEPS.items()
}

VESTIGIO_TEXT = (
    "Um resto de pulso corre pela pedra e some. Nada que valha um relatório inteiro, mas você "
    "anota a hora e o lugar para os registradores."
)


# §0.3.4 and §2: in focus, a Masmorra objective takes one of the two Masmorras of the
# focus Region; in mirror, any Masmorra with Estável released.
DUNGEON_FOCUS: dict[str, tuple[str, str]] = {
    "cap_02_obj_04": (GALLERIES_FAMILY_ID, CRYPT_FAMILY_ID),
    "cap_03_obj_03": (SANCTUARY_FAMILY_ID, FOSSO_FAMILY_ID),
    "cap_05_obj_04": (VARZEAS_CISTERN_FAMILY_ID, VARZEAS_INFIRMARY_FAMILY_ID),
    "cap_06_obj_03": (ALTOS_BASTILHA_FAMILY_ID, ALTOS_PEDREIRA_FAMILY_ID),
}

DEEP_VESTIGIO_TEXT = (
    "Sob o chão do Local, o pulso volta mais fundo do que de costume, como se viesse de "
    "salas que você ainda não abriu. Você marca a profundidade e a hora para os registradores."
)


def is_chronicle_result(result_id: str | None) -> bool:
    return bool(result_id) and str(result_id).startswith(RESULT_PREFIX)


def with_complement(text: str, complement: Complement | None, layers: frozenset[Layer]) -> str:
    if complement is None or complement.layer not in layers:
        return text
    return f"{text}\n\n{complement.text}"
