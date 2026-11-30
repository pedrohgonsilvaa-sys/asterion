"""Passagens para outras Regiões (decisão do autor 2026-11-29, Entrega 3).

Uma linha por personagem e Região liberada pela Passagem achada no Desbravar.

Revision ID: 20261129_0067
Revises: 20261129_0066
Create Date: 2026-11-29 00:00:02
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261129_0067"
down_revision: str | None = "20261129_0066"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "region_passages",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("character_id", sa.Uuid(), nullable=False),
        sa.Column("region_key", sa.String(length=16), nullable=False),
        sa.Column(
            "found_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("character_id", "region_key", name="uq_character_region_passage"),
    )


def downgrade() -> None:
    op.drop_table("region_passages")
