"""Pure equipment modification rules shared by services and combat snapshots.

No inventory or currency is changed here. Values and rounding come from the
GDD 24–25 and 49, with regional component families from TDO and Vales.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_CEILING, ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, localcontext
from hashlib import sha256
from typing import Any

from asterion.domain.economy import ceil_crowns
from asterion.domain.equipment import assignment_for_item_slot
from asterion.domain.growth import growth, point_secondary_scale
from asterion.domain.item_names import rune_names_by_family
from asterion.domain.rounding import ceil_int, game_ceil
from asterion.domain.special_components import BY_FAMILY, SPECIALS, special_value

D = Decimal

SLOT_WEIGHTS = {
    "Principal": 18,
    "Secundária": 10,
    "Cabeça": 10,
    "Torso": 16,
    "Mãos": 10,
    "Pés": 10,
    "Acessório": 12,
    "Artefato": 14,
    "2H": 28,
}
ECONOMY_SW = {
    "Principal": 2,
    "Secundária": 1,
    "Cabeça": 1,
    "Torso": 2,
    "Mãos": 1,
    "Pés": 1,
    "Acessório": 2,
    "Artefato": 2,
    "2H": 3,
}
# Baseline v2.0 (escala FINAL §2.8): Base[Grau] do Aprimoramento.
ENHANCEMENT_BASE = (3, 6, 10, 16, 24, 34)
ENHANCEMENT_RARITY_COST = {
    "Comum": D("1.00"),
    "Raro": D("1.05"),
    "Épico": D("1.15"),
    "Lendário": D("1.30"),
    "Mítico": D("1.60"),
}
ENHANCEMENT_STEP_FACTOR = (
    D("1.0"), D("1.1"), D("1.2"), D("1.4"), D("1.6"),
    D("1.9"), D("2.2"), D("2.6"), D("3.1"), D("3.7"),
)
ENHANCEMENT_FRAGMENTS_PER_SW = (1, 1, 1, 1, 2, 2, 3, 3, 4, 5)

COMPONENT_POOLS = {
    "Principal": frozenset({"ATQ", "AGI", "PER", "CRIT"}),
    "Secundária": frozenset({"ATQ", "DEF", "PER", "CRIT", "Bloqueio"}),
    "Cabeça": frozenset({"HP", "DEF", "PER", "CRIT"}),
    "Torso": frozenset({"HP", "DEF", "Bloqueio"}),
    "Mãos": frozenset({"ATQ", "DEF", "AGI", "PER", "CRIT"}),
    "Pés": frozenset({"HP", "DEF", "AGI", "Esquiva"}),
    "Acessório": frozenset({"HP", "ATQ", "AGI", "PER", "CRIT", "Esquiva"}),
    "Artefato": frozenset({"HP", "ATQ", "DEF", "PER", "CRIT", "Bloqueio"}),
}
RUNE_FAMILIES = {
    "Brasa": ("ATQ", "Ferrão de Brasa"),
    "Pedra": ("DEF", "Lápide Cinzenta"),
    "Caminhante": ("AGI", "Rastro do Andarilho"),
    "Fresta": ("PER", "Olho da Fresta"),
    "Presságio": ("CRIT", "Agouro Rubro"),
    "Persistência": ("HP", "Lume Teimoso"),
    "Desvio": ("Esquiva", "Miragem"),
    "Guarda": ("Bloqueio", "Portão de Fuligem"),
    "Espinho": ("ATQ", "Acúleo"),
    "Casca": ("DEF", "Carapaça Velha"),
    "Copas": ("AGI", "Salto das Copas"),
    "Nó": ("PER", "Nó Certeiro"),
    "Caçada": ("CRIT", "Presa da Forca"),
    "Seiva": ("HP", "Seiva Negra"),
    "Névoa": ("Esquiva", "Bruma Funda"),
    "Raízes": ("Bloqueio", "Raiz Mestra"),
    "Meridiano": ("ATQ", "Lança do Meridiano"),
    "Prumo": ("DEF", "Prumo Firme"),
    "Horizonte": ("AGI", "Vento Aberto"),
    "Marco": ("PER", "Marco Zero"),
    "Distância": ("CRIT", "Estrela Distante"),
    "Abrigo": ("HP", "Tenda Antiga"),
    "Referência": ("Bloqueio", "Muro de Eixo"),
    "Dique": ("ATQ", "Rompe-Dique"),
    "Contenção": ("DEF", "Comporta"),
    "Junco": ("AGI", "Junco Ligeiro"),
    "Triagem": ("PER", "Lanceta"),
    "Emergência": ("CRIT", "Sangria"),
    "Restituição": ("HP", "Sutura"),
    "Margem": ("Esquiva", "Correnteza"),
    "Válvula": ("Bloqueio", "Eclusa"),
    # Altos Cinéreos (Grau V) e Confins do Véu (Grau VI). "Abrigo", "Marco" e "Desvio" já
    # existem em outras Regiões: use ``rune_family_attribute`` com o Grau.
    "Contrapeso": ("ATQ", "Contrapeso Mudo"),
    "Contraforte": ("DEF", "Contraforte Velho"),
    "Cornija": ("AGI", "Cornija Estreita"),
    "Leitura": ("PER", "Leitura de Carga"),
    "Tensão": ("CRIT", "Cabo Tenso"),
    "Vento": ("Esquiva", "Vento da Escarpa"),
    "Escora": ("Bloqueio", "Escora Firme"),
    "Resguardo": ("DEF", "Resguardo Conferido"),
    "Passagem": ("AGI", "Passo Verificado"),
    "Testemunha": ("PER", "Testemunha Dupla"),
    "Fenda": ("CRIT", "Fenda do Limiar"),
    "Permanência": ("HP", "Estado Mantido"),
    "Retorno": ("Bloqueio", "Volta Conferida"),
    **{item.family: (item.effect_id, item.title) for item in SPECIALS if item.kind == "rune"},
}


def rune_family_attribute(family: str, grade: int | None = None) -> str | None:
    """Atributo da Runa. O Grau decide quando o nome da família se repete entre Regiões
    ("Marco" é PER em Nareth e ATQ nos Confins); sem par no Grau, vale a tabela geral."""
    family = family.partition(DOUBLE_RUNE_MARK)[0]
    if isinstance(grade, int) and 1 <= grade <= 6:
        regional = rune_names_by_family(grade).get(family)
        if regional is not None:
            return regional[0]
    entry = RUNE_FAMILIES.get(family)
    return entry[0] if entry is not None else None


def second_rune_attribute(family: str, grade: int | None = None) -> str | None:
    """O segundo atributo da Runa Dupla; ``None`` nas Runas comuns."""
    second = family.partition(DOUBLE_RUNE_MARK)[2]
    return rune_family_attribute(second, grade) if second else None


def rune_attributes(family: str, grade: int | None = None) -> list[str]:
    """Um atributo; dois na Runa Dupla. ``[]`` se a família é desconhecida."""
    found = (rune_family_attribute(family, grade), second_rune_attribute(family, grade))
    return [attribute for attribute in found if attribute]


ENCHANTMENT_FAMILIES = {
    **{item.family: item.effect_id for item in SPECIALS if item.kind == "enchantment"},
    "Fio Cinéreo": "ATQ",
    "Pele de Pedra": "DEF",
    "Passo de Fuligem": "AGI",
    "Marca da Fresta": "PER",
    "Eco do Presságio": "CRIT",
    "Sopro Persistente": "HP",
    "Véu de Desvio": "Esquiva",
    "Selo de Guarda": "Bloqueio",
    "Eco do Vigia Partido": "PER",
    "Fio Enredado": "ATQ",
    "Pele de Casca": "DEF",
    "Passo das Copas": "AGI",
    "Marca do Nó": "PER",
    "Eco da Caçada": "CRIT",
    "Sopro de Seiva": "HP",
    "Véu da Mata": "Esquiva",
    "Selo das Raízes": "Bloqueio",
    "Seiva da Matriarca": "HP",
    "Fio do Meridiano": "ATQ",
    "Pele do Prumo": "DEF",
    "Passo do Horizonte": "AGI",
    "Marca de Referência": "PER",
    "Eco da Distância": "CRIT",
    "Sopro do Posto": "HP",
    "Véu do Desvio": "Esquiva",
    "Selo do Eixo": "Bloqueio",
    "Calibração do Arconte": "PER",
    "Fio do Dique": "ATQ",
    "Pele de Contenção": "DEF",
    "Passo de Junco": "AGI",
    "Marca de Triagem": "PER",
    "Eco de Emergência": "CRIT",
    "Sopro de Restituição": "HP",
    "Véu da Margem": "Esquiva",
    "Selo da Válvula": "Bloqueio",
    "Regulação da Matriz": "HP",
    "Impacto da Pedreira": "ATQ",
    "Peso Distribuído": "DEF",
    "Passo de Escarpa": "AGI",
    "Leitura de Ordem": "PER",
    "Tensão Precisa": "CRIT",
    "Sustentação Antiga": "HP",
    "Vento Lateral": "Esquiva",
    "Guarda de Contraforte": "Bloqueio",
    "Continuidade do Colosso": "Bloqueio",
    "Fio Presente": "ATQ",
    "Pedra Lida": "DEF",
    "Trilha Segura": "AGI",
    "Ordem Conferida": "PER",
    "Duas Sombras": "CRIT",
    "Abrigo Último": "HP",
    "Passo sem Eco": "Esquiva",
    "Âncora Válida": "Bloqueio",
    "Eco do Encerramento": "PER",
}
# Valores de combate (autor, 2026-12-28: ``ASTERION_ITENS_CONJUNTOS_E_RARIDADES_v0.1.0`` §4), do
# Comum ao Mítico. Nos Graus II a V: valor do Grau VI × ``GRADE_Q``, de 0,05 em 0,05.
RUNE_RARITIES = ("Comum", "Rara", "Épica", "Lendária", "Mítica")
ENCHANTMENT_RARITIES = ("Comum", "Raro", "Épico", "Lendário", "Mítico")


def _values(*values: str) -> tuple[Decimal, ...]:
    return tuple(D(value) for value in values)


def _by_attribute(
    body: tuple[Decimal, ...], guard: tuple[Decimal, ...], point: tuple[Decimal, ...],
    evasion: tuple[Decimal, ...],
) -> dict[str, tuple[Decimal, ...]]:
    return {
        "HP": body, "ATQ": body, "DEF": guard, "AGI": guard,
        "PER": point, "CRIT": point, "Bloqueio": point, "Esquiva": evasion,
    }


# Autor, 2026-12-31: HP/ATQ/DEF/AGI subiram para cada raridade aparecer no atributo (o total
# é arredondado para cima e os valores antigos empatavam). Pedro, 2027-01-01: Comum e Raro valem o
# dobro; Épico ×1,75, Lendário ×1,6 e Mítico ×1,5, para o topo não decidir o PvP sozinho.
RUNE_GRADE_I = _by_attribute(
    _values("1.10", "2.20", "2.90", "3.50", "4.20"),
    _values("1.70", "3.30", "4.40", "5.35", "6.25"),
    _values("0.60", "1.10", "1.50", "1.75", "2.10"),
    _values("0.20", "0.30", "0.35", "0.50", "0.55"),
)
RUNE_GRADE_VI = _by_attribute(
    _values("2.00", "4.00", "5.25", "6.40", "7.50"),
    _values("3.00", "6.00", "7.90", "9.60", "11.25"),
    _values("1.00", "2.00", "2.65", "3.20", "3.75"),
    _values("0.30", "0.50", "0.70", "0.80", "1.00"),
)
ENCHANTMENT_GRADE_I = _by_attribute(
    _values("0.60", "1.10", "1.50", "1.75", "2.10"),
    _values("0.80", "1.70", "2.20", "2.65", "3.15"),
    _values("0.30", "0.60", "0.95", "1.35", "1.65"),
    _values("0.20", "0.30", "0.35", "0.50", "0.55"),
)
ENCHANTMENT_GRADE_VI = _by_attribute(
    _values("1.00", "2.00", "2.65", "3.20", "3.75"),
    _values("1.50", "3.00", "3.95", "4.80", "5.65"),
    _values("0.50", "1.00", "1.75", "2.40", "3.00"),
    _values("0.30", "0.50", "0.60", "0.80", "0.90"),
)
POTENCY_STEP = D("0.05")
# Runa Dupla (Mestria do Artífice): a família guarda as duas, ``"Brasa+Pedra"``.
DOUBLE_RUNE_MARK = "+"
DOUBLE_RUNE_SECOND_FACTOR = D("0.5")
GRADE_Q = (D("0.556"), D("0.625"), D("0.703"), D("0.791"), D("0.889"), D("1.000"))
SECONDARY_POOLS = {
    "Principal": ("ATQ", "AGI", "PER", "CRIT"),
    "Secundária": ("ATQ", "DEF", "PER", "CRIT", "Bloqueio"),
    "Cabeça": ("HP", "DEF", "PER", "CRIT"),
    "Torso": ("HP", "DEF", "Bloqueio"),
    "Mãos": ("ATQ", "AGI", "PER", "CRIT"),
    "Pés": ("HP", "DEF", "AGI", "Esquiva"),
    "Acessório": ("HP", "ATQ", "AGI", "PER", "CRIT", "Esquiva"),
    "Artefato": ("HP", "ATQ", "DEF", "PER", "CRIT", "Bloqueio"),
}
# Baseline v2.0 (escala FINAL §2.5): secundárias planas HP/ATQ/DEF/AGI; as de
# ponto percentual (PER, CRIT, Esquiva, Bloqueio) não mudam.
SECONDARY_SCALE = {
    "HP": D("55"), "ATQ": D("8.6"), "DEF": D("15"), "AGI": D("22.5"),
    "PER": D("0.80"), "CRIT": D("0.67"), "Esquiva": D("0.33"),
    "Bloqueio": D("0.95"),
}
RARITY_MULT = {
    "Comum": D("1"), "Raro": D("1.12"), "Épico": D("1.25"),
    "Lendário": D("1.40"), "Mítico": D("1.65"),
}
POINT_ATTRIBUTES = frozenset({"PER", "CRIT", "Esquiva", "Bloqueio"})


class EquipmentModificationError(ValueError):
    """A proposed equipment modification contradicts the canonical rules."""


@dataclass(frozen=True, slots=True)
class DismantleQuantities:
    basics: int
    catalysts: int
    fragments: int


def equipment_grade(item_level: int) -> int:
    if isinstance(item_level, bool) or not isinstance(item_level, int) or not 1 <= item_level <= 60:
        raise EquipmentModificationError("Equipment level must be in 1–60.")
    return (item_level - 1) // 10 + 1


def _item_slot(item_slot: str) -> str:
    if item_slot in SLOT_WEIGHTS:
        return item_slot
    assignment = assignment_for_item_slot(item_slot)
    if assignment is None:
        raise EquipmentModificationError("Unknown equipment slot.")
    return assignment.slot.value


def economy_sw(item_slot: str) -> int:
    return ECONOMY_SW[_item_slot(item_slot)]


def enhancement_crown_cost(item_level: int, item_slot: str, rarity: str, target_level: int) -> int:
    grade = equipment_grade(item_level)
    slot = _item_slot(item_slot)
    if rarity not in ENHANCEMENT_RARITY_COST or not 1 <= target_level <= 10:
        raise EquipmentModificationError("Invalid enhancement target or rarity.")
    amount = (
        D(ENHANCEMENT_BASE[grade - 1])
        * D(SLOT_WEIGHTS[slot]) / D(10)
        * ENHANCEMENT_RARITY_COST[rarity]
        * ENHANCEMENT_STEP_FACTOR[target_level - 1]
    )
    return ceil_int(amount)


def enhancement_fragment_cost(item_slot: str, target_level: int) -> int:
    if not 1 <= target_level <= 10:
        raise EquipmentModificationError("Invalid enhancement target.")
    return ENHANCEMENT_FRAGMENTS_PER_SW[target_level - 1] * economy_sw(item_slot)


def component_effect_pool(item_slot: str, affinity: str = "A") -> frozenset[str]:
    slot = _item_slot(item_slot)
    if slot == "2H":
        if affinity not in {"A", "B"}:
            raise EquipmentModificationError("Unknown two-handed affinity.")
        slot = "Principal" if affinity == "A" else "Secundária"
    elif affinity != "A":
        raise EquipmentModificationError("Normal equipment has one component affinity.")
    return COMPONENT_POOLS[slot]


def rune_compatible(item_slot: str, family: str, affinity: str = "A") -> bool:
    """Qualquer Runa serve em qualquer equipamento (decisão do autor, v1.4).

    Só continua valendo a conferência da afinidade (2H tem A e B; as demais peças só A).
    """
    if any(part not in RUNE_FAMILIES for part in family.split(DOUBLE_RUNE_MARK)):
        return False
    if DOUBLE_RUNE_MARK in family and any(
        part in BY_FAMILY for part in family.split(DOUBLE_RUNE_MARK)
    ):
        return False
    component_effect_pool(item_slot, affinity)
    return True


def enchantment_compatible(item_slot: str, family: str) -> bool:
    """Qualquer Encantamento serve em qualquer equipamento (decisão do autor, v1.4)."""
    if family not in ENCHANTMENT_FAMILIES:
        return False
    _item_slot(item_slot)
    return True


def enchantment_multiplier(item_slot: str, effect: str) -> int:
    """A 2H enchantment doubles only effects compatible with both affinities."""
    if _item_slot(item_slot) != "2H":
        return 1
    both_affinities = component_effect_pool("2H", "A") & component_effect_pool("2H", "B")
    return 2 if effect in both_affinities else 1


def _scaled_value(
    attribute: str, rarity: str, grade: int, *,
    rarity_names: tuple[str, ...], grade_i: Mapping[str, tuple[Decimal, ...]],
    grade_vi: Mapping[str, tuple[Decimal, ...]],
) -> Decimal:
    if attribute not in grade_vi or rarity not in rarity_names or not 1 <= grade <= 6:
        raise EquipmentModificationError("Unknown component potency.")
    index = rarity_names.index(rarity)
    if grade == 1:
        return grade_i[attribute][index]
    amount = grade_vi[attribute][index]
    if grade == 6:
        return amount
    steps = (amount * GRADE_Q[grade - 1] / POTENCY_STEP).quantize(D(1), rounding=ROUND_HALF_UP)
    return max(D(1), steps) * POTENCY_STEP


def _potency_text(attribute: str, amount: Decimal) -> str:
    suffix = " p.p." if attribute in POINT_ATTRIBUTES else "%"
    # A metade do segundo atributo da Runa Dupla pode ter três casas.
    places = ".2f" if amount == amount.quantize(D("0.01")) else ".3f"
    return f"{amount:{places}}{suffix}"


def _rune_value(attribute: str, rarity: str, grade: int) -> Decimal:
    return _scaled_value(
        attribute, rarity, grade,
        rarity_names=RUNE_RARITIES, grade_i=RUNE_GRADE_I, grade_vi=RUNE_GRADE_VI,
    )


def rune_potency_for(family: str, rarity: str, grade: int) -> str:
    """Valor da Runa; na Dupla, ``"1.20% + 1.10%"`` (o segundo atributo vale metade)."""
    if family in BY_FAMILY:
        return _special_potency(family, rarity)
    attribute = rune_family_attribute(family, grade)
    if attribute is None:
        raise EquipmentModificationError("Unknown Rune family.")
    potency = rune_potency_by_attribute(attribute, rarity, grade)
    if DOUBLE_RUNE_MARK not in family:
        return potency
    second = second_rune_attribute(family, grade)
    if second is None or second == attribute or rarity != "Mítica":
        raise EquipmentModificationError("Invalid double Rune.")
    half = _rune_value(second, rarity, grade) * DOUBLE_RUNE_SECOND_FACTOR
    return f"{potency} + {_potency_text(second, half)}"


def rune_potency_by_attribute(attribute: str, rarity: str, grade: int) -> str:
    """Valor da Runa (``"0.45%"`` ou ``"0.50 p.p."``) pelo atributo, raridade e Grau."""
    return _potency_text(attribute, _rune_value(attribute, rarity, grade))


def _special_potency(family: str, rarity: str) -> str:
    value = special_value(family, rarity)
    if value is None:
        raise EquipmentModificationError("Unknown component potency.")
    return f"{value:.2f}%"


def enchantment_potency_for(family: str, rarity: str, grade: int) -> str:
    if family in BY_FAMILY:
        return _special_potency(family, rarity)
    try:
        attribute = ENCHANTMENT_FAMILIES[family]
    except KeyError as exc:
        raise EquipmentModificationError("Unknown Enchantment family.") from exc
    return _potency_text(attribute, _scaled_value(
        attribute, rarity, grade,
        rarity_names=ENCHANTMENT_RARITIES,
        grade_i=ENCHANTMENT_GRADE_I, grade_vi=ENCHANTMENT_GRADE_VI,
    ))


def component_potency(component: Mapping[str, Any]) -> str:
    """Valor atual de uma Runa ou Encantamento guardado ou encaixado.

    O texto gravado no item pode ser de uma tabela antiga: quem manda é a família, a raridade e
    o Grau. Sem eles (registro antigo ou item de Receita), fica o texto gravado.
    """
    family, rarity, grade = (component.get(key) for key in ("family", "rarity", "grade"))
    potency = enchantment_potency_for if family in ENCHANTMENT_FAMILIES else rune_potency_for
    try:
        return potency(str(family), str(rarity), int(grade))
    except (EquipmentModificationError, TypeError, ValueError):
        return str(component.get("potency") or "")


def effective_enchantment_potency(
    item_slot: str, family: str, rarity: str, grade: int
) -> str:
    """Return the displayed effect, including the shared-affinity 2H bonus."""
    potency = enchantment_potency_for(family, rarity, grade)
    multiplier = enchantment_multiplier(item_slot, ENCHANTMENT_FAMILIES[family])
    suffix = " p.p." if ENCHANTMENT_FAMILIES[family] in POINT_ATTRIBUTES else "%"
    amount = D(potency.removesuffix(suffix)) * multiplier
    return f"{amount:.2f}{suffix}"


def parse_component_potency(value: str, attribute: str) -> Decimal:
    """Return fractional percent for core stats or percentage points for the rest."""
    if not isinstance(value, str):
        raise EquipmentModificationError("Component potency must be exact text.")
    suffix = " p.p." if attribute in POINT_ATTRIBUTES else "%"
    if not value.endswith(suffix):
        raise EquipmentModificationError("Component potency has the wrong unit.")
    try:
        amount = D(value[:-len(suffix)])
    except (ValueError, ArithmeticError) as exc:
        raise EquipmentModificationError("Invalid component potency.") from exc
    if not amount.is_finite() or amount <= 0:
        raise EquipmentModificationError("Invalid component potency.")
    return amount if attribute in POINT_ATTRIBUTES else amount / D(100)


def reroll_crown_cost(item_level: int, current_count: int) -> int:
    equipment_grade(item_level)
    if isinstance(current_count, bool) or not isinstance(current_count, int) or current_count < 0:
        raise EquipmentModificationError("Invalid reroll count.")
    factors = (D("0.50"), D("0.75"), D("1.00"), D("1.50"), D("2.00"))
    return ceil_crowns(factors[min(current_count, 4)], item_level)


def _secondary_names(secondaries: Sequence[Mapping[str, Any] | tuple[str, Any]]) -> tuple[str, ...]:
    names = tuple(
        str(value.get("attribute")) if isinstance(value, Mapping) else str(value[0])
        for value in secondaries
    )
    if len(set(names)) != len(names):
        raise EquipmentModificationError("Duplicate secondary attribute.")
    return names


def _stable_uniform_index(seed: str, size: int) -> int:
    """Map a deterministic hash stream uniformly into a finite candidate set."""
    if size < 1:
        raise EquipmentModificationError("Candidate set cannot be empty.")
    space = 1 << 256
    limit = space - (space % size)
    nonce = 0
    while True:
        digest = sha256(f"{seed}:{nonce}".encode()).digest()
        value = int.from_bytes(digest, "big")
        if value < limit:
            return value % size
        nonce += 1


def reroll_candidates(
    item_slot: str, secondaries: Sequence[Mapping[str, Any] | tuple[str, Any]], index: int,
) -> tuple[str, ...]:
    slot = "Principal" if _item_slot(item_slot) == "2H" else _item_slot(item_slot)
    names = _secondary_names(secondaries)
    if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(names):
        raise EquipmentModificationError("Invalid secondary index.")
    if any(name not in SECONDARY_POOLS[slot] for name in names):
        raise EquipmentModificationError("Secondary attribute does not fit the slot.")
    return tuple(name for name in SECONDARY_POOLS[slot] if name not in names)


def reroll_secondary(
    item_instance_id: str, item_slot: str, rarity: str, item_level: int,
    secondaries: Sequence[Mapping[str, Any] | tuple[str, Any]], index: int, target_count: int,
) -> dict[str, str]:
    """Select one legal identity and recompute its fixed share of item budget."""
    names = _secondary_names(secondaries)
    equipment_grade(item_level)
    if (
        not item_instance_id
        or rarity not in RARITY_MULT
        or len(names) == 0
        or isinstance(target_count, bool)
        or not isinstance(target_count, int)
        or target_count < 1
    ):
        raise EquipmentModificationError("Invalid reroll identity or item.")
    candidates = reroll_candidates(item_slot, secondaries, index)
    if not candidates:
        raise EquipmentModificationError("No legal secondary identity remains.")
    seed = f"{item_instance_id}:{target_count}:{index}"
    draw = _stable_uniform_index(seed, len(candidates))
    return _secondary(candidates[draw], item_slot, rarity, item_level, len(names))


def added_secondary(
    item_instance_id: str, item_slot: str, rarity: str, item_level: int,
    secondaries: Sequence[Mapping[str, Any] | tuple[str, Any]],
) -> dict[str, str] | None:
    """O atributo secundário que a peça ganha ao subir para ``rarity``; os outros não mudam."""
    names = _secondary_names(secondaries)
    slot = "Principal" if _item_slot(item_slot) == "2H" else _item_slot(item_slot)
    candidates = tuple(name for name in SECONDARY_POOLS[slot] if name not in names)
    if not candidates:
        return None
    draw = _stable_uniform_index(f"{item_instance_id}:elevate:{rarity}", len(candidates))
    return _secondary(candidates[draw], item_slot, rarity, item_level, len(names) + 1)


def _secondary(
    attribute: str, item_slot: str, rarity: str, item_level: int, count: int
) -> dict[str, str]:
    slot = _item_slot(item_slot)
    with localcontext() as ctx:
        ctx.prec = 50
        budget = D(SLOT_WEIGHTS[slot]) * (RARITY_MULT[rarity] - D(1)) / D(count)
        scale = (
            point_secondary_scale(item_level)
            if attribute in POINT_ATTRIBUTES
            else growth(item_level)
        )
        raw = budget * SECONDARY_SCALE[attribute] * scale
        if attribute in POINT_ATTRIBUTES:
            magnitude = max(
                D("0.25"),
                (raw / D("0.25")).quantize(D(1), rounding=ROUND_HALF_EVEN) * D("0.25"),
            )
        else:
            magnitude = game_ceil(raw)
    return {"attribute": attribute, "value": str(magnitude)}


def dismantle_quantities(item_slot: str, rarity: str) -> DismantleQuantities:
    sw = economy_sw(item_slot)
    if rarity == "Comum":
        return DismantleQuantities(sw, 0, 0)
    if rarity == "Raro":
        return DismantleQuantities(2 * sw, 0, sw)
    if rarity == "Épico":
        catalysts = int((D(sw) / D(2)).to_integral_value(rounding=ROUND_CEILING))
        return DismantleQuantities(3 * sw, catalysts, 2 * sw)
    if rarity == "Lendário":
        return DismantleQuantities(4 * sw, sw, 4 * sw)
    if rarity == "Mítico":
        return DismantleQuantities(6 * sw, 2 * sw, 8 * sw)
    raise EquipmentModificationError("Unknown equipment rarity.")
