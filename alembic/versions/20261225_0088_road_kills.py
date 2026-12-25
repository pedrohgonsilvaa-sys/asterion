"""Classificação de Abates: criaturas derrotadas no Desbravar, somadas das lutas já vencidas."""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "20261225_0088"
down_revision: str | None = "20261224_0087"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# As lutas encerradas continuam guardadas: a contagem inicial vem delas. Só leitura nas
# tabelas de luta; a única escrita é na coluna nova.
_BACKFILL = """
WITH solo AS (
    SELECT activity.character_id, fighter.value AS fighter
    FROM game_activities AS activity
    JOIN encounters AS encounter ON encounter.game_activity_id = activity.id
    JOIN combats AS combat ON combat.encounter_id = encounter.id
    CROSS JOIN LATERAL jsonb_each(combat.snapshot -> 'fighters') AS fighter
    WHERE activity.content_id IN ('road_exploration', 'road_manual_hunt')
      AND combat.snapshot ->> 'result' = 'victory'
      AND fighter.key <> 'player'
), shared AS (
    SELECT member.character_id, fighter.value AS fighter
    FROM group_hunt_members AS member
    JOIN group_hunt_encounters AS hunt ON hunt.id = member.group_hunt_encounter_id
    CROSS JOIN LATERAL jsonb_each(hunt.combat_snapshot -> 'fighters') AS fighter
    WHERE hunt.status = 'completed'
      AND hunt.combat_snapshot ->> 'result' = 'victory'
      AND NOT EXISTS (
          SELECT 1 FROM group_hunt_members AS ally
          WHERE ally.group_hunt_encounter_id = hunt.id AND ally.actor_key = fighter.key
      )
), totals AS (
    SELECT character_id, count(*) AS kills
    FROM (SELECT * FROM solo UNION ALL SELECT * FROM shared) AS defeated
    WHERE (fighter ->> 'hp')::numeric <= 0
    GROUP BY character_id
)
UPDATE characters SET road_kills = totals.kills
FROM totals WHERE totals.character_id = characters.id
"""


def upgrade() -> None:
    op.add_column(
        "characters",
        sa.Column("road_kills", sa.Integer(), nullable=False, server_default="0"),
    )
    op.execute(_BACKFILL)


def downgrade() -> None:
    op.drop_column("characters", "road_kills")
