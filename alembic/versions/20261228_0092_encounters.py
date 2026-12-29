"""Encontros do Desbravar: progresso por personagem. Tabela nova; nenhum dado existente muda.

Revision ID: 20261228_0092_encounters
Revises: 20261228_0091
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261228_0092_encounters"
down_revision: str | None = "20261228_0091"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _json(name: str, default: str) -> sa.Column:
    return sa.Column(
        name,
        postgresql.JSONB(astext_type=sa.Text()),
        nullable=False,
        server_default=sa.text(f"'{default}'::jsonb"),
    )


def upgrade() -> None:
    op.create_table(
        "encounter_progress",
        sa.Column("character_id", sa.Uuid(), nullable=False),
        sa.Column("misses", sa.Integer(), nullable=False, server_default="0"),
        _json("marks", "[]"),
        _json("done", "[]"),
        _json("recent", "{}"),
        sa.Column("open", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("state_version", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint("misses >= 0", name="ck_encounter_progress_misses"),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("character_id"),
    )


def downgrade() -> None:
    op.drop_table("encounter_progress")
