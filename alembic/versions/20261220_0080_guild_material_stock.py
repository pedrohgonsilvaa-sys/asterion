"""Estoque de materiais da Guilda (Tesouraria): tabela nova, nenhum dado existente muda."""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision: str = "20261220_0080"
down_revision: str | None = "20261219_0079"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "guild_material_stacks",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("guild_id", sa.Uuid(), sa.ForeignKey("guilds.id"), nullable=False),
        sa.Column("material_id", sa.String(96), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False, server_default="0"),
        sa.CheckConstraint("quantity BETWEEN 0 AND 9999", name="ck_guild_material_quantity"),
        sa.UniqueConstraint("guild_id", "material_id", name="uq_guild_material_stack"),
    )


def downgrade() -> None:
    op.drop_table("guild_material_stacks")
