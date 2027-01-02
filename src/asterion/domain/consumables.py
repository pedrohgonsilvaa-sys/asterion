"""Canonical catalog and policy for global and regional Consumables."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import ROUND_CEILING, Decimal
from enum import StrEnum
from itertools import combinations
from types import MappingProxyType

from asterion.domain.economy import crowns_per_level
from asterion.domain.elixirs import ALCHEMIST_LEVELS, ELIXIRS
from asterion.domain.rounding import ceil_int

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

# Misturas do Alquimista: ``(força no Grau 1, força no Grau 6)``, em passos iguais (§2).
BLOOD_STONE_HEAL = (Decimal("0.13"), Decimal("0.19"))
BLOOD_STONE_BARRIER = (Decimal("0.12"), Decimal("0.18"))
DEW_HEAL = (Decimal("0.10"), Decimal("0.14"))
WAR_BONUS = (Decimal("0.10"), Decimal("0.15"))
FURY_ATTACK = (Decimal("0.20"), Decimal("0.30"))
FURY_DEFENSE_LOSS = Decimal("0.15")
LAST_BREATH_HEAL = (Decimal("0.35"), Decimal("0.45"))
# Autor, 2027-01-01: do Grau 1 ao 6. Percentual do atributo, ou pontos percentuais.
WIND_AGILITY = (Decimal("0.10"), Decimal("0.15"))
WIND_EVASION = (Decimal(5), Decimal(10))
GAZE_POINTS = (Decimal(5), Decimal(10))
WALL_BLOCK = (Decimal(5), Decimal(10))
WALL_DEFENSE = (Decimal("0.10"), Decimal("0.15"))
COLOSSUS_BARRIER = (Decimal("0.10"), Decimal("0.15"))
# Último Fôlego só abre abaixo desta parte do HP Máximo.
LAST_BREATH_BELOW = Decimal("0.30")
MIXTURE_TURNS = 3
# Óleos: golpes que aplicam 1 acúmulo. Arremessáveis: dano (parte do ATQ) e acúmulos.
OIL_HITS = 3
BOMB_COEFFICIENT = Decimal("0.50")
BOMB_STACKS = 2
GUARD_BREAK_DEFENSE = Decimal("0.15")
BLINDING_ASH_ATTACK = Decimal("0.12")
# Fase 4b (autor, 2026-12-31): Óleo do Caçador, Tônico de Duelo e Bomba de Mordaça.
HUNT_OIL_BONUS = Decimal("0.15")
DUEL_GUARD = Decimal("0.10")
GAG_TURNS = 2
# Contra Chefes, Quebra-Guarda e Cinza Cegante valem metade.
BOSS_THROWN_FACTOR = Decimal("0.5")

# Cinto de frascos: começa com 3 espaços; cada Frasco Reforçado abre mais um, na ordem.
BELT_START_SLOTS = 3
BELT_MAX_SLOTS = 10
# PvP: frascos por luta e, dentro deles, quantos podem curar.
PVP_CONSUMABLE_LIMIT = 3


# ``espaço do cinto -> (nível do personagem, Ofício, taxa em Coroas)`` (§1; taxas aprovadas pelo
# autor em 2026-12-28).
BELT_MAX = 10
BELT_UPGRADES = MappingProxyType(
    {
        4: (5, 1, 25),
        5: (11, 3, 40),
        6: (21, 6, 55),
        7: (31, 9, 70),
        8: (41, 12, 85),
        9: (51, 18, 100),
        10: (60, 25, 200),
    }
)
# ``Poções de Vigor por dia -> (nível do personagem, Ofício, taxa em Coroas)``.
VIGOR_DAILY_START = 1
VIGOR_DAILY_MAX = 10
VIGOR_UPGRADES = MappingProxyType(
    {
        2: (10, 3, 25),
        3: (15, 5, 40),
        4: (20, 7, 40),
        5: (25, 9, 55),
        6: (30, 12, 55),
        7: (35, 15, 70),
        8: (40, 18, 70),
        9: (50, 22, 85),
        10: (60, 25, 100),
    }
)


class ConsumableFamily(StrEnum):
    HEALING = "healing"
    PURIFICATION = "purification"
    ANTIDOTE = "antidote"
    VIGOR = "vigor"
    PROTECTION = "protection"
    DISPELLER = "dispeller"
    WARDING = "warding"
    # Misturas do Alquimista (etapa 2, 2026-12-28).
    BLOOD_STONE = "blood_stone"
    DEW = "dew"
    WAR = "war"
    PURITY = "purity"
    FURY = "fury"
    LAST_BREATH = "last_breath"
    # Mestria do Alquimista: duas misturas num frasco só (``parts``).
    GRAND = "grand"
    # Óleos e arremessáveis; ``dot_kind`` diz qual dano contínuo.
    OIL = "oil"
    BOMB = "bomb"
    GUARD_BREAK = "guard_break"
    BLINDING_ASH = "blinding_ash"
    HUNT_OIL = "hunt_oil"
    DUEL = "duel"
    GAG = "gag"
    # Usados fora de luta, uma vez cada: abrem espaço no cinto e mais Poções de Vigor por dia.
    BELT_UPGRADE = "belt_upgrade"
    VIGOR_UPGRADE = "vigor_upgrade"
    # Misturas de 2027-01-01: Vento (AGI e Esquiva), Olhar (Crítico e Precisão) e Muralha
    # (Bloqueio e DEF).
    WIND = "wind"
    GAZE = "gaze"
    WALL = "wall"
    # Mistura do Colosso: Barreira por 3 turnos.
    COLOSSUS = "colossus"
    # Buffs de 1 hora tomados fora de luta (domain/elixirs.py).
    ELIXIR = "elixir"


# O jogador escolhe em qual inimigo o frasco vai.
ENEMY_FAMILIES = frozenset(
    {
        ConsumableFamily.DISPELLER,
        ConsumableFamily.BOMB,
        ConsumableFamily.GUARD_BREAK,
        ConsumableFamily.BLINDING_ASH,
        ConsumableFamily.GAG,
    }
)
# O jogador escolhe qual efeito negativo dele sai.
CLEANSE_FAMILIES = frozenset(
    {ConsumableFamily.PURIFICATION, ConsumableFamily.ANTIDOTE, ConsumableFamily.PURITY}
)
UPGRADE_FAMILIES = frozenset({ConsumableFamily.BELT_UPGRADE, ConsumableFamily.VIGOR_UPGRADE})


class UseContext(StrEnum):
    COMBAT_PVE = "combat_pve"
    OUT_OF_COMBAT = "out_of_combat"


class ConsumableTarget(StrEnum):
    SELF = "self"
    SELF_NEGATIVE_EFFECT = "self_negative_effect"
    SELF_DOT = "self_dot"
    ENEMY_POSITIVE_EFFECT = "enemy_positive_effect"
    ENEMY = "enemy"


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
    rarity: str = "Comum"
    dot_kind: str | None = None  # óleos e frascos arremessáveis: bleed | poison | burn
    # Frasco Reforçado: espaço que abre. Odre de Vigor: Poções por dia que passa a liberar.
    step: int = 0
    # Parte da força que o efeito tem: menor que 1 só dentro da Grande Mistura.
    strength: Decimal = Decimal(1)
    parts: tuple[ConsumableDefinition, ...] = ()

    @property
    def effects(self) -> tuple[ConsumableDefinition, ...]:
        """O que o frasco faz: ele mesmo ou, na Grande Mistura, as duas misturas."""
        return self.parts or (self,)

    def has(self, *families: ConsumableFamily) -> bool:
        return any(item.family in families for item in self.effects)

    @property
    def mixture_turns(self) -> int:
        """Turnos da proteção da Pureza: a única força dela que dá para reduzir."""
        return int(MIXTURE_TURNS * self.strength)

    @property
    def required_level(self) -> int:
        if self.family is ConsumableFamily.BELT_UPGRADE:
            return BELT_UPGRADES[self.step][0]
        if self.family is ConsumableFamily.VIGOR_UPGRADE:
            return VIGOR_UPGRADES[self.step][0]
        return LEVEL_BY_GRADE[self.grade - 1]

    def _scaled(self, bounds: tuple[Decimal, Decimal]) -> Decimal:
        """Valor deste Grau, em passos iguais do Grau 1 ao 6."""
        low, high = bounds
        return (low + (high - low) * (self.grade - 1) / 5) * self.strength

    @property
    def heal_fraction(self) -> Decimal:
        """Parte do HP Máximo que o frasco cura (0 se ele não cura)."""
        if self.family is ConsumableFamily.HEALING:
            return HEAL_BY_GRADE[self.grade - 1]
        if self.family in {ConsumableFamily.PURIFICATION, ConsumableFamily.ANTIDOTE}:
            return CLEANSE_HEAL_BY_GRADE[self.grade - 1]
        if self.family is ConsumableFamily.BLOOD_STONE:
            return self._scaled(BLOOD_STONE_HEAL)
        if self.family is ConsumableFamily.LAST_BREATH:
            return self._scaled(LAST_BREATH_HEAL)
        return Decimal(0)

    @property
    def regeneration_fraction(self) -> Decimal:
        """Parte do HP Máximo que volta por turno (Orvalho)."""
        return self._scaled(DEW_HEAL) if self.family is ConsumableFamily.DEW else Decimal(0)

    @property
    def is_healing(self) -> bool:
        """Conta como frasco de cura no limite entre jogadores."""
        return any(
            item.heal_fraction > 0 or item.regeneration_fraction > 0 for item in self.effects
        )

    @property
    def stat_buffs(self) -> tuple[tuple[str, Decimal, bool], ...]:
        """Misturas do Vento, do Olhar e da Muralha: ``(atributo, valor, são pontos)``."""
        if self.family is ConsumableFamily.WIND:
            return (
                ("agility", self._scaled(WIND_AGILITY), False),
                ("evasion", self._scaled(WIND_EVASION), True),
            )
        if self.family is ConsumableFamily.GAZE:
            points = self._scaled(GAZE_POINTS)
            return (("crit", points, True), ("per", points, True))
        if self.family is ConsumableFamily.WALL:
            return (
                ("block", self._scaled(WALL_BLOCK), True),
                ("defense", self._scaled(WALL_DEFENSE), False),
            )
        return ()

    @property
    def attack_bonus(self) -> Decimal:
        if self.family is ConsumableFamily.WAR:
            return self._scaled(WAR_BONUS)
        return self._scaled(FURY_ATTACK) if self.family is ConsumableFamily.FURY else Decimal(0)

    @property
    def defense_change(self) -> Decimal:
        """Guerra soma DEF; Fúria tira."""
        if self.family is ConsumableFamily.WAR:
            return self._scaled(WAR_BONUS)
        if self.family is ConsumableFamily.FURY:
            return -FURY_DEFENSE_LOSS * self.strength
        return Decimal(0)

    @property
    def targets_enemy(self) -> bool:
        return self.family in ENEMY_FAMILIES

    @property
    def barrier_fraction(self) -> Decimal:
        if self.family is ConsumableFamily.BLOOD_STONE:
            return self._scaled(BLOOD_STONE_BARRIER)
        if self.family is ConsumableFamily.COLOSSUS:
            return self._scaled(COLOSSUS_BARRIER)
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
# arredondado sempre para cima. Vale com qualquer Vigor abaixo do máximo (autor, 2027-01-02).
VIGOR_RESTORE_FRACTION = Decimal("0.25")
VIGOR_DAILY_RESET_HOUR = 6
VIGOR_CYCLE_TIMEZONE = "America/Sao_Paulo"

CONSUMABLE_FAMILIES = tuple(ConsumableFamily)

# Drop por mil, por fonte: (Poção de Vigor, Odre de Vigor). Aprovado pelo autor em 2027-01-02.
# "boss" é o Chefe de estrada e "dungeon" o da Masmorra.
VIGOR_DROP_PERMILLE = MappingProxyType(
    {
        "common": (30, 5),
        "uncommon": (50, 10),
        "elite": (150, 30),
        "boss": (400, 80),
        "dungeon": (400, 80),
        "flagelo": (300, 100),
        "ruptura": (300, 80),
    }
)
# Chance de cada Receita (da Poção e do próximo Odre) no Flagelo e na Ruptura, em %.
VIGOR_EVENT_RECIPE_PERCENT = 5


def vigor_potion_id(grade: int) -> str:
    """A Poção de Vigor da Região deste Grau."""
    return next(
        item.id
        for item in CONSUMABLE_CATALOG.values()
        if item.family is ConsumableFamily.VIGOR and item.grade == grade
    )


def vigor_potion_restore(max_vigor: int) -> int:
    """Vigor restaurado pela Poção: 25% do máximo, sempre arredondado para cima."""
    return int((Decimal(max_vigor) * VIGOR_RESTORE_FRACTION).to_integral_value(ROUND_CEILING))


def vigor_potion_usable(vigor: int, max_vigor: int) -> bool:
    """Com o Vigor cheio a Poção seria desperdiçada."""
    return vigor < max_vigor

FAMILY_POLICIES = MappingProxyType(
    {
        **{
            family: ConsumableFamilyPolicy(
                family,
                1,
                UseContext.COMBAT_PVE,
                ConsumableTarget.SELF,
                "consumable",
                False,
                ("stat_up", "duration:3T"),
            )
            for family in (
                ConsumableFamily.WIND,
                ConsumableFamily.GAZE,
                ConsumableFamily.WALL,
                ConsumableFamily.COLOSSUS,
            )
        },
        ConsumableFamily.ELIXIR: ConsumableFamilyPolicy(
            ConsumableFamily.ELIXIR,
            1,
            UseContext.OUT_OF_COMBAT,
            ConsumableTarget.SELF,
            None,
            False,
            ("elixir",),
        ),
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
                "requires_vigor_below:max",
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
        ConsumableFamily.BLOOD_STONE: ConsumableFamilyPolicy(
            ConsumableFamily.BLOOD_STONE,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            False,
            ("heal_max_hp", "barrier_max_hp", "duration:2T"),
        ),
        ConsumableFamily.DEW: ConsumableFamilyPolicy(
            ConsumableFamily.DEW,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            False,
            ("regeneration_max_hp", "duration:3T"),
        ),
        ConsumableFamily.WAR: ConsumableFamilyPolicy(
            ConsumableFamily.WAR,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            False,
            ("attack_up", "defense_up", "duration:3T"),
        ),
        ConsumableFamily.PURITY: ConsumableFamilyPolicy(
            ConsumableFamily.PURITY,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF_NEGATIVE_EFFECT,
            COMBAT_CD_GROUP,
            False,
            ("remove_negative:1", "immunity:3T"),
        ),
        ConsumableFamily.FURY: ConsumableFamilyPolicy(
            ConsumableFamily.FURY,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            False,
            ("attack_up", "defense_down", "duration:3T"),
        ),
        ConsumableFamily.LAST_BREATH: ConsumableFamilyPolicy(
            ConsumableFamily.LAST_BREATH,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            False,
            ("heal_max_hp", "requires_hp_below:30"),
        ),
        ConsumableFamily.GRAND: ConsumableFamilyPolicy(
            ConsumableFamily.GRAND,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            False,
            ("two_mixtures:75",),
        ),
        ConsumableFamily.OIL: ConsumableFamilyPolicy(
            ConsumableFamily.OIL,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.SELF,
            COMBAT_CD_GROUP,
            False,
            ("oil_hits:3",),
        ),
        ConsumableFamily.BOMB: ConsumableFamilyPolicy(
            ConsumableFamily.BOMB,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.ENEMY,
            COMBAT_CD_GROUP,
            False,
            ("damage_attack:50", "dot_stacks:2"),
        ),
        ConsumableFamily.GUARD_BREAK: ConsumableFamilyPolicy(
            ConsumableFamily.GUARD_BREAK,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.ENEMY,
            COMBAT_CD_GROUP,
            False,
            ("defense_down:15", "duration:3T"),
        ),
        ConsumableFamily.BLINDING_ASH: ConsumableFamilyPolicy(
            ConsumableFamily.BLINDING_ASH,
            1,
            UseContext.COMBAT_PVE,
            ConsumableTarget.ENEMY,
            COMBAT_CD_GROUP,
            False,
            ("attack_down:12", "duration:3T"),
        ),
        ConsumableFamily.HUNT_OIL: ConsumableFamilyPolicy(
            ConsumableFamily.HUNT_OIL, 1, UseContext.COMBAT_PVE, ConsumableTarget.SELF,
            COMBAT_CD_GROUP, False, ("elite_boss_damage:15", "hits:3"),
        ),
        ConsumableFamily.DUEL: ConsumableFamilyPolicy(
            ConsumableFamily.DUEL, 1, UseContext.COMBAT_PVE, ConsumableTarget.SELF,
            COMBAT_CD_GROUP, False, ("player_damage_taken:-10", "duration:3T"),
        ),
        ConsumableFamily.GAG: ConsumableFamilyPolicy(
            ConsumableFamily.GAG, 1, UseContext.COMBAT_PVE, ConsumableTarget.ENEMY,
            COMBAT_CD_GROUP, False, ("flask_block", "duration:2T"),
        ),
        ConsumableFamily.BELT_UPGRADE: ConsumableFamilyPolicy(
            ConsumableFamily.BELT_UPGRADE,
            1,
            UseContext.OUT_OF_COMBAT,
            ConsumableTarget.SELF,
            None,
            False,
            ("belt_slots:+1",),
        ),
        ConsumableFamily.VIGOR_UPGRADE: ConsumableFamilyPolicy(
            ConsumableFamily.VIGOR_UPGRADE,
            1,
            UseContext.OUT_OF_COMBAT,
            ConsumableTarget.SELF,
            None,
            False,
            ("vigor_potions_per_day:+1",),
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
    *,
    rarity: str = "Comum",
    dot_kind: str | None = None,
    step: int = 0,
    parts: tuple[ConsumableDefinition, ...] = (),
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
        rarity=rarity,
        dot_kind=dot_kind,
        step=step,
        parts=parts,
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

# ``Região, código, como a Região entra no nome, erva e resíduo (plural)``, do Grau 1 ao 6.
_REGIONS = (
    (_TDO, "tdo.i", "do Ocaso", "Ervas Cinzentas", "Resíduos do Ocaso"),
    (_VDE, "vde.ii", "do Vale", "Ervas de Turfa", "Resinas Enredadas"),
    (_NARETH, "nareth.iii", "de Nareth", "Ervas de Vento", "Pós de Eixo"),
    (_VARZEAS, "varzeas.iv", "das Várzeas", "Juncos Ferruginosos", "Soros Antigos"),
    (_ALTOS, "altos.v", "dos Altos", "Líquens de Pedreira", "Cinzas de Basalto"),
    (_CONFINS, "confins.vi", "dos Confins", "Musgos de Limiar", "Pós de Referência"),
)
_ROMAN = ("I", "II", "III", "IV", "V", "VI")
# Receita por raridade (aprovada pelo autor em 2026-12-28): ervas e resíduos (cada), Pó de
# Têmpera, Catalisador e a taxa no Grau 6. Nos outros Graus vale a Escala nova v1.0.0 §2.9:
# ``ceil(taxa do Grau 6 × C(nível máximo do Grau) / C(60))``.
_ALCHEMY_COSTS = MappingProxyType(
    {
        "Raro": (3, 0, 0, 30),
        "Épico": (4, 1, 0, 45),
        "Lendário": (5, 0, 1, 70),
        "Mítico": (6, 0, 2, 100),
    }
)
# ``código, família, nome, raridade, Ofício, dano contínuo``.
_ALCHEMY = (
    ("blood_stone", ConsumableFamily.BLOOD_STONE, "Sangue e Pedra", "Raro", 5, None),
    ("dew", ConsumableFamily.DEW, "Orvalho", "Raro", 5, None),
    ("war", ConsumableFamily.WAR, "Mistura de Guerra", "Épico", 12, None),
    ("purity", ConsumableFamily.PURITY, "Mistura de Pureza", "Épico", 12, None),
    ("fury", ConsumableFamily.FURY, "Mistura de Fúria", "Lendário", 22, None),
    ("last_breath", ConsumableFamily.LAST_BREATH, "Último Fôlego", "Mítico", 28, None),
    ("oil_bleed", ConsumableFamily.OIL, "Óleo de Sangria", "Raro", 7, "bleed"),
    ("oil_poison", ConsumableFamily.OIL, "Óleo de Peçonha", "Raro", 7, "poison"),
    ("oil_burn", ConsumableFamily.OIL, "Óleo de Brasa", "Raro", 7, "burn"),
    ("bomb_bleed", ConsumableFamily.BOMB, "Frasco de Sangria", "Raro", 7, "bleed"),
    ("bomb_poison", ConsumableFamily.BOMB, "Frasco de Peçonha", "Raro", 7, "poison"),
    ("bomb_burn", ConsumableFamily.BOMB, "Frasco de Brasa", "Raro", 7, "burn"),
    ("guard_break", ConsumableFamily.GUARD_BREAK, "Quebra-Guarda", "Épico", 12, None),
    ("blinding_ash", ConsumableFamily.BLINDING_ASH, "Cinza Cegante", "Épico", 12, None),
)


# Os da fase 4b ficam numa lista à parte, para entrar no fim do catálogo.
_ALCHEMY_4B = (
    ("hunt_oil", ConsumableFamily.HUNT_OIL, "Óleo do Caçador", "Épico", 12, None),
    ("duel", ConsumableFamily.DUEL, "Tônico de Duelo", "Épico", 12, None),
    ("gag", ConsumableFamily.GAG, "Bomba de Mordaça", "Lendário", 22, None),
)


def _alchemy_items(rows=_ALCHEMY) -> tuple[ConsumableDefinition, ...]:
    items = []
    for code, family, name, rarity, profession_level, dot_kind in rows:
        base, powder, catalyst, fee = _ALCHEMY_COSTS[rarity]
        for grade, (region, suffix, place, herb, residue) in enumerate(_REGIONS, start=1):
            ingredients = [_ingredient(herb, base), _ingredient(residue, base)]
            if powder:
                ingredients.append(_ingredient(f"Pó de Têmpera {_ROMAN[grade - 1]}", powder))
            if catalyst:
                ingredients.append(
                    _ingredient(f"Catalisador de Elite {_ROMAN[grade - 1]}", catalyst)
                )
            items.append(
                _item(
                    f"consumable.{code}.{suffix}",
                    family,
                    f"{name} {place}",
                    grade,
                    region,
                    _recipe(
                        profession_level,
                        tuple(ingredients),
                        ceil_int(fee * crowns_per_level(10 * grade) / crowns_per_level(60)),
                    ),
                    rarity=rarity,
                    dot_kind=dot_kind,
                )
            )
    return tuple(items)


def _upgrade_items() -> tuple[ConsumableDefinition, ...]:
    """Frasco Reforçado e Odre de Vigor, com os Materiais da Região do nível que pedem."""
    items = []
    for family, code, table, title, unit, amounts in (
        (
            ConsumableFamily.BELT_UPGRADE, "belt", BELT_UPGRADES,
            "Frasco Reforçado", "º espaço", (10, 10),
        ),
        (
            ConsumableFamily.VIGOR_UPGRADE, "odre", VIGOR_UPGRADES,
            "Odre de Vigor", "ª poção", (8, 6),
        ),
    ):
        for step, (level, profession_level, fee) in table.items():
            grade = (level - 1) // 10 + 1
            region, _, _, herb, residue = _REGIONS[grade - 1]
            ingredients = [_ingredient(herb, amounts[0]), _ingredient(residue, amounts[1])]
            catalysts = 1 if code == "odre" else 2 if step >= 6 else 0
            if catalysts:
                ingredients.append(
                    _ingredient(f"Catalisador de Elite {_ROMAN[grade - 1]}", catalysts)
                )
            items.append(
                _item(
                    f"consumable.{code}.{step}",
                    family,
                    f"{title} ({step}{unit})",
                    grade,
                    region,
                    _recipe(profession_level, tuple(ingredients), fee),
                    step=step,
                )
            )
    return tuple(items)


# Grande Mistura (Mestria do Alquimista, Ofício 30): duas misturas da mesma Região num frasco,
# cada uma com 75% da força. Gasta as duas prontas; a taxa é a da mistura Mítica.
GRAND_STRENGTH = Decimal("0.75")
GRAND_LEVEL = 30
GRAND_BELT_LIMIT = 1
_MIXTURES = ("blood_stone", "dew", "war", "purity", "fury", "last_breath")
# O id curto cabe no botão do Telegram junto com o prefixo da tela.
_MIXTURE_CODES = {
    "blood_stone": "bs", "dew": "dw", "war": "wr", "purity": "pr",
    "fury": "fr", "last_breath": "lb",
}
_MIXTURE_NAMES = {
    "blood_stone": "Sangue e Pedra", "dew": "Orvalho", "war": "Guerra", "purity": "Pureza",
    "fury": "Fúria", "last_breath": "Último Fôlego",
}


def _grand_items(catalog: tuple[ConsumableDefinition, ...]) -> tuple[ConsumableDefinition, ...]:
    """Todos os pares, menos Guerra com Fúria: só uma mistura de ataque ou defesa age por vez."""
    by_id = {item.id: item for item in catalog}
    fee = _ALCHEMY_COSTS["Mítico"][3]
    items = []
    for grade, (region, suffix, place, _, _) in enumerate(_REGIONS, start=1):
        for first, second in combinations(_MIXTURES, 2):
            if {first, second} == {"war", "fury"}:
                continue
            items.append(
                _item(
                    f"consumable.grand.{_MIXTURE_CODES[first]}_{_MIXTURE_CODES[second]}.{suffix}",
                    ConsumableFamily.GRAND,
                    f"Grande Mistura {place}: "
                    f"{_MIXTURE_NAMES[first]} + {_MIXTURE_NAMES[second]}",
                    grade,
                    region,
                    _recipe(
                        GRAND_LEVEL,
                        (),
                        ceil_int(fee * crowns_per_level(10 * grade) / crowns_per_level(60)),
                    ),
                    rarity="Mítico",
                    parts=tuple(
                        replace(by_id[f"consumable.{code}.{suffix}"], strength=GRAND_STRENGTH)
                        for code in (first, second)
                    ),
                )
            )
    return tuple(items)


# Os itens novos entram no fim: o botão do cinto usa a posição no catálogo.
_CATALOG = (*_CATALOG, *_alchemy_items(), *_upgrade_items())
_CATALOG = (*_CATALOG, *_grand_items(_CATALOG))
_CATALOG = (*_CATALOG, *_alchemy_items(_ALCHEMY_4B))


def _elixir_items() -> tuple[ConsumableDefinition, ...]:
    """8 Elixires em 6 Graus: 3 ervas e 3 resíduos da Região, com a taxa das misturas Raras."""
    base, _powder, _catalyst, fee = _ALCHEMY_COSTS["Raro"]
    items = []
    for elixir in ELIXIRS.values():
        region, _, _, herb, residue = _REGIONS[elixir.grade - 1]
        cost = ceil_int(fee * crowns_per_level(10 * elixir.grade) / crowns_per_level(60))
        items.append(
            _item(
                elixir.id,
                ConsumableFamily.ELIXIR,
                elixir.name,
                elixir.grade,
                region,
                _recipe(
                    ALCHEMIST_LEVELS[elixir.grade - 1],
                    (_ingredient(herb, base), _ingredient(residue, base)),
                    cost,
                ),
                rarity="Raro",
                dot_kind=elixir.stat,
            )
        )
    return tuple(items)


_CATALOG = (*_CATALOG, *_elixir_items())
_ALCHEMY_2027 = (
    ("wind", ConsumableFamily.WIND, "Mistura do Vento", "Épico", 12, None),
    ("gaze", ConsumableFamily.GAZE, "Mistura do Olhar", "Épico", 12, None),
    ("wall", ConsumableFamily.WALL, "Mistura da Muralha", "Épico", 12, None),
    ("colossus", ConsumableFamily.COLOSSUS, "Mistura do Colosso", "Épico", 12, None),
)
_CATALOG = (*_CATALOG, *_alchemy_items(_ALCHEMY_2027))

CONSUMABLE_CATALOG = MappingProxyType({item.id: item for item in _CATALOG})

# Região (nome exibido) → Poção de Cura dela, a que cai dos inimigos do lugar.
HEALING_POTION_BY_REGION = MappingProxyType(
    {item.region: item.id for item in _CATALOG if item.family is ConsumableFamily.HEALING}
)

# Starting kit (SOURCE_AUTHORITY.md, 2026-12-01): granted once at creation, same for all Classes.
STARTING_CONSUMABLES = MappingProxyType({"consumable.heal": 3})

# Itens v0.2.0 §7. Chances em %. Óleo e arremessável são todos Raros; a mistura do Chefe é Rara
# em 14% das vitórias e Épica em 6% (divisão escolhida na etapa 5).
ELITE_FLASK_CHANCE = 10
BOSS_MIXTURE_CHANCE = 20
BOSS_EPIC_MIXTURE_CHANCE = 6
_MIXTURE_FAMILIES = {
    "Raro": (ConsumableFamily.BLOOD_STONE, ConsumableFamily.DEW),
    "Épico": (ConsumableFamily.WAR, ConsumableFamily.PURITY),
}


def _region_drop(grade: int, families, draw: int) -> str:
    options = [
        item.id for item in CONSUMABLE_CATALOG.values()
        if item.grade == grade and item.family in families
    ]
    return options[draw % len(options)]


def elite_flask_drop(grade: int, chance: int, pick: int) -> str | None:
    """Óleo ou arremessável da Região. ``chance`` em [0, 100); ``pick`` escolhe qual."""
    if chance >= ELITE_FLASK_CHANCE:
        return None
    return _region_drop(grade, (ConsumableFamily.OIL, ConsumableFamily.BOMB), pick)


def boss_mixture_drop(grade: int, chance: int, pick: int) -> str | None:
    """Mistura Rara ou Épica da Região, com o mesmo par de sorteios."""
    if chance >= BOSS_MIXTURE_CHANCE:
        return None
    rarity = "Épico" if chance < BOSS_EPIC_MIXTURE_CHANCE else "Raro"
    return _region_drop(grade, _MIXTURE_FAMILIES[rarity], pick)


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
    return f"{format((fraction * 100).normalize(), 'f').replace('.', ',')}%"


def grade_label(grade: int) -> str:
    try:
        return {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI"}[grade]
    except KeyError as exc:
        raise ValueError(f"Unsupported Consumable grade: {grade}") from exc
