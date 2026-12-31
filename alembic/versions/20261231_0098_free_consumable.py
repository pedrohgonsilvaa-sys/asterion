"""Frasco não gasta o turno: Flagelo e Ruptura guardam o frasco junto da ação."""

import sqlalchemy as sa

from alembic import op

revision = "20261231_0098"
down_revision = "20261231_0097"
branch_labels = None
depends_on = None

_TABLES = ("flagelo_actions", "veu_event_actions")


def upgrade() -> None:
    for table in _TABLES:
        op.add_column(table, sa.Column("flask_id", sa.String(64), nullable=True))


def downgrade() -> None:
    for table in _TABLES:
        op.drop_column(table, "flask_id")
