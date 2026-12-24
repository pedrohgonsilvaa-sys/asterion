"""História em 6 atos: progresso por personagem. Tabela nova; nenhum dado existente muda."""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261224_0086"
down_revision: str | None = "20261224_0085"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "story_progress",
        sa.Column("character_id", sa.Uuid(), nullable=False),
        sa.Column("act", sa.Integer(), server_default="1", nullable=False),
        sa.Column("node", sa.String(length=24), nullable=False),
        sa.Column(
            "marks",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column("misses", sa.Integer(), server_default="0", nullable=False),
        sa.Column("state_version", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("act BETWEEN 1 AND 6", name="ck_story_progress_act"),
        sa.CheckConstraint("misses >= 0", name="ck_story_progress_misses"),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("character_id"),
    )


def downgrade() -> None:
    op.drop_table("story_progress")
