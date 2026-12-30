"""Feitos concluídos à mão: ``achievements.claimed_at``.

Revision ID: 20261231_0095
Revises: 20261230_0094
"""

import sqlalchemy as sa

from alembic import op

revision = "20261231_0095"
down_revision = "20261230_0094"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("achievements", sa.Column("claimed_at", sa.DateTime(timezone=True)))
    # Quem já tinha o Feito já recebeu a recompensa: fica como concluído.
    op.execute("UPDATE achievements SET claimed_at = now()")


def downgrade() -> None:
    op.drop_column("achievements", "claimed_at")
