"""Braseiro para feridos: quantos Desbravar seguidos o personagem fez com a vida baixa."""

import sqlalchemy as sa

from alembic import op

revision = "20270101_0099"
down_revision = "20261231_0098"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "characters",
        sa.Column("wounded_explores", sa.Integer(), nullable=False, server_default="0"),
    )


def downgrade() -> None:
    op.drop_column("characters", "wounded_explores")
