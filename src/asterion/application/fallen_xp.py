"""Penalidade de morte em PvE ("XP caído"): regras comuns a todos os modos.

Spec: docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.2.0_FINAL.md (§5, §7, §10).
As funções alteram o personagem já travado (with_for_update) pelo chamador, na
transação dele. Não fazem commit.
"""

from __future__ import annotations

from dataclasses import dataclass

from asterion.domain.leveling import MAX_LEVEL

SCOPE_REGION = "region"
SCOPE_DUNGEON = "dungeon"
SCOPE_FLAGELO = "flagelo"
SCOPE_EVENT = "event"
SCOPE_KINDS = frozenset({SCOPE_REGION, SCOPE_DUNGEON, SCOPE_FLAGELO, SCOPE_EVENT})


@dataclass(frozen=True, slots=True)
class FallenXpDeathResult:
    """Resultado de uma morte: o que caiu e o que se perdeu de vez."""

    applied: bool
    fallen: int = 0
    lost_previous: int = 0


def apply_pve_death(character, scope_kind: str, scope_id: str, source: str) -> FallenXpDeathResult:
    """Zera o XP do nível e o guarda como caído; o caído antigo some (L2).

    `source` identifica a morte (ex.: "<encontro>:<personagem>"); repetir o mesmo
    `source` não aplica nada (idempotência, B6/CA23).
    """
    if scope_kind not in SCOPE_KINDS:
        raise ValueError(f"scope_kind inválido: {scope_kind}")
    if character.fallen_xp_source == source:
        return FallenXpDeathResult(applied=False)
    lost_previous = int(character.fallen_xp or 0)
    fallen = int(character.xp or 0) if character.level < MAX_LEVEL else 0
    character.xp = 0
    character.fallen_xp = fallen
    if fallen > 0:
        character.fallen_xp_level = character.level
        character.fallen_xp_scope_kind = scope_kind
        character.fallen_xp_scope_id = scope_id
    else:
        character.fallen_xp_level = None
        character.fallen_xp_scope_kind = None
        character.fallen_xp_scope_id = None
    character.fallen_xp_source = source
    return FallenXpDeathResult(applied=True, fallen=fallen, lost_previous=lost_previous)


def recover_fallen_xp(character, scope_kind: str, scope_id: str) -> int:
    """Devolve o XP caído se o lugar for o mesmo. Devolve o valor recuperado.

    O chamador só deve chamar para quem venceu vivo, e depois rodar
    `consolidate_character_level` (a subida de nível é normal, §7.2).
    """
    amount = int(character.fallen_xp or 0)
    if (
        amount <= 0
        or character.fallen_xp_scope_kind != scope_kind
        or character.fallen_xp_scope_id != scope_id
    ):
        return 0
    if character.level < MAX_LEVEL:
        character.xp = int(character.xp or 0) + amount
    clear_fallen_xp(character, keep_source=True)
    return amount


def clear_fallen_xp(character, *, keep_source: bool = False) -> None:
    """Zera o XP caído (recuperação, Ascensão de Legado)."""
    character.fallen_xp = 0
    character.fallen_xp_level = None
    character.fallen_xp_scope_kind = None
    character.fallen_xp_scope_id = None
    if not keep_source:
        character.fallen_xp_source = None
