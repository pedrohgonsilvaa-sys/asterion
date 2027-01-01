"""Encomendas: pedidos de fabricação e de itens. Tabela nova; nenhum dado existente muda.

Revision ID: 20270101_0102
Revises: 20270101_0101
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "20270101_0102"
down_revision = "20270101_0101"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "craft_orders",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("server_id", sa.String(64), nullable=False),
        sa.Column(
            "client_character_id", sa.Uuid(), sa.ForeignKey("characters.id", ondelete="SET NULL")
        ),
        sa.Column(
            "supplier_character_id", sa.Uuid(), sa.ForeignKey("characters.id", ondelete="SET NULL")
        ),
        sa.Column("kind", sa.String(8), nullable=False),
        sa.Column("status", sa.String(12), nullable=False),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("recipe_id", sa.String(96)),
        sa.Column("profession_id", sa.String(32)),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("payment", sa.BigInteger(), nullable=False),
        sa.Column("recipe_fee", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("data", postgresql.JSONB(), nullable=False),
        sa.Column("fee", sa.BigInteger()),
        sa.Column("net", sa.BigInteger()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("closed_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("kind IN ('craft','item')", name="ck_craft_order_kind"),
        sa.CheckConstraint(
            "status IN ('open','delivered','cancelled','expired')", name="ck_craft_order_status"
        ),
        sa.CheckConstraint("payment > 0 AND quantity > 0", name="ck_craft_order_amounts"),
    )
    op.create_index("ix_craft_order_client", "craft_orders", ["client_character_id", "status"])
    op.create_index(
        "ix_craft_order_open",
        "craft_orders",
        ["server_id", "kind", "expires_at"],
        postgresql_where=sa.text("status = 'open'"),
    )


def downgrade() -> None:
    op.drop_table("craft_orders")
