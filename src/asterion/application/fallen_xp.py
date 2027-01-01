"""Penalidade de morte em PvE ("XP caído"): regras comuns a todos os modos.

Spec: docs/specs/ASTERION_SPEC_PENALIDADE_MORTE_PVE_v0.2.0_FINAL.md (§5, §7, §10), com a
quantidade de docs/specs/ASTERION_ENCONTROS_DESBRAVAR_v1.0.0.md §4: cai só uma parte do XP.
As funções alteram o personagem já travado (with_for_update) pelo chamador, na
transação dele. Não fazem commit.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select

from asterion.domain.leveling import MAX_LEVEL
from asterion.infrastructure.db.models import Character

SCOPE_REGION = "region"
SCOPE_DUNGEON = "dungeon"
SCOPE_FLAGELO = "flagelo"
SCOPE_EVENT = "event"
# Parte do XP do nível atual que cai numa derrota (decisão do Pedro, 2026-12-28: perda pequena).
FALLEN_XP_PERCENT = 10
# Antes deste nível a derrota não tira XP (pedido do Pedro, 2027-01-01): quem começa ainda aprende.
FALLEN_XP_MIN_LEVEL = 5

SCOPE_KINDS = frozenset({SCOPE_REGION, SCOPE_DUNGEON, SCOPE_FLAGELO, SCOPE_EVENT})


@dataclass(frozen=True, slots=True)
class FallenXpDeathResult:
    """Resultado de uma morte: o que caiu e o que se perdeu de vez."""

    applied: bool
    fallen: int = 0
    lost_previous: int = 0


def apply_pve_death(character, scope_kind: str, scope_id: str, source: str) -> FallenXpDeathResult:
    """Tira parte do XP do nível e a guarda como caída; a caída antiga some (L2).

    `source` identifica a morte (ex.: "<encontro>:<personagem>"); repetir o mesmo
    `source` não aplica nada (idempotência, B6/CA23).
    """
    if scope_kind not in SCOPE_KINDS:
        raise ValueError(f"scope_kind inválido: {scope_kind}")
    if character.fallen_xp_source == source:
        return FallenXpDeathResult(applied=False)
    if character.level < FALLEN_XP_MIN_LEVEL:
        character.fallen_xp_source = source
        return FallenXpDeathResult(applied=True)
    lost_previous = int(character.fallen_xp or 0)
    current = int(character.xp or 0) if character.level < MAX_LEVEL else 0
    fallen = -(-current * FALLEN_XP_PERCENT // 100)  # arredonda para cima
    character.xp = current - fallen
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


def fallen_from(character, source: str) -> int:
    """XP que caiu nesta derrota e ainda espera ser recuperado (para o aviso da tela)."""
    return int(character.fallen_xp or 0) if character.fallen_xp_source == source else 0


async def drop_event_xp(
    sessions, character_ids: Iterable[UUID], scope_kind: str, scope_id: str, source: str
) -> None:
    """Quedas de uma rodada de evento, depois de ela fechar.

    Uma transação por personagem: a rodada já trava o evento, e travar o personagem dentro
    dela inverteria a ordem usada na entrada (deadlock). O mesmo ``source`` em todo o evento
    faz só a primeira queda tirar XP, porque nele o jogador cai e volta várias vezes.
    """
    for character_id in sorted(character_ids, key=str):
        async with sessions.begin() as session:
            character = await session.scalar(
                select(Character).where(Character.id == character_id).with_for_update()
            )
            if character is not None:
                apply_pve_death(character, scope_kind, scope_id, source)


def clear_fallen_xp(character, *, keep_source: bool = False) -> None:
    """Zera o XP caído (recuperação, Ascensão de Legado)."""
    character.fallen_xp = 0
    character.fallen_xp_level = None
    character.fallen_xp_scope_kind = None
    character.fallen_xp_scope_id = None
    if not keep_source:
        character.fallen_xp_source = None
