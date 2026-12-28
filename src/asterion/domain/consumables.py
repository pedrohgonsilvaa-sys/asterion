"""Canonical catalog and policy for global and regional Consumables."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal
from enum import StrEnum
from types import MappingProxyType

# Força dos frascos por Grau (= Região, 1 a 6), aprovada pelo autor em 2026-12-28
# (``docs/specs/ASTERION_ITENS_CINTO_E_OFICIOS_v0.2.0_PARA_APROVACAO.md`` §2).
HEAL_BY_GRADE = tuple(Decimal(value) for value in ("0.22", "0.24", "0.26", "0.28", "0.30", "0.32"))
# A Proteção divide a recarga com a Cura: compensa quando se antecipa a um golpe forte.
BARRIER_BY_GRADE = tuple(
    Decimal(value) for value in ("0.20", "0.22", "0.24", "0.26", "0.28", "0.30")
)
# Limpar um efeito custa o turno; a cura pequena faz o Antídoto e a Purificação valerem a pena.
CLEANSE_HEAL_BY_GRADE = tuple(
    Decimal(value) for value in ("0.10", "0.11", "0.12", "0.13", "0.14", "0.15")
)
DISPEL_BY_GRADE = (1, 1, 1, 2, 2, 2)
WARD_BY_GRADE = (1, 1, 1, 1, 2, 2)
# Nível em que cada Região começa: o mínimo para usar o frasco dela.
LEVEL_BY_GRADE = (1, 11, 21, 31, 41, 51)

# Cinto de frascos: começa com 3 espaços; os itens que abrem os outros vêm na etapa 2.
BELT_START_SLOTS = 3
BELT_MAX_SLOTS = 10
# PvP: frascos por luta e, dentro deles, quantos podem curar.
PVP_CONSUMABLE_LIMIT = 3
PVP_HEALING_LIMIT = 1


class ConsumableFamily(StrEnum):
    HEALING = "healing"
    PURIFICATION = "purification"
    ANTIDOTE = "antidote"
    VIGOR = "vigor"
    PROTECTION = "protection"
    DISPELLER = "dispeller"
    WARDING = "warding"


class UseContext(StrEnum):
    COMBAT_PVE = "combat_pve"
    OUT_OF_COMBAT = "out_of_combat"


class ConsumableTarget(StrEnum):
    SELF = "self"
    SELF_NEGATIVE_EFFECT = "self_negative_effect"
    SELF_DOT = "self_dot"
    ENEMY_POSITIVE_EFFECT = "enemy_positive_effect"


@dataclass(frozen=True, slots=True)
class RecipeIngredient:
    name: str
    quantity: int


@dataclass(frozen=True, slots=True)
class ConsumableRecipe:
    profession_level: int
    ingredients: tuple[RecipeIngredient, ...]
    crown_cost: int


@dataclass(frozen=True, slots=True)
class ConsumableFamilyPolicy:
    family: ConsumableFamily
    minimum_grade: int
    use_context: UseContext
    target: ConsumableTarget
    cooldown_group: str | None
    round_eligible: bool
    effect_metadata: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ConsumableDefinition:
    id: str
    family: ConsumableFamily
    name: str
    grade: int
    region: str | None
    use_context: UseContext
    target: ConsumableTarget
    cooldown_group: str | None
    round_eligible: bool
    effect_metadata: tuple[str, ...]
    recipe: ConsumableRecipe

    @property
    def required_level(self) -> int:
        return LEVEL_BY_GRADE[self.grade - 1]

    @property
    def heal_fraction(self) -> Decimal:
        """Parte do HP Máximo que o frasco cura (0 se ele não cura)."""
        if self.family is ConsumableFamily.HEALING:
            return HEAL_BY_GRADE[self.grade - 1]
        if self.family in {ConsumableFamily.PURIFICATION, ConsumableFamily.ANTIDOTE}:
            return CLEANSE_HEAL_BY_GRADE[self.grade - 1]
        return Decimal(0)

    @property
    def barrier_fraction(self) -> Decimal:
        if self.family is not ConsumableFamily.PROTECTION:
            return Decimal(0)
        return BARRIER_BY_GRADE[self.grade - 1]

    @property
    def dispel_count(self) -> int:
        return DISPEL_BY_GRADE[self.grade - 1] if self.family is ConsumableFamily.DISPELLER else 0

    @property
    def ward_charges(self) -> int:
        return WARD_BY_GRADE[self.grade - 1] if self.family is ConsumableFamily.WARDING else 0

    @property
    def belt_item(self) -> bool:
        """Vai no cinto: todo frasco de combate (a Poção de Vigor é usada fora dele)."""
        return self.use_context is UseContext.COMBAT_PVE


# Existing combat snapshots persist this cooldown key; catalog metadata keeps
# using the same key so all combat families resolve through one runtime group.
COMBAT_CD_GROUP = "consumable"
# Poção de Vigor (decisão do autor de 2026-11-30): restaura 25% do Vigor máximo,
# arredondado sempre para cima, e só pode ser usada com Vigor abaixo de 50% do máximo.
VIGOR_RESTORE_FRACTION = Decimal("0.25")
VIGOR_USABLE_BELOW_FRACTION = Decimal("0.5")
VIGOR_DAILY_RESET_HOUR = 6
VIGOR_CYCLE_TIMEZONE = "America/Sao_Paulo"

CONSUMABLE_FAMILIES = tuple(ConsumableFamily)


def vigor_potion_restore(max_vigor: int) -> int:
    """Vigor restaurado pela Poção: 25% do máximo, sempre arredondado para cima."""
    return int((Decimal(max_vigor) * VIGOR_RESTORE_FRACTION).to_integral_value(ROUND_CEILING))


def vigor_potion_usable(vigor: int, max_vigor: int) -> bool:
    """A Poção só é usável com Vigor estritamente abaixo de 50% do máximo."""
    return Decimal(vigor) < Decimal(max_vigor) * VIGOR_USABLE_BELOW_FRACTION

FAMILY_POLICIES = MappingProxyType(
    {
        ConsumableFamily.HEALING: ConsumableFamilyPolicy(
            ConsumableFamily.HEALING,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            True,
            ("heal_max_hp",),
        ),
        ConsumableFamily.PURIFICATION: ConsumableFamilyPolicy(
            ConsumableFamily.PURIFICATION,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF_NEGATIVE_EFFECT,
            COMBAT_CD_GROUP,
            True,
            ("remove_negative:1",),
        ),
        ConsumableFamily.ANTIDOTE: ConsumableFamilyPolicy(
            ConsumableFamily.ANTIDOTE,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF_DOT,
            COMBAT_CD_GROUP,
            False,
            ("remove_dot_all_stacks:1", "heal_max_hp"),
        ),
        ConsumableFamily.VIGOR: ConsumableFamilyPolicy(
            ConsumableFamily.VIGOR,
            1,
            UseContext.OUT_OF_COMBAT,
            ConsumableTarget.SELF,
            None,
            False,
            (
                "restore_vigor:25",
                "requires_vigor_below:50",
                "maximum:100",
                "daily_cycle:06:00:America/Sao_Paulo",
            ),
        ),
        ConsumableFamily.PROTECTION: ConsumableFamilyPolicy(
            ConsumableFamily.PROTECTION,
            2,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            False,
            ("barrier_max_hp", "duration:2T"),
        ),
        ConsumableFamily.DISPELLER: ConsumableFamilyPolicy(
            ConsumableFamily.DISPELLER,
            2,
            UseContext.COMBAT_PVE,
            ConsumableTarget.ENEMY_POSITIVE_EFFECT,
            COMBAT_CD_GROUP,
            False,
            ("remove_positive", "stackable:oldest"),
        ),
        ConsumableFamily.WARDING: ConsumableFamilyPolicy(
            ConsumableFamily.WARDING,
            3,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            False,
            ("ward_charges", "duration:2T"),
        ),
    }
)


def _ingredient(name: str, quantity: int) -> RecipeIngredient:
    return RecipeIngredient(name, quantity)


def _recipe(
    profession_level: int,
    ingredients: tuple[RecipeIngredient, ...],
    crown_cost: int,
) -> ConsumableRecipe:
    return ConsumableRecipe(profession_level, ingredients, crown_cost)


def _item(
    item_id: str,
    family: ConsumableFamily,
    name: str,
    grade: int,
    region: str | None,
    recipe: ConsumableRecipe,
) -> ConsumableDefinition:
    policy = FAMILY_POLICIES[family]
    if grade < policy.minimum_grade:
        raise ValueError(f"{family.value} does not have recipes below Grade {policy.minimum_grade}")
    if len(item_id) > 64:
        raise ValueError("Consumable IDs must fit consumable_stacks.consumable_id")
    return ConsumableDefinition(
        id=item_id,
        family=family,
        name=name,
        grade=grade,
        region=region,
        use_context=policy.use_context,
        target=policy.target,
        cooldown_group=policy.cooldown_group,
        round_eligible=policy.round_eligible,
        effect_metadata=policy.effect_metadata,
        recipe=recipe,
    )


_TDO = "Terras do Ocaso"
_VDE = "Vales dos Enforcados"
_VARZEAS = "Várzeas Carmesins"
_NARETH = "Planícies de Nareth"
_ALTOS = "Altos Cinéreos"
_CONFINS = "Confins do Véu"

_CATALOG = (
    # These two IDs are persisted by the remote Ronda and Inventory runtime.
    _item(
        "consumable.heal",
        ConsumableFamily.HEALING,
        "Poção de Cura",
        1,
        _TDO,
        _recipe(
            1,
            (_ingredient("Ervas Cinzentas", 3), _ingredient("Resíduo do Ocaso", 1)),
            3,
        ),
    ),
    _item(
        "consumable.purification",
        ConsumableFamily.PURIFICATION,
        "Preparado de Purificação",
        1,
        _TDO,
        _recipe(
            1,
            (_ingredient("Ervas Cinzentas", 2), _ingredient("Resíduos do Ocaso", 2)),
            4,
        ),
    ),
    _item(
        "consumable.antidote.tdo.i",
        ConsumableFamily.ANTIDOTE,
        "Antídoto Cinzento",
        1,
        _TDO,
        _recipe(
            5,
            (_ingredient("Ervas Cinzentas", 4), _ingredient("Resíduo do Ocaso", 1)),
            4,
        ),
    ),
    _item(
        "consumable.vigor.tdo.i",
        ConsumableFamily.VIGOR,
        "Poção de Vigor",
        1,
        _TDO,
        _recipe(
            10,
            (
                _ingredient("Ervas Cinzentas", 6),
                _ingredient("Resíduos do Ocaso", 4),
                _ingredient("Catalisador de Elite I", 1),
            ),
            13,
        ),
    ),
    _item(
        "consumable.heal.vde.ii",
        ConsumableFamily.HEALING,
        "Poção de Cura do Vale",
        2,
        _VDE,
        _recipe(
            3,
            (_ingredient("Ervas de Turfa", 3), _ingredient("Resina Enredada", 1)),
            4,
        ),
    ),
    _item(
        "consumable.purification.vde.ii",
        ConsumableFamily.PURIFICATION,
        "Preparado de Purificação Enredada",
        2,
        _VDE,
        _recipe(
            3,
            (_ingredient("Ervas de Turfa", 2), _ingredient("Resinas Enredadas", 2)),
            6,
        ),
    ),
    _item(
        "consumable.antidote.vde.ii",
        ConsumableFamily.ANTIDOTE,
        "Antídoto de Turfa",
        2,
        _VDE,
        _recipe(
            5,
            (_ingredient("Ervas de Turfa", 4), _ingredient("Resina Enredada", 1)),
            6,
        ),
    ),
    _item(
        "consumable.vigor.vde.ii",
        ConsumableFamily.VIGOR,
        "Poção de Vigor dos Laços",
        2,
        _VDE,
        _recipe(
            10,
            (
                _ingredient("Ervas de Turfa", 6),
                _ingredient("Resinas Enredadas", 4),
                _ingredient("Catalisador de Elite II", 1),
            ),
            20,
        ),
    ),
    _item(
        "consumable.protection.vde.ii",
        ConsumableFamily.PROTECTION,
        "Preparado de Proteção Enredada",
        2,
        _VDE,
        _recipe(
            5,
            (_ingredient("Ervas de Turfa", 3), _ingredient("Resinas Enredadas", 2)),
            8,
        ),
    ),
    _item(
        "consumable.dispeller.vde.ii",
        ConsumableFamily.DISPELLER,
        "Dissipador",
        2,
        _VDE,
        _recipe(
            10,
            (_ingredient("Ervas de Turfa", 2), _ingredient("Resinas Enredadas", 3)),
            10,
        ),
    ),
    _item(
        "consumable.heal.nareth.iii",
        ConsumableFamily.HEALING,
        "Poção de Cura de Nareth",
        3,
        _NARETH,
        _recipe(
            6,
            (_ingredient("Ervas de Vento", 3), _ingredient("Pó de Eixo", 1)),
            6,
        ),
    ),
    _item(
        "consumable.purification.nareth.iii",
        ConsumableFamily.PURIFICATION,
        "Preparado de Purificação do Eixo",
        3,
        _NARETH,
        _recipe(
            6,
            (_ingredient("Ervas de Vento", 2), _ingredient("Pós de Eixo", 2)),
            9,
        ),
    ),
    _item(
        "consumable.antidote.nareth.iii",
        ConsumableFamily.ANTIDOTE,
        "Antídoto das Campinas",
        3,
        _NARETH,
        _recipe(
            6,
            (_ingredient("Ervas de Vento", 4), _ingredient("Pó de Eixo", 1)),
            9,
        ),
    ),
    _item(
        "consumable.vigor.nareth.iii",
        ConsumableFamily.VIGOR,
        "Poção de Vigor do Meridiano",
        3,
        _NARETH,
        _recipe(
            10,
            (
                _ingredient("Ervas de Vento", 6),
                _ingredient("Pós de Eixo", 4),
                _ingredient("Catalisador de Elite III", 1),
            ),
            28,
        ),
    ),
    _item(
        "consumable.protection.nareth.iii",
        ConsumableFamily.PROTECTION,
        "Preparado de Proteção do Prumo",
        3,
        _NARETH,
        _recipe(
            6,
            (_ingredient("Ervas de Vento", 3), _ingredient("Pós de Eixo", 2)),
            11,
        ),
    ),
    _item(
        "consumable.dispeller.nareth.iii",
        ConsumableFamily.DISPELLER,
        "Dissipador de Referência",
        3,
        _NARETH,
        _recipe(
            10,
            (_ingredient("Ervas de Vento", 2), _ingredient("Pós de Eixo", 3)),
            14,
        ),
    ),
    # Decisão do autor (2026-12-25): os dois consumíveis sem Região ganham uma. Taxas pela
    # Escala nova v1.0.0 §2.9; quantidades e nível de Ofício, os da própria família.
    _item(
        "consumable.warding.nareth.iii",
        ConsumableFamily.WARDING,
        "Preparado de Resguardo",
        3,
        _NARETH,
        _recipe(
            12,
            (_ingredient("Ervas de Vento", 4), _ingredient("Pós de Eixo", 2)),
            17,
        ),
    ),
    _item(
        "consumable.heal.varzeas.iv",
        ConsumableFamily.HEALING,
        "Poção de Cura da Salmoura",
        4,
        _VARZEAS,
        _recipe(9, (_ingredient("Juncos Ferruginosos", 3), _ingredient("Soro Antigo", 1)), 7),
    ),
    _item(
        "consumable.purification.varzeas.iv",
        ConsumableFamily.PURIFICATION,
        "Preparado de Purificação dos Juncos",
        4,
        _VARZEAS,
        _recipe(9, (_ingredient("Juncos Ferruginosos", 2), _ingredient("Soros Antigos", 2)), 11),
    ),
    _item(
        "consumable.antidote.varzeas.iv",
        ConsumableFamily.ANTIDOTE,
        "Antídoto Ferruginoso",
        4,
        _VARZEAS,
        _recipe(9, (_ingredient("Juncos Ferruginosos", 4), _ingredient("Soro Antigo", 1)), 11),
    ),
    _item(
        "consumable.vigor.varzeas.iv",
        ConsumableFamily.VIGOR,
        "Poção de Vigor do Porto",
        4,
        _VARZEAS,
        _recipe(
            10,
            (
                _ingredient("Juncos Ferruginosos", 6),
                _ingredient("Soros Antigos", 4),
                _ingredient("Catalisador de Elite IV", 1),
            ),
            35,
        ),
    ),
    _item(
        "consumable.protection.varzeas.iv",
        ConsumableFamily.PROTECTION,
        "Preparado de Proteção do Dique",
        4,
        _VARZEAS,
        _recipe(9, (_ingredient("Juncos Ferruginosos", 3), _ingredient("Soros Antigos", 2)), 14),
    ),
    _item(
        "consumable.dispeller.varzeas.iv",
        ConsumableFamily.DISPELLER,
        "Dissipador Hemaris",
        4,
        _VARZEAS,
        _recipe(10, (_ingredient("Juncos Ferruginosos", 2), _ingredient("Soros Antigos", 3)), 18),
    ),
    _item(
        "consumable.warding.varzeas.iv",
        ConsumableFamily.WARDING,
        "Preparado de Resguardo Clínico",
        4,
        _VARZEAS,
        _recipe(12, (_ingredient("Juncos Ferruginosos", 4), _ingredient("Soros Antigos", 2)), 21),
    ),
    _item(
        "consumable.heal.altos.v",
        ConsumableFamily.HEALING,
        "Poção de Cura da Cinza",
        5,
        _ALTOS,
        _recipe(12, (_ingredient("Líquen de Pedreira", 3), _ingredient("Cinza de Basalto", 1)), 9),
    ),
    _item(
        "consumable.heal.confins.vi",
        ConsumableFamily.HEALING,
        "Poção de Cura do Limiar",
        6,
        _CONFINS,
        _recipe(15, (_ingredient("Musgo de Limiar", 3), _ingredient("Pó de Referência", 1)), 10),
    ),
    # Graus V e VI (Altos v1.0.1 §19; Confins v1.0.0 §21), com nomes curtos. Taxas da Escala
    # nova v1.0.0 §2.9: ``ceil(Taxa_VI × C(teto do Grau) / C(60))``.
    _item(
        "consumable.purification.altos.v",
        ConsumableFamily.PURIFICATION,
        "Purificação do Contraforte",
        5,
        _ALTOS,
        _recipe(
            12,
            (
                _ingredient("Líquens de Pedreira", 2),
                _ingredient("Cinzas de Basalto", 2),
            ),
            13,
        ),
    ),
    _item(
        "consumable.antidote.altos.v",
        ConsumableFamily.ANTIDOTE,
        "Antídoto da Pedreira",
        5,
        _ALTOS,
        _recipe(
            12,
            (
                _ingredient("Líquens de Pedreira", 4),
                _ingredient("Cinza de Basalto", 1),
            ),
            13,
        ),
    ),
    _item(
        "consumable.vigor.altos.v",
        ConsumableFamily.VIGOR,
        "Vigor do Abrigo",
        5,
        _ALTOS,
        _recipe(
            12,
            (
                _ingredient("Líquens de Pedreira", 6),
                _ingredient("Cinzas de Basalto", 4),
                _ingredient("Catalisador de Elite V", 1),
            ),
            43,
        ),
    ),
    _item(
        "consumable.protection.altos.v",
        ConsumableFamily.PROTECTION,
        "Proteção da Ponte",
        5,
        _ALTOS,
        _recipe(
            12,
            (
                _ingredient("Líquens de Pedreira", 3),
                _ingredient("Cinzas de Basalto", 2),
            ),
            17,
        ),
    ),
    _item(
        "consumable.dispeller.altos.v",
        ConsumableFamily.DISPELLER,
        "Dissipador de Carga",
        5,
        _ALTOS,
        _recipe(
            12,
            (
                _ingredient("Líquens de Pedreira", 2),
                _ingredient("Cinzas de Basalto", 3),
            ),
            22,
        ),
    ),
    _item(
        "consumable.warding.altos.v",
        ConsumableFamily.WARDING,
        "Resguardo da Bastilha",
        5,
        _ALTOS,
        _recipe(
            12,
            (
                _ingredient("Líquens de Pedreira", 4),
                _ingredient("Cinzas de Basalto", 2),
            ),
            26,
        ),
    ),
    _item(
        "consumable.purification.confins.vi",
        ConsumableFamily.PURIFICATION,
        "Purificação da Referência",
        6,
        _CONFINS,
        _recipe(
            15,
            (
                _ingredient("Musgos de Limiar", 2),
                _ingredient("Pós de Referência", 2),
            ),
            15,
        ),
    ),
    _item(
        "consumable.antidote.confins.vi",
        ConsumableFamily.ANTIDOTE,
        "Antídoto do Limiar",
        6,
        _CONFINS,
        _recipe(
            15,
            (
                _ingredient("Musgos de Limiar", 4),
                _ingredient("Pó de Referência", 1),
            ),
            15,
        ),
    ),
    _item(
        "consumable.vigor.confins.vi",
        ConsumableFamily.VIGOR,
        "Vigor do Refúgio",
        6,
        _CONFINS,
        _recipe(
            15,
            (
                _ingredient("Musgos de Limiar", 6),
                _ingredient("Pós de Referência", 4),
                _ingredient("Catalisador de Elite VI", 1),
            ),
            50,
        ),
    ),
    _item(
        "consumable.protection.confins.vi",
        ConsumableFamily.PROTECTION,
        "Proteção da Baliza",
        6,
        _CONFINS,
        _recipe(
            15,
            (
                _ingredient("Musgos de Limiar", 3),
                _ingredient("Pós de Referência", 2),
            ),
            20,
        ),
    ),
    _item(
        "consumable.dispeller.confins.vi",
        ConsumableFamily.DISPELLER,
        "Dissipador de Ordem",
        6,
        _CONFINS,
        _recipe(
            15,
            (
                _ingredient("Musgos de Limiar", 2),
                _ingredient("Pós de Referência", 3),
            ),
            25,
        ),
    ),
    _item(
        "consumable.warding.confins.vi",
        ConsumableFamily.WARDING,
        "Resguardo do Véu",
        6,
        _CONFINS,
        _recipe(
            15,
            (
                _ingredient("Musgos de Limiar", 4),
                _ingredient("Pós de Referência", 2),
            ),
            30,
        ),
    ),
)

CONSUMABLE_CATALOG = MappingProxyType({item.id: item for item in _CATALOG})

# Região (nome exibido) → Poção de Cura dela, a que cai dos inimigos do lugar.
HEALING_POTION_BY_REGION = MappingProxyType(
    {item.region: item.id for item in _CATALOG if item.family is ConsumableFamily.HEALING}
)

# Starting kit (SOURCE_AUTHORITY.md, 2026-12-01): granted once at creation, same for all Classes.
STARTING_CONSUMABLES = MappingProxyType({"consumable.heal": 3})

def definition(item_id: str) -> ConsumableDefinition | None:
    return CONSUMABLE_CATALOG.get(item_id)


def family_definitions(family: ConsumableFamily) -> tuple[ConsumableDefinition, ...]:
    return tuple(item for item in _CATALOG if item.family == family)


def round_eligible(item_id: str) -> bool:
    item = definition(item_id)
    return bool(item and item.round_eligible)


def usable_at(item_id: str, level: int) -> bool:
    """O personagem já tem o nível que o frasco exige?"""
    item = definition(item_id)
    return item is not None and level >= item.required_level


def percent(fraction: Decimal) -> str:
    return f"{format((fraction * 100).normalize(), 'f')}%"


def grade_label(grade: int) -> str:
    try:
        return {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI"}[grade]
    except KeyError as exc:
        raise ValueError(f"Unsupported Consumable grade: {grade}") from exc
