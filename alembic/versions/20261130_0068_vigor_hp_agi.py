"""Vigor máximo por HP e AGI da classe (decisão do autor de 2026-11-30, variante A).

``max_vigor = round(HP_base / 27 + AGI_base / 9)``, ROUND_HALF_UP, sem equipamento,
no lugar de ``round(HP_base / 20)`` da migration 0067. O Vigor atual acima do novo
máximo é reduzido ao máximo.

A curva está copiada aqui de propósito (HP e AGI no nível 60 por classe e
``G(L)=4^((L-60)/59)``, cada atributo arredondado para inteiro como em ``class_stats``)
para a migration não mudar de resultado se o domínio mudar.

Revision ID: 20261130_0068
Revises: 20261130_0067
Create Date: 2026-11-30 00:00:02
"""

from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal, localcontext

import sqlalchemy as sa

from alembic import op

revision: str = "20261130_0068"
down_revision: str | None = "20261130_0067"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# classe -> (HP, AGI) no nível 60
_STATS_60 = {
    "sentinela": (2808, 276),
    "errante": (2470, 330),
    "vigia": (2522, 321),
    "tecelao": (2418, 300),
    "oraculo": (2574, 309),
    "luminar": (2678, 288),
}


def _stats(character_class: str, level: int) -> tuple[Decimal, Decimal]:
    with localcontext() as ctx:
        ctx.prec = 50
        growth = Decimal(4) ** (Decimal(level - 60) / Decimal(59))
        hp, agi = _STATS_60[character_class]
        return tuple(  # type: ignore[return-value]
            (Decimal(value) * growth).quantize(Decimal(1), rounding=ROUND_HALF_UP)
            for value in (hp, agi)
        )


def _round(value: Decimal) -> int:
    return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _max_vigor_new(character_class: str, level: int) -> int:
    with localcontext() as ctx:
        ctx.prec = 50
        hp, agi = _stats(character_class, level)
        return _round(hp / 27 + agi / 9)


def _max_vigor_old(character_class: str, level: int) -> int:
    with localcontext() as ctx:
        ctx.prec = 50
        hp, _agi = _stats(character_class, level)
        return _round(hp / 20)


def _apply(compute) -> None:
    bind = op.get_bind()
    combos = bind.execute(
        sa.text("SELECT DISTINCT character_class, level FROM characters")
    ).all()
    for character_class, level in combos:
        bind.execute(
            sa.text(
                "UPDATE characters SET max_vigor = :max_vigor, "
                "vigor = LEAST(vigor, :max_vigor) "
                "WHERE character_class = :cls AND level = :level"
            ),
            {
                "max_vigor": compute(character_class, level),
                "cls": character_class,
                "level": level,
            },
        )


def upgrade() -> None:
    _apply(_max_vigor_new)


def downgrade() -> None:
    _apply(_max_vigor_old)
