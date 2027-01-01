"""Telemetria de combate: grava também o Desbravar e os itens usados.

Revision ID: 20270101_0101
Revises: 20270101_0100
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "20270101_0101"
down_revision = "20270101_0100"
branch_labels = None
depends_on = None

TABLE = "combat_ttk_records"


def upgrade() -> None:
    op.add_column(TABLE, sa.Column("equipment", postgresql.JSONB(), nullable=True))
    op.drop_constraint("ck_ttk_source", TABLE, type_="check")
    op.create_check_constraint(
        "ck_ttk_source", TABLE, "source IN ('hunt_manual','round_auto','explore_manual')"
    )


def downgrade() -> None:
    op.execute(f"DELETE FROM {TABLE} WHERE source = 'explore_manual'")
    op.drop_constraint("ck_ttk_source", TABLE, type_="check")
    op.create_check_constraint("ck_ttk_source", TABLE, "source IN ('hunt_manual','round_auto')")
    op.drop_column(TABLE, "equipment")
