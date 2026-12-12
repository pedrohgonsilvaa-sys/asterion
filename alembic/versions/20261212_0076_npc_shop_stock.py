"""NPC shop renewable stock (Sila, Refúgio do Ocaso)

Creates only the per-character, per-consumable stock table. Nothing is altered or
backfilled: a missing row means full stock.

Revision ID: 20261212_0076
Revises: 20261211_0075
Create Date: 2026-12-12 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261212_0076"
down_revision: str | None = "20261211_0077"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "npc_shop_stock",
        sa.Column("character_id", sa.Uuid(), nullable=False),
        sa.Column("consumable_id", sa.String(length=64), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("restocked_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("quantity >= 0", name="ck_npc_shop_stock_quantity"),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("character_id", "consumable_id"),
    )


def downgrade() -> None:
    op.drop_table("npc_shop_stock")
