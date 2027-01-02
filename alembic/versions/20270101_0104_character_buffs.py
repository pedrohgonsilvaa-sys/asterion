"""Elixires ativos do personagem. Tabela nova; nenhum dado existente muda.

Revision ID: 20270101_0104
Revises: 20270101_0103
"""

import sqlalchemy as sa

from alembic import op

revision = "20270101_0104"
down_revision = "20270101_0103"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "character_buffs",
        sa.Column(
            "character_id",
            sa.Uuid(),
            sa.ForeignKey("characters.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("stat", sa.String(16), primary_key=True),
        sa.Column("elixir_id", sa.String(64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("character_buffs")
