"""Veu: rodada de 30 s com fechamento antecipado e acao Consumivel

- ``ck_veu_round_window``: de ``deadline = opened_at + 10 s`` para
  ``opened_at <= deadline <= opened_at + 30 s`` (o fechamento antecipado grava deadline = agora).
- ``ck_veu_action_type``: passa a aceitar ``consumable``.

Nenhuma linha existente muda no upgrade. O downgrade apaga as acoes ``consumable``, devolve a
janela das rodadas ao valor fixo de 10 s e restaura os CHECKs antigos.

Revision ID: 20261211_0074
Revises: 20261211_0073
Create Date: 2026-12-11 12:00:00
"""

from collections.abc import Sequence

from alembic import op

revision: str = "20261211_0074"
down_revision: str | None = "20261211_0073"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_WINDOW = "ck_veu_round_window"
_ACTION = "ck_veu_action_type"


def upgrade() -> None:
    op.drop_constraint(_WINDOW, "veu_event_rounds", type_="check")
    op.create_check_constraint(
        _WINDOW,
        "veu_event_rounds",
        "decision_deadline >= opened_at "
        "AND decision_deadline <= opened_at + interval '30 seconds'",
    )
    op.drop_constraint(_ACTION, "veu_event_actions", type_="check")
    op.create_check_constraint(
        _ACTION,
        "veu_event_actions",
        "action_type IN ('attack','defend','art','consumable')",
    )


def downgrade() -> None:
    op.execute("DELETE FROM veu_event_actions WHERE action_type = 'consumable'")
    op.execute(
        "UPDATE veu_event_rounds SET decision_deadline = opened_at + interval '10 seconds'"
    )
    op.drop_constraint(_ACTION, "veu_event_actions", type_="check")
    op.create_check_constraint(
        _ACTION, "veu_event_actions", "action_type IN ('attack','defend','art')"
    )
    op.drop_constraint(_WINDOW, "veu_event_rounds", type_="check")
    op.create_check_constraint(
        _WINDOW,
        "veu_event_rounds",
        "decision_deadline = opened_at + interval '10 seconds'",
    )
