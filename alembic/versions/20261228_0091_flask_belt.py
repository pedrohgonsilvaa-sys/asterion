"""Cinto de frascos: espaços por personagem e, por frasco, o que está no cinto e a montagem.

Revision ID: 20261228_0091
Revises: 20261227_0090
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261228_0091"
down_revision: str | None = "20261227_0090"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "characters", sa.Column("belt_slots", sa.Integer(), nullable=False, server_default="3")
    )
    op.add_column(
        "characters",
        sa.Column("belt_configured", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_check_constraint(
        "ck_character_belt_slots", "characters", "belt_slots BETWEEN 3 AND 10"
    )
    for name in ("belt_quantity", "belt_target"):
        op.add_column(
            "consumable_stacks", sa.Column(name, sa.Integer(), nullable=False, server_default="0")
        )
    op.create_check_constraint(
        "ck_consumable_belt",
        "consumable_stacks",
        "belt_quantity BETWEEN 0 AND 10 AND belt_target BETWEEN 0 AND 10",
    )


def downgrade() -> None:
    # Os frascos do cinto voltam para a bolsa antes de a coluna sair (a pilha vai até 99).
    op.execute(
        "UPDATE consumable_stacks SET quantity = LEAST(99, quantity + belt_quantity) "
        "WHERE belt_quantity > 0"
    )
    op.drop_constraint("ck_consumable_belt", "consumable_stacks", type_="check")
    op.drop_column("consumable_stacks", "belt_target")
    op.drop_column("consumable_stacks", "belt_quantity")
    op.drop_constraint("ck_character_belt_slots", "characters", type_="check")
    op.drop_column("characters", "belt_configured")
    op.drop_column("characters", "belt_slots")
