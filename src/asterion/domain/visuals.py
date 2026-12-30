"""Visual/skin catalog (A6): presentation-only art bound to an appearance cosmetic.

A visual never carries game rules and never reads or infers ``weapon_family``
or other mechanical metadata (Weapon Metadata contract v1.0.0). Artwork is not bundled:
the image of a visual comes from configuration under the key ``image_key(visual_id)``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

VISUAL_KINDS = ("appearance",)
_VISUAL_ID = re.compile(r"^visual\.[a-z0-9_]+(\.[a-z0-9_]+)*$")


def image_key(visual_id: str) -> str:
    """Key of the configured image (``creation_images``) for a visual."""
    return visual_id


@dataclass(frozen=True, slots=True)
class VisualDefinition:
    visual_id: str
    kind: str
    name: str
    # Appearance visuals: the owned cosmetic (type "appearance") that unlocks it.
    cosmetic_id: str | None = None


def validate_visuals(visuals: tuple[VisualDefinition, ...], cosmetic_types: dict[str, str]) -> None:
    """Raise ValueError when the catalog is inconsistent."""
    seen: set[str] = set()
    bound: set[str] = set()
    for visual in visuals:
        if not _VISUAL_ID.match(visual.visual_id):
            raise ValueError(f"invalid visual id: {visual.visual_id!r}")
        if visual.visual_id in seen:
            raise ValueError(f"duplicate visual id: {visual.visual_id}")
        seen.add(visual.visual_id)
        if visual.kind not in VISUAL_KINDS:
            raise ValueError(f"unknown visual kind: {visual.kind}")
        if not visual.name.strip():
            raise ValueError(f"visual without name: {visual.visual_id}")
        if visual.cosmetic_id is None:
            raise ValueError(f"appearance visual needs cosmetic_id: {visual.visual_id}")
        if cosmetic_types.get(visual.cosmetic_id) != "appearance":
            raise ValueError(f"cosmetic is not an appearance: {visual.cosmetic_id}")
        binding = visual.cosmetic_id
        if binding in bound:
            raise ValueError(f"binding already used: {binding}")
        bound.add(binding)


# Aparências com arte (v1.72): uma por cosmético de aparência. Cada uma tem uma imagem
# por personagem (raça + gênero + classe); ver ``visual_art_key``.
VISUALS: tuple[VisualDefinition, ...] = (
    VisualDefinition(
        "visual.altos.sobrevivente_dos_altos",
        "appearance",
        "Sobrevivente dos Altos",
        cosmetic_id="cosmetic.appearance.altos.sobrevivente_dos_altos",
    ),
    VisualDefinition(
        "visual.confins.viajante_veu",
        "appearance",
        "Viajante do Véu",
        cosmetic_id="cosmetic.appearance.confins.viajante_veu",
    ),
    VisualDefinition(
        "visual.nareth.sobrevivente_de_nareth",
        "appearance",
        "Sobrevivente de Nareth",
        cosmetic_id="cosmetic.appearance.nareth.sobrevivente_de_nareth",
    ),
    VisualDefinition(
        "visual.tdo.errante_das_cinzas",
        "appearance",
        "Errante das Cinzas",
        cosmetic_id="cosmetic.appearance.tdo.errante_das_cinzas",
    ),
    VisualDefinition(
        "visual.vde.sobrevivente_dos_vales",
        "appearance",
        "Sobrevivente dos Vales",
        cosmetic_id="cosmetic.appearance.vde.sobrevivente_dos_vales",
    ),
    VisualDefinition(
        "visual.varzeas.sobrevivente",
        "appearance",
        "Sobrevivente das Várzeas",
        cosmetic_id="cosmetic.appearance.varzeas.sobrevivente",
    ),
    VisualDefinition(
        "visual.chamado.arauto_de_asterion",
        "appearance",
        "Arauto de Asterion",
        cosmetic_id="cosmetic.appearance.chamado.arauto_de_asterion",
    ),
    VisualDefinition(
        "visual.honra.traje_da_bandeira",
        "appearance",
        "Traje da Bandeira",
        cosmetic_id="cosmetic.appearance.honra.traje_da_bandeira",
    ),
    VisualDefinition(
        "visual.patrono.manto_do_patrono",
        "appearance",
        "Manto do Patrono",
        cosmetic_id="cosmetic.appearance.patrono.manto_do_patrono",
    ),
    VisualDefinition(
        "visual.cronica.itinerante_ecos",
        "appearance",
        "Itinerante dos Ecos",
        cosmetic_id="cos_cr01_aparencia_itinerante_ecos",
    ),
    VisualDefinition(
        "visual.cronica.quem_respondeu",
        "appearance",
        "Manto de Quem Respondeu",
        cosmetic_id="cos_cr01_aparencia_quem_respondeu",
    ),
    VisualDefinition(
        "visual.cronica.registrador_campo",
        "appearance",
        "Registrador de Campo",
        cosmetic_id="cos_cr01_aparencia_registrador_campo",
    ),
    VisualDefinition(
        "visual.cronica.ultima_leitura",
        "appearance",
        "Manto da Última Leitura",
        cosmetic_id="cos_cr01_aparencia_ultima_leitura",
    ),
)
VISUALS_BY_ID = {visual.visual_id: visual for visual in VISUALS}


def visual_art_key(visual_id: str, race: str, gender: str, character_class: str) -> str:
    """Key of the art of one appearance for one character (race + gender + class)."""
    return f"{visual_id}:char.{race}.{gender}.{character_class}"
VISUAL_BY_COSMETIC = {v.cosmetic_id: v for v in VISUALS if v.cosmetic_id is not None}
