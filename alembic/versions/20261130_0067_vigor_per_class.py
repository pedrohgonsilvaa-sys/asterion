"""Vigor máximo por personagem (decisão do autor de 2026-11-30).

Remove ``max_vigor = 100`` do CHECK e recalcula ``max_vigor`` dos personagens
existentes: ``round(HP_base_da_classe(nível) / 20)``, ROUND_HALF_UP, sem
equipamento. O Vigor atual acima do novo máximo é reduzido ao máximo.

A curva está copiada aqui de propósito (HP nível 60 por classe e
``G(L)=4^((L-60)/59)``) para a migration não mudar de resultado se o domínio mudar.

Revision ID: 20261130_0067
Revises: 20261129_0066
Create Date: 2026-11-30 00:00:01
"""

from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal, localcontext

import sqlalchemy as sa

from alembic import op

revision: str = "20261130_0067"
down_revision: str | None = "20261129_0066"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_HP_60 = {
    "sentinela": 2808,
    "errante": 2470,
    "vigia": 2522,
    "tecelao": 2418,
    "oraculo": 2574,
    "luminar": 2678,
}
_OLD_CHECK = "vigor BETWEEN 0 AND max_vigor AND max_vigor = 100"
_NEW_CHECK = "vigor BETWEEN 0 AND max_vigor AND max_vigor >= 1"


def _max_vigor(character_class: str, level: int) -> int:
    with localcontext() as ctx:
        ctx.prec = 50
        growth = Decimal(4) ** (Decimal(level - 60) / Decimal(59))
        hp = (Decimal(_HP_60[character_class]) * growth).quantize(
            Decimal(1), rounding=ROUND_HALF_UP
        )
        return int((hp / 20).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def upgrade() -> None:
    op.drop_constraint("ck_character_vigor", "characters", type_="check")
    bind = op.get_bind()
    # Combinações (classe, nível) são poucas (6 x 60): um UPDATE por combinação.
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
                "max_vigor": _max_vigor(character_class, level),
                "cls": character_class,
                "level": level,
            },
        )
    op.create_check_constraint("ck_character_vigor", "characters", _NEW_CHECK)


def downgrade() -> None:
    op.drop_constraint("ck_character_vigor", "characters", type_="check")
    op.execute("UPDATE characters SET max_vigor = 100")
    op.create_check_constraint("ck_character_vigor", "characters", _OLD_CHECK)
