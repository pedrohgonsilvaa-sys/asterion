"""Juramento simultâneo: salas de espera e rodada; só acrescenta, nenhum dado existente muda."""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261223_0083"
down_revision: str | None = "20261222_0082"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("oath_members", sa.Column("result_seen_at", sa.DateTime(timezone=True)))
    # Resultados de ciclos já pagos não voltam a aparecer: contam como vistos.
    op.execute(
        "UPDATE oath_members SET result_seen_at = settled_at WHERE settled_at IS NOT NULL"
    )
    op.add_column("oath_attempts", sa.Column("round_deadline", sa.DateTime(timezone=True)))
    op.add_column("oath_attempts", sa.Column("round_state", postgresql.JSONB()))
    op.add_column("oath_attempt_members", sa.Column("pending_action", postgresql.JSONB()))
    op.add_column("oath_attempt_members", sa.Column("stats", postgresql.JSONB()))
    op.add_column("oath_attempt_members", sa.Column("left_at", sa.DateTime(timezone=True)))
    op.create_table(
        "oath_rooms",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "cycle_id",
            sa.Uuid(),
            sa.ForeignKey("oath_cycles.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "guild_id", sa.Uuid(), sa.ForeignKey("guilds.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column(
            "opener_id",
            sa.Uuid(),
            sa.ForeignKey("characters.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("last_change_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_oath_rooms_guild", "oath_rooms", ["cycle_id", "guild_id"])
    op.create_table(
        "oath_room_members",
        sa.Column(
            "character_id",
            sa.Uuid(),
            sa.ForeignKey("characters.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "room_id",
            sa.Uuid(),
            sa.ForeignKey("oath_rooms.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("joined_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_oath_room_members_room", "oath_room_members", ["room_id"])


def downgrade() -> None:
    op.drop_table("oath_room_members")
    op.drop_table("oath_rooms")
    op.drop_column("oath_attempt_members", "left_at")
    op.drop_column("oath_attempt_members", "stats")
    op.drop_column("oath_attempt_members", "pending_action")
    op.drop_column("oath_attempts", "round_state")
    op.drop_column("oath_attempts", "round_deadline")
    op.drop_column("oath_members", "result_seen_at")
