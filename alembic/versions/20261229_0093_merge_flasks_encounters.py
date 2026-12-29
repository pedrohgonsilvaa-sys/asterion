"""Une as migrações do Odre de Vigor e dos Encontros do Desbravar. Não muda nada no banco.

Revision ID: 20261229_0093
Revises: 20261228_0092, 20261228_0092_encounters
"""

from collections.abc import Sequence

revision: str = "20261229_0093"
down_revision: tuple[str, str] = ("20261228_0092", "20261228_0092_encounters")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
