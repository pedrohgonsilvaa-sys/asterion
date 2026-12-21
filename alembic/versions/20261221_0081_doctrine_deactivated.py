"""Doutrina desativada pelo jogador: uma coluna nova em characters; nenhum dado existente muda."""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision: str = "20261221_0081"
down_revision: str | None = "20261220_0080"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "characters",
        sa.Column(
            "doctrine_deactivated",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )


def downgrade() -> None:
    op.drop_column("characters", "doctrine_deactivated")
