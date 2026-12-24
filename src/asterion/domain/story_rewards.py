"""Os 3 itens que o jogador vê no fim de cada ato: arma, armadura e joia.

Regra aprovada (roteiro §11 e decisões de 2026-12-24): sempre Épicos e vinculados, das peças
da Região do ato; arma e armadura só entre as que o personagem já sabe usar; a joia é
acessório nos atos ímpares e artefato nos pares. Nível do item: 10, 20, 30, 40, 50 e 60.
"""

from __future__ import annotations

from hashlib import sha256

from asterion.domain.regional_equipment import (
    regional_armor_templates,
    regional_jewel_templates,
    regional_weapon_templates,
)
from asterion.domain.road import materialize_equipment
from asterion.domain.weapon_metadata import weapon_definition
from asterion.domain.weapon_proficiency import (
    IDENTITY_FAMILY,
    ProficiencyFamily,
    class_allows_identity,
    weapon_identity_for_type,
)

REWARD_RARITY = "Épico"
_MAX_TRIES = 5000  # a chance de cada nome é 1 em até 20: isto nunca chega perto do limite


def _pick(seed: str, options: tuple):
    return options[int.from_bytes(sha256(seed.encode()).digest()[:8], "big") % len(options)]


def _named_item(seed: str, region_key: str, slot: str, name: str, level: int) -> dict:
    """Peça regional com nome certo, pelo mesmo gerador de itens do resto do jogo."""
    for attempt in range(_MAX_TRIES):
        payload = materialize_equipment(
            f"{seed}:{attempt}",
            REWARD_RARITY,
            level,
            forced_slot=slot,
            bound=True,
            region_key=region_key,
        )
        if payload["item_name"] == name:
            return payload
    raise RuntimeError(f"peça regional nunca sorteada: {name!r}")


def usable_weapons(
    region_key: str, character_class: str, families: frozenset[ProficiencyFamily]
) -> tuple:
    allowed = []
    for template in regional_weapon_templates(region_key):
        identity = weapon_identity_for_type(template.weapon_type_id)
        if identity is not None and class_allows_identity(character_class, identity):
            allowed.append((template, IDENTITY_FAMILY[identity] in families))
    trained = tuple(template for template, known in allowed if known)
    return trained or tuple(template for template, _ in allowed)


def act_reward_items(
    seed: str,
    act: int,
    region_key: str,
    character_class: str,
    families: frozenset[ProficiencyFamily],
    armor_classes: frozenset[str],
) -> tuple[dict, dict, dict]:
    level = 10 * act
    weapon = _pick(f"{seed}:weapon", usable_weapons(region_key, character_class, families))
    armor = _pick(
        f"{seed}:armor",
        tuple(
            template
            for template in regional_armor_templates(region_key)
            if template.armor_class in armor_classes
        )
        or regional_armor_templates(region_key),
    )
    jewel_slot = "Acessório" if act % 2 else "Artefato"
    jewel = _pick(
        f"{seed}:jewel",
        tuple(t for t in regional_jewel_templates(region_key) if t.slot == jewel_slot),
    )
    weapon_slot = weapon_definition(weapon.weapon_type_id).persisted_item_slot
    return tuple(
        _named_item(f"{seed}:{part}", region_key, slot, name, level)
        for part, slot, name in (
            ("weapon", weapon_slot, weapon.display_name),
            ("armor", armor.slot, armor.display_name),
            ("jewel", jewel_slot, jewel.display_name),
        )
    )
