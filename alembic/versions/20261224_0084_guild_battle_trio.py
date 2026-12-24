"""Trio da Batalha de Guildas: os pontos passam a aceitar meio ponto; nenhum valor muda."""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision: str = "20261224_0084"
down_revision: str | None = "20261223_0083"
branch_labels = None
depends_on = None

TABLES = ("guild_battle_profiles", "vigil_hall_entries")


def upgrade() -> None:
    for table in TABLES:
        op.alter_column(
            table,
            "points",
            existing_type=sa.Integer(),
            type_=sa.Numeric(8, 1),
            existing_nullable=False,
        )


def downgrade() -> None:
    # Meio ponto não cabe em número inteiro: arredonda para baixo.
    for table in TABLES:
        op.alter_column(
            table,
            "points",
            existing_type=sa.Numeric(8, 1),
            type_=sa.Integer(),
            existing_nullable=False,
            postgresql_using="floor(points)::integer",
        )
