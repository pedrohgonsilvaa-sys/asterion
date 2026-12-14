"""Chamado de Asterion: novo marco de Nv. 20 (só amplia a regra; não apaga nem altera dados)."""

from collections.abc import Sequence

from alembic import op

revision: str = "20261214_0078"
down_revision: str | None = "20261212_0076"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint("ck_recruitment_claim_milestone", "recruitment_claims", type_="check")
    op.create_check_constraint(
        "ck_recruitment_claim_milestone", "recruitment_claims", "milestone IN (10,20,30,60)"
    )


def downgrade() -> None:
    op.drop_constraint("ck_recruitment_claim_milestone", "recruitment_claims", type_="check")
    op.create_check_constraint(
        "ck_recruitment_claim_milestone", "recruitment_claims", "milestone IN (10,30,60)"
    )
