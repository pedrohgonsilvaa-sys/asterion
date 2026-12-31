"""Chave da Masmorra: compras do dia (a chave em si é um Material)."""

import sqlalchemy as sa

from alembic import op

revision = "20261231_0098"
down_revision = "20261231_0097"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("characters", sa.Column("dungeon_key_cycle", sa.Date(), nullable=True))
    op.add_column(
        "characters",
        sa.Column("dungeon_keys_bought", sa.Integer(), nullable=False, server_default="0"),
    )


def downgrade() -> None:
    op.drop_column("characters", "dungeon_keys_bought")
    op.drop_column("characters", "dungeon_key_cycle")
