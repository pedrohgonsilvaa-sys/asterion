"""Dádiva Diária por personagem, e não por conta. Nenhum resgate antigo é apagado."""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261225_0089"
down_revision: str | None = "20261225_0088"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "daily_gift_claims",
        sa.Column("id", sa.Uuid(), nullable=False, server_default=sa.text("gen_random_uuid()")),
    )
    op.drop_constraint("daily_gift_claims_pkey", "daily_gift_claims", type_="primary")
    op.create_primary_key("daily_gift_claims_pkey", "daily_gift_claims", ["id"])
    op.create_unique_constraint(
        "uq_daily_gift_character_cycle", "daily_gift_claims", ["character_id", "cycle_date"]
    )


def downgrade() -> None:
    # Falha, sem apagar nada, se dois personagens da mesma conta resgataram no mesmo dia.
    op.drop_constraint("uq_daily_gift_character_cycle", "daily_gift_claims", type_="unique")
    op.drop_constraint("daily_gift_claims_pkey", "daily_gift_claims", type_="primary")
    op.create_primary_key(
        "daily_gift_claims_pkey", "daily_gift_claims", ["telegram_id", "server_id", "cycle_date"]
    )
    op.drop_column("daily_gift_claims", "id")
