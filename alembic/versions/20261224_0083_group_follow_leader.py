"""Grupo: Seguir o Líder e última presença do integrante; só colunas novas, nenhum dado muda."""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision: str = "20261224_0083"
down_revision: str | None = "20261223_0083"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "social_group_members",
        sa.Column("follow_leader", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.add_column(
        "social_group_members",
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("social_group_members", "last_seen_at")
    op.drop_column("social_group_members", "follow_leader")
