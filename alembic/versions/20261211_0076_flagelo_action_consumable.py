"""Flagelo: acao Consumivel em flagelo_actions

Amplia so o CHECK de ``action_type`` (attack, defend, art) para aceitar ``consumable``.
Nenhuma linha existente muda. O downgrade apaga as acoes ``consumable`` (so valem na rodada
aberta) antes de restaurar o CHECK antigo.

Revision ID: 20261211_0076
Revises: 20261206_0072
Create Date: 2026-12-11 00:00:00
"""

from collections.abc import Sequence

from alembic import op

revision: str = "20261211_0076"
down_revision: str | None = "20261211_0075"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_NAME = "ck_flagelo_action_type"


def upgrade() -> None:
    op.drop_constraint(_NAME, "flagelo_actions", type_="check")
    op.create_check_constraint(
        _NAME, "flagelo_actions", "action_type IN ('attack','defend','art','consumable')"
    )


def downgrade() -> None:
    op.execute("DELETE FROM flagelo_actions WHERE action_type = 'consumable'")
    op.drop_constraint(_NAME, "flagelo_actions", type_="check")
    op.create_check_constraint(_NAME, "flagelo_actions", "action_type IN ('attack','defend','art')")
