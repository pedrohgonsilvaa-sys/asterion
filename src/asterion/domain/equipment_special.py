"""Equipamento Especial (spec docs/specs/ASTERION_SPEC_EQUIPAMENTO_ESPECIAL_v0.1.0_DECIDIDA.md).

Especial = Lendário com efeito próprio (``special_effect_id`` não nulo). Só Chefe ou masmorra.
O valor do efeito deriva da Escala: SW do slot x multiplicador de Lendário (sem constante nova).
Cada masmorra tem o seu Lendário, com nome e posição próprios (decisão de 2026-12-23). O
efeito em combate ainda não existe: a tela não promete número até o balanceamento definir.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from typing import Any

from asterion.domain.drop_table import is_special_eligible
from asterion.domain.equipment_modifications import RARITY_MULT, SLOT_WEIGHTS
from asterion.domain.regional_equipment import REGIONAL_TEMPLATES, RegionalTemplate
from asterion.domain.road import materialize_regional_equipment
from asterion.domain.weapon_metadata import weapon_definition

SPECIAL_RARITY = "Lendário"
SPECIAL_MARKER = "Especial"
BOSS_SPECIAL_NAME = "Troféu de Chefe"


@dataclass(frozen=True, slots=True)
class DungeonLegendary:
    family_id: str
    dungeon_name: str
    name: str
    slot: str
    description: str


DUNGEON_LEGENDARIES = {
    item.family_id: item
    for item in (
        DungeonLegendary(
            "dungeon.tdo.cripta_ocaso", "Cripta do Ocaso", "Sudário Final", "Torso",
            "O pano que cobriu o último nome da Cripta. Ainda guarda a forma de quem o vestiu.",
        ),
        DungeonLegendary(
            "dungeon.tdo.galerias_vigia", "Galerias do Vigia", "Lanterna Insone", "Artefato",
            "Ficou acesa depois que o último vigia dormiu. Ninguém achou o óleo que a alimenta.",
        ),
        DungeonLegendary(
            "dungeon.vde.fosso_raizes", "Fosso das Raízes", "Garra Funda", "Principal",
            "Raiz endurecida até virar arma. Aperta a mão de quem a segura, como se escolhesse.",
        ),
        DungeonLegendary(
            "dungeon.vde.santuario_no_antigo", "Santuário do Nó Antigo", "Primeiro Nó",
            "Acessório",
            "O laço de onde saíram todos os outros. Não tem ponta, e nenhuma lâmina o desfaz.",
        ),
        DungeonLegendary(
            "dungeon.nareth.galerias_meridiano", "Galerias do Meridiano", "Passos Eternos",
            "Pés",
            "Quem os calçou andou em linha reta e voltou ao começo. As solas nunca gastaram.",
        ),
        DungeonLegendary(
            "dungeon.nareth.observatorio_afundado", "Observatório Afundado", "Olho Submerso",
            "Cabeça",
            "A lente ainda aponta para um céu que afundou. Por ela, o escuro tem profundidade.",
        ),
        DungeonLegendary(
            "dungeon.varzeas.enfermaria_afundada", "Enfermaria Afundada", "Mãos Tardias",
            "Mãos",
            "Chegaram depois da hora em todas as camas. Seguram firme, para não falhar de novo.",
        ),
        DungeonLegendary(
            "dungeon.varzeas.cisterna_transferencia", "Cisterna de Transferência",
            "Coração Salgado", "Artefato",
            "Pulsa devagar dentro da crosta de sal. O ritmo muda quando alguém sangra por perto.",
        ),
        DungeonLegendary(
            "dungeon.altos.pedreira_contrapeso", "Pedreira do Contrapeso", "Queda Funda", "2H",
            "Feita da pedra que ninguém conseguiu erguer. Descer com ela é a parte fácil.",
        ),
        DungeonLegendary(
            "dungeon.altos.bastilha_profunda", "Bastilha Profunda", "Portão Mudo", "Secundária",
            "Um pedaço da porta que nunca abriu. Continua se recusando a deixar passar.",
        ),
        DungeonLegendary(
            "dungeon.confins.arquivo_retorno", "Arquivo do Retorno", "Página Viva", "Acessório",
            "A folha dobrada muda de texto quando não olham. A última linha é sempre sua.",
        ),
        DungeonLegendary(
            "dungeon.confins.camara_contradicoes", "Câmara das Contradições", "Duas Verdades",
            "Principal",
            "O fio corta de um jeito e a marca aparece de outro. As duas coisas aconteceram.",
        ),
    )
}
DUNGEON_LEGENDARY_BY_NAME = {item.name: item for item in DUNGEON_LEGENDARIES.values()}

# Decisão do autor (sem fonte numérica): 10% por Chefe, com pity.
BOSS_SPECIAL_CHANCE_PERCENT = 10
# PROVISÓRIO: N da garantia não foi definido pelo autor; 10 vitórias casa com 10%.
BOSS_SPECIAL_PITY_THRESHOLD = 10


def special_effect_value(slot: str) -> Decimal:
    """Valor derivado da Escala: SW do slot x multiplicador de Lendário."""
    return Decimal(SLOT_WEIGHTS[slot]) * RARITY_MULT[SPECIAL_RARITY]


def is_special(item: Mapping[str, Any]) -> bool:
    return bool(item.get("special_effect_id"))


def make_special(payload: dict[str, Any]) -> dict[str, Any]:
    """Marca um payload de equipamento como Especial (força Lendário + efeito próprio)."""
    slot = payload["slot"]
    payload["rarity"] = SPECIAL_RARITY
    payload["special_effect_id"] = f"especial:chefe:{slot}"
    payload["special_effect"] = {
        "name": BOSS_SPECIAL_NAME,
        "provisional": True,
        "value": str(special_effect_value(slot)),
    }
    return payload


def dungeon_legendary_payload(
    seed: str, family_id: str, region_key: str, level: int
) -> dict[str, Any]:
    """O Lendário próprio da masmorra: posição fixa; o tipo de arma ou de armadura é sorteado
    entre os da Região, com os atributos de um Lendário comum daquela posição."""
    legendary = DUNGEON_LEGENDARIES[family_id]
    candidates = [
        template
        for template in REGIONAL_TEMPLATES
        if template.region_key == region_key and _slot_of(template) == legendary.slot
    ]
    digest = sha256(f"{seed}:dungeon-legendary".encode()).digest()
    template = candidates[int.from_bytes(digest[:8], "big") % len(candidates)]
    payload = make_special(
        materialize_regional_equipment(seed, SPECIAL_RARITY, level, template.template_id)
    )
    payload["item_name"] = legendary.name
    payload["special_effect_id"] = f"especial:{family_id}"
    payload["special_effect"]["name"] = legendary.dungeon_name
    return payload


def _slot_of(template: RegionalTemplate) -> str:
    weapon_type_id = getattr(template, "weapon_type_id", None)
    if weapon_type_id is None:
        return template.slot
    return weapon_definition(weapon_type_id).persisted_item_slot


def boss_special_roll(draw_percent: int, pity: int) -> tuple[bool, int]:
    """Chefe de caça: ``draw_percent`` em [0, 100). Devolve (é especial, novo pity)."""
    if pity + 1 >= BOSS_SPECIAL_PITY_THRESHOLD or draw_percent < BOSS_SPECIAL_CHANCE_PERCENT:
        return True, 0
    return False, pity + 1


def maybe_special_for_source(source: str, rarity: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Masmorra/Chefe: um Lendário sorteado vira Especial. Outras fontes: nunca."""
    if is_special_eligible(source) and rarity == SPECIAL_RARITY:
        return make_special(payload)
    return payload


def special_label(item: Mapping[str, Any]) -> str | None:
    """Linha de tela: marcador + texto do efeito; ``None`` para Lendário comum."""
    if not is_special(item):
        return None
    effect = item.get("special_effect") or {}
    name = str(effect.get("name") or BOSS_SPECIAL_NAME)
    if name == "Especial provisório":  # itens gravados antes de 2026-12-23
        name = BOSS_SPECIAL_NAME
    return f"{SPECIAL_MARKER}: {name}"
