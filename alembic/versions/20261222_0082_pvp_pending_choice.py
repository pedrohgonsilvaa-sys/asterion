"""PvP com turnos simultâneos: ação escolhida por jogador na rodada aberta.

Coluna nova e opcional em ``pvp_match_members``; nenhum dado existente muda.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261222_0082"
down_revision: str | None = "20261221_0081"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "pvp_match_members",
        sa.Column("pending_choice", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("pvp_match_members", "pending_choice")
