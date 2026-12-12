"""NPC shop daily purchase counters (Sila, Refúgio do Ocaso)

Creates only the per-character, per-cycle purchase counter. Nothing is altered or
backfilled.

Revision ID: 20261210_0073
Revises: 20261206_0072
Create Date: 2026-12-10 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261210_0073"
down_revision: str | None = "20261206_0072"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "npc_shop_daily_purchases",
        sa.Column("character_id", sa.Uuid(), nullable=False),
        sa.Column("cycle_date", sa.Date(), nullable=False),
        sa.Column("consumable_id", sa.String(length=64), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.CheckConstraint("quantity >= 0", name="ck_npc_shop_daily_quantity"),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("character_id", "cycle_date", "consumable_id"),
    )


def downgrade() -> None:
    op.drop_table("npc_shop_daily_purchases")
