"""Itens das missões: os 3 exclusivos no fim de cada ato e o Raro da 3ª Secundária.

Decisões do autor: os 3 do ato são arma, armadura e joia do conjunto do chefe, Épicos e
vinculados, todos com o mesmo efeito (``mission_effects``); arma e armadura só entre as que o
personagem sabe usar, sem escudo; a joia é acessório nos atos ímpares e artefato nos pares.
Nível do item: 10, 20, 30, 40, 50 e 60. A 3ª Secundária dá 1 Raro vinculado da Região.
"""

from __future__ import annotations

from hashlib import sha256

from asterion.domain.regional_equipment import (
    MISSION_SET_SUFFIX,
    MISSION_TEMPLATES,
    REGION_IDS,
    RegionalArmorTemplate,
    RegionalJewelTemplate,
    RegionalWeaponTemplate,
    regional_armor_templates,
    regional_jewel_templates,
    regional_weapon_templates,
)
from asterion.domain.road import materialize_regional_equipment
from asterion.domain.weapon_proficiency import (
    IDENTITY_FAMILY,
    ProficiencyFamily,
    WeaponIdentity,
    class_allows_identity,
    weapon_identity_for_type,
)

REWARD_RARITY = "Épico"
SIDE_RARITY = "Raro"
_SETS = tuple(MISSION_SET_SUFFIX)


def _pick(seed: str, options: tuple):
    return options[int.from_bytes(sha256(seed.encode()).digest()[:8], "big") % len(options)]


def _usable(
    templates: tuple, character_class: str, families: frozenset[ProficiencyFamily]
) -> tuple:
    allowed = []
    for template in templates:
        identity = weapon_identity_for_type(template.weapon_type_id)
        if (
            identity is not None
            and identity is not WeaponIdentity.SHIELD
            and class_allows_identity(character_class, identity)
        ):
            allowed.append((template, IDENTITY_FAMILY[identity] in families))
    trained = tuple(template for template, known in allowed if known)
    return trained or tuple(template for template, _ in allowed)


def usable_weapons(
    set_key: str, character_class: str, families: frozenset[ProficiencyFamily]
) -> tuple:
    """Armas do conjunto (ou da Região) que o personagem sabe usar, sem escudo."""
    if set_key in REGION_IDS:
        templates = regional_weapon_templates(set_key)
    else:
        templates = tuple(
            t for t in MISSION_TEMPLATES[set_key] if isinstance(t, RegionalWeaponTemplate)
        )
    return _usable(templates, character_class, families)


def _usable_armors(templates: tuple, armor_classes: frozenset[str]) -> tuple:
    return tuple(t for t in templates if t.armor_class in armor_classes) or templates


def set_of_act(act: int) -> str:
    return _SETS[act - 1]


def act_reward_items(
    seed: str,
    act: int,
    character_class: str,
    families: frozenset[ProficiencyFamily],
    armor_classes: frozenset[str],
) -> tuple[dict, dict, dict]:
    set_key = set_of_act(act)
    pieces = MISSION_TEMPLATES[set_key]
    armors = tuple(t for t in pieces if isinstance(t, RegionalArmorTemplate))
    jewel_slot = "Acessório" if act % 2 else "Artefato"
    jewels = tuple(
        t for t in pieces if isinstance(t, RegionalJewelTemplate) and t.slot == jewel_slot
    )
    chosen = (
        ("weapon", usable_weapons(set_key, character_class, families)),
        ("armor", _usable_armors(armors, armor_classes)),
        ("jewel", jewels),
    )
    items = []
    for part, options in chosen:
        template = _pick(f"{seed}:{part}", options)
        payload = materialize_regional_equipment(
            f"{seed}:{part}", REWARD_RARITY, 10 * act, template.template_id, bound=True
        )
        payload["special_effect_id"] = f"missao:{set_key}"
        items.append(payload)
    return tuple(items)


def side_reward_item(
    seed: str,
    region_number: int,
    region_key: str,
    character_class: str,
    families: frozenset[ProficiencyFamily],
    armor_classes: frozenset[str],
) -> dict:
    """1 Raro vinculado da Região, de um tipo que o personagem sabe usar."""
    options = _pick(
        f"{seed}:part",
        (
            usable_weapons(region_key, character_class, families),
            _usable_armors(regional_armor_templates(region_key), armor_classes),
            regional_jewel_templates(region_key),
        ),
    )
    template = _pick(f"{seed}:piece", options)
    return materialize_regional_equipment(
        seed, SIDE_RARITY, 10 * region_number, template.template_id, bound=True
    )
