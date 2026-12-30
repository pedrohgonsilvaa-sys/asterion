"""Recado do Líder da Guilda.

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
    op.add_column("guilds", sa.Column("leader_note", sa.String(300), nullable=True))


def downgrade() -> None:
    op.drop_column("guilds", "leader_note")
