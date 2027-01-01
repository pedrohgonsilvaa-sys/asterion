"""Passivas de equipamento (itens v0.2.0 §4, aprovada em 2026-12-28).

Cada peça tem no máximo uma, sorteada na lista do seu tipo. Armas e armaduras só têm no Lendário
e no Mítico; Acessório e Artefato, a partir do Épico. O item de Missão Principal não recebe outra:
o efeito dele já é a passiva (decisão do autor, 2026-12-28).

O sorteio sai do ID da peça, que nunca muda. Assim as peças que já existiam recebem a sua uma
vez só, sem mexer no banco, e elevar a raridade mantém a passiva. ``passive_id`` no item só existe
quando a Mestria do Ofício escolheu.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from typing import Any

from asterion.domain.content_sets import FLAGELO_SET_OF_REGION, SETS
from asterion.domain.mission_effects import mission_effect_of
from asterion.domain.special_components import BY_FAMILY, SPECIALS, special_value

D = Decimal

WEAPON, ARMOR, ACCESSORY, ARTIFACT = "arma", "armadura", "acessorio", "artefato"
EPIC, LEGENDARY, MYTHIC = "Épico", "Lendário", "Mítico"

SANGRIA, PECONHA, BRASA = "sangria", "peconha", "brasa"
ALGOZ, EXECUTOR, SEDE, FIO_PRECISO = "algoz", "executor", "sede", "fio_preciso"
PASSO_LEVE, GUARDA_ALTA, MURALHA = "passo_leve", "guarda_alta", "muralha"
ESPINHOS, COURO_GROSSO, VIGOR_DA_CARNE = "espinhos", "couro_grosso", "vigor_da_carne"
IMPETO, CONTRAGOLPE, REVIDE = "impeto", "contragolpe", "revide"
CARNICEIRO, PRIMEIRO_SANGUE, MAO_DO_ALQUIMISTA = (
    "carniceiro", "primeiro_sangue", "mao_do_alquimista",
)
ULTIMO_SUSPIRO, CALICE, VINCULO = "ultimo_suspiro", "calice", "vinculo"
PELE_DE_CINZA, ECO, VEU_PARTIDO = "pele_de_cinza", "eco", "veu_partido"

EXECUTOR_HP = D("0.30")
PELE_DE_CINZA_HP = D("0.40")
IMPETO_TURNS = 2
BARRIER_TURNS = 2  # Muralha, Último Suspiro e Véu Partido (autor, 2026-12-28)
IMPETO_EFFECT = "passive.impeto"

# Dano contínuo que cada passiva de arma aplica.
DOT_OF = {SANGRIA: "bleed", PECONHA: "poison", BRASA: "burn"}
# Atributos em pontos percentuais: entram na ficha de combate da luta.
STAT_OF = {FIO_PRECISO: "crit", PASSO_LEVE: "evasion", GUARDA_ALTA: "block"}
PASSIVE_OF_STAT = {stat: passive_id for passive_id, stat in STAT_OF.items()}


@dataclass(frozen=True, slots=True)
class Passive:
    id: str
    name: str
    kind: str
    text: str  # ``{v}`` é o valor da raridade
    values: Mapping[str, Decimal]
    works_in_pvp: bool = True

    def describe(self, rarity: str) -> str:
        value = self.values[rarity]
        shown = value if self.id in STAT_OF else value * 100
        number = format(shown, "f")
        number = number.rstrip("0").rstrip(".") if "." in number else number
        return self.text.format(v=number.replace(".", ","))


def _high(legendary: str, mythic: str) -> dict[str, Decimal]:
    return {LEGENDARY: D(legendary), MYTHIC: D(mythic)}


def _jewel(epic: str, legendary: str, mythic: str) -> dict[str, Decimal]:
    return {EPIC: D(epic), **_high(legendary, mythic)}


PASSIVES: tuple[Passive, ...] = (
    Passive(SANGRIA, "Sangria", WEAPON,
            "Seus golpes têm {v}% de chance de aplicar 1 acúmulo de Sangramento por 2 turnos.",
            _high("0.12", "0.18")),
    Passive(PECONHA, "Peçonha", WEAPON,
            "Seus golpes têm {v}% de chance de aplicar 1 acúmulo de Veneno por 3 turnos.",
            _high("0.12", "0.18")),
    Passive(BRASA, "Brasa", WEAPON,
            "Seus golpes têm {v}% de chance de aplicar 1 acúmulo de Queimadura por 2 turnos.",
            _high("0.12", "0.18")),
    Passive(ALGOZ, "Algoz", WEAPON,
            "Seus golpes causam {v}% mais dano em alvos com efeito negativo.",
            _high("0.06", "0.09")),
    Passive(EXECUTOR, "Executor", WEAPON,
            "Seus golpes causam {v}% mais dano em alvos com menos de 30% do HP.",
            _high("0.08", "0.12")),
    Passive(SEDE, "Sede", WEAPON,
            "Você recupera {v}% do dano que seus golpes causam.",
            _high("0.03", "0.045")),
    Passive(FIO_PRECISO, "Fio Preciso", WEAPON,
            "Você tem +{v}% de chance de Crítico em combate.",
            _high("3", "4.5")),
    Passive(PASSO_LEVE, "Passo Leve", ARMOR,
            "Você tem +{v}% de Esquiva em combate.",
            _high("1.5", "2.25")),
    Passive(GUARDA_ALTA, "Guarda Alta", ARMOR,
            "Você tem +{v}% de Bloqueio em combate.",
            _high("3", "4.5")),
    Passive(MURALHA, "Muralha", ARMOR,
            "Você começa a luta com uma Barreira de {v}% do HP máximo por 2 turnos.",
            _high("0.06", "0.09")),
    Passive(ESPINHOS, "Espinhos", ARMOR,
            "Quem acerta você recebe de volta {v}% do dano que causou.",
            _high("0.05", "0.075")),
    Passive(COURO_GROSSO, "Couro Grosso", ARMOR,
            "Você sofre {v}% menos dano de Sangramento, Veneno e Queimadura.",
            _high("0.15", "0.22")),
    Passive(VIGOR_DA_CARNE, "Vigor da Carne", ARMOR,
            "Você recebe {v}% mais cura.",
            _high("0.06", "0.09")),
    Passive(IMPETO, "Ímpeto", ACCESSORY,
            "Depois de um Crítico, você tem +{v}% de ATQ por 2 turnos.",
            _jewel("0.04", "0.06", "0.09")),
    Passive(CONTRAGOLPE, "Contragolpe", ACCESSORY,
            "Depois de esquivar, o seu próximo golpe causa {v}% mais dano.",
            _jewel("0.10", "0.15", "0.22")),
    Passive(REVIDE, "Revide", ACCESSORY,
            "Depois de bloquear, o seu próximo golpe causa {v}% mais dano.",
            _jewel("0.10", "0.15", "0.22")),
    Passive(CARNICEIRO, "Carniceiro", ACCESSORY,
            "Seus golpes causam {v}% mais dano por efeito negativo diferente no alvo.",
            _jewel("0.02", "0.03", "0.045")),
    Passive(PRIMEIRO_SANGUE, "Primeiro Sangue", ACCESSORY,
            "O seu primeiro golpe da luta causa {v}% mais dano.",
            _jewel("0.20", "0.30", "0.45")),
    Passive(MAO_DO_ALQUIMISTA, "Mão do Alquimista", ACCESSORY,
            "Seus óleos e arremessáveis causam {v}% mais dano.",
            _jewel("0.10", "0.15", "0.22")),
    Passive(ULTIMO_SUSPIRO, "Último Suspiro", ARTIFACT,
            "Uma vez por luta, em vez de cair, você fica com 1 de HP e ganha uma Barreira de {v}% "
            "do HP máximo por 2 turnos (exceto PvP).",
            _jewel("0.05", "0.08", "0.12"), works_in_pvp=False),
    Passive(CALICE, "Cálice", ARTIFACT,
            "Seus frascos curam {v}% a mais.",
            _jewel("0.08", "0.12", "0.18")),
    Passive(VINCULO, "Vínculo", ARTIFACT,
            "Quando você cura, o aliado mais ferido recebe mais {v}% dessa cura.",
            _jewel("0.10", "0.15", "0.22")),
    Passive(PELE_DE_CINZA, "Pele de Cinza", ARTIFACT,
            "Com menos de 40% do HP, você recebe {v}% menos dano.",
            _jewel("0.04", "0.06", "0.09")),
    Passive(ECO, "Eco", ARTIFACT,
            "Suas Artes têm {v}% de chance de não entrar em recarga.",
            _jewel("0.06", "0.09", "0.13")),
    Passive(VEU_PARTIDO, "Véu Partido", ARTIFACT,
            "Uma vez por luta, ao sofrer o primeiro efeito negativo, você ganha uma Barreira de "
            "{v}% do HP máximo por 2 turnos.",
            _jewel("0.05", "0.08", "0.12")),
)
# Sets especiais (§5): bônus por 2 e 4 peças. Entram junto das passivas na ficha da luta, então
# usam os mesmos caminhos: metade entre jogadores, Histórico, Flagelo e Ruptura.
SET = "conjunto"
SET_ESTANDARTE_2, SET_ESTANDARTE_4 = "conjunto_estandarte_2", "conjunto_estandarte_4"
SET_VIGILIA_2, SET_VIGILIA_4 = "conjunto_vigilia_2", "conjunto_vigilia_4"
SET_VEU_2, SET_VEU_4 = "conjunto_veu_2", "conjunto_veu_4"
SET_NAMES = {
    "estandarte": "Conjunto do Estandarte",
    "vigilia": "Conjunto da Vigília",
    "veu": "Conjunto do Véu",
}


def _set(passive_id: str, set_key: str, text: str, value: str, pvp: bool = True) -> Passive:
    return Passive(passive_id, SET_NAMES[set_key], SET, text, {SET: D(value)}, works_in_pvp=pvp)


SET_BONUSES: dict[str, tuple[tuple[int, Passive], ...]] = {
    "estandarte": (
        (2, _set(SET_ESTANDARTE_2, "estandarte", "recebe +5% de cura e Barreira", "0.05")),
        (4, _set(SET_ESTANDARTE_4, "estandarte",
                 "o grupo começa a luta com Barreira de 6% do HP por 2 turnos", "0.06")),
    ),
    "vigilia": (
        (2, _set(SET_VIGILIA_2, "vigilia",
                 "recebe 10% de chance por golpe de aplicar Sangramento por 2 turnos", "0.10")),
        (4, _set(SET_VIGILIA_4, "vigilia",
                 "recebe +15% de dano no golpe seguinte a uma esquiva ou um bloqueio", "0.15")),
    ),
    "veu": (
        (2, _set(SET_VEU_2, "veu", "recebe +5% de dano em alvo com efeito negativo", "0.05")),
        (4, _set(SET_VEU_4, "veu",
                 "ignora o primeiro efeito negativo da luta (exceto PvP)", "1",
                 pvp=False)),
    ),
}
for _key, (_name, _two, _four) in SETS.items():
    SET_NAMES[_key] = _name
    SET_BONUSES[_key] = (
        (2, _set(f"conjunto_{_key}_2", _key, *_two)),
        (4, _set(f"conjunto_{_key}_4", _key, *_four)),
    )
DOT_OF[SET_VIGILIA_2] = "bleed"
PASSIVE_BY_ID = {
    passive.id: passive
    for passive in (
        *PASSIVES,
        *(bonus for rows in SET_BONUSES.values() for _, bonus in rows),
        # Runas e Encantamentos de luta: o Histórico acha o nome por aqui.
        *(Passive(item.effect_id, item.title, "componente", item.text, {}) for item in SPECIALS),
    )
}


def set_of(template_id: str | None) -> str | None:
    """O set especial da peça: ``equipment.<set>.…``."""
    parts = str(template_id or "").split(".")
    if len(parts) > 3 and parts[1] == "flagelo":
        return FLAGELO_SET_OF_REGION.get(parts[2])
    return parts[1] if len(parts) > 2 and parts[1] in SET_BONUSES else None


def set_description(set_key: str) -> str:
    return " ".join(f"Com {pieces} peças {bonus.text}." for pieces, bonus in SET_BONUSES[set_key])
PASSIVES_BY_KIND = {
    kind: tuple(passive.id for passive in PASSIVES if passive.kind == kind)
    for kind in (WEAPON, ARMOR, ACCESSORY, ARTIFACT)
}
MASTERY_CHOICES = 3
OPTIONS_KEY = "passive_options"  # as 3 da Mestria, até o artesão escolher
CHOOSER_KEY = "passive_chooser"  # só quem fabricou escolhe


def passive_kind(item_slot: str, core: Iterable[str]) -> str | None:
    """A lista de passivas da peça. O Escudo, de núcleo HP e DEF, conta como armadura."""
    if item_slot in {"Principal", "2H"}:
        return WEAPON
    if item_slot == "Secundária":
        return ARMOR if set(core) == {"HP", "DEF"} else WEAPON
    if item_slot in {"Cabeça", "Torso", "Mãos", "Pés"}:
        return ARMOR
    return {"Acessório": ACCESSORY, "Artefato": ARTIFACT}.get(item_slot)


def has_passive(kind: str | None, rarity: str) -> bool:
    if kind is None:
        return False
    return rarity in PASSIVE_BY_ID[PASSIVES_BY_KIND[kind][0]].values


def _draw(seed: str, modulo: int) -> int:
    return int.from_bytes(sha256(seed.encode()).digest()[:8], "big") % modulo


def drawn_passive(item_instance_id: str, kind: str) -> str:
    options = PASSIVES_BY_KIND[kind]
    return options[_draw(f"{item_instance_id}:passive", len(options))]


def mastery_options(seed: str, kind: str) -> tuple[str, ...]:
    """Mestria (Ofício 30): 3 passivas diferentes, das quais o artesão escolhe 1."""
    pool = list(PASSIVES_BY_KIND[kind])
    return tuple(
        pool.pop(_draw(f"{seed}:passive.option.{index}", len(pool)))
        for index in range(MASTERY_CHOICES)
    )


def passive_of(
    payload: Mapping[str, Any], *, item_instance_id: str, item_slot: str, rarity: str
) -> str | None:
    """A passiva da peça, ou ``None`` se ela não tem."""
    if mission_effect_of(payload) is not None:
        return None
    # O ID vai também dentro do item, e é o mesmo na bolsa, no Mercado e nas Entregas.
    item_instance_id = str(payload.get("item_instance_id") or item_instance_id)
    core = payload.get("core")
    kind = passive_kind(item_slot, core if isinstance(core, Mapping) else ())
    if kind is None or not has_passive(kind, rarity):
        return None
    chosen = payload.get("passive_id")
    if chosen in PASSIVES_BY_KIND[kind]:
        return chosen
    options = payload.get(OPTIONS_KEY)
    if isinstance(options, (list, tuple)) and options and options[0] in PASSIVES_BY_KIND[kind]:
        return options[0]  # vendida antes da escolha: fica a primeira
    return drawn_passive(item_instance_id, kind)


def passive_line(passive_id: str, rarity: str) -> str:
    """Na ficha vai só o efeito, sem o nome: o 🌟 já diz que é passiva."""
    return PASSIVE_BY_ID[passive_id].describe(rarity)


def active_passives(items: Iterable[Any]) -> dict[str, Decimal]:
    """Passivas das peças equipadas e bônus de set. A mesma em duas peças não soma."""
    result: dict[str, Decimal] = {}
    pieces: dict[str, int] = {}
    for item in items:
        if item.set_key is not None:
            pieces[item.set_key] = pieces.get(item.set_key, 0) + 1  # 2H conta 1
        if item.passive is not None:
            value = PASSIVE_BY_ID[item.passive].values[item.rarity]
            result[item.passive] = max(value, result.get(item.passive, value))
        parts = (
            getattr(item, "rune", None), getattr(item, "enchantment", None),
            *(rune for _, rune in getattr(item, "runes", ())),
        )
        for part in parts:
            if part is None or (value := special_value(part.family, part.rarity)) is None:
                continue
            effect_id = BY_FAMILY[part.family].effect_id
            result[effect_id] = max(value / 100, result.get(effect_id, value / 100))
    for set_key, count in pieces.items():
        for needed, bonus in SET_BONUSES[set_key]:
            if count >= needed:
                result[bonus.id] = bonus.values[SET]
    return dict(sorted(result.items()))
