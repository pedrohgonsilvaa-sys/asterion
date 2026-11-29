"""Arena: Salas privadas 1x1 a 4x4 (MD Arena da Vigília e PvP privado, 2026-11-29).

Uma Sala é uma ``pvp_matches`` do tipo ``duel`` com código e formato; os estados
``lobby`` (Sala PvP) e ``organizing`` (Organização de Times) vêm antes do combate.
Um lado passa a ter até quatro membros, então a unicidade é por ``actor_key``.

Revision ID: 20261129_0066
Revises: 20261128_0065
Create Date: 2026-11-29 00:00:01
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261129_0066"
down_revision: str | None = "20261128_0065"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_OLD_STATUS = "status IN ('invited','confirming','active','finished','cancelled')"
_NEW_STATUS = (
    "status IN ('lobby','organizing','invited','confirming','active','finished','cancelled')"
)


def upgrade() -> None:
    op.add_column("pvp_matches", sa.Column("room_code", sa.String(length=8), nullable=True))
    op.add_column("pvp_matches", sa.Column("room_size", sa.SmallInteger(), nullable=True))
    op.create_check_constraint(
        "ck_pvp_match_room_size",
        "pvp_matches",
        "room_size IS NULL OR room_size BETWEEN 1 AND 4",
    )
    op.drop_constraint("ck_pvp_match_status", "pvp_matches", type_="check")
    op.create_check_constraint("ck_pvp_match_status", "pvp_matches", _NEW_STATUS)
    op.create_index(
        "uq_pvp_match_open_room_code",
        "pvp_matches",
        ["server_id", "room_code"],
        unique=True,
        postgresql_where=sa.text("status IN ('lobby','organizing')"),
    )
    op.drop_constraint("uq_pvp_member_side", "pvp_match_members", type_="unique")
    op.create_unique_constraint(
        "uq_pvp_member_actor", "pvp_match_members", ["match_id", "actor_key"]
    )


def downgrade() -> None:
    op.execute(
        "DELETE FROM pvp_matches WHERE room_code IS NOT NULL OR status IN ('lobby','organizing')"
    )
    op.drop_constraint("uq_pvp_member_actor", "pvp_match_members", type_="unique")
    op.create_unique_constraint(
        "uq_pvp_member_side", "pvp_match_members", ["match_id", "side"]
    )
    op.drop_index("uq_pvp_match_open_room_code", table_name="pvp_matches")
    op.drop_constraint("ck_pvp_match_status", "pvp_matches", type_="check")
    op.create_check_constraint("ck_pvp_match_status", "pvp_matches", _OLD_STATUS)
    op.drop_constraint("ck_pvp_match_room_size", "pvp_matches", type_="check")
    op.drop_column("pvp_matches", "room_size")
    op.drop_column("pvp_matches", "room_code")
