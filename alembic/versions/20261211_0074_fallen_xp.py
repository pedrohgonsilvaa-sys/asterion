"""Fallen XP columns on characters (PvE death penalty)

Adds the fallen-XP state. Existing characters start with fallen_xp = 0.

Revision ID: 20261211_0074
Revises: 20261210_0073
Create Date: 2026-12-11 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261211_0074"
down_revision: str | None = "20261210_0073"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "characters",
        sa.Column("fallen_xp", sa.BigInteger(), server_default="0", nullable=False),
    )
    op.add_column("characters", sa.Column("fallen_xp_level", sa.Integer(), nullable=True))
    op.add_column(
        "characters", sa.Column("fallen_xp_scope_kind", sa.String(length=16), nullable=True)
    )
    op.add_column(
        "characters", sa.Column("fallen_xp_scope_id", sa.String(length=64), nullable=True)
    )
    op.add_column(
        "characters", sa.Column("fallen_xp_source", sa.String(length=96), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("characters", "fallen_xp_source")
    op.drop_column("characters", "fallen_xp_scope_id")
    op.drop_column("characters", "fallen_xp_scope_kind")
    op.drop_column("characters", "fallen_xp_level")
    op.drop_column("characters", "fallen_xp")
