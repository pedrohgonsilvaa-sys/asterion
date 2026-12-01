"""Masmorras v1.0 §5: marca quem entrou na Masmorra com Vigor insuficiente.

Decisão do autor 2026-11-30: só adiciona `vigor_short`. As colunas
`vigor_reserved` e `vigor_refunded` ficam no banco, sem uso no código.

Revision ID: 20261130_0069
Revises: 20261130_0068
Create Date: 2026-11-30 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261130_0069"
down_revision: str | None = "20261130_0068"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "dungeon_run_members",
        sa.Column("vigor_short", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )


def downgrade() -> None:
    op.drop_column("dungeon_run_members", "vigor_short")
