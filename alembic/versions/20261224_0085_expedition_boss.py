"""Expedição com chefe no final: sala, luta simultânea e resultado; só acrescenta."""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "20261224_0085"
down_revision: str | None = "20261224_0083"
branch_labels = None
depends_on = None

_OLD = "status IN ('forming','active','completed','cancelled')"
_NEW = "status IN ('forming','active','boss','completed','cancelled')"


def upgrade() -> None:
    op.drop_constraint("ck_expedition_status", "expeditions", type_="check")
    op.create_check_constraint("ck_expedition_status", "expeditions", _NEW)
    op.add_column("expeditions", sa.Column("boss_won", sa.Boolean()))
    op.add_column("expeditions", sa.Column("boss_starts_at", sa.DateTime(timezone=True)))
    op.add_column("expedition_members", sa.Column("ready_at", sa.DateTime(timezone=True)))
    op.create_table(
        "expedition_fights",
        sa.Column(
            "expedition_id",
            sa.Uuid(),
            sa.ForeignKey("expeditions.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("roster_size", sa.Integer(), nullable=False),
        sa.Column("reference_level", sa.Integer(), nullable=False),
        sa.Column("combat_id", sa.Uuid(), nullable=False),
        sa.Column("combat_snapshot", postgresql.JSONB(), nullable=False),
        sa.Column("state_version", sa.Integer(), nullable=False),
        sa.Column("ruleset_version", sa.String(64), nullable=False),
        sa.Column("round_deadline", sa.DateTime(timezone=True), nullable=False),
        sa.Column("round_state", postgresql.JSONB(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("status IN ('active','won','lost')", name="ck_expedition_fight_status"),
        sa.CheckConstraint("roster_size BETWEEN 1 AND 6", name="ck_expedition_fight_roster"),
    )
    op.create_table(
        "expedition_fight_members",
        sa.Column(
            "expedition_id",
            sa.Uuid(),
            sa.ForeignKey("expedition_fights.expedition_id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "character_id",
            sa.Uuid(),
            sa.ForeignKey("characters.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("activity_id", sa.Uuid(), nullable=False),
        sa.Column("actor_key", sa.String(16), nullable=False),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("level", sa.Integer(), nullable=False),
        sa.Column("combat_configuration", postgresql.JSONB(), nullable=False),
        sa.Column("consumable_uses", sa.Integer(), nullable=False),
        sa.Column("idle_rounds", sa.Integer(), nullable=False),
        sa.Column("pending_action", postgresql.JSONB()),
        sa.Column("stats", postgresql.JSONB(), nullable=False),
        sa.Column("left_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("activity_id", name="uq_expedition_fight_activity"),
    )


def downgrade() -> None:
    op.drop_table("expedition_fight_members")
    op.drop_table("expedition_fights")
    op.drop_column("expedition_members", "ready_at")
    op.drop_column("expeditions", "boss_starts_at")
    op.drop_column("expeditions", "boss_won")
    # A versão antiga conclui a Expedição ao fechar o terceiro estágio: ele volta a ficar aberto.
    op.execute(
        "UPDATE expeditions SET status = 'active', resolved_stages = 2 WHERE status = 'boss'"
    )
    op.drop_constraint("ck_expedition_status", "expeditions", type_="check")
    op.create_check_constraint("ck_expedition_status", "expeditions", _OLD)
