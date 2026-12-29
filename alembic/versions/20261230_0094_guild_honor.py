"""Honra da Guilda: total e extrato. Todas as Guildas começam do zero.

Revision ID: 20261230_0094
Revises: 20261229_0093
"""

import sqlalchemy as sa

from alembic import op

revision = "20261230_0094"
down_revision = "20261229_0093"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "guild_honor",
        sa.Column("guild_id", sa.Uuid(), primary_key=True),
        sa.Column("total", sa.BigInteger(), nullable=False, server_default="0"),
        sa.CheckConstraint("total >= 0", name="ck_guild_honor_total"),
    )
    op.create_table(
        "guild_honor_entries",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("guild_id", sa.Uuid(), nullable=False),
        sa.Column("character_id", sa.Uuid(), nullable=True),
        sa.Column("source", sa.String(16), nullable=False),
        sa.Column("reference", sa.String(128), nullable=False),
        sa.Column("amount", sa.Integer(), nullable=False),
        sa.Column("week_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("amount > 0", name="ck_guild_honor_entry_amount"),
        sa.UniqueConstraint("guild_id", "source", "reference", name="uq_guild_honor_entry"),
    )
    op.create_index(
        "ix_guild_honor_guild_week", "guild_honor_entries", ["guild_id", "week_start"]
    )
    op.create_index(
        "ix_guild_honor_character_week", "guild_honor_entries", ["character_id", "week_start"]
    )


def downgrade() -> None:
    op.drop_table("guild_honor_entries")
    op.drop_table("guild_honor")
