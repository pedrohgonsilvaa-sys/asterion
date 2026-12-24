"""História em 6 atos: os 3 itens oferecidos no fim do ato. Coluna nova e opcional."""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261224_0085"
down_revision: str | None = "20261224_0084"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "story_progress",
        sa.Column("offers", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("story_progress", "offers")
