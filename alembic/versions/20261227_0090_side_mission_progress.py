"""Missões Secundárias: progresso por personagem e missão.

Revision ID: 20261227_0090
Revises: 20261225_0089
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261227_0090"
down_revision: str | None = "20261225_0089"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "side_mission_progress",
        sa.Column("character_id", sa.Uuid(), nullable=False),
        sa.Column("mission_id", sa.String(length=8), nullable=False),
        sa.Column("node", sa.String(length=24), nullable=False),
        sa.Column(
            "choices",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("misses", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("abandoned", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("state_version", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint("misses >= 0", name="ck_side_mission_progress_misses"),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("character_id", "mission_id"),
    )


def downgrade() -> None:
    op.drop_table("side_mission_progress")
