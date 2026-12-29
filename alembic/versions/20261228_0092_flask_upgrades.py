"""Odre de Vigor: Poções de Vigor por dia e quantas já foram bebidas no dia de jogo.

Revision ID: 20261228_0092
Revises: 20261228_0091
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261228_0092"
down_revision: str | None = "20261228_0091"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "characters", sa.Column("vigor_slots", sa.Integer(), nullable=False, server_default="1")
    )
    op.add_column(
        "characters",
        sa.Column("vigor_potions_used", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_check_constraint(
        "ck_character_vigor_slots", "characters", "vigor_slots BETWEEN 1 AND 10"
    )
    # Até aqui o limite era 1 por dia: quem tem a data gravada já bebeu a daquele dia.
    op.execute(
        "UPDATE characters SET vigor_potions_used = 1 WHERE vigor_consumable_cycle IS NOT NULL"
    )


def downgrade() -> None:
    op.drop_constraint("ck_character_vigor_slots", "characters", type_="check")
    op.drop_column("characters", "vigor_potions_used")
    op.drop_column("characters", "vigor_slots")
